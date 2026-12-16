# Locomotion training plan (PROPOSAL — nothing trained, no hardware)

Super Intelligence Beauty (SI-01), character created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)). Likeness is priority #1 and is
not affected by this page. No microphone anywhere in the design — mic
is out, and no audio signal is a policy input.

Today the Drive view is a kinematic SIM with procedural gait and leg IK
([gait.md](gait.md)); there is no balance controller and no trained
policy. This page is the plan for earning one, in our own words and
code. Reference pattern only: the locomotion-training chapters at
[docs.asimov.inc](https://docs.asimov.inc/) (deployable-observation
actor, privileged critic, delay/jitter validation before hardware) —
no Asimov code, weights, dimensions or text copied; their software is
GPL-2.0 and hardware CERN-OHL-S-2.0, this repo is Apache-2.0.

## Blocked until these exist

Training on today's skeleton would teach the wrong robot. Do not start
until, in order:

1. Measured CAD: joint origins, link lengths, meshes, and mass/inertia
   per link in the URDF/MJCF (today: placeholder proportions, no
   `<inertial>` blocks — see [cad-urdf.md](cad-urdf.md)).
2. Real joint limits and effort/velocity ratings replacing the
   placeholder limits in `/api/joints.json` (ankle limits excepted,
   they come from the CAD sheet).
3. Actuator model from bench measurement: torque/speed curve, gear
   backlash, bus update rate and latency per joint group, recorded
   during [safety-bringup.md](safety-bringup.md) Stage 1.
4. A frozen command/state interface in the hardware SDK
   ([sdk-proposal.md](sdk-proposal.md)): timestamped joint state,
   one safety arbiter, hardware E-stop independent of software.

## What the policy controls

First policy: legs + waist only — 15 of the 32 DOF (per leg: hip
pitch/roll/yaw, knee, ankle pitch/roll = 6; both legs 12; waist
yaw/pitch/roll 3). Neck, shoulders, elbows and wrists stay on the
existing pose/gesture path, held at a recorded neutral pose during
training so arm mass is in the model but arm motion is not a variable.
Full-body coordination is a later policy, not the first one.

Command space matches the SIM caps a builder already knows
([gait.md](gait.md)): forward/back `vx` within ±0.4 m/s and turn
`vyaw` within ±0.8 rad/s. Sideways `vy` is not supported by the gait
and is not a training command until a hardware decision adds it.
Run mode (1.6 m/s) is a SIM feature; the recommended actuators suit
slow walking and posing, so running is not a training target.

## Actor observations: deployable signals only

The actor may only see signals the real robot can produce at run time,
sampled the way the real buses deliver them:

| Signal | Source on SI-01 |
|---|---|
| Base angular velocity (3) | BNO085 IMU in torso |
| Projected gravity (3) | BNO085 orientation — no ground-truth pose |
| Command `vx`, `vyaw` (2) | SDK `set_velocity`, clamped to gait caps |
| Leg + waist joint positions (15) | actuator / AS5047P encoders |
| Leg + waist joint velocities (15) | derived from encoder samples, same filter as hardware |
| Previous action (15) | policy's own last output |

The MJCF skeleton (`/api/si01.xml`) now carries exactly this sensor
set (15 leg+waist joint pos/vel + torso IMU site), enforced by
`tools/validate_api.py`, so the first training config starts from the
deployable set rather than simulator truth.

Explicitly excluded from the actor: base linear velocity (no sensor
measures it), foot contact / foot height / contact forces (no foot
sensors in the current BOM — adding them is an open decision, and
until then the actor must not depend on them), camera frames, and any
simulator ground truth. If a signal cannot be produced on hardware
with the same timing and noise, it does not go in the actor.

## Critic: privileged, training only

The critic may additionally see simulator-only truth — base linear
velocity, foot height, foot air time, contact state and contact
forces, true centre-of-mass state — because the critic never ships.
Anything the critic uses that the actor cannot see must be listed in
the training config, so the gap is auditable rather than accidental.

## Rewards and randomisation (weights TBD, measured not guessed)

Reward terms to tune, in plain terms: track commanded `vx`/`vyaw`;
stay upright with pelvis height near the gait crouch; clear the ground
with the swing foot; penalise joint-limit hits, torque/current proxy,
action jitter, and left/right asymmetry. No weights are published
here because none have been run — weights land with the first
training receipt, not before.

Randomise only what bench measurement shows actually varies: link
mass and centre-of-mass offset within CAD tolerance, joint friction
and backlash within measured range, IMU noise/bias from the BNO085
datasheet and bench logs, floor friction, and — critically — state
delay and jitter per bus group, injected at the sampling layer so the
policy learns on stale, reordered state the way hardware delivers it.
Randomisation ranges come from those measurements; invented ranges
are labelled TBD in the config until measured.

## Validation ladder (no step skippable)

1. **Sim metrics**: velocity-tracking error, fall rate, foot-clearance
   and torque-proxy distributions over a fixed command grid, recorded
   with config + seed + model revision. A single good episode is not
   evidence.
2. **Processor-in-the-loop**: the exact deployment code path runs
   against the simulator with injected delay/jitter and dropped/
   reordered state packets; startup from the recorded neutral pose
   must settle without oscillation before any hardware test.
3. **Hardware, gantry throughout**: only inside
   [safety-bringup.md](safety-bringup.md) Stage 4 — hardware E-stop
   tested, dead-man held, one limit at a time, calibration record
   filled from measurement. First hardware goal is stand/balance in
   place, then slow forward walk; turning and backward walking are
   separate gates.
4. **Receipt per gate**: date, model/policy revision, config hash,
   measured numbers, failures kept. No gate is "passed" by assertion.

## What this page does not claim

No policy has been trained, no simulator beyond the Drive SIM and the
skeleton MJCF has been run, and no hardware exists. Network size,
control rate, reward weights, randomisation ranges and pass
thresholds are all TBD until the blockers above clear and a first
training run produces numbers worth publishing.
