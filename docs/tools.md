# Workshop tools and bench setup

Status: **PROPOSAL** for hardware that does not exist yet. This page
lists the tools the recommended build in [parts.md](parts.md) implies,
so a first builder can set up the bench before ordering. Nothing here
is a claim that a robot has been built. Likeness stays the first
priority; no microphone is part of the model or the recommended
build — do not fit or order one, and no audio test gear is needed.

A tools-needed page is part of the build-doc pattern of the
[Asimov documentation](https://docs.asimov.inc/), used as a reference
only. The list below is derived from this project's own parts list;
no Asimov specifications, dimensions or text are copied, and no
endorsement is claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

## Hand tools (fasteners in the parts list)

The fastener lines are 18-8 stainless socket head screws in M1.6,
M2.5, M3 and M4 ([parts.md](parts.md)), with dowel pins Ø3–12 mm
([assembly.md](assembly.md)). That implies:

- Hex drivers covering those four screw sizes, plus a small torque
  driver whose range covers them. No torque table exists for this
  build: take each value from the fastener supplier's table and log
  it per [maintenance.md](maintenance.md) — do not carry a torque
  value over from another robot.
- Pin punches / a small press for the dowel pins; a soft-faced
  mallet. Never drive pins against a chrome shell or the face.
- Thread-locking compound, witness-mark paint pen, labels and a
  label printer or marker for actuator/joint labels
  ([testing.md](testing.md) Gate 1: one label, one joint).
- Calipers (segment lengths and shell fit are still PROPOSAL until
  measured — see [calibration.md](calibration.md)) and a bench scale
  for the per-module weigh-ins in [testing.md](testing.md) Gate 1.
- A support stand or gantry that holds the robot so it cannot fall
  during Gate 3 one-joint testing and calibration. Rating TBD until
  the final mass is measured (~32 kg is an estimate, not a sum).

## Electrical bench (power and buses)

The wiring lines are silicone wire 12–16 AWG, XT60/XT90 connectors,
CAN twisted pair and fuse holders ([parts.md](parts.md)); rails and
the 48 V pack are in [power.md](power.md), buses in
[wiring.md](wiring.md). That implies:

- Multimeter rated comfortably above the 54.6 V charger voltage, for
  the polarity/fuse/BMS checks in [testing.md](testing.md) Gate 2.
  Battery work is the highest-risk step; bench rules are in
  [safety.md](safety.md).
- Crimp tooling matched to the XT60/XT90 and fuse-holder terminals
  actually bought, wire strippers for 12–16 AWG, heat-shrink and a
  heat gun. Terminal types are not locked yet, so buy crimp dies
  after the connector choice, not before.
- A current-limited bench supply for first power-up of each rail
  separately (Gate 2 powers buses one at a time). Voltage/current
  ratings follow [power.md](power.md): 24 V and 5 V converter
  ratings are still TBD, so the supply spec is TBD with them — do
  not size it from another robot's numbers.
- CAN interface for the AK-series actuators and a TTL adapter for
  the ST3215/XL330 servos, to read IDs against
  `/api/actuator-map.json`. CAN bitrate and the XL330/TTL adapter
  choice are still TBD ([wiring.md](wiring.md)); the tools follow
  those decisions, not the other way round.
- Soldering iron for harness work, plus insulated tools and eye
  protection for pack work per [safety.md](safety.md).

## Shells and finish

Shells are plating-grade ABS with decorative chrome, SLA resin
painted porcelain for the face, MJF PA12 brackets and SLM 316L
inserts ([parts.md](parts.md)) — all outsourced fabrication, gated
on the CAD deliverables in [cad.md](cad.md). Bench-side that means
only: soft cloths and padded storage so chrome and the porcelain
face are not scratched before fitting ([assembly.md](assembly.md):
shells last), and no abrasive fitting on plated parts. If a shell
does not fit, the fix is a CAD change, not a file.

## Software bench (runs today, SIM)

- Python 3 for `scripts/validate_repo.py` and the generators
  (Gate 0 in [testing.md](testing.md)); Node for the site build and
  the MCP server tests ([mcp.md](mcp.md)). Versions are whatever
  `package.json` and the scripts currently run on — no separate
  toolchain is specified yet.
- A phone or second screen for the Drive view during bench tests,
  so the builder's hands stay free for the E-stop
  ([safety.md](safety.md)).

## Not needed / not yet decidable

- No microphone, audio interface or speaker test gear: mic is out.
- No 3D printer is required by the parts list (MJF/SLM/SLA are
  quoted services); a home printer is a prototyping convenience,
  not part of the build.
- Torque values, bench-supply rating, CAN bitrate, TTL adapter and
  stand rating stay TBD until the decisions in
  [decisions.md](decisions.md) and the measurements in
  [calibration.md](calibration.md) land. This page gets real numbers
  only from those, never invented.

Mic is out: no microphone is part of the model or the build.
