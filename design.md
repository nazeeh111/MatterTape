Current build instructions are in [FABRICATION.md](FABRICATION.md) and [guided.md](guided.md). The following is the historical design before the flexure and keeper revisions.


# First article • two levels
Custom tabletop sliding fixture (maze/rig family for internal clearances only). Every dimension below is a design target in mm, unchecked against hardware. No external standard fit. Desktop FDM, flat PETG, 0.4 nozzle, 0.2 layer. Calibrate on the fixture first. Budget ±0.30 on ordinary dimensions, measure functional stacks separately. Reject warped rails. A drawing tolerance is an acceptance test.

Drive along +x. Place the rack at x=0 on a flat board. Its continuous 64 wide sole (2.4 high) runs between parallel 2.8 high guide strips. Use a 0.4 side gap nominal. Each edge carries sawteeth (from |y|=29 to 32, z=2.4..5.6). Left face vertical, descending to right in 3.6. Pad travels 31.75. The leading pawl edge starts at x=66−31.75 and stops at x=66. Both returning sliders have a 1.2 thick tension finger, 42 span. Tip overlaps teeth radially by 1.35. At rest, a tooth behind the pawl must leave 3.6 for ramp plus 1.2 for finger. Require composite x error <0.7 including stop, print, skew and slip. Measure overlap 0.6–2.1 and sole clearance 0.2–0.6 vertically. Keep strip and key guide lateral play between 0.2 and 0.5 each side, tune with shims. Use the lightest elastic that returns the key, opposing calibrated friction on the tape. All fit, friction, strain and force assumptions await measurement.

Diagram in rack displacement, read only after unload

    empty 0 ──A──► A 15 ──A──► AA 37.5
        │             └──B──► AB 45
        └─────B──► B 30 ──A──► BA 52.5
                      └──B──► BB 60

Lift the mask, withdraw both fingers laterally and slide back to the left stop for reset. Never pull against the square faces. Blind gate before scaling up: randomize all seven histories ×3, full release each stroke, hold at stop 2 s once per history. Separate operator logs independent video of tooth contact and calibrated x before/held/after, reader gets only cropped final apertures. Include AB/BA, A/AA, blank after each reset, add a no-contact tap and check no motion. Require one pickup per stroke, correct row after 60 s, correct decoding including each single flipped window, no slip >0.5, return and force ≤5 N. Stop for binding, ambiguous reads or a failed gate. No physical run available. First use an ideal rigid-contact blind surrogate to check selection and order.
