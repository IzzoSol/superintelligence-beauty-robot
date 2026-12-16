# Per-module verification gates (PROPOSAL until hardware exists)

Super Intelligence Beauty (SI-01), character by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is #1. **Mic is out** —
no microphone in the model, parts or BOM.

Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/)
prepares and checks each module before final assembly. The gates below
are our own equivalent for SI, in our own words, with our own joints and
parts. No SI hardware has been built or powered; every threshold marked
TBD must be set from the actual hardware before it is trusted. This page
sits between [assembly.md](assembly.md) (ID map, build order) and
[safety-bringup.md](safety-bringup.md) (staged first power): a module
that has not passed its gate does not get joined to the next module.

## Gate rules (all modules)

1. **Pass is recorded, not remembered.** Each gate ends with a dated
   record: module, parts accounted for, measured values, photos, and
   who checked it. No record = gate not passed.
2. **Fail stops that module.** Quarantine the suspect part, fix the
   cause, re-run the whole gate for that module — not just the failed
   line. Never join a failed module "to test it in place".
3. **Weigh every module.** Record each module's measured mass and where
   its balance point sits before joining. The whole-robot mass model
   (still an open decision) is built from these numbers, never guessed;
   a module whose mass is unrecorded blocks the stand/balance stage.
4. **Mirror check.** Left/right modules are verified against each other
   by a second person or a photo record before joining — swapped mirror
   parts are the easiest assembly error to make and the hardest to see
   once shells are on.
5. **Likeness parts are never structure.** Face shell, hair, cap and
   uniform pieces are fitted last, carry no load, and are never used as
   handles, supports or pry points during any gate.

## Gate A — each leg (hip, knee, ankle; joints 21–32 per side)

- Entry: actuators bench-tested and labelled per the
  [assembly ID map](assembly.md); shell/chrome parts present but not
  yet fitted over joints that still need access.
- Checks: unpowered manual sweep of hip/knee/ankle through the full
  placeholder range with no cable pinch or shell contact; fastener
  torque recorded per structural joint (values TBD from chosen
  fasteners/materials); harness strain relief at knee and ankle;
  encoder direction sign confirmed per joint on the bench bus.
- Pass evidence: sweep photos at both range ends, torque record,
  module mass + balance point, ID list matching the map.
- Fail examples: pinch anywhere in the sweep, ankle range short of the
  CAD-sheet limits, unlabelled or swapped mirror actuator.

## Gate B — waist and torso frame (joints 4–6)

- Entry: both legs passed Gate A; torso frame and waist actuators
  bench-tested.
- Checks: waist yaw/pitch/roll manual sweep unpowered; leg mounting
  faces flat and fully seated before torque; COM marker position
  measured against the frame datum and recorded (marker vs measured
  balance is re-checked at stand stage — see safety-bringup Stage 4).
- Pass evidence: sweep record, mounting torque record, waist module
  mass, COM datum measurement.
- Fail examples: frame flex or creak under hand load, mounting face
  gap, COM datum not measurable from the frame as built.

## Gate C — power and compute (in torso, before shells close)

- Entry: battery/compute fit gate passed
  ([battery-compute-bringup.md](battery-compute-bringup.md)); harness
  built per [electrical-harness.md](electrical-harness.md).
- Checks: continuity and polarity per rail, no shorts rail-to-rail or
  to chassis; every rail fused; E-stop proven to cut actuator power
  through its contactor with joints still disabled; logic rails powered
  alone — compute, IMU, eye cameras and CAN adapters enumerate and
  report telemetry; rail voltages measured under logic load and
  recorded (limits TBD from final parts).
- Pass evidence: rail voltage log, fuse list as fitted, E-stop cut
  test record, telemetry screenshot/log.
- Fail examples: any unfused rail, E-stop that only signals software,
  telemetry that cannot show state age.

## Gate D — each arm and hand (joints 7–20 per side, fingers F1–F12)

- Entry: shoulder/elbow/wrist actuators and finger servos bench-tested
  on their buses; hand assembled only after finger servos pass bench.
- Checks: unpowered sweep shoulder/elbow/wrist with cable-pinch watch
  at elbow and wrist; each finger servo moves its own finger only
  (cross-talk = mislabelled ID); chrome hand parts fitted without
  forcing servo horns; grip force is TBD — no grip claim until measured
  on hardware.
- Pass evidence: sweep record, finger ID map as verified, module mass,
  photos of hand at open/closed.
- Fail examples: finger cross-talk, wrist cable pinch, shell part
  carrying servo load.

## Gate E — head and neck (joints 1–3)

- Entry: neck actuators bench-tested; eye cameras proven in Gate C
  telemetry before the face shell closes over them.
- Checks: neck yaw/pitch/roll manual sweep with face shell fitted —
  no shell contact, no hair/cap interference through the range;
  likeness check against the reference sheet (face, hair, cap, halo
  ring) photographed front / three-quarter / side / back before
  cosmetic sign-off; head module mass recorded (it sits highest, so
  its mass error hurts balance most).
- Pass evidence: four-view photo set, sweep record, module mass.
- Fail examples: shell contact in sweep, likeness mismatch left
  "for later", camera view blocked by shell or hair.

## Join order after gates

Legs (A) → waist/torso (B) → power/compute proven inside torso (C) →
arms (D) → head (E), matching the assembly order in
[assembly.md](assembly.md). Only then does staged first power begin
([safety-bringup.md](safety-bringup.md) Stages 2–4), on a gantry, with
the per-module mass records summed into the mass model first. A summed
mass that disagrees with the scale at join time means a module record
is wrong — stop and find which one before any stand attempt.

## What this page does not claim

- No gate here has been run; there is no hardware yet. Passing a gate
  on paper is not passing it.
- No torque, current, temperature, grip or mass number is validated by
  this page. TBD means unknown, not "use a typical value".
