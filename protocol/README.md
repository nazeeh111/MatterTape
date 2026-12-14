# Blind qualification protocol

**Physical status — no units printed, no measured trials, no footage.** The public [short](fixture/) and [full](example/) sheets contain assignments and blank observation fields. [Pilot](pilot-model.csv), [model replay](replay.txt) and [partial strokes](../builds/exact/partial-model.csv) are synthetic. Do not enter observations in tracked files.

## Freeze and separate roles

Use one calibration fixture and up to three independently sliced and freshly printed units **per arm**. Apply the same [brief](../brief.md), machine, PETG lot, nozzle, 200 mm cube per piece, 300 cm³ solid cap per unit, permitted hardware, one assembly shift per unit, 5 N ceiling, 75 mm travel limit and scored attempts. Rotate arm order across builds. Record printer, orientation, slicer file, calibration, material, mass, total cost, rejected parts, work time and operator. Freeze geometry and calibration settings after the unscored fixture. No replacement print, assisting a scored stroke, hand-sorting successful histories or changing a threshold after scoring begins. Report inability to fabricate separately from a failed unit, a failed trial or an unattempted test.

| Arm | Quantity measured as x | Nominal stroke | Position tolerance |
|---|---|---:|---:|
| exact, hand, repeat | Strip travel to right | 61.75 mm | ±0.50 mm |
| native | Parallel cam travel to left | 74 mm | ±0.15 mm |
| native2 | Opposed cam travel to left | 70 mm | ±0.20 mm |
| holdout, ring | Separate transfer studies, strip travel | 61.75 mm | ±0.50 mm |
| fixture | Short tape travel | 31.75 mm | ±0.50 mm |

The primary tape position tolerance is a scoring threshold. Test the tighter [model assumptions](../FABRICATION.md) separately. For example, ±0.50 alone does not verify the proposed 0.10 mm slip allocation.

1. **Coordinator.** Preserve the fabrication revision and the secret schedule. Assign arm/build codes. Keep operator.csv, link.csv, metrology.csv and identifiers private. Use a fresh private integer, long enough to resist guessing, in place of the public example seed. Use that same integer for matched designs. The command order is shared. Random identifiers and reader ordering are different per arm. Preserve the originals for adjudication.
2. **Operator.** See only commands, with no reader answers. Use a force gauge and calibrated side or underside video for travel independent of the coded display. Use a clear base or an isolated underside fiducial. Check scale at the rack plane, lens distortion and timestamps. Aim for ≤0.05 mm and ≤0.05 N resolution. Characterize uncertainty and classify borderline or unresolved readings explicitly. Do not use sensors to control writing.
3. **Metrologist.** Without reader answers, measure travel before, at the stop, after each full return and at every delay. Record force traces, rate, drive pickups, assistance and home time. Independently transcribe the actual visible bits. Use a second blinded adjudicator for ambiguous optical truth. Preserve disagreements. Neither the intended row nor the decoder supplies optical truth.
4. **Reader.** Receive only shuffled, anonymized aperture crops and reader.csv. Remove image metadata, identifiers other than crop token, audio, timestamps, device edges, press count and operator. Combine arms where feasible. Match crop size, illumination and orientation. Rotate so bit 1 is leftmost. On the strip it starts at the marked B end and runs toward A. With the opposed cam use its own strip orientation. Confirm orientation with a separate reference card before scoring. The 12-wide arm cannot be width-blinded. Type raw bits as text including leading zeros, use ? for ambiguous and leave unavailable fields empty. Lock readings before revealing the key.

## Short gate

Run the [fixture](../builds/fixture/) first. Generate the assignments in a **new** private directory.

```sh
python3 trials.py plan protocol/short-01 918315 --arm fixture
python3 trials.py summary protocol/short-01 fixture
```

There are 21 randomized commands, three copies of each of the seven histories through length two. Two separate 1% no-contact taps bring the total to 23 and the planned crops to 46. Reset before every command. Use a 10 mm/s nominal approach. Hold the last complete press 2 s, release unaided, and record the aperture pattern and coordinate at 2 and 60 s. Check AB at 45 mm, BA at 52.5, A at 15 and AA at 37.5. Check the blank reset before the next command and again at the end. Do not show those positions to the reader.

Pass only with one driving capture per complete stroke, correct held and unloaded rows, no extra step during dwell or unloading, zero assistance, no motion on either tap, ≤5 N and return within 2 s. Require the correct physical pattern and unambiguous raw bits on every short crop. Check the single-bit correction offline on each gold word. Record any slip over 0.10 mm separately from the ±0.50 mm row criterion. A jam, failed reset, force excess, wrong write, obscured mark or missed gate blocks scale-up until diagnosed. No-fabrication status is pending.

Use the cam proposals’ individual routing coupons under the same single-fixture allowance. The parallel design needs pin withdrawal over its rear rail. The opposed design needs the over-center trip to raise and lower the follower. Do not treat the short rack as evidence for either cam.

## Matched runs

```sh
for arm in exact hand repeat native native2 holdout ring
do
  python3 trials.py plan "protocol/study-$arm" 918315 --arm "$arm"
done
python3 trials.py score protocol/study-exact exact > protocol/study-exact/crops.json
python3 trials.py summary protocol/study-exact exact > protocol/study-exact/report.json
```

* **Before scoring**, log an unassisted B→BB on the first full build, including force, held, release and 60 s observations. The rack moves 60 to 120 mm past four idle and four return ramps. Also inspect initial B for tip lift and the longest BB→BBB move on each cam. Check the shortest move from empty to A. Use the matching decode.csv for every arm. Keep these diagnostics separate. No extra tuning or print.
* **Reset** for every row of operator.csv, even empty. Log zero_mm, zero_bits and total positive work_mJ in reset.csv, plus a trace locator. Measure access, spreading or detent action, translation and replacement. For each positive work increment use mean force times path displacement, in N mm = mJ. Give no credit for returned energy. Record failed resets. Do not supply an off-record corrective stroke.
* **Complete histories** cross all 15 prefixes with three builds, two conditioning stages, two mounts per stage and slow/fast rates of 10/50 mm/s ±20%. Remove and reinstall between mounts, checking level and calibration. Stroke to the stop once, dwell 0.5 s, then unload completely, allowing at most 2 s to self-home before the next press. Record all prefix strokes in strokes.csv using mm, N, mm/s and seconds. Write 0 for unassisted or 1 for assisted. Count driving contacts only. Stop on binding or excess force. Leave unobserved planned rows intact. A final edge is conditionally scored only when its parent was reached. A failed path still fails the end-to-end test.
* **Partials** after each second mount cross seven possible nonterminal parents with both probe keys and 1%, 50% and 90% of nominal travel. Write the prefix normally then release the probe at the measured target ±0.10 mm. Retest the parent as reference. Any pickup, motion, residual or false valid row merits inspection. Keep partial outcomes outside the legal-history denominator. Always reset afterward.
* **Wear** between stages adds 504 full strokes per build. Do 21 rounds of all eight triples, resetting each triple. Record completion, actual cumulative strokes including setup and tests, failures, temperature and humidity. Wear denotes extra conditioning strokes. Record chronology, jams and any changes in timing or friction.
* **Delays** use synchronized crops at 2 and 60 s after release. Include 1 h for A, AA, ABA and BAA at each slow second mount. Empty runs start from reset release. Do not touch between reads. There are 360 full histories (24 per history), 252 partial challenges and 1,248 crops per arm. A crop is not an independent print.

## Reading a synthetic summary

```sh
python3 trials.py summary protocol/example exact
```

The public sheets contain the plan and blank observations. Expect 360 scheduled full runs, 360 missing and zero qualified. Keep the generated headers and every planned row. Put `?` alone in an ambiguous field. A mixture of bits and question marks belongs only in the separate study decoder. Do not use it to fill the sheets.

A crop is `missing` when required evidence is blank. Otherwise it is `ambiguous` when a value is `?`. These checks include the metrology video, reset and stroke evidence, and the conditioning sheets for later runs. Neither status qualifies. The summary counts a run once in each applicable category. A missing video and an uncertain force on the same run increase both counts. Check `evidence_gaps` for the phase, reason, sheet and field. For example, `full/missing/metrology.video` counts full runs missing a locator at one or more delays.

Use `0` or `1` in `strokes.csv` for known assistance, and a complete binary word in `reset.csv` for a known zero reading. Malformed fields stop scoring and name the sheet and field. Correct the transcription from the retained source before retrying.

For each build the scorer checks the conditioning sequence once. The first cumulative total must include at least every confirmed full press before conditioning, including the prefixes of partial challenges, and the first completed triple. In the fully completed synthetic example, 136 presses in full paths plus 60 full prefix presses and the first three conditioning strokes give a lower bound of 199. The example records 241 because it also counts 42 partial probes. Each subsequent completed triple adds at least three. A gap can reflect other documented work. A repeated count, missing triple or absent locator flags `conditioning_unverified` for that build’s conditioned runs. Chronology and the actual totals still require independent checking.

## Attribution and decision

The scorer checks the schedule, joins, limits and observations, while the coordinator must verify actual footage, calibration, dwell, timestamps, mounting and trace contents. Missing files, questionable evidence or uncertainty across a threshold require manual qualification. Do not infer a physical pass from the presence of a file locator.

| Observation | Interpretation |
|---|---|
| Wrong held coordinate, missed or multiple capture | Write error during approach or drive |
| Correct hold, wrong release | Return backdrive or coast |
| Later loss of position | Delayed retention error |
| Correct coordinate, wrong optical bits | Mark, alignment or visibility fault |
| Reader differs from adjudicated image | Read error, even if the underlying write is wrong |
| Several wrong bits in one frame or the same bits across delays | Investigate common displacement, mask shift, lighting or coupled reads |
| Wrong valid code at a different coordinate | Silent write alias, outside the read guarantee |

Report all concurrent faults. A miscorrection is a wrong result relative to a known valid displayed word. A wrong command label may also follow a perfectly transcribed wrong write. Summaries keep same-frame pairs and recurrence across delays separate. Neither proves statistical correlation. Check clustering across builds and correlate suspected shifts with independent metrology. Never pool injected flips with reader data.

For a full run require a verified reset, valid force/rate/return and path, correct and stable physical code and position, at most one transcription error and correct decoding at **every** scheduled delay. Report qualified runs over all scheduled runs, missing evidence separately, and conditional edge counts by reached parent. Compare matched arms within build number and report individual builds. Require zero failed or missing attempts for an all-cases claim. Three physical replicates would not establish a general reliability rate.

Preserve all original sheets, uncropped videos, synchronized raw force and position traces, clock reference and SHA-256 inventory in the ignored session folder. For an uncut demonstration start on the scale, both pads and clock. Show the first attempt at reset, blank, A, AA, AB, BA, ABA and BAA from separate resets, B→BB, a 1% tap, a deliberate partial, complete unload, 60 s hold and final reset. Keep the recorder running. Reveal the command key only after the reader sheet is locked. Keep any crops as derivatives. No video or physical observation is represented by the model files.
