# Assembly and bring-up testing

Status: **PROPOSAL** for hardware that does not exist yet, plus **SIM**
checks that run today. Nothing here is a claim that a robot has been
built or tested. Likeness stays the first priority; no microphone is
part of the model or the recommended build — do not fit or order one.

The staged shape (sort by module, label every actuator, test after
assembly in small gates) follows the pattern of the
[Asimov documentation](https://docs.asimov.inc/) as a reference only.
All steps, names and numbers below are this project's own; no Asimov
specifications, dimensions or text are copied, and no endorsement is
claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

Build sequence these gates attach to: [assembly.md](assembly.md).
Hazards and bench rules: [safety.md](safety.md).

## Gate 0 — before ordering

- Run `python3 scripts/validate_repo.py` (SIM, runs today): 32 joints
  consistent across `joints.json`, URDF and MJCF (names + limits, deg/rad),
  ankle limits match the CAD sheet, left/right mirrors identical, both
  `parts.json` copies and `parts.csv` agree, no microphone in the parts
  list, credits present. Any FAIL stops the order until fixed.

- Run `get_module_checklist` (MCP) and `get_parts`: every one of the
  35 recommended part lines must be accounted for, and the two lines
  still pending a supplier quote (hip bearings, battery pack) must be
  resolved before money is spent. No prices are published in this
  repo; get dated quotes from the linked suppliers.
- Confirm the six open decisions in [decisions.md](decisions.md) are
  still the build you intend. Actuator, power and tolerance choices
  are recommendations, not a tested build.

## Gate 1 — parts on the bench

- Sort parts by module (head, torso, arms, legs, structure, power,
  compute, optional outfit). Inspect each part for shipping damage
  before counting it as received.
- Label every actuator with its joint name from
  [joints.md](joints.md) before fitting it. Arms and legs are
  left/right mirror pairs — a part that fits one side is not
  automatically correct for the other. One label, one joint.
- Weigh each module as it is completed and record it against the
  mass budget in [parts.md](parts.md). The ~32 kg total is an
  estimate with an unallocated remainder, not a measured sum.

## Gate 2 — power, with no motion

- Battery work is the highest-risk step: the recommended pack is
  48 V. Verify polarity, fuse, BMS behaviour and charger voltage
  with a meter before connecting compute or actuators. No motion
  commands in this gate.
- Power each bus separately (CAN actuators, TTL servos, compute,
  cameras, IMU, encoders) and confirm every device answers at its
  expected ID/address against the proposed map in
  [wiring.md](wiring.md) (`/api/actuator-map.json`). Record the locked
  ID map; CAN bitrate is still TBD until this gate locks it.

## Gate 3 — one joint at a time

- Robot supported so it cannot fall, one joint enabled at a time,
  starting in DAMP. Command small movements well inside the limits
  in [joints.md](joints.md) — most limits are placeholders, not
  validated on hardware, so treat the first sweep of each joint as
  a measurement, not a confirmation. Record zero offset, sign check
  and measured stops per [calibration.md](calibration.md); a joint
  without all three log rows is not calibrated.
- Stop conditions for every gate from here on: unexpected noise,
  heat, current draw, encoder disagreement, or movement in the
  wrong direction. Any stop returns the robot to DAMP and the
  cause is written down before retrying.
- Verify the dead-man behaviour on hardware the same way the sim
  behaves: motion stops shortly after commands stop arriving
  (2 s in the sim). Do not proceed to standing until this passes.

## Gate 4 — standing, then slow walking

- Preflight before every motion session, mirroring the sim's
  `preflight` verb: mode, faults, hottest joint, battery, guard
  thresholds. In the sim these are proxies; on hardware they must
  be real sensor readings before they are trusted.
- Stand with support, then unsupported stand, then weight shifts,
  then slow steps. The recommended actuators suit slow walking and
  posing, not running — run mode stays a simulation feature.
- Log every session: date, firmware/config, what moved, what
  stopped it. A gate is passed only when its log entry exists.

## Sim checks that run today

- `npm run build` in the repo root, and `npm test` in `mcp/`
  (client + live bridge suites). These prove the simulator and the
  MCP tools, not any hardware.

Cross-links: [module-verification.md](module-verification.md), [safety-bringup.md](safety-bringup.md). Validators: `python3 scripts/validate_repo.py` and `python3 tools/validate_api.py`. Stop conditions and the dead-man rule in [safety.md](safety.md) / [safety-bringup.md](safety-bringup.md) apply at every gate.
