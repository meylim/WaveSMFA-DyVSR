# Wave v1 · 4K pilot and demo color check

**Looking for the latest results?** See the [four-film 1080p report](REPORT.md), [color and perceptual charts](REPORT.md#color-and-perceptual-distance) and [4K repeat](REPORT.md#separate-4k-repeat). The original measurements below are preserved for comparison.

[Overview](../README.md) · [Raw results](results.csv) · [Why the model behaves this way](RESEARCH.md)

## Two questions, two protocols

The table measures restoration against a known 4K master. The separate color check uses the four shots in the video demo. Neither experiment measures viewer preference or establishes a general ranking.

![Inference latency and parameters](../assets/performance.svg)

### Restoration on Sol Levante

| Source | × | Method | PSNR ↑ | SSIM ↑ | LPIPS Alex ↓ | LPIPS VGG ↓ | Temporal ↓ | GPU ms ↓ |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Degraded | 2 | Bicubic | 30.992 | 0.8637 | 0.2218 | 0.2638 | 0.02176 |  |
| Degraded | 2 | Real-ESRGAN 6B | 28.053 | 0.8367 | 0.179 | 0.2717 | 0.02703 | 894.07 |
| Degraded | 2 | Wave | 31.107 | 0.869 | 0.1676 | 0.2561 | 0.02135 | 189.2 |
| Degraded | 4 | Bicubic | 27.38 | 0.7375 | 0.4506 | 0.4234 | 0.03176 |  |
| Degraded | 4 | Real-ESRGAN 6B | 26.38 | 0.7375 | 0.2705 | 0.3558 | 0.03284 | 168.66 |
| Degraded | 4 | Wave | 27.664 | 0.7559 | 0.338 | 0.377 | 0.03026 | 71.76 |
| Clean | 2 | Bicubic | 36.474 | 0.9629 | 0.0635 | 0.0951 | 0.01172 |  |
| Clean | 2 | Real-ESRGAN 6B | 27.475 | 0.8438 | 0.1733 | 0.2437 | 0.02796 | 890.3 |
| Clean | 2 | Wave | 35.251 | 0.9478 | 0.0621 | 0.1339 | 0.01374 | 185.53 |
| Clean | 4 | Bicubic | 29.555 | 0.8618 | 0.2482 | 0.2683 | 0.02316 |  |
| Clean | 4 | Real-ESRGAN 6B | 25.705 | 0.7622 | 0.2291 | 0.3181 | 0.03353 | 167.67 |
| Clean | 4 | Wave | 29.201 | 0.8407 | 0.2026 | 0.2771 | 0.02456 | 70.69 |

**Reading the results.** For degraded 1080p, Wave improves PSNR by 3.05 dB over Anime 6B and 0.12 dB over bicubic. At degraded 540p, Wave has the smallest temporal error, while Anime 6B wins both LPIPS comparisons. For clean inputs, bicubic wins PSNR and SSIM at both scales. Stronger restoration can change pixels that were already accurate.

### How to reconstruct the test

1. Use the SDR UHD 24 fps master from [Netflix Open Content](https://opencontent.netflix.com/). Decode RGB8 with PyAV. Take 24 successive frames at each of two timestamps, starting at the first frame at or after 64.9 and 144.9 seconds. Reset state per clip and disable frame skipping.
2. **Clean** uses OpenCV Lanczos4 downsampling. **Degraded** applies a 5×5 Gaussian, area downsampling and a JPEG round trip. For 1920×1080 use σ = 0.75 and quality 78. For 960×540 use σ = 1.1 and quality 65.
3. Run batch one on an RTX 3070 8 GB with TensorRT 11.5 FP16. Compare the released dual-head Wave model to [RealESRGAN_x4plus_anime_6B](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/anime_model.md). Both run full-frame at 540p. At 1080p the baseline uses 512-pixel tiles with 16 pixels of context, generates 8K, then resizes to 4K with Lanczos4. Wave uses a native 2× head. **The 4× comparison is the closest match in work performed.**
4. Time inference with CUDA events. Skip the first two timings for Anime 6B and the first for Wave. Report the mean of the two per-clip middle sorted timings (upper middle for an even count). Exclude host transfers, final CPU resize, decoding and encoding. Bicubic was untimed. The export script runs a separate synthetic benchmark with five warmups and fifteen timed frames.
5. Compare RGB8 on frames 4, 8, 12, 16 and 20 (zero-based). Average per clip and then across clips. PSNR uses RGB MSE and peak 255. SSIM uses an 11×11 box with zero padding. LPIPS uses equal-weight nonoverlapping 512-pixel tiles including edge tiles at least 64 pixels wide and tall. These choices matter when comparing to other implementations.
6. Temporal error averages the absolute difference between output and master **magnitudes** of inter-frame RGB changes in [0,1], over all 23 transitions. It can miss direction errors and does not compensate for motion.

## Full-frame demo vs measured tests

The presentation plays the same scene three times. Bicubic and Wave ×4 share the exact same degraded 540p input. Wave ×2 uses clean 1080p area downsampling, so its input contains more detail. This is a viewing example, separate from the table above, which uses Lanczos4 for clean data and blur plus JPEG for degraded data. Each shot starts with a fresh recurrent state. Compare the lossless stills when judging subtle differences, as preview scaling and H.264 encoding affect fine texture.

## Color check on the demo

![CIE76 errors per shot](../assets/color.svg)

Mean CIE76 distance to the 4K reference, lower is closer. This includes lightness as well as chroma. Misaligned edges and changes in sharpness affect it too.

| Shot | Start (s) | Bicubic | Anime 6B | Wave |
|---|---:|---:|---:|---:|
| Light | 54.5 | 4.21 | 4.65 | 3.89 |
| Forest | 44.5 | 5.05 | 5.01 | 4.55 |
| Sky | 74.5 | 2.68 | 2.72 | 2.40 |
| Iris | 179.5 | 3.58 | 3.65 | 3.50 |
| **Mean** | | **3.88** | **4.01** | **3.58** |

Each shot contains 48 successive frames with the degraded 540p recipe above. Reset state at the start of each shot. Measure every sixth frame starting with frame zero, before cropping or video encoding. Use every eighth row and column of the full 4K image, starting at (0, 0). The 32 frames were selected for illustration. Their similarity within a shot limits statistical independence.

```python
import cv2
import numpy as np

def lab(rgb8):
    return cv2.cvtColor(rgb8[::8, ::8].astype(np.float32) / 255, cv2.COLOR_RGB2LAB)

def delta_e76(output, reference):
    return np.linalg.norm(lab(output) - lab(reference), axis=-1).mean()
```

OpenCV treats normalized RGB as sRGB here. This is a relative SDR check, with no display calibration or HDR validation. The three-way comparison uses 640×720 crops at native output scale. The two-panel 4× detail demo shows a 240×208 input region enlarged by nearest-neighbor sampling beside the corresponding 960×832 Wave crop. Both use the same source frames and degradation. The nearest-neighbor display is only a way to show the input pixels. All bicubic scores use cubic interpolation. The PNGs show frame 12 of each shot.

[Media credits and changes](MEDIA.md)
