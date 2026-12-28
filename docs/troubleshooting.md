# Troubleshooting and fault response

Status: **PROPOSAL** for hardware that does not exist yet. This page
sets the order in which a first builder stops, checks and logs a
fault, so a fault is diagnosed instead of retried. Nothing here is a
claim that a robot has been built, and no error codes, temperature
limits or current thresholds are invented here — supplier fault
codes are recorded verbatim when hardware exists, and limits come
from supplier datasheets ([safety.md](safety.md)). Likeness stays
the first priority; no microphone is part of the model or the
recommended build — do not fit or order one, so there is no audio
path to troubleshoot.

A troubleshooting page is part of the build-doc pattern of the
[Asimov documentation](https://docs.asimov.inc/), used as a
reference only. The checks below are derived from this project's
own gates, buses and rails; no Asimov specifications, dimensions
or text are copied, and no endorsement is claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

## Stop first, diagnose second

Any of these is a stop condition, not a retry prompt
([testing.md](testing.md) Gate 3, [safety.md](safety.md) bench
rules): unexpected noise, heat, smell or swelling; current draw
outside what the session log expects; encoder disagreement;
movement in the wrong direction; a rail voltage outside its
labelled range; smoke. The response is always the same order:

1. E-stop, then DAMP. One person owns the E-stop and does nothing
   else during a powered test.
2. Disconnect the battery if there is smoke, smell, swelling or
   heat. Battery work follows the pack/BMS supplier instructions
   over this doc ([power.md](power.md)).
3. Write down what happened before touching anything else:
   symptom, gate, joint/bus/rail, last command, firmware/config
   version. A fault without a log row did not get diagnosed.
4. Only then work the check order below, powered down wherever
   the check allows it.

Never bypass the E-stop, guard or dead-man to "see if it still
happens", never fit a larger fuse to stop one blowing
([power.md](power.md): a blown fuse is a fault to diagnose), and
never re-run a motion that moved the wrong way until the cause
is found and the joint is re-checked per
[calibration.md](calibration.md).

## Check order: power, bus, calibration, mechanical, software

Work from the wall inward; each layer is cleared before the next
is suspected, mirroring the gate order in [testing.md](testing.md):

1. **Power.** Meter each rail unloaded, then loaded, before
   blaming an actuator ([wiring.md](wiring.md)); a 24 V AK45 or AK60-6 V1.1 on
   the 48 V rail is a destroyed actuator, and a fully charged
   54.6 V pack on the direct AK70/AK80 rail exceeds its 52 V DC
   driver maximum (see power.md gate), so confirm the rail a
   joint is actually wired to against `/api/actuator-map.json`.
   Check the rail fuse, fuse holder and XT60/XT90 seating. Fuse
   and 24 V/5 V converter ratings are still TBD — record what is
   fitted, do not size replacements from another robot.
2. **Bus.** Confirm every device answers at its expected
   ID/address on its bus (`can_lower`, `can_upper`, `ttl_wrist`;
   the 12 finger XL330s sit on `ttl_fingers` via the ROBOTIS U2D2,
   signal only — check the 5 V rail separately). One silent
   joint with healthy neighbours points at that joint's harness,
   connector or ID; a whole silent bus points at termination,
   rail or adapter. CAN bitrate is proposed 1 Mbps on both buses
   and each wrist bus runs through its own Waveshare Bus Servo
   Adapter (A) in USB mode ([wiring.md](wiring.md)) — jumpers left
   in UART mode, or a charge-only USB cable, is a configuration
   fault, not a dead actuator. Same for baud: TTL baud is
   proposed at each servo's factory default (wrist 1,000,000,
   fingers 57,600, [wiring.md](wiring.md)) — a host opened at the
   other bus's rate hears silence from healthy servos.
3. **Calibration.** Wrong direction, offset pose or early/late
   stops: check the joint's zero offset, sign and measured stops
   in the calibration log before changing limits. Most joint
   limits are placeholders, not validated on hardware
   ([joints.md](joints.md)); a placeholder limit is never
   "fixed" by widening it to make a symptom go away. Re-calibrate
   after any actuator swap, fall or broken witness mark
   ([calibration.md](calibration.md)).
4. **Mechanical.** Powered down: witness marks
   ([maintenance.md](maintenance.md)), fastener seating, dowel
   pins, harness pinch points, bearing play. Shells come off for
   diagnosis — chrome covers pinch points and hides heat and
   loose fasteners ([safety.md](safety.md)), so shells go back
   on last, and likeness work happens powered down.
5. **Software / sim.** Reproduce in the simulator first where
   possible: `preflight` and the guard report mode, faults,
   hottest joint and battery, but in the sim those are proxies,
   not sensor readings ([programming.md](programming.md)). A
   guard trip is information, not an obstacle — record which
   threshold tripped; thresholds are user-set and their hardware
   defaults are not yet recorded. Dead-man behaviour (motion
   stops 2 s after commands stop in the sim) must be verified on
   hardware at Gate 3 before standing; if motion continues past
   it, that is a stop condition, not a tuning item.

## Symptom map (starting point, not a diagnosis)

| Symptom | First checks, in order |
|---|---|
| Nothing powers up | Pack state, main switch/E-stop state, rail fuses, rail voltages metered unloaded ([power.md](power.md)) |
| One joint silent | Its rail, connector seating, bus ID vs actuator map, harness continuity |
| Whole bus silent | Rail, CAN termination (power-off CAN_H–CAN_L must read ~60 ohm: ~120 = one 120 ohm terminator missing, ~40 = a third fitted, open = none/break; [wiring.md](wiring.md)) / TTL adapter, CAN bitrate (proposed 1 Mbps both buses), TTL baud mismatch (wrist 1,000,000 / fingers 57,600) or wrist adapter jumpers/cable (USB mode, [wiring.md](wiring.md)) |
| Joint moves wrong way | Stop; sign check and zero offset in calibration log; do not re-command until cleared |
| Joint stops early / hits a stop | Measured stops vs placeholder limits; mechanical obstruction, shells off |
| Fuse blows | Diagnose the rail load and wiring; never uprate the fuse ([maintenance.md](maintenance.md)) |
| Heat, smell, swelling, smoke | E-stop, disconnect battery, log, supplier instructions; no retry |
| Guard refuses motion | Which threshold tripped (fault / temperature / battery); fix the cause, not the threshold |
| Motion continues after commands stop | Dead-man fault: E-stop, log, do not proceed to standing until Gate 3 dead-man check passes |
| Pose drifted after a fall or swap | Witness marks, then full re-calibration of affected joints |

## Fault log format

One row per fault, kept with the maintenance log
([maintenance.md](maintenance.md)): date, builder, gate, joint /
bus / rail, symptom in plain words, supplier fault code verbatim
if one exists, last command, rail voltages and draw if measured,
cause found (or "not found — parked"), fix applied, re-test gate
passed before motion resumed. "Not found" faults stay parked:
the affected joint or bus does not return to motion on hope.

## Open items (not decided here)

- Supplier fault-code tables per actuator model: recorded from
  datasheets once parts are ordered, not invented here.
- Per-actuator thermal limits and guard hardware defaults:
  open in [safety.md](safety.md).
- Wrist-adapter current/temperature limits (unpublished; measured
  at Gate 2), fuse table and 24 V/5 V converter ratings: TBD in
  [wiring.md](wiring.md) and (CAN bitrate is proposed
  1 Mbps both buses there, verified at Gate 2)
  [power.md](power.md); several checks above lock only when
  those do.
- Ankle linkage and finger tendon routing are undesigned
  ([assembly.md](assembly.md)); their fault modes get written
  when the mechanisms exist, not before.
