# MatterTape

Two presses of A and one of B can mean **ABA** or **BAA**. A passive strip records the order. Seven windows identify the entire history from zero to three presses, even if one window is read incorrectly.

![ABA and BAA have identical counts and final keys. Their seven-bit patterns differ.](builds/exact/readout.svg)

**Unprinted research prototype.** The coding bounds are proved. The nominal contacts and exported geometry pass digital checks. The 5 N input target, return, retention, wear and reset effort still need a bench. No physical trials or video have been recorded.

[Paper (PDF)](output/pdf/paper.pdf) · [arXiv source bundle](paper/source.tar.gz) · [State diagram](builds/exact/tree.svg) · [Print guide](FABRICATION.md) · [Blind protocol](protocol/README.md) · [Decoder card](builds/exact/card.svg)

## Try a single error

With arrows pointing right, read from the **1 on the B side toward A**. A dark recess is 1. Read after full release. Split `0100110` into row `0100` and column `110` on the [paper card](builds/exact/card.svg). The answer is **ABA**. The error was in the first bit of `1100110`. The reader never gets a count.

From the checkout root, Python 3.10+ works without any packages for the following checks. Run without optimization.

```sh
python3 check.py exact 0100110
python3 check.py exact 0110100
python3 check.py exact 1111111
python3 check.py
python3 demo.py
python3 tests.py
```

The first three answers are `ABA`, `BAA` and `REJECT`. The fourth command audits the shipped files **before** regenerating anything. The replay follows contacts from the rack meshes. A dash means the empty history. [All 120 corrected readings](builds/exact/readouts.csv) include each clean case as flip 0. [All 14 transitions](builds/exact/edges.csv) start separately at their assigned parent.

### Which window resolves the reading?

Use the study decoder on public examples. Quote a pattern containing `?` so the shell passes it unchanged.

```sh
python3 check.py exact '01?0110' --explain
python3 check.py exact '01?0110' --json
python3 check.py ring 0011001 --explain
```

| Possible output | Stored word | Known difference | Window 3 |
|---|---|---|---|
| ABA | `1100110` | 1 | 0 |
| BAA | `0110100` | 6 | 1 |

**Recheck window 3.** Both candidates have already used their one allowed mismatch. Reading 0 leaves ABA, and reading 1 leaves BAA. The ring example has a unique output, blue. Several histories can produce that color.

The plain command still requires a complete binary word. Both diagnostic modes assume a valid settled word and at most one error across **all** observed windows, including any reread. A partial word can have zero, one or several compatible outputs. In JSON, `output` is null unless it is unique. Differences and reread positions start at 1. Keep diagnostics out of the [blind reader workflow](protocol/README.md).

<details>
<summary>How does the decoder choose a minimum set?</summary>

Start with every stored word differing at most once on known positions. A candidate with one difference has no spare error left. A candidate with none has one. On a selected set of unknown windows, two candidates remain confusable exactly when the number of positions on which they differ is at most the sum of their remaining budgets. In that case, partition those differences between the two budgets to form a shared observation. Conversely, every shared observation must spend at least one of the two budgets at each differing position.

The decoder tries subsets in order of increasing size and stops at the first separating every pair. This gives a smallest fixed set to read together, conditional on the assumptions. The original [distance-three guarantee](https://ocw.mit.edu/courses/18-200-principles-of-discrete-applied-mathematics-spring-2024/mit18_200_s24_lec21-22.pdf) ensures that reading every unknown window suffices. For related background see [list decoding](https://www.cs.cmu.edu/~venkatg/teaching/au18-coding-theory/lec-scribes/list-decoding.pdf). Run `python3 test_readout.py` to check all 2,187 seven-window patterns against explicit completions for each seven-window build and control.

</details>

## How a press writes

Both pads slide to the right. The current rack position determines how far each hook travels before it meets its first square tooth face. The remaining stroke carries the strip to a stop-referenced coordinate. The opposite hook must ride over sloping backs. On release a band recharged by the press must return the pad while a brake holds the strip. The fixed mask exposes one row of prewritten marks. There is no separate counter, clock, battery, motor or sensor in the writer.

The read guarantee presumes a correct write. A half-stroke on B from reset can expose a valid A in the [partial-stroke simulation](builds/exact/partial-model.csv). A code cannot detect every mechanical misindex.

| Design question | Result |
|---|---|
| Smallest protected display | 7 binary indicators for 15 histories. The 120 radius-one inputs are disjoint. |
| Smallest total change at that width | 43 settled differences, including one edge of weight 4 and thirteen of weight 3. |
| Cost of viewing the moving strip | 239 changes at sampled row centers and 453 for an ideal point sample resolving blank gaps. The sharp row-center bound at 43 for this order is 237. The open strip exceeds 43 during motion. |
| Cost of irreversible bits | 12 set-only positions, or 15 with disjoint banks. Both admit 42 settled changes. [Witnesses](builds/constraints.csv) |
| Hidden mechanical state | 1 continuous displacement with 15 valid positions, plus 2 returning keys and 2 transient flexures. Invalid resting positions are possible. |
| Parts and size | 13 printed + 8 stock = 21 pieces. 100.107 cm³ of printed solid, complete envelope 440 × 130 × 18.2 mm. |
| Reset | Manual service. At an assumed 0.65 N, a 180 mm translation costs 117 mJ. Total including access and reseating is unknown. |
| Total implementation | 14 drive faces, 105 binary sites, 49 recesses, 7 apertures, 2 return paths and 2 brake patches. Over all edges, 750 mm of rack travel and 54 overruns. |

See the [proof and evidence index](PAPER.md) for assumptions and the [independent review](review/revision.md) for the tilted-key counterexample, keeper revision and remaining yaw risk.

## Print and test in this order

| Build | Use | Files |
|---|---|---|
| [Short fixture](builds/fixture/) | Test single pickup, AB/BA after unloading, and reset before scaling. | [STEP](builds/fixture/assembly.step), [board](builds/fixture/board.svg), [shroud](builds/fixture/shroud.svg), [states](builds/fixture/tree.svg), [card](builds/fixture/card.svg) |
| [Exact recorder](builds/exact/) | Recover every prefix through length three. Compare A/AA and ABA/BAA. | [STEP](builds/exact/assembly.step), [board](builds/exact/board.svg), [shroud](builds/exact/shroud.svg), [six views](builds/exact/views.png) |
| [Five-lamp ring](builds/ring/) | Fresh blind transfer rule. B and AB both show blue. A next gives different answers. | [Specification](specs/ring.json), [independent key](specs/ring-expected.json), [STEP](builds/ring/assembly.step), [states](builds/ring/tree.svg) |
| [Modulo three](builds/holdout/) | Original separate transfer challenge. AB gives amber and BA gives violet. | [Specification](specs/holdout.json), [key](specs/expected.json), [STEP](builds/holdout/assembly.step) |
| [Triplication](builds/repeat/) | Repeat four binary label bits three times each. | [STEP](builds/repeat/assembly.step), [table](builds/repeat/decode.csv) |

Use one of each STL in the chosen folder. The STEP contains the printed bodies. The [fabrication guide](FABRICATION.md) covers the added stock, tight fits and the mandatory unscored fixture gate. The [comparison table](builds/comparison.json) includes a [hand-built control](builds/hand/transfer.svg) and two independent engineering proposals with [parallel](review/native.md) and [opposed](comparisons/opposed/proposal.md) cams. The comparison uses a common future print and trial budget. There is no physical ranking.

## Regenerate from a clean checkout

Clone the repository and enter its root. Inspect the shipped artifacts first.

```sh
git clone https://github.com/nazeeh111/MatterTape.git
cd MatterTape
python3 check.py
```

Use Python 3.12 for CAD. A standard Python setup needs the pinned dependency. Skip the setup block when an existing Python environment already provides build123d 0.13.0 or a Stack+ CAD runtime is available.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Run the same commands on either setup.

```sh
./rebuild
python3 check.py
python3 check.py exact 0100110
python3 check.py ring 0011001
python3 demo.py | diff -u protocol/replay.txt -
```

Expect `ABA`, `blue` and an empty diff. The [rebuild script](rebuild) compiles all five physical layouts, draws the templates, updates the evidence logs, and runs the software and geometry checks. [The CAD reader](step_audit.py) reopens each STEP, compares placed mesh vertices and volumes, probes contacts and marks, and checks home overlap. [The independent checker](check.py) uses the standard library only, with measured sections from [inspection.py](inspection.py). It verifies hashes, source rules, blind keys, decoder tables, serialized logs, aperture placement, first contact and every received word. Use `python3 check.py --write` only to refresh derived edge and readout logs after intentional regeneration. CAD kernels may serialize equivalent geometry differently. The PNG inspection views are supplied references, outside the build and test dependency chain.

For a new trusted JSON rule use [the contract](specs/contract.md). A and B successors must exist for every state. Use plain text labels safe to import as CSV and an empty output folder. The first command emits the position program and decoder without CAD. The second additionally writes the printable solids.

```sh
python3 compiler.py specs/ring.json builds/my-table
./run-cad compiler.py specs/ring.json builds/my-ring --cad
```

The compiler supports depth 1 through 3 and retains one physical row per prefix. For the same depth and width, reuse the corresponding board and cover. No depth-one stock template is provided. Output colors in the transfer examples are labels returned by decoding the binary windows.

## Reproduce the paper and bench forms

Run `python3 paper/build.py` with pdfLaTeX on PATH. It packages [the complete manuscript](paper/main.tex) as a single-file archive, extracts that archive and runs two passes with shell escape disabled. The paper contains no logo, attribution guess or institutional affiliation. Add an approved author line before submission.

Run [the protocol](protocol/README.md) with a private seed before fabrication trials. The public [example](protocol/example/) and [fixture forms](protocol/fixture/) are empty plans. Keep scored data and raw footage out of the tracked examples. [Simulation outputs](builds/simulation.json) and the [force screen](builds/screen.json) are model results only.
