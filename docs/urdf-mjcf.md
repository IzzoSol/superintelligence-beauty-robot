# URDF / MJCF (PROPOSAL / SIM)

Machine-readable kinematic models generated from our own
[`joints.json`](/api/joints.json) by `scripts/gen_urdf_mjcf.py` —
regenerate, never hand-edit the outputs:

- [`/api/si01.urdf`](/api/si01.urdf) — 33 links, 32 revolute joints
- [`/api/si01.xml`](/api/si01.xml) — MuJoCo MJCF, same tree and limits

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
