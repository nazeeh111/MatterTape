# Opposed cam banks · frozen proposal

MatterTape benchmark 1, packet `7257991f7ab322022d942a4a3e85f2f9b7d2283a771bc2c1584a63746d0e58e1`. One passive mechanism, specified before any fixture or print. Dimensions are millimetres unless marked. All performance figures below are calculations or acceptance limits. There are **no physical results**.

## What moves

Two pads slide inward from fixed stations on opposite ends of a horizontal case. Each runs 70 to a hard stop. Release it and let it return before another press. A steel pin under each pad runs through one of seven diverging grooves cut in a common plate. The selected groove pushes the plate left by the required number of pitches. At full travel a trip lifts the pin. It rides clear on return and a second trip lowers it. Both parked pins sit in transverse recesses, so neither obstructs the other pad or reset. A spring detent retains the plate after release.

One plate position stores the complete history. Its seven-window strip is a marked read-only table. There are 15 persistent positions, equivalent to log₂(15) ≈ 3.91 bits, with no further choice of hidden state for a given settled word. Position encodes length as floor(log₂(s+1)). There is no separate counter, clock, powered source or gravity feed. Hidden moving states also include the two shuttle positions, two bistable rockers and detent displacement. Both rockers must be down and both shuttles home at read time. The guide and detent rollers have no meaningful angular state. Hardware encodes 14 transitions and 105 binary tile values.

## Settled readout

Read the seven holes from the A end toward B. Black is 1. For each observed 1 XOR its one-based hole number into an accumulator initially zero. If the result is nonzero, invert the hole at that number. Look up the corrected word below. Reject 1111111. This decoding happens **after** writing. One bad bit is correctable. A mechanical misindex can produce another valid history.

| s | History | Holes 1–7 | A next | B next | Changes into s |
|--:|:-------:|:---------:|-------:|-------:|---------------:|
| 0 | empty | 0000000 | 1 | 2 | — |
| 1 | A | 1110000 | 3 | 4 | 3 |
| 2 | B | 0111100 | 5 | 6 | 4 |
| 3 | AA | 1011010 | 7 | 8 | 3 |
| 4 | AB | 1100110 | 9 | 10 | 3 |
| 5 | BA | 1001100 | 11 | 12 | 3 |
| 6 | BB | 0101010 | 13 | 14 | 3 |
| 7 | AAA | 0010110 | — | — | 3 |
| 8 | AAB | 0011001 | — | — | 3 |
| 9 | ABA | 0100101 | — | — | 3 |
| 10 | ABB | 1000011 | — | — | 3 |
| 11 | BAA | 1101001 | — | — | 3 |
| 12 | BAB | 1010101 | — | — | 3 |
| 13 | BBA | 0110011 | — | — | 3 |
| 14 | BBB | 0001111 | — | — | 3 |

A and AA end 12 mm apart. ABA and BAA also end 12 mm apart. Minimum code distance is 3. The 15 words have 120 disjoint clean or single-error readings. Eight remaining readings are rejected. Thirteen changes of weight 3 plus one of weight 4 give **43**.

Six holes would provide only 64 strings for 15 disjoint single-error balls of size seven, so seven holes are necessary. Three changes per edge would force depths 0 and 2 into one parity and depths 1 and 3 into the other. The latter class would need 10 words. In one parity class minimum distance becomes 4. For 10 words, the 45 pairs would then require at least 180 total bit differences, whereas seven columns contribute at most 7 × 5 × 5 = 175. Thus 43 is minimal for this settled-pattern metric. The plate travels 63 pitches over one traversal of all 14 edges. The strip passes **237** ideal black/white boundaries over these moves. In-flight readings can flash and are excluded from the endpoint count.

## Build coordinates

Look down from +z. Use a 200 × 284 flat-stock base, world x = −7…193 and y = −43…241. A is near y = 0. B is near y = 198. Each local inward coordinate v is y for A and 198−y for B. z = 0 is the moving plate top. Plate-local u increases rightward. The plate's world left edge is X = 84−6s. Both pins and the readout lie at world x = 93, hence sample u = 9+6s.

* Print the 102 × 198 × 4.6 plate flat, grooves up. Both banks are 3.00 diameter sweeps to depth 3.20. Park recesses extend across u = 5.5…96.5 and v = 1.5…12 at the same depth. Keep the lands between banks and recesses free of strings. Use a 0.4 nozzle and 0.2 layers. Width, flatness and contact requirements below are measured on finished parts.
* Use four 6 OD × 4 guide rollers on 2 pins under the plate at (u,y) = (4 or 98, 20 or 178). Run between straight stock guide faces at y = 16.95 and 181.05 below the plate. Their total lateral clearance is 0.10. Use low-friction bearing strips across the base at y = 30, 70, 128 and 168, tops z = −4.6. Keep roller heads below z = +0.5. Retain vertically with the center mask and thin edge lips over the first and last 0.9 of y. Set end fences at X = −0.15 and X+102 = 186.15.
* Fit the 90 × 10 × 3.2 rack beneath the plate at u = 6…96, y = 88…98, top z = −4.6. Teeth face +y. Use two short M2 screws from below at (12,92) and (90,92), penetration ≤2.5. Its 15 V bottoms are y = 96.5 at u = 9+6s. Between bottoms the crest is 1.5 higher and each flank has slope 0.5. A vertical-axis 3 OD roller on a 1 pin, x = 93, presses toward −y on a guided spring slide. Roller midplane z = −6.2. Center y moves 98.177…99.5. Spring load increases from 0.60 to 0.75 N across this excursion. Mount the slide below the rack and clear its screw heads.
* Center the strip over u = 6…96 and y = 79.75…118.25. The all-white column is leftmost. Bit 1 is nearest A. Reproduce as thin matte markings. Mount the 198 × 39 × 1.6 opaque mask at x = −6…192, y = 79.5…118.5, underside z = 0.65. Its seven 3 diameter holes are at x = 93 and y = 82.5 + 5.5k for k = 0…6. Support the mask from the sidewalls and keep it clear across the stroke. Use an opaque cover everywhere else, with light-blocking slit lips around the pad stems and a covered reset port. Show just the two marked pads and seven holes. Read approximately normal to the mask.

## Groove program and independent return

Let q be inward shuttle travel, 0…70. For each starting s = 0…6 and c = 1 for A or 2 for B, the centerline is

```
v = 4 + q                         for design path q = 0…72
u = 9 + 6s + 6(s+c)G(q)

G = 0                             q ≤ 10
    (q−10)² / 192                 10 < q < 12
    (q−11) / 48                   12 ≤ q ≤ 58
    1 − (60−q)² / 192             58 < q < 60
    1                             q ≥ 60
```

The stationary x of the pin moves the plate left by 6(s+c) at full dwell, so the detent captures **2s+c**. The strokes span 6…48 of plate travel. Peak slope is 1. The plate is free under an idle pad because its pin center sits at v = 4. A fourth press is out of domain and encounters an uncut land after the recess. Do not force it. Partial or simultaneous presses have no guaranteed result.

Each end uses the following mirrored assembly.

1. Support the moving U-shaped shuttle on two polished 4 diameter rods at x = 93±18, z = 8, free span v = −20…80. Fit 24 long sliding sleeves. The shuttle pivot is transverse, at v = q−4, z = 6. Join the cheeks behind the pivot with a low web at relative v = −13…−9. Keep the center open ahead. Two upright stems over the sleeves carry a common 50 × 14 pad outside the cover. Fix independent shuttle stops at q = 0 and 70. Two matched extension bands at x = 93±25, z = 8, link v = −37 to the shuttle at v = q+1. They supply a combined 0.80…1.30 N including preload, by fixture measurement.
2. In the central fork use a rocker on a 3 transverse pivot. Locate its steel 2.00 diameter follower at x = 93. At the down stop the pin is vertical and its flat end center relative to pivot (v,z) is (8,−8.35), penetrating 2.35 with 0.85 floor clearance. The working arm can be 4 wide by 4 high, centered on z = 6 when down. A second arm carries a transverse 2 diameter trip stud centered at (0,10). Limit rotation by cheek stops to 0° and +30°, positive lifting the follower. Put the limit lugs to the side of the central trip stud. Forward cam resistance loads the down stop.
3. Use a light tension spring offset outboard of the pivot end so its line can cross the pivot projection. In the (v,z) plane relative to pivot the fixed shuttle anchor is (10,0) and the rotating anchor is (−6 cos(θ−15°), −6 sin(θ−15°)). Place this spring at x = 93+9 with the pivot ending before it. Target 0.9…1.2 N tension throughout the 15.87…16.00 span. The longest span at 15° is unstable. The two stops retain the selected orientation. Limit total gravitational and friction torque to 0.30 N mm including any bias.
4. Suspend narrow fixed trips from the opaque roof at x = 93, lower edge z = 13.5. Their contact faces are v = 62.5 and −5.5. With the stud radius included, forward contact starts at q = 65.5. The trip then imposes 10 sin θ = q−65.5 until snap. Even without snap the final stop forces 26.74°, past center. The raised pin has 2.27 minimum clearance. Return contact starts at q = 4.5 and imposes 10 sin θ = q+0.5 until snap. At home it would force 2.87°, on the down side. Both contacts leave 0.5 clearance after a complete snap. The pin lands in the broad transverse recess before any splitter. Mount the trips between the stems, clear of the moving rear web. Cover underside z = 20, pad top ≤32. Keep the base and lower slide within z ≥ −18.

## Tolerances and screening calculations

These limits are hypotheses to test. Accept initial entry only if combined plate registration including yaw is within 0.20, follower location within 0.10, groove wall error within 0.10 and pin diameter 2.00 ±0.02. A side has nominal 0.50 play. The worst additive stack leaves 0.09 clearance. Keep top-surface z error relative to the pivot within 0.35 over the stroke. The chordal centerlines in the model have 4.598 minimum separation between neighboring paths, leaving ≥1.397 wall after 0.10 adverse error on each side outside the shared recess. Verify the two trip locations to ±0.10, stops to ±0.10 and the actual snap in both directions. Keep hole-to-tile registration, including printing and positioning, within 0.60 per direction. This leaves ≥0.65 border to a tile edge at normal view.

Assume slow motion, cam friction coefficient ≤0.18, effective roller drag ratio ν ≤0.04, no guide preload, support-strip drag ≤0.18 N and total free plate drag with guides ≤0.24 N. These are **unmeasured gates**. For unit slope the pin's axial load is bounded by C R, with C = 1.18/0.82 and R the transverse resistance. The detent climb contribution is D = 0.75(0.5+ν)/(1−0.5ν) = 0.413 N. Its downhill restoring force is at least 0.60(0.5−ν)/(1+0.5ν) = 0.271 N on a straight flank.

For a guide span 94, take K = 1+2×43/94 for axial loads acting off center. Add guide drag for transverse drive up to 90 off center and support drag up to 100 off center. A conservative nominal balance is

```
R ≤ 0.18 + D + ν[K(CR + 0.75) + (2×90/94)R + (2×100/94)0.18]
R ≤ 0.819 N (rounded),  pad force ≤ C R + 1.30 + 0.60 + 0.25 ≈ 3.33 N.
```

The last two allowances are loaded shuttle drag and trip effort. Require unloaded return drag ≤0.35 N, so 0.80 exceeds 0.35+0.25. The minimum nominal spring torque beyond center at the forced endpoints exceeds the assumed bias by 0.39 N mm. Verify stalls, static breakaway, guide binding, floor rubbing and detent seating physically. The calculation cannot establish the 5 N target.

## Reset, size, complexity and cost

With both pads fully home, open the concealed left port at y = 99, z = −2.3. Insert a captive blunt 2 diameter shaft toward +x until its shoulder puts its tip at world x = 84, then withdraw it and close the port. One push resets all histories, with up to 91 insertion, 6s loaded travel, 0…14 detent crossings and no separate rearming. Confirm 0000000. At a conditional direct reset load ≤0.80 N, work on the plate is ≤0.0672 J for the longest reset. Port handling and withdrawal are extra and unmeasured.

The plate sweeps 186 × 198, with 84 net slide range. The assembled operating box including pads is 200 × 284 × 50, about 2.84 L. Allow another 100 on the left for the withdrawn reset tool. All long housing, rail support and base members are cut flat stock. Seven principal moving bodies are the plate with rack, two shuttles with pads, two rockers, one detent carriage and the manual reset rod. There are five roller axes, two rocker pivots, four guide rods, four return bands, two toggle springs and one detent spring.

| Printed group | Count × bounding size |
|---|---|
| Plate and rack | 1 × 102 × 198 × 4.6 and 1 × 90 × 10 × 3.2 |
| Shuttle and rocker | 2 × 46 × 28 × 11 and 2 × 20 × 22 × 20 |
| Pad with stems | 2 × 50 × 14 × 28 |
| Rod blocks and trips | 8 × 12 × 10 × 15 and 4 × 8 × 8 × 12 |
| Detent slide and guide rollers | 1 × 15 × 20 × 8 and 4 × 6 × 6 × 4 |
| Reset tool and mask | 1 × 100 × 8 × 8 and 1 × 198 × 39 × 1.6 |
| Spacers, detent roller and stops allowance | 8 × 20 × 12 × 10 |

35 printed pieces or allowances, **239.321 cm³** even filling every listed box. The 198-long parts require an actual usable 198 bed span. Budget at assumed 1.25 g/cm³ and USD 25/kg is ≤USD 7.48 polymer in finished pieces. Allow USD 10–20 stock and markings, USD 12–25 rods, pins, rollers, fasteners and springs. Rounded planning total USD 30–53 per build, USD 90–159 for three plus USD 10–20 for one shared coupon fixture. These are assumptions, excluding labor, printer time, waste, tools, tax and shipping.

## Frozen validation and failure reporting

Use **one** calibration fixture with a short same-process comb section, both limiting slopes, a short V segment, one shuttle/rocker, both end trips, a slider witness and printed registration marks. Use it to measure scale, clearance, flatness, friction, hand force, over-center action and return. Record process compensation once before the three builds. Keep geometry, schedule, threshold and codebook fixed. No scored-run tuning. If the fixture or a build fails a gate, retain the result and record the failure rather than silently changing parts.

Run the shared randomized history schedule on each of three builds. Capture the seven-hole image at reset and after every release with the housing closed, before revealing the target. Record peak force and travel per press, full self-return, reset work, reads and the failed edge on any stall. Check all 14 edges and explicitly compare A/AA and ABA/BAA. Score raw pattern and decoded history separately. Independently flip each hole in each recorded final reading for the error test. Abort a stroke on obstruction or force exceeding 5 N, log a bailout and reset only between histories. Count a stuck return, missing snap, ambiguous aperture, double index or assisted return as a failure. Do not discard it or use a diagnostic open-cover run as a replacement.

The decisive physical test is **BB followed by B**, with the other pad parked. It must translate 48 through eight detent pitches, lift, return without backtracking, reseat and display 0001111. Also inspect the shortest move from empty to A for an under-index. Warped plates, tilted or sticky followers, weak detent seating, spring variability, readout registration and friction are unresolved. Calibration, all three builds, printability, cycle life, actual costs, loads, travel and physical decoding are unknown.

## Companion files

[Assembly drawing](assembly.svg) gives the plan view and three side views. Run `python3 -B drawing.py` to regenerate it. The diagram is a construction reference. Its XML and element geometry were checked, with no raster preview available.

Run `python3 verify.py` for exhaustive readout checks, centerline separation, nominal lift, conditional force arithmetic and solid volume. Add `--emit` to reproduce the OpenSCAD plate/rack/mask model and the two 1:1 SVG templates. The verifier also reads the generated files back and samples all 105 projected window values and 14 serialized centerlines. Select the model's `part` as `plate`, `rack` or `mask` and print each on its own flat face. Check SVG physical scale at 100%. The model covers the programmed parts. The stock frame, shuttle and trip assembly are dimensioned here for fabrication. No slicer, CAD kernel or printer result is claimed.
