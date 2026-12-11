# MCP server and public API

Open to everyone. Two parts:

1. **Static data** on the site (no server needed):
   - [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json): recommended build parts (no prices)
   - [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json): 32 DOF, axes, limits
   - [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json): the six open build decisions
   - [`/api/state-schema.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/state-schema.json): JSON schema of `get_state`
2. **`mcp/server.js`**: a Node stdio MCP server.

## Setup
```bash
git clone https://github.com/IzzoSol/superintelligence-beauty-robot.git
cd superintelligence-beauty-robot/mcp && npm install
node server.js            # stdio; also opens ws://localhost:8765 for the sim bridge
```

## Client config (any MCP client that launches stdio servers)
```json
{
  "mcpServers": {
    "si01": { "command": "node", "args": ["/absolute/path/to/superintelligence-beauty-robot/mcp/server.js"] }
  }
}
```

## Tools
| Tool | What it does |
|---|---|
| `get_parts`, `get_joints`, `get_decisions` | read the public data (live site, local copy as fallback) |
| `get_state` | live sim state (mode, pose, velocity, joints in rad) |
| `set_mode` | `damp`, `stand` or `balance` |
| `set_velocity` | `vx` (m/s), `vy` (ignored), `vyaw` (rad/s), `duration` (s); clamped to 0.4 / 0.8 |
| `set_joints` | `{ "R_Elbow": 1.2 }` in radians; rejected outside limits |
| `set_pose` | `stand`, `wave`, `sit`, `bow` |
| `play_sequence` | a command script, e.g. `walk 1; turn left 90; kick` |
| `kick` | `left` or `right` |
| `reset_ball`, `stop` | |

The sim tools need the drive page open with the bridge on:
https://izzosol.github.io/superintelligence-beauty-robot/#/drive?bridge=1 (or `http://localhost:5173/drive/?bridge=1` in dev). The page connects to `ws://localhost:8765`. **Dead-man:** motion from `set_velocity` stops 2 s after the last velocity command.

## Example
> "Stand SI-01 up, walk forward one metre, turn left 90 degrees and kick the ball."

The client calls `set_mode {mode:"stand"}`, then `play_sequence {script:"walk forward 1; turn left 90; reset ball; kick"}`, then `get_state` to confirm.
