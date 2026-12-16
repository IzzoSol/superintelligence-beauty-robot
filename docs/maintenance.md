# Maintenance and fastener records

Status: **PROPOSAL** — no hardware exists yet, so no interval or
procedure here has been run on a real build. This page exists so the
first builder records torque, inspection and wear data from day one,
instead of reconstructing it after the first loose joint. Likeness
stays the first priority; no microphone is part of the model or the
recommended build — do not fit or order one.

The staged shape follows the pattern of the
[Asimov documentation](https://docs.asimov.inc/) as a reference only.
All steps, names and numbers below are this project's own; no Asimov
specifications, dimensions or text are copied, and no endorsement is
claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

Companion docs: [assembly.md](assembly.md) (build order),
[safety.md](safety.md) (stop conditions), [testing.md](testing.md)
(bring-up gates), [parts.md](parts.md) (fastener lines).

## Fastener torque: record, do not invent

No torque table exists for this build, and this page does not invent
one. Fasteners are 18-8 stainless socket heads, M1.6–M4, with
hardened dowel pins Ø3–12 mm (parts.md). For every structural joint:

1. Take the torque from the fastener supplier's table for that screw
   size, limited by the weaker of the two joined materials (for
   example MJF PA12 or plating-grade ABS will limit a joint long
   before the screw does). Never carry a value over from another
   robot, and never use a steel-into-steel value into plastic.
2. Record it in the build log before the shell covers it: joint
   name (as in joints.md), screw size/length, materials joined,
   torque used and its source table, thread-locking compound if any,
   date, builder.
3. Put a witness mark (paint pen line across screw head and parent
   part) on every structural fastener that can be seen without
   removing a shell. A broken witness line is a stop-and-check, not
   a re-tighten-and-forget: find why it moved first.
4. Thread-locking compound only where the joint will not need
   reopening for wiring (assembly.md); record the grade used, since
   the wrong grade in a small M1.6/M2.5 screw can make it
   unremovable without damage.

When enough joints are logged, the recorded values become this
project's own torque table — measured on this build, with sources,
not copied. Until then the table is the log.

## Inspection rhythm (proposal, tighten with evidence)

These are starting points for a first build, not tested intervals.
Shorten any of them the first time an inspection finds something.

- **Before every powered session:** E-stop test (safety.md), witness
  marks intact, no harness visibly pinched at shoulder/elbow/knee,
  battery pack undamaged and not swollen, shells secure.
- **After every fall, impact, or unexpected motion:** power off,
  full witness-mark and harness check, one-joint-at-a-time re-test
  per testing.md Gate 3 before standing again. Log the event even
  if nothing looks broken.
- **Periodic (builder sets the cadence once running, and logs it):**
  bearing play at hip/knee (THK RB 5013 / SKF 7204 BEP lines in
  parts.md), dowel-pin fretting, connector seating on both CAN
  buses and the TTL runs, fuse holders, tendon wear once finger
  tendons are designed (currently undesigned — hands stay
  unpowered), chrome shell and face-shell mounting points.
- **Battery:** follow the pack/BMS supplier instructions over
  anything here; log charge count and any swelling, heat or damage.
  A damaged pack is retired, never charged to see (safety.md).

## Wear parts and spares

- Screws, dowel pins and fuses are consumables: replace, do not
  reuse a screw with a damaged socket or stretched thread, and
  never uprate a fuse to stop it blowing (safety.md).
- A bearing that feels notchy by hand, an actuator with new
  backlash, or a harness with chafed insulation comes out of
  service until replaced; log the joint name and powered hours if
  known so wear rates become data, not anecdotes.
- Likeness parts (face shell, chrome shells, cap, outfit) are
  handled powered down, stored padded, and inspected for cracks at
  mounting points — a cracked shell mount is a falling-part hazard,
  not just a cosmetic flaw.

## Maintenance log format

One entry per session or event: date, builder, powered time,
what was inspected, witness marks found broken (joint names),
torques re-applied and why, parts replaced (exact model token as in
parts.md), falls/impacts, battery notes, and anything that did not
match this page. The log is the evidence that later turns these
proposal intervals into real ones.
