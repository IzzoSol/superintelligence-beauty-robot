# Control software — from sim verbs to hardware

Status: **PROPOSAL** for hardware that does not exist yet; **SIM** for
what runs today. This page names the software layers a first builder
must write (or adopt) before any powered joint moves, and the order
they are allowed to come alive in. It invents no control rates, gains,
latencies or protocol details — those come from the actuator supplier
documentation and from measurements recorded at the
[testing.md](testing.md) gates. Likeness stays the first priority; no
microphone is part of the model or the recommended build — do not fit
or order one, so there is no audio input layer to write.

A layered software page is part of the build-doc pattern of the
[Asimov documentation](https://docs.asimov.inc/), used as a reference
only. The layers below are derived from this project's own sim verbs,
buses and gates; no Asimov specifications, dimensions or text are
copied, and no endorsement is claimed.

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo
([@tetsuoai](https://x.com/tetsuoai)); AgenC
([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited.

## What exists today (SIM)

The browser sim and its MCP server already expose the verb surface
the hardware stack must preserve ([programming.md](programming.md),
[mcp.md](mcp.md)): `preflight`, `set_guard`, mode verbs
(damp / stand / balance), `set_velocity`, `set_joints`, `set_pose`,
`play_sequence`, `kick`, `stop`, plus a 2 s dead-man that zeroes held
velocity. In the sim, health fields are labelled proxies, not sensor
readings. The hardware stack's job is to keep those names and
refusal semantics while replacing every proxy with a measured value —
never to keep a proxy and call it telemetry.

## Proposed layers (bottom up)

1. **Bus drivers.** One driver per bus in the actuator map
   ([wiring.md](wiring.md)): `can_lower`, `can_upper`, `ttl_wrist`,
   and the finger bus once its adapter is decided (still TBD). A
   driver owns exactly three things: send a target, read back state,
   report a bus fault. It knows joint names and bus IDs from
   `actuator-map.json` and limits from `joints.json` — both generated
   files, never hand-copied constants. CAN bitrate and the TTL
   adapter choice stay TBD until the wiring decision is made; the
   driver is where that decision lands, not in callers.
2. **Joint layer.** The only place calibration lives: zero offsets
   and sign checks from [calibration.md](calibration.md), applied
   between "joint angle in radians" and "actuator target". It
   rejects out-of-limit targets whole, exactly as sim `set_joints`
   does — never silently clamps. Placeholder limits stay labelled
   placeholder until measured stops replace them.
3. **Safety layer.** E-stop state, DAMP, the 2 s dead-man and the
   user-owned guard, with the same semantics as the sim: while the
   guard is enabled and tripped, motion verbs refuse and velocity
   zeroes; damp/stand always stay allowed ([safety.md](safety.md)).
   This layer must be able to refuse motion even if every layer
   above it is buggy or disconnected — if the operator link dies,
   the dead-man, not the operator, stops her. Guard thresholds are
   recorded from supplier datasheets once parts are ordered; none
   are invented here.
4. **Mode / gait layer.** damp, stand, balance and held velocity,
   in that bring-up order. Balance and walking are not first-light
   features: they come after the standing gate in
   [testing.md](testing.md), and any gait controller is validated
   against the URDF/MJCF model ([urdf-mjcf.md](urdf-mjcf.md))
   before it drives hardware. Sim velocity caps (0.4 m/s walk,
   1.6 m/s run) are sim numbers, not hardware promises.
5. **Operator layer.** The MCP/API surface builders already use
   against the sim, pointed at hardware only through the layers
   above. `preflight` must report measured health (faults, hottest
   joint, battery) with a timestamp, refuse without live state, and
   send no motion — the same contract as the sim, with real inputs.

## Bring-up order for software

Software follows the hardware gates, never leads them:

- Gate 0 (repo checks): `scripts/validate_repo.py` green; generated
  files regenerated, not edited by hand.
- Bench gate: bus drivers talk to one unloaded actuator at a time;
  ID, direction and readback verified against the actuator map.
- One-joint gate: joint layer + safety layer live for a single
  supported joint; E-stop, DAMP and dead-man each proven to stop it
  before a second joint is enabled.
- Standing gate: mode layer stand only, tethered/supported per
  [safety.md](safety.md); balance and velocity stay disabled in
  config until their own gate passes.
- Every layer logs: timestamp, verb, joint/bus, target, readback,
  guard/E-stop state, firmware/config version — the same fields the
  fault log in [troubleshooting.md](troubleshooting.md) asks for, so
  a fault can be replayed from logs instead of memory.

## Rules that do not bend

- No layer above the safety layer can bypass it: no debug flag, no
  "temporary" direct-to-driver motion path in a build that can power
  a joint. Bench tools that move one actuator run under the same
  E-stop and dead-man.
- Generated data is the single source: joint names, limits, bus IDs
  and actuator assignments come from `joints.json` /
  `actuator-map.json` at runtime or build time. A hand-typed copy in
  firmware is a defect, however convenient.
- Version everything that can move her: firmware, config (including
  calibration offsets and guard thresholds) and this doc's gate
  state are recorded together in the session log. "It worked
  yesterday" without versions is not a diagnosis.
- Unknown stays unknown: a stale or missing sensor reading is
  reported as stale/missing and fails preflight; it is never filled
  in with the last good value or a sim proxy.

## Still TBD (named, not invented)

Controller/compute board choice, CAN bitrate, TTL adapter for the
wrist and finger buses, control-loop rates and gains, gait/balance
controller design, telemetry transport, and firmware update
mechanism. Each lands as a dated entry in
[decisions.md](decisions.md) when decided, with the measurement or
datasheet that decided it.
