# Joints (32 DOF)

Ankle limits come from the CAD sheet; every other limit is a placeholder, not validated on hardware.

Axes: scene frame: +X robot left, +Y up, +Z forward. URDF/MJCF exports: [urdf-mjcf.md](urdf-mjcf.md) (PROPOSAL/SIM). Machine-readable: [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json).

| Joint | Axis | Motion | Min (deg) | Max (deg) | Limit source |
|---|---|---|---|---|---|
| `Neck_Yaw` | y | Yaw · turn (+ left) | -70 | 70 | placeholder |
| `Neck_Pitch` | x | Pitch · nod (+ up) | -40 | 45 | placeholder |
| `Neck_Roll` | z | Roll · tilt (+ left) | -30 | 30 | placeholder |
| `Waist_Yaw` | y | Yaw · turn (+ left) | -45 | 45 | placeholder |
| `Waist_Pitch` | x | Pitch · bow (+ forward) | -25 | 35 | placeholder |
| `Waist_Roll` | z | Roll · lean (+ left) | -25 | 25 | placeholder |
| `L_Shoulder_Pitch` | x | Pitch · flex (+ forward) | -50 | 170 | placeholder |
| `L_Shoulder_Roll` | z | Roll · abduct (+ outward) | -20 | 150 | placeholder |
| `L_Shoulder_Yaw` | y | Yaw · rotate | -80 | 80 | placeholder |
| `R_Shoulder_Pitch` | x | Pitch · flex (+ forward) | -50 | 170 | placeholder |
| `R_Shoulder_Roll` | z | Roll · abduct (+ outward) | -20 | 150 | placeholder |
| `R_Shoulder_Yaw` | y | Yaw · rotate | -80 | 80 | placeholder |
| `L_Elbow` | x | flex | 0 | 145 | placeholder |
| `R_Elbow` | x | flex | 0 | 145 | placeholder |
| `L_Wrist_Pitch` | x | Pitch · flex | -70 | 70 | placeholder |
| `L_Wrist_Roll` | z | Roll · deviation | -25 | 25 | placeholder |
| `L_Wrist_Yaw` | y | Yaw · forearm roll | -80 | 80 | placeholder |
| `R_Wrist_Pitch` | x | Pitch · flex | -70 | 70 | placeholder |
| `R_Wrist_Roll` | z | Roll · deviation | -25 | 25 | placeholder |
| `R_Wrist_Yaw` | y | Yaw · forearm roll | -80 | 80 | placeholder |
| `L_Hip_Pitch` | x | Pitch · flex (+ forward) | -20 | 120 | placeholder |
| `L_Hip_Roll` | z | Roll · abduct (+ outward) | -25 | 45 | placeholder |
| `L_Hip_Yaw` | y | Yaw · rotate | -40 | 40 | placeholder |
| `R_Hip_Pitch` | x | Pitch · flex (+ forward) | -20 | 120 | placeholder |
| `R_Hip_Roll` | z | Roll · abduct (+ outward) | -25 | 45 | placeholder |
| `R_Hip_Yaw` | y | Yaw · rotate | -40 | 40 | placeholder |
| `L_Knee` | x | flex | 0 | 140 | placeholder |
| `R_Knee` | x | flex | 0 | 140 | placeholder |
| `L_Ankle_Pitch` | x | Pitch · dorsi (+) / plantar (-) | -45 | 20 | CAD sheet |
| `L_Ankle_Roll` | z | Roll · inversion / eversion | -20 | 20 | CAD sheet |
| `R_Ankle_Pitch` | x | Pitch · dorsi (+) / plantar (-) | -45 | 20 | CAD sheet |
| `R_Ankle_Roll` | z | Roll · inversion / eversion | -20 | 20 | CAD sheet |

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.

Spreadsheet form: [`/api/joints.csv`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.csv) (same 32 DOF, actuator-ID order).
