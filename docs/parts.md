# Recommended build parts

Recommended parts chosen to fit the sheet envelopes. Picks are suggestions; the sheet does not specify them. No prices are published. No microphone is in the build — do not order one.

Machine-readable: [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json) and [`/api/parts.csv`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.csv) (generated from the JSON by `scripts/gen_parts_csv.py` — one row per part line for ordering/quoting; regenerate after any parts edit, do not hand-edit the CSV). 39 part lines; 2 are pending supplier quote (THK RB 5013 hip bearings, 48 V battery pack). The table below is checked row-for-row against `parts.json` by `scripts/validate_repo.py` (Mass column excepted — it is not in the JSON) — edit both together or the gate fails. Order sequence, quote gates and receiving inspection: [ordering.md](ordering.md).

## Mass budget (design estimates)

The design sheet states no mass, and no per-part masses are listed anywhere: `parts.json` carries no mass fields, and every row of the table below is TBD except the 4 kg battery pack. What exists is a category estimate, and it does not add up to the headline total on its own — read it as an estimate with an unallocated remainder, not a measured sum.

| Category | Estimate |
|---|---|
| Actuators | ~10.9 kg |
| Battery (48 V 20 Ah pack) | 4 kg |
| Structure (CNC, MJF, SLM) | ~7.5 kg |
| Bearings | ~3.3 kg |
| Shells and face | ~2.9 kg |
| **Listed categories** | **~28.6 kg** |
| Unallocated remainder (compute, wiring, fasteners, sensors and other small items — not broken out in any source) | ~3.4 kg |
| **Robot total (estimate)** | **~32 kg** |
| With outfit (no microphone — mic is out of the build) | ~35 kg |

Per-part masses are TBD where the table says so — the final mass is TBD, weigh the build. The viewer's 52 kg is a labelled proposal, not a sheet value.

| Subsystem | Part | Part number | Supplier | Material | Qty | Mass | Status |
|---|---|---|---|---|---|---|---|---|
| Hip actuators (6 DOF: pitch/roll/yaw x2) | CubeMars AK80-6 KV100 (with driver) | AK80-6 KV100 | <a href="https://www.cubemars.com/product/ak80-6-kv100-robotic-actuator.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing, BLDC + 6:1 planetary | 6 | TBD | sourced |
| Hip bearings | THK RB 5013 (50 x 80 x 13 mm) | RB5013 | <a href="https://www.thk.com/jp/en/products/cross_roller_ring/cross_roller_ring/rb/rb/" target="_blank" rel="noopener">THK</a> | Bearing steel | 6 | TBD | Pending supplier quote |
| Hip structure | CNC-machined 7075-T6 aluminium parts (hip_joint, thigh_frame, brackets) | — | <a href="https://www.xometry.com/capabilities/cnc-machining-service/" target="_blank" rel="noopener">Xometry (CNC service)</a> | Aluminium 7075-T6 | 1 | TBD | sourced |
| Knee actuators (2 DOF) | CubeMars AK80-6 KV100 | AK80-6 KV100 | <a href="https://www.cubemars.com/product/ak80-6-kv100-robotic-actuator.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing | 2 | TBD | sourced |
| Knee bearings | SKF 7204 BEP pair per knee | 7204 BEP (Maedler PN 64771013) | <a href="https://maedlernorthamerica.com/partshop/skf-angular-contact-ball-bearing-7204-bep-single-row-inner-diameter-20mm-outer-diameter-47mm-width-14mm-pn-64771013/" target="_blank" rel="noopener">SKF (Maedler North America)</a> | Bearing steel | 4 | TBD | sourced |
| Ankle actuators (4 DOF: pitch/roll x2) | CubeMars AK45-10 KV75 | AK45-10 KV75 | <a href="https://www.cubemars.com/product/AK45-10-robotic-actuatuor.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing, 10:1 planetary | 4 | TBD | sourced |
| Waist actuators (3 DOF) | CubeMars AK70-10 KV100 | AK70-10 KV100 | <a href="https://www.cubemars.com/product/ak70-10-kv100-robotic-actuator.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing, 10:1 planetary | 3 | TBD | sourced |
| Neck actuators (3 DOF) | CubeMars AK45-10 KV75 | AK45-10 KV75 | <a href="https://www.cubemars.com/product/AK45-10-robotic-actuatuor.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing | 3 | TBD | sourced |
| Shoulder actuators (6 DOF) | CubeMars AK60-6 V1.1 KV140 | AK60-6 V1.1 KV140 | <a href="https://www.cubemars.com/product/ak60-6-v1-1-kv140-robotic-actuator.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing | 6 | TBD | sourced |
| Elbow actuators (2 DOF) | CubeMars AK45-10 KV75 | AK45-10 KV75 | <a href="https://www.cubemars.com/product/AK45-10-robotic-actuatuor.html" target="_blank" rel="noopener">CubeMars</a> | Aluminium housing | 2 | TBD | sourced |
| Wrist actuators (6 DOF) | Waveshare ST3215 (30 kg.cm @12 V) | ST3215 | <a href="https://www.waveshare.com/st3215-servo.htm" target="_blank" rel="noopener">Waveshare / Feetech</a> | Metal gear, nylon-fibreglass case | 6 | TBD | sourced |
| Finger actuators | DYNAMIXEL XL330-M288-T | XL330-M288-T | <a href="https://robotis.us/products/dynamixel-xl330-m288-t" target="_blank" rel="noopener">ROBOTIS</a> | Plastic gear case | 12 | TBD | sourced |
| Joint bearings (ankle, arm, wrist, waist, neck) | SKF 7204 BEP or smaller deep-groove bearings | 7204 BEP (Maedler PN 64771013) | <a href="https://maedlernorthamerica.com/partshop/skf-angular-contact-ball-bearing-7204-bep-single-row-inner-diameter-20mm-outer-diameter-47mm-width-14mm-pn-64771013/" target="_blank" rel="noopener">SKF (Maedler North America)</a> | Bearing steel | 20 | TBD | sourced |
| Frame / struts | CNC 7075-T6 frames, struts, brackets (thigh_frame, forearm_frame, upper_arm_frame, calf struts) | — | <a href="https://www.xometry.com/capabilities/cnc-machining-service/" target="_blank" rel="noopener">Xometry (CNC service)</a> | Aluminium 7075-T6 | 1 | TBD | sourced |
| Frame / struts | MJF PA12 nylon printed brackets/covers | — | <a href="https://jlc3dp.com/3d-printing/multi-jet-fusion" target="_blank" rel="noopener">JLC3DP (MJF service)</a> | PA12 nylon | 1 | TBD | sourced |
| Frame / struts | SLM 316L stainless printed joint inserts/brackets | — | <a href="https://jlc3dp.com/3d-printing/selective-laser-melting" target="_blank" rel="noopener">JLC3DP (SLM service)</a> | 316L stainless steel | 1 | TBD | sourced |
| Shell and chrome finish | Plating-grade ABS shells, decorative chrome plated (etch -> electroless Ni -> copper -> nickel -> chrome) | — | <a href="https://jainelectroplast.com/services/electroplating" target="_blank" rel="noopener">Jain Electroplast (plating service)</a> | ABS + Cu/Ni/Cr stack (~20-50 um total) | 1 | TBD | sourced |
| Shell and chrome finish | SLA resin print, painted porcelain finish | — | <a href="https://jlc3dp.com/3d-printing/stereolithography" target="_blank" rel="noopener">JLC3DP (quote)</a> | Resin, painted | 1 | TBD | sourced |
| Fasteners | 18-8 stainless socket head screws M3 (e.g. 91292A113 M3x10, 91292A111 M3x6) | McMaster 91292A113 (M3x10), 91292A111 (M3x6) | <a href="https://www.mcmaster.com/product/91292A113/" target="_blank" rel="noopener">McMaster-Carr</a> | 18-8 stainless steel | 1 | TBD | sourced |
| Fasteners | 18-8 stainless socket head screws M1.6 / M2.5 / M4 | — | <a href="https://www.mcmaster.com/products/socket-head-screws/" target="_blank" rel="noopener">McMaster-Carr</a> | 18-8 stainless steel | 3 | TBD | sourced |
| Fasteners | Hardened steel dowel pins Dia 3-12 mm, cut to length | — | <a href="https://www.mcmaster.com/products/dowel-pins/" target="_blank" rel="noopener">McMaster-Carr</a> | Hardened steel | 24 | TBD | sourced |
| Head / eyes (optional eyes) | Waveshare OV2735 2MP USB camera (A) | OV2735 2MP USB Camera (A) | <a href="https://www.waveshare.com/ov2735-2mp-usb-camera-a.htm" target="_blank" rel="noopener">Waveshare</a> | PCB + lens | 2 | TBD | sourced |
| Head / eyes | LED / small display behind eye lens | — | generic (no specific listing verified) | LED | 2 | TBD | sourced |
| Battery and BMS | 48 V 20 Ah Li-ion 18650 13S6P pack (~960 Wh) with built-in BMS, CAN (discharge rating TBD — 48 V rail rated-current sum 99.2 A (8 × 9.7 A + 3 × 7.2 A), peak-current sum 229.6 A (8 × 20 A + 3 × 23.2 A), CubeMars checked 2026-12-17 — pack/BMS continuous/peak discharge rating (currently unstated) or enforced per-actuator limits must cover the summed enforced load plus the buck rails, metered at Gate 2/3, rating TBD; nominal 960 Wh — summed rated-load reference 6,359.4 W, at most about 9 minutes sustained at that load (upper bound, not a duty-cycle prediction), runtime_h = usable_Wh ÷ measured_avg_W TBD Gate 2/3 metering) | — | <a href="https://www.krlpower.com/battery/48v-20000mah-lithium-ion-battery-18650/" target="_blank" rel="noopener">KRL Power (OEM)</a> | 18650 Li-ion cells, aluminium/plastic case | 1 | 4 kg | Pending supplier quote |
| Battery and BMS | 54.6 V Li-ion charger, 5-10 A | — | generic (no specific listing verified) | — | 1 | TBD | sourced |
| Power distribution and wiring | Studica Power Control Panel (voltage/current rating unpublished on supplier page — do not wire the 48 V pack through it until supplier confirms a DC rating of at least 54.6 V; rated E-stop/main-switch replacement TBD) | — | <a href="https://www.studica.com/power-control-panel" target="_blank" rel="noopener">Studica</a> | Plastic panel, copper bus | 1 | TBD | sourced |
| Power distribution and wiring | 36/48 V to 12 V 10 A DC-DC buck (input 30–60 V DC — covers 54.6 V full-charge pack; output 10 A / 120 W shared by wrist servos + Jetson, combined load verified at Gate 2) | — | <a href="https://daygreen.com/en-en/products/36v-48v-to-12v-10a-120w-dc-dc-step-down-converter-voltage-regulator-smaller-type" target="_blank" rel="noopener">Daygreen</a> | Aluminium case | 1 | TBD | sourced |
| Power distribution and wiring | 48 V to 24 V DC-DC converter (15 actuators; rated-current sum 57.9 A, peak-current sum 181.2 A — continuous/peak rating or enforced per-actuator limits TBD, verified at Gate 2/3) | — | generic (no specific listing verified) | — | 1 | TBD | sourced |
| Power distribution and wiring | DC-DC 5 V converter (finger-servo input 3.7–6.0 V; continuous rating must cover ×12 all-stall 17.64 A + logic, or enforced per-servo Current Limit caps total under it — rating TBD, verified at Gate 2) | — | generic (no specific listing verified) | — | 1 | TBD | sourced |
| Power distribution and wiring | Silicone wire 12-16 AWG, XT60/XT90, CAN twisted pair, fuse holders | — | generic (no specific listing verified) | Copper, silicone | 1 | TBD | sourced |
| Compute | NVIDIA Jetson Orin Nano Super Developer Kit (powered from the 12 V rail at its 9–20 V DC jack; never 24/48 V, USB-C data only) | 945-13766-0000-000 | <a href="https://www.sparkfun.com/nvidia-jetson-orin-nano-developer-kit.html" target="_blank" rel="noopener">NVIDIA (SparkFun)</a> | PCB, aluminium heatsink | 1 | TBD | sourced |
| Compute | microSD card 64 GB UHS-1 or larger (Jetson boot storage; kit includes no removable storage — M.2 NVMe SSD alternative) | — | generic (no specific listing verified) | — | 1 | TBD | sourced |
| Compute | Waveshare USB-CAN-A | USB-CAN-A | <a href="https://www.waveshare.com/usb-can-a.htm" target="_blank" rel="noopener">Waveshare</a> | PCB | 2 | TBD | sourced |
| Compute | CAN bus termination resistors 120 ohm, 1% (2 per CAN bus, one at each physical end; fit external only where the end device is not already terminated — verify ~60 ohm CAN_H to CAN_L power-off) | — | generic (no specific listing verified) | — | 4 | TBD | sourced |
| Compute | ROBOTIS U2D2 USB to TTL/RS-485 converter (finger-servo bus) | U2D2 | <a href="https://docs.robotis.com/docs/parts/interface/u2d2/" target="_blank" rel="noopener">ROBOTIS</a> | PCB | 1 | TBD | sourced |
| Compute | Waveshare Bus Servo Adapter (A) USB/TTL (wrist-servo bus, one per wrist) | 25514 | <a href="https://www.waveshare.com/busservoadaptera.htm" target="_blank" rel="noopener">Waveshare</a> | PCB | 2 | TBD | sourced |
| IMU / sensors / encoders | BNO085 9-axis IMU module (GY-BNO085) | BNO085 (Digi-Key 9445940) | <a href="https://shillehtek.com/blogs/shillehtek-product-manuals/bno085-imu-pre-soldered-orientation-sensor-manual" target="_blank" rel="noopener">ShillehTek / CEVA</a> | PCB | 1 | TBD | sourced |
| IMU / sensors / encoders | AS5047P encoder board, 14-bit | AS5047P | <a href="https://www.tindie.com/products/smallrobots/as5047p-encoder-board-for-robots-motor-control/" target="_blank" rel="noopener">SmallRobots (Tindie)</a> | PCB | 6 | TBD | sourced |
| Optional outfit | Navy jacket, pencil skirt, cap, gold trim, brass buttons, belt | — | tailor / costume supplier | Wool blend, metal buttons | 1 | incl. in ~35 kg total | sourced |

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
