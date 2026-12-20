<h1 align="center"><img src="assets/wave-en.jpg" width="100%" alt="WaveSMFA-DyVSR · Lightweight anime video upscaler"></h1>

<p align="center">⭐ Enjoying Wave? <a href="https://github.com/meylim/WaveSMFA-DyVSR"><b>Star the project</b></a> to help others find it.</p>

<p align="center">
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/download.html"><b>↓ Downloads</b></a>　·　
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/"><b>▶ Try Wave</b></a>　·　
  <a href="https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-full-frame.mp4"><b>4K demo</b></a>　·　
  <a href="https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave.pth">Weights · 3.55 MiB</a>　·　
  <a href="https://meylim.github.io/WaveSMFA-DyVSR/research.html">Wave v1 study</a>　·　
  <a href="docs/BENCHMARKS.md">Benchmarks</a>　·　
  <a href="README.fr.md">Français</a>
　·　<a href="https://huggingface.co/Sajidla/WaveSMFA-DyVSR">Hugging Face</a>　·　<a href="https://meylim.github.io/WaveSMFA-DyVSR/integrations.html">Integrations</a>
</p>

<p align="center"><a href="https://doi.org/10.5281/zenodo.25453803"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25453803.svg" alt="DOI 10.5281/zenodo.25453803"></a></p>

**WaveSMFA-DyVSR** is a lightweight **2× and 4× anime video upscaler**. One recurrent model with **901,326 deployed parameters** aims to preserve the original palette, soft lighting and line weight while keeping inference costs low.

<p align="center">
  <img src="assets/wave-rule.svg" width="100%" alt=""><br>
  <b>Wave v1 is a proof of concept (PoC).</b> I trained it for <a href="docs/RESEARCH.md#training-and-provenance">about 2 h 18 min</a>.<br>
  I’m already working on an improved version.<br>
  <img src="assets/wave-rule.svg" width="100%" alt="">
</p>

<p align="center"><a href="https://github.com/meylim"><b>Follow me on GitHub for updates ↗</b></a></p>

[![Try the Wave player and compare all six versions](assets/player-en.jpg)](https://meylim.github.io/WaveSMFA-DyVSR/)

**[Try the player ↗](https://meylim.github.io/WaveSMFA-DyVSR/)**　Choose 540p or 1080p, then switch between input, bicubic and Wave at the same instant. Pause and use ← or → to step through individual frames.

## <img src="docs/views/nox.png" width="48" alt="Nox" align="center"> Wave Desktop　/　Bring your own footage

https://github.com/user-attachments/assets/52c93414-e624-4336-8d9e-ad6289a10db3

**[Download Wave Desktop](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/desktop-v1.3.0)**　·　[Quick start](desktop/README.md)　·　[Sample clip](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Sol-Levante.mp4)

**[Try Wave Studio 1.4 Alpha 3 and Android 0.4](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/desktop-v1.4.0-alpha.3)** · Windows, Mac, Ubuntu and Android installers. Desktop exports can resume after interruption. Test signatures only. Verify checksums before installing.

[Windows x64](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-Windows-x64.zip)　·　[Mac Apple Silicon](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-macOS-AppleSilicon.zip)　·　[Mac Intel](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-macOS-Intel.zip)　·　[Linux x64](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/desktop-v1.3.0/Wave-Linux-x64.tar.gz)

Drop your video, mark the first and last frames, then use **Crop** to draw the area to keep. Choose **2×** or **4×** and compare before exporting. Playback is muted. Export keeps compatible audio tracks. Everything runs offline on your CPU.

*App capture featuring [Sol Levante](docs/MEDIA.md). File selection and wait times shortened. HD exports can take time. Packages have no verified publisher signature.*

## Wave Local　/　Python · ComfyUI · VapourSynth

[Install Wave Local](https://meylim.github.io/WaveSMFA-DyVSR/integrations.html) · [Comfy Registry · 0.2.2](https://registry.comfy.org/nodes/wave-sr-local) · [Legacy kit 0.2.0](https://meylim.github.io/WaveSMFA-DyVSR/downloads/Wave-Local-0.2.0.zip) · [Technical guide](integrations/README.md) · [PyPI](https://pypi.org/project/wave-sr-local/)

```sh
python -m pip install "wave-sr-local[hub]" Pillow
```

On CPU, `Wave.from_pretrained(scale=2)` downloads and verifies the ONNX graph from [Hugging Face](https://huggingface.co/Sajidla/WaveSMFA-DyVSR). Use 4 for 4×. Both exports require recurrent state. The kit includes ComfyUI workflows and a VapourSynth example. Weights are available separately.

## Screening　/　Four scenes in motion

https://github.com/user-attachments/assets/4c81cbaf-3dc7-4af9-87ac-0d4846ff7b0b

![Playback order · 540p / Wave ×4 / Wave ×2](docs/views/sequence.svg)

Each of the four shots plays three times. Bicubic and Wave 4× use the same compressed 540p input. Wave 2× starts from clean 1080p. The player shows a 720p preview. **[Watch in 4K · 24 s](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-full-frame.mp4)**

*Sol Levante* (2020) · Netflix / Production I.G · [CC BY 4.0 · adapted excerpts](docs/MEDIA.md)

<details>
<summary><b>Download the three unlabeled 4K videos</b></summary>

| Unlabeled video · 3840 × 2160 | Playback | Full frame |
|:---|:---:|---:|
| Bicubic · 540p → 4K | 8 s · 24 fps | [MP4 · 73 MB](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/bicubic-540p.mp4) |
| **Wave ×4** · 540p → 4K | 8 s · 24 fps | [MP4 · 75 MB](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-540p-x4.mp4) |
| **Wave ×2** · 1080p → 4K | 8 s · 24 fps | [MP4 · 106 MB](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-1080p-x2.mp4) |

</details>

## Compare the frames

**Play, pause, then drag the video timeline.** The divider follows playback. Start with bicubic and move to the end for Wave. Watch the strands crossing the eye.

### 540p to 4K　/　Wave ×4

https://github.com/user-attachments/assets/60c3d2f7-bcd2-4312-9fd0-7001fcb67963

### 1080p to 4K　/　Wave ×2

https://github.com/user-attachments/assets/9b3d5fd9-afb4-459c-902a-3dd2878c44ba

## Full frame　/　Before and after

Click each preview for the lossless image. The two examples use different scenes to show facial detail and background texture.

### 01　/　Hair in soft light　·　Wave ×4

Watch the strands crossing the eye and the transition from hair to sky.

**Input　/　540p**　·　Compressed source

<a href="docs/views/sky-source-540p.webp"><img src="docs/views/sky-source-540p.webp" width="100%" alt="Sol Levante · 540p"></a>

**Wave ×4　/　3840 × 2160**　·　[Open at full resolution](docs/views/sky-wave-540p-x4.webp)

<a href="docs/views/sky-wave-540p-x4.webp"><img src="docs/views/wide-sky-wave-540p-x4.webp" width="100%" alt="Wave ×4 · 4K"></a>

**[Drag the divider ↗](https://meylim.github.io/WaveSMFA-DyVSR/?scene=sky&a=source-540p&b=wave-540p-x4#stills)**　·　[4K master](docs/views/sky-master.webp)　·　[Detail video](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x4.mp4)

### 02　/　Forest textures　·　Wave ×2

Follow the contours in the carved wood, then look at the foliage behind the branches.

**Input　/　1080p**　·　Clean source

<a href="docs/views/forest-source-1080p.webp"><img src="docs/views/wide-forest-source-1080p.webp" width="100%" alt="Sol Levante · 1080p"></a>

**Wave ×2　/　3840 × 2160**　·　[Open at full resolution](docs/views/forest-wave-1080p-x2.webp)

<a href="docs/views/forest-wave-1080p-x2.webp"><img src="docs/views/wide-forest-wave-1080p-x2.webp" width="100%" alt="Wave ×2 · 4K"></a>

**[Drag the divider ↗](https://meylim.github.io/WaveSMFA-DyVSR/?scene=forest&a=source-1080p&b=wave-1080p-x2#stills)**　·　[4K master](docs/views/forest-master.webp)　·　[Detail video](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-detail-x2.mp4)　·　[Side by side](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-input-x2.mp4)

[![Download weights](assets/weights-en.svg)](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave.pth)

## Try it on an image

Use Python 3.10–3.13 in a fresh environment. The checkpoint is included in the repository. The image example works on CPU and automatically uses CUDA when available.

```bash
git clone https://github.com/meylim/WaveSMFA-DyVSR.git
cd WaveSMFA-DyVSR
python -m pip install -r requirements.txt
python wave_image.py docs/views/sky-source-540p.webp outputs/example.png --scale 4
```

The example runs the full 540p input through the 4× head without temporal history. For your own images, replace the input path and choose `--scale 2` or `--scale 4`. Run `python -m unittest -v` to check the weights, recurrence, state reset and odd dimensions.

## Upscale a video

Use a separate environment with CUDA-enabled PyTorch 2.6, TensorRT 11.5 and HEVC NVENC. Build engines on the target GPU once. [Installation, supported dimensions and troubleshooting](docs/VIDEO.md).

```bash
python -m pip install -r requirements-trt.txt
python src/export_wavesmfa_trt.py
python src/upscale_video_trt.py --input input.mkv --output outputs/wave.mkv --scale 2 --engine cache/wave_x2_fp16.engine
```

For 540p → 4K, pair `--scale 4` with `--engine cache/wave_x4_fp16.engine`. Use SDR sources. The video pipeline writes 8-bit BT.709 HEVC and attempts to copy audio, subtitles and attachments.

## Wave vs Real-ESRGAN Anime 6B

Wave keeps softer transitions. Anime 6B draws stronger outlines and scores better on LPIPS for degraded 540p. On those same inputs, Wave takes **71.76 ms** per frame and Anime 6B takes **168.66 ms**.

[Watch the three-way comparison](https://github.com/meylim/WaveSMFA-DyVSR/releases/download/v1.0.0/wave-sol-levante.mp4) · [Animated preview](assets/demo.webp)

Real-ESRGAN Anime 6B restores each frame independently. Wave carries information forward from the previous frame and predicts a correction to a bilinear enlargement. In these shots, the difference is easiest to see where crisp outlines meet soft shading.

Look at the strands of hair against the blue glow. Real-ESRGAN Anime 6B draws crisp boundaries across the face. Wave keeps a softer transition across the fringe and cheek. Both lose individual strands visible in the [original 4K crop](assets/light-reference.png).

[![Light and hair detail in Sol Levante, identical 4× crops](assets/light.png)](assets/light.png)

In the shaded bark, follow the thin hatching inside the knots. Anime 6B smooths the interior and accentuates the outer contours. Wave leaves more variation inside the shapes. [Original 4K crop](assets/forest-reference.png).

[![Bark texture and shadow comparison at 4×](assets/forest.png)](assets/forest.png)

**Soft focus and fine highlights**

[![Sky and face at 4×](assets/sky.png)](assets/sky.png)

[Original sky crop](assets/sky-reference.png)

[![Iris and hair highlights at 4×](assets/iris.png)](assets/iris.png)

[Original iris crop](assets/iris-reference.png)


On 32 frames from these four shots, mean color distance to the 4K master was **3.58 ΔE76 for Wave**, 4.01 for Anime 6B and 3.88 for bicubic. Lower is closer. This includes lightness and edge differences. [Color protocol and chart](docs/BENCHMARKS.md#color-check-on-the-demo).

## Wave v1 limitations

- **Fine lines at 4×.** The [original eye crop](assets/iris-reference.png) shows individual lashes and strands that merge in the output. Test more close-ups, small faces and lettering, checking that sharper lines do not change the surrounding gradients.
- **Training coverage.** Wave trained on 2,000 five-frame sequences from 48 videos. Adjacent frames share much of their content. More distinct styles, older transfers, grain and compression levels would broaden coverage. The four demo shots all come from one film.
- **Short training run.** The full experiment logged about 5 h 04 min of training, including later checkpoints. Validation selected step 6,000 of the 16,000-step second stage. Training data remain private. [Training breakdown](docs/RESEARCH.md#training-and-provenance).
- **Motion.** Small mouth movements can disappear when near-duplicate frames are reused. The video tool checks local changes in roughly 16×16 regions. Use `--dedup_thresh 0` for every frame. Dialogue and fast pans are useful regression tests.
- **Speed.** The goal is to keep both scales under one million deployed parameters and reduce processing time on an 8 GB GPU. At 540p → 4K, active inference takes 71.76 ms. Sustaining 24 fps would allow only 41.67 ms for the entire frame.

## 1080p fidelity across four films

**Source quality changes the outcome.** On *Morevna* at 2×, Wave gained 1.40 dB PSNR over bicubic after blur and JPEG compression. On the same scenes without added degradation, bicubic led by 1.76 dB.

[![PSNR difference between Wave and bicubic by film, scale and degradation](assets/psnr-1080p.svg)](docs/REPORT.md)

Across eleven clips from *Morevna*, *Big Buck Bunny*, *Sintel* and *Sol Levante*, Wave had the lowest mean color error (ΔE00) for each film at both scales on degraded inputs. On clean inputs, bicubic led on ΔE00 and FSRCNN on LPIPS Alex. These short excerpts cannot establish viewer preference.

[Technical report and charts](docs/REPORT.md) · [Film means](docs/results-1080p.csv) · [Clip scores](docs/clips-1080p.csv)

## 4K pilot on Sol Levante

![GPU time and model size compared with Real-ESRGAN Anime 6B](assets/performance.svg)

Wave has about 80% fewer deployed parameters than Anime 6B (901,326 vs 4,467,779). At **4×**, both models process a full 540p frame. Wave takes 71.76 ms versus 168.66 ms for Anime 6B. At **2×**, Wave uses a dedicated head while Anime 6B runs tiled 4× inference followed by downsampling. Timings exclude that final resize and video I/O.

| Degraded input → 4K | PSNR ↑ | SSIM ↑ | LPIPS Alex ↓ | Temporal error ↓ |
|---|---:|---:|---:|---:|
| 1080p · Anime 6B | 28.05 | 0.8367 | 0.1790 | 0.02703 |
| 1080p · Wave | **31.11** | **0.8690** | **0.1676** | **0.02135** |
| 540p · Anime 6B | 26.38 | 0.7375 | **0.2705** | 0.03284 |
| 540p · Wave | **27.66** | **0.7559** | 0.3380 | **0.03026** |

**Which one should you use?** Try Wave for lower compute cost and restrained contours. If the source is extremely soft and you prefer stronger ink lines, compare Anime 6B first. It scores better on both LPIPS variants at degraded 4×. On clean inputs, bicubic wins PSNR and SSIM. These results cover two short excerpts from one film.

[Full results, clean inputs and protocol](docs/BENCHMARKS.md) · [CSV](docs/results.csv)

**Matched-input repeat.** All 60 quality values agreed within rounding. The second degraded 4× run measured 71.84 ms for Wave and 170.84 ms for Anime 6B. [Repeat results](docs/REPORT.md#separate-4k-repeat).

[![Architecture and research](assets/paper-en.jpg)](docs/RESEARCH.md)

## Cite the Wave v1 study

On four films, two 2× passes gained 0.216 dB over direct 4× on RGB reductions but lost 0.125 dB on average across six H.264, HEVC and AV1 profiles. These PSNR differences do not establish viewer preference.

Latreche, S. (2026). [*Compression and repeated upscaling in animation: a paired evaluation of Wave v1, bicubic interpolation and Real-ESRGAN Anime 6B*](https://doi.org/10.5281/zenodo.25453803). Zenodo. Technical report v1.0 · not peer reviewed.

[DOI 10.5281/zenodo.25453803](https://doi.org/10.5281/zenodo.25453803) · [BibTeX](docs/wave.bib) · [CITATION.cff](CITATION.cff)

## How it works

Wave separates low frequencies and detail with a Haar transform. A learned gate combines each frame with the previous state. Twelve feature blocks operate at half width and height, then a scale-specific DySample head predicts a correction to a bilinear enlargement. The model sees only the current frame and its past state.

[Architecture, training and related work](docs/RESEARCH.md) · [PyTorch source](src/models/wavesmfa_dyvsr.py) · [Using Wave in Python](docs/MODEL_CARD.md)

## License and credits

Wave code and weights are released under [BSD-3-Clause](LICENSE). The comparison media are adapted from [Netflix Open Content](https://opencontent.netflix.com/) under [CC BY 4.0](docs/MEDIA.md). Thanks to the [Real-ESRGAN authors](https://github.com/xinntao/Real-ESRGAN) for the Anime 6B baseline. To report an issue, include your GPU, software versions, input dimensions, command and a short sample you have permission to share.

[Nox and the Wave visual identity](docs/BRAND.md)

[FAQ](https://meylim.github.io/WaveSMFA-DyVSR/download.html#faq) · [Release history](CHANGELOG.md) · [Discussions](https://github.com/meylim/WaveSMFA-DyVSR/discussions) · [Report a problem](https://github.com/meylim/WaveSMFA-DyVSR/issues/new/choose)

## Follow my projects

[Follow me on GitHub](https://github.com/meylim) for updates on Wave and a first look at my other projects when they go public.
