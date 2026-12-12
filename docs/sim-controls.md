# Sim controls and stick

Everything that drives SI-01 in the Drive app. The sim is kinematic: procedural gait with two-bone leg IK, no balance controller. Only the ball is a rigid body (Rapier); kinematic colliders on the feet and shins follow the animated legs. Nothing here controls hardware.

## Modes

| Mode | What it means |
|---|---|
| STAND | Standing, ready. Drive commands switch to MOVE. |
| MOVE | Moving / balancing in place (simulated). |
| DAMP | Motors damped. Drive commands are refused until `stand`. The joint sliders are disabled in DAMP. |

## Control bar

| Control | What it does |
|---|---|
| ▶ Start | Starts / plays: walks with the current speed and turn settings. If a timeline with 2+ keyframes exists and speed and turn are 0, plays the timeline instead. |
| ❚❚ Pause | Velocity to 0, speed/turn settings kept. |
| ■ Stop | Velocity to 0, queued actions cleared. |
| ↺ Reset | Standing pose at the start position, ball reset, speed back to 0.30 m/s. |
| Speed slider | Forward speed, 0 to the active cap (0.4 m/s walking, 1.6 m/s in run mode). |
| Turn slider | Turn rate, −0.8 to +0.8 rad/s. Double-click to zero it. |
| Wave / Kick | Pose wave; 1.8 s keyframed kick. |
| Run toggle | Run mode on/off. On: cap 1.6 m/s + running gait. Off: cap eases back to 0.4 m/s, walk gait blends back. |
| bridge: … | Shows when the page is connected to the local MCP bridge (`?bridge=1`): `connecting` / `connected` / `disconnected`. |

On narrow screens the bar collapses to a `⌄ Controls` toggle.

## Run mode

Run is an addition, not a replacement. Turning it on raises the forward cap to 1.6 m/s and blends in the running gait over ~0.25 s: foot lift 7 → 12 cm, cadence 1.0–1.45 → 1.9–2.45 Hz, arm swing ±26° → ±48°, elbows bent at 56°, 10° forward lean, 2.5 cm flight bounce (airborne twice per cycle). Turning it off eases the speed back under the walk cap and blends the walk gait back. Velocity eases at the normal 1.2 m/s², so toggling run mid-stride never snaps. The 2 s dead-man stop and the velocity clamps still apply. Console: `runmode on|off`, `run <m>` (walks a distance at the run cap, requires run mode on). MCP: `sim_set_run`.

## D-pad and virtual stick

- **D-pad** (bottom-left, overlaid on the viewport): hold ▲ forward, ▼ back, ◀ ▶ turn. Release stops.
- **Virtual stick** (mobile, overlaid bottom-right in the thumb zone): drag from center. `y` up = forward, `y` down = back; `x` right = turn right, `x` left = turn left. Deflection is proportional; release springs back to center and velocity goes to 0. The Kick button sits next to it in the strip below the viewport.
- **Mapping** (one function, `setStick(x, y)`, shared by the stick, the MCP `sim_stick` tool and the bridge `stick` command):

| Input | Maps to |
|---|---|
| `y` (up = +, down = −) | `vx = y · active cap` m/s (forward/back) — active cap is 0.4 m/s walking, 1.6 m/s in run mode |
| `x` (right = +, left = −) | `vyaw = −x · 0.8` rad/s (stick right turns right) |

## Keyboard

| Key | Action |
|---|---|
| W / ↑, S / ↓ | Drive forward / back (held) |
| A / ←, D / → | Turn left / right (held) |
| K | Kick |
| R | Reset ball |
| Space | Stop |

## Joint panel

32 DOF in groups (hips, knees, ankles, waist, shoulders, elbows, wrists, fingers, neck). Sliders move joints directly; limits other than the ankle are placeholders (the sheet only specifies ankle limits). Click the robot to select a joint group. On mobile the panel is a collapsed accordion — tap its heading to open it.

## Pose presets and timeline

Pose presets: stand, wave, sit, bow (buttons + `pose <name>`). The timeline records keyframes from the sliders (`+ keyframe`), plays them back (`Play`, loop on/off), exports/imports JSON. `key [t]` in the console jumps the timeline.

## Command console

Type `help` for the full list. Commands: `pose <stand|wave|sit|bow>`, `joint <name> <deg>`, `joints`, `walk [forward|back] <m>`, `run <m>` (run mode on), `turn <left|right> <deg>`, `kick [left|right]`, `stop`, `stand`, `balance`, `damp`, `runmode on|off`, `wait <s>`, `key [t]`, `play`, `pause`, `loop on|off`, `timeline clear`, `reset [ball|all]`, `state`. Commands can be chained with `;` — e.g. `walk forward 1; turn left 90; kick`.

## Bridge and dead-man

Open Drive with `?bridge=1` and the page connects as a WebSocket client to the MCP server on `ws://localhost:8765`. The bridge accepts: `start | pause | stop | reset | status | get_state | set_velocity | set_mode | set_joints | set_pose | play_sequence | kick | reset_ball | stick | action`.

**Dead-man:** 2 s after the last motion command from the bridge, velocity goes to 0. Repeat `set_velocity` / `sim_stick` to keep moving, or pass `duration_ms` (max 10000) to stop after that time. Status queries do not refresh the timer. If no drive page is connected, every sim tool returns a clear error.

**Clamps:** `vx` 0..1.6 m/s absolute (the page further caps it to 0.4 m/s unless run mode is on), `vyaw` ±0.8 rad/s, stick `x`/`y` ±1. `set_joints` is the exception: an angle outside its joint limits rejects the whole call instead of clamping.

## Status bar

Shows the sim mode, current action (`idle`, `driving`, `running`, `kick …`, queued action, `timeline`), base position (x / z / heading) and velocity. The footer states it plainly: simulation only, no hardware connected.
