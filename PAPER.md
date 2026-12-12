# Optimal single-error readouts for short mechanical histories

[Read the paper](output/pdf/paper.pdf) · [LaTeX](paper/main.tex) · [Single-file arXiv bundle](paper/source.tar.gz)

The manuscript reports a proof, a construction and a digital test. No prototype has been printed. The following links connect the claims to the artifacts used to test them.

| Pages | Claim | Evidence |
|---|---|---|
| 1–2 | Distinguish all prefixes, without a count. Six bits fail sphere packing. A total of 42 at width seven would put ten codewords into a parity class of capacity eight. | [Table](builds/exact/decode.csv), [enumerated readouts](builds/exact/readouts.csv), [certificate](bounds.py) |
| 3 | Irreversible indicators need twelve positions. Separate level banks need fifteen. The row-center minimum at width seven and settled cost 43 for breadth-first order is 237. | [Constructive witnesses](builds/constraints.csv), [two parity bounds and search](optimize.py) |
| 4–5 | The greatest required displacement within one stroke selects the first tooth. A larger eligible destination shadows the requested one. | [Minimal order pilot](pilot.py), [compiler](compiler.py), [state diagram](builds/fixture/tree.svg), [individual edges](builds/exact/edges.csv) |
| 6–7 | Positive drive and return margins depend on actual tolerances. An earlier tilt path is excluded by revised keepers. A separate skew risk remains. | [Geometry](tape_model.py), [independent STEP checks](step_audit.py), [pose regression](poses.py), [review](review/revision.md), [linear screen](mechanics.py) |
| 7 | Writing the wrong row can produce a valid word. Two wrong bits can silently miscorrect. | [Continued stroke corners and fault injection](simulate.py), [partial strokes](builds/exact/partial-model.csv), [passive overruns](builds/exact/sweep.csv) |
| 8 | Two distinct transfer rules work under the same first-contact model. Repetition costs 45 and the hand control 49. | [Blind ring rule](specs/ring.md), [earlier key](specs/expected.json), [arm metrics](builds/comparison.json), [native proposal](comparisons/opposed/proposal.md) |
| 9–10 | Hidden state, printed and stock parts, size, travel and reset work must be reported separately. | [Assembly and gauges](FABRICATION.md), [trial plan](protocol/README.md), [planned-only trial forms](protocol/example/) |

Two distinctions govern interpretation. The seven-bit optimum counts changes after unloading. A continuously viewed station can flash other codes. The realizability criterion assumes a translating strip with a common stop and ideal independent overrun. It imposes no impossibility result on arbitrary interacting bistable or cam mechanisms. If the grip, return or brake fails in a print, report a failed build under those conditions.

The bibliography is embedded in the source. The three starting studies are [mechanical sequence recognition](https://doi.org/10.1103/PhysRevLett.130.268204), [transition graph design](https://arxiv.org/abs/2404.11344) and [nonlinear-wave encoding](https://arxiv.org/abs/2508.20321). Their mechanisms motivate the comparison. None establishes the behavior of this hardware.
