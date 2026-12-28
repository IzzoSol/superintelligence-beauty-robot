# Concept drop — SI-01

A short note on what SI-01 is, what is concept and what is built. Nothing here is a product claim; the site is a simulation and a build reference.

## The concept

**Super Intelligence Beauty (SI-01)** — a 1.75 m android officer. Porcelain face, warm brown eyes, glossy black blunt bob with full straight bangs, peaked navy cap with a gold spread-wing eagle badge. Navy double-breasted uniform with gold buttons and trim, red-trimmed epaulettes with stars-and-stripes shoulder panels, belt with a gold buckle, navy pencil skirt. Mirror-chrome articulated hands with real finger segments and knuckle joints, mirror-chrome segmented legs with clean knee rings, chrome high-heel boots. A faint thin white halo ring behind the head.

She is presented as an officer, not a mascot: upright posture, crisp diction in the reference material, a salute, a stage. The build sheet (design spec v2) fixes her geometry: 240 parts, 18 optional — of which the teardown models 234 parts with 12 optional (eye assembly), because the sheet total includes 6 microphone parts and the mic is out — joint pivots in millimetres from the floor between the feet, overall height 1750 mm. Dimensions are design values scaled from the reference render, not physical measurements.

## What is built

- **The look, in the browser.** A procedural 3D model built from the design sheet, with porcelain / chrome / navy / gold physical materials, an environment map, and a cinematic intro. Face, hands, knees and boots follow the reference sheets (see [docs/reference/si01-target-face.md](reference/si01-target-face.md)).
- **The drive sim.** Walk, run, pose, kick, joint control, timeline — kinematic, in the browser. The gait is procedural animation, not a balance controller.
- **The teardown.** Exploded 3D viewer, Build It guide, parts, joints, decisions. The six open build decisions (actuators, materials, power, mass, control & electronics, tolerances) are recorded with recommended-build numbers and TBDs — see [docs/decisions.md](decisions.md).
- **The open API.** Public JSON feeds and an MCP server any agent can call to read the build data and drive the sim.

## What is still concept

- **Hardware.** No robot is built. No actuator, battery, or controller choice is locked — those are the six open decisions, and the recommended-build numbers are suggestions from real supplier specs, not a tested build. The recommended actuators suit slow walking and posing, not running; run mode is a simulation feature.
- **Mass.** ~32 kg robot / ~35 kg with outfit (no microphone) is a design estimate from listed category masses (the five categories sum to ~28.6 kg; ~3.4 kg is unallocated). Final mass is TBD — weigh the build.
- **The face image.** The written target-face spec ships in the repo ([target face spec](reference/si01-target-face.md)); the reference image binary is pending upload. The detail sheet is still a second source image not yet copied into the repo.

## Status

Concept drop: the character, the look, the sim, the teardown and the open API are live at https://izzosol.github.io/superintelligence-beauty-robot/. The build itself is open — the decisions, the parts and the TBDs are all on the table.

SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
