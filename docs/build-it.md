# Build it: decisions and recommended build

The CAD sheet fixes geometry and appearance. It does not specify actuators, materials, power, mass, electronics or tolerances. Below are the recommended-build numbers, taken from the parts list (real supplier specs). **TBD** marks anything not yet known. No prices are published.

Machine-readable: [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json) and [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json). Part links: [parts.md](parts.md).

## Actuator sizing

*Not in the sheet. Recommended build:*

- Hip (6 DOF): 6 × CubeMars AK80-6 KV100, Ø98 × 38.5 mm, 6 N·m rated / 12 N·m peak, 48 V, CAN + UART, driver built in. Fits the 40 × 110 × 40 mm hip envelope.
- Knee (2 DOF): 2 × CubeMars AK80-6 KV100, fits the 40 × 120 × 40 mm knee envelope.
- Ankle (4 DOF): 4 × CubeMars AK45-10 KV75, Ø53 × 43 mm, 2.5 / 7 N·m, 24 V. Fits inside the 60 mm ankle joint; the differential 2-DOF linkage is still a design task.
- Waist (3 DOF): 3 × CubeMars AK70-10 KV100, Ø89 × 50.25 mm, 8.3 / 24.8 N·m. Neck (3 DOF): 3 × AK45-10 KV75.
- Shoulder (6 DOF): 6 × CubeMars AK60-6 V1.1 KV140, Ø79 × 39.5 mm, 3 / 9 N·m, mounted on the torso / upper-arm side of the 64 mm shoulder joint. Elbow (2 DOF): 2 × AK45-10 KV75.
- Wrist (6 DOF): 6 × Waveshare ST3215, 2.94 N·m stall at 12 V. Fingers: 12 × DYNAMIXEL XL330-M288-T (0.52 N·m stall, 5 V), tendon-driven from the palm and forearm because finger segments are only 9–11 mm wide.
- Rough check: standing on one leg with the centre of mass about 50 mm off the hip axis needs about 25 N·m at the 52 kg proposal, so these picks suit slow walking and posing, not running. Continuous-torque margins: TBD, verify on hardware.

## Materials

*Not in the sheet. Recommended build:*

- Frames, struts and hip housings: CNC 7075-T6 aluminium (Xometry quote).
- Light brackets and covers: MJF PA12 nylon (±0.3 mm). High-load small inserts: SLM 316L stainless.
- Chrome shells (58 chrome parts): plating-grade ABS, then etch, electroless Ni, Cu, Ni and Cr, about 20–50 µm in total.
- Face and skull: SLA resin with a painted porcelain finish. Fasteners: 18-8 stainless socket heads (M1.6–M4). Pins: hardened steel dowels, Ø3–12 mm.
- Wall thicknesses and infill: TBD.

## Power

*Not in the sheet. Recommended build:*

- Pack: 48 V 20 Ah Li-ion 18650 13S6P (about 960 Wh) with a built-in BMS and CAN, 214 × 180 × 149 mm, 4 kg. It is sized against torso_core (212 × 344 × 159 mm), which is 2 mm narrower than the pack, so check the fit. Charger: 54.6 V, 5–10 A.
- Rails: 48 V for the AK80/AK70/AK60 actuators; 48→24 V buck for the 24 V AK45 joints; 48→12 V 10 A buck for the ST3215 servos; 48→5 V buck for logic and XL330.
- Main switch and E-stop: Studica Power Control Panel. Harness: 12–16 AWG silicone wire, XT60/XT90, CAN twisted pair, fuses.
- Runtime, peak current budget and harness routing: TBD.

## Mass

*Not in the sheet. Recommended build:*

- The recommended build is estimated at about 32 kg on the robot, or about 35 kg with the outfit (no microphone — mic is out). No per-part masses are listed anywhere; the five categories below sum to about 28.6 kg, so the total includes about 3.4 kg unallocated (compute, wiring, fasteners, sensors — see [parts.md](parts.md)). Several masses are lot estimates.
- Breakdown: actuators about 10.9 kg; battery 4 kg; structure (CNC, MJF, SLM) about 7.5 kg; bearings about 3.3 kg; shells and face about 2.9 kg.
- The viewer’s 52 kg is a labelled proposal, not a sheet value. Final mass: TBD, weigh the build.

## Control & electronics

*Not in the sheet. Recommended build:*

- Compute: NVIDIA Jetson Orin Nano Super Developer Kit (up to 67 TOPS, 8 GB).
- Buses: 2 × Waveshare USB-CAN-A to the CubeMars actuators; TTL serial bus for the ST3215 and XL330 servos (the XL330 bus adapter is TBD).
- Sensors: BNO085 9-axis IMU in the torso; AS5047P 14-bit output-side encoders (the actuators include their own motor encoders); 2 × OV2735 USB cameras behind the eyes.
- Software: the Drive simulator follows a DAMP / STAND / MOVE mode model with velocity caps of 0.4 m/s and 0.8 rad/s. It is a kinematic simulation, not a balance controller.
- Balance and gait controller on hardware, CAN bitrate: TBD. Proposed bus IDs: [wiring.md](wiring.md).

## Tolerances & fits

*Not in the sheet. Recommended build:*

- From the sheet: knee pin Ø12 mm, leg pins Ø10–12 mm, finger knuckle pins Ø3 mm.
- Bearings: THK RB 5013 is 50 × 80 × 13 mm, and its 80 mm OD is wider than the 70 mm hip_joint part, so check the housing. SKF 7204 BEP is 20 × 47 × 14 mm; use a 12 mm bore bearing if the knee pin stays Ø12.
- Process: MJF PA12 is ±0.3 mm. Chrome mating surfaces need an allowance for the 20–50 µm plating stack.
- Shaft and housing fit classes, CNC tolerance block, gear backlash limits: TBD.

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
