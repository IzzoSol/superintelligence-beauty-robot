# Simulation and locomotion training

Status: **PROPOSAL** for any trained policy; **SIM** for what runs
today. No locomotion policy has been trained for this robot, no
hardware exists to deploy one to, and nothing on this page is a
training result. It names what must be true before training means
anything, so a first builder does not train against invented numbers
and then trust the result. Likeness stays the first priority; no
microphone is part of the model or the recommended build — do not
fit or order one, so there is no audio observation to train on.

A training section is part of the build-doc pattern of the
[Asimov documentation](https://docs.asimov.inc/), used as a
reference only. Their simulator, environment and policy choices are
theirs; nothing here adopts them automatically, and no Asimov
specifications, dimensions, rewards or text are copied. Check the
licence of any simulator or training framework before building on
it, and record the choice in [decisions.md](decisions.md).

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

Companion pages: [urdf-mjcf.md](urdf-mjcf.md) (the models),
[gait.md](gait.md) (today's procedural gait and velocity caps),
[software.md](software.md) (the layers a policy would sit inside),
[calibration.md](calibration.md) (measured limits),
[testing.md](testing.md) (the gates before hardware motion),
[safety.md](safety.md) (E-stop, fall radius, bench rules).

## What exists today (SIM)

- A **kinematic** browser drive sim: procedural gait with leg IK,
  no balance controller, no rigid-body dynamics for the robot
  herself (see [gait.md](gait.md)). It proves the look and the verb
  surface, not that she can stand.
- Generated URDF and MuJoCo MJCF models (33 links, 32 joints) from
  `joints.json` — see [urdf-mjcf.md](urdf-mjcf.md). Joint limits
  are placeholders except the ankles; segment lengths other than
  thigh/shin/ankle height, all masses (normalised to the ~32 kg
  parts-list estimate), box inertias, and the 50 N·m effort /
  2.0 rad/s velocity caps are PROPOSAL values for simulation
  bring-up, not hardware ratings.

Training on those placeholder values would produce a policy for a
robot that does not exist. That is allowed as a pipeline smoke
test — labelled SIM, never quoted as walking ability.

## Prerequisites before training means anything

Each item replaces a placeholder with a measured or datasheet
value, recorded with its source and date:

1. **Mass and inertia per link** — from the CAD pass
   ([cad.md](cad.md)) and confirmed by weighing parts at receiving
   ([ordering.md](ordering.md)), replacing the normalised estimate.
2. **Real joint limits** — measured mechanical stops minus the
   software-limit margin from [calibration.md](calibration.md),
   replacing every placeholder limit. Ankle sheet limits stay as
   they are until measured stops confirm them.
3. **Actuator model per joint** — continuous and peak torque,
   velocity under load, backlash and thermal derating for the
   mapped actuator ([actuator-map.json](../public/api/actuator-map.json)),
   from supplier documentation and bench measurement. The flat
   50 N·m / 2.0 rad/s caps in the models today are not this.
4. **Contact model** — foot geometry as built (heeled chrome
   boots are the likeness; what actually touches the floor is a
   design decision), floor friction measured on the intended
   surface, not assumed.
5. **Sensor model** — IMU and encoder noise, latency and update
   rates as measured once the controller board is chosen
   ([software.md](software.md) lists these as TBD). A policy
   trained on perfect, instant state will not survive real sensors.
6. **Ankle linkage and finger tendons** — both still undesigned.
   Until the ankle linkage exists, its 2-DOF behaviour in sim is a
   guess; fingers stay out of locomotion training entirely.

## Observation and action contract

Whatever is trained must plug into the layers in
[software.md](software.md), not around them:

- **Actions** are joint targets (or velocity commands) for the
  32 DOF, checked by the joint/calibration layer and refusable by
  the safety layer. A policy never writes to a bus driver
  directly; there is no training-only bypass path.
- **Observations** are only what the hardware can actually report:
  joint positions/velocities, IMU orientation, commanded velocity,
  and contact or load signals if the built hardware provides them.
  No simulator-only ground truth (exact centre of mass, exact
  contact forces) unless the same quantity is measurable on the
  robot.
- **Velocity commands** respect the gait caps already published:
  walk `vx` within ±0.4 m/s, turn within ±0.8 rad/s
  ([gait.md](gait.md)). Run mode (1.6 m/s) is a simulation feature;
  the recommended actuators suit slow walking and posing, so no
  hardware policy is trained or deployed for running.
- **Dead-man and guard still apply**: the 2 s dead-man stop and
  the operator guard from the sim verb contract wrap any policy
  exactly as they wrap a human operator.

## Reward terms (categories, not weights)

No reward weights exist yet, and none are invented here. When
training starts, the terms to weigh against each other are:

- velocity tracking toward the commanded `vx` / `vyaw`;
- staying upright and at standing height, pelvis sway bounded;
- foot clearance and clean touchdown (no toe drag, no stomping);
- penalties for approaching joint limits, exceeding continuous
  torque, and joint-velocity or action-rate spikes (smoothness);
- penalties for self-collision and for shell/outfit contact —
  likeness parts are not bumpers;
- energy use, once a real power model exists ([power.md](power.md)).

Every weight, once chosen, is recorded with the training run that
used it. A reward curve is not evidence she can walk; only the
gates below are.

## Curriculum and domain variation

Planned order, each stage gated on the previous one in sim:

1. **Stand** — hold standing pose under small pushes and sensor
   noise.
2. **Balance / weight shift** — shift over one foot and back,
   matching the sway the procedural gait already uses as a
   reference shape, not as a target to copy blindly.
3. **Walk** — straight-line walking up to the 0.4 m/s cap, then
   turning within the ±0.8 rad/s cap, then stop-and-stand.

Domain variation (randomising mass, friction, latency, sensor
noise during training) uses ranges taken from measured variance
once hardware exists. Until then any range is a guess and must be
labelled as one in the run record; wide invented ranges can train
a policy that is robust to the wrong robot.

## Evaluation and sim-to-real gates

- **In sim**: report, per policy version, fall rate over a stated
  number of episodes, velocity-tracking error, peak joint torque
  vs the actuator model, and the exact model/reward/seed set used.
  Counts are countable and dated, never rounded claims.
- **Before hardware**: the policy is frozen and versioned with the
  firmware, calibration offsets and guard thresholds it was tested
  with ([software.md](software.md) versioning rule).
- **On hardware**: a trained policy earns motion only through
  [testing.md](testing.md) — one joint, then standing (tethered /
  supported, E-stop owner named, fall radius clear per
  [safety.md](safety.md)), then walking. A policy that passed in
  sim skips no gate.
- **Failure record**: every fall, refusal and E-stop during policy
  testing goes in the fault log format from
  [troubleshooting.md](troubleshooting.md), tied to the policy
  version, so a bad policy is retired on evidence.

## Still TBD (named, not invented)

Simulator/training-framework choice and its licence, control rate
the policy runs at, observation list final form, reward weights,
domain-variation ranges, actuator/contact/sensor models above, and
the compute the policy runs on. Each lands as a dated entry in
[decisions.md](decisions.md) when decided, with the measurement or
datasheet that decided it.
