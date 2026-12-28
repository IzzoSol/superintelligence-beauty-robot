# MCP server and public API

Open to everyone. Two parts:

1. **Static data** on the site (no server needed):
   - [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json): recommended build parts (no prices)
   - [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json): 32 DOF, axes, limits
   - [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json): the six build decisions with recommended-build numbers
   - [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json): gait parameters from the drive simulation
   - [`/api/actuator-map.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/actuator-map.json): joint → actuator → bus → proposed bus ID + voltage rail for all 32 DOF (PROPOSAL)
   - [`/api/state-schema.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/state-schema.json): JSON schema of the drive state
   - [`/api/parts.csv`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.csv): order/quote sheet, one row per part line (generated from `parts.json`)
   - [`/api/si01.urdf`](https://izzosol.github.io/superintelligence-beauty-robot/api/si01.urdf): URDF model, 33 links / 32 revolute joints (PROPOSAL/SIM)
   - [`/api/si01.xml`](https://izzosol.github.io/superintelligence-beauty-robot/api/si01.xml): MuJoCo MJCF model, same tree as the URDF (PROPOSAL/SIM)
2. **`mcp/`**: a Node stdio MCP server (TypeScript, `@modelcontextprotocol/sdk`) with data tools and live sim controls.

## Setup
```bash
git clone https://github.com/IzzoSol/superintelligence-beauty-robot.git
cd superintelligence-beauty-robot/mcp
npm install
npm run build
npm start          # stdio server; hosts the sim bridge on ws://localhost:8765
npm test           # stdio client test: data tools + live bridge test (fake drive page)
```

## Client config (any MCP client)
```json
{
  "mcpServers": {
    "si01": { "command": "node", "args": ["/absolute/path/to/superintelligence-beauty-robot/mcp/dist/server.js"] }
  }
}
```

## Tools
| Tool | Arguments | What it returns |
|---|---|---|
| `get_parts` | `subsystem?`, `status?` (substring) | recommended parts: supplier, supplier link, material, qty, status; no prices |
| `get_joints` | none | joint groups, DOF, axes, limits |
| `get_decisions` | none | build decisions and recommended-build numbers |
| `get_gait` | none | cadence, step length, stance/swing timing, foot lift, pelvis motion, velocity limits, kick keyframes |
| `sim_status` | none | live sim state and whether a drive page is connected |
| `sim_start` | none | start/play: walk with the current speed and turn settings |
| `sim_pause` | none | velocity to 0, settings kept |
| `sim_stop` | none | velocity to 0, queued actions cleared |
| `sim_reset` | none | standing pose at the start position, ball reset |
| `sim_set_velocity` | `vx?` 0..1.6 m/s, `vyaw?` -0.8..0.8 rad/s, `duration_ms?` | drives at the clamped speed/turn (page caps `vx` to 0.4 m/s unless run mode is on) |
| `sim_set_run` | `on` (boolean) | run mode on/off: cap 1.6 m/s + running gait, or back to the 0.4 m/s walk cap |
| `sim_stick` | `x`, `y` in -1..1, `duration_ms?` | virtual stick: `y` forward/back, `x` right/left; same path as the mobile thumb stick; `y` maps to the active cap (0.4 walk / 1.6 run) |
| `sim_action` | `name`: wave, kick, kick left, kick right, sit, bow, stand, balance, damp, reset ball, runmode on, runmode off, expression neutral, expression singing, expression smirk, expression shout | runs the action |
| `get_state` | none | live sim state: mode, action, joints (radians, with limits), velocity, base, timeline, running/paused/run/speedCap |
| `set_mode` | `mode`: damp, stand, balance | sets the sim mode |
| `set_velocity` | `vx?` 0..1.6 m/s, `vy?` (ignored), `vyaw?` -0.8..0.8 rad/s, `duration_ms?` | drives at the clamped speed/turn; `vy` is accepted and ignored (forward/turn gait only) |
| `set_joints` | `joints` (name → radians), `duration_s?` | sets joints, each checked against its limits — rejected if any is outside, never silently clamped |
| `set_pose` | `name`: stand, wave, sit, bow | sets a pose preset |
| `play_sequence` | `script` | runs console commands separated by `;`, e.g. `walk forward 1; turn left 90; kick` |
| `kick` | `side?`: left, right | 1.8 s keyframed kick |
| `reset_ball` | none | resets the ball to its start position |
| `stop` | none | zeroes velocity, clears queued actions (same as `sim_stop`) |
| `preflight` | `action?`, `max_state_age_ms?`, guard fields? | check before motion, sends nothing: mode, armed, sim health (fault/alert/temp/battery proxies), guard verdict, state age, `ready` + `reasons`; refuses without live state |
| `set_guard` | `enabled?`, `max_joint_temp_c?`, `min_battery_pct?`, `stop_on_fault?` | user-owned guard rule, off by default (`max_joint_temp_c` -50..300 / `min_battery_pct` 0..100, both default `null`, `stop_on_fault` default true); while on, motion verbs refuse and velocity zeroes on fault/temp/battery trip (`damp`/`stand` always allowed); sim temp proxy runs 25-60 C and sim battery is fixed 100%, so only a temp limit under 60 trips in the sim |
| `get_module_checklist` | none | per-module accounted counts from parts.json (head/torso/arms/legs/structure/power/compute/optional), mirror warning for arms+legs; no page needed |

Example calls:
```json
{ "name": "get_parts", "arguments": { "subsystem": "hip" } }
{ "name": "get_gait", "arguments": {} }
{ "name": "sim_set_velocity", "arguments": { "vx": 0.3, "vyaw": 0 } }
{ "name": "sim_stick", "arguments": { "x": 0, "y": 0.75, "duration_ms": 1500 } }
{ "name": "sim_action", "arguments": { "name": "wave" } }
{ "name": "sim_stop", "arguments": {} }
{ "name": "set_mode", "arguments": { "mode": "stand" } }
{ "name": "set_velocity", "arguments": { "vx": 1.2, "vyaw": 0 } }
{ "name": "sim_set_run", "arguments": { "on": true } }
{ "name": "play_sequence", "arguments": { "script": "walk forward 1; turn left 90; kick" } }
{ "name": "set_joints", "arguments": { "joints": { "L_Hip_Pitch": 0.3 } } }
{ "name": "get_state", "arguments": {} }
{ "name": "preflight", "arguments": { "action": "set_velocity" } }
{ "name": "set_guard", "arguments": { "enabled": true, "max_joint_temp_c": 50, "min_battery_pct": 20 } }
{ "name": "get_module_checklist", "arguments": {} }
```

## Bridge setup
The sim tools need the drive page open with the bridge on:
https://izzosol.github.io/superintelligence-beauty-robot/drive/?bridge=1 (or `/#/drive?bridge=1`).
With `?bridge=1` the page connects as a WebSocket client to the MCP server on `ws://localhost:8765` and accepts `{cmd: start | pause | stop | reset | status | get_state | set_velocity | set_mode | set_joints | set_pose | play_sequence | kick | reset_ball | stick | action | preflight | set_guard}`. Without `?bridge=1` the page behaves as usual.

**Dead-man:** 2 s after the last motion command from the bridge, velocity goes to 0. Repeat `sim_set_velocity` / `set_velocity` or `sim_stick` to keep moving, or use `duration_ms` on `sim_stick` / `set_velocity`. If no drive page is connected, every sim tool returns a clear error.

Values outside the gait limits are clamped: `vx` to 0..1.6 m/s (the page further caps it to 0.4 m/s unless run mode is on — see `sim_set_run`), `vyaw` to ±0.8 rad/s, stick `x`/`y` to ±1. `set_joints` is the exception: an angle outside its joint limits rejects the whole call instead of clamping.

How to program her (verbs, preflight, guard, copy-paste examples): see [programming.md](programming.md).

Control-channel access: Control-channel access reference (PROPOSAL): the sim bridge binds 127.0.0.1:8765 (localhost only) and the drive page connects to it with ?bridge=1, but localhost binding is not authentication — no surface stated who may connect to the control channel or command motion, so any local process could impersonate the drive page or replace it, and a web page in the operator's browser could try to reach the bridge, and the same gap carried to hardware would let anyone on the robot's network command a 32 kg robot. Until a recorded access rule exists, the bridge accepts browser connections only from the project's own drive-page origin and local development origins, rejects every other browser origin, and is never exposed beyond localhost — no port forwarding, no tunnel, no binding to a LAN or public address; a non-browser local process can still connect, so the bridge is a sim convenience, never proof of who is commanding, and it must never be wired to powered hardware as-is. Before any powered joint is commandable over a network, record and implement: who may command (named operators), the authentication method, where credentials are stored and how they are rotated and revoked, which network the robot may join, session logging (who connected, when, what was commanded), and what a rejected or dropped connection does to motion (controlled stop, never hold last velocity). Prove before Gate 4: a connection from a non-allowlisted browser origin is rejected, an unauthenticated command path to powered hardware does not exist, and killing the connection stops motion, with method and result in the build log. Authentication method, operator list, credential storage and rotation, permitted network and session-log retention TBD, none invented.
SI-01 was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the build — mic is out.
