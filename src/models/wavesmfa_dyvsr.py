import torch
import torch.nn as nn
import torch.nn.functional as F


class HaarDWT2D(nn.Module):
    """Lossless 2D Haar DWT: (B, 3, H, W) -> (LL: B,3,H/2,W/2), (HF: B,9,H/2,W/2)."""

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        x00 = x[:, :, 0::2, 0::2]
        x01 = x[:, :, 0::2, 1::2]
        x10 = x[:, :, 1::2, 0::2]
        x11 = x[:, :, 1::2, 1::2]
        ll = (x00 + x01 + x10 + x11) * 0.5
        lh = (x00 - x01 + x10 - x11) * 0.5
        hl = (x00 + x01 - x10 - x11) * 0.5
        hh = (x00 - x01 - x10 + x11) * 0.5
        return ll, torch.cat([lh, hl, hh], dim=1)


class RepConv3x3(nn.Module):
    """Structural re-parameterization block (Conv3x3 + Conv1x1 + Identity) fusing into one Conv3x3 at deploy."""

    def __init__(self, channels: int):
        super().__init__()
        self.channels = channels
        self.deployed = False
        self.conv3x3 = nn.Conv2d(channels, channels, 3, padding=1)
        self.conv1x1 = nn.Conv2d(channels, channels, 1)
        self.fused_conv: nn.Conv2d | None = None

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.deployed and self.fused_conv is not None:
            return self.fused_conv(x)
        return self.conv3x3(x) + self.conv1x1(x) + x

    @torch.no_grad()
    def switch_to_deploy(self):
        if self.deployed:
            return
        w3 = self.conv3x3.weight.data.clone()
        b3 = self.conv3x3.bias.data.clone()
        w1 = self.conv1x1.weight.data
        b1 = self.conv1x1.bias.data

        w_fused = w3
        w_fused[:, :, 1, 1] += w1[:, :, 0, 0]
        eye = torch.eye(self.channels, device=w3.device, dtype=w3.dtype)
        w_fused[:, :, 1, 1] += eye
        b_fused = b3 + b1

        self.fused_conv = nn.Conv2d(self.channels, self.channels, 3, padding=1).to(
            device=w3.device, dtype=w3.dtype
        )
        self.fused_conv.weight.data.copy_(w_fused)
        self.fused_conv.bias.data.copy_(b_fused)
        del self.conv3x3
        del self.conv1x1
        self.deployed = True


class DySample(nn.Module):
    """ICCV 2023 DySample (style='lp', dynamic scope factor) for adaptive reconstruction of anime edges."""

    def __init__(self, in_channels: int, scale: int = 2, groups: int = 4):
        super().__init__()
        assert in_channels >= groups and in_channels % groups == 0
        self.scale = scale
        self.groups = groups
        out_ch = 2 * groups * scale * scale
        self.offset = nn.Conv2d(in_channels, out_ch, 1)
        self.scope = nn.Conv2d(in_channels, out_ch, 1)
        nn.init.zeros_(self.offset.weight)
        nn.init.zeros_(self.offset.bias)
        nn.init.zeros_(self.scope.weight)
        nn.init.zeros_(self.scope.bias)

        # Register sub-pixel init grid offsets
        h = torch.arange(scale, dtype=torch.float32) + 0.5
        h = h / scale - 0.5
        yy, xx = torch.meshgrid(h, h, indexing="ij")
        init_pos = torch.stack([xx, yy], dim=0).reshape(1, 2, scale * scale, 1, 1)
        init_pos = init_pos.repeat(1, groups, 1, 1, 1).reshape(1, 2 * groups * scale * scale, 1, 1)
        self.register_buffer("init_pos", init_pos, persistent=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, C, H, W = x.shape
        s = self.scale
        offset = self.offset(x) * (0.25 * torch.sigmoid(self.scope(x))) + self.init_pos.to(x.dtype)
        # (B, 2*G*s*s, H, W) -> (B, 2*G, s*H, s*W)
        offset = F.pixel_shuffle(offset, s)
        offset = offset.view(B, self.groups, 2, s * H, s * W)

        # Dynamic-shape ONNX-safe base normalized coordinates in [-1, 1] cast strictly to x.dtype
        oh = s * H
        ow = s * W
        yy = (torch.arange(oh, device=x.device, dtype=torch.float32) + 0.5) * (2.0 / oh) - 1.0
        xx = (torch.arange(ow, device=x.device, dtype=torch.float32) + 0.5) * (2.0 / ow) - 1.0
        gy, gx = torch.meshgrid(yy, xx, indexing="ij")
        base_grid = torch.stack([gx, gy], dim=0)[None, None, ...].to(x.dtype)

        ox = offset[:, :, 0:1, :, :] * (2.0 / W)
        oy = offset[:, :, 1:2, :, :] * (2.0 / H)
        offset_norm = torch.cat([ox, oy], dim=2).to(x.dtype)
        coords = (base_grid + offset_norm).permute(0, 1, 3, 4, 2).reshape(B * self.groups, oh, ow, 2).to(x.dtype)

        x_g = x.reshape(B * self.groups, C // self.groups, H, W)
        out = F.grid_sample(x_g, coords, mode="bilinear", padding_mode="border", align_corners=False)
        return out.reshape(B, C, oh, ow)


class WaveSMFARealPLKBlock(nn.Module):
    """Hybrid SMFANet (EASA global + PCFN) + RealPLKSR (Partial Large Kernel + GroupNorm4 + Mish) + RepConv3x3."""

    def __init__(self, dim: int = 64, plk_kernel: int = 13):
        super().__init__()
        self.dim = dim
        self.half_dim = dim // 2
        self.plk_dim = self.half_dim // 2

        self.norm1 = nn.GroupNorm(4, dim)
        # Global EASA branch (SMFANet)
        self.easa_pool = nn.AvgPool2d(kernel_size=4, stride=4)
        self.easa_dw = nn.Conv2d(self.half_dim, self.half_dim, 3, padding=1, groups=self.half_dim)
        self.easa_pw = nn.Conv2d(self.half_dim, self.half_dim, 1)

        # Local RealPLK + RepEdge branch
        self.plk_conv = nn.Conv2d(
            self.plk_dim, self.plk_dim, plk_kernel, padding=plk_kernel // 2, groups=self.plk_dim
        )
        self.rep_edge = RepConv3x3(self.half_dim - self.plk_dim)
        self.local_pw = nn.Conv2d(self.half_dim, self.half_dim, 1)

        self.fuse_pw = nn.Conv2d(dim, dim, 1)
        self.gamma1 = nn.Parameter(torch.full((1, dim, 1, 1), 0.1))

        # PCFN channel mixer (SMFANet + RealPLKSR Mish)
        self.norm2 = nn.GroupNorm(4, dim)
        self.pcfn_in = nn.Conv2d(dim, dim * 2, 1)
        self.pcfn_dw = nn.Conv2d(dim, dim, 3, padding=1, groups=dim)
        self.pcfn_out = nn.Conv2d(dim * 2, dim, 1)
        self.act = nn.Mish()
        self.gamma2 = nn.Parameter(torch.full((1, dim, 1, 1), 0.1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h, w = x.shape[2], x.shape[3]
        y = self.norm1(x)
        x_g, x_l = torch.split(y, [self.half_dim, self.half_dim], dim=1)

        # EASA global context modulation (safe when h or w < 4 via pad)
        if h >= 4 and w >= 4:
            ctx = self.easa_pw(self.easa_dw(self.easa_pool(x_g)))
            ctx = F.interpolate(ctx, size=(h, w), mode="bilinear", align_corners=False)
        else:
            ctx = self.easa_pw(self.easa_dw(x_g))
        y_g = x_g * torch.sigmoid(ctx)

        # Local RealPLK + RepEdge
        xl_plk, xl_rep = torch.split(x_l, [self.plk_dim, self.half_dim - self.plk_dim], dim=1)
        y_l = self.local_pw(torch.cat([self.plk_conv(xl_plk), self.rep_edge(xl_rep)], dim=1))

        x = x + self.gamma1 * self.fuse_pw(torch.cat([y_g, y_l], dim=1))

        # PCFN
        z = self.act(self.pcfn_in(self.norm2(x)))
        z1, z2 = torch.split(z, [self.dim, self.dim], dim=1)
        z = self.pcfn_out(torch.cat([self.pcfn_dw(z1), z2], dim=1))
        return x + self.gamma2 * z

    def switch_to_deploy(self):
        self.rep_edge.switch_to_deploy()


class TemporalGateFusion(nn.Module):
    """NanoVSR + MIA-VSR inspired additive/convex recurrent temporal gate (zero channel doubling)."""

    def __init__(self, dim: int = 64):
        super().__init__()
        self.dw = nn.Conv2d(dim * 2, dim * 2, 3, padding=1, groups=dim * 2)
        self.act = nn.GELU()
        self.pw = nn.Conv2d(dim * 2, dim, 1)
        # Initialize bias positively so at start of training gate favors current frame (~0.73)
        nn.init.constant_(self.pw.bias, 1.0)

    def forward(self, feat_t: torch.Tensor, h_prev: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        diff = feat_t - h_prev
        gate = torch.sigmoid(self.pw(self.act(self.dw(torch.cat([diff, diff.abs()], dim=1)))))
        fused = gate * feat_t + (1.0 - gate) * h_prev
        return fused, gate


class WaveSMFAEncoder(nn.Module):
    """Shared WaveSMFA-RealPLK Video Encoder operating in Haar DWT space (H/2, W/2)."""

    def __init__(self, dim: int = 64, num_blocks: int = 8, plk_kernel: int = 13):
        super().__init__()
        self.dim = dim
        self.dwt = HaarDWT2D()
        c_ll = (dim * 3) // 8  # 24 for dim=64
        c_hf = dim - c_ll      # 40 for dim=64
        self.enc_ll = nn.Conv2d(3, c_ll, 3, padding=1)
        self.enc_hf = nn.Conv2d(9, c_hf, 3, padding=1)
        self.stem_act = nn.Mish()
        self.temporal_gate = TemporalGateFusion(dim)
        self.blocks = nn.ModuleList([WaveSMFARealPLKBlock(dim=dim, plk_kernel=plk_kernel) for _ in range(num_blocks)])
        self.body_conv = nn.Conv2d(dim, dim, 3, padding=1)

    def pad_even(self, x: torch.Tensor) -> tuple[torch.Tensor, int, int]:
        h, w = x.shape[2], x.shape[3]
        ph = h % 2
        pw = w % 2
        if ph or pw:
            x = F.pad(x, (0, pw, 0, ph), mode="replicate")
        return x, ph, pw

    def forward(
        self, x_t: torch.Tensor, h_prev: torch.Tensor | None = None
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        ll, hf = self.dwt(x_t)
        feat = self.stem_act(torch.cat([self.enc_ll(ll), self.enc_hf(hf)], dim=1))
        if h_prev is None:
            gate = torch.ones_like(feat)
            fused = feat
        else:
            fused, gate = self.temporal_gate(feat, h_prev)

        y = fused
        for blk in self.blocks:
            y = blk(y)
        h_t = fused + self.body_conv(y)
        return h_t, gate, feat

    @torch.inference_mode()
    def forward_sparse(
        self, x_t: torch.Tensor, h_prev: torch.Tensor | None, block_thresh: float = 0.15, block_sz: int = 8
    ) -> tuple[torch.Tensor, float]:
        """Dynamic block-sparse execution skipping deep body on static 8x8 DWT (16x16 LR) blocks."""
        ll, hf = self.dwt(x_t)
        feat = self.stem_act(torch.cat([self.enc_ll(ll), self.enc_hf(hf)], dim=1))
        if h_prev is None:
            y = feat
            for blk in self.blocks:
                y = blk(y)
            return feat + self.body_conv(y), 1.0

        fused, gate = self.temporal_gate(feat, h_prev)
        B, C, H2, W2 = fused.shape
        # Pool gate into block_sz x block_sz DWT tiles
        g_blk = F.avg_pool2d(gate.mean(dim=1, keepdim=True), kernel_size=block_sz, stride=block_sz)
        active_mask = g_blk > block_thresh
        active_ratio = float(active_mask.float().mean().item())
        if active_ratio >= 0.50 or B != 1:
            y = fused
            for blk in self.blocks:
                y = blk(y)
            return fused + self.body_conv(y), active_ratio

        if active_ratio == 0.0:
            return h_prev, 0.0

        # Pack active tiles with 4-px DWT halo (=8 LR px) into a dense mini-batch
        pad = 4
        coords = active_mask[0, 0].nonzero(as_tuple=False)  # (N, 2)
        fused_pad = F.pad(fused, (pad, pad, pad, pad), mode="replicate")
        patches = []
        for by, bx in coords:
            y0, x0 = int(by) * block_sz, int(bx) * block_sz
            patches.append(fused_pad[:, :, y0 : y0 + block_sz + 2 * pad, x0 : x0 + block_sz + 2 * pad])
        batch = torch.cat(patches, dim=0)
        y = batch
        for blk in self.blocks:
            y = blk(y)
        y = batch + self.body_conv(y)
        y_core = y[:, :, pad : pad + block_sz, pad : pad + block_sz]

        out = h_prev.clone()
        for idx, (by, bx) in enumerate(coords):
            y0, x0 = int(by) * block_sz, int(bx) * block_sz
            out[0, :, y0 : y0 + block_sz, x0 : x0 + block_sz] = y_core[idx]
        return out, active_ratio

    def switch_to_deploy(self):
        for blk in self.blocks:
            blk.switch_to_deploy()


class PixelShuffleHeadX2(nn.Module):
    """DWT (H/2, W/2) -> HR x2 (2H, 2W) via PixelShuffle(4) (ZERO full-res convs!)."""

    def __init__(self, dim: int = 64):
        super().__init__()
        self.conv = nn.Conv2d(dim, 3 * 16, 3, padding=1)
        self.ps = nn.PixelShuffle(4)

    def forward(self, feat: torch.Tensor, x_lr: torch.Tensor) -> torch.Tensor:
        base = F.interpolate(x_lr, scale_factor=2, mode="bilinear", align_corners=False)
        return base + self.ps(self.conv(feat))


class PixelShuffleHeadX4(nn.Module):
    """DWT (H/2, W/2) -> LR (H, W) via PS(2) -> HR x4 (4H, 4W) via PS(4) (ZERO 4K/8K convs!)."""

    def __init__(self, dim: int = 64, mid_dim: int = 32):
        super().__init__()
        self.up1 = nn.Sequential(nn.Conv2d(dim, mid_dim * 4, 3, padding=1), nn.PixelShuffle(2), nn.Mish())
        self.up2 = nn.Sequential(nn.Conv2d(mid_dim, 3 * 16, 3, padding=1), nn.PixelShuffle(4))

    def forward(self, feat: torch.Tensor, x_lr: torch.Tensor) -> torch.Tensor:
        base = F.interpolate(x_lr, scale_factor=4, mode="bilinear", align_corners=False)
        return base + self.up2(self.up1(feat))


class DySampleHeadX2(nn.Module):
    """DWT (H/2, W/2) -> HR x2 (2H, 2W) using ICCV 2023 DySample."""

    def __init__(self, dim: int = 64, dy_ch: int = 16):
        super().__init__()
        self.proj = nn.Conv2d(dim, dy_ch, 1)
        self.dy = DySample(dy_ch, scale=4, groups=4)
        self.out_conv = nn.Conv2d(dy_ch, 3, 1)

    def forward(self, feat: torch.Tensor, x_lr: torch.Tensor) -> torch.Tensor:
        base = F.interpolate(x_lr, scale_factor=2, mode="bilinear", align_corners=False)
        return base + self.out_conv(self.dy(self.proj(feat)))


class DySampleHeadX4(nn.Module):
    """DWT (H/2, W/2) -> LR (H, W) -> HR x4 (4H, 4W) using ICCV 2023 DySample."""

    def __init__(self, dim: int = 64, dy_ch: int = 16):
        super().__init__()
        self.dy1 = DySample(dim, scale=2, groups=4)
        self.mid = nn.Sequential(nn.Conv2d(dim, dy_ch, 3, padding=1), nn.Mish())
        self.dy2 = DySample(dy_ch, scale=4, groups=4)
        self.out_conv = nn.Conv2d(dy_ch, 3, 1)

    def forward(self, feat: torch.Tensor, x_lr: torch.Tensor) -> torch.Tensor:
        base = F.interpolate(x_lr, scale_factor=4, mode="bilinear", align_corners=False)
        return base + self.out_conv(self.dy2(self.mid(self.dy1(feat))))


class WaveSMFADyVSR(nn.Module):
    """
    Dual-scale (x2 HD & x4 SD) Video Anime SR fusing:
      Haar DWT + SMFANet (EASA/PCFN) + RealPLKSR (PLK/GN4/Mish) + RepConv3x3 + MIA/NanoVSR Temporal Gate.
    """

    def __init__(
        self,
        dim: int = 64,
        num_blocks: int = 8,
        plk_kernel: int = 13,
        head_type: str = "pixelshuffle",
    ):
        super().__init__()
        assert head_type in ("pixelshuffle", "dysample")
        self.head_type = head_type
        self.encoder = WaveSMFAEncoder(dim=dim, num_blocks=num_blocks, plk_kernel=plk_kernel)
        if head_type == "pixelshuffle":
            self.head_x2 = PixelShuffleHeadX2(dim=dim)
            self.head_x4 = PixelShuffleHeadX4(dim=dim, mid_dim=max(32, dim // 2))
        else:
            dy_ch = max(16, (dim // 4 // 4) * 4)
            self.head_x2 = DySampleHeadX2(dim=dim, dy_ch=dy_ch)
            self.head_x4 = DySampleHeadX4(dim=dim, dy_ch=dy_ch)

    def forward(
        self,
        x_t: torch.Tensor,
        h_prev: torch.Tensor | None = None,
        scale: int = 2,
        return_gate: bool = False,
    ):
        if scale not in (2, 4):
            raise ValueError("Wave supports 2x and 4x")
        x_pad, ph, pw = self.encoder.pad_even(x_t)
        h_t, gate, _ = self.encoder(x_pad, h_prev)
        out = self.head_x2(h_t, x_pad) if scale == 2 else self.head_x4(h_t, x_pad)
        if ph:
            out = out[:, :, : -ph * scale, :]
        if pw:
            out = out[:, :, :, : -pw * scale]
        if return_gate:
            return out, h_t, gate
        return out, h_t

    def switch_to_deploy(self):
        self.encoder.switch_to_deploy()


class WaveSMFAExportWrapper(nn.Module):
    """Static-signature wrapper `(x_t, h_prev) -> (out, h_t)` for clean ONNX & TensorRT 11.5 export."""

    def __init__(self, model: WaveSMFADyVSR, scale: int = 2):
        super().__init__()
        self.model = model
        self.scale = scale

    def forward(self, x_t: torch.Tensor, h_prev: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h_t, _, _ = self.model.encoder(x_t, h_prev)
        out = self.model.head_x2(h_t, x_t) if self.scale == 2 else self.model.head_x4(h_t, x_t)
        return out, h_t


class WaveSMFARecurrentExportWrapper(nn.Module):
    """
    Exact recurrent TensorRT 11.5 FP16 export wrapper `(x_t, h_prev, is_first) -> (out, h_t)`.
    - When `is_first == 1.0` (frame 0 or scene cut): matches `h_prev=None` bit-exactly.
    - When `is_first == 0.0` (consecutive frames): applies exact `temporal_gate(feat, h_prev)`.
    """

    def __init__(self, model: WaveSMFADyVSR, scale: int = 2):
        super().__init__()
        self.model = model
        self.scale = scale

    def forward(
        self, x_t: torch.Tensor, h_prev: torch.Tensor, is_first: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        enc = self.model.encoder
        ll, hf = enc.dwt(x_t)
        feat = enc.stem_act(torch.cat([enc.enc_ll(ll), enc.enc_hf(hf)], dim=1))
        fused_rec, _ = enc.temporal_gate(feat, h_prev)
        one = torch.ones_like(is_first)
        fused = is_first * feat + (one - is_first) * fused_rec
        y = fused
        for blk in enc.blocks:
            y = blk(y)
        h_t = fused + enc.body_conv(y)
        out = self.model.head_x2(h_t, x_t) if self.scale == 2 else self.model.head_x4(h_t, x_t)
        return out.clamp(0.0, 1.0), h_t
