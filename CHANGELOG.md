# Wave release history

[Get the desktop app](https://meylim.github.io/WaveSMFA-DyVSR/download.html) · [All GitHub releases](https://github.com/meylim/WaveSMFA-DyVSR/releases)

Wave v1, Wave Desktop and Wave Local are versioned independently.

## Wave Local 0.2.1

- [Python wheel](https://meylim.github.io/WaveSMFA-DyVSR/downloads/wave_sr_local-0.2.1-py3-none-any.whl) with package documentation, license metadata and automated distribution checks on Linux.
- The 0.2.0 kit remains compatible. The model, inference code and host adapters are unchanged.

## Wave Local 0.2.0

- [Python wheel and setup guide](https://meylim.github.io/WaveSMFA-DyVSR/integrations.html) with verified downloads from [Hugging Face](https://huggingface.co/Sajidla/WaveSMFA-DyVSR).
- [ComfyUI image and video workflows and VapourSynth example](integrations/README.md).
- Wave v1 weights are unchanged.

## Documentation and website

- Added the [four-film report](docs/REPORT.md), including 1080p scores, figures and a repeat of the 4K pilot.
- Added a [download guide and FAQ](https://meylim.github.io/WaveSMFA-DyVSR/download.html#faq), linked the report from the comparison page and added issue forms.
- The model weights and desktop packages are unchanged.

## [Wave Desktop 1.3.0](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/desktop-v1.3.0)

- Nox animates on the import screen and during processing. The app remembers the motion preference.
- Packages include both scale factors and an optional sample. See the [desktop guide](desktop/README.md) for trimming, cropping, comparing and exporting.

## [Wave model 1.0.0](https://github.com/meylim/WaveSMFA-DyVSR/releases/tag/v1.0.0)

- Released the recurrent 2× and 4× upscaler, PyTorch weights, inference and export tools.
- Published [4K comparisons](docs/BENCHMARKS.md) and [documentation of the training and architecture](docs/RESEARCH.md).
