# Sim controls and stick

Everything that drives SI-01 in the Drive app. The sim is kinematic: procedural gait with two-bone leg IK, no balance controller. Only the ball is a rigid body (Rapier); kinematic colliders on the feet and shins follow the animated legs. Nothing here controls hardware.

## Modes

| Mode | What it means |
|---|---|
| STAND | Standing, ready. Drive commands switch to MOVE. |
| MOVE | Moving / balancing in place (simulated). |
| DAMP | Motors damped. Drive commands are refused until `stand`. The joint sliders are disabled in DAMP, and entering DAMP eases the robot into a slumped pose (neck −25°, waist +12°, shoulders +6°, elbows +12°, knees +4° over 1.2 s). |

## Header toggles, record, hide

The Drive header holds Stand / Balance / Damp plus Follow cam (the orbit camera follows the robot — on by default), COM marker (orange ring under the pelvis — on by default), a Light/Dark theme toggle (dark by default; `?theme=dark|light` wins for one load, a saved choice persists in `localStorage`), and About.

Two round buttons sit over the canvas: **record** and **hide**. Record taps MediaRecorder on the canvas at 30 fps — tap to start, tap again to stop; the clip is shared where the browser supports it, otherwise downloaded as `si01-YYYYMMDD-HHMM.mp4` / `.webm`. Hide (`⛶ Hide` / `▣ Show`) hides every panel so the robot fills the screen; the button itself stays visible to bring the panels back, and the choice persists in `localStorage` (`si01-hide-controls`). In hide mode the control bar and D-pad are hidden too; on a phone (≤768 px) the stick, Kick button, a Start/Pause button and one short status line stay overlaid on the full-screen robot (on wider screens the stick hides as well). On a phone the controls start hidden unless a saved choice says otherwise.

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

Run is an addition, not a replacement. Turning it on raises the forward cap to 1.6 m/s and blends in the running gait over ~0.25 s: foot lift 7 → 12 cm, cadence 1.0–1.45 → 1.9–2.45 Hz, arm swing ±26° → ±48°, elbows bent at 56°, 10° forward lean, 3 cm flight bounce (airborne twice per cycle). Turning it off eases the speed back under the walk cap and blends the walk gait back. Velocity eases at the normal 1.2 m/s², so toggling run mid-stride never snaps. The 2 s dead-man stop and the velocity clamps still apply. Console: `runmode on|off`, `run <m>` (walks a distance at the run cap, requires run mode on). MCP: `sim_set_run`.

## D-pad and virtual stick

- **D-pad** (bottom-left, overlaid on the viewport): hold ▲ forward, ▼ back, ◀ ▶ turn. Release stops.
- **Virtual stick** (mobile, overlaid bottom-right in the thumb zone): drag from center. `y` up = forward, `y` down = back; `x` right = turn right, `x` left = turn left. Deflection is proportional; release springs back to center and velocity goes to 0. The Kick button sits in the strip below the viewport, and as a bottom-left button in phone hide mode. The stick is a 124 px circle (116 px in the mobile one-column layout) with 52 px of knob travel.
- **Notched phones**: Drive uses `viewport-fit=cover` and every edge-anchored control (header/status rows, D-pad, tools, sim bar, view-tools, mode buttons, stick, Kick, phone HUD) offsets by the matching `env(safe-area-inset-*)`, so nothing sits under the notch or home indicator; the authored gap is kept on devices without insets.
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

32 DOF in groups (neck, waist, shoulders, elbows, wrists, hips, knees, ankles). Sliders move joints directly; limits other than the ankle are placeholders (the sheet only specifies ankle limits) and each slider is tagged "placeholder limits" where that applies. Click the robot to select a joint group (an orange marker appears on it). On mobile the panel is a collapsed accordion — tap its heading to open it. The fingers are visual parts, not driven DOFs — 14 chrome segments per hand in the model, no finger sliders.

## Pose presets and timeline

Pose presets: stand, wave, sit, bow (buttons + `pose <name>`). The timeline records keyframes from the sliders (`+ keyframe`), plays them back (`Play`, loop on/off), exports/imports JSON (format `si01-drive-timeline`, version 1). Import validates the whole file before replacing the current timeline: wrong format/version, a negative or non-finite keyframe time, an unknown joint name, or a non-finite joint/root value rejects the import and keeps the existing keyframes; joint angles are clamped to their limits. `key [t]` in the console adds a keyframe at `t` seconds (default: 1 s after the last keyframe).

## Command console

Type `help` for the full list. Commands: `pose <stand|wave|sit|bow>`, `joint <name> <deg>`, `joints`, `walk [forward|back] <m>`, `run <m>` (run mode on), `turn <left|right> <deg>`, `kick [left|right]`, `expression <neutral|singing|smirk|shout>`, `stop`, `stand`, `balance`, `damp`, `runmode on|off`, `wait <s>`, `key [t]`, `play`, `pause`, `loop on|off`, `timeline clear`, `reset [ball|all]`, `state`. Commands can be chained with `;` — e.g. `walk forward 1; turn left 90; kick`. Walk and run distances are limited to 20 m per command, turn to 720° and `wait` to 60 s — an over-limit command is refused, not queued. The pelvis root offset is clamped to y −0.6..0.2 m / z ±0.6 m (including imported timeline keyframes), so no command can teleport her. Joint names resolve flexibly (`knee_l`, `L_Knee`, `hip_pitch_r`, `left_elbow`, `neck_yaw`); a bare group name picks its primary DOF. Enter runs the command; ↑ / ↓ walk the command history. Keys are ignored while typing in an input, and held drive keys clear when the window loses focus.

## Bridge and dead-man

Open Drive with `?bridge=1` and the page connects as a WebSocket client to the MCP server on `ws://localhost:8765` (if the server was started with `SI01_BRIDGE_PORT=<n>`, open Drive with `?bridge=1&bridge_port=<n>` so both sides use the same port). The bridge accepts: `start | pause | stop | reset | status | get_state | set_velocity | set_mode | set_joints | set_pose | play_sequence | kick | reset_ball | stick | action | preflight | set_guard`.

**Dead-man:** 2 s after the last bridge command from the bridge (any command other than `status` / `get_state` / `preflight`, which send no motion), velocity goes to 0. Repeat `set_velocity` / `sim_stick` to keep moving, or pass `duration_ms` (max 10000) to stop after that time. Status queries do not refresh the timer. If no drive page is connected, every sim tool returns a clear error. A timed velocity through the programmatic API (`window.si01.setVelocity`) also ends on its own `holdUntil` timer (default 0.5 s, max 10 s).

**Clamps:** MCP clamps `vx` to 0..1.6 m/s (negative becomes 0; the page further caps it to 0.4 m/s unless run mode is on), `vyaw` ±0.8 rad/s, stick `x`/`y` ±1. The bridge itself rejects a negative `vx` — drive backwards with the stick, D-pad or keyboard instead. `set_joints` is the exception: an angle outside its joint limits rejects the whole call instead of clamping.

## Programmatic API (`window.si01`)

The Drive page exposes the same verbs the bridge uses, for scripts and the browser console. Angles are in **radians** here (the console and sliders use degrees):

| Call | What it does |
|---|---|
| `si01.getState()` | mode, action, base, velocity, expression, `timestamp_ms`, armed, health, guard, joints (pos/target/min/max in radians), units, `simulation: true`, timeline |
| `si01.preflight(action = 'any', guardOverride?)` | check before motion, sends nothing: ready/reasons/warnings, mode, armed, sim health, guard verdict; action is `stand\|balance\|damp\|set_velocity\|set_joints\|set_pose\|kick\|play_sequence\|any` |
| `si01.setGuard({enabled, maxJointTempC, minBatteryPct, stopOnFault})` | your own safety rule, off by default; while on, motion verbs refuse and velocity zeroes on a trip |
| `si01.setMode('damp' \| 'stand' \| 'balance')` | set the sim mode |
| `si01.setVelocity(vx, vy, vyaw, duration = 0.5)` | hold a velocity for `duration` s (max 10); `vx` clamped to the active cap, `vy` ignored; non-finite numbers are rejected (here and in `setJoints` duration, joint/root/drive/walk/turn/wait inputs) instead of poisoning the pose or velocity |
| `si01.setJoints({name: rad}, duration = 0.8)` | validated against limits — rejects, never clamps (duration clamped 0.1–10 s) |
| `si01.setPose(name)` | stand, wave, sit, bow |
| `si01.playSequence(script)` | console script, e.g. `"walk 1; turn left 90; kick"` |
| `si01.kick(side = 'right')` | 1.8 s keyframed kick |
| `si01.setExpression(name)` | neutral, singing, smirk, shout |
| `si01.resetBall()` | ball back to its start position |
| `si01.stop()` | zeroes velocity, clears queued actions |
| `si01.exec(line)` | run one console line |

## URL parameters, saved choices, capture aids

Every query parameter the pages read, and nothing else:

| Parameter | Where | What it does |
|---|---|---|
| `?bridge=1` | shell / Drive | Opens the local MCP bridge connection (see above); the shell forwards it into the Drive frame. |
| `&bridge_port=<n>` | Drive | Bridge port override, paired with `SI01_BRIDGE_PORT=<n>` on the server. |
| `?theme=dark\|light` | Drive | Theme for one load only; not saved. |
| `?capture=1` | Drive | Deterministic capture: the render loop stops advancing on its own and each frame is stepped explicitly (screenshot/recording aid, no UI). |
| `?expression=<name>` | Drive | Applies one face expression at build time for rendering: `neutral\|singing\|smirk\|shout` (screenshot aid; the console `expression` command is the live route). |

Saved choices (`localStorage` keys, all of them): `si01-drive-theme`
(light/dark), `si01-hide-controls` (Drive panels hidden),
`si01-td-hide` (teardown panels hidden by the shell overlay).
Clearing site data resets all three to their defaults.

Capture/debug hooks on `window` (Drive page, for scripts):
`__si01Frame(dt)` steps one frame with an explicit `dt` (the
`?capture=1` route), `__si01Cam(position, target)` moves the camera,
and `__si01Debug()` returns the right-foot and ball positions.
A non-finite or non-positive `dt` is ignored by both the sim and the
ball physics, and the gait/IK helpers fail closed on non-finite
inputs, so one bad frame step cannot freeze or NaN-poison the scene.
On the home page, `__intro` is the cinematic-intro handle
(`time()`, `skip()`, `seek(t)`, `setActive(on)`) for scripts.
Shell hash routes are `#/drive`, `#/teardown` and `#/api`; no hash
is the home/intro page.

## Status bar

Shows the sim mode, current action (`idle`, `driving`, `running`, `kick …`, queued action, `timeline`), base position (x / z / heading) and velocity. The footer states it plainly: simulation only, no hardware connected.

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
