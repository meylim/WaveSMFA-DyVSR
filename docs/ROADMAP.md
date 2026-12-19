# Wave · Research and publication roadmap

[Français](ROADMAP.fr.md) · [Model card](MODEL_CARD.md) · [Current evidence](BENCHMARKS.md) · [Baseline file checks](baseline.sha256)

**Question.** On unseen animation titles, can a compact causal model reduce compute while keeping the original color, stroke weight and small facial movements?

**Starting point.** Wave v1 has 901,326 deployed parameters. On the two degraded 4× restoration clips from one title, Wave used 71.76 ms of GPU inference per frame versus 168.66 ms for Anime 6B. Anime 6B had lower LPIPS Alex (0.2705 versus 0.3380). Bicubic had the highest PSNR on clean inputs. The separate color check covers four shots. These results establish a pilot only. Desktop CPU export needs separate measurements.

## Milestones and acceptance criteria

| Stage | Work | Evidence needed to proceed |
| --- | --- | --- |
| P0 · Baseline | Keep v1 weights frozen. Record input hashes, graph versions and [raw pilot results](results.csv). | From the repository root run `sha256sum -c docs/baseline.sha256`. This checks file identity only. |
| P1 · Provenance | Record source, author, transformations, terms, evidence and redistribution decision for each dataset, teacher, dependency and clip. | Separate the public evaluation set from restricted sources. Leave uncertain material out. Document any missing training inputs. |
| P2 · Reproduction | Have an independent tester build from a clean checkout, compare PyTorch and ONNX at both scales on two consecutive frames, then render the same clip. | Publish environment locks, commands, numerical tolerance and results. Require matching frame counts, dimensions and timestamps. Report inference, retraining and benchmark reproduction separately. |
| P3 · Protocol | Freeze a title-disjoint test set, split manifest, seeds and degradation recipes before scoring. Include fine lines, lighting gradients, cuts, pans and mouth-only motion. | Record the planned number of titles, exclusions and effect thresholds before opening the test results. Require a second reviewer to check overlap. |
| P4 · Experiments | Evaluate clean and degraded 2× and 4× independently. Compare bicubic, Anime 6B and a temporal baseline such as AnimeSR where compatible. | Publish paired per-shot measurements, title-level uncertainty, failure examples and matched hardware settings. Separate tiled runs, GPU inference and complete CPU exports. |
| P5 · Independent viewing | Randomize blinded, synchronized A/B clips with an original reference, a tie option and separate questions for color, line fidelity, flicker and preference. | Set sample size, consent and analysis rules before recruitment. Keep usability feedback from GitHub separate. |
| P6 · Paper and archive | Draft a technical report, attach the protocol, references, negative results, scripts, hashes and a model card. | Independent rerun and rights review before a preprint, a versioned Hugging Face model card or a Zenodo DOI. If blocked, publish only the verified subset and list missing evidence. |

## First experiment to run

Select a held-out clip with a still background and changing lips. Annotate mouth and background regions on the master. Include a truly static interval and a hard cut. Run every frame, compare recurrent inference with state reset on every frame, and test the cut reset separately. Record missing or repeated timestamps, mouth-region frame differences relative to the reference, background flicker and trails after the cut. Review the worst examples at native scale.

Report PSNR, SSIM, LPIPS, CIE76 and temporal error beside median and p95 latency, peak memory and model size. Record resolution, precision, warm-up, decoding and encoding costs. Use titles as resampling units. A single title cannot support a cross-title confidence interval.

**Current status.** File inventory prepared. Independent replication, broader benchmarks, panel results, manuscript submission and archival identifiers remain pending.
