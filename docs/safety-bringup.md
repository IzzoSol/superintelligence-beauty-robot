# Safety, bring-up and calibration (PROPOSAL until hardware exists)

Super Intelligence Beauty (SI-01), character by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is #1. **Mic is out** —
no microphone in the model, parts or BOM.

Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/) splits
its hardware manuals into preparation, assembly and post-assembly testing.
This page is our own equivalent for SI, in our own words, with our own
joints and parts. Nothing here is copied, and no threshold below is a
measured value — every limit marked TBD must be set from the actual
hardware before it is trusted.

No SI hardware has been built or powered. This is a plan for the first
build, not a record of one.

## Non-negotiables

1. **Hardware E-stop first.** The E-stop cuts actuator power through a
   DC-rated contactor (see [bom.md](bom.md)); a software stop is a
   separate, weaker thing and never substitutes for it. Test the E-stop
   cuts power before any joint is commanded.
2. **Gantry before ground.** First power, first stand and first steps
   happen on a gantry/harness that can catch the full mass. Never
   first-walk ungantried (see [assembly.md](assembly.md)).
3. **One change at a time.** Raise exactly one of: supply current limit,
   torque limit, speed cap, or number of enabled joints — then re-check.
   Never raise two in the same step.
4. **Placeholder limits are not safety limits.** Joint ranges in
   `/api/joints.json` are placeholders except the ankle (CAD sheet).
   Software must enforce the narrower of the placeholder range and the
   measured mechanical range once hardware exists.
5. **A failed check stops the sequence.** Do not skip ahead to "see if it
   works anyway". Record the failure, fix the cause, restart that stage.

## Hazards this design carries

- **Fall.** A standing humanoid that loses balance falls with its full
  mass (~32 kg estimated, ~35 kg with outfit — [parts.md](parts.md))
  from standing height. Nobody stands inside the fall radius (her
  height in every direction) while she is powered and unsupported;
  first standing tests use the gantry/harness above, rated to catch
  the full mass.
- **Pinch and crush.** 32 powered joints plus 12 finger actuators
  close gaps at knees, elbows, waist, neck and fingers. Hands stay
  out of joint gaps whenever a bus is powered, including during
  zero/calibration — use a tool, not fingers, to nudge a limb.
- **Battery.** The pack is the largest stored-energy item in the
  build. Charge it only with its matched charger, on a non-flammable
  surface, attended; a swollen, punctured or hot pack is retired,
  never charged "to see". The pack and BMS supplier instructions
  outrank anything written here.
- **Heat.** Actuators under stall or repeated load heat up before
  they fail. A joint too hot to keep a hand on is a stop condition,
  not a data point to push past.
- **Unexpected motion.** A wrong bus ID, a stale command, or a
  reconnect can move a joint nobody asked to move. That is why IDs
  are set on the bench one actuator at a time (Stage 1) and why the
  dead-man exists.

## Controls that must carry from sim to hardware

- **E-stop test at every gate.** Before any motion test in
  [testing.md](testing.md): press the E-stop, confirm the actuator
  rails are dead, then reset. An E-stop that only sends a software
  stop fails the gate.
- **Fuses are never uprated.** A blown fuse on a harness rail
  ([electrical-harness.md](electrical-harness.md)) is replaced only
  after the cause is found — never with a higher rating to stop it
  blowing.
- **Dead-man (SIM today, required on hardware):** motion stops 2 s
  after the last bridge command ([mcp.md](mcp.md)). On hardware the
  same rule must hold if the link drops — silence means stop, never
  "keep going".
- **Guard thresholds set before standing.** Temperature, battery and
  fault thresholds that refuse motion verbs while tripped are set
  before first standing tests; `damp`/`stand` staying allowed is
  deliberate, so a tripped guard never traps her mid-fall.
- **Reject, don't clamp.** Out-of-limit joint targets are rejected
  rather than clamped, in sim and as required hardware behaviour.
  Placeholder limits (everything except the ankles) are not safe
  travel ranges — first motion is limit-finding at low speed, one
  joint at a time.

## Bench rules

1. One person owns the E-stop during any powered test; that person
   does nothing else.
2. Power comes up in the stage/gate order below and in
   [testing.md](testing.md) — rails with no actuators, then one
   joint, then a limb, then standing. Skipping a gate voids the
   checks before it.
3. Shells and outfit go on last ([assembly.md](assembly.md)): chrome
   covers pinch points and hides heat and loose fasteners, so they
   are fitted only after one-joint testing passes.
4. Any smoke, smell, swelling, unexpected motion, or rail voltage
   outside its labelled range: E-stop, disconnect the battery, and
   write down what happened before touching anything else.
5. Nobody — builder, visitor, or pet — inside the fall radius while
   she is powered and unsupported. Likeness work (face shell, cap,
   outfit) happens powered down.

## Stage 0 — unpowered checks

- Continuity and polarity per rail; no shorts between rails or to chassis.
- Every actuator labelled with its joint name and ID from the
  [assembly ID map](assembly.md); mirror parts (left/right) double-checked
  by a second person or a photo record.
- Fastener torque recorded per structural joint (values TBD from the
  chosen fasteners/materials — do not borrow numbers from another robot).
- Harness strain relief at every moving joint; full manual range-of-motion
  sweep by hand, unpowered, watching for cable pinch and shell contact.
  Face shell and likeness parts are never used as handles or supports.

## Stage 1 — bench, one actuator at a time

- Current-limited bench supply, one actuator, no load. Verify ID, direction
  sign, encoder reading vs commanded angle, and temperature rise at rest
  and under slow motion. Record firmware, direction and limits per unit.
- Any actuator that draws abnormal current, reports encoder jumps, or runs
  hot at rest is quarantined — not installed "to test later".
- Finger servos (XL330) and wrist servos (ST3215) get the same treatment on
  their TTL bus before the hands are assembled.

## Stage 2 — powered, joints disabled

- Robot on gantry, E-stop in reach, actuator power off. Power logic rails
  only: compute, IMU (BNO085), eye cameras (OV2735), CAN adapters.
- Verify telemetry end-to-end (state age, temperatures, battery) and that
  the MCP `preflight` refuses motion without live state, as designed in
  [mcp.md](mcp.md). Confirm the dead-man stop and the guard trip behaviour
  in sim before enabling any real joint.
- Measure rail voltages under logic load; record them. Buck output limits
  and fuse ratings: TBD from the final parts, recorded here when chosen.

## Stage 3 — joint-by-joint enable

- Enable one joint at a time at the lowest torque/current limit that moves
  it, gantry taking the weight. Command small excursions around zero only.
- For each joint record: zero offset (encoder value at the reference pose),
  direction sign confirmed against `joints.json`, measured mechanical
  min/max, backlash estimate, and current at rest/holding.
- Update the calibration record (below) as you go — a joint without a
  record is treated as uncalibrated and stays disabled in software.
- Stop conditions: unexpected direction, oscillation, current spike,
  temperature climb, cable pinch, or any shell/likeness part taking load.

## Stage 4 — stand, balance, walk (gantry throughout)

- `damp` → `stand` → `balance` in that order, telemetry watched the whole
  time; only then slow steps. The recommended actuators suit slow walking
  and posing, not running (see [build-it.md](build-it.md)) — run mode stays
  a simulation feature until hardware proves otherwise.
- Compare the centre-of-mass marker against measured balance; a mismatch
  means the mass model is wrong, not that the marker needs nudging.
- Temperature/current log for the full session; session ends on any
  guard trip until the cause is understood.

## Calibration record (template — fill on hardware, never in advance)

| Joint | ID | Firmware | Zero offset | Sign OK | Mech. min/max | Backlash | Rest current | Date/initials |
|---|---|---|---|---|---|---|---|---|
| (one row per joint, 32 + 12 fingers) | | | | | | | | |

Rows are added only from measurement. An empty table is the honest state
until a build exists. The machine-readable form of this record is
`/api/calibration.json` (generated by `tools/generate_calibration.py`,
all 32 joints `UNCALIBRATED` today); procedure and field rules live in
[calibration.md](calibration.md).

## Open items (not decided here)

- E-stop category/rating and whether it latches: supplier and
  builder decisions; the panel choice is in [parts.md](parts.md),
  its rating is not yet recorded.
- Tether/gantry design for first standing tests: undesigned.
- Thermal limits per actuator: supplier datasheet values to be
  recorded in the guard defaults once parts are ordered; none are
  invented here.
- Battery chemistry, capacity and charger: open decisions in
  [decisions.md](decisions.md); this page sets handling rules, not
  the choice.

## What this page does not claim

- No threshold, torque, current, temperature or runtime number here is
  validated; TBD means unknown, not "use a typical value".
- Passing these stages does not certify the robot safe for unsupervised
  or public operation. That judgement needs the finished build, its real
  mass and limits, and whoever is responsible for operating it.
