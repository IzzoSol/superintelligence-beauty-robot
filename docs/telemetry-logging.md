# Telemetry and session logging (PROPOSAL until hardware exists)

Super Intelligence Beauty (SI-01), character by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is #1. **Mic is out** —
no microphone in the model, parts or BOM, so a session log has no
audio channel, ever. If a log file contains audio, it is not an SI log.

Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/)
pairs its assembly/testing manuals with a robot API and a training
path, which only work if sessions are recorded in a form a builder can
replay and compare. This page is our own equivalent for SI, in our own
words, with our own joints, sensors and limits. Nothing is copied
from there.

No SI hardware has been built or powered, and no logger is
implemented yet: this is the format the first logger must write, so
bench, bring-up and (later) training data are comparable from day one.
Every rate and retention number is TBD until measured on hardware —
never borrowed from another robot.

## Why log at all

- **Safety evidence.** [safety-bringup.md](safety-bringup.md) stages,
  [testing.md](testing.md) gates and
  [maintenance-repair.md](maintenance-repair.md) quarantine decisions
  all need a record of what was commanded, what moved, and what
  faulted — written at the time, not reconstructed after.
- **Repair.** A swapped actuator (assembly IDs 1-32) is only proven
  when its post-swap bench session is in the log next to the session
  that condemned the old unit.
- **Training honesty.** [locomotion-training.md](locomotion-training.md)
  allows the actor only deployable signals. The log records exactly
  those signals, so a dataset built from logs cannot quietly contain
  simulator truth the real robot could never produce.

## Format: JSON Lines, one record per line

Machine-readable schema:
[/api/session-log-schema.json](../public/api/session-log-schema.json)
(same file in `mcp/data/`; `tools/validate_api.py` fails if the two
copies drift). A session file is UTF-8 JSON Lines (`.jsonl`), one
record per line, in this order:

1. **`header`** — exactly one, first line. Session id, start wall
   clock (ISO 8601, may be null if the clock is unset), `source`
   (`sim` or `hardware`), `simulation` boolean, firmware/software
   version strings (TBD format), the joints.json revision the
   session ran against, operator note, and which bring-up stage or
   test gate the session belongs to.
2. **`sample`** — the periodic state record (below). Sample period
   is TBD: set it from measured bus/compute load on the first build,
   record the chosen period in the header, and never change it
   mid-session without an `event` saying so.
3. **`event`** — anything that is not periodic, written when it
   happens: mode change, e-stop press/release, dead-man expiry,
   guard trip, fault raised/cleared, actuator swap, quarantine,
   operator note. Events are never sampled or coalesced; a fault
   that lasts one sample still gets its own line.
4. **`footer`** — exactly one, last line, written on clean shutdown:
   end reason (`operator_stop`, `estop`, `fault`, `power_loss` is
   impossible to write — its absence is the signal), sample/event
   counts, and the highest joint temperature seen. **A session file
   with no footer is a crashed or power-cut session**: keep it,
   label it, and treat its last seconds as the evidence that matters
   most. Never delete a footerless log to make a run look clean.

## Time

- Every record carries `t_ms`: milliseconds since session start from
  a monotonic clock. `t_ms` never goes backwards within a file; a
  record that would break that is a logger bug, not data to fix up.
- Wall-clock time appears only in the header (and optionally the
  footer). Ordering, durations and rates are always computed from
  `t_ms`, so a wrong or unset wall clock cannot corrupt a session.

## The sample record

- `mode` (`DAMP` / `STAND` / `MOVE`, matching
  [/api/state-schema.json](../public/api/state-schema.json)) and the
  commanded velocity (`vx` m/s, `vyaw` rad/s) — what was *asked for*,
  kept separate from what the joints did.
- `joints`: one entry per DOF, keyed by the exact joint names in
  [/api/joints.json](../public/api/joints.json) (32 DOF). Each entry:
  `pos_rad`, `vel_rad_s`, `cmd_rad`, and nullable `temp_c` /
  `current_a` / `fault`. **Null means not measured** — a sensor that
  does not exist or did not reply is `null`, never `0`, never the
  last value repeated. A log that invents zeros will pass a robot
  that is actually blind.
- `imu`: torso BNO085 `gyro_rad_s` (3), `accel_m_s2` (3) and
  `quat_wxyz` (4), or `null` as a whole if the IMU did not reply.
  Projected gravity is derived from the quaternion at read time, as
  in the MJCF sensor set — it is not stored as a separate truth.
- `power`: nullable `battery_pct` and `bus_v`. Until the pack and
  sensing are chosen (see
  [battery-compute-bringup.md](battery-compute-bringup.md)) these are
  `null` on hardware and labelled simulated values in SIM.
- `simulation`: boolean on every record, not just the header, so a
  single line copied out of a file can never be mistaken for
  hardware data. SIM and hardware records never share a file.

What is deliberately **not** in a sample: base linear velocity and
world pose (unmeasured on hardware — the same exclusion as the
actor observation set), foot contact/force (no such sensors in the
BOM), and audio (mic is out). If a future sensor earns a place in
the BOM, it earns a schema field in the same change, with the
validator updated — not a side file nobody checks.

## Rules that keep logs trustworthy

- **Append-only.** A session file is written once, in order, and
  never edited. Corrections go in a new `event` in a later session
  or in the repair log, referencing the session id.
- **Log before power.** The header is written before actuator power
  is enabled (see the pre-session checks in
  [maintenance-repair.md](maintenance-repair.md)); a session that
  starts logging after motion starts is missing its most important
  seconds.
- **Faults latch in the log even if they clear on the robot.** The
  `event` pair (raised, cleared) with `t_ms` on both is the record;
  the sample `fault` field is only the current state.
- **Retention is TBD**, set by measured file size at the chosen
  sample period. Until then: keep every footerless, faulted and
  quarantine session indefinitely; routine clean SIM sessions may be
  rotated. Storage location and upload are operator decisions — the
  log format carries no account, token or network requirement.
- **Privacy:** a log contains joint, IMU, power and operator-note
  data only. No audio, no images, no location. Operator notes are
  free text — write them as if another builder will read them,
  because one will.

## Status

PROPOSAL. The schema is published so the MCP/sim side and the first
hardware logger agree before either is written; no logger, replay
tool or dataset exists yet, and no session has ever been recorded.
First implementation step, when hardware bring-up starts: emit this
format from the bench stage (one actuator, Stage 1) and validate a
real file against the schema before any standing session is logged.
