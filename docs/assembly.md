# Assembly, actuator IDs, testing (PROPOSAL until hardware exists)
1. Bench-test every actuator, assign/verify CAN/serial IDs against the joint map before assembly; record ID, firmware, direction, limits.
2. Assemble legs → waist → torso → arms → head. Mic is out — no microphone in the model or BOM.
3. Harness: CAN twisted pair, power fused per rail, continuity checks unpowered, strain relief at joints.
4. First power on gantry, E-stop in reach: damp → stand → balance, telemetry check, only then walk. Never first-walk ungantried.
5. Post-assembly: joint limit sweep at low torque, temperature/current log, COM marker vs measured balance, face/likeness check against reference sheet (likeness first).
Wiring map (design): Jetson → 2× USB-CAN (legs/waist, arms/neck) + TTL bus (wrists/fingers), BNO085 IMU torso, AS5047P output encoders, OV2735 eye cameras, 48V pack → fused distribution → bucks 24/12/5V. CAN bitrate/IDs TBD — freeze before ordering harness.
