# Programming Super Intelligence Beauty (SI-01)

**Label: SIM.** Everything on this page drives the browser simulation. No
hardware is connected, and nothing here claims a physical robot exists yet —
the build is open (see [decisions.md](decisions.md)).

Super Intelligence Beauty (SI-01) is the character created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)). This repo is a fan build project:
a drive simulation, a teardown/build guide, and an open MCP/API surface so
any agent or builder can program her movement.

The preflight/guard/mode-verb patterns below follow the shape of the public
[Asimov documentation](https://docs.asimov.inc/) (check before motion,
user-owned guard thresholds, damp/stand/balance verbs, held velocity that
zeroes itself, joint targets rejected outside limits, module checklists).
That is a pattern reference only: no Asimov specifications, dimensions or
part numbers are used for SI-01, and no endorsement is claimed.

## The verbs

| Verb | Meaning |
|---|---|
| `damp` | Joints released, velocity zeroed. Drive commands are refused until `stand`. Always allowed — it is the safe stop. |
| `stand` | Hold the standing pose. The way out of `damp`. Always allowed. |
| `balance` | Balance in place: MOVE mode with zero commanded velocity. |
| `set_velocity` | Held velocity (`vx` forward, `vyaw` turn). Resend to keep moving; the 2 s dead-man zeroes it, or pass `duration_ms`. `vx` caps at 0.4 m/s walking, 1.6 m/s in run mode. |
| `set_joints` | Joint name → radians. Every angle is checked against its limits; one angle outside rejects the whole call — never silently clamped. |
| `set_pose` / `play_sequence` / `kick` | Pose presets, console scripts (`walk forward 1; turn left 90; kick`), and the keyframed kick. |
| `preflight` | Check before motion, send nothing (below). |
| `set_guard` | Your own safety rule, off by default (below). |

## Preflight: check before you move her

`preflight(action)` reports mode, armed-equivalent (anything but DAMP),
simulated health (faults, alerts, hottest-joint temperature and battery —
**simulation proxies, not sensor readings**), the guard verdict, and
`ready` plus `reasons`. It sends no motion and does not reset the dead-man.
Without a live drive page it refuses (`ready: false`) instead of guessing.

## Guard: your rule, off by default

The guard does nothing until you enable it. While enabled, every motion
verb is refused and velocity is zeroed when a fault is present
(`stop_on_fault`), the hottest-joint sim temperature exceeds
`max_joint_temp_c`, or the sim battery falls below `min_battery_pct`:
`set_velocity`, `set_joints`, `set_pose`, `play_sequence`, `kick` and
`balance`, plus the bridge-only motion paths (`start`, `stick`, `action`)
that reach the controls without going through those verbs. A sequence or
console script is refused if any part of it moves her; a script made only
of no-motion parts (`damp`, `stand`, `stop`, `help`, `state`, `wait`,
`expression`, `joints`, `reset`, `pause`, `key`, `pose stand`,
`runmode off`, `loop off`, `timeline clear`) stays available. `damp`,
`stand` (including `set_pose` stand), `stop`, `reset`, `reset_ball` and
face expressions always stay available, so a tripped guard never traps her.

Defaults: `enabled: false`, `max_joint_temp_c: null`,
`min_battery_pct: null`, `stop_on_fault: true`. Accepted ranges:
`max_joint_temp_c` -50..300, `min_battery_pct` 0..100 (`null` clears a
threshold); anything outside is rejected, never clamped.

In the sim the health values are proxies with hard bounds: the
hottest-joint temperature runs 25 °C idle to 60 °C at full gait and
speed, the battery is fixed at 100%, and faults/alerts are always
empty. So in the sim only a temperature limit under 60 °C can ever
trip the guard — the battery and fault thresholds are for a future
hardware bridge filling the same fields with real readings. The
examples below use 50 °C for that reason; a 60 °C limit would never
trip in the sim.

## Example programs (copy, paste, adapt)

### 1. Browser console — `window.si01` on the Drive page

Open the [Drive page](https://izzosol.github.io/superintelligence-beauty-robot/drive/),
then in the browser console:

```js
const si = window.si01
si.preflight('set_velocity')          // { ready, armed, health, guard, reasons, sent_motion: false }
si.setMode('stand')
si.setVelocity(0.3, 0, 0, 2)          // vx m/s, vy (ignored), vyaw rad/s, hold seconds, then zero
si.setJoints({ L_Hip_Pitch: 0.3, R_Hip_Pitch: -0.3 }, 0.8)  // radians; rejects outside limits
si.setGuard({ enabled: true, maxJointTempC: 50, minBatteryPct: 20, stopOnFault: true })
si.setMode('balance')                 // zero-velocity MOVE
si.setMode('damp')                    // safe stop
```

### 2. MCP — any MCP client, Drive page open with `?bridge=1`

```json
{ "name": "preflight", "arguments": { "action": "set_velocity" } }
{ "name": "set_mode", "arguments": { "mode": "stand" } }
{ "name": "set_velocity", "arguments": { "vx": 0.3, "vyaw": 0, "duration_ms": 2000 } }
{ "name": "set_guard", "arguments": { "enabled": true, "max_joint_temp_c": 50, "min_battery_pct": 20 } }
{ "name": "set_joints", "arguments": { "joints": { "L_Hip_Pitch": 0.3 } } }
{ "name": "set_mode", "arguments": { "mode": "damp" } }
```

A held velocity stops itself: resend `set_velocity` to keep moving, or let
the 2 s dead-man (or your `duration_ms`) bring her to zero. The Drive status
line shows mode, armed/damped, guard on/off, the dead-man countdown and
that state is live; `get_state` carries the same fields plus `health`,
`guard`, `dead_man` and `timestamp_ms`.

### 3. Sequence script — choreography in one call

```json
{ "name": "play_sequence", "arguments": { "script": "stand; walk forward 1; turn left 90; pose wave; kick; balance" } }
```

### 4. Build checklist — what to account for, per module

```json
{ "name": "get_module_checklist", "arguments": {} }
```

Returns per-module accounted counts computed from `parts.json` (head, torso,
arms, legs, structure, power, compute, optional). Arms and legs are
left/right mirror pairs: label each joint/actuator ID (names from
`get_joints`) before assembly, and do not swap sides.

## Credits

- Character: Super Intelligence Beauty (SI-01), created by Tetsuo — [@tetsuoai](https://x.com/tetsuoai).
- AgenC — [@a_g_e_n_c](https://x.com/a_g_e_n_c).
- Pattern reference: [Asimov documentation](https://docs.asimov.inc/) — preflight, guard, mode verbs and module-checklist shape only; no specifications copied, no endorsement claimed.

No microphone is part of the model or the build — mic is out.
