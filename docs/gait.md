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
