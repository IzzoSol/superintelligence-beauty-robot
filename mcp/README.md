# SI-01 MCP server

Stdio MCP server for Super Intelligent Beauty (SI-01). It serves the public data feeds: parts, joints, build decisions and gait. It is read-only and returns no prices.

## Setup
```bash
cd mcp
npm install
npm run build     # compiles src/server.ts to dist/server.js
npm start         # runs the stdio server
npm test          # builds, then runs the stdio client test
```

## Tools
| Tool | Arguments | Returns |
|---|---|---|
| `get_parts` | `subsystem?`, `status?` (case-insensitive substring) | recommended parts with supplier, supplier URL, material, qty and status |
| `get_joints` | none | joint groups, DOF, axes and limits |
| `get_decisions` | none | open build decisions |
| `get_gait` | none | gait parameters from the drive simulation |

Data lives in `mcp/data/`. The same files are served on the site under `/api/`.

## Client config (Claude Desktop / Cursor)
```json
{
  "mcpServers": {
    "si01": {
      "command": "node",
      "args": ["/absolute/path/to/superintelligence-beauty-robot/mcp/dist/server.js"]
    }
  }
}
```
Claude Desktop config: `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows). Cursor config: `.cursor/mcp.json`. Run `npm install && npm run build` in `mcp/` first.

## License
Apache-2.0
