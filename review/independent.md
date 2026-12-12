# Independent mechanics and readout review

Reviewed Stack+ packet `9c2ef45890207bb7cd1b0ebcc89bf66b170eabf39316a9ef187a122a20d25942`. This is a read-only assessment of that version. The review question gives the guided pair of leaves precedence.

**Decision.** The exported geometry supports the nominal planar write table and a seven-bit, one-error-correcting final readout. Release as a calculated prototype with a conditional write model is defensible. A claim that the exported guides enforce the commanded motion, or that every ordinary full press writes reliably, would be premature. I found an admissible geometric bypass of a tooth and a separate source of axial error. Neither establishes that a completed mechanism must fail.

## Reconstruction

On the printed rack each rail has seven square left faces, a 0.8 mm land and 3.6 mm run for a 3 mm fall. The left and right channel stops are at x = 59.25 and 248. The key body is 127 long and its tooth-facing edge is 65 ahead of its rear. The edge travels from x = 124.25 to 186. At rack offset p the first available driving face on the pressed side is the least f with f + p > 124.25. The nominal held position is 186 − f. During this advance the idle tip rides over intervening ramps. During return the driven tip departs its target and passes earlier ramps while the brake must hold the rack. The stroke supplies the timing. The rack offset retains the prefix and hence also the count. This assumes no skipped pickup, slip or incomplete return.

I extracted the faces and pocket rectangles from the binary STL vertices, inferred the aperture centers from the flipped mask, and generated this table by traversing the prefix tree from zero. Gaps and offsets are mm. The two right columns count idle overruns on drive and active overruns on return.

| Result | Face | Free stroke | Position | Bits | Idle | Return |
|---|---:|---:|---:|---|---:|---:|
| A | 156 | 31.75 | 30 | 0011110 | 1 | 1 |
| B | 126 | 1.75 | 60 | 0000111 | 2 | 2 |
| AA | 111 | 16.75 | 75 | 0011001 | 2 | 2 |
| AB | 96 | 1.75 | 90 | 0101010 | 3 | 3 |
| BA | 81 | 16.75 | 105 | 0101101 | 3 | 3 |
| BB | 66 | 1.75 | 120 | 0110011 | 4 | 4 |
| AAA | 58.5 | 9.25 | 127.5 | 1001011 | 3 | 3 |
| AAB | 51 | 1.75 | 135 | 1010101 | 3 | 3 |
| ABA | 43.5 | 9.25 | 142.5 | 1100110 | 2 | 2 |
| ABB | 36 | 1.75 | 150 | 1111000 | 2 | 2 |
| BAA | 28.5 | 9.25 | 157.5 | 0110100 | 1 | 1 |
| BAB | 21 | 1.75 | 165 | 1001100 | 1 | 1 |
| BBA | 13.5 | 9.25 | 172.5 | 1010010 | 0 | 0 |
| BBB | 6 | 1.75 | 180 | 1100001 | 0 | 0 |

The empty word is 0000000. The seven aperture centers lie at y = −13.2 through +13.2 with pitch 4.4. The nominal in-plane margins of a centered 2.4 × 2.0 aperture inside each 5 × 3.4 pocket are 1.3 axial and 0.7 lateral. The 49 recesses need contrast. Full coverage through the mask, viewing angle and actual binary decisions require tests.

All fourteen contacts agree with the evidence. There are 27 overruns each way. The finite hook width matters. At engagement d the hook can meet a ramp from a face separation of 1.2 + 0.8 + 1.2d, or 3.62 nominal and 4.52 at d = 2.10. The smallest behind-face separation at a settled row is 5.75, leaving 2.13 nominal clearance. All 1,792 combinations of signed ±0.70 axial gap perturbations preserve pickup in that model. The released offsets from independent signs on the stated tip, face, lag and slip terms are −0.45, −0.30, −0.25, −0.10, −0.05, +0.10, +0.15 and +0.30. These yield the reported 3,200 continued cases, with maximal absolute held, released and gap errors of 0.35, 0.45 and 0.65 respectively. The assumed errors have to include real guide motion for the bounds to apply.

The 105 word pairs split into 49 at distance three, 49 at four and seven at seven. I independently compared all 128 received words with the fifteen masked words. Each of the 120 clean or one-flip inputs decodes uniquely. The other eight reject. Of 315 two-flip cases 294 yield another valid history and 21 reject. The fourteen endpoints cost 43 changes. The adjacent-row and blank-between-row conventions instead give 239 and 453. Neither is a measured optical transition count. The modeled 1%, 50%, 90% partial presses move the rack in 0, 13, 14 cases and change the decoded parent in 0, 13, 12. The read guarantee starts after a correct write.

The seven-bit endpoint target is tight. Six bits cannot pack fifteen disjoint radius-one balls. If all fourteen tree edges had distance three, ten words at depths one and three would share parity. Their pairwise distance would be at least four, demanding at least 180 total pairwise differences. Seven columns of ten bits can supply at most 7 × 25 = 175. At least one edge must therefore cost four or more.

## Findings in order of consequence

### High for any claim of forced pickup — vertical freedom permits a missed first B

The key slides on a z = 2.8 floor. The printed sidewalls and end stops do not cap the body near the pad. The mask roof over the key is at z = 8 for x = 181 to 191. Assume nominal 12 mm fold height from the shroud and no additional hold-down. In the first B press let s be key advance and tilt the key about its front bottom edge. A point with local axial coordinate u relative to the front and height w above the bottom then has

    x = 186.25 + s + u cos(a) + w sin(a)
    z = 2.8 − u sin(a) + w cos(a).

Increase a from zero to 0.047 rad by s = 1.25, maintain it through s = 8 and reduce it to zero by s = 9.25. Continue horizontally to the stop. The hook initially ends at x = 125.681 at s = 1.25, short of the first B face at 126. While passing that tooth its bottom is at least 2.8 + 62 sin(0.047) = 5.713, above the 5.6 tooth. Its trailing edge is past x = 131 at s = 8, beyond the end of the ramp at 130.4. No B tooth lies farther forward. The body top stays below 11.165, the pad remains in the slot, and the body under the mask stays below 5.89 during the tilt. I also checked the relevant box extrema at 6,176 poses. This path can reach the stop with the rack still reading empty. A brake holding through the return preserves the error.

This is a possible rigid motion of the printed parts. It requires the pad to rise. The packet does not specify a load direction, return attachment or hold-down that would prove or exclude this trajectory in use. I did not infer that hand pressure will excite it. **Resolving observation.** With the actual cover and return fitted, observe side-on hook height and first contact under the allowed pad pushes, including low downward preload. Establish positive vertical engagement during pickup and drive, and confirm the intended face and settled row. A restraint or a fixture that bounds pad attitude must be included in the evaluated build if relied upon.

### Medium to high for pickup accuracy — planar play can exceed the assumed tip-position budget

At the end of the first A stroke, yaw the rigid key clockwise by 0.009 rad, with its front outer corner at x = 248 and rear outer corner at y = 56.30. For local u from rear to front and v from the outer edge toward the rack, use

    x = 248 + (u − 127) cos(a) + v sin(a)
    y = 56.30 − u sin(a) + v cos(a).

The rear outer gap is 0.10 and the inner wall ends at x = 178.25 with 0.184 gap. The anchor stays above y = 32.375. The hook reaches y = 32 at x = 185.78907, a 0.21093 axial loss **before flexure**. Interpolating yaw and rear displacement from zero after first A pickup leaves positive rail clearance through the drive. This offset exceeds both the ±0.10 assigned to the tip datum and the separate 0.15 allowance for load lag when compared with either in isolation. It need not corrupt a row or exceed the full combined error budget. Whether the stop squares the key depends on loads. **Resolving observation.** Measure the loaded driving face relative to the actual rack at pickup, during travel and at the stop with both directions of guide play. Account for the resulting total positional error in the continued-history bound.

### Medium — the nominal force screen is reproducible and sensitive to allowed dimensions

I condensed the stated two-by-two end stiffness separately and recomputed the stiffness, ramp resistance, contact force, opening, overlap, lag, input force and reserves for the two nominal cases and all 54 grid cases. They agree. The original's 0/27 and guided design's 18/27 passes rank hypotheses. In the guided grid two cases miss the overlap threshold and seven miss the stricter 0.20 N backdrag threshold. The nominal guided case gives 2.3373 N peak, 1.0730 mm overlap, 0.0510 mm lag and 0.2127 N hold and return reserves.

The same model at E = 2000 MPa, μ = 0.35 and d = 1.35 changes reverse load from 0.18494 to 0.23977 N when leaf width and thickness move from 1.20 × 2.40 to the permitted 1.30 × 2.50. A passing case then fails backdrag. At E = 2400, μ = 0.35 and d = 2.10, the 0.34523 N reverse load already fails backdrag and leaves only 0.00477 N of nominal hold and return reserve. Width 1.21 alone raises this to 0.35319 N and makes both reserves negative. The zero-end-moment approximation during overrun also omits a moment from ramp contact away from the leaf centroid. These are conditional sensitivities, with no failure probabilities. **Resolving observation.** Measure actual leaf sections, peak reverse and guide forces, brake holding and breakaway, return at the weakest point, lag and loaded overlap. Include repeated overruns and the return after B→BB. Evaluate the actual build against all gates before scoring.

### Medium for readers — bit order is consequential

The shroud shown with arrows pointing right has a vertical aperture column. Bit one is at the B end by the printed 1. The CLI expression “first aperture on the left” in `check.py` could be read as a physical direction. Reversing an otherwise clean column maps 12 of 15 histories to a different accepted result. For example AA becomes 1001100, exactly BAB. **Resolving observation.** Give a reader the shroud and instructions alone and verify that AA is entered as 0011001, starting at the printed 1 and reading toward A. An explicit direction would remove the ambiguity.

## Scope and remaining evidence

I compared all 752 part vertices from STEP after the indicated assembly transforms against the bed-oriented STL coordinates transformed by the manifest placements and mask flip. All eleven vertex sets agree at 0.0001 mm rounding. The eleven printed parts sum to 93.18836 cm³ and their longest side is 196.75 mm. The printed assembly spans 376 × 120 × 15.2 mm in the nominal operating range. The shroud top is 440 × 126 and its flat blank 464 × 150. These scopes differ. Clearances at neutral include 0.40 per key side, 0.40 per rack side, 0.40 under the hook above the rack body, 2.0 from rib end to anchor at home, 0.90 to the rib at 2.10 lift, 1.20 under the center mask above the unmarked rack surface, and 2.0 around the pad ends at the slot limits. Ordinary ±0.30 print variation cannot certify these fits. Printed volume and piece size fit the comparison allowance. Brake, fastenings, return, base and cover details, manual spreading through reset, reset work, counts of auxiliary items and measured active envelope need their own records. Reset must restore the rack against zero and both tips to their unloaded state. A qualitative reset sequence supplies no measured work. Physical results remain open, including all comparison builds.

I used only the packet listing and its members through `stack+ review show`. Requirements and design read were `tmp-work/review-question.md`, `brief.md` and `guided.md`. Evidence read under `builds/exact/` was `manifest.json`, `tape.json`, `decode.csv`, `edges.csv`, `readouts.csv`, `sweep.csv`, `shroud.svg`, `rack.stl`, `mask.stl`, `zero.stl`, `keyA.stl`, `keyB.stl`, `railA.stl`, `railB.stl`, `inA.stl`, `inB.stl`, `outA.stl`, `outB.stl` and the product, placement and vertex records of `assembly.step`. I used `builds/screen.json` and `builds/simulation.json` for comparison. After the independent reconstruction I inspected `check.py`, `inspection.py`, `sweep.py`, `simulate.py` and `mechanics.py` for their conventions and limits. I did not use or run the compiler or tape model, import any project code, solve dynamic contact, verify the complete STEP boundary representation, inspect the unpinned fabrication documents or assess other builds. All review scratch is confined to `tmp-work/goldfish/`.
