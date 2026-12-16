# Power budget record (PROPOSAL until hardware exists)

Super Intelligence Beauty (SI-01). Character created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is #1. **Mic is
out** — no microphone in the model, parts or BOM.

Machine-readable record:
[`/api/power-budget.json`](../public/api/power-budget.json), generated
by `tools/generate_power_budget.py` from
[`/api/actuator-map.json`](../public/api/actuator-map.json) and the
power tree in [electrical-harness.md](electrical-harness.md). Do not
hand-edit the identity fields; regenerate after any actuator-map or
power-tree change (`--check` is the stale-guard).

Reference pattern only: [docs.asimov.inc](https://docs.asimov.inc/)
treats battery/power setup as a gated preparation step. This page is
SI's own equivalent, in our own words. No CERN-OHL-S or GPL material
is copied.

## What the record holds today

- Four rails — 48 / 24 / 12 / 5 V — with joint load counts derived
  from the actuator map (48 V: 17 joints, 24 V: 9, 12 V: 6; the
  5 V rail carries the 12 XL330 fingers F1–F12, outside the 32 DOF,
  plus logic).
- The recommended pack pick (48 V 20 Ah, ~960 Wh) with its fit status
  **UNPROVEN**: torso_core is 2 mm narrower than the pack. The fit
  gate in [battery-compute-bringup.md](battery-compute-bringup.md)
  decides before anyone orders it.
- Every measured field null, every rail `UNMEASURED`,
  `measured_rails: 0`, `runtime_h_measured: null`. No SI hardware
  has been built or powered, so continuous/peak current, fuse
  ratings, wire gauges and runtime are unknown — not estimated, and
  never borrowed from another robot.

## Filling it in at bring-up (in order)

1. **Rail gate first** (battery-compute-bringup.md gate 3): each buck
   converter alone into a dummy load; record the converter's real
   rating where the docs still say TBD (24 V and 5 V units).
2. **Per-rail measurement**: with joints enabled one bus at a time
   under the staged limits in [safety-bringup.md](safety-bringup.md),
   record continuous and peak current per rail, then set each fuse
   rating and wire gauge from the measured load — in that order,
   never fuse-first from a guess.
3. **Status flip**: a rail becomes `MEASURED` only when all its
   measured fields are filled with date and initials. The validator
   (`tools/validate_api.py` section 25) rejects filled-but-UNMEASURED
   and MEASURED-but-null records, and rejects any runtime figure
   while a rail is still unmeasured.
4. **Runtime last**: `runtime_h_measured` is filled only from a timed
   run on the weighed build. Until then no runtime number is
   published anywhere in this repo.

## What this page does not claim

Nothing here has been run on hardware. The counts are arithmetic on
SI's own joint map; the currents, fuses and runtime that would make
this a budget do not exist yet and are labelled as such.
