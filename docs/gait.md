# Gait, kick and velocity limits

The drive view is a **kinematic simulation**: procedural animation with leg IK, no balance controller. Only the ball is a rigid body (Rapier); kinematic colliders on the feet and shins follow the animated legs.

## Velocity caps
| Quantity | Cap |
|---|---|
| Forward speed `vx` (walk) | 0.4 m/s (forward and back) |
| Forward speed `vx` (run mode) | 1.6 m/s — only while run mode is on (Run button, `runmode on`, `sim_set_run`); the page caps `vx` to 0.4 m/s otherwise |
| Turn rate `vyaw` | 0.8 rad/s |
| Sideways `vy` | not supported by the gait (ignored) |
| Acceleration | 1.2 m/s², turn 3 rad/s² |

## Run mode
Run is an addition, not a replacement: walk, stand and balance keep working exactly as before. Turning run on raises the forward cap to 1.6 m/s and blends in the running gait over ~0.25 s (`runW` ramps at 4/s); turning it off eases the speed back under the walk cap and blends the walk gait back. Velocity eases at the normal 1.2 m/s², so toggling run mid-stride never snaps, and the 2 s dead-man stop still applies.

| Parameter | Walk | Run |
|---|---|---|
| Cadence (per leg cycle) | 1.0 Hz at rest → 1.45 Hz at 0.4 m/s | 1.9 Hz → 2.45 Hz at 1.6 m/s |
| Step length at max speed | 0.138 m | 0.327 m |
| Foot lift | 7 cm | 12 cm |
| Pelvis crouch / bounce | 2 cm crouch, ±1 cm bob | 6 cm crouch, 3 cm flight bounce (airborne twice per cycle) |
| Arm swing | ±26° shoulder pitch, elbow 14° | ±48° shoulder pitch, elbows bent at 56° — arms pump |
| Torso | 5° waist yaw counter-rotation | + 10° forward lean |

The console command `run <m>` walks a distance at the run cap (requires run mode on). The Drive control bar has a Run toggle; the speed slider's max follows the active cap. MCP: `sim_set_run` + `sim_set_velocity` / `set_velocity` (clamped to 1.6 m/s absolute, page caps to the active mode cap).

## Gait parameters
| Parameter | Value |
|---|---|
| Cadence (per leg cycle) | 1.0 Hz at rest, rising to 1.45 Hz at 0.4 m/s |
| Stride | `vx / (2 · cadence(vx))` per foot, stance 50 % of the cycle |
| Foot lift | 7 cm (sine arc), toe-clearance dorsiflexion up to 8° |
| Pelvis sway (weight shift) | 3.6 cm over the stance foot |
| Pelvis crouch / bob | 2 cm crouch, ±1 cm bob (lowest at double support) |
| Arm counter-swing | ±26° shoulder pitch, elbow 14° plus swing |
| Torso counter-rotation | 5° waist yaw, head stabilised |
| Leg IK | two-bone, thigh 0.355 m, shin 0.307 m, ankle height 0.178 m |

## Kick
1.8 s: weight shift onto the plant leg (5.5 cm sway) → lift → wind-up (hip −20°, knee 95°) → constant-speed strike to hip 24°, knee 12° → follow-through (hip 62°, knee 6°) → recover. Arms spread and counter-swing for balance. The kick waits until any walk has settled (speed and gait weight near zero) before starting.

## Dead-man auto-stop
Velocity commands that arrive through the local bridge (`?bridge=1`, used by the MCP server) stop automatically **2 s after the last bridge command** (any command other than `status` / `get_state` / `preflight`, which send no motion). Send `set_velocity` repeatedly to keep moving, or `stop` to halt at once.

## Values in gait.json
Machine-readable: [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json). All values come from the drive simulation code.

| Field | Value |
|---|---|
| `cadence.formula` | `1.0 + 0.45 · min(1, |vx| / 0.4)` Hz |
| `cadence.at_rest_hz` / `at_max_speed_hz` | 1.0 / 1.45 |
| `stride.step_length_formula` | `vx / (2 · cadence(vx))` |
| `stride.step_length_at_max_speed_m` | 0.138 |
| `phase_timing.stance_fraction` / `swing_fraction` | 0.5 / 0.5 (no double support) |
| `phase_timing.cycle_period_at_max_speed_s` | 0.69 |
| `foot.lift_height_m` | 0.07 |
| `foot.toe_clearance_dorsiflexion_max_deg` | 8 |
| `pelvis.lateral_sway_m` | 0.036 |
| `pelvis.crouch_m` / `bob_amplitude_m` | 0.02 / 0.01 |
| `upper_body.shoulder_pitch_counter_swing_deg` | 26 |
| `leg_ik.thigh_length_m` / `shin_length_m` / `ankle_height_m` | 0.355 / 0.307 / 0.178 |
| `velocity_limits.vx_max_m_s` / `vyaw_max_rad_s` | 0.4 / 0.8 |
| `velocity_limits.run_vx_max_m_s` | 1.6 (run mode only) |
| `cadence.run_formula` / `run_at_max_speed_hz` | `1.9 + 0.55 · min(1, \|vx\| / 1.6)` / 2.45 |
| `stride.run_step_length_at_max_speed_m` | 0.327 |
| `foot.run_lift_height_m` | 0.12 |
| `pelvis.run_crouch_m` / `run_bounce_amplitude_m` | 0.06 / 0.03 |
| `upper_body.run_shoulder_pitch_counter_swing_deg` / `run_elbow_base_deg` / `run_waist_pitch_lean_deg` | 48 / 56 / 10 |
| `velocity_limits.linear_accel_m_s2` / `yaw_accel_rad_s2` | 1.2 / 3 |
| `kick.duration_s` | 1.8 |
| `bridge_dead_man_s` | 2 |

## Stick and velocity mapping
The mobile virtual stick, the MCP `sim_stick` tool and the bridge `stick` command all go through one function, `setStick(x, y)`, with `x` and `y` in [-1, 1]:

| Input | Maps to |
|---|---|
| `y` (up = +, down = −) | `vx = y · active cap` m/s (forward/back) — active cap is 0.4 m/s walking, 1.6 m/s in run mode |
| `x` (right = +, left = −) | `vyaw = −x · 0.8` rad/s (stick right turns right) |

Deflection is proportional, clamped to the gait limits. `sim_set_velocity` / `set_velocity` take `vx` (0..1.6 m/s — the page caps it to 0.4 m/s unless run mode is on) and `vyaw` (±0.8 rad/s) directly and clamp them. On release the stick springs back to center and velocity goes to 0.

## Operating environment / surface

Operating environment / surface reference (PROPOSAL): she is estimated at about 32 kg (about 35 kg with the outfit) and the fall radius is her height in every direction, but no surface states where she may stand or walk, so a builder could take the first standing steps outdoors, on wet, loose, sloped or uneven ground, across thresholds or cables, or up stairs — none of which the gait, foot or balance design is proven for — or in front of spectators who can wander into the fall radius. Until a recorded operating envelope exists, powered standing and walking stay indoors on a dry, level, hard, clear floor, with no stairs, steps, slopes, thresholds, loose rugs or trailing cables in the path, and nobody — builder, visitor, child or pet — inside the fall radius. Record before Gate 4 standing tests: the permitted surface and its condition, maximum slope and step/threshold height (both zero until proven otherwise), indoor/outdoor and wet-weather permission, how the exclusion area is marked and kept clear, and what stops the session when someone enters it. Prove the envelope in order — supported standing, unsupported standing, then slow walking on the recorded surface — and widen it only one recorded change at a time with the result in the build log; a surface she has not passed on is not permitted because it looks similar. Permitted surface, slope/step limits, outdoor/wet permission and exclusion marking TBD, none invented.

## Powered-test staffing / lone working

Powered-test staffing / lone-working reference (PROPOSAL): she is estimated at about 32 kg (about 35 kg with the outfit) and the fall radius is her height in every direction, and bench rule 1 gives one person the E-stop and nothing else, but no surface states a minimum crew, so a builder could run first standing or walking tests alone — operating the controls, owning the E-stop and watching the fall radius at once, with nobody free to cut power, keep visitors, children or pets out, or call for help if she falls on them. Until a recorded staffing rule exists, powered standing and walking tests need at least two people present: an operator on the controls and a separate E-stop owner who does nothing else, both outside the fall radius, both briefed on the E-stop, the stop conditions and how to call emergency services, with loose clothing, jewellery and hair secured clear of joint gaps before power. The session stops — controlled stop or E-stop, never a pause with drive enabled — if either person leaves, is distracted, or has to enter the fall radius, and it restarts only deliberately with both roles filled again. Record before Gate 4 standing tests: minimum crew per gate, who may fill each role, the briefing each role receives, and the lone-working ban for powered standing and walking; prove by tabletop walkthrough before Gate 4 that both roles know their stop actions, with names, roles and result in the build log. Minimum crew, role qualifications, briefing content and lone-working exceptions TBD, none invented.

## Incident / near-miss stop-and-review

Incident / near-miss stop-and-review reference (PROPOSAL): she is estimated at about 32 kg (about 35 kg with the outfit) and the fall radius is her height in every direction, and bench rule 4 already says E-stop, disconnect the battery and write down what happened for smoke, smell, swelling, unexpected motion or a rail outside its labelled range, but no surface states what counts as an incident or a near miss, who may authorise a restart, or what must change before the next powered test, so a fall, a contact or pinch, a dropped robot, an E-stop press, or a person or pet entering the fall radius could be shrugged off and the same session resumed with the cause unknown and the same failure repeated. Until a recorded incident rule exists, any injury, contact or pinch, fall or drop, unexpected motion, smoke, smell or swelling, E-stop use, guard or watchdog trip, support or catch taking her load, or near miss — including a person or pet inside the fall radius while she is powered and unsupported — stops the session: controlled stop or E-stop, actuator power off, make the area safe, first aid and emergency services first if anyone is hurt, and preserve the session log, firmware/config, fault state and photos before resetting or repairing anything except to make it safe. There is no restart in the same session until the cause, any injury or damage, and the corrective action are recorded and a named reviewer authorises the restart gate; a cause that is not understood means no restart, not a retry to see if it happens again. Record before Gate 4 standing tests: incident and near-miss definitions, severity and stop classes, who reviews and who may authorise restart, the log fields (date and time, people and roles, gate, firmware/config, surface, what moved, injuries and damage, logs preserved), corrective action and the retest gate each class returns to, and log retention. Prove by tabletop walkthrough before Gate 4 with one worked fall and one worked near miss, with names, roles and result in the build log. Incident definitions, severity classes, reviewer and restart authority and log retention TBD, none invented.
- Camera privacy / recording: Camera privacy / recording reference (PROPOSAL): 2 × OV2735 USB cameras sit behind her eyes and there is no microphone, but no surface states when the cameras may capture, whether frames are stored or streamed, who can see them, or how long they are kept, so a builder could record or stream people in the room — including visitors who never agreed — with no visible sign it is happening. Until a recorded camera rule exists, the cameras stay off by default and capture only when an operator deliberately enables them for a stated purpose; any recording or streaming needs a visible indicator a person in front of her can see, notice to everyone in view and their agreement before capture starts, and no audio ever (mic out). Frames stay on the robot unless a recorded transfer rule names the destination; access is limited to named people, footage is kept only for a recorded retention period and then deleted, and a person recorded can ask for their footage to be deleted. Record before Gate 4 standing tests: permitted purposes, indicator method, notice and agreement method, storage location, transfer destinations, who may access, retention period and deletion method. Prove on the bench before Gate 4: cameras off at power-on, indicator on whenever capturing, capture stops when disabled, and a test clip is found, access-checked and deleted, with method and result in the build log. Indicator method, notice and agreement method, storage and transfer, access list and retention TBD, none invented.

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
