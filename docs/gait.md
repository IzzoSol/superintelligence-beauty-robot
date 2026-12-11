# Gait, kick and velocity limits

The drive view is a **kinematic simulation**: procedural animation with leg IK, no balance controller. Only the ball is a rigid body (Rapier); kinematic colliders on the feet and shins follow the animated legs.

## Velocity caps
| Quantity | Cap |
|---|---|
| Forward speed `vx` | 0.4 m/s (forward and back) |
| Turn rate `vyaw` | 0.8 rad/s |
| Sideways `vy` | not supported by the gait (ignored) |
| Acceleration | 1.2 m/s², turn 3 rad/s² |

## Gait parameters
| Parameter | Value |
|---|---|
| Cadence (per leg cycle) | 1.0 Hz at rest, rising to 1.45 Hz at 0.4 m/s |
| Stride | `vx / (2 · cadence)` per foot, stance 50 % of the cycle |
| Foot lift | 7 cm (sine arc), toe-clearance dorsiflexion up to 8° |
| Pelvis sway (weight shift) | 3.6 cm over the stance foot |
| Pelvis crouch / bob | 2 cm crouch, ±1 cm bob (lowest at double support) |
| Arm counter-swing | ±26° shoulder pitch, elbow 14° plus swing |
| Torso counter-rotation | 5° waist yaw, head stabilised |
| Leg IK | two-bone, thigh 0.355 m, shin 0.307 m, ankle height 0.178 m |

## Kick
1.8 s: weight shift onto the plant leg (5.5 cm sway) → lift → wind-up (hip −30°, knee 95°) → constant-speed strike to hip 24°, knee 12° → follow-through → recover. Arms spread and counter-swing for balance.

## Dead-man auto-stop
Velocity commands that arrive through the local bridge (`?bridge=1`, used by the MCP server) stop automatically **2 s after the last velocity command**. Send `set_velocity` repeatedly to keep moving, or `stop` to halt at once.

## Values in gait.json
Machine-readable: [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json). All values come from the drive simulation code.

| Field | Value |
|---|---|
| `cadence.formula` | `1.0 + 0.45 · min(1, |vx| / 0.4)` Hz |
| `cadence.at_rest_hz` / `at_max_speed_hz` | 1.0 / 1.45 |
| `stride.step_length_formula` | `vx / (2 · cadence)` |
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
| `velocity_limits.linear_accel_m_s2` / `yaw_accel_rad_s2` | 1.2 / 3 |
| `kick.duration_s` | 1.8 |
| `bridge_dead_man_s` | 2 |

## Stick and velocity mapping
The mobile virtual stick, the MCP `sim_stick` tool and the bridge `stick` command all go through one function, `setStick(x, y)`, with `x` and `y` in [-1, 1]:

| Input | Maps to |
|---|---|
| `y` (up = +, down = −) | `vx = y · 0.4` m/s (forward/back) |
| `x` (right = +, left = −) | `vyaw = −x · 0.8` rad/s (stick right turns right) |

Deflection is proportional, clamped to the gait limits. `sim_set_velocity` takes `vx` (0..0.4 m/s) and `vyaw` (±0.8 rad/s) directly and clamps them. On release the stick springs back to center and velocity goes to 0.
