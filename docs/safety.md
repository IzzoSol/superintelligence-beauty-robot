# Safety

Status: **PROPOSAL** — no hardware exists yet, so nothing here is a
tested procedure or a safety certification. It is the checklist a
builder works through before and during first power-on, written so
the stop conditions exist before the robot can move. Likeness stays
the first priority; no microphone is part of the model or the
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
[wiring.md](wiring.md) (buses and rails),
[testing.md](testing.md) (bring-up gates).

## Hazards this design carries

- **Fall.** A standing humanoid that loses balance falls with its
  full mass (~32 kg estimated, ~35 kg with outfit — parts.md) from standing height. Nobody stands
  inside the fall radius (her height in every direction) while she
  is powered and unsupported, and first standing tests use a tether
  or gantry that can catch the full mass.
- **Pinch and crush.** 32 powered joints plus 12 finger actuators
  close gaps at knees, elbows, waist, neck and fingers. Hands stay
  out of joint gaps whenever a bus is powered, including during
  zero/calibration — use a tool, not fingers, to nudge a limb.
- **Battery.** The pack is the largest stored-energy item in the
  build. Charge it only with its matched charger, on a
  non-flammable surface, attended; a swollen, punctured or hot pack
  is retired, never charged "to see". Follow the pack and BMS
  supplier instructions over anything written here.
- **Heat.** Actuators under stall or repeated load heat up before
  they fail. A joint too hot to keep a hand on is a stop condition,
  not a data point to push past.
- **Unexpected motion.** A wrong bus ID, a stale command, or a
  reconnect can move a joint nobody asked to move. That is why IDs
  are set on the bench one actuator at a time (see wiring.md) and
  why the dead-man exists.

## Controls already in the design

- **Main switch and E-stop** on the power control panel (see
  parts.md): the E-stop must cut actuator power, not just send a
  software stop. Test it at every gate in testing.md before any
  motion test — press it, confirm the rails are dead, then reset.
- **Fuses** on the harness rails (see build-it.md): a blown fuse is
  replaced only after the cause is found, never uprated to stop it
  blowing.
- **Dead-man (SIM today, required on hardware):** motion stops 2 s
  after the last bridge command. On hardware the same rule must
  hold if the link drops — silence means stop, never "keep going".
- **Guard (SIM today, off by default):** user-set temperature,
  battery and fault thresholds that refuse motion verbs while
  tripped. On hardware, set thresholds before first standing tests;
  `damp`/`stand` staying allowed is deliberate, so a tripped guard
  never traps her mid-fall.
- **Joint limits:** `set_joints` rejects out-of-limit targets rather
  than clamping them, in sim and as the required hardware behaviour.
  Placeholder limits (everything except the ankles) are not safe
  travel ranges — treat first motion as limit-finding at low speed,
  one joint at a time, per testing.md.

## Bench rules

1. One person owns the E-stop during any powered test; that person
   does nothing else.
2. Power comes up in the testing.md gate order — rails with no
   actuators, then one joint, then a limb, then standing. Skipping
   a gate voids the checks before it.
3. Shells and outfit go on last (assembly.md): chrome covers pinch
   points and hides heat and loose fasteners, so they are fitted
   only after one-joint testing passes.
4. Any smoke, smell, swelling, unexpected motion, or rail voltage
   outside its labelled range: E-stop, disconnect the battery, and
   write down what happened before touching anything else.
5. Nobody — builder, visitor, or pet — inside the fall radius while
   she is powered and unsupported. Ever. Likeness work (face shell,
   cap, outfit) happens powered down.

## Open items (not decided here)

- E-stop category/rating and whether it latches are supplier and
  builder decisions; the panel choice is in parts.md, its rating is
  not yet recorded.
- Tether/gantry design for first standing tests: undesigned.
- Thermal limits per actuator: supplier datasheet values to be
  recorded in the guard defaults once parts are ordered; none are
  invented here.
- Battery chemistry, capacity and charger are open decisions in
  decisions.md; this doc sets handling rules, not the choice.
