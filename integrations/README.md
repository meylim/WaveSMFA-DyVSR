# Wave Local · Python 0.2.1 and integration kit 0.2.0

[Setup page](https://meylim.github.io/WaveSMFA-DyVSR/integrations.html) · [Integration kit](https://meylim.github.io/WaveSMFA-DyVSR/downloads/Wave-Local-0.2.0.zip) · [Hugging Face](https://huggingface.co/Sajidla/WaveSMFA-DyVSR) · [Checksums](https://meylim.github.io/WaveSMFA-DyVSR/downloads/SHA256SUMS.txt)

CPU integration for the frozen Wave v1 model. The adapter package contains code and workflows. Model files are separate. No input media are uploaded by these adapters. Hosts and other nodes may have their own network behavior.

## Python with the official Hub client

Use a virtual environment. For [PyPI](https://pypi.org/project/wave-sr-local/), run `python -m pip install "wave-sr-local[hub]" Pillow`. From the extracted kit or this directory, install with `python -m pip install "./WaveLocal[hub]" Pillow`. Alternatively, install the prebuilt wheel from the setup page. Run Python from outside the WaveLocal source directory to use the installed package.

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

The optional Hub client downloads one FP32 ONNX graph from [the pinned release](https://huggingface.co/Sajidla/WaveSMFA-DyVSR/tree/1906bd7ed71c660e682a405ffce401776f13a313). The runtime verifies its SHA-256. For cached inference use `Wave.from_pretrained(2, local_files_only=True)`. To avoid the Hub dependency entirely, install `python -m pip install ./WaveLocal` and use `Wave("/path/to/graphs", scale=2)`. The original [PyTorch example](https://huggingface.co/Sajidla/WaveSMFA-DyVSR#pytorch) uses SafeTensors.

Pass the previous state to `model.step(rgb, state)` for sequential video. Reset it to None at every cut, resolution change or new clip. RGB must be normalized float32 H × W × 3. Odd dimensions are padded by edge replication and the output is cropped. Minimum input 8 × 8, maximum output 8,192 pixels per axis and 4,096 × 2,160 pixels in area. Use SDR material.

## Model files for the host adapters

Set WAVE_MODEL_DIR to the directory containing wave2.onnx and wave4.onnx before starting the host. Existing files are in desktop/ in the [Wave repository](https://github.com/meylim/WaveSMFA-DyVSR/tree/main/desktop), Wave/_internal inside the extracted desktop packages for Windows and Linux, or Wave.app/Contents/Resources on macOS. Alternatively use the official CLI from the extracted kit:

```sh
python -m pip install huggingface_hub
hf download Sajidla/WaveSMFA-DyVSR wave2.onnx wave4.onnx --revision 1906bd7ed71c660e682a405ffce401776f13a313 --local-dir models
```

PowerShell: `$env:WAVE_MODEL_DIR=(Resolve-Path ./models).Path`

Bash: `export WAVE_MODEL_DIR="$PWD/models"`

## ComfyUI

1. Install [Wave Local 0.2.2](https://registry.comfy.org/nodes/wave-sr-local) by meylim using Manager (registry ID `wave-sr-local`). If unavailable in your catalog, copy the whole WaveLocal directory into ComfyUI/custom_nodes and use ComfyUI's Python to run `python -m pip install -r custom_nodes/WaveLocal/requirements.txt` from its root. Choose only one installation method. Use an isolated environment to avoid conflicts with an existing GPU build of ONNX Runtime. The adapter uses CPU only.
2. Place the two graphs in ComfyUI/models/wave. For an existing folder, register it under the `wave` key in ComfyUI's extra_model_paths.yaml. Registered folders take precedence. Restart ComfyUI. From registry version 0.2.2 onward, the ComfyUI adapter ignores WAVE_MODEL_DIR. VapourSynth still uses it.
3. Load [Wave-UI.json](Wave-UI.json) for a still or [Wave-Video-UI.json](Wave-Video-UI.json) for a short clip. Select your own file in the first node, choose 2x or 4x and queue. [Image API](Wave-API.json) and [video API](Wave-Video-API.json) expect wave-test.png and wave-demo.mp4 respectively in the host input directory. No samples are bundled.
4. Choose **independent** for unrelated images and **sequence** for an ordered batch from the same shot. Sequence mode processes every frame and resets on large changes. State resets between batches. The video workflow preserves the input frame rate on the tested constant-rate clip and outputs silent video. It loads a batch into memory. Start with one second at 192 × 108. A single batch is limited to 1 GiB of output tensors, excluding working memory. At 1080p output that is at most 43 frames. Trim before loading large videos.

## VapourSynth

Install the wheel into the Python environment used by VSPipe. Configure WAVE_MODEL_DIR, then run `python check_wave.py`, followed by `vspipe wave.vpy .` to process six generated frames without writing video. Replace the source in [wave.vpy](wave.vpy) with constant-size normalized planar RGBS. For YUV sources choose the correct color matrix and range explicitly.

```python
from wave_sr_local.vs import upscale
upscale(source, scale=2, history=1).set_output()
```

Each output reconstructs a bounded window of 0–8 previous frames. A value of 1 costs up to two model steps per output. This avoids shared temporal state when the host requests frames concurrently or out of order. A _SceneChangePrev marker or a large RGB change resets context. Long shots can differ from continuous Desktop inference. Reduce host concurrency if memory is limited.

## What was tested

Windows x64, CPU. ComfyUI 0.49.0 with frontend 1.61.21 and PyTorch CPU 2.10.0 ran both UI workflows. The API tests produced 202 × 154 and 404 × 308 from 101 × 77. A one-second 192 × 108 demo produced 24 frames at 384 × 216 and 24 fps. VapourSynth R82 passed shuffled requests at both scales with histories 0, 1 and 3. A 192-frame stress test used 160 × 90 inputs and history 1, with eleven reference checks at each scale. These are integration checks, not HD performance measurements.

VSPipe passed with Python 3.12 and ONNX Runtime 1.23.2. The Windows Store Python 3.13 build loaded the Python module but failed to initialize its DLL in VSPipe. Linux and macOS host integrations have not been independently tested. [Model limitations and training provenance](https://github.com/meylim/WaveSMFA-DyVSR/blob/main/docs/REPORT.md).
