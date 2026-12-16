# Ordering the parts (PROPOSAL)

Status: **PROPOSAL** for hardware that does not exist yet. Nothing on
this page has been ordered, quoted or received. Likeness stays the
first priority; no microphone is part of the model or the recommended
build — do not order one.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

The staged shape (quote first, order in waves, inspect on arrival
before assembly) follows the pattern of the
[Asimov documentation](https://docs.asimov.inc/) as a reference only.
All steps, names and numbers below are this project's own; no Asimov
specifications, dimensions or text are copied, and no endorsement is
claimed.

Source of truth: [parts.md](parts.md) and its machine-readable
`parts.json` / `parts.csv` — 35 part lines, quantities summing to
130. Order from the CSV, not from memory, and regenerate it after any
parts edit. **No prices are published in this repo.** Record quotes
and invoices in your own build log, with the date and supplier; a
price without a date is not a fact a later builder can use.

## Wave 0 — quote before anything else

Two of the 35 lines are marked *Pending supplier quote* and gate the
whole build, because both sit on the critical path of
[assembly.md](assembly.md):

- **THK RB 5013 hip bearings ×6** — Stage 1 cannot start without
  them, and a substitute changes the hip structure dimensions.
- **48 V 20 Ah battery pack ×1** — every rail in
  [wiring.md](wiring.md) hangs off this pack. Confirm chemistry,
  BMS behaviour, connector and charger pairing in the quote, and
  check the carrier's lithium shipping rules for your address before
  paying; a pack that cannot legally ship to you is not sourced.

Five further lines are generic with no specific listing verified
(eye LED/display, 54.6 V charger, 48→24 V and 5 V converters, wire
and connectors). Pick a specific listing for each, record it in the
build log, and only then treat the line as orderable. The 48→24 V
converter in particular must be rated for the AK45 actuators it
feeds — see the rail rules in [wiring.md](wiring.md); do not guess
its current rating.

## Wave 1 — catalogue parts

Actuators, bearings, servos, compute, IMU, encoders, cameras,
fasteners and power hardware are catalogue items with named
suppliers in [parts.md](parts.md). Order these once Wave 0 quotes
are in hand, so a failed quote can still change the design before
money is spent around it.

- Buy actuators by exact model token (AK80-6 KV100 ×8, AK45-10 KV75
  ×9, AK70-10 KV100 ×3, AK60-6 V1.1 KV140 ×6, ST3215 ×6, XL330 ×12).
  `scripts/validate_repo.py` checks these counts against the
  actuator map; if a supplier substitutes a variant, update
  `parts.json` first and re-run the validator — do not just accept
  the box.
- Proposal, not a requirement: one spare per actuator model. A
  single dead unit otherwise stalls a whole module, and bench
  ID-setting in [assembly.md](assembly.md) Stage 0 is where a dead
  unit is found.
- Fasteners and dowel pins are cheap and easy to lose; order above
  the listed quantity and record the sizes actually used.

## Wave 2 — made-to-order parts (gated on CAD)

CNC structure, MJF/SLM printed parts, chrome-plated shells, the
porcelain face and the outfit are services, not catalogue items.
**CAD files (STEP/STL per part) do not exist yet** — see [cad.md](cad.md) for the deliverables checklist that gates this wave, so none of these
can be quoted or ordered today — a service quote without a file is
a guess. When CAD lands: quote structure first (it carries the
actuators), shells and face last (likeness work, and they fit over
everything else), outfit after the shells it must fit.

## On arrival — receiving inspection

Before anything reaches the bench, per delivery:

1. Count against the CSV line and photograph the labels. Record
   supplier, date, quantity and any substitution in the build log.
2. Actuators: label each with its joint name from
   [wiring.md](wiring.md) immediately, left/right pairs kept
   separate. Set bus IDs one at a time on the bench, never with two
   unconfigured units on one bus.
3. Weigh each module's parts as they arrive and log the numbers
   against the mass budget in [parts.md](parts.md) — per-part
   masses are TBD today, and receiving is when they stop being TBD.
4. Battery: inspect for damage or swelling before first charge, and
   charge only with the paired 54.6 V charger. A damaged pack is a
   return, not a repair (see [safety.md](safety.md)).
5. Anything wrong, substituted or damaged goes back before assembly
   starts; a wrong part fitted anyway becomes a redesign later.

## What is not orderable yet

- Machined/printed structure and shells — no CAD files exist.
- The XL330 finger-bus adapter and TTL wrist board — still TBD in
  [wiring.md](wiring.md); hands stay unpowered until tendon routing
  is designed.
- The E-stop — rating and latching type are open items in
  [safety.md](safety.md); do not order a guess for a safety part.
