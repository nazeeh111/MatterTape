# MatterTape

Two buttons write a short history into a sliding strip. Seven windows tell you what happened, even if you read one of them wrong.

MatterTape compiles a bounded memory rule into printable geometry. Each press moves a pawl to a fixed stop. The tooth it catches depends on where the previous press left the strip. That lets **ABA** and **BAA** leave different records even though they have the same counts and final input.

![Model comparison. ABA travels 142.5 mm and reads 1100110. BAA travels 157.5 mm and reads 0110100.](builds/exact/readout.svg)

**Research prototype · unprinted.** The proofs, exported geometry and ideal contact model have been checked. Force, retention, reliable return and wear still need bench trials.

[Paper](PAPER.md) · [State diagram](builds/exact/tree.svg) · [Print guide](FABRICATION.md) · [Blind test](protocol/README.md) · [Model replay](protocol/replay.txt)

## Try one wrong bit

With Python 3.10 or newer, run this from the repository root. No CAD installation is needed.

```sh
python3 check.py exact 0100110
```

The answer is **ABA**. The first bit was flipped from the correct `1100110`. The decoder takes only the readout. It receives no count or timing information. Try `0110100` for BAA, or run `python3 demo.py` to replay every history from the exported geometry.

## What the numbers mean

| Result | Evidence |
|---|---|
| 15 histories, including no presses | [Displacements and readout words](builds/exact/decode.csv) |
| 7 indicators, 120 correctable readings | [Minimum-width proof](PAPER.md) and [exhaustive checker](check.py) |
| 43 changes between settled words | [All 14 transitions](builds/exact/edges.csv) |
| 239 changes when every passing row is sampled | [237 is optimal for this row order at endpoint cost 43](optimize.py) |
| 11 printed pieces and 8 stock pieces | [Bill of materials and assembly](FABRICATION.md) |

The one-error guarantee applies to reading a correct write. A slipping pawl can leave a valid word for the wrong history. The [bench protocol](protocol/README.md) checks actual position separately from the reader’s answer.

## Start small

1. Print the [fixture](builds/fixture/), including one of each STL, then cut the stock and [cover](builds/fixture/shroud.svg). Use [the short diagram](builds/fixture/tree.svg) and [qualification gate](design.md). Only the numerical pilot and CAD tests have run.
2. After a successful fixture, use the [recorder](builds/exact/). Its [STEP](builds/exact/assembly.step) shows placement. [Decode table](builds/exact/decode.csv) lists the word, displacement `x` and local mark coordinate `at`, both in mm. [Edge records](builds/exact/edges.csv) give free travel and loaded travel for each isolated transition.
3. [Holdout](builds/holdout/) is the independently specified modulo-three rule. [Repetition](builds/repeat/) uses twelve windows. [Hand](builds/hand/) and [native](builds/native/) contain lookup tables only. [Build metrics](builds/summary.json) describe model outputs, never bench performance. [The paper](PAPER.md) compares all four full-history arms.

The proof covers 43 **settled endpoint** changes. Intermediate rows pass the station. Under continuous viewing this design exceeds 43. Return, force, incomplete presses, reset effort and wear are physical questions. The intended stop force ceiling is 5 N. There is no physical recording or observed trial data in this release.

## Run without CAD

Use Python 3.10+ from this directory, with assertions enabled. No packages are needed for these commands. The decoder accepts exactly the displayed bits in order from bit 1, with no spaces. A dash denotes an empty history.

```sh
python3 demo.py
python3 check.py exact 0100110
python3 check.py
python3 sweep.py
python3 optimize.py
python3 tests.py
python3 compiler.py specs/holdout.json builds/my-rule
```

The example decodes to ABA. The checker verifies source and output digests first, then parses actual meshes, evaluates contact order from every parent, tests error balls, compares the challenge key and writes edge logs. The sweep assumes a stationary rack during return. The tests include an obstructing tooth, invalid horizons, all received words, regenerated layouts and synthetic measurement joins. Run from an unchanged release when checking its hashes.

## Change the rule and regenerate

Use [the Moore schema](specs/contract.md) or [the history rule](specs/exact.json). Each state has A and B successors and a nonempty output label. The compiler expands the prefix tree through depth 1, 2 or 3. Use a new empty destination per invocation. Choose ordinary trusted text labels for CSV use. The compiler does not need a prompt or an expected-answer file.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 compiler.py specs/exact.json builds/custom --cad
```

The checked build used Python 3.12 and build123d 0.13.0. On the originating machine ./run-cad selects the existing Stack+ runtime. The compiler directly exports STEP, individual bed-oriented STLs, tape.json, decode.csv and a measured manifest. No CAD GUI required. The wrappers below rebuild the supplied set. The view PNGs use an optional local lab-hardware-cad snapshot utility. They are included and unnecessary for the geometry checks. The shroud and diagram scripts target the named reference builds. For custom depth 2 and 3 rules with the same width reuse the corresponding fixture or exact cover. A depth 1 layout has no supplied shroud.

```sh
./generate fixture fixture
./generate exact exact
./generate holdout holdout
./generate repeat exact --repeat
python3 cover.py
python3 diagram.py
python3 readout.py
python3 comparisons.py
python3 pilot.py
python3 check.py
python3 sweep.py
python3 optimize.py
python3 tests.py
python3 demo.py
```

[Bench forms](protocol/example/) are empty except for IDs, assignments and delays. Generate new private IDs before use. Preserve nonconforming attempts. [Review](review/first.md) and [resolutions](review/dispositions.md) explain why the skin and B→BB check matter. No printer or submission service was used.
