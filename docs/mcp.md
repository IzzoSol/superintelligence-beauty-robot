# MCP server and public API

Open to everyone. Two parts:

1. **Static data** on the site (no server needed):
   - [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json): recommended build parts (no prices)
   - [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json): 32 DOF, axes, limits
   - [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json): the six open build decisions
   - [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json): gait parameters from the drive simulation
   - [`/api/state-schema.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/state-schema.json): JSON schema of the drive state
2. **`mcp/`**: a Node stdio MCP server (TypeScript, `@modelcontextprotocol/sdk`).

## Setup
```bash
git clone https://github.com/IzzoSol/superintelligence-beauty-robot.git
cd superintelligence-beauty-robot/mcp
npm install
npm run build
npm start          # stdio server
npm test           # stdio client test: lists tools, calls each one, compares with the data files
```

## Tools
| Tool | Arguments | What it returns |
|---|---|---|
| `get_parts` | `subsystem?`, `status?` | recommended parts (supplier, supplier link, material, qty, status; no prices) |
| `get_joints` | none | joint groups, DOF, axes, limits |
| `get_decisions` | none | open build decisions |
| `get_gait` | none | cadence, step length, stance/swing timing, foot lift, pelvis motion, velocity limits, kick keyframes |

## Client config (Claude Desktop / Cursor)
```json
{
  "mcpServers": {
    "si01": { "command": "node", "args": ["/absolute/path/to/superintelligence-beauty-robot/mcp/dist/server.js"] }
  }
}
```

## Sim control
Live sim control (`get_state`, `set_velocity`, `stop` and so on) over a local bridge is not part of this server yet. The drive page exposes `window.si01` for programmatic control in the browser.
