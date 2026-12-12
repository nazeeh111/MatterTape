# MatterTape • native proposal 1 • frozen

Codex engineering subagent, GPT-6 per supplied runtime identity. No more specific deployed model identifier or reasoning setting known. Input was MatterTape/brief.md alone. The code search and checks were local JavaScript. All physical results, including force, reliability and manufacturability, are unknown. No feedback or prior designs used.

## One translating program plate

Two parallel hand slides push away from the operator on separate fixed lines. A pin on the chosen slide enters one of seven flared grooves on a single sideways-moving plate. The grooves fan out, dragging the plate to a new detent. A fixed overhead rail releases the pin vertically at the far end and routes it above the grooves on return. The other pin parks clear. The marks sit on the very same plate as the grooves.

Let i be the current 5 mm detent index, starting at zero. Leftward movement is positive index. A drives to j = 2i+1, B to j = 2i+2. These are design equations used to draw grooves. There is no electronics, computation, stepper or separate depth counter in use. Only parents 0 through 6 have groove entrances. A fourth press is outside scope. Hold only one pad at a time and release fully.

## Cut and assembly dimensions

All lengths in mm. Datum axes x right, y away, z up. Use a 186 × 130 × 4.8 printed plate, flat back down, with local x from 0 to 186 and y from −4 to 126. Grooved face z = 0. At state i the plate's world x origin is −5i. A and B pin center lines are fixed at world x = 10 and 106. Travel s = y from 0 to 74. Plate sweeps x = −70 through 186. Positive stops at 0 and 70 plate displacement. Use low-friction tape on two flat guide ledges along the front and rear, with captured edges and ~0.2 vertical running clearance. A spring-loaded rounded finger rides fifteen 5-pitch V valleys on the rear edge, centered at plate x = 10+5i, y = 126, depth 0.8, half-width 2.0. Locate finger at world x = 10. Target combined carriage drag and peak detent resistance ≤0.85 N by horizontal pull test. Detent must recenter to within ±0.15. Locate the plate against the front reference edge under this preload.

For each pad origin X and each i = 0…6 cut a top-open, 2.8-deep channel. Centerline in plate coordinates is

    x(y) = X + 5i + 5(j−i) f(y)
    f = 0                                  y ≤ 19
        (y−19)² / 172                       19…21
        (y−20) / 43                         21…62
        1 − (64−y)² / 172                   62…64
        1                                  y ≥ 64

Sweep a 2.6 diameter cylindrical cutter in plan, starting at y = 7 and ending at 73. Flare to 3.6 diameter at the start through y = 14 then taper to nominal by 18. Use a smooth Ø2 metal tip with a small edge break. The pitch between paths at the same y is 5(1+f), worst slope 40/43. Even using that global slope bound the normal separation is ≥3.66, leaving ≥1.06 web through the driving portion. At end dwell clearance permits ±0.30 nominal x play. Edge detent centers as the pin unloads. Groove width, pin line and detent registration need checking together.

Each 20 × 22 pad sits on a captured guided sled riding parallel y rails. Its pin slides vertically in a 2.15 bore bushing, z = 6…15. Use a 2 mm rod with a horizontal Ø1.5 cross stud at neutral z = 21 projecting sideways to ride a fixed cam rail adjacent to the rod. A transverse spring-steel leaf attached to the sled holds the rod by a slotted fork above the stud, allowing slight side motion of the leaf end. Start with 34 free length × 6 wide × 0.2 thick, about 0.06 N/mm by cantilever estimate, set with pin weight included to park the tip at z = +1.3. The slide structure straddles the fixed rail. Allow 5 vertical clearance above the highest moving part. A preloaded extension spring on each sled pulls toward s = 0, target 0.65 N there to 1.2 N at full stroke. Stop at both ends by frame contact.

**One-way rail profile.** Heights below are relative to the stud center's neutral 21. The stationary rail is 4 wide across the stud, with a 1.5 vertical section, mounted continuously from the outside. At y = 4 the underside is +1.4. Descend linearly to −2.75 by y = 16, stay flat to y = 70, then end square with a tiny deburr. Print side-on. Stud radius is 0.75.

1. Home leaves both tips clear. Pushing advances the stud under the front lip. The descending underside forces its center to −3.50 by the driving section, so the tip enters the flared groove and reaches z = −2.20. The plate stays indexed until y = 19.
2. The fixed x of the pin forces the translating plate to follow the groove, moving 5…40. At y = 64 the channel straightens for withdrawal. After the stud passes the rear edge at 70 the leaf lifts the tip clear before the 74 stop.
3. On release the stud approaches the rear rail top at −1.25 with its bottom at −0.75. It therefore passes **over** the rail. At equilibrium the leaf holds the tip clear even where the rail top is low. On the front incline the stud rides up until it clears the front lip and recenters in the first 4 of travel. The next press starts below that lip. No residual pad latch or timed reset. Both 0.50 rear and 0.65 front stud margins are nominal. A sticking vertical guide, an early reversal, or bounce at the rear lip is a real failure risk.

## Reading and reset

Apply one registered opaque marking strip above the grooves on the plate at y = 85…120. Bit centers y = 88+5k for k = 0…6, column x = 10+5i, each cell 5 square, black 1 and white 0. A stationary close-fitting opaque mask at world x = 10 exposes seven 3 × 3 apertures in increasing y order. Enclose everything else in opaque flat stock with overlapping pad-slot covers, fixed A/B legends and covered reset access. No position scale, depth or plate edge visible during reading. Read only after full release. Intermediate bands can pass the apertures during travel.

    i    history   apertures    change from parent
    0    empty     0000000          –
    1    A         0010110          3
    2    B         0001111          4
    3    AA        0110011          3
    4    AB        0111100          3
    5    BA        0011001          3
    6    BB        0100101          3
    7    AAA       0101010          3
    8    AAB       1000011          3
    9    ABA       1001100          3
   10    ABB       1110000          3
   11    BAA       1010101          3
   12    BAB       1011010          3
   13    BBA       1100110          3
   14    BBB       1101001          3

Nearest row within distance one wins. Reject other readings. The words came from even parity checks on positions 1,3,5,7 and 2,3,6,7 and 4,5,6,7, followed by a distinct-row tree search. Enumerated 105 pairs give 49 at distance three, 49 at four and seven at seven. All 120 clean or singly flipped readings are distinct. Thirteen edges of three and one of four sum to 43 endpoint changes. These are visual endpoint changes only. All fifteen columns are prewritten, with 105 stored binary marks and no independent bit toggles.

Hidden state is one 15-position register (four bits capacity rounded up). Depth is implicit in position, zero at 0, one at 1–2, two at 3–6, three at 7–14. Two transient slide positions, two follower heights and a deflecting detent return to rest. Manual reset with both pads home uses a covered underside tab to pull the plate right to its zero stop, traversing i valleys over 5i mm, then reclose the cover. At target resistance ≤0.85 N this is ≤0.060 J for plate translation, excluding access and handling. Check all white before each history.

## Budget and rejection checks

Reserve 280 × 180 × 60 active enclosure including pad travel, excluding operator. Largest printed part the plate, ≤116.1 cm³ by bounding box. Budget two sleds including pads ≤22 cm³ each, two cam rails/supports ≤10 each, split edge guides and stops ≤40 total, detent and reset parts ≤10 total, giving ≤231 cm³ printed solid. Use cut flat stock for enclosure, sled ways, mask and slot covers, no printed span beyond 186. Check CAD volumes before manufacture. Rough small-quantity USD materials allowance $7 filament, $9 flat stock/markings, $14 pins, bushings, steel strip and springs, $6 miscellaneous fasteners and tape, $36 total excluding labor, tooling and fixture. Three builds about $108 plus one fixture. No quotes. Complexity is fourteen individually shaped groove paths and fifteen aligned detents, one shared moving plate, two matched sleds, two lifting pins, two leaf springs, two extension springs, one sprung detent. Accurate rail heights and low friction dominate assembly.

For a screening estimate at slope m = 40/43 and sliding friction coefficient 0.2, the cam load is roughly 0.85(m+0.2)/(1−0.2m) = 1.18 N. Adding 1.2 return and 0.6 assumed guide/rail losses gives about 3 N. This omits wedging from yaw and transients. The small return preload must also overcome friction and the leaf on the front incline.

**Discriminating test.** Use the single calibration fixture to check stud routing with the steep BB→BBB groove and nearest neighbor, actual detent, full travel and a parked second tip. Measure both loaded and return plate motion. A correct held endpoint followed by backward motion on release implicates withdrawal or rail routing. A wrong held endpoint implicates capture, drag, registration or stroke. Check the shortest empty→A as well. Reject if the stud reenters beneath the rail on return, if the plate leaves its chosen valley during return, or if either pin fails to clear or self-home. Record peak pad force against 5 N and stroke against 75. Any necessary clearance or preload calibration must be declared once before the three builds, then locked. No hand assistance, extra click, reindexing, selective reruns or tuning on scored histories. Use the shared randomized schedule. Record stalls, unreadable marks, miscoding, reset errors and departures from target, retaining failed builds. A failed routing scheme needs a new unscored redesign. No physical performance asserted.
