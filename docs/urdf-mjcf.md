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
  has something to stand on instead of falling through the void. At
  the zero pose the foot soles sit about 29 mm above that plane
  (validator-checked, 0–50 mm), so the model settles/drops slightly
  on load; that is PROPOSAL geometry, not a standing/balance claim.

Honesty labels: joint limits are placeholders except the ankles (CAD
sheet). Thigh 0.355 m, shin 0.307 m and ankle height 0.178 m come from
the gait doc; every other segment length, all masses (normalised to the
~32 kg parts-list total), box inertias, effort (50 N·m) and velocity
(2.0 rad/s) caps are PROPOSAL values for simulation bring-up, not
hardware ratings. Frame is Z-up, X-forward, Y-left (converted from the
scene frame in [joints](joints.md)). No balance controller is implied;
see [testing](testing.md) gates before any hardware motion.

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai));
AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.
No microphone is part of the model or the build — mic is out.
