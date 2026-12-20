# Wave v1 · Restoration fidelity across four animated films

[Overview](../README.md) · [Architecture and training](RESEARCH.md) · [4K pilot](BENCHMARKS.md) · [Model card](MODEL_CARD.md) · [Citation](../CITATION.cff)

For the extended codec and repeated upscaling experiments, see the [Wave v1 study on Zenodo](https://doi.org/10.5281/zenodo.25453803) · [BibTeX](wave.bib).

**Technical report · WaveSMFA-DyVSR 1.0.0 · meylim**

Exploratory evaluation of the released weights. This report has not undergone peer review.

## Abstract

We evaluated a causal animation upscaler with 901,326 deployed parameters against bicubic interpolation, FSRCNN and Real-ESRGAN Anime 6B. We compared two input scales and two synthetic degradation conditions on eleven short clips from four films. At 1080p output, Wave obtained the lowest mean CIEDE2000 error on degraded inputs for every film at both scales. Bicubic obtained the lowest error in every corresponding clean condition. Perceptual distance sometimes favored Anime 6B, especially on *Sol Levante*. This small sample supports a distinction between restoring degraded video and enlarging an already clean source. It cannot establish human preference or general performance across animation styles.

## Results at 1080p

![Wave versus bicubic PSNR for clean and degraded inputs at both scales](../assets/psnr-1080p.svg)

On *Morevna* at 2×, Wave reached **38.55 dB** on degraded input, against 37.40 for native 2× FSRCNN, 37.16 for bicubic and 34.36 for Anime 6B. On clean input the comparison with bicubic reversed, at 40.11 versus 41.88 dB. Here, clean means the experiment added no blur or JPEG round trip. The distributed movies already contain compression.

### Color and perceptual distance

![Mean color difference by film on degraded input, lower is better](../assets/color-1080p.svg)

CIEDE2000 measures a combination of lightness, chroma and hue differences. Sharpening or shifting an edge can change the score even when the palette appears stable. This experiment assumes sRGB display values. It cannot establish an artist's assessment of style fidelity.

![LPIPS Alex on degraded input, lower is better](../assets/lpips-1080p.svg)

On degraded 4× *Big Buck Bunny*, Anime 6B reached 0.2180 LPIPS versus 0.2197 for Wave. On *Sol Levante*, the corresponding gap was larger, 0.3371 versus 0.4470. On clean input, FSRCNN obtained the lowest LPIPS for all four films and both scales. [LPIPS](https://arxiv.org/abs/1801.03924) is a learned proxy. We collected no viewer ratings.

[All 64 film means](results-1080p.csv) · [176 clip scores](clips-1080p.csv)

## Protocol

### Evaluation material

The following sources are for evaluation only. The published tables contain measurements. No clips from the three additional titles are distributed here.

| Film | Version and credit | Requested starts (seconds) |
|---|---|---|
| [Morevna](https://morevnaproject.org/anime/episode-3/) | [Episode 3.0.2, English](https://commons.wikimedia.org/wiki/File:Morevna_Episode_3.0.2_(English).webm), Morevna Project, 1080p25, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 90, 240, 420 |
| [Big Buck Bunny](https://peach.blender.org/about/) | [H.264 MOV](https://download.blender.org/peach/bigbuckbunny_movies/big_buck_bunny_1080p_h264.mov.zip), © 2008 Blender Foundation / www.bigbuckbunny.org, 1080p24, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | 90, 240, 420 |
| [Sintel](https://durian.blender.org/sharing/) | [MKV](https://download.blender.org/durian/movies/Sintel.2010.1080p.mkv.zip), © Blender Foundation / www.sintel.org, 1920 × 818 at 24 fps, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | 90, 240, 420 |
| [Sol Levante](https://opencontent.netflix.com/) | Netflix / Production I.G, 2020, UHD SDR at 24 fps, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Prior pilot control | 64.9, 144.9 |

1. Take 12 consecutive frames starting at the first timestamp at or after each requested start. Decode RGB24. Reduce the UHD control to 1920 × 1080 with OpenCV area interpolation. Pad *Sintel* by replicating 131 rows above and below to meet the inference profile. Score only the central 1920 × 800 region for all methods. Use the full 1080 lines elsewhere.
2. Generate 960 × 540 and 480 × 270 inputs. Clean uses Lanczos4. Degraded uses a 5 × 5 Gaussian, area reduction and JPEG encode/decode. Use σ 0.75 and quality 78 at 2×, σ 1.1 and quality 65 at 4×. Generate each input once and verify RGB byte hashes before and after each method. A second reconstruction matched all 528 input variants from 132 reference frames.
3. Reset Wave at each clip boundary and run every frame. Run [Anime 6B](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/anime_model.md) at 4×, then reduce quantized RGB8 with Lanczos4 for the 2× condition. Both neural engines run TensorRT FP16. Use the [FSRCNN implementation](https://github.com/Saafke/FSRCNN_Tensorflow/tree/6a4812c4ef1c4f5947d79beafa32a05a6eb4a94d) with separate native 2× and 4× models via OpenCV DNN on CPU, converting RGB to BGR and back. It uses a subpixel layer in place of the original [FSRCNN](https://arxiv.org/abs/1608.00367) reconstruction layer. Bicubic uses OpenCV INTER_CUBIC. We do not rank processing speed in this experiment.
4. Score zero-based frames 4, 8 and 11. PSNR uses RGB MSE with peak 255. SSIM uses an 11 × 11 uniform window with zero padding. Average LPIPS Alex over non-overlapping 512-pixel tiles with equal weight, retaining edge tiles at least 64 pixels in both dimensions. For ΔE00 take every fourth pixel starting at (2, 2), normalize to [0, 1], then use [scikit-image rgb2lab and deltaE_ciede2000](https://scikit-image.org/docs/stable/api/skimage.color.html) under D65.
5. For each of 11 transitions, compare the absolute RGB changes of output and reference, averaging their absolute difference over channels and pixels in [0, 1]. This temporal error ignores direction and cannot isolate flicker. Average each metric within each clip, then weight clips equally within a film.

**Environment.** RTX 3070, TensorRT 11.5.0.63, PyTorch 2.6.0+cu124, PyAV 19.1.0, OpenCV contrib 4.13.0.92, NumPy 2.4.4, scikit-image 0.26.0 and LPIPS 0.1.4. Decoding libraries can change RGB values at identical timestamps.

## Sensitivity and limitations

Nine additional clips cover about 4.4 seconds in total. Only one additional film represents drawn 2D animation. Frame scores are correlated, and the original control was already familiar. The references come from distributed encodes. Synthetic degradation cannot cover production video codecs, color pipelines, subtitles or real capture artifacts.

In a post hoc check we excluded *Morevna* at 240 s, *Big Buck Bunny* at 240 s and *Sintel* at 90 s because each of their eleven grayscale thumbnail transitions changed by less than 0.5 levels on average. We also excluded *Sintel* at 420 s for low overall contrast (standard deviation below 12). Thumbnails were 160 × 90 with 8-bit values. On the five remaining new clips, Wave still had higher mean PSNR and lower mean ΔE00 than Anime 6B for each film and scale on degraded input. All primary figures retain the excluded clips.

We did not test frame skipping, isolated mouth motion, human preference or the contribution of individual network components. Anime 6B was a distillation teacher. Training media remain private and complete acquisition records are unavailable. We cannot independently certify absence of training overlap for every source or reproduce training from this release.

## Separate 4K repeat

We repeated the [original protocol](BENCHMARKS.md) with one shared RGB input per condition. This uses the two 24-frame *Sol Levante* clips and the UHD reference. All 60 quality means agreed with the original table within half a unit of its last published decimal. Spatial scores were rounded per clip before averaging. Timings varied across runs.

| Degraded input → UHD | Wave active GPU | Anime 6B active GPU | PSNR Wave / 6B | LPIPS Alex Wave / 6B |
|---|---:|---:|---:|---:|
| 1080p ×2 | 192.32 ms | 940.65 ms | 31.11 / 28.05 | 0.1676 / 0.1790 |
| 540p ×4 | 71.84 ms | 170.84 ms | 27.66 / 26.38 | 0.33805 / 0.27045 |

The 4× comparison uses full frames. At 2× the baseline produces tiled 8K output before an untimed CPU resize. Active GPU time excludes transfers and video I/O. This is a local repeat on the same hardware, with no independent replication. The [demo ΔE76 check](BENCHMARKS.md#color-check-on-the-demo) uses different frames and a different color formula.

[4K repeat by clip](repeat-4k.csv) · [4K repeat means](results-4k-repeat.csv) · [Original 4K means](results.csv)

## Rebuilding the figures

Run `python docs/figures.py` from the repository root with Python 3.10+ and the standard library. The script checks the expected clip groups, recomputes both sets of means from the two clip CSVs and redraws the three SVGs. Inference and metric extraction require the evaluation films and software described above. Decimal places in the tables support recalculation and do not imply statistical precision.
