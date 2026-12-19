import argparse
import json
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.env_utils import setup_windows_cuda_dlls

setup_windows_cuda_dlls()

import av
from av.video.reformatter import ColorRange, Colorspace
import cv2
import imageio_ffmpeg
import numpy as np
from PIL import Image
import torch

from src.export_wavesmfa_trt import WaveSMFATRTRunner

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


def resolve_input_path(input_arg: str, input_match: str) -> Path:
    if input_arg:
        p = Path(input_arg)
        if not p.is_absolute():
            p = PROJECT_ROOT / p
        if not p.exists():
            raise FileNotFoundError(f"Input file not found: {p}")
        return p
    if input_match:
        needle = input_match.lower()
        matches = [p for p in sorted(DATA_DIR.iterdir()) if p.is_file() and needle in p.name.lower()]
        if len(matches) == 0:
            raise FileNotFoundError(f"No file matching '{input_match}' in {DATA_DIR}")
        if len(matches) > 1:
            raise RuntimeError(f"Multiple files match '{input_match}': {[m.name for m in matches]}")
        return matches[0]
    raise ValueError("Provide either --input or --input_match")


def save_preview_crop(lr_u8: np.ndarray, sr_u8: np.ndarray, out_path: Path, crop_sz: int = 512):
    """Pick a high-edge 1:1 crop of size crop_sz x crop_sz and save side-by-side Bicubic | WaveSMFA TRT FP16."""
    H, W, _ = sr_u8.shape
    cs = min(crop_sz, H, W)
    bic_u8 = cv2.resize(lr_u8, (W, H), interpolation=cv2.INTER_CUBIC)

    # Evaluate a 3x3 grid of interior candidate patches and pick richest anime line-art edge density
    best_sc, best_yx = -1.0, ((H - cs) // 2, (W - cs) // 2)
    for ry in (0.25, 0.5, 0.75):
        for rx in (0.25, 0.5, 0.75):
            y0 = int(np.clip(round(ry * H - cs / 2), 0, H - cs))
            x0 = int(np.clip(round(rx * W - cs / 2), 0, W - cs))
            patch = sr_u8[y0 : y0 + cs, x0 : x0 + cs]
            gray = cv2.cvtColor(patch, cv2.COLOR_RGB2GRAY)
            gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
            gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
            sc = float(np.hypot(gx, gy).mean())
            if sc > best_sc:
                best_sc, best_yx = sc, (y0, x0)

    y0, x0 = best_yx
    left = bic_u8[y0 : y0 + cs, x0 : x0 + cs]
    right = sr_u8[y0 : y0 + cs, x0 : x0 + cs]
    sep = np.full((cs, 4, 3), 255, dtype=np.uint8)
    strip = np.concatenate([left, sep, right], axis=1)
    if out_path.exists():
        raise FileExistsError(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(strip).save(out_path)


def inspect_video_file(path: Path) -> dict:
    with av.open(str(path)) as c:
        dur = float(c.duration / av.time_base) if c.duration else 0.0
        v_info = None
        n_audio, n_sub, n_attach = 0, 0, 0
        for s in c.streams:
            if s.type == "video" and v_info is None:
                cc = s.codec_context
                v_info = {
                    "codec": cc.name,
                    "width": int(cc.width),
                    "height": int(cc.height),
                    "pix_fmt": cc.pix_fmt,
                    "fps": str(s.average_rate),
                    "colorspace": int(cc.colorspace),
                    "color_primaries": int(cc.color_primaries),
                    "color_trc": int(cc.color_trc),
                    "color_range": int(cc.color_range),
                }
            elif s.type == "audio":
                n_audio += 1
            elif s.type == "subtitle":
                n_sub += 1
            elif s.type == "attachment":
                n_attach += 1
    return {
        "path": str(path),
        "size_mb": round(path.stat().st_size / (1024**2), 2),
        "duration_sec": round(dur, 2),
        "video": v_info,
        "audio_streams": n_audio,
        "subtitle_streams": n_sub,
        "attachment_streams": n_attach,
    }


def run_upscale(args):
    torch.cuda.set_per_process_memory_fraction(0.80, device=0)
    in_path = resolve_input_path(args.input, args.input_match)
    out_path = Path(args.output)
    if not out_path.is_absolute():
        out_path = PROJECT_ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)

    engine_path = Path(args.engine)
    if not engine_path.is_absolute():
        engine_path = PROJECT_ROOT / engine_path

    in_meta = inspect_video_file(in_path)
    in_w = in_meta["video"]["width"]
    in_h = in_meta["video"]["height"]
    out_w = in_w * args.scale
    out_h = in_h * args.scale
    src_dur = in_meta["duration_sec"]
    target_dur = args.duration_sec if args.duration_sec > 0.0 else max(0.0, src_dur - args.start_sec)

    print(
        f"Input: {in_path.name} ({in_w}x{in_h}, dur={src_dur:.2f}s, "
        f"A={in_meta['audio_streams']} S={in_meta['subtitle_streams']} T={in_meta['attachment_streams']})",
        flush=True,
    )
    print(
        f"Target: {out_path.name} ({out_w}x{out_h}, scale=x{args.scale}, "
        f"start={args.start_sec:.1f}s, dur={target_dur:.1f}s, "
        f"dedup={args.dedup_thresh}, local_dedup={args.dedup_local_thresh}, cq={args.cq})",
        flush=True,
    )

    if engine_path.name in ("wave_x2_fp16.engine", "wave_x4_fp16.engine") and engine_path.name != f"wave_x{args.scale}_fp16.engine":
        raise ValueError("Select the engine matching --scale")
    runner = WaveSMFATRTRunner(engine_path, scale=args.scale, dim=96)
    tmp_mkv = out_path.with_suffix(".tmp_video.mkv")
    if tmp_mkv.exists():
        raise FileExistsError(tmp_mkv)

    preview_targets = [0.20 * target_dur, 0.50 * target_dur, 0.80 * target_dur] if (args.preview_dir and target_dur > 0) else []
    preview_saved = []
    preview_idx = 0
    preview_dir = Path(args.preview_dir) if args.preview_dir else None
    if preview_dir and not preview_dir.is_absolute():
        preview_dir = PROJECT_ROOT / preview_dir

    t_wall0 = time.perf_counter()
    total_frames = 0
    active_frames = 0
    skipped_frames = 0
    scene_cuts = 0
    first_pts_sec: float | None = None
    last_frame_time: float = 0.0
    last_out_pts: int = -1
    fps_frac = Fraction(24000, 1001)

    prev_rgb: np.ndarray | None = None
    cached_yuv_arr: np.ndarray | None = None

    with av.open(str(in_path)) as inp:
        vs = inp.streams.video[0]
        vs.cctx.thread_type = "AUTO"
        if vs.average_rate and vs.average_rate > 0:
            fps_frac = Fraction(vs.average_rate.numerator, vs.average_rate.denominator)

        if args.start_sec > 0.0:
            seek_sec = max(0.0, args.start_sec - 5.0)
            inp.seek(int(seek_sec / float(vs.time_base)), stream=vs)

        with av.open(str(tmp_mkv), mode="w", format="matroska") as out_c:
            v_stream = out_c.add_stream("hevc_nvenc", rate=fps_frac)
            v_stream.time_base = Fraction(1, 1000)
            cctx = v_stream.cctx
            cctx.width = out_w
            cctx.height = out_h
            cctx.pix_fmt = "yuv420p"
            cctx.bit_rate = 0
            cctx.color_primaries = 1  # bt709
            cctx.color_trc = 1        # bt709
            cctx.colorspace = 1       # bt709
            cctx.color_range = 1      # mpeg/tv
            cctx.options = {
                "preset": str(args.preset),
                "rc": "vbr",
                "cq": str(args.cq),
                "spatial-aq": "1",
                "temporal-aq": "1",
                "rc-lookahead": "20",
            }

            for frame in inp.decode(video=0):
                t_sec = float(frame.time) if frame.time is not None else (total_frames / float(fps_frac))
                if args.start_sec > 0.0 and t_sec < args.start_sec - 1e-4:
                    continue
                if first_pts_sec is None:
                    first_pts_sec = t_sec
                rel_sec = t_sec - first_pts_sec
                if args.duration_sec > 0.0 and rel_sec >= args.duration_sec - 1e-4:
                    break

                rgb_u8 = frame.to_ndarray(format="rgb24")
                is_dup = False
                is_first = False
                if prev_rgb is None:
                    is_first = True
                else:
                    diff = cv2.absdiff(rgb_u8, prev_rgb)
                    mad = float(diff.mean()) / 255.0
                    if mad < args.dedup_thresh:
                        h_d, w_d = diff.shape[:2]
                        blk = cv2.resize(
                            diff.astype(np.float32),
                            (max(1, w_d // 16), max(1, h_d // 16)),
                            interpolation=cv2.INTER_AREA,
                        )
                        max_tile_mad = float(blk.mean(axis=2).max()) / 255.0
                        if max_tile_mad < args.dedup_local_thresh:
                            is_dup = True
                    elif mad > args.scene_cut_thresh:
                        is_first = True
                        scene_cuts += 1

                if is_dup and cached_yuv_arr is not None:
                    skipped_frames += 1
                    out_vf = av.VideoFrame.from_ndarray(cached_yuv_arr, format="yuv420p")
                    out_vf.colorspace = Colorspace.ITU709
                    out_vf.color_range = ColorRange.MPEG
                else:
                    active_frames += 1
                    with torch.inference_mode():
                        x_gpu = (
                            torch.from_numpy(rgb_u8)
                            .to(device="cuda", non_blocking=True)
                            .permute(2, 0, 1)
                            .unsqueeze(0)
                            .to(torch.float16)
                            .mul(1.0 / 255.0)
                        )
                        y_gpu = runner.step(x_gpu, is_first=is_first)
                        sr_u8 = (
                            y_gpu.squeeze(0)
                            .clamp(0.0, 1.0)
                            .mul(255.0)
                            .add(0.5)
                            .to(torch.uint8)
                            .permute(1, 2, 0)
                            .contiguous()
                            .cpu()
                            .numpy()
                        )
                    rgb_vf = av.VideoFrame.from_ndarray(sr_u8, format="rgb24")
                    out_vf = rgb_vf.reformat(
                        format="yuv420p",
                        dst_colorspace=Colorspace.ITU709,
                        dst_color_range=ColorRange.MPEG,
                    )
                    cached_yuv_arr = out_vf.to_ndarray(format="yuv420p")
                    prev_rgb = rgb_u8

                    # Save preview crop on active frames once target timestamp is reached
                    if preview_dir is not None and preview_idx < len(preview_targets) and rel_sec >= preview_targets[preview_idx]:
                        p_file = preview_dir / f"preview_{preview_idx}_t{int(round(t_sec))}s.png"
                        save_preview_crop(rgb_u8, sr_u8, p_file, crop_sz=512)
                        preview_saved.append(str(p_file))
                        preview_idx += 1

                pts_ms = int(round(rel_sec * 1000.0))
                if pts_ms <= last_out_pts:
                    pts_ms = last_out_pts + 1
                out_vf.pts = pts_ms
                out_vf.time_base = Fraction(1, 1000)
                last_out_pts = pts_ms
                last_frame_time = t_sec
                total_frames += 1

                for pkt in v_stream.encode(out_vf):
                    out_c.mux(pkt)

                if total_frames % 1000 == 0:
                    el = time.perf_counter() - t_wall0
                    eff_fps = total_frames / max(el, 1e-6)
                    skip_pct = 100.0 * skipped_frames / max(total_frames, 1)
                    eta_m = ((target_dur * float(fps_frac)) - total_frames) / max(eff_fps, 1e-6) / 60.0 if target_dur > 0 else 0.0
                    print(
                        f"  [{out_path.stem}] frames={total_frames} active={active_frames} "
                        f"skip={skip_pct:.1f}% cuts={scene_cuts} eff={eff_fps:.2f} FPS "
                        f"el={el/60.0:.1f}m eta={max(0.0, eta_m):.1f}m",
                        flush=True,
                    )

            # Flush NVENC
            for pkt in v_stream.encode():
                out_c.mux(pkt)

    encode_sec = time.perf_counter() - t_wall0
    assert total_frames > 0 and first_pts_sec is not None, "No frames decoded!"
    actual_dur = (last_frame_time - first_pts_sec) + (1.0 / float(fps_frac))

    # Release GPU runner before remuxing
    del runner
    torch.cuda.empty_cache()

    # Lossless remux of audio + subtitles + font attachments via static ffmpeg
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    t_mux0 = time.perf_counter()
    if not any(in_meta[key] for key in ("audio_streams", "subtitle_streams", "attachment_streams")):
        subprocess.run([ffmpeg_exe, "-n", "-loglevel", "error", "-i", str(tmp_mkv),
                        "-map", "0:v:0", "-c", "copy", str(out_path)], check=True)
    elif args.start_sec <= 0.0 and args.duration_sec <= 0.0:
        cmd = [
            ffmpeg_exe,
            "-n",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(tmp_mkv),
            "-i",
            str(in_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a?",
            "-map",
            "1:s?",
            "-map",
            "1:t?",
            "-c",
            "copy",
            "-map_metadata",
            "1",
            "-map_chapters",
            "1",
            str(out_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"ffmpeg remux failed (rc={res.returncode}):\n{res.stderr}")
        if res.stderr.strip():
            print(f"[ffmpeg notes] {res.stderr.strip()}", flush=True)
    else:
        # 2-step frame-accurate audio/subtitle/attachment cut avoiding Matroska negative-PTS video shift
        tmp_as = out_path.with_suffix(".tmp_as.mkv")
        fast_ss = max(0.0, first_pts_sec - 15.0)
        fine_ss = first_pts_sec - fast_ss
        cmd1 = [
            ffmpeg_exe,
            "-n",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-ss",
            f"{fast_ss:.6f}",
            "-i",
            str(in_path),
            "-ss",
            f"{fine_ss:.6f}",
            "-t",
            f"{actual_dur:.6f}",
            "-vn",
            "-map",
            "0:a?",
            "-map",
            "0:s?",
            "-map",
            "0:t?",
            "-c",
            "copy",
            "-avoid_negative_ts",
            "make_zero",
            str(tmp_as),
        ]
        res1 = subprocess.run(cmd1, capture_output=True, text=True)
        if res1.returncode != 0:
            raise RuntimeError(f"ffmpeg audio/sub cut failed (rc={res1.returncode}):\n{res1.stderr}")
        cmd2 = [
            ffmpeg_exe,
            "-n",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-i",
            str(tmp_mkv),
            "-i",
            str(tmp_as),
            "-map",
            "0:v:0",
            "-map",
            "1:a?",
            "-map",
            "1:s?",
            "-map",
            "1:t?",
            "-c",
            "copy",
            str(out_path),
        ]
        res2 = subprocess.run(cmd2, capture_output=True, text=True)
        if tmp_as.exists():
            tmp_as.unlink()
        if res2.returncode != 0:
            raise RuntimeError(f"ffmpeg mux failed (rc={res2.returncode}):\n{res2.stderr}")
        if res2.stderr.strip():
            print(f"[ffmpeg notes] {res2.stderr.strip()}", flush=True)
    mux_sec = time.perf_counter() - t_mux0

    out_meta = inspect_video_file(out_path)
    assert out_meta["video"]["codec"] == "hevc", f"Expected hevc, got {out_meta['video']['codec']}"
    assert out_meta["video"]["width"] == out_w and out_meta["video"]["height"] == out_h, f"Resolution mismatch: {out_meta['video']}"
    assert out_meta["audio_streams"] == in_meta["audio_streams"], f"Audio count mismatch: {out_meta['audio_streams']} vs {in_meta['audio_streams']}"
    assert out_meta["subtitle_streams"] == in_meta["subtitle_streams"], f"Subtitle count mismatch: {out_meta['subtitle_streams']} vs {in_meta['subtitle_streams']}"
    assert abs(out_meta["duration_sec"] - actual_dur) < 2.0, f"Duration mismatch: {out_meta['duration_sec']} vs {actual_dur:.2f}"

    if tmp_mkv.exists():
        tmp_mkv.unlink()

    total_sec = time.perf_counter() - t_wall0
    stats = {
        "arch": "WaveSMFA-DyVSR",
        "input": in_meta,
        "output": out_meta,
        "engine": str(engine_path),
        "scale": args.scale,
        "start_sec_requested": args.start_sec,
        "first_pts_sec_actual": round(first_pts_sec, 4),
        "duration_sec_actual": round(actual_dur, 2),
        "dedup_thresh": args.dedup_thresh,
        "dedup_local_thresh": args.dedup_local_thresh,
        "scene_cut_thresh": args.scene_cut_thresh,
        "nvenc": {"codec": "hevc_nvenc", "cq": args.cq, "preset": args.preset, "pix_fmt": "yuv420p", "colorspace": "bt709"},
        "frames_total": total_frames,
        "frames_active": active_frames,
        "frames_skipped": skipped_frames,
        "skip_percent": round(100.0 * skipped_frames / max(total_frames, 1), 2),
        "scene_cuts": scene_cuts,
        "encode_wall_sec": round(encode_sec, 2),
        "remux_sec": round(mux_sec, 2),
        "total_wall_sec": round(total_sec, 2),
        "effective_fps": round(total_frames / max(encode_sec, 1e-6), 2),
        "active_fps_with_io": round(active_frames / max(encode_sec, 1e-6), 2),
        "realtime_factor": round(actual_dur / max(total_sec, 1e-6), 3),
        "previews": preview_saved,
    }
    if args.stats_json:
        sp = Path(args.stats_json)
        if not sp.is_absolute():
            sp = PROJECT_ROOT / sp
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(stats, indent=2), encoding="utf-8")

    print(
        f"DONE {out_path.name}: {out_w}x{out_h} HEVC ({out_meta['size_mb']} MB, dur={out_meta['duration_sec']}s, "
        f"A={out_meta['audio_streams']} S={out_meta['subtitle_streams']} T={out_meta['attachment_streams']}) | "
        f"frames={total_frames} (active={active_frames}, skip={stats['skip_percent']}%) | "
        f"eff={stats['effective_fps']} FPS ({stats['realtime_factor']}x RT) in {total_sec/60.0:.2f} min",
        flush=True,
    )


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=str, default="")
    p.add_argument("--input_match", type=str, default="")
    p.add_argument("--output", type=str, required=True)
    p.add_argument("--engine", type=str, required=True)
    p.add_argument("--scale", type=int, required=True, choices=[2, 4])
    p.add_argument("--start_sec", type=float, default=0.0)
    p.add_argument("--duration_sec", type=float, default=0.0)
    p.add_argument("--dedup_thresh", type=float, default=0.004)
    p.add_argument("--dedup_local_thresh", type=float, default=0.015)
    p.add_argument("--scene_cut_thresh", type=float, default=0.18)
    p.add_argument("--cq", type=int, default=18)
    p.add_argument("--preset", type=str, default="p6")
    p.add_argument("--preview_dir", type=str, default="")
    p.add_argument("--stats_json", type=str, default="")
    return p.parse_args()


if __name__ == "__main__":
    run_upscale(parse_args())
