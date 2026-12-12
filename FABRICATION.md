# Build the short tape first

This is an unprinted research prototype. All dimensions in mm. [Fixture files](builds/fixture/) • [fixture reasoning](design.md) • [tolerance revision](design-addendum.md) • [full recorder](builds/exact/). A connected printer, calibrated material and actual force measurements were unavailable. All fits are custom. No published equipment interface or vendor drawing was used. The guide dimensions are acceptance targets, not claims about your printer.

## Print and cut

1. Slice one of each STL in the chosen folder. Use mm, 100%, broad flat faces down as supplied, no mirroring or supports. The STEP is a reference assembly with the keys home. The mask STL is already inverted to print with the recessed sides up. Use dry PETG, 0.4 nozzle, 0.2 layers, three continuous perimeters, solid small features, 4 top/bottom layers, start with 30% infill. Check slicer paths along the 1.2 beams, 1.2 guide ribs and 0.8 tooth lands. Keep seams off bearing surfaces. Print rack white, mask dark. A 200 × 200 bed fits individual pieces with care around the 192 rack. Do not add a brim outside the bed. Remove elephant foot. Reject twisted rails, lifted corners or interrupted beam lines.
2. The short build uses nine printed pieces. Rack, zero stop, two rails, two keys, two out guides and mask. Three-level versions add two in guides. Keep the 11 printed parts together by revision. Solid CAD volume is given in manifest.json. The printed footprint excludes stock and consumables.
3. Add a smooth flat 3 thick base, one folded opaque 0.5 card shroud, two small smooth anchor posts, two matched elastic return loops and two thin felt brake patches. That is 8 separate stock pieces, 17 total for fixture or 19 for recorder excluding adhesive, ink and shims. Bond posts to base or fix from underneath, locating loop center at z=10 ±0.5. Top of post ≤11. Use thin adhesive on fixed parts only. Keep the brake patches clear of pits. For optical contrast wipe black pigment into the recessed rectangles only and remove surface film. Verify all marks against decode.csv. No CAD editing or field programming required.
4. Cut the supplied shroud.svg at actual size in opaque stiff stock, tiling if necessary. Check the 50 mm line. Cut the exterior and three rectangles, crease the blue rectangle and fold sides down 12. Tape corners light-tight. Fit the mask on its two rails centered under the 4-wide slit, thick center pointing down. Mask top z=11, roof underside z=12. Use 1 mm packing above its ends if needed to prevent lift. Keep it centered within 0.25. Shroud seats on the base. Check that only the seven wells (12 for repeat) carry visible state when viewed normal to the slit, at all rack positions. Use a restricted normal viewing port or isolated crops for the blind test. No viewing through pad slots or from the ends. Remove shroud for service.

## Layout from above

A is the +y rail, B the −y rail. Push toward +x. The origin is the middle of the left edge of the reset rack. Set top of base z=0. Measure locations from the STEP coordinates or manifest minima, never from STL file origins. Use straightedges to align guide faces.

| Datum | Fixture | Three-level tape |
|---|---:|---:|
| Base x range, y=−65…65 | −130…150 | −50…390 |
| Roof x range, centered y | −130…150 | −50…390 |
| Rail x range | −34.75…118 | 55.25…238 |
| In guide x range | absent | 0…55.25 |
| Out guide x range | 118…132 | 238…372 |
| Rear key edge at rest | −30.75 | 59.25 |
| Front of hook at rest | 34.25 | 124.25 |
| Mask center and hook stop | 66 | 186 |
| Return post x | −120 | −30 |
| Travel | 31.75 | 61.75 |
| Rack length and travel | 72 / 60 | 192 / 180 |
| Overall with base, roof and pads | 280 × 130 × 18.2 | 440 × 130 × 18.2 |

* Glue zero stop at −4…0, y=±32. Set inner edges of both rail soles and guide extensions at |y|=32.4. At unloaded width 64 the tape should glide with 0.4 per side. Seat rack pits up, long unmarked region to the right at home, steep tooth faces pointing left. Verify flat, free motion along the whole track.
* Set A and B keys on their respective floors, tall pads on the left, hooks inward. Body spans |y|=40…54. Keep rear edges against the short walls. Seat elastic loops at |y|=47 around posts and the upper part of each thumb pad, pulling horizontally left above the rear wall. Tack at the pad sides against slipping. Target 0.35–0.55 N return at home, ≤1.2 N at full stroke, matched within 0.1 N. Use a force gauge to select loops, not length alone. The rest preload must neither move the tape nor furnish net work in a cycle.
* Fit mask centered at x=66 or 186. Ends sit on the two outer rail walls. Apply thin compressible felt beneath the center near |y|=25 for seven windows (|y|=26.6, narrow ≤0.7 strips, for twelve), oriented along x, avoiding the holes and pits. Select thickness for the 1.2 gap and secure the mask ends with removable tape. Measure assembled drag across the full travel. Target 0.35–0.65 N running, breakaway ≤0.9 N and ≥0.3 N, pawl-induced backdrag <0.2 N, total key force ≤5 N. Recheck after the cover is on. These are interdependent acceptance gates. Binding, key lift, loss of preload or slipping blocks qualification. Return is powered by the press. No electrical sensing or auxiliary motion is needed for a write.
* Check stack-up against [design](design.md) and [revision](design-addendum.md). Especially measure the as-built hook at its home and full stops, rail parallelism, lateral engagement, axial slip, brake force, mask offset and lift under load. Target pressed hook and face placement errors ≤0.15 each and residual axial displacement error ≤0.3, keeping total approach uncertainty <0.7. Calibrate with the short unit and freeze settings. Inspect from above while stepping over a ramp by hand on the unscored fixture. A long finger must clear the inner rib even at peak deflection.
* Reset by lifting shroud and mask, keys home, gently spreading both hook tips outward just clear of the teeth, then sliding the tape left to the zero stop. Use smooth temporary shims to keep tips clear without forcing the beams into the guide ribs. Release tips, restore mask and roof, check the initial word. Re-seat to the same datums. Do not count moving the tape as the entire reset cost.

Read from −y to +y, starting at the printed 1. Black recess means 1. Hide the mechanism and decode one settled word without the history, pad motions, travel or time. No fourth press, simultaneous inputs or cycling without full return. Remove the shroud for engineering observations only. A clear base or synchronized underside witness camera allows position checks without exposing cues to readers.

## Control builds

For the hand-marked rack use the same rails and mask. Cut a smooth 192 × 64 × 2.4 blank. Fit fourteen identical trapezoidal offcuts of 3.2 thickness at |y|=29…32 with 0.8 land and 3.6 descent, vertical faces at x=156,111,81,58.5,43.5,28.5,13.5 on A and 126,96,66,51,36,21,6 on B. Use a paper jig, the manual positions and [hand marks](builds/hand/decode.csv), same ink and pitch. Check all faces with calipers. This tests hand layout and assembly, retaining the drive architecture. Repeat uses its own printed rack and wider array of windows. The [independent cam design](review/native.md) has a separate follower-release fixture. It is a proposal, with no CAD qualification. Apply the same build cap and blind protocol. Report failures to fabricate rather than substituting a tuned design.
