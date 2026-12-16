# Maintenance and repair (PROPOSAL until hardware exists)

Super Intelligence Beauty (SI-01), character by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is #1. **Mic is out** —
no microphone in the model, parts or BOM, so there is no audio input
to maintain or repair.

Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/)
presents its humanoid as repairable by design, with off-the-shelf
failure points swapped without rebuilding major assemblies. This page
is our own equivalent for SI, in our own words, with our own joints,
parts and limits. Nothing is copied from there.

No SI hardware has been built or powered. Every interval below is a
starting proposal for the first build, to be replaced by measured
wear and temperature data. Every threshold marked TBD must be set
from the actual hardware — never borrowed from another robot.

## Design rule: swap modules, not the robot

- Every actuator is a named, ID'd unit from the
  [assembly ID map](assembly.md) (IDs 1-32). A failed unit is swapped
  whole; it is repaired on the bench afterwards, never opened in place
  on the robot.
- Cables are labelled at both ends (see
  [electrical-harness.md](electrical-harness.md)), so a swap is:
  power off, unplug, unbolt, bolt in the spare, plug in, re-run the
  bench checks for that one joint. If a swap needs cutting or
  re-soldering, the harness design is wrong — fix the harness.
- Likeness parts (face shell, cap, uniform, chrome hands/boots) are
  never structural, never handles, and never load-bearing during a
  repair. Support the robot by its frame or gantry, not by its shell.
- A swapped-in actuator is a new unit until proven: it goes through
  the same one-actuator bench stage as a first-build part
  ([safety-bringup.md](safety-bringup.md) Stage 1) before it carries
  load, and its zero/sign is re-verified against
  [/api/joints.json](../public/api/joints.json) — left/right mirror
  signs differ on roll/yaw joints, so a spare is not plug-and-play
  until its direction is recorded.

## Before every powered session

1. E-stop test: confirm it cuts actuator power before any joint is
   commanded. A software stop never substitutes.
2. Visual sweep: cable pinch points at every moving joint, shell
   contact marks, loose fasteners, damaged connectors.
3. Battery: charge state, case damage, swelling, connector heat
   discolouration. Any swelling or damage quarantines the pack —
   do not charge it "to see".
4. Gantry/harness attached for anything beyond bench motion.
5. Log opened (fields below) before power, not reconstructed after.

## After every powered session

1. Power down in order, then check actuator housings for abnormal
   heat by touch/IR; record any unit noticeably hotter than its
   mirror twin.
2. Note any new noise, backlash, encoder jump or current anomaly
   against the joint ID, even if motion "looked fine".
3. Battery to storage charge if it will sit (level TBD from the pack
   supplier's guidance for the chosen 48 V pack — that line is still
   pending quote, see [parts.md](parts.md)).
4. Close the log entry the same day.

## Periodic (PROPOSAL intervals, replace with measured data)

| Interval | Check |
|---|---|
| Weekly (or 10 powered hours) | Fastener torque spot-check on structural joints (values TBD from chosen fasteners/materials); harness strain-relief inspection; connector seating. |
| Monthly (or 40 powered hours) | Full unpowered range-of-motion sweep by hand watching for cable pinch and shell contact; backlash check per joint vs its recorded baseline (TBD); IMU (BNO085) orientation sanity vs a known level surface. |
| Quarterly | Battery capacity check vs its first-build baseline (TBD); spare-actuator bench spin so spares do not sit dead; review the log for repeat faults on the same ID. |
| After any fall or impact | Full Stage 0 unpowered checks from [safety-bringup.md](safety-bringup.md) before the next power-up, plus likeness-shell inspection. A fall is a stop condition, not a shrug. |

## Spares to keep on the shelf (PROPOSAL)

One spare of each actuator type in the parts list, so any single
failure is a swap, not a shipping wait:

- CubeMars AK80-6 KV100 (hip/knee, 8 fitted)
- CubeMars AK70-10 KV100 (waist, 3 fitted)
- CubeMars AK60-6 V1.1 KV140 (shoulder, 6 fitted)
- CubeMars AK45-10 KV75 (neck/elbow/ankle, 9 fitted)
- Waveshare ST3215 (wrist, 6 fitted) — cheap enough to keep two
- One BNO085 IMU module, one set of harness connectors/fuses per rail

Prices and order links live in [bom.md](bom.md) / [parts.md](parts.md);
this page does not restate them, so they cannot drift apart. A spare
that has never been bench-tested is not a spare — test on arrival,
label with ID-ready blank, firmware and direction, then shelf it.

## Quarantine rule

Any actuator that draws abnormal current, reports encoder jumps, or
runs hot at rest is quarantined: tagged with date, joint ID and
symptom, and kept off the robot until bench diagnosis explains it.
Same for a damaged battery pack. "It worked when I put it back" is
not a diagnosis.

## Transport and storage

- Transport unpowered, battery disconnected or removed per the pack
  supplier's guidance (TBD), joints supported so no actuator carries
  the robot's weight through its gearbox in transit.
- Face shell and likeness parts padded separately from tools and
  spares; nothing heavy rests on the shell.
- Store dry, battery at storage charge, robot on its stand/gantry —
  not standing on its own ankle actuators for weeks.

## Repair log fields

Date · joint ID and name · symptom · session hours at failure ·
swapped-in unit serial/firmware/direction · bench-check result ·
root cause (or "unknown — quarantined") · follow-up date. The log is
what turns the PROPOSAL intervals above into measured ones; without
it, every interval stays a guess and must stay labelled PROPOSAL.
