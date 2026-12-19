# WaveSMFA-DyVSR · Lightweight anime video upscaler

[Français](README.fr.md) · [Download the demo](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4) · [Benchmarks](docs/BENCHMARKS.md) · [Research](docs/RESEARCH.md) · [Model card](docs/MODEL_CARD.md)

**Wave** is a recurrent anime video super-resolution model for **2× and 4× upscaling**. It aims to keep the original palette, soft lighting and line weight while reducing inference cost. One 3.55 MiB checkpoint includes both scales. Run it in PyTorch or export it to TensorRT FP16 for NVIDIA GPUs.

[![Sol Levante anime upscaling comparison at 4× with bicubic, Real-ESRGAN Anime 6B and Wave side by side](assets/demo.webp)](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4)

*Sol Levante* (2020) · Netflix / Production I.G · [CC BY 4.0, adapted](docs/MEDIA.md). Four 540p → 4K comparisons. The preview runs at 12 fps. The [8-second MP4](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4) shows matched 1:1 crops at 24 fps.

| Deployed parameters | 540p → 4K | 1080p → 4K | Mean color error on demo ↓ |
|---:|---:|---:|---:|
| **901,326** | **71.76 ms** | **189.20 ms** | **3.58 ΔE76** |
| 80% fewer than Anime 6B | 13.94 fps | 5.29 fps | Anime 6B 4.01 · Bicubic 3.88 |

RTX 3070 8 GB, TensorRT FP16, active inference on degraded inputs. Playback speed is independent of processing speed. The color check covers 32 sampled frames from one film.

## Try it on an image

Use Python 3.10–3.13 in a fresh environment. The checkpoint is included in the repository. The image example works on CPU and automatically uses CUDA when available.

```bash
git clone https://github.com/meylim/WaveSMFA-DyVSR.git
cd WaveSMFA-DyVSR
python -m pip install -r requirements.txt
python wave_image.py assets/sky-reference.png outputs/example.png --scale 2
```

The example enlarges a reference crop to test the installation. For your own images, replace the input path and choose `--scale 2` or `--scale 4`. Run `python -m unittest -v` to check the weights, recurrence, state reset and odd dimensions.

## Upscale a video

Use a separate environment with CUDA-enabled PyTorch 2.6, TensorRT 11.5 and HEVC NVENC. Build engines on the target GPU once. [Installation, supported dimensions and troubleshooting](docs/VIDEO.md).

```bash
python -m pip install -r requirements-trt.txt
python src/export_wavesmfa_trt.py
python src/upscale_video_trt.py --input input.mkv --output outputs/wave.mkv --scale 2 --engine cache/wave_x2_fp16.engine
```

For 540p → 4K, pair `--scale 4` with `--engine cache/wave_x4_fp16.engine`. Use SDR sources. The video pipeline writes 8-bit BT.709 HEVC and attempts to copy audio, subtitles and attachments.

## What changes in the image?

Look at the strands of hair against the blue glow. Real-ESRGAN Anime 6B draws crisp boundaries across the face. Wave keeps a softer transition across the fringe and cheek. Both lose individual strands visible in the [original 4K crop](assets/light-reference.png).

[![Light and hair detail in Sol Levante, identical 4× crops](assets/light.png)](assets/light.png)

In the shaded bark, follow the thin hatching inside the knots. Anime 6B smooths the interior and accentuates the outer contours. Wave leaves more variation inside the shapes. [Original 4K crop](assets/forest-reference.png).

[![Bark texture and shadow comparison at 4×](assets/forest.png)](assets/forest.png)

<details>
<summary>Two more comparisons · soft focus and fine highlights</summary>

[![Sky and face at 4×](assets/sky.png)](assets/sky.png)

[Original sky crop](assets/sky-reference.png)

[![Iris and hair highlights at 4×](assets/iris.png)](assets/iris.png)

[Original iris crop](assets/iris-reference.png)
</details>

## Performance and fidelity

![GPU time and model size compared with Real-ESRGAN Anime 6B](assets/performance.svg)

At **4×**, both models process a full 540p frame. Wave takes 71.76 ms versus 168.66 ms for Anime 6B. At **2×**, Wave uses a dedicated head while Anime 6B runs tiled 4× inference followed by downsampling. Timings exclude that final resize and video I/O.

| Degraded input → 4K | PSNR ↑ | SSIM ↑ | LPIPS Alex ↓ | Temporal error ↓ |
|---|---:|---:|---:|---:|
| 1080p · Anime 6B | 28.05 | 0.8367 | 0.1790 | 0.02703 |
| 1080p · Wave | **31.11** | **0.8690** | **0.1676** | **0.02135** |
| 540p · Anime 6B | 26.38 | 0.7375 | **0.2705** | 0.03284 |
| 540p · Wave | **27.66** | **0.7559** | 0.3380 | **0.03026** |

**Which one should you use?** Try Wave for lower compute cost and restrained contours. If the source is extremely soft and you prefer stronger ink lines, compare Anime 6B first. It scores better on both LPIPS variants at degraded 4×. On clean inputs, bicubic wins PSNR and SSIM. These results cover two short excerpts from one film.

[Full results, clean inputs and protocol](docs/BENCHMARKS.md) · [CSV](docs/results.csv)

## How it works

Wave separates low frequencies and detail with a Haar transform. A learned gate combines each frame with the previous state. Twelve feature blocks operate at half width and height, then a scale-specific DySample head predicts a correction to a bilinear enlargement. The model sees only the current frame and its past state.

[Architecture, training and related work](docs/RESEARCH.md) · [PyTorch source](src/models/wavesmfa_dyvsr.py) · [Using Wave in Python](docs/MODEL_CARD.md)

## License and credits

Wave code and weights are released under [BSD-3-Clause](LICENSE). The comparison media are adapted from [Netflix Open Content](https://opencontent.netflix.com/) under [CC BY 4.0](docs/MEDIA.md). Thanks to the [Real-ESRGAN authors](https://github.com/xinntao/Real-ESRGAN) for the Anime 6B baseline. To report an issue, include your GPU, software versions, input dimensions, command and a short sample you have permission to share.
