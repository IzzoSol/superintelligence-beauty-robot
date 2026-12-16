# Hardware SDK (PROPOSAL, not live)

Today: MCP + Drive are **SIM only** (see [programming.md](programming.md) —
preflight, guard, damp/stand/balance/set_velocity/set_joints, dead-man).
This page is the hardware equivalent to build, mirroring the same verbs in
our own code. Runnable SIM examples of those verbs today:
[sdk-examples.md](sdk-examples.md). Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/)
SDK (verbs, preflight, safety arbiter, telemetry) — no Asimov code or specs
copied; their software licence is GPL-2.0, this repo is Apache-2.0.

## Proposed surface
- Verbs: `stand / balance / damp / set_velocity / set_joints / trajectory /
  get_state` (per-joint pos/vel/current/temp), same names as the sim MCP tools
  so agent code does not change when the backend swaps sim bridge → hardware.
- `preflight(action)`: actuator IDs present vs the assembly ID map, hottest
  joint, battery, faults/alerts, state age; sends no motion. Guard thresholds
  user-owned, off by default, same semantics as the sim guard.
- Safety arbiter: MCP, Drive and gamepad all route through one layer;
  hardware E-stop cuts actuator power (contactor), software stop is separate.
  Gantry + dead-man for first stand/walk (see [assembly.md](assembly.md)).
- Telemetry 10 Hz state stream; recording/replay of joint state for gait
  tuning. Locomotion policy trained sim2real (URDF/MJCF from our CAD) per
  [locomotion-training.md](locomotion-training.md) —
  none of this exists yet; do not claim hardware motion until it is measured.

## Gaps before this is real
CAD + URDF/MJCF, CAN bitrate/ID freeze, balance/gait controller, XL330 bus
adapter choice, battery/BMS current budget. Each is tracked as TBD in
`/api/decisions.json`.

Super Intelligence Beauty (SI-01) was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
