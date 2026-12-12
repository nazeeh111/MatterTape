# MatterTape
## Compiling short mechanical histories into a position and a protected readout

**Design study • 11 December 2026 • no physical observations**

### Abstract

A binary event recorder with horizon three needs to distinguish fifteen histories, including the empty history. We prove that a one-substitution-correcting display requires at least seven binary indicators and that with seven indicators the minimum total Hamming distance along the fourteen append edges is 43. A compiler realizes these bounds in an idealized sliding-rack model. Two pawls select state-dependent travel by taking up different amounts of slack. The construction exchanges output economy for a hidden fifteen-position register, a 105-cell table and appreciable transient motion. An independently specified second rule changes the marked geometry without changes to the compiler. Contact selection and code checks pass digitally. Passive return, retention, robustness and low force require a build.

### 1. Scope and prior work

A legal input is a single A or B stroke from home to its stop and a complete unaided return, with the other key parked. Only settled endpoints count. Through length three both append edges are required at every nonleaf. No fourth edge, simultaneous inputs, arbitrary partial-stroke recovery or measurement while moving is specified. Reset is an explicit service operation, outside the alphabet. A read is one simultaneous binary vector, with at most one coordinate substituted. There is no length channel. Reading and nearest-word lookup may be manual. Only the pad supplies cycle work, which includes recharging its return elastic. The bench gauge and camera do not control the writer.

[Kwakernaak and van Hecke](https://doi.org/10.1103/PhysRevLett.130.268204) demonstrated counting and order-selective responses under cyclic loading. Recognizing a target does not by itself distinguish every prefix. [Teunisse and van Hecke](https://arxiv.org/abs/2404.11344) connect graphs of coupled bistable elements to inequalities on switching parameters. A state-dependent threshold can change a neighbor's stability, so a desired graph alone does not establish realizability. We borrow the inequality approach, using geometric contact order instead of interacting hysterons. [Watkins et al.](https://arxiv.org/abs/2508.20321) describe spatially selective writing via nonlinear waves in bistable units. This prototype deliberately uses position and hard stops to avoid waveform-specific addressing. Its rate independence remains an experimental question. The coding ingredients are the [sphere-packing bound](https://errorcorrectionzoo.org/c/perfect) and the [binary Hamming code](https://errorcorrectionzoo.org/c/hamming743). The tree objective and mechanism analysis below follow directly from the stated model.

### 2. Optimal endpoint code

**Proposition 1.** Seven indicators are necessary and sufficient. Any two valid readings must be at distance at least three. At distance one or two their closed radius-one balls overlap. A length-n binary word occupies n+1 readings, so 15(n+1) ≤ 2ⁿ. At n=6 this requires 105 ≤ 64, impossible. Shorter codes could be padded to six. For sufficiency form a 3 × 7 parity-check matrix with columns the distinct nonzero three-bit vectors. Its rank is three and no one or two columns sum to zero. The kernel therefore has sixteen words at minimum distance at least three. Select fifteen. Unique decoding within distance one covers 120 of 128 inputs. Reject the other eight. A second error can silently miscorrect.

**Proposition 2.** At length seven the minimum sum over the fourteen parent-child edges is 43, even among nonlinear codes. Distance three gives a preliminary lower bound of 42. Equality would flip weight parity on every edge. The two parity classes would coincide with alternating levels of the tree, of sizes 1+4=5 and 2+8=10. The ten same-parity words would have even pairwise distance at least four. Deleting any one column yields ten six-bit words still at distance at least three. Their disjoint radius-one balls would require 70 of 64 strings. Thus at least one edge costs four or more. The following witness has one four and thirteen threes. The compiler searches a Hamming kernel by depth-first assignment, trying each exceptional edge and testing injectivity. Only the lower bound proves optimality. No classification of nonlinear codes is assumed.

| Prefix | Position mm | Display | On A | On B |
|---|---:|---|---|---|
| empty | 0 | 0000000 | A | B |
| A | 30 | 0011110 | AA | AB |
| B | 60 | 0000111 | BA | BB |
| AA | 75 | 0011001 | AAA | AAB |
| AB | 90 | 0101010 | ABA | ABB |
| BA | 105 | 0101101 | BAA | BAB |
| BB | 120 | 0110011 | BBA | BBB |
| AAA | 127.5 | 1001011 | — | — |
| AAB | 135 | 1010101 | — | — |
| ABA | 142.5 | 1100110 | — | — |
| ABB | 150 | 1111000 | — | — |
| BAA | 157.5 | 0110100 | — | — |
| BAB | 165 | 1001100 | — | — |
| BBA | 172.5 | 1010010 | — | — |
| BBB | 180 | 1100001 | — | — |

The exceptional edge is empty→A. A and AA end on A but have different words. ABA and BAA both end on A with two As and one B yet decode differently. An accumulator with commutative A and B operations must identify AB and BA, so even a perfect observation of its final state cannot solve this task. Adding last input still fails the ABA/BAA pair.

### 3. From a two-level fixture to a compiler

A one-level fixture cannot reveal order. The seven-position [two-level fixture](design.md) is minimal in horizon for this test. In the hand layout, key A catches after 16.75 mm on the first stroke and 9.25 mm on the second, B after 1.75 mm on either. At fixed stroke 31.75 mm this gives AB = 15+30 = 45 and BA = 30+22.5 = 52.5. Once a face is loaded the key and rack move together. Additional travel relative to the tooth is zero. The idle and returning hooks encounter only the sloping backs, provided the rack is held during return. The fixture pilot shuffled 21 commands and recovered 21 positions using these contacts. It assumed ideal holding and reset. This is a deterministic exercise, not a sample of reliability or a human blind test. Its gap schedule motivated the scaled design.

For maximum depth D in {1,2,3} and pitch p=7.5 mm let L=p·2ᴰ, S=L+1.75 and E=DL+6. A prefix h has displacement

    x(h) = |h| L − p Σ 2^(D−i)     over one-based A positions i in h.

At level d, B adds L and A adds L−p·2^(D−d−1). Each layer is ordered in binary lexicographic order. Its smallest displacement is (d−1)L+p·2^(D−d), larger than the previous maximum (d−1)L. Its pitch is p·2^(D−d). The parent set therefore remains unambiguous without a depth wheel. For each nonempty prefix t place a steep face on side last(t) at local coordinate E−x(t). The rack moves right. The key moves from E−S to E. Place the word underneath station E at the same local coordinate E−x(t), including a reset row at E.

**Realizability criterion for ideal first-contact racks.** Fix displacements, a common stroke S and one independently overrunning face track per symbol. For a key k let Tₖ contain every required destination coordinate on k. From parent x with desired y>x the selected destination is

    max { z ∈ Tₖ | x < z ≤ x+S }.

A face for z has initial gap x+S−z. Thus y must be in the interval and no larger destination may be inside it. These conditions are necessary because every required endpoint needs its own face at E−z. They are sufficient in the ideal family because using exactly those faces makes the first one drive the tape to y. Extra faces cannot fix a shadowed target. This is a constructive finite test for a fixed embedding. It assumes distinct valid resting locations, non-jamming one-way pawls, rigid stops and no coast. It does not characterize arbitrary multistable mechanisms.

For a conservative robust test let each face gap vary independently by ±ε. Require the target gap above ε and below S−ε, all later approaching faces separated from it by >2ε and every face behind the tip clear of its tail by >ε. Here ε=0.7 mm is an aggregate error allowance, tail budget 4.8 mm. At each parent the B target is x+L and the A target is lower by the next half pitch. The next A in the same destination layer is at least x+L+7.5. Across layers, the next A or B on that track also lies at least 7.5 beyond x+L when leaving the last parent of a layer. Thus the nearest forbidden rear face clears by at least 7.5−1.75=5.75 > 5.5. The smallest nominal pickup gap is 1.75. Each new endpoint is referenced to a stop, limiting cumulative error if the correct face is captured. Placement tolerances and holding error still have to fit the aggregate budget.

The readout compiler evaluates a deterministic binary Moore rule at every bounded prefix. Equal output labels share a code, while physical rows retain their distinct histories. The full-history search is used for injective outputs. Other outputs use distinct kernel words in encounter order without a claim of optimal transition cost. Width and horizon here are implementation limits. A space-saving minimizer could merge future-equivalent states only if its new graph remained mechanically realizable.

### 4. Evidence and physical cost

The post-export checker reads face lands, pits, key dimensions and mask edges from binary STL. It checks a closed, oppositely paired triangle-edge incidence for each exported mesh at generation. STEP reimport checks single solids, assembly interference at home and material probes. The separate [edge log](builds/exact/edges.csv) reconstructs each pickup from its own parent. It enumerates all 128 signed-error corners per active track per edge (1,792 cases). This tests selection. The held coordinate is nominal. The [sweep](builds/exact/sweep.csv) samples ideal overrun every 0.025 mm and finds 27 passive and 27 return ramp crossings across the fourteen tests. It prescribes deflection and omits force, yaw, creep, inertia and friction. All four six-view projections show opposed slide channels, an upright pad on each, a transverse mask, and differing patterns of recessed rows. Narrow clearance comes from probes, not the images. The [review record](review/dispositions.md) describes the visibility fix.

**Two meanings of change.** 43 counts settled endpoint differences only. Hiding intermediate words during motion is essential if the task instead counts every observed flash. A continuously exposed, ordered breadth-first strip passes 63 adjacent boundaries summed over all edges, since children of index i are 2i+1 and 2i+2 and the two paths cross i+1 and i+2 boundaries for i=0…6. Each neighboring pair differs in at least three bits. Thus at least 189 bit changes occur in that family if every row center is observed, a penalty of at least 146. This layout gives 239 (+196). With a point sample over white gaps the ideal cost is 453 (+410), summing the two row weights per boundary. Finite windows, contrast thresholds and viewing speed affect actual flashes. Neither figure is measured. The opaque skin hides off-station rows, not intermediate readings passing the station. A requirement of 43 dynamic flashes is **not met** by this open-window strip. The lower bound does not apply to shuttered mechanisms.

**Proposition 3.** Among seven-indicator breadth-first tapes attaining 43 settled changes, the minimum row-center total is **237**. Orient the ordered tree so A precedes B. There is exactly one four-change edge. All other edges flip parity. For m words of one parity, pairs are at distance at least four. Summed over all pairs, the distance is at least 4·m(m−1)/2 and at most 7·m²/4, since a coordinate splitting the class into a and m−a contributes a(m−a). Thus m ≤ 8, forcing class sizes 7 and 8.

Starting with the alternating levels 5 and 10, the exceptional edge reverses the parity of its entire descendant subtree including its child. An exception entering a leaf leaves sizes 6 and 9. An exception at depth two exchanges one even-depth and two odd-depth words and also leaves 6 and 9. Only an exception at depth one works, exchanging two even-depth and five odd-depth words. For each neighboring row pair k−1,k weight its minimum distance by the number of append edges crossing that boundary. The weights in order are 2,3,4,5,6,7,8,7,6,5,4,3,2,1. Equal parity costs at least four, opposite parity at least three. The A exception gives 239 and the B exception gives 237. [The certificate](optimize.py) computes both bounds and constructs a B-exception assignment attaining 237 with all 120 correctable readings distinct. This separate optimization costs 194 extra changes over the endpoint score. The frozen CAD and trials continue to use the original A-exception assignment. Neither optimization includes blank gaps.

A second family illustrates a different trade. Suppose independent write-once binary banks start at zero, one bank per press number, and each press writes only its new bank based on its symbol. Within a bank the two nonzero patterns must each have weight ≥3 and differ in ≥3 places. In four or fewer places any two such patterns differ in at most two. Five suffice using 11100 and 10011. Three banks therefore need exactly 15 indicators (+8), even though 42 settled bit changes suffice. This excludes the indexing hardware and does not bound all irreversible codes.

| Separate cost | Exact tape |
|---|---|
| Hidden stable memory | One continuous translation with 15 designated positions, log₂15 ≈ 3.91 bits of required information. Friction also permits invalid positions. No independent count. |
| Other moving coordinates | Two returning sliders and two deflecting hooks. The two elastics track slider travel. No seven independently latched output elements. |
| Parts | 11 printed including 3 translating pieces, 8 stock pieces, 19 total excluding ink, glue and adjustment shims. |
| Size | Printed assembly 376 × 120 × 15.2 mm, complete design 440 × 130 × 18.2 mm. Largest printed dimension 192 mm. Approx. 93.1 cm³ solid CAD volume. |
| Work | Per press ≤0.309 J if the 5 N limit holds over 61.75 mm. At 0.65 N sliding resistance, translating back 180 mm costs 117 mJ. This is a conditional translation estimate. Mask handling and manual flexure work are unmeasured. Actual total reset work unknown. |
| Total implementation complexity | 19 parts, 14 drive faces, 105 binary sites (49 recesses), 7 apertures, 2 return paths, 2 brake patches. Across the 14-edge suite, 864.5 mm pad advance, 750 mm tape travel and 54 overrun events. |

The length construction costs Θ(D·2ᴰ) travel at fixed pitch, Θ(2ᴰ) faces and Θ(n·2ᴰ) readout sites at width n. These are construction costs for an extended family with a suitable code. The present emitter stops at depth three. Code search can be factorial in available words, bounded here by a sixteen-word pool. No sum of unlike units is treated as total complexity.

### 5. Transfer and comparisons

After freezing compiler.py a fresh challenge author received only [the input contract](specs/contract.md) and supplied [a three-state rule](specs/holdout.json) with [expected values](specs/expected.json). Reading A=0, B=1 in arrival order, the output is the binary value modulo three. The empty state is clear. AB gives amber and BA violet. All fifteen comparisons and 24 distinct clean/single-error readings pass. The three output classes require only five bits by the same sphere bound at four and the construction 00000, 11100, 10011 at five. The shared seven-bit hardware uses two extra bits and stores fifteen rows for three classes. Only the pattern of pits changes. This tests bounded rule transfer, not discovery of a different mechanism family.

| Full-history arm | Visible bits | Endpoint changes | Discrimination and limits |
|---|---:|---:|---|
| Compiled tape | 7 | 43 | CAD and ideal-contact checks only |
| Hand-laid rack with ascending kernel words | 7 | 49 | Same drive, manual layout and placement. Code checked. Assembly untested. |
| Triplicate each bit of optimized four-bit state labels | 12 | 45 | Same drive. CAD and model checks. Shared rack error affects all copies. |
| [Independent native proposal](review/native.md) | 7 | 43 | Fifteen detents, two followers and fourteen cam paths. Nominal 74 mm strokes. Code independently checked. No built cam or validated cam CAD. |

Four message bits are necessary before direct triplication since eight messages are insufficient. For a 42-change triplicated solution every unreplicated edge must change one bit. The tree again requires ten words of one parity, while four bits supply only eight. The generated 45-change witness is optimal under direct triplication. The native comparison came from a fresh Codex engineering agent, identified in its proposal as GPT-6. It received the common brief independently, with no access to the tape design. Its nominal 70 mm plate travel is shorter, but follower withdrawal is an additional failure mode. The hand arm controls for code placement and method of assembly. There are no physical rankings. The common fabrication and evaluation limits are [predeclared](brief.md) and [scheduled](protocol/README.md). No arm spent a print or scored a physical trial.

### 6. What would falsify the build

A partial press after pickup can leave a plausible wrong word. A valid but erroneous write cannot be repaired by a read code. On release, if the rack drives backward with its key, the register fails even when pickup was ideal. The proposed test separates held state, independent unloaded state, optical pattern and blind reading. B→BB loads four idle and four return ramps. A/AA and ABA/BAA exclude last-key and simple counting shortcuts. The largest unresolved question is whether a realizable drag window prevents backdrive without exceeding the pad limit across prints, rates and wear. Negative results there would reject this revision. Only the stated coding and restricted-family arguments establish impossibility.

Potential local routes include [Virginia Tech Frith](https://enge.vt.edu/undergraduate/frith.html), which lists PETG and machine training for eligible users, and [Newman Prototyping Studio](https://lib.vt.edu/create-share/prototyping-studio.html), which describes submission and material limits. Neither access nor a reservation was assumed. Confirm process, material, bed and sliced mass with the selected facility. No files were submitted.
