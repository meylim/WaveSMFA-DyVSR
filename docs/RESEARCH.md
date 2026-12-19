# How Wave reconstructs anime video

[Overview](../README.md) · [Measurements](BENCHMARKS.md) · [Model source](../src/models/wavesmfa_dyvsr.py)

## Design goal

A soft painted sky and a hard ink line can occupy adjacent pixels. Applying the same sharpening everywhere can change the perceived lighting or turn a soft transition into a hard outline. Wave aims to preserve those differences on an 8 GB consumer GPU. We evaluate detail, reference fidelity, color and frame-to-frame change separately.

## One frame through the network

```mermaid
flowchart LR
  A[RGB frame] --> B[Haar split]
  B --> C[LL and detail stems]
  C --> D[Temporal gate]
  H[Previous state] --> D
  D --> E[12 feature blocks]
  E --> F[New state]
  F --> G[2x or 4x DySample]
  G --> J[Add RGB residual]
  A --> I[Bilinear base]
  I --> J
```

1. **Frequency separation.** A fixed Haar transform rearranges each 2×2 RGB patch into three low-frequency and nine detail coefficients. Separate stems project these to 36 and 60 channels. The spatial grid now contains one quarter as many sites. The [wavelet CNN literature](https://arxiv.org/abs/1805.07071) motivates retaining high-frequency bands when reducing resolution.
2. **Causal recurrence.** A depthwise 3×3 convolution, GELU, pointwise convolution and sigmoid turn the signed and absolute differences between current features and the previous state into a gate. The mix is `g * current + (1 - g) * previous`. First frames bypass the mix. There is no lookahead or explicit motion warping. Fast pans, dissolves and missed cuts can leave trails.
3. **Context and edges.** Twelve blocks mix a pooled modulation branch inspired by [SMFANet](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/6713_ECCV_2024_paper.php) with a local branch using a 13×13 kernel on part of the channels, following the efficiency principle of [PLKSR](https://arxiv.org/abs/2404.11848). A channel mixer follows each spatial update.
4. **Deployment.** Each linear 3×3, 1×1 and identity sum becomes a single 3×3 kernel by adding the smaller weights and identity to its center and combining biases. This follows [RepVGG](https://openaccess.thecvf.com/content/CVPR2021/papers/Ding_RepVGG_Making_VGG-Style_ConvNets_Great_Again_CVPR_2021_paper.pdf). The parameter count goes from 908,526 to 901,326 with both heads present.
5. **Reconstruction.** [DySample](https://arxiv.org/abs/2308.15085) learns where to sample features. Wave uses one stage at 2× and two at 4×. Each head adds a learned RGB residual to a bilinear enlargement of the source. This gives the network a direct path for low-frequency color. The residual can still change hue or brightness.

## Training and provenance

The split assigned 48 source videos to training, seven to validation and eleven to testing, grouped by series. *Sol Levante* was reserved for testing. The training cache contained **2,000 five-frame sequences** (1,000 clean HR, 500 for 2× distillation and 500 for 4× distillation). A separate 140 sequences were used for validation. The 10,000 training frames include close temporal neighbors.

| Phase | Steps run | Logged training time | Point used in the release |
|---|---:|---:|---:|
| Single frame | 24,000 | 47.13 min | 24,000 |
| Three-frame recurrence | 16,000 | 257.00 min | 6,000 |

The training timer restarted after step 4,000 in the second phase. The elapsed entries were 57.19 minutes before restart and 33.26 minutes from restart to the selected checkpoint. Including the first phase gives **137.58 minutes** to the published weights. The full experiment logged about **5 h 04 min** including later checkpoints (47.13 + 57.19 + 199.81 minutes). These are estimates from validation logs and exclude preparation, downtime and export.

The first stage used single-frame crops, multi-scale distillation from Real-ESRGAN Anime 6B and degraded clean sources, with Charbonnier, Haar detail and AlexNet perceptual losses. The second used three-frame sequences, VGG perceptual features, localized artifact weighting, a hinge adversarial loss, temporal consistency and a gate penalty. The second-stage configuration used 256-pixel HR crops, batch three and two gradient accumulation steps.

The released weights are the exponential moving average selected at step 6,000 of stage two. The training collection included commercial animation excerpts and synthetic degraded pairs. Training media remain private. Complete acquisition records are unavailable, so source rights and training overlap cannot be independently verified for every file. This distribution covers inference and export. It excludes training media, optimizer state and the training pipeline. The measurements below are reproducible in design, while exact retraining requires the original training collection and recipe.

## Where Wave fits

| Approach | What it explores | How it relates to Wave |
|---|---|---|
| [Real-ESRGAN](https://arxiv.org/abs/2107.10833) and [Anime 6B](https://github.com/xinntao/Real-ESRGAN/blob/master/docs/anime_model.md) | Blind restoration with synthetic degradation, including a compact anime image model | Teacher and only directly timed neural baseline here. Its sharper rendering can be preferable on very soft sources. |
| [AnimeSR](https://arxiv.org/abs/2206.07038) | Animation-specific video restoration and learned degradation | Highlights why real compression and temporal behavior both matter. |
| [APISR](https://arxiv.org/abs/2403.01598) | Anime production processes, line recovery and color artifacts | Motivates inspecting contour shape and color separately from sharpness. |
| [MIA-VSR](https://arxiv.org/abs/2401.06312) | Masked inter-frame and intra-frame attention | Wave uses a dense convolutional gate to reuse temporal features. |
| [InstaVSR](https://arxiv.org/abs/2603.26134) | Efficient diffusion-based video reconstruction | A different route to perceptual detail. Wave uses one recurrent feed-forward pass per active frame. |

These are research references and design influences. They do not form a common leaderboard. The [original 4K pilot](BENCHMARKS.md) uses two clips from one title. The [four-film technical report](REPORT.md) adds a second set of 1080p measurements, including a native 2× FSRCNN baseline and a separate repeat of the 4K pilot. See also [LPIPS](https://arxiv.org/abs/1801.03924) and the [perception–distortion tradeoff](https://arxiv.org/abs/1711.06077) for why perceptual and pixel scores can disagree.
