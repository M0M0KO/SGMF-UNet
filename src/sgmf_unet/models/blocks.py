from __future__ import annotations

import torch
import torch.nn as nn


def _norm(channels: int) -> nn.Module:
    return nn.InstanceNorm3d(channels, affine=True)


class ConvNormAct(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, kernel_size: int = 3, stride: int = 1, dropout: float = 0.0):
        super().__init__()
        padding = kernel_size // 2
        self.conv = nn.Conv3d(in_ch, out_ch, kernel_size=kernel_size, stride=stride, padding=padding, bias=False)
        self.norm = _norm(out_ch)
        self.act = nn.LeakyReLU(negative_slope=0.01, inplace=True)
        self.drop = nn.Dropout3d(dropout) if dropout and dropout > 0 else nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.drop(self.act(self.norm(self.conv(x))))


class ResidualBlock(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, stride: int = 1, dropout: float = 0.0):
        super().__init__()
        self.conv1 = ConvNormAct(in_ch, out_ch, stride=stride, dropout=dropout)
        self.conv2 = nn.Conv3d(out_ch, out_ch, kernel_size=3, padding=1, bias=False)
        self.norm2 = _norm(out_ch)
        self.act = nn.LeakyReLU(negative_slope=0.01, inplace=True)
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv3d(in_ch, out_ch, kernel_size=1, stride=stride, bias=False),
                _norm(out_ch),
            )
        else:
            self.shortcut = nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.norm2(self.conv2(self.conv1(x)))
        return self.act(out + self.shortcut(x))


class PlainBlock(nn.Module):
    """Two convolutions without a residual/shortcut path."""

    def __init__(self, in_ch: int, out_ch: int, stride: int = 1, dropout: float = 0.0):
        super().__init__()
        self.block = nn.Sequential(
            ConvNormAct(in_ch, out_ch, stride=stride, dropout=dropout),
            ConvNormAct(out_ch, out_ch, dropout=dropout),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.block(x)


class ModalityStem(nn.Module):
    def __init__(self, widths, dropout: float = 0.0):
        super().__init__()
        self.stages = nn.ModuleList()
        in_ch = 1
        for i, width in enumerate(widths):
            stride = 1 if i == 0 else 2
            self.stages.append(ConvNormAct(in_ch, width, stride=stride, dropout=dropout))
            in_ch = width

    def forward(self, x: torch.Tensor):
        feats = []
        for stage in self.stages:
            x = stage(x)
            feats.append(x)
        return feats


class LesionAwareFusionBlock(nn.Module):
    """Spatially gate encoder features using projected multi-modal context.

    The ``prior`` layer name is retained for checkpoint compatibility. Its
    output is not directly supervised by lesion masks and should be interpreted
    as a spatial guidance map, not a calibrated lesion prior. Modality features
    are concatenated before fusion; no modality-specific softmax weights are
    produced.
    """

    def __init__(self, enc_ch: int, mod_ch: int, hidden_ratio: float = 0.85,
                 fuse_kernel: int = 3, refine: bool = False, dropout: float = 0.0):
        super().__init__()
        self.prior = nn.Conv3d(enc_ch, 1, kernel_size=3, padding=1)
        gate_in = enc_ch + mod_ch + 1
        hidden = max(8, int(round(enc_ch * hidden_ratio)))
        self.gate = nn.Sequential(
            nn.Conv3d(gate_in, hidden, kernel_size=1, bias=True),
            nn.LeakyReLU(negative_slope=0.01, inplace=True),
            nn.Conv3d(hidden, enc_ch, kernel_size=1, bias=True),
            nn.Sigmoid(),
        )
        self.fuse = ConvNormAct(enc_ch + mod_ch, enc_ch, kernel_size=fuse_kernel, dropout=dropout)
        self.refine = nn.Conv3d(enc_ch, enc_ch, kernel_size=1) if refine else None

    def forward(self, e: torch.Tensor, m: torch.Tensor):
        prior = self.prior(e)
        gate = self.gate(torch.cat([e, m, prior], dim=1))
        fused = self.fuse(torch.cat([gate * e, m], dim=1))
        if self.refine is not None:
            fused = self.refine(fused)
        return fused, prior


class UpBlock(nn.Module):
    def __init__(
        self, in_ch: int, skip_ch: int, out_ch: int, dropout: float = 0.0,
        use_residual: bool = True,
    ):
        super().__init__()
        self.up = nn.ConvTranspose3d(in_ch, out_ch, kernel_size=2, stride=2)
        block_type = ResidualBlock if use_residual else PlainBlock
        self.block = block_type(out_ch + skip_ch, out_ch, dropout=dropout)

    def forward(self, x: torch.Tensor, skip: torch.Tensor) -> torch.Tensor:
        x = self.up(x)
        if x.shape[2:] != skip.shape[2:]:
            x = nn.functional.interpolate(x, size=skip.shape[2:], mode="trilinear", align_corners=False)
        return self.block(torch.cat([x, skip], dim=1))
