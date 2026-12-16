# DIY BOM — Super Intelligence Beauty

**Label: PROPOSAL / unbuilt.** Nothing here has been bought, built, or tested.
Prices are snapshots checked **2026-12-14** (USD, before tax/shipping/duties),
not quotes. Machine-readable: [`/api/parts.csv`](../public/api/parts.csv)
(42 rows, confidence + observed range per line). Likeness is #1: face, bob wig,
navy cap, chrome arms and outfit are budgeted as their own lines.
**Microphone is out** — no mic in the model, parts or BOM.
Character created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai));
AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Reference pattern only:
[docs.asimov.inc](https://docs.asimov.inc/) — no Asimov specs, part numbers or
dimensions are copied; their hardware is CERN-OHL-S-2.0 and software GPL-2.0,
this repo is Apache-2.0, so build our own and link as reference.

## Driver warning (read before ordering)
CubeMars headline prices are often **motor-only**: AK80-6 KV100 was $469.90
motor-only vs $569.90 with driver (checked 2026-12-14); the same trap applies
to AK70/AK45 listings. Any subtotal built on motor-only prices understates the
actuator bill by roughly $100/unit. The tier ranges below use with-driver /
observed-range pricing.

## Three tiers (cumulative, parts ex-tools)
| Tier | What you get | Total range |
|---|---|---:|
| 1. Bench torso / upper body | 17 DOF (neck/shoulder/elbow/wrist) on ST3215 bus servos + 12 finger servos, Pi 5, 12 V LiFePO4, printed shells, wig/cap/outfit/chrome paint, eye cameras + IMU. Bench stand; gestures/poses, no legs. | $1,526–$2,605 |
| 2. Full standing (supported) | Tier 1 + waist/hip/knee/ankle on CubeMars BLDC, 48 V pack, CAN, leg structure, support gantry. Stands/poses with support; NOT self-balancing, NOT walking. | $6,475–$9,235 |
| 3. Walking-capable | Hip/knee upgraded to AK80-6, neck/elbow to AK45, Jetson Orin Nano Super, CNC 7075 + MJF/SLM structure, SKF bearings, electroplate chrome. Slow walking/posing class; running is sim-only. Balance/gait controller still has to be written and tuned — parts alone don't walk. | $10,897–$19,574 net |
| Tools (if none owned) | Printer, soldering, crimpers/multimeter/calipers, bench PSU, charge box | $385–$918 |

Cost drivers: CubeMars actuators (8× AK80-6 alone $3,760–$4,560 with driver),
CNC/MJF/SLM/electroplate service lots ($1,300–$5,000 allowance, quote-only —
widest uncertainty), SKF bearings, 48 V pack + charger ($410–$467), compute.
Torque sanity: one-leg stance at the 52 kg proposal mass needs ~25 N·m at the
hip with COM 50 mm off-axis — above AK80 peak; at the ~32 kg recommended-build
estimate and slow gait it is plausible. Continuous margins TBD on hardware.

## Order gates (de-risk before bulk buys)
1. 2× ST3215 + bus adapter + bench PSU: prove control/torque/heat on one joint.
2. Pi 5 + IMU + one camera: prove the software stack. Print one shoulder
   bracket + face-shell test: prove fit/likeness before buying 17 servos.
3. Tier 2 gate: one AK60 + USB-CAN + bench supply, torque-test a hip joint
   under load before ordering 15 CubeMars units. Confirm driver inclusion,
   KV variant and encoder option on every listing.
4. Tier 3 gate: real CNC/MJF/electroplate quotes from actual STEP/STL files
   (see [fabrication-manifest.md](fabrication-manifest.md)) and a THK RB 5013
   quote before committing — allowances are ±$2k. Battery last in every tier;
   freeze torso fit first (pack vs torso_core clearance is a known fit question).
5. Lead times observed 2026-12-14: US vendors days; Waveshare/CubeMars/JLC3DP
   1–4 weeks; XL330 warned ~2 months. China-direct prices exclude duties —
   check landed cost, prefer DDP, lithium packs ship ground/restricted.

## Safety
Charge Li-ion/LiFePO4 only with the matched profile charger, non-flammable
surface, never unattended; a dropped/punctured ~960 Wh pack is retired.
E-stop must cut actuator power in hardware (DC-rated contactor), not just send
a software stop. AK70/AK80 peak torque breaks fingers and printed brackets:
current-limit during bring-up, gantry/tether for standing tests, dead-man for
first motion, bench PSU before battery, one joint at a time.

Open decisions: tier to start at, tendon fingers vs posed hands, likeness
spend (synthetic vs human-hair wig, spray vs electroplate), height/mass
target, battery chemistry, printer, Pi-first vs Jetson-first.

Super Intelligence Beauty (SI-01) was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
