# Print the order fixture first

**Revision 3 · physical qualification pending.** The fixture distinguishes AB from BA with the shortest useful horizon. It exercises pickup, passive overrun, retention after unloading, and manual reset. Its 31.75 mm keys and seven windows have the same working cross section as the full design. The longer recorder still needs its own checks. No part has been printed or submitted.

[Fixture STEP](builds/fixture/assembly.step) · [Print files](builds/fixture/) · [Board template](builds/fixture/board.svg) · [Folded cover](builds/fixture/shroud.svg) · [Seven states](builds/fixture/tree.svg) · [Blind gate](protocol/README.md)

![Inspection drawing of the short mechanism, with opposed slotted keepers, rack, mask and upright thumb pads](builds/fixture/views.png)

The projections include hidden edges. The orthographic views show two guide channels, a raised pad in each keeper slot, and a transverse read station. The marked strip changes between rules. Use the STEP or measured sections for small clearances. The STEP contains the printed assembly at home. Stock, paint and preloads must be supplied separately.

## Pieces and process

Use one of every STL in a single build directory, with no mirroring. Files are bed-oriented in mm with a 1 mm XY offset. The mask prints upside down. A and B are mirror parts. Verify model units and 100% scale in the slicer.

| Component | Short | Full | Source |
|---|---:|---:|---|
| Rack, stop named zero, mask | 3 | 3 | STLs |
| Rail, key and slotted keeper for each side | 6 | 6 | STLs |
| Two input and two output guide extensions | 0 | 4 | STLs named inA, inB, outA, outB |
| Flat base 3 mm thick, opaque folded card 0.5 mm thick | 2 | 2 | Smooth stock and supplied SVG drawings |
| Two rear anchor posts, two matched elastic loops, two thin felt brake pads | 6 | 6 | Size to the gauges below |
| **Total** | **17** | **21** | 9 or 13 printed plus 8 stock |

This excludes ink, adhesive, tape and any calibration shims, which must be logged. Printed solid volumes are 70.358 cm³ for the short fixture, 100.107 for the recorder, 100.277 for modulo three, 100.175 for the ring and 99.671 for repetition. Actual polymer, waste, cost and build time depend on slicing. Each manifest lists the measured size and solid volume of each part.

Start with dry PETG, a 0.4 mm nozzle, 0.2 mm layers, three perimeters, four top and bottom layers, solid narrow features and 30% infill. Flat orientation places leaf bending in the bed plane. Use the broad flat faces down as supplied, no supports. Inspect layer paths along the 1.20 leaves and guide ribs, 0.80 lands and around the holes. Keep seams off contact surfaces. Remove elephant foot and reject twist, strings between leaves or interrupted roads. Use a white rack and dark opaque mask. Wipe matte black pigment into the pits only, checking against decode.csv. A 200 mm bed requires 196.75 mm of *usable* span for each long rail and keeper. Check purge lines, travel limits and brims in the slicer. Do not scale to fit.

## Assembly datums

All dimensions are in mm. Stand above the board with the press arrows pointing right. The reset rack starts at x = 0, y = 0 at the midpoint of its left edge. Positive x is right and positive y points toward A. Base top is z = 0. Use [the full board drawing](builds/exact/board.svg) or the fixture equivalent on a separate flat surface. Verify the 50 mm bar, tiling the drawing if necessary. Cut only the outer board rectangle. Transfer the guide footprints and post centers and remove the drawing. Keep paper and glue off sliding faces. Do not align by the origins of the bed meshes.

| Datum | Fixture | Three-event versions |
|---|---:|---:|
| Base and cover x limits | −130 to 150 | −50 to 390 |
| Base y limits and folded roof width | ±65, 126 | ±65, 126 |
| Rails and keepers x limits | −34.75 to 132 | 55.25 to 252 |
| In guides x limits | none | 0 to 55.25 |
| Out guides x limits | none | 252 to 372 |
| Key rear at rest | −30.75 | 59.25 |
| Hook face at home | 34.25 | 124.25 |
| Station and hook stop | 66 | 186 |
| Return post centers | x = −120, y = ±49 | x = −30, y = ±49 |
| Full input travel | 31.75 | 61.75 |
| Rack length / maximum travel | 72 / 60 | 192 / 180 |
| Complete envelope | 280 × 130 × 18.2 | 440 × 130 × 18.2 |

1. Glue the zero stop at x = −4 to 0, y = ±32. Align rail soles and extensions against straightedges at |y| = 32.4. The 64-wide rack has 0.40 nominal clearance on each side. Install the rack pits up, steep faces left. Slide it through the whole range with the hooks clear. Confirm that the strip stays flat.
2. Set A and B keys on the floors, pads left, hook tips inward. Key body |y| = 42 to 56, channel 41.6 to 56.4, floor z = 2.8. Home is the rear wall. The 1.2 × 2.4 leaves have a 56 span and a clear 1.8 slot. Put each keeper over its key with the slot to the left. Its underside sits on the 5.6-high ledges, end stops and inner rib. Bond only to fixed seating faces. Leave the full key and leaf travel free. Test the stroke before the glue sets. The remaining 2-wide outside spine supports the mask at z = 8.
3. Locate smooth posts with loop centers at z = 10 ±0.5 and tops no higher than 11. Size the post diameter and loop section to hold the band under the roof and clear of the keeper. Run a loop to the upper part of each 10 × 8 pad, pulling left along |y| = 49. Secure against slip. Choose by measured force. Target 0.45 N at home and at most 1.20 N at the stop, matched within 0.10 N. Each full cycle must restore the same preload. No other energy source drives a write.
4. Fit the mask across the spines, thick center down. Brake the strip with two compressible patches under the center near |y| = 25, oriented along x. For triplication use |y| = 26.6 and width at most 0.7. Keep felt off marks and windows. Select thickness for the 1.20 gap over the rack. Secure ends with removable tape. Calibrate assembled drag. The mask top is z = 11.
5. Cut the actual-size shroud.svg in opaque stock. Verify the bar, cut the outside and the three black rectangles, then crease the dashed blue rectangle, fold sides down 12 and tape the corners light-tight. Seat on the base with roof underside at z = 12. Do not cut the bar, text or arrow. Keep the slit over the center of the mask to within 0.25. The two pad slots must clear loops and pads throughout. Check from the intended normal viewing position for exposed rows and edge clues. Use a restricted view or aperture-only crops. **Read from the 1 at the B end up toward A.** Black means 1. The housing hides off-station marks but intermediate rows can pass the station.
6. Reset with both keys home. Lift the cover and mask. Spread the hook tips outward until just clear using smooth temporary shims, keeping the leaves off the ribs. Return the rack to the zero stop, release the tips and reseat mask and cover. Check the starting pattern and preload. Do not drag a hook backward against square faces. Record work for access, spreading, translation and replacement separately, including unsuccessful resets.

## Gates before scoring

This is a **custom tabletop rig**. All nominal mating dimensions come from [the design](design.md), [revision notes](guided.md) and [model](tape_model.py). No vendor fit or external equipment standard applies. Geometry checks do not establish any as-printed fit. Allow ±0.30 on ordinary dimensions and measure the tighter functional quantities below on the assembled fixture. A nominal gap is not a tolerance guarantee. Calibrate once, record shim sizes, and freeze before the scored units.

| Interface | Target or rejection rule |
|---|---|
| Rack and slider running gaps | 0.20–0.50 each side. Hook bottom 0.20–0.60 above the 2.40 rack sole. Reject binding, bow or lift. |
| Keeper and pad | Shoulder overhead gap 0.20–0.60, keeper to mask at least 0.20. Slot to pad at least 0.40 laterally and 1.0 at ends. Check under load. |
| Leaf and tooth | Width 1.20 ±0.10, thickness 2.40 ±0.10. Engagement 0.60–2.10 unloaded and greater than 0.30 loaded. At maximum overrun or reset keep at least 0.30 to the rib. Vertical engagement must persist to the stop. |
| Axial measurement | Include guide yaw in the hook datum. Target absolute home and nonelastic stop errors ≤0.10 each, face error ≤0.10, loaded lag ≤0.15 and release shift ≤0.10. These jointly allow ≤0.35 held and ≤0.45 released error. A wider stack loses the modeled 0.70 approach guarantee. |
| Optical registration | 5 × 3.4 recess, depth 0.4, aperture 2.4 × 2, pitch 4.4. Total center offsets below 1.0 x and 0.6 y. Inspect bit order and contrast. |
| Force | Running drag 0.35–0.65 N, breakaway 0.35–0.90 N, reverse load below 0.20 N, guide loss ≤0.10 N. Check positive return reserve from the actual bands at every position, unaided home within 2 s, peak input ≤5 N. |
| Qualification | Pass the [blind fixture tests](protocol/README.md) before scaling. The first B must catch at low travel. Check B→BB through four idle and four return crossings on the full recorder. Inspect force and displacement together. |

A tilted key could bypass B in the old open guide. [The new keeper excludes that path](poses.py). Guide yaw, flexure, friction, contrast, thermal drift, fatigue, creep, slip and the reset sequence need physical checks. Exceeding a gate rejects a test article. Unmeasured gates remain open.

## Comparison builds and local access

For the hand arm retain the other twelve printed parts. Cut a smooth 192 × 64 × 2.4 blank and fit fourteen separate 3.2-high trapezoids at |y| = 29…32, land 0.8 and descent 3.6. Transfer the black regions and amber tooth outlines using [the 1:1 jig](builds/hand/transfer.svg). Check face coordinates independently. With the blank and fourteen added pieces this is 35 pieces total including the eight common stock parts. Repetition uses its own wider mask and rack. The [parallel cam](review/native.md) and [opposed cam](comparisons/opposed/proposal.md) use their own fixtures. Follow their passive release assumptions and the common test limits. Neither is a qualified assembly.

[Frith First-Year Makerspace](https://enge.vt.edu/undergraduate/frith.html) lists PETG and requires machine training for eligible students. [Newman Prototyping Studio](https://lib.vt.edu/create-share/prototyping-studio.html) lists PETG, prefers STL on USB and requests submissions under 500 g unless approved. Verify access, usable bed span, material and sliced mass before choosing a facility. Neither a reservation nor a print request was made.
