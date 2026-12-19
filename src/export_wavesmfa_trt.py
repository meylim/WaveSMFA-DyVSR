import gc
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.env_utils import setup_windows_cuda_dlls

setup_windows_cuda_dlls()

import numpy as np
import tensorrt as trt
import torch
import torch.nn.functional as F

from src.models.wavesmfa_dyvsr import WaveSMFADyVSR, WaveSMFARecurrentExportWrapper



TRT_DTYPE_TO_TORCH = {
    trt.DataType.FLOAT: torch.float32,
    trt.DataType.HALF: torch.float16,
    trt.DataType.INT8: torch.int8,
    trt.DataType.INT32: torch.int32,
    trt.DataType.BOOL: torch.bool,
}




PROJECT_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_ROOT / "cache"
CKPT_PATH = PROJECT_ROOT / "weights" / "wave.pth"
OUT_JSON = CACHE_DIR / "export.json"


def psnr_tensors(a: torch.Tensor, b: torch.Tensor) -> float:
    mse = F.mse_loss(a.float().clamp(0.0, 1.0), b.float().clamp(0.0, 1.0)).item()
    return 100.0 if mse < 1e-12 else 10.0 * math.log10(1.0 / mse)


class WaveSMFATRTRunner:
    """
    Production TensorRT 11.5 FP16 recurrent runner for WaveSMFA-DyVSR (`x_t, h_prev, is_first -> out, h_t`).
    - Dedicated non-default CUDA stream
    - Persistent GPU double-buffers for `h_prev`/`h_t` and `out` reused across frames of equal shape
    - Automatic even-dimension replicate padding & exact output cropping for odd input H/W
    """

    def __init__(self, engine_path: str | Path, scale: int, dim: int = 96):
        self.engine_path = Path(engine_path)
        self.scale = int(scale)
        self.dim = int(dim)
        self.logger = trt.Logger(trt.Logger.WARNING)
        self.runtime = trt.Runtime(self.logger)
        self.engine = self.runtime.deserialize_cuda_engine(self.engine_path.read_bytes())
        if self.engine is None:
            raise RuntimeError(f"Failed to deserialize TRT engine: {self.engine_path}")
        self.context = self.engine.create_execution_context()
        self.dtypes = {}
        for i in range(self.engine.num_io_tensors):
            name = self.engine.get_tensor_name(i)
            self.dtypes[name] = TRT_DTYPE_TO_TORCH[self.engine.get_tensor_dtype(name)]
        self.stream = torch.cuda.Stream()

        self._cached_hw: tuple[int, int] | None = None
        self._h_bufs: list[torch.Tensor] | None = None
        self._h_idx: int = 0
        self._out_buf: torch.Tensor | None = None
        self._is_first_one = torch.ones((1, 1, 1, 1), device="cuda", dtype=self.dtypes["is_first"])
        self._is_first_zero = torch.zeros((1, 1, 1, 1), device="cuda", dtype=self.dtypes["is_first"])

    @torch.inference_mode()
    def reset_state(self):
        if self._h_bufs is not None:
            self._h_bufs[0].zero_()
            self._h_bufs[1].zero_()
        self._h_idx = 0

    def _ensure_buffers(self, h_pad: int, w_pad: int):
        if self._cached_hw == (h_pad, w_pad):
            return
        x_shape = (1, 3, h_pad, w_pad)
        h_shape = (1, self.dim, h_pad // 2, w_pad // 2)
        if not self.context.set_input_shape("x_t", x_shape):
            raise RuntimeError(f"set_input_shape x_t failed: {x_shape}")
        if not self.context.set_input_shape("h_prev", h_shape):
            raise RuntimeError(f"set_input_shape h_prev failed: {h_shape}")
        if not self.context.set_input_shape("is_first", (1, 1, 1, 1)):
            raise RuntimeError("set_input_shape is_first failed")

        out_shape = tuple(self.context.get_tensor_shape("out"))
        ht_shape = tuple(self.context.get_tensor_shape("h_t"))
        assert ht_shape == h_shape, f"Unexpected h_t shape {ht_shape} vs {h_shape}"

        self._h_bufs = [
            torch.zeros(h_shape, device="cuda", dtype=self.dtypes["h_prev"]),
            torch.zeros(h_shape, device="cuda", dtype=self.dtypes["h_t"]),
        ]
        self._h_idx = 0
        self._out_buf = torch.empty(out_shape, device="cuda", dtype=self.dtypes["out"])
        self._cached_hw = (h_pad, w_pad)

    @torch.inference_mode()
    def step(self, x_t: torch.Tensor, is_first: bool = False) -> torch.Tensor:
        """
        Run one video frame `x_t` of shape (1, 3, H, W) on CUDA (FP16/FP32) in [0, 1].
        Returns upscaled GPU tensor (1, 3, H*scale, W*scale) in FP16.
        """
        _, _, h, w = x_t.shape
        ph = h % 2
        pw = w % 2
        if ph or pw:
            x_in = F.pad(x_t, (0, pw, 0, ph), mode="replicate")
        else:
            x_in = x_t
        x_in = x_in.to(device="cuda", dtype=self.dtypes["x_t"]).contiguous()
        h_pad, w_pad = x_in.shape[2], x_in.shape[3]
        self._ensure_buffers(h_pad, w_pad)

        h_prev_buf = self._h_bufs[self._h_idx]
        h_next_buf = self._h_bufs[1 - self._h_idx]
        flag_buf = self._is_first_one if is_first else self._is_first_zero

        self.stream.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(self.stream):
            self.context.set_tensor_address("x_t", int(x_in.data_ptr()))
            self.context.set_tensor_address("h_prev", int(h_prev_buf.data_ptr()))
            self.context.set_tensor_address("is_first", int(flag_buf.data_ptr()))
            self.context.set_tensor_address("out", int(self._out_buf.data_ptr()))
            self.context.set_tensor_address("h_t", int(h_next_buf.data_ptr()))
            ok = self.context.execute_async_v3(stream_handle=self.stream.cuda_stream)
            if not ok:
                raise RuntimeError("TensorRT execute_async_v3 failed")
        torch.cuda.current_stream().wait_stream(self.stream)

        self._h_idx = 1 - self._h_idx
        out = self._out_buf
        if ph or pw:
            out = out[:, :, : h * self.scale, : w * self.scale]
        return out


def build_trt_fp16_engine(
    onnx_path: Path,
    engine_path: Path,
    profiles_spec: dict[str, tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]],
    workspace_gb: int = 2,
) -> float:
    t0 = time.perf_counter()
    logger = trt.Logger(trt.Logger.WARNING)
    builder = trt.Builder(logger)
    network = builder.create_network(1 << int(trt.NetworkDefinitionCreationFlag.STRONGLY_TYPED))
    parser = trt.OnnxParser(network, logger)
    if not parser.parse_from_file(str(onnx_path)):
        errs = [str(parser.get_error(i)) for i in range(parser.num_errors)]
        raise RuntimeError(f"ONNX parse failed for {onnx_path}:\n" + "\n".join(errs))

    config = builder.create_builder_config()
    config.set_memory_pool_limit(trt.MemoryPoolType.WORKSPACE, workspace_gb * (1 << 30))
    profile = builder.create_optimization_profile()
    for name, (mn, opt, mx) in profiles_spec.items():
        profile.set_shape(name, mn, opt, mx)
    config.add_optimization_profile(profile)

    serialized = builder.build_serialized_network(network, config)
    if serialized is None:
        raise RuntimeError(f"TRT 11.5 build_serialized_network failed for {onnx_path}")
    engine_path.parent.mkdir(parents=True, exist_ok=True)
    engine_path.write_bytes(bytes(serialized))
    return time.perf_counter() - t0


def benchmark_engine(runner: WaveSMFATRTRunner, cases: list[tuple[str, int, int]]) -> dict:
    results = {}
    for label, h, w in cases:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        x = torch.rand((1, 3, h, w), device="cuda", dtype=torch.float16)
        runner.reset_state()
        # Warmup
        for i in range(5):
            y = runner.step(x, is_first=(i == 0))
        torch.cuda.synchronize()
        e0 = torch.cuda.Event(enable_timing=True)
        e1 = torch.cuda.Event(enable_timing=True)
        times = []
        for _ in range(15):
            e0.record()
            y = runner.step(x, is_first=False)
            e1.record()
            torch.cuda.synchronize()
            times.append(e0.elapsed_time(e1))
        times.sort()
        med = times[len(times) // 2]
        results[label] = {
            "input_hw": [h, w],
            "output_hw": [int(y.shape[2]), int(y.shape[3])],
            "median_ms": round(med, 2),
            "fps": round(1000.0 / med, 2),
            "peak_vram_mb": round(torch.cuda.max_memory_allocated() / (1024**2), 1),
        }
        del x
    return results


def main():
    torch.cuda.set_per_process_memory_fraction(0.80, device=0)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    print(f"Loading checkpoint: {CKPT_PATH}", flush=True)
    ckpt = torch.load(CKPT_PATH, map_location="cpu", weights_only=True)
    dim, blocks, head = 96, 12, "dysample"
    step_saved = 6000

    model = WaveSMFADyVSR(dim=dim, num_blocks=blocks, plk_kernel=13, head_type=head).cuda().eval()
    model.load_state_dict(ckpt, strict=True)
    n_params_train = sum(p.numel() for p in model.parameters())

    # 1. Verify switch_to_deploy parity (use no_grad, not inference_mode, so fused_conv params are normal tensors for ONNX)
    torch.manual_seed(0)
    with torch.no_grad():
        x_t0 = torch.rand((1, 3, 128, 128), device="cuda")
        x_t1 = torch.rand((1, 3, 128, 128), device="cuda")
        y0_tr, h0_tr = model(x_t0, None, scale=2)
        y1_tr, _ = model(x_t1, h0_tr, scale=2)

        model.switch_to_deploy()
        n_params_deploy = sum(p.numel() for p in model.parameters())

        y0_dp, h0_dp = model(x_t0, None, scale=2)
        y1_dp, _ = model(x_t1, h0_dp, scale=2)
        deploy_diff = max(
            float((y0_tr - y0_dp).abs().max().item()),
            float((y1_tr - y1_dp).abs().max().item()),
        )
        print(f"switch_to_deploy parity max_abs_diff = {deploy_diff:.6e} (params {n_params_train} -> {n_params_deploy})", flush=True)
        assert deploy_diff < 5e-4, f"Deploy mismatch too high: {deploy_diff}"

        # 2. Verify WaveSMFARecurrentExportWrapper parity for both scales & is_first in {1, 0}
        wrapper_diffs = {}
        for sc in (2, 4):
            w_mod = WaveSMFARecurrentExportWrapper(model, scale=sc).cuda().eval()
            ref0, rh0 = model(x_t0, None, scale=sc)
            ref1, _ = model(x_t1, rh0, scale=sc)
            h_zero = torch.zeros_like(rh0)
            w0, wh0 = w_mod(x_t0, h_zero, torch.ones((1, 1, 1, 1), device="cuda"))
            w1, _ = w_mod(x_t1, wh0, torch.zeros((1, 1, 1, 1), device="cuda"))
            d0 = float((ref0.clamp(0.0, 1.0) - w0).abs().max().item())
            d1 = float((ref1.clamp(0.0, 1.0) - w1).abs().max().item())
            wrapper_diffs[f"x{sc}"] = {"is_first_1_max_diff": round(d0, 8), "is_first_0_max_diff": round(d1, 8)}
            print(f"Wrapper x{sc} parity: is_first=1 diff={d0:.2e}, is_first=0 diff={d1:.2e}", flush=True)
            assert d0 < 1e-5 and d1 < 1e-5, f"Wrapper mismatch for x{sc}: {d0}, {d1}"

    # Cast deployed model to FP16 for ONNX & TRT 11.5 STRONGLY_TYPED export
    model_fp16 = model.half().eval()

    report = {
        "checkpoint": str(CKPT_PATH),
        "checkpoint_step": step_saved,
        "arch": {"dim": dim, "blocks": blocks, "head": head},
        "params_train": n_params_train,
        "params_deployed": n_params_deploy,
        "deploy_max_abs_diff": deploy_diff,
        "wrapper_fp32_parity": wrapper_diffs,
        "tensorrt_version": trt.__version__,
        "engines": {},
    }

    export_specs = [
        (
            2,
            CACHE_DIR / "wave_x2_fp16.onnx",
            CACHE_DIR / "wave_x2_fp16.engine",
            (540, 960),
            {
                "x_t": ((1, 3, 540, 960), (1, 3, 1080, 1920), (1, 3, 1080, 1920)),
                "h_prev": ((1, dim, 270, 480), (1, dim, 540, 960), (1, dim, 540, 960)),
                "is_first": ((1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1)),
            },
            [("HD_720p_x2_1440p", 720, 1280), ("HD_1080p_x2_4K", 1080, 1920)],
        ),
        (
            4,
            CACHE_DIR / "wave_x4_fp16.onnx",
            CACHE_DIR / "wave_x4_fp16.engine",
            (256, 256),
            {
                "x_t": ((1, 3, 256, 256), (1, 3, 480, 720), (1, 3, 576, 960)),
                "h_prev": ((1, dim, 128, 128), (1, dim, 240, 360), (1, dim, 288, 480)),
                "is_first": ((1, 1, 1, 1), (1, 1, 1, 1), (1, 1, 1, 1)),
            },
            [("SD_360p_x4_1440p", 360, 640), ("SD_480p_x4", 480, 720), ("SD_540p_x4_4K", 540, 960)],
        ),
    ]

    for sc, onnx_path, engine_path, dummy_hw, profiles, bench_cases in export_specs:
        print(f"\n=== Exporting x{sc} ONNX FP16 -> TensorRT 11.5 STRONGLY_TYPED FP16 ===", flush=True)
        wrapper = WaveSMFARecurrentExportWrapper(model_fp16, scale=sc).cuda().half().eval()
        dh, dw = dummy_hw
        dx = torch.rand((1, 3, dh, dw), device="cuda", dtype=torch.float16)
        dhp = torch.zeros((1, dim, dh // 2, dw // 2), device="cuda", dtype=torch.float16)
        df = torch.ones((1, 1, 1, 1), device="cuda", dtype=torch.float16)

        with torch.no_grad():
            torch.onnx.export(
                wrapper,
                (dx, dhp, df),
                str(onnx_path),
                opset_version=17,
                input_names=["x_t", "h_prev", "is_first"],
                output_names=["out", "h_t"],
                dynamic_axes={
                    "x_t": {2: "h", 3: "w"},
                    "h_prev": {2: "h2", 3: "w2"},
                    "out": {2: "oh", 3: "ow"},
                    "h_t": {2: "h2", 3: "w2"},
                },
                do_constant_folding=True,
            )
        print(f"Exported ONNX: {onnx_path} ({onnx_path.stat().st_size / (1024**2):.2f} MB)", flush=True)

        build_sec = build_trt_fp16_engine(onnx_path, engine_path, profiles, workspace_gb=2)
        eng_mb = engine_path.stat().st_size / (1024**2)
        print(f"Built TRT engine: {engine_path} ({eng_mb:.2f} MB) in {build_sec:.1f}s", flush=True)

        # Verify numerical parity vs PyTorch FP16 on synthetic input (is_first=1 and is_first=0)
        runner = WaveSMFATRTRunner(engine_path, scale=sc, dim=dim)
        vx0, vx1 = dx, torch.rand_like(dx)
        with torch.inference_mode():
            h_zero = torch.zeros((1, dim, dh // 2, dw // 2), device="cuda", dtype=torch.float16)
            pt_y0, pt_h0 = wrapper(vx0, h_zero, torch.ones((1, 1, 1, 1), device="cuda", dtype=torch.float16))
            pt_y1, _ = wrapper(vx1, pt_h0, torch.zeros((1, 1, 1, 1), device="cuda", dtype=torch.float16))

            runner.reset_state()
            trt_y0 = runner.step(vx0, is_first=True).clone()
            trt_y1 = runner.step(vx1, is_first=False).clone()

        assert torch.isfinite(trt_y0).all() and torch.isfinite(trt_y1).all(), f"Non-finite TRT output for x{sc}"
        psnr0 = psnr_tensors(trt_y0, pt_y0)
        psnr1 = psnr_tensors(trt_y1, pt_y1)
        max_err0 = float((trt_y0.float() - pt_y0.float()).abs().max().item())
        max_err1 = float((trt_y1.float() - pt_y1.float()).abs().max().item())
        print(
            f"TRT vs PyTorch FP16 parity (x{sc}): is_first=1 PSNR={psnr0:.2f} dB (max_err={max_err0:.4f}) | "
            f"is_first=0 PSNR={psnr1:.2f} dB (max_err={max_err1:.4f})",
            flush=True,
        )
        assert psnr0 > 48.0 and psnr1 > 48.0, f"TRT parity below 48 dB for x{sc}: {psnr0:.2f}, {psnr1:.2f}"

        bench = benchmark_engine(runner, bench_cases)
        for k, v in bench.items():
            print(f"  Bench {k}: {v['median_ms']} ms ({v['fps']} FPS), peak VRAM={v['peak_vram_mb']} MB", flush=True)

        report["engines"][f"x{sc}"] = {
            "onnx_path": str(onnx_path),
            "engine_path": str(engine_path),
            "engine_size_mb": round(eng_mb, 2),
            "build_sec": round(build_sec, 1),
            "parity_vs_pytorch_fp16": {
                "val_hw": list(dummy_hw),
                "is_first_1_psnr_db": round(psnr0, 2),
                "is_first_0_psnr_db": round(psnr1, 2),
                "is_first_1_max_err": round(max_err0, 5),
                "is_first_0_max_err": round(max_err1, 5),
            },
            "benchmarks": bench,
        }

        del runner, wrapper, vx0, vx1, pt_y0, pt_y1, trt_y0, trt_y1
        gc.collect()
        torch.cuda.empty_cache()

    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nSaved TRT export report to {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
