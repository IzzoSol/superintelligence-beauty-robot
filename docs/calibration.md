# Joint calibration: zero, sign, measured stops

Status: **PROPOSAL** — no hardware exists yet, so no step here has
been run on a real build. This page turns the one zero/calibration
bullet in [wiring.md](wiring.md) into a recordable procedure, so the
first builder produces measured zeros and stops instead of trusting
placeholder numbers. Likeness stays the first priority; no microphone
is part of the model or the recommended build — do not fit or order
one.

The staged, record-everything shape follows the pattern of the
[Asimov documentation](https://docs.asimov.inc/) as a reference only.
All steps, names and numbers below are this project's own; no Asimov
specifications, dimensions or text are copied, and no endorsement is
claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

Companion docs: [joints.md](joints.md) (32 DOF, sign conventions),
[wiring.md](wiring.md) (actuator map, bus IDs, rails),
[testing.md](testing.md) (bring-up gates), [safety.md](safety.md)
(stop conditions), [maintenance.md](maintenance.md) (re-checks after
swaps and impacts).

## What calibration has to prove, per joint

Three separate facts, recorded separately — a joint is not
"calibrated" until all three rows exist in the log:

1. **Zero offset.** The encoder reading (output-side AS5047P where
   fitted — only 6 boards, placement TBD, not one per joint —
   otherwise the actuator's own motor-encoder or servo feedback)
   when the joint is physically
   at the 0° pose [joints.md](joints.md) defines (neutral standing
   pose; elbows and knees at 0 are straight, since their ranges start
   at 0; ankle pitch at 0 is a flat foot). The offset lives in the
   builder's controller config, never baked into `joints.json` —
   that file stays the shared definition every tool reads.
2. **Sign.** A small commanded positive step moves the joint in the
   `+` direction joints.md states (for example `Neck_Yaw` + is turn
   left, `L_Ankle_Pitch` + is dorsiflexion). A reversed joint is
   fixed in config and re-verified, not by swapping wires and hoping.
3. **Measured stops.** Where the real mechanical travel ends in each
   direction. Only the ankle limits come from the CAD sheet
   (pitch −45°/+20°, roll ±20°); every other limit in joints.md is a
   placeholder. The measured stop, minus a safety margin that is
   still TBD, becomes the locked software limit — the placeholder
   never does.

## Before the first joint moves

- Gate 2 in [testing.md](testing.md) has passed: rails metered,
  actuator IDs set on the bench and locked against the map in
  [wiring.md](wiring.md), CAN bitrate (proposed 1 Mbps both buses)
  verified at Gate 2 and written down.
- Robot supported so it cannot fall, shells and outfit off (they go
  on last, per [assembly.md](assembly.md); never calibrate through a
  likeness shell, and never use a shell as a handle or a stop).
- One E-stop owner, named in the log, per [safety.md](safety.md).
  Start in DAMP. One joint enabled at a time; every other joint
  stays damped or mechanically supported.
- A level or inclinometer for segment angle, not eyeballing. Record
  which tool was used; a phone level is a tool if its reading is
  written down, an eyeball is not.

## Order and procedure

Work proximal to distal so a moving segment never carries an
uncalibrated chain: waist (3), hips (6), knees (2), ankles (4),
shoulders (6), elbows (2), wrists (6), neck (3) last — 32 joints,
matching `joints.json`. Left and right sides are calibrated
independently; their offsets will differ even though their limits
mirror (the validator enforces mirrored limits, not mirrored
offsets).

For each joint:

1. In DAMP, move the joint by hand to its 0° pose. Confirm with the
   level on the moving segment where the pose allows it. Use a tool,
   not fingers, to nudge a limb near a pinch point
   ([safety.md](safety.md)).
2. Record the raw encoder reading (same source as above: output-side
   where fitted, otherwise the actuator's own feedback) as the zero
   offset candidate.
   Command the joint to 0 under power and confirm it returns to the
   same physical pose; if it settles somewhere else, the offset is
   wrong — find out why before continuing.
3. Command the smallest positive step the controller allows, well
   inside the placeholder range. Confirm the motion matches the `+`
   direction in joints.md. Record sign verified, with date. Wrong
   direction is a stop condition: back to DAMP, fix config, repeat
   from step 2.
4. Sweep slowly toward each end of travel, by hand in DAMP first,
   then under power at the lowest speed that moves reliably. Stop at
   the first firm mechanical resistance — do not drive into the stop
   to "find" it, and do not use cable tension, shell contact or
   another limb as the stop. Record both measured stops in degrees
   relative to the calibrated zero.
5. Set the software limit inside the measured stop. The margin is
   TBD until a real build exists; whatever margin is chosen is
   written in the log next to the measured stop it came from.

The 12 finger servos (DYNAMIXEL XL330, tendon-driven) are not part
of the 32 DOF and are **not** calibrated here: the tendon routing is
still undesigned ([assembly.md](assembly.md)), so finger zero and
endpoints stay TBD until that design exists. Do not improvise tendon
travel to fill in the table.

## The calibration log

One row per joint, kept with the build log (the maintenance log
format in [maintenance.md](maintenance.md) carries the same fields
for later re-checks):

| Field | Source |
|---|---|
| Joint name | exactly as in joints.md / `joints.json` |
| Bus + bus ID | locked ID map from [wiring.md](wiring.md) |
| Raw encoder reading at 0° | step 2 |
| Offset applied in config | controller config, versioned |
| Sign verified (+ direction matches joints.md) | step 3, with date |
| Measured stop, negative / positive (deg) | step 4 |
| Software limit set, and margin used | step 5 |
| Tool used for zero pose | level / inclinometer, named |
| Firmware / config version, date, builder | every row |

A calibration is complete only when all 32 rows exist, every joint
returns to the neutral pose when commanded to 0 from either
direction (record the repeatability error; the pass threshold is TBD
until hardware exists), and no joint sits at a software limit in the
neutral pose. Only then do measured limits replace placeholders in
`joints.json` — followed by regenerating the URDF/MJCF exports and
running `scripts/validate_repo.py`, which fails if joints, URDF and
MJCF disagree.

## Re-calibration triggers

Re-run the full three-fact procedure for a joint after: an actuator
swap or re-fit of its horn/linkage, any fall or impact, a broken
witness mark on its fasteners ([maintenance.md](maintenance.md)),
encoder or harness replacement on that joint, or any session where
motion direction or zero pose looks wrong. A swapped actuator keeps
the joint name and bus ID; it does not keep the old offset.

## In the simulator today

SIM zero is simply `joints.json`: the Drive app and the MCP
`set_joints` verb work in the joints.md sign convention and reject
targets outside the stated limits rather than clamping them. That
proves the convention is consistent across tools; it proves nothing
about hardware zeros, which is why this page is a proposal until a
build exists.

## Open items (not decided here)

- Software-limit margin inside the measured stop: TBD.
- Return-to-zero repeatability pass threshold: TBD.
- Whether offsets are stored per-actuator or per-joint in the
  controller config: TBD, decided with the controller choice in
  [decisions.md](decisions.md).
- Finger tendon zero/endpoints: blocked on the tendon design.
