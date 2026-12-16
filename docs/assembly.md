# Assembly order

Status: **PROPOSAL** for hardware that does not exist yet. No robot has
been built from this page; it is the planned build sequence so a first
builder is not inventing the order on the bench. Likeness stays the
first priority; no microphone is part of the model or the recommended
build — do not fit or order one.

The staged shape (prepare, build module by module, test between
stages) follows the pattern of the
[Asimov documentation](https://docs.asimov.inc/) as a reference only.
All steps, names and numbers below are this project's own; no Asimov
specifications, dimensions or text are copied, and no endorsement is
claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

Companion pages: [parts.md](parts.md) (what to order),
[wiring.md](wiring.md) (buses, IDs, rails), [joints.md](joints.md)
(32 DOF and limits), [testing.md](testing.md) (the gate after each
stage below). CAD files (STEP/STL per part) do not exist yet, so
every machined/printed part below is still gated on that work.

## Stage 0 — bench prep

- Pass Gate 0 and Gate 1 in [testing.md](testing.md) first: repo
  validator green, parts sorted by module, every actuator labelled
  with its joint name, left/right pairs kept separate.
- Set bus IDs on the bench, one actuator at a time, per
  [wiring.md](wiring.md). Never set IDs with two unconfigured
  actuators on the same bus.
- Fasteners are 18-8 stainless socket heads (M1.6–M4) with hardened
  dowel pins (Ø3–12 mm). No torque table exists for this build yet:
  use the fastener supplier's table for the screw size and the
  weaker of the two joined materials, record what you used, and do
  not carry a torque value over from another robot. Thread-locking
  compound only where a joint will not need reopening for wiring.

## Stage 1 — pelvis and legs (structure first, power last)

1. Hip structure and hip bearings, then the six hip actuators
   (pitch/roll/yaw ×2). Check each axis turns freely by hand before
   the next actuator goes on; a stiff axis found now is cheap.
2. Thigh frames, knee bearings and knee actuators, then calf struts.
3. Ankle actuators last in the leg. The ankle is a 2-DOF
   pitch/roll pair and its differential linkage is still an open
   design item (see [decisions.md](decisions.md)) — do not improvise
   the linkage at assembly time.
4. Build the second leg as a mirror, not a copy: re-check label
   side before every fastener.

## Stage 2 — waist and torso frame

- Waist actuators (3 DOF) onto the pelvis, then torso frame/struts.
- Leave shell and chrome parts off. Anything decorative fitted now
  will come off again for wiring, and chrome shells scratch.
- Mount compute, IMU and encoder boards where they can be reached
  with the torso closed; photograph every connector before closing
  anything over it.

## Stage 3 — arms and hands

1. Shoulder actuators (6 DOF: pitch/roll/yaw ×2), upper-arm frames,
   elbow actuators, forearm frames.
2. Wrist servos (ST3215, TTL bus) and finger actuators
   (XL330, their own TTL bus, not part of the 32 DOF). Tendon
   routing for the fingers is not designed yet — hands stay
   unpowered until it is.
3. Route arm harnesses with slack at shoulder and elbow across the
   full placeholder range in [joints.md](joints.md); a harness that
   only fits at neutral will tear at the first real sweep.

## Stage 4 — head and neck

- Neck actuators (3 DOF), then head structure, eye cameras/display
  and the porcelain face shell last. The face is the likeness —
  handle it as a finished surface, not a bracket.
- No microphone is fitted in the head or anywhere else.

## Stage 5 — power and harness, still no motion

- Battery, BMS, power panel with main switch and E-stop, DC-DC
  converters (12 V / 24 V / 5 V rails), fuses. Verify each rail with
  a meter before it touches a load — the 24 V ankle/neck/elbow
  actuators must never see the 48 V rail (see [wiring.md](wiring.md)).
- CAN twisted pair for the two CAN buses, terminated at both ends;
  TTL runs kept separate from CAN runs.
- Then Gate 2 in [testing.md](testing.md): power with no motion,
  every device answering at its mapped ID.

## Stage 6 — shells, outfit, first motion

- Chrome shells and outfit go on only after Gate 3 (one joint at a
  time) passes with the structure bare, so a wrong-direction joint
  is visible instead of hidden under a shell.
- First standing and walking follow Gate 4. The recommended
  actuators suit slow walking and posing, not running; run mode
  stays a simulation feature.

## Record-keeping

Log per module (format in [maintenance.md](maintenance.md)): date, builder, fastener torques used, measured
module mass against the budget in [parts.md](parts.md), and any
part that did not fit as drawn. A stage is done when its log entry
and its testing gate both exist — not before.

## Actuator ID map (design, freeze before ordering harness)
32 DOF from `/api/joints.json` + 12 finger servos (XL330, TTL bus, IDs F1–F12).
CAN bitrate is TBD; proposed per-bus IDs (sequential within CAN-A /
CAN-B / TTL, unique per bus) are generated into
`/api/actuator-map.json` by `tools/generate_actuator_map.py` and must
be frozen at bench test. The assignment order below is the
labelling order — label every actuator with its joint name before assembly,
mirror parts (arms/legs) especially. Record ID, firmware, direction and
limits per actuator at bench test.

| # | Joint | Actuator (recommended) | Bus | Limits |
|---:|---|---|---|---|
| 1 | Neck_Yaw | AK45-10 | CAN-B (arms/neck) | -70° to 70° (placeholder) |
| 2 | Neck_Pitch | AK45-10 | CAN-B (arms/neck) | -40° to 45° (placeholder) |
| 3 | Neck_Roll | AK45-10 | CAN-B (arms/neck) | -30° to 30° (placeholder) |
| 4 | Waist_Yaw | AK70-10 | CAN-A (legs/waist) | -45° to 45° (placeholder) |
| 5 | Waist_Pitch | AK70-10 | CAN-A (legs/waist) | -25° to 35° (placeholder) |
| 6 | Waist_Roll | AK70-10 | CAN-A (legs/waist) | -25° to 25° (placeholder) |
| 7 | L_Shoulder_Pitch | AK60-6 | CAN-B | -50° to 170° (placeholder) |
| 8 | L_Shoulder_Roll | AK60-6 | CAN-B | -20° to 150° (placeholder) |
| 9 | L_Shoulder_Yaw | AK60-6 | CAN-B | -80° to 80° (placeholder) |
| 10 | R_Shoulder_Pitch | AK60-6 | CAN-B | -50° to 170° (placeholder) |
| 11 | R_Shoulder_Roll | AK60-6 | CAN-B | -20° to 150° (placeholder) |
| 12 | R_Shoulder_Yaw | AK60-6 | CAN-B | -80° to 80° (placeholder) |
| 13 | L_Elbow | AK45-10 | CAN-B | 0° to 145° (placeholder) |
| 14 | R_Elbow | AK45-10 | CAN-B | 0° to 145° (placeholder) |
| 15 | L_Wrist_Pitch | ST3215 | TTL servo bus | -70° to 70° (placeholder) |
| 16 | L_Wrist_Roll | ST3215 | TTL servo bus | -25° to 25° (placeholder) |
| 17 | L_Wrist_Yaw | ST3215 | TTL servo bus | -80° to 80° (placeholder) |
| 18 | R_Wrist_Pitch | ST3215 | TTL servo bus | -70° to 70° (placeholder) |
| 19 | R_Wrist_Roll | ST3215 | TTL servo bus | -25° to 25° (placeholder) |
| 20 | R_Wrist_Yaw | ST3215 | TTL servo bus | -80° to 80° (placeholder) |
| 21 | L_Hip_Pitch | AK80-6 | CAN-A | -20° to 120° (placeholder) |
| 22 | L_Hip_Roll | AK80-6 | CAN-A | -25° to 45° (placeholder) |
| 23 | L_Hip_Yaw | AK80-6 | CAN-A | -40° to 40° (placeholder) |
| 24 | R_Hip_Pitch | AK80-6 | CAN-A | -20° to 120° (placeholder) |
| 25 | R_Hip_Roll | AK80-6 | CAN-A | -25° to 45° (placeholder) |
| 26 | R_Hip_Yaw | AK80-6 | CAN-A | -40° to 40° (placeholder) |
| 27 | L_Knee | AK80-6 | CAN-A | 0° to 140° (placeholder) |
| 28 | R_Knee | AK80-6 | CAN-A | 0° to 140° (placeholder) |
| 29 | L_Ankle_Pitch | AK45-10 | CAN-A | -45° to 20° (CAD sheet) |
| 30 | L_Ankle_Roll | AK45-10 | CAN-A | -20° to 20° (CAD sheet) |
| 31 | R_Ankle_Pitch | AK45-10 | CAN-A | -45° to 20° (CAD sheet) |
| 32 | R_Ankle_Roll | AK45-10 | CAN-A | -20° to 20° (CAD sheet) |

Per-module gates before joining modules: [module-verification.md](module-verification.md).
