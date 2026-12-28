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
   and `ttl_fingers` (ROBOTIS U2D2, signal only — servo power comes
   from the 5 V rail). A
   driver owns exactly three things: send a target, read back state,
   report a bus fault. It knows joint names and bus IDs from
   `actuator-map.json` and limits from `joints.json` — both generated
   files, never hand-copied constants. CAN bitrate is proposed
   1 Mbps on both buses (`bitrate_bps` in the actuator map,
   [wiring.md](wiring.md)); the wrist bus is 2 × Waveshare Bus
   Servo Adapter (A) in USB mode, one per wrist. TTL baud is
   proposed at each servo's factory default — wrist 1,000,000,
   fingers 57,600 (`baud` per bus in the actuator map,
   [wiring.md](wiring.md)) — so drivers open ports at those rates
   and never rewrite a servo's EEPROM baud at startup. The driver is
   where those
   values land, not in callers.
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
   Controller watchdog: Controller watchdog reference (PROPOSAL): the 2 s dead-man stops held velocity when bridge commands stop arriving, but no surface states what happens if the Jetson control process itself hangs, crashes or stops scheduling while actuator targets are live, so the joints could hold their last commanded target or torque indefinitely with nobody able to command a stop short of the E-stop. Fit and record an independent watchdog — a hardware timer, supervisor controller, or supplier-documented actuator command timeout — fed by a heartbeat from the control loop, never by the same hung process it guards; drive enable stays off from power-on until the heartbeat is running and preflight passes. On a recorded watchdog timeout the watchdog removes drive enable or forces DAMP, latches the fault, and motion never auto-resumes when the heartbeat returns: restart is deliberate, after the cause is logged. Prove before standing tests, on the bench with one joint powered, by killing and by hanging the control process and measuring that drive enable drops within the recorded timeout both times, with the method and result in the build log. Watchdog part or method, heartbeat source and timeout TBD, none invented.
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

Controller/compute board choice, TTL board for the
wrist bus (the finger bus adapter is the named ROBOTIS U2D2),
control-loop rates and gains, gait/balance
controller design, telemetry transport, and firmware update
mechanism. Each lands as a dated entry in
[decisions.md](decisions.md) when decided, with the measurement or
datasheet that decided it.

- Camera privacy / recording: Camera privacy / recording reference (PROPOSAL): 2 × OV2735 USB cameras sit behind her eyes and there is no microphone, but no surface states when the cameras may capture, whether frames are stored or streamed, who can see them, or how long they are kept, so a builder could record or stream people in the room — including visitors who never agreed — with no visible sign it is happening. Until a recorded camera rule exists, the cameras stay off by default and capture only when an operator deliberately enables them for a stated purpose; any recording or streaming needs a visible indicator a person in front of her can see, notice to everyone in view and their agreement before capture starts, and no audio ever (mic out). Frames stay on the robot unless a recorded transfer rule names the destination; access is limited to named people, footage is kept only for a recorded retention period and then deleted, and a person recorded can ask for their footage to be deleted. Record before Gate 4 standing tests: permitted purposes, indicator method, notice and agreement method, storage location, transfer destinations, who may access, retention period and deletion method. Prove on the bench before Gate 4: cameras off at power-on, indicator on whenever capturing, capture stops when disabled, and a test clip is found, access-checked and deleted, with method and result in the build log. Indicator method, notice and agreement method, storage and transfer, access list and retention TBD, none invented.

- Control-channel access: Control-channel access reference (PROPOSAL): the sim bridge binds 127.0.0.1:8765 (localhost only) and the drive page connects to it with ?bridge=1, but localhost binding is not authentication — no surface stated who may connect to the control channel or command motion, so any local process could impersonate the drive page or replace it, and a web page in the operator's browser could try to reach the bridge, and the same gap carried to hardware would let anyone on the robot's network command a 32 kg robot. Until a recorded access rule exists, the bridge accepts browser connections only from the project's own drive-page origin and local development origins, rejects every other browser origin, and is never exposed beyond localhost — no port forwarding, no tunnel, no binding to a LAN or public address; a non-browser local process can still connect, so the bridge is a sim convenience, never proof of who is commanding, and it must never be wired to powered hardware as-is. Before any powered joint is commandable over a network, record and implement: who may command (named operators), the authentication method, where credentials are stored and how they are rotated and revoked, which network the robot may join, session logging (who connected, when, what was commanded), and what a rejected or dropped connection does to motion (controlled stop, never hold last velocity). Prove before Gate 4: a connection from a non-allowlisted browser origin is rejected, an unauthenticated command path to powered hardware does not exist, and killing the connection stops motion, with method and result in the build log. Authentication method, operator list, credential storage and rotation, permitted network and session-log retention TBD, none invented.
- Software / firmware update and rollback: Software / firmware update and rollback reference (PROPOSAL): software.md already says version everything that can move her and names the firmware update mechanism as still TBD, but no surface states how an update reaches her, how its source is verified, or how a bad update is undone, so a builder could flash an unverified or wrong-version build, lose power mid-write, or discover a gait or guard regression with no known-good version to return to — on a 32 kg robot whose motion software is the safety layer. Until a recorded update rule exists, no update is applied to powered hardware except deliberately, by a named operator, with actuator power off and her supported, never automatically and never while she is standing unsupported; the exact firmware, config (including calibration offsets and guard thresholds) and data-file versions before and after are recorded together in the build log, and the previous known-good set is kept restorable before the new one is trusted. An update whose source and integrity cannot be verified is not applied, and a failed, interrupted or regressing update returns her to the recorded known-good set and to the gate that set last passed — a new version re-earns its gates, it does not inherit them. Record before Gate 4 standing tests: update source and integrity-verification method, who may apply an update, power and support conditions during update, known-good backup and rollback method, what an interrupted update leaves her in, and the retest gate after any update that can change motion. Prove on the bench before Gate 4: a deliberately interrupted update and a rollback to the known-good set both leave her unable to move until preflight passes, with method and result in the build log. Update source, verification method, rollback method, interrupted-update behaviour and retest gate TBD, none invented.
