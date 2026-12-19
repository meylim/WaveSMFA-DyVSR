# Upscale anime video with TensorRT and NVENC

[Overview](../README.md) · [Model card](MODEL_CARD.md) · [PyTorch installation selector](https://pytorch.org/get-started/locally/)

## Environment

The reference machine used Windows, an RTX 3070 with 8 GB, Python 3.13, Torch 2.6.0+cu124, TensorRT 11.5.0.63, ONNX 1.21, PyAV 19.1, OpenCV 4.13 and imageio-ffmpeg 0.6. The PyTorch image command works separately without TensorRT.

Run from the root of the cloned repository. This example uses a dedicated Windows environment and CUDA 12.4 PyTorch wheels.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
python -m pip install -r requirements-trt.txt
python -c "import torch, av; assert torch.cuda.is_available(); print(torch.cuda.get_device_name()); print(av.codec.Codec('hevc_nvenc','w'))"
python src/export_wavesmfa_trt.py
```

The export folds linear branches, checks two recurrent steps against the original model and writes ONNX opset 17 files, two hardware-specific engines and `cache/export.json`. It also checks FP16 parity on generated inputs. Build with other GPU jobs stopped. Rebuild when changing GPU or TensorRT version. Use only engines you trust.

## Select the input profile

| Input width × height, inclusive | Head | Engine |
|---|---|---|
| 960×540 through 1920×1080 | 2× | `cache/wave_x2_fp16.engine` |
| 256×256 through 960×576 | 4× | `cache/wave_x4_fp16.engine` |

Both dimensions must fit after padding odd sizes up to even. Output is the original width and height multiplied by the head scale. For example, 720×480 produces 2880×1920 with 4×. Check display aspect ratio for anamorphic DVDs. Deinterlace interlaced footage before use.

```bash
python src/upscale_video_trt.py --input episode.mkv --output outputs/episode_4k.mkv --engine cache/wave_x2_fp16.engine --scale 2 --stats_json outputs/stats.json
python src/upscale_video_trt.py --input sd.mkv --output outputs/sd_x4.mkv --engine cache/wave_x4_fp16.engine --scale 4 --dedup_thresh 0
```

- **Slow motion or lip movements disappear.** Set `--dedup_thresh 0` to process every frame. Otherwise the script reuses the last output when both the global and largest local mean differences are below 0.004 and 0.015. Local cells are approximately 16×16.
- **Trails at cuts.** The state resets when mean RGB change exceeds `--scene_cut_thresh` (0.18 by default). Lower it cautiously. Frequent resets can reduce consistency.
- **Output size.** Default HEVC NVENC settings are `--cq 18 --preset p6`. Higher CQ generally reduces size and detail. Use a new MKV output path. Allow disk space for both the temporary video and the remuxed file.
- **Preview.** Add `--start_sec 30 --duration_sec 5` for a short segment. Check sync, subtitles and attachments before a long run. Stream copying depends on source codecs, timestamps and container compatibility.
- **Color.** Use progressive SDR inputs with square pixels. The path converts through RGB8 to limited-range BT.709 YUV420P. It does not preserve HDR, alpha, high bit depth, custom profiles or all source metadata.
- **Large frames or insufficient memory.** Check the profile, close GPU applications and build engines separately from other workloads. For single images outside the profiles, use the PyTorch image command.

The video runner owns reusable GPU buffers. Each result is consumed before the next call. Clone it if retaining outputs outside the loop. Use a separate runner for each independent video stream.
