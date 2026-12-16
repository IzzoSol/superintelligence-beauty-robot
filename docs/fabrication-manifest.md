# Fabrication manifest (structure, PROPOSAL)

Super Intelligence Beauty (SI-01), character created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is priority #1: the
face/head shell row below must match the reference, and it does not
exist as CAD yet. Mic is out: no microphone anywhere in the design.

Machine-readable manifest: [`/api/fabrication-manifest.csv`](../public/api/fabrication-manifest.csv)
— one row per structure/shell line in `parts.json` (subsystems
"Hip structure", "Frame / struts", "Shell and chrome finish"), columns
part, qty, process (CNC 7075 / MJF PA12 / SLM 316L / plating / SLA),
material, finish, CAD file, tolerance, quote status, checked date.
It is **generated**, not hand-edited: run
`python3 tools/generate_fabrication_manifest.py` after any
structure/shell change in `parts.json` (`--check` fails if the
committed CSV is stale; `tools/validate_api.py` section 27
cross-checks every row against `parts.json`). Catalogue fasteners are
deliberately excluded — they are bought, not fabricated, and live in
`/api/parts.csv`.

**Gap, not claimed:** no downloadable CAD (STEP/STL) exists yet, so every
`cad_file` is empty and every row is `quote-needed`. When CAD export lands,
generate this manifest from the CAD (part file + revision per row), quote each
process lot from the actual files, and only then freeze the Tier-3 structure
budget in [bom.md](bom.md). Known fit questions to close in CAD first: THK
RB 5013 80 mm OD vs 70 mm hip part; 48 V pack width vs torso_core; chrome
plating stack 20–50 µm allowance on mating surfaces; MJF PA12 ±0.3 mm.

URDF + MJCF: generated kinematic skeletons now exist (`/api/si01.urdf`,
`/api/si01.xml`, from our joint table via `tools/generate_urdf.py` /
`tools/generate_mjcf.py` — placeholder link lengths, no meshes/mass; see
[cad-urdf.md](cad-urdf.md)). Mesh/mass-complete versions still wait on
real CAD; until then the Drive SIM and MCP `sim_*` tools
are the emulator, labelled SIM. Reference only (licence: do not copy): Asimov docs
https://docs.asimov.inc and asimovinc/asimov-1 (CERN-OHL-S-2.0 hardware /
GPL-2.0 software) — structure lesson, our own implementation. This repo:
Apache-2.0.
