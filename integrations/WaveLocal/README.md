# Wave Local

Local CPU inference for [Wave v1](https://huggingface.co/Sajidla/WaveSMFA-DyVSR), a recurrent animation upscaler for 2× and 4× enlargement. Each call processes one RGB frame, including small changes such as mouth movement. No video or model files are bundled. The adapter runs ONNX Runtime locally.

## Quick start

Use Python 3.10+ in a virtual environment. Install with `python -m pip install "wave-sr-local[hub]" Pillow` from PyPI, or use the [direct wheel and installation guide](https://meylim.github.io/WaveSMFA-DyVSR/integrations.html). For offline use install the base package and supply the official graph directory.

```python
import numpy as np
from PIL import Image, ImageOps
from wave_sr_local import Wave

model = Wave.from_pretrained(scale=2)
with Image.open("input.png") as im:
    rgb = np.asarray(ImageOps.exif_transpose(im).convert("RGB"), dtype=np.float32) / 255
output, state = model.step(rgb)
with open("wave.png", "xb") as file:
    Image.fromarray(np.rint(output * 255).astype(np.uint8)).save(file, format="PNG")
```

The optional Hugging Face client downloads the selected pinned ONNX graph and the adapter verifies its SHA-256. Use `Wave.from_pretrained(2, local_files_only=True)` for a cached graph or `Wave("/path/to/graphs", scale=4)` for local files without the Hub client.

For video, pass the previous state to `model.step(rgb, state)` and reset it to None at each cut, resolution change or new clip. Supply SDR RGB float32 frames in [0, 1], H × W × 3. Audio, decoding, encoding and HDR conversion are outside this API.

[Workflows and VapourSynth setup](https://github.com/meylim/WaveSMFA-DyVSR/tree/main/integrations) · [Evaluation and limitations](https://github.com/meylim/WaveSMFA-DyVSR/blob/main/docs/REPORT.md) · [BSD-3-Clause](https://github.com/meylim/WaveSMFA-DyVSR/blob/main/LICENSE)
