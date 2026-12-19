# Model card · WaveSMFA-DyVSR 1.0

[Overview](../README.md) · [Architecture and training](RESEARCH.md) · [Evaluation](BENCHMARKS.md) · [Video inference](VIDEO.md)

[Four-film technical report](REPORT.md) · [1080p scores](results-1080p.csv) · [4K repeat](results-4k-repeat.csv)

Wave v1 showed lower color error on synthetically degraded inputs than on competing reconstructions of the same inputs. Bicubic had lower color error on clean input. The private training corpus and incomplete provenance records limit independent verification. See [training and provenance](RESEARCH.md#training-and-provenance).

| Field | Release |
|---|---|
| Maintainer | [meylim](https://github.com/meylim) |
| Task | Causal super-resolution of SDR anime frames and video |
| Weights | [wave.pth](../weights/wave.pth) · PyTorch state dictionary · 3,718,712 bytes |
| SHA-256 | `4be8e8cc3d1c9b87631df09936e990bf270f8b6a9e4b390c94e5c94347fd9bb6` |
| Configuration | Width 96, 12 blocks, kernel 13, two DySample heads |
| Input | RGB floats in [0,1], N×3×H×W |
| Output | RGB at 2× or 4× and the next hidden state |
| State | N×96×ceil(H/2)×ceil(W/2) |
| License | [BSD-3-Clause](../LICENSE) for Wave code and weights |

### Python example

```python
import torch
from wave_image import load_model

device = "cuda" if torch.cuda.is_available() else "cpu"
model = load_model(device)
state = None
with torch.inference_mode():
    for frame in torch.rand(3, 1, 3, 72, 128, device=device):
        output, state = model(frame, state, scale=2)
        rgb = output.clamp(0, 1)
        print(rgb.shape)
```

Replace the random tensors with successive RGB frames. Reset state to `None` on cuts, source changes and size changes. PyTorch returns an unclipped residual sum. The TensorRT wrapper clamps it. Use the same head throughout one shot.

### Limits

The trained prior can soften fine lines, invent contours and alter text. Inspect subtitles, logos, thin highlights, pans and scene cuts carefully. Avoid using reconstructed details as evidence of what was in the source. Real-time throughput depends on input size, hardware and repeated frames. The checkpoint does not interpolate frames. See the [benchmark protocol](BENCHMARKS.md) before comparing scores.

### Citation

Cite *meylim, WaveSMFA-DyVSR, version 1.0.0*, with the [tagged source](https://github.com/meylim/WaveSMFA-DyVSR/tree/v1.0.0). Cite the relevant [papers](RESEARCH.md) separately when discussing the underlying methods.
