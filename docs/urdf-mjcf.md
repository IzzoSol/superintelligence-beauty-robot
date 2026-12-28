# URDF / MJCF (PROPOSAL / SIM)

Machine-readable kinematic models generated from our own
[`joints.json`](../public/api/joints.json) by `scripts/gen_urdf_mjcf.py` —
regenerate, never hand-edit the outputs:

- [`si01.urdf`](../public/api/si01.urdf) — 33 links, 32 revolute joints
- [`si01.xml`](../public/api/si01.xml) — MuJoCo MJCF, same tree and
  limits, plus a floating base (`freejoint` on the pelvis) and one
  position actuator per joint (`<Joint>_pos`, 32 total) so the model
  is drivable in simulation. Actuator `ctrlrange` equals the joint
  limits in radians; no `kp`/`kv`/`forcerange` is set — gains and
  force caps are TBD (simulator defaults apply), not tuned values
  and not hardware ratings. The MJCF also carries explicit gravity
  (0 0 −9.81), a PROPOSAL 2 ms timestep (not a controller rate), and
  a ground plane (`floor`, z = 0, no friction/contact parameters set
  — simulator defaults, TBD to measure) so the floating-base model
  has something to stand on instead of falling through the void. The
  geometry is reconciled with the gait doc: at the zero pose the
  ankle pitch origins sit at the 0.178 m ankle height and the foot
  boxes (0.178 m tall, centred 0.089 m below the ankle roll axis)
  put both soles exactly on the plane (validator-checked, ~0 mm).
  Resting contact is geometry only, not a standing/balance claim —
  the heeled-boot contact patch is still a plain box, TBD in CAD.
  Total height is reconciled too: pelvis root 0.96 m + waist 0.22 m +
  neck chain 0.44 m + head-box half-height 0.13 m puts the head-box
  top at exactly 1.75 m, the design-spec height (floor to cap top;
  validator-checked). The box top stands in for the cap top until a
  CAD cap shell exists, and shoulder origins sit at 1.48 m, just
  below the 1.52 m neck-yaw origin.

The validator also enforces URDF↔MJCF parity — same joint child,
origin and axis for all 32 joints, same mass, box size and inertia
for all 33 links, total mass ~32 kg in both — so a hand-edit or a
generator change that touches only one model fails the gate instead
of silently drifting. Regenerate both, never patch one.

Honesty labels: joint limits are placeholders except the ankles (CAD
sheet). Thigh 0.355 m, shin 0.307 m and ankle height 0.178 m come from
the gait doc and total height 1.75 m from the design spec; every other segment length, all masses (normalised to the
~32 kg parts-list total), box inertias, effort (50 N·m) and velocity
(2.0 rad/s) caps are PROPOSAL values for simulation bring-up, not
hardware ratings. Frame is Z-up, X-forward, Y-left (converted from the
scene frame in [joints](joints.md)). No balance controller is implied;
see [testing](testing.md) gates before any hardware motion.

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai));
AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.
No microphone is part of the model or the build — mic is out.
