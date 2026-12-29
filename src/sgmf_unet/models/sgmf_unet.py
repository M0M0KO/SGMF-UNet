"""Canonical Spatially Guided Multimodal Feature Fusion U-Net.

Modality weighting and spatial guidance are deliberately separate mechanisms:
each scale produces voxelwise modality-weight maps and an independently
predicted spatial guidance map. The latter may be supervised by a downsampled
lesion mask through :class:`CompositeLoss`.
"""

from __future__ import annotations

from typing import Sequence

import torch
import torch.nn as nn

from .blocks import ConvNormAct, ModalityStem, PlainBlock, ResidualBlock, UpBlock


class ScaleWiseGuidedFusion(nn.Module):
    def __init__(
        self,
        encoder_channels: int,
        modality_channels: int,
        n_modalities: int,
        hidden_ratio: float = 0.5,
        dropout: float = 0.0,
        use_modality_weighting: bool = True,
        use_spatial_guidance: bool = True,
        fusion_mode: str = "weighted",
    ) -> None:
        super().__init__()
        self.n_modalities = n_modalities
        self.use_modality_weighting = use_modality_weighting
        self.use_spatial_guidance = use_spatial_guidance
        if fusion_mode not in {"weighted", "concatenation"}:
            raise ValueError("fusion_mode must be weighted or concatenation")
        self.fusion_mode = fusion_mode
        self.projections = nn.ModuleList(
            ConvNormAct(modality_channels, encoder_channels, kernel_size=1, dropout=dropout)
            for _ in range(n_modalities)
        )
        if use_modality_weighting:
            hidden = max(8, int(round(encoder_channels * hidden_ratio)))
            self.scorers = nn.ModuleList(
                nn.Sequential(
                    nn.Conv3d(2 * encoder_channels, hidden, kernel_size=1),
                    nn.LeakyReLU(negative_slope=0.01, inplace=True),
                    nn.Conv3d(hidden, 1, kernel_size=1),
                )
                for _ in range(n_modalities)
            )
        else:
            self.scorers = None
        self.concat_projection = (
            ConvNormAct(n_modalities * encoder_channels, encoder_channels, kernel_size=1, dropout=dropout)
            if fusion_mode == "concatenation"
            else None
        )
        if use_spatial_guidance:
            hidden = max(8, int(round(encoder_channels * hidden_ratio)))
            self.guidance = nn.Sequential(
                nn.Conv3d(2 * encoder_channels, hidden, kernel_size=3, padding=1),
                nn.LeakyReLU(negative_slope=0.01, inplace=True),
                nn.Conv3d(hidden, 1, kernel_size=1),
                nn.Sigmoid(),
            )
        else:
            self.guidance = None
        gate_inputs = 2 * encoder_channels + (1 if use_spatial_guidance else 0)
        gate_hidden = max(8, int(round(encoder_channels * hidden_ratio)))
        self.gate = nn.Sequential(
            nn.Conv3d(gate_inputs, gate_hidden, kernel_size=1),
            nn.LeakyReLU(negative_slope=0.01, inplace=True),
            nn.Conv3d(gate_hidden, encoder_channels, kernel_size=1),
            nn.Sigmoid(),
        )
        self.fuse = ConvNormAct(2 * encoder_channels, encoder_channels, dropout=dropout)

    @staticmethod
    def _masked_softmax(scores: torch.Tensor, available: torch.Tensor) -> torch.Tensor:
        if scores.ndim != 5 or available.ndim != 2 or scores.shape[:2] != available.shape:
            raise ValueError("scores must be [B,M,D,H,W] and availability must be [B,M]")
        if torch.any(available.sum(dim=1) == 0):
            raise ValueError("masked softmax requires at least one available modality")
        broadcast_available = available[:, :, None, None, None]
        masked = scores.masked_fill(~broadcast_available, torch.finfo(scores.dtype).min)
        weights = torch.softmax(masked, dim=1)
        return weights * broadcast_available.to(dtype=weights.dtype)

    def forward(
        self,
        encoder: torch.Tensor,
        modality_features: Sequence[torch.Tensor],
        available: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor | None, torch.Tensor | None, torch.Tensor]:
        if len(modality_features) != self.n_modalities:
            raise ValueError("one feature tensor is required for each modality")
        projected = [
            projection(feature) * available[:, index : index + 1, None, None, None].to(feature.dtype)
            for index, (projection, feature) in enumerate(zip(self.projections, modality_features))
        ]
        if self.concat_projection is not None:
            weights = None
            context = self.concat_projection(torch.cat(projected, dim=1))
        elif self.scorers is not None:
            scores = torch.cat(
                [scorer(torch.cat([encoder, feature], dim=1)) for scorer, feature in zip(self.scorers, projected)],
                dim=1,
            )
            weights = self._masked_softmax(scores, available)
        else:
            weights = available.to(dtype=encoder.dtype)
            weights = weights / weights.sum(dim=1, keepdim=True).clamp_min(1.0)
            weights = weights[:, :, None, None, None].expand(
                -1, -1, *encoder.shape[2:]
            )
        if self.concat_projection is None:
            weighted = [
                feature * weights[:, index : index + 1]
                for index, feature in enumerate(projected)
            ]
            context = torch.stack(weighted, dim=0).sum(dim=0)
        guidance = self.guidance(torch.cat([encoder, context], dim=1)) if self.guidance is not None else None
        gate_input = torch.cat(
            [encoder, context, guidance] if guidance is not None else [encoder, context], dim=1
        )
        channel_gate = self.gate(gate_input)
        guided_encoder = encoder * channel_gate
        return self.fuse(torch.cat([guided_encoder, context], dim=1)), guidance, weights, channel_gate


class SGMFUNet(nn.Module):
    """Five-scale SGMF-UNet with distinct weighting, guidance and channel gates."""

    def __init__(
        self,
        in_modalities: int = 3,
        out_channels: int = 2,
        enc_channels: Sequence[int] = (32, 64, 128, 256, 384),
        mod_channels: Sequence[int] = (12, 24, 48, 80, 80),
        hidden_ratio: float = 0.5,
        dropout: float = 0.03,
        deep_supervision: bool = True,
        use_modality_weighting: bool = True,
        use_spatial_guidance: bool = True,
        use_residual_blocks: bool = True,
        fusion_mode: str = "weighted",
    ) -> None:
        super().__init__()
        if len(enc_channels) != 5 or len(mod_channels) != 5:
            raise ValueError("SGMF-UNet requires exactly five encoder and modality scales")
        if len(enc_channels) != len(mod_channels):
            raise ValueError("enc_channels and mod_channels must have equal lengths")
        self.in_modalities = in_modalities
        self.deep_supervision = deep_supervision
        self.use_residual_blocks = use_residual_blocks
        self.fusion_mode = fusion_mode
        self.stems = nn.ModuleList(ModalityStem(mod_channels, dropout) for _ in range(in_modalities))
        self.encoders = nn.ModuleList()
        self.fusions = nn.ModuleList()
        previous = in_modalities
        for index, (encoder_width, modality_width) in enumerate(zip(enc_channels, mod_channels)):
            encoder_type = ResidualBlock if use_residual_blocks else PlainBlock
            self.encoders.append(encoder_type(previous, encoder_width, stride=1 if index == 0 else 2, dropout=dropout))
            self.fusions.append(
                ScaleWiseGuidedFusion(
                    encoder_width,
                    modality_width,
                    in_modalities,
                    hidden_ratio,
                    dropout,
                    use_modality_weighting,
                    use_spatial_guidance,
                    fusion_mode,
                )
            )
            previous = encoder_width
        decoder_widths = list(reversed(enc_channels[:-1]))
        self.decoders = nn.ModuleList()
        previous = enc_channels[-1]
        for width in decoder_widths:
            self.decoders.append(UpBlock(previous, width, width, dropout, use_residual=use_residual_blocks))
            previous = width
        self.head = nn.Conv3d(enc_channels[0], out_channels, 1)
        self.aux_heads = (
            nn.ModuleList([nn.Conv3d(decoder_widths[1], out_channels, 1), nn.Conv3d(decoder_widths[2], out_channels, 1)])
            if deep_supervision
            else None
        )

    def forward(
        self, x: torch.Tensor, modality_available_mask: torch.Tensor | None = None
    ) -> dict[str, object]:
        if x.ndim != 5 or x.shape[1] != self.in_modalities:
            raise ValueError(f"expected [B,{self.in_modalities},D,H,W] input")
        if modality_available_mask is None:
            modality_available_mask = torch.ones(
                (x.shape[0], self.in_modalities), dtype=torch.bool, device=x.device
            )
        else:
            modality_available_mask = modality_available_mask.to(device=x.device, dtype=torch.bool)
        if tuple(modality_available_mask.shape) != (x.shape[0], self.in_modalities):
            raise ValueError("modality_available_mask must have shape [batch, modalities]")
        if torch.any(modality_available_mask.sum(dim=1) == 0):
            raise ValueError("each subject must retain at least one available modality")
        x = x * modality_available_mask.to(x.dtype).view(x.shape[0], self.in_modalities, 1, 1, 1)
        modality_pyramids = [stem(x[:, index : index + 1]) for index, stem in enumerate(self.stems)]
        fused_features, guidance_maps, modality_weights, channel_gates = [], [], [], []
        encoder = x
        for scale, (encoder_block, fusion) in enumerate(zip(self.encoders, self.fusions)):
            encoder = encoder_block(encoder)
            scale_modalities = [pyramid[scale] for pyramid in modality_pyramids]
            encoder, guidance, weights, channel_gate = fusion(
                encoder, scale_modalities, modality_available_mask
            )
            fused_features.append(encoder)
            guidance_maps.append(guidance)
            modality_weights.append(weights)
            channel_gates.append(channel_gate)
        decoder = fused_features[-1]
        auxiliary_logits = []
        for index, (block, skip) in enumerate(zip(self.decoders, reversed(fused_features[:-1]))):
            decoder = block(decoder, skip)
            if self.aux_heads is not None and index == 1:
                auxiliary_logits.append(self.aux_heads[0](decoder))
            if self.aux_heads is not None and index == 2:
                auxiliary_logits.append(self.aux_heads[1](decoder))
        return {
            "logits": self.head(decoder),
            "aux_logits": auxiliary_logits,
            "guidance_maps": guidance_maps,
            "modality_weights": modality_weights,
            "channel_gates": channel_gates,
            "modality_available_mask": modality_available_mask,
        }


def build_sgmf_unet(config: dict) -> SGMFUNet:
    cfg = config["model"]
    return SGMFUNet(
        in_modalities=cfg["in_modalities"],
        out_channels=cfg["out_channels"],
        enc_channels=tuple(cfg["enc_channels"]),
        mod_channels=tuple(cfg["mod_channels"]),
        hidden_ratio=cfg["hidden_ratio"],
        dropout=cfg["dropout"],
        deep_supervision=cfg["deep_supervision"],
        use_modality_weighting=cfg["use_modality_weighting"],
        use_spatial_guidance=cfg["use_spatial_guidance"],
        use_residual_blocks=cfg["use_residual_blocks"],
        fusion_mode=cfg["fusion_mode"],
    )
