# Battery and compute bring-up (PROPOSAL until hardware exists)

Super Intelligence Beauty (SI-01), character by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is #1. **Mic is out** —
no microphone in the model, parts or BOM.

Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/) treats
battery setup and compute setup as gated preparation steps before assembly.
This page is SI's own equivalent, in our own words, using SI's recommended
parts from [build-it.md](build-it.md). No CERN-OHL-S or GPL material is
copied. No SI hardware has been built or powered; every value marked TBD
must be measured or read from the chosen part's datasheet before use.

## Battery: what SI specifies today

- Pack (recommended pick): 48 V 20 Ah Li-ion 18650 13S6P, about 960 Wh,
  built-in BMS with CAN, 214 x 180 x 149 mm, 4 kg.
- Known fit risk: torso_core is 212 x 344 x 159 mm — 2 mm narrower than
  the pack. Physical fit is unproven; do not order the pack until the
  torso cavity is measured against a printed or CAD-checked mock-up.
- Charger (recommended pick): 54.6 V, 5-10 A.
- Rails fed from the pack: 48 V direct for AK80/AK70/AK60 actuators;
  48->24 V buck for AK45 joints; 48->12 V 10 A buck for ST3215 servos;
  48->5 V buck for logic and XL330 finger servos.
- Main switch and E-stop: Studica Power Control Panel (see
  [safety-bringup.md](safety-bringup.md) — hardware E-stop cuts actuator
  power; software stop never substitutes).

## Battery gates (in order, none skippable)

1. **Fit gate.** Mock-up of the pack envelope fits torso_core with harness
   bend radius and connector clearance, or the pack pick changes. Record
   the measured cavity dimensions; "close enough" is a fail.
2. **Bench gate.** Pack on the bench, not in the robot: terminal voltage,
   BMS CAN telemetry readable, charger completes a full cycle, no swelling,
   heat or odour. Charge/storage area and damaged-pack procedure agreed
   before first charge (procedure owner: TBD, named before ordering).
3. **Rail gate.** Each buck converter tested alone into a dummy load:
   output voltage and current limit recorded per rail. Fuse ratings per
   branch: TBD from final wire gauges and loads — never borrowed from
   another robot.
4. **In-robot gate.** Pack installed, actuator power still off. Logic rails
   only (Stage 2 of safety-bringup.md): rail voltages measured under logic
   load and recorded; BMS state-of-charge visible in telemetry; E-stop
   proven to cut actuator rail before any joint is enabled.
5. **Runtime gate.** Runtime and peak-current budget are TBD until measured
   on hardware. No runtime number is published before that measurement.

Storage: charge level, temperature range and inspection interval follow the
pack manufacturer's datasheet once the exact pack is chosen (TBD). A pack
that is swollen, punctured, hot at rest or reporting BMS faults is removed
from service, not "tested later".

## Compute: what SI specifies today

- Compute (recommended pick): NVIDIA Jetson Orin Nano Super Developer Kit,
  up to 67 TOPS, 8 GB.
- Buses: 2 x Waveshare USB-CAN-A to the CubeMars actuators; TTL serial bus
  for ST3215 wrist and XL330 finger servos (XL330 bus adapter: TBD).
- Sensors: BNO085 9-axis IMU in the torso; AS5047P 14-bit output-side
  encoders; 2 x OV2735 USB cameras behind the eyes. No microphone.
- Software today is SIM: Drive follows DAMP / STAND / MOVE with velocity
  caps 0.4 m/s and 0.8 rad/s; it is a kinematic simulation, not a balance
  controller. Balance/gait controller on hardware, CAN bitrate and IDs:
  TBD.

## Compute gates (in order)

1. **Bench gate.** Jetson boots from its own supply on the bench; OS image,
   version and storage recorded. No robot wiring attached yet.
2. **Bus gate.** One USB-CAN adapter, one actuator, current-limited bench
   supply (Stage 1 of safety-bringup.md): ID, direction sign and encoder
   readback verified and recorded before a second actuator joins the bus.
3. **Sensor gate.** IMU orientation checked against a known pose; eye
   cameras produce frames; encoder readings move the right way by hand,
   unpowered joints. Any axis/sign surprise is fixed in configuration and
   recorded, never compensated silently in code.
4. **Telemetry gate.** State (mode, joint positions, temperatures, battery,
   state age) reaches the operator view end-to-end, and MCP `preflight`
   refuses motion without live state, as designed in [mcp.md](mcp.md).
5. **Update gate.** How software updates are delivered, versioned and rolled
   back is TBD; until it exists, every change is recorded with date, image
   version and who made it. No unauthenticated remote control at any stage.

## Open decisions blocking this page becoming instructions

- Final pack (fit gate above), fuse ratings, harness routing and lengths.
- XL330 bus adapter, CAN bitrate/ID assignment, balance controller.
- Charger/storage procedure owner; update/rollback mechanism.
- Final mass (about 32 kg recommended parts, about 35 kg with outfit;
  the viewer's 52 kg is a labelled proposal) — gantry and E-stop sizing
  depend on the weighed build, not the estimate.

## What this page does not claim

Nothing here has been run on hardware. Passing these gates in order is a
plan for a first build, not evidence of one, and does not certify the robot
for unsupervised or public operation.
