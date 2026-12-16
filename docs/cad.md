# CAD deliverables (PROPOSAL)

Status: **PROPOSAL** — no CAD files exist in this repo yet. This page
is the checklist a CAD pass must satisfy before the made-to-order
parts in [ordering.md](ordering.md) Wave 2 can be quoted. Likeness
stays the first priority; no microphone is part of the model or the
recommended build — do not model a mic mount.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

The staged shape (design files gate fabrication quotes) follows the
pattern of the [Asimov documentation](https://docs.asimov.inc/) as a
reference only. All part names, dimensions and rules below are this
project's own; no Asimov specifications, dimensions or text are
copied, and no endorsement is claimed.

## What must exist per made-to-order part

For every CNC, MJF, SLM, plated-shell and face part named in
[parts.md](parts.md):

1. **STEP file** (structure and anything a machine shop must hold to
   a tolerance) and/or **STL file** (printed shells, covers, face),
   one file per physical part, named after the part as listed in
   parts.md (e.g. `hip_joint`, `thigh_frame`, `upper_arm_frame`,
   `forearm_frame`), with left/right variants as separate files —
   never a mirrored-on-the-fly instruction to the shop.
2. **Material and process on the drawing or filename record**:
   7075-T6 CNC, MJF PA12, SLM 316L, plating-grade ABS with the
   chrome stack, or SLA resin porcelain face, matching the parts.md
   line it fulfils. A file without its material is not quotable.
3. **Mass from the CAD solid**, recorded per part. Per-part masses
   are TBD today (see [parts.md](parts.md)); the CAD pass is where
   structure/shell masses stop being TBD, before anything is cut.
4. **Interface check against the catalogue parts it touches**:
   actuator mounting faces and bolt patterns for the exact model
   tokens in parts.md, bearing seats checked against real bearing
   sizes — notably THK RB 5013 (50 × 80 × 13 mm) against the 70 mm
   `hip_joint` width, and SKF 7204 BEP (20 × 47 × 14 mm) against the
   knee pin. A seat that does not fit its bearing is a redesign, not
   a shop note.
5. **Joint-axis agreement with the sim**: each part's joint axes must
   match [joints.md](joints.md) and the URDF/MJCF exports
   ([urdf-mjcf.md](urdf-mjcf.md)) — same 32 DOF, same names, ankle
   limits from the sheet. If CAD moves an axis, regenerate the
   exports and re-run `scripts/validate_repo.py` in the same change.

## Tolerances — named open, not invented

Already recorded in [decisions.md](decisions.md): MJF PA12 ±0.3 mm,
chrome mating surfaces allow for the 20–50 µm plating stack, knee
pin Ø12 mm, leg pins Ø10–12 mm, finger knuckle pins Ø3 mm. Still
TBD and to be decided in the CAD pass, not guessed here: shaft and
housing fit classes, the CNC tolerance block, gear backlash limits,
shell wall thicknesses and print infill. Write the chosen values
into decisions.md when they are chosen, with the date.

## Likeness shells and face come last

Structure CAD first (it carries the actuators), shells and face
last: they fit over everything else and carry the likeness, so they
are modelled against the finished structure and the reference in
[reference/si01-target-face.md](reference/si01-target-face.md), then
the outfit is fitted over the shells. Shells must clear the full
joint travel in joints.md without contact — check at the limit
poses, not just standing — and must come off for the bench access
[assembly.md](assembly.md) requires; a shell that traps a module
fails this checklist however good it looks.

## Acceptance gate for a CAD drop

- Every Wave 2 line in parts.md maps to at least one named file, or
  is explicitly still missing — no silent gaps.
- `scripts/validate_repo.py` passes (joint set, limits, parts
  agreement, credits, mic-out).
- Per-part CAD masses logged against the mass budget; the ~3.4 kg
  unallocated remainder in parts.md is re-checked, not carried
  forward blind.
- Only then: quote Wave 2 in the order ordering.md sets out.
