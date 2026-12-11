# MCP server and public API

Open to everyone. Two parts:

1. **Static data** on the site (no server needed):
   - [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json): recommended build parts (no prices)
   - [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json): 32 DOF, axes, limits
   - [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json): the six build decisions with recommended-build numbers
   - [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json): gait parameters from the drive simulation
   - [`/api/state-schema.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/state-schema.json): JSON schema of the drive state
2. **`mcp/`**: a Node stdio MCP server (TypeScript, `@modelcontextprotocol/sdk`) with data tools and live sim controls.

## Setup
```bash
git clone https://github.com/IzzoSol/superintelligence-beauty-robot.git
cd superintelligence-beauty-robot/mcp
npm install
npm run build
npm start          # stdio server; hosts the sim bridge on ws://localhost:8765
npm test           # stdio client test for the data tools
```

## Client config (Claude Desktop / Cursor)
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
| `sim_set_velocity` | `vx?` 0..0.4 m/s, `vyaw?` -0.8..0.8 rad/s | drives at the clamped speed/turn |
| `sim_stick` | `x`, `y` in -1..1, `duration_ms?` | virtual stick: `y` forward/back, `x` right/left; same path as the mobile thumb stick |
| `sim_action` | `name`: wave, kick, kick left, kick right, sit, bow, stand, balance, damp, reset ball | runs the action |

Example calls:
```json
{ "name": "get_parts", "arguments": { "subsystem": "hip" } }
{ "name": "get_gait", "arguments": {} }
{ "name": "sim_set_velocity", "arguments": { "vx": 0.3, "vyaw": 0 } }
{ "name": "sim_stick", "arguments": { "x": 0, "y": 0.75, "duration_ms": 1500 } }
{ "name": "sim_action", "arguments": { "name": "wave" } }
{ "name": "sim_stop", "arguments": {} }
```

## Bridge setup
The sim tools need the drive page open with the bridge on:
https://izzosol.github.io/superintelligence-beauty-robot/drive/?bridge=1 (or `/#/drive?bridge=1`).
With `?bridge=1` the page connects as a WebSocket client to the MCP server on `ws://localhost:8765` and accepts `{cmd: start | pause | stop | reset | status | set_velocity | stick | action}`. Without `?bridge=1` the page behaves as usual.

**Dead-man:** 2 s after the last motion command from the bridge, velocity goes to 0. Repeat `sim_set_velocity` or `sim_stick` to keep moving, or use `duration_ms` on `sim_stick`. If no drive page is connected, every `sim_*` tool returns a clear error.

Values outside the gait limits are clamped: `vx` to 0..0.4 m/s, `vyaw` to ±0.8 rad/s, stick `x`/`y` to ±1.
