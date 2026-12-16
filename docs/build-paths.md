# Build paths and capability status

**Labels: LIVE / SIM / PROPOSAL.** LIVE = openable today. SIM = browser
simulation only, no hardware connected. PROPOSAL = design only, not
built, bought, or powered. Nothing on this page upgrades a SIM or
PROPOSAL item into hardware.

Likeness is priority #1. Mic is out: no microphone in the model, parts,
or BOM. Character created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Reference pattern only:
[docs.asimov.inc](https://docs.asimov.inc/) — no material from there is
copied into this project; SI numbers are SI's own, dated, or TBD.

## The only build path today: self-source (PROPOSAL)

There is **no kit for sale, no pre-order, and no assembled robot**.
Anyone building SI-01 today self-sources every part from the public
data, in this order:

1. Pick a tier in [bom.md](bom.md) (bench torso / supported standing /
   walking-capable). Prices there are dated 2026-12-14 ranges, not
   quotes; re-check every line before ordering, and confirm whether an
   actuator listing includes its driver.
2. Order through the gates in [bom.md](bom.md): prove one joint, one
   camera/IMU stack, and one printed likeness part before any bulk buy.
   Battery last, after the torso fit is frozen.
3. Organise parts per module with [part-organisation.md](part-organisation.md),
   assign actuator IDs on the bench per [assembly.md](assembly.md), and
   wire to [electrical-harness.md](electrical-harness.md).
4. Bring up in stages per [safety-bringup.md](safety-bringup.md):
   bench supply before battery, one joint at a time, gantry/tether for
   any standing test, hardware E-stop that cuts actuator power.

### Included in this repo (self-source path)

- Recommended part lines with suppliers: [parts.md](parts.md),
  `/api/parts.json`, and the priced 42-row `/api/parts.csv`.
- 32-DOF joint table with limits (ankle from the CAD sheet, the rest
  placeholder): [joints.md](joints.md), `/api/joints.json`.
- Fabrication structure rows: [fabrication-manifest.md](fabrication-manifest.md),
  `/api/fabrication-manifest.csv`. Empty `cad_file` means CAD is **not
  exported yet** — that is the #1 DIY gap, not a download.
- Generated URDF/MJCF skeletons from the joint table:
  [cad-urdf.md](cad-urdf.md). Placeholder limits and inertias; not
  validated on hardware.
- Tools list, harness table, assembly/testing checklists, safety and
  troubleshooting docs (all PROPOSAL until hardware exists).

### Not included — you supply or it does not exist yet

- No physical parts, printed shells, wig/cap/outfit, or chrome work.
- No STEP/STL CAD files, no PCB designs, no firmware image.
- No hands/fingers decision yet (tendon fingers vs posed hands is an
  open decision in [build-it.md](build-it.md)); no spares included.
- No balance/gait controller for hardware: parts alone do not walk.
  Running is SIM only.
- Tools are separate: see [tools.md](tools.md) for the allowance if
  none are owned.

## Capability status (checked 2026-12-14)

| Capability | Status | Evidence |
|---|---|---|
| Site, cinematic intro, teardown viewer | LIVE | index.html, public/teardown/ |
| Drive (walk/run gait, poses, timeline, record) | SIM | src/sim/, docs/gait.md |
| Public JSON/CSV data, URDF/MJCF skeletons | LIVE (static files) | public/api/ |
| MCP server: data tools + live-sim control | SIM | mcp/, docs/mcp.md |
| MCP examples (preflight, guarded sim drive) | SIM | mcp/examples/, docs/sdk-examples.md |
| Agent index | LIVE once deployed | public/llms.txt |
| DIY BOM, tiers, order gates | PROPOSAL | docs/bom.md, /api/parts.csv |
| Assembly, actuator IDs, calibration | PROPOSAL | docs/assembly.md, docs/safety-bringup.md |
| Electrical architecture + harness | PROPOSAL | docs/electrical-harness.md |
| CAD STEP/STL per part | Not exported yet | docs/fabrication-manifest.md |
| Hardware SDK / firmware | PROPOSAL | docs/sdk-proposal.md |
| Locomotion training (policy, sim2real) | PROPOSAL, nothing trained | docs/locomotion-training.md |
| Physical robot (any tier) | Not built | — |

## Open decisions that block a kit claim

Starting tier, fingers vs posed hands, final mass, battery/pack fit,
and the ankle linkage design stay open in [build-it.md](build-it.md) and
[decisions.md](decisions.md). Until CAD exports exist and one tier is
built and tested, the honest label for the physical robot is PROPOSAL
and the only path is self-source.
