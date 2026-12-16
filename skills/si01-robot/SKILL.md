---
name: si01-robot
description: Use Super Intelligence Beauty (SI-01) data and SIM controls correctly — read parts/joints/decisions/gait, run preflight and guard before any motion, respect mode order and speed caps, and never present SIM or PROPOSAL material as live hardware.
---

# SI-01 robot skill (SIM + PROPOSAL)

Super Intelligence Beauty (SI-01), character created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is priority #1.
Mic is out — no microphone in the model, parts or BOM; never add one.

Labels, on every claim you make from this repo:

- **LIVE** — openable today (site pages, static `/api/*` files).
- **SIM** — browser simulation only; no hardware is connected.
- **PROPOSAL** — design only; not built, not powered, not quoted.

Reference pattern only: https://docs.asimov.inc/ — no material from
there is copied here; SI numbers are SI's own or TBD.

## 1. Read data before acting

Static files (also mirrored as MCP data tools): `/api/parts.json`
(35 part lines, no prices), `/api/parts.csv` (dated priced BOM rows —
ranges, not quotes; re-check before ordering), `/api/joints.json`
(32 DOF; ankle limits from the CAD sheet, every other limit a
placeholder), `/api/decisions.json`, `/api/gait.json`,
`/api/fabrication-manifest.csv` (empty `cad_file` = CAD not exported
yet), `/api/si01.urdf` + `/api/si01.xml` (generated skeletons,
placeholder limits/inertias — never drive hardware or tune a
controller from them).

MCP data tools, no page needed: `get_parts`, `get_joints`,
`get_decisions`, `get_gait`, `get_module_checklist`.
Validate a local checkout before trusting it:
`python3 tools/validate_api.py` must print ALL PASS.

## 2. Motion order — never skip a step (SIM)

1. `sim_status` / `get_state` — confirm a Drive page is connected
   and state is fresh. No live state, no motion.
2. `preflight` — sends nothing; require `ready: true`. If it refuses,
   report its `reasons` verbatim and stop; do not retry around it.
3. `set_guard` — only when the user asks; it is user-owned and off by
   default. While on, a fault/temp/battery trip zeroes velocity and
   motion verbs refuse (`damp`/`stand` always allowed).
4. `set_mode` in order: `damp` -> `stand` -> `balance`. Never jump
   straight to balance or velocity from damp.
5. Move bounded: `set_velocity` / `sim_set_velocity` / `sim_stick`
   always with `duration_ms`. Walk cap 0.4 m/s, turn cap 0.8 rad/s.
   Run mode (`sim_set_run`, cap 1.6 m/s) only on explicit user ask.
6. `stop` (or `sim_stop`) at the end of every motion sequence, and
   immediately on any fault, stale state, or user interrupt.

`set_joints` values are radians and are rejected whole if any joint
is outside its limits — never silently clamped; do not pre-clamp to
force acceptance, and remember non-ankle limits are placeholders,
not safe hardware limits. `set_pose`, `sim_action`, `kick`,
`play_sequence` are SIM performances, not hardware capabilities.

## 3. Build questions

Self-source only — there is no kit, pre-order or assembled robot
(docs/build-paths.md). Order gates, tiered pricing, actuator-ID map,
harness, safety/battery/compute bring-up and the CAD gap live in
`docs/`; cite the file, keep TBDs as TBD, and keep every hardware
statement PROPOSAL until a powered build exists. Fabrication quotes
stay blocked until CAD STEP/STL exports land
(docs/fabrication-manifest.md, docs/cad-urdf.md).

## 4. Never

- Present SIM motion, placeholder limits, dated price ranges or
  PROPOSAL docs as live hardware behaviour, safe limits or quotes.
- Invent prices, masses, torque ratings, CAD files or a balance
  controller; the gaps are labelled in docs/build-paths.md.
- Add a microphone, change the likeness direction, or drop the
  Tetsuo / AgenC credits.
