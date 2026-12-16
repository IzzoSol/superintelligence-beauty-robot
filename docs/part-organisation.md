# Part organisation, actuator IDs and cable names (PROPOSAL)

Status: PROPOSAL, written 2026-12-14. No kit exists yet and nothing here has
been used on hardware. This page defines how a future SI build is sorted,
labelled and counted so assembly ([assembly.md](assembly.md)) and bring-up
([safety-bringup.md](safety-bringup.md)) never depend on memory. Structure
inspired by how mature open humanoid manuals organise a kit; all codes,
names and text here are SI's own. No microphone anywhere in the build.

## Module codes

Every fabricated or printed SI part gets a code `SI-<module>-<nn>` where
`<nn>` is a two-digit sequence inside the module. Bought parts keep their
supplier part number (see [parts.md](parts.md)); the SI code is added on
the bag label, never instead of the supplier number.

| Module | Covers |
|---|---|
| `SI-HD` | Head, face shell, eyes (likeness-critical: check against reference before fitting) |
| `SI-NK` | Neck |
| `SI-TR` | Torso, covers, compute tray |
| `SI-WA` | Waist |
| `SI-PV` | Pelvis / hip structure |
| `SI-AL` / `SI-AR` | Left / right arm (shoulder, elbow, wrist, hand) |
| `SI-LL` / `SI-LR` | Left / right leg (hip, knee, ankle, foot) |
| `SI-PW` | Battery, distribution, E-stop, harness |
| `SI-FS` | Fasteners, dowels, bearings (shared hardware) |

Rules:

- Left and right parts are mirror images and do not swap. The module code
  carries the side; verify shape against the teardown viewer before
  fitting, because a bag label can be wrong.
- Parts that arrive bolted together for shipping are separated before
  counting, and their bolts stay with that module's hardware bag — they
  are counted in the checklist and reused in assembly.
- Matching left/right parts packed in one bag: take only the side being
  counted, set the other aside with its own module.

## Receiving checklist (before any assembly)

1. Sort everything into one tray or bag per module code above.
2. Count each module against [bom.md](bom.md) / `/api/parts.csv` and the
   fabrication manifest; tick off, do not count from memory.
3. Inspect every part for shipping damage as it is sorted; photograph
   damage before fitting anything.
4. Missing or damaged: stop that module, note it in the build log, and
   resolve with the supplier before assembly — do not substitute a
   lookalike part.
5. Label every actuator with its ID (below) while sorting, one ID per
   actuator and one actuator per ID. An unlabelled actuator does not go
   into a limb.

## Actuator IDs

IDs 1-32 follow the joint order in `/api/joints.json` (the same names the
sim, URDF/MJCF and MCP bridge use), so a label on hardware, a line in a
log and a joint in software always mean the same axis. Bus addresses
(CAN / serial IDs) are assigned to match these numbers where the bus
allows; where it does not, record the mapping in the calibration record
in [safety-bringup.md](safety-bringup.md) — never keep it in your head.

| ID | Joint | Group | Axis |
|---|---|---|---|
| 1 | Neck_Yaw | Neck | y |
| 2 | Neck_Pitch | Neck | x |
| 3 | Neck_Roll | Neck | z |
| 4 | Waist_Yaw | Waist | y |
| 5 | Waist_Pitch | Waist | x |
| 6 | Waist_Roll | Waist | z |
| 7 | L_Shoulder_Pitch | Left shoulder | x |
| 8 | L_Shoulder_Roll | Left shoulder | z |
| 9 | L_Shoulder_Yaw | Left shoulder | y |
| 10 | R_Shoulder_Pitch | Right shoulder | x |
| 11 | R_Shoulder_Roll | Right shoulder | z |
| 12 | R_Shoulder_Yaw | Right shoulder | y |
| 13 | L_Elbow | Left elbow | x |
| 14 | R_Elbow | Right elbow | x |
| 15 | L_Wrist_Pitch | Left wrist | x |
| 16 | L_Wrist_Roll | Left wrist | z |
| 17 | L_Wrist_Yaw | Left wrist | y |
| 18 | R_Wrist_Pitch | Right wrist | x |
| 19 | R_Wrist_Roll | Right wrist | z |
| 20 | R_Wrist_Yaw | Right wrist | y |
| 21 | L_Hip_Pitch | Left hip | x |
| 22 | L_Hip_Roll | Left hip | z |
| 23 | L_Hip_Yaw | Left hip | y |
| 24 | R_Hip_Pitch | Right hip | x |
| 25 | R_Hip_Roll | Right hip | z |
| 26 | R_Hip_Yaw | Right hip | y |
| 27 | L_Knee | Left knee | x |
| 28 | R_Knee | Right knee | x |
| 29 | L_Ankle_Pitch | Left ankle | x |
| 30 | L_Ankle_Roll | Left ankle | z |
| 31 | R_Ankle_Pitch | Right ankle | x |
| 32 | R_Ankle_Roll | Right ankle | z |

Finger actuators (12x XL330 class, see parts.md) are outside the 32 DOF
body count: label them `F-L1..F-L6` and `F-R1..F-R6` by hand and finger
order, and record the mapping the same way.

## Cable names

Name every cable by what a builder needs at the bench, in this order:
`<length mm> <connector A> to <connector B> <purpose>`, for example
`600 mm XT60-F to XT60-M battery-to-distribution` (illustrative only —
connector choices are TBD until the power design in decisions.md locks).
Single-ended cables say so (`single-ended`). Power and signal cables that
share a connector family must differ in the purpose field and in label
colour, so a power lead can never be mistaken for a signal lead. Both ends
of every cable carry the same name on a label; a cable with one label is
treated as unidentified and re-checked before power.

## Non-claims

This is an organisation scheme, not evidence a kit exists: no parts have
been ordered, no actuator has been labelled, and no cable has been made.
It becomes real only when a build log shows the checklist completed.

Super Intelligence Beauty (SI-01) was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
