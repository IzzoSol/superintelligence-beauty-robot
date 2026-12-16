# Power: pack, rails and budget (PROPOSAL)

Status: **PROPOSAL** for hardware that does not exist yet. Nothing here
has been powered, charged or measured. Likeness stays the first
priority; no microphone is part of the model or the recommended
build — do not fit or order one.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

The staged power bring-up pattern follows the
[Asimov documentation](https://docs.asimov.inc/) as a reference only.
All assignments, names and numbers below are this project's own; no
Asimov specifications, dimensions or text are copied, and no
endorsement is claimed.

## What is specified today

From [parts.md](parts.md) and [wiring.md](wiring.md) — the only power
numbers this project currently states:

| Item | Stated spec | Status |
|---|---|---|
| Battery pack | 48 V 20 Ah Li-ion 18650 13S6P, ~960 Wh, built-in BMS with CAN, 4 kg | Pending supplier quote |
| Charger | 54.6 V Li-ion, 5–10 A | Generic, no listing verified |
| 48 V rail (direct) | AK80-6 ×8, AK70-10 ×3, AK60-6 ×6 (17 actuators) | PROPOSAL |
| 24 V rail (48→24 V buck) | AK45-10 ×9 | Converter generic, rating TBD |
| 12 V rail (48→12 V buck) | ST3215 ×6 wrists; converter stated 10 A / 120 W | PROPOSAL |
| 5 V rail (DC-DC) | XL330 ×12 fingers + logic | Converter generic, rating TBD |
| Distribution | Studica Power Control Panel, main switch + E-stop, fuse per rail, 12–16 AWG silicone wire, XT60/XT90 | PROPOSAL |

## What is NOT known — do not invent it

- **No load numbers exist.** No actuator current draw (idle, holding,
  moving, stall), no compute draw, and no converter efficiency has
  been measured or quoted from a datasheet in this repo. Any runtime
  figure quoted before those exist would be made up.
- **Runtime is a formula until measured:** usable hours ≈
  (pack Wh × usable fraction) ÷ average load W. The pack states
  ~960 Wh; the usable fraction is set by the BMS limits and the
  guard's `min_battery_pct` (see [programming.md](programming.md)),
  and average load W is TBD per mode (stand / balance / walk).
  Record all three measured inputs in the build log before publishing
  any hours figure.
- **Charge time is likewise a formula:** hours ≈ 20 Ah ÷ charger A,
  before taper and losses — i.e. the stated 5–10 A charger range
  bounds it at roughly 2–4 h ideal, longer in practice. The locked
  charger model and its real charge curve replace this estimate.
- **Fuse ratings are TBD.** Size each rail fuse from the measured
  continuous + peak draw of that rail and the wire gauge actually
  fitted, below the weakest item on the rail; record rating, wire
  gauge and measured draw together in the log. A blown fuse is a
  fault to diagnose ([safety.md](safety.md)), never a reason to fit a
  larger one.
- **24 V and 5 V converter ratings are TBD** (generic lines in
  parts.md). They are sized only after the AK45 and XL330/logic loads
  are measured; the 12 V converter's stated 10 A / 120 W ceiling is
  the one hard limit already on paper — wrist load must be verified
  under it at Gate 2/3 in [testing.md](testing.md).

## Rules

1. Verify each rail with a meter, unloaded then loaded, before
   connecting actuators ([wiring.md](wiring.md)). A 24 V AK45 on the
   48 V rail is a destroyed actuator.
2. The E-stop cuts actuator power, not just software state, and is
   tested at every gate ([safety.md](safety.md)); its category/rating
   and latching behaviour are still open supplier decisions.
3. Battery work follows the pack/BMS supplier instructions over this
   doc: inspect for damage or swelling before first charge
   ([ordering.md](ordering.md)), never charge unattended, and treat
   any swelling, smell or heat as a stop condition.
4. Log every power session: date, pack state of charge in/out, rail
   voltages, measured draw per rail per mode, fuse/converter changes,
   faults. That log is what turns the TBDs above into locked numbers;
   when it does, update this doc and parts.md in the same change and
   re-run `scripts/validate_repo.py`.
5. The sim battery/guard behaviour (`min_battery_pct`, preflight
   battery proxy) is SIM today; on hardware the same thresholds must
   read the real BMS state over its CAN link — the mapping from BMS
   state to guard input is undesigned and must not be faked.

## Open decisions

Pack quote and final chemistry/capacity lock, charger model, 24 V/5 V
converter ratings, fuse table, E-stop rating, BMS-to-guard mapping,
and per-mode load measurements. Until they close, every power figure
beyond the table above is PROPOSAL or TBD — labelled as such wherever
it appears.
