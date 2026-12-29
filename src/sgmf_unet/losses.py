from __future__ import annotations

from typing import Optional, Sequence

import torch
import torch.nn as nn
import torch.nn.functional as F
from monai.losses import DiceLoss


def deterministic_cross_entropy(
    logits: torch.Tensor, target: torch.Tensor, weight: Optional[torch.Tensor] = None
) -> torch.Tensor:
    """Cross entropy over a dense label map using only deterministic kernels.

    ``F.cross_entropy`` dispatches to ``nll_loss2d`` on CUDA, which has no
    deterministic implementation, so it cannot be used while
    ``torch.use_deterministic_algorithms(True)`` is in force. This computes the
    same quantity - mean reduction, and the weighted mean
    ``sum(w_t * -log p_t) / sum(w_t)`` when class weights are supplied - from a
    log-softmax and elementwise reductions, all of which are deterministic.
    """
    indices = target.squeeze(1).long()
    log_probabilities = torch.log_softmax(logits, dim=1)
    class_axis = [1] * (log_probabilities.dim() - 2)
    classes = torch.arange(
        log_probabilities.shape[1], device=indices.device, dtype=indices.dtype
    ).view(1, -1, *class_axis)
    membership = (indices.unsqueeze(1) == classes).to(log_probabilities.dtype)
    per_voxel = -(membership * log_probabilities).sum(dim=1)
    if weight is None:
        return per_voxel.mean()
    voxel_weight = (membership * weight.to(log_probabilities).view(1, -1, *class_axis)).sum(dim=1)
    return (per_voxel * voxel_weight).sum() / voxel_weight.sum().clamp_min(1e-12)


class FocalTverskyLoss(nn.Module):
    def __init__(self, alpha: float = 0.7, beta: float = 0.3, gamma: float = 1.33, smooth: float = 1e-5):
        super().__init__()
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.smooth = smooth

    def forward(self, logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        probs = torch.softmax(logits, dim=1)[:, 1:]
        target_fg = (target == 1).float()
        if target_fg.shape[1] != probs.shape[1]:
            target_fg = target_fg.view_as(probs)
        dims = tuple(range(2, probs.dim()))
        tp = torch.sum(probs * target_fg, dim=dims)
        fn = torch.sum(target_fg * (1 - probs), dim=dims)
        fp = torch.sum((1 - target_fg) * probs, dim=dims)
        tversky = (tp + self.smooth) / (tp + self.alpha * fn + self.beta * fp + self.smooth)
        return torch.mean((1.0 - tversky) ** self.gamma)


class CompositeLoss(nn.Module):
    def __init__(
        self,
        w_dice: float = 0.65,
        w_ce: float = 0.35,
        w_ft: float = 0.35,
        aux_weights: Sequence[float] = (0.22, 0.10),
        ft_alpha: float = 0.7,
        ft_beta: float = 0.3,
        ft_gamma: float = 1.33,
        ft_smooth: float = 1e-5,
        ce_weight: Optional[Sequence[float]] = None,
        guidance_weight: float = 0.0,
        guidance_scale_weights: Sequence[float] = (1.0, 1.0, 1.0, 1.0, 1.0),
    ):
        super().__init__()
        self.w_dice = w_dice
        self.w_ce = w_ce
        self.w_ft = w_ft
        self.aux_weights = tuple(aux_weights)
        self.guidance_weight = float(guidance_weight)
        self.guidance_scale_weights = tuple(float(value) for value in guidance_scale_weights)
        self.dice = DiceLoss(to_onehot_y=True, softmax=True, include_background=False)
        weight = torch.tensor(ce_weight, dtype=torch.float32) if ce_weight is not None else None
        self.register_buffer("ce_weight", weight)
        self.focal_tversky = FocalTverskyLoss(
            alpha=ft_alpha, beta=ft_beta, gamma=ft_gamma, smooth=ft_smooth
        )

    def _ce(self, logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return deterministic_cross_entropy(logits, target, weight=self.ce_weight)

    def _dice_ce(self, logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return self.dice(logits, target) + self._ce(logits, target)

    @staticmethod
    def _resize_target(target: torch.Tensor, size) -> torch.Tensor:
        if target.shape[2:] == size:
            return target
        resized = F.interpolate(target.float(), size=size, mode="nearest")
        return resized.long()

    @staticmethod
    def _probability_bce(probability: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        """Mean binary cross entropy from an already-sigmoid guidance map.

        ``F.binary_cross_entropy`` refuses to run under autocast, and the
        guidance map is a probability that also feeds the channel gate, so it
        cannot be replaced by a logit-based loss. Evaluating the definition
        directly reproduces the mean-reduction form exactly. The clamp must be
        applied in float32: half precision cannot represent ``1 - 1e-6``, it
        rounds to one, and ``log(1 - p)`` would then be ``-inf``.
        """
        probability = probability.float().clamp(1e-6, 1.0 - 1e-6)
        target = target.float()
        return -(target * probability.log() + (1.0 - target) * (1.0 - probability).log()).mean()

    @staticmethod
    def _probability_dice_loss(probability: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        dims = tuple(range(2, probability.ndim))
        intersection = (probability * target).sum(dim=dims)
        denominator = probability.sum(dim=dims) + target.sum(dim=dims)
        return (1.0 - (2.0 * intersection + 1e-5) / (denominator + 1e-5)).mean()

    def forward(self, outputs, target: torch.Tensor) -> torch.Tensor:
        guidance_maps = []
        if isinstance(outputs, dict):
            main_logits = outputs["logits"]
            aux_logits = outputs.get("aux_logits", [])
            guidance_maps = outputs.get("guidance_maps", [])
        elif isinstance(outputs, (tuple, list)):
            main_logits, aux_logits = outputs[0], outputs[1]
        else:
            main_logits, aux_logits = outputs, []

        loss = main_logits.new_zeros(())
        if self.w_dice > 0.0:
            loss = loss + self.w_dice * self.dice(main_logits, target)
        if self.w_ce > 0.0:
            loss = loss + self.w_ce * self._ce(main_logits, target)
        if self.w_ft > 0.0:
            loss = loss + self.w_ft * self.focal_tversky(main_logits, target)
        for weight, aux in zip(self.aux_weights, aux_logits):
            aux_target = self._resize_target(target, aux.shape[2:])
            loss = loss + weight * self._dice_ce(aux, aux_target)
        if self.guidance_weight > 0.0:
            valid_guidance = [item for item in guidance_maps if item is not None]
            if not valid_guidance:
                raise ValueError("guidance supervision requested but the model returned no guidance maps")
            foreground = (target > 0).float()
            weighted_guidance_loss = main_logits.new_zeros(())
            normalizer = 0.0
            for scale_weight, guidance in zip(self.guidance_scale_weights, guidance_maps):
                if guidance is None:
                    continue
                supervision = self._resize_target(foreground, guidance.shape[2:]).float()
                probability = guidance.float().clamp(1e-6, 1.0 - 1e-6)
                scale_loss = self._probability_bce(probability, supervision)
                scale_loss = scale_loss + self._probability_dice_loss(probability, supervision)
                weighted_guidance_loss = weighted_guidance_loss + scale_weight * scale_loss
                normalizer += scale_weight
            loss = loss + self.guidance_weight * weighted_guidance_loss / max(normalizer, 1e-12)
        return loss


class DiceCELoss(nn.Module):
    def __init__(self, ce_weight: Optional[Sequence[float]] = None):
        super().__init__()
        self.dice = DiceLoss(to_onehot_y=True, softmax=True, include_background=False)
        weight = torch.tensor(ce_weight, dtype=torch.float32) if ce_weight is not None else None
        self.register_buffer("ce_weight", weight)

    def forward(self, logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        ce = deterministic_cross_entropy(logits, target, weight=self.ce_weight)
        return self.dice(logits, target) + ce
