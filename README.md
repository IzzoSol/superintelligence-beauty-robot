# Superintelligence Beauty Robot

**Super Intelligent Beauty (SI-01)**: a browser drive app and an interactive teardown with a full build guide, in one site.

**Live:** https://izzosol.github.io/superintelligence-beauty-robot/ · made by Izzo ([@IzzoSol](https://x.com/IzzoSol))

SI-01 is a 1.75 m android officer concept: porcelain face, glossy black bob, navy double-breasted uniform with gold trim, mirror-chrome articulated hands and legs, chrome heeled boots. The site is a simulation and a build reference — no hardware is connected.

## Modules

- **Cinematic intro** — plays on load: tight on her in near-dark, lights blooming gold as she assembles, pull back to the full figure under the SI-01 title. Letterbox bars, film grain, corner credits, progress hairline. Tap, Skip, or Escape / Enter / Space to land cleanly. Fast on mobile.
- **Drive** (`#/drive`) — drive SI-01 around the floor: WASD / arrows, on-screen pad, virtual stick, or the control bar (Start / Pause / Stop / Reset, speed and turn sliders, Wave, Kick, Run). Pose presets, a keyframe timeline, a command console, and a 32-DOF joint panel. Kinematic simulation: the gait and kick are procedural animation with two-bone leg IK; only the ball is a rigid body. Record button saves a video of the canvas.
  - **Run mode** — the Run toggle raises the forward cap from 0.4 m/s to 1.6 m/s and blends in a real running gait (legs cycling, arms pumping, forward lean) over ~0.25 s. Walk, stand and balance are unchanged. The 2 s dead-man stop still applies.
  - **Mobile** — one-column layout: robot full-width on top, joystick overlaid bottom-right in the thumb zone, D-pad bottom-left, big Stand / Balance / Damp / Reset buttons overlaid on the viewport's left edge, status as one compact line, controls in a strip below, nothing overlapping, no sideways scroll. The Hide button hides every panel so the robot fills the screen; the button itself stays visible to bring the panels back.
- **Teardown** (`#/teardown`) — exploded 3D viewer with every part (240 parts on the design sheet), Build It guide, joints, assembly order, dimensions, recommended parts and the six open build decisions. The shell Hide button hides the teardown panels so the stage fills the screen.
- **MCP / API** (`#/api`) — public JSON data and an MCP server that lets any agent read the build data and drive the live sim.

## Public API (static JSON, no server needed)

| Endpoint | Contents |
|---|---|
| [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json) | Recommended build parts: subsystem, supplier, supplier URL, material, quantity, status. No prices. |
| [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json) | 32 DOF with axes and limits |
| [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json) | The six open build decisions with recommended-build numbers |
| [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json) | Gait parameters from the drive simulation, including run mode |
| [`/api/state-schema.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/state-schema.json) | JSON schema of `get_state` |

## MCP server (`mcp/`)

A Node stdio MCP server (TypeScript, `@modelcontextprotocol/sdk`) with data tools and live sim controls. The sim tools talk to the Drive page through a local WebSocket bridge on `ws://localhost:8765` — open Drive with `?bridge=1` and the page connects to the server.

```bash
cd mcp
npm install
npm run build
npm start          # stdio server; hosts the sim bridge on ws://localhost:8765
npm test           # stdio client test: data tools + run values + clean bridge errors with no page
```

Client config (Claude Desktop / Cursor):

```json
{
  "mcpServers": {
    "si01": { "command": "node", "args": ["/absolute/path/to/superintelligence-beauty-robot/mcp/dist/server.js"] }
  }
}
```

Tools — data: `get_parts` (filter by subsystem/status), `get_joints`, `get_decisions`, `get_gait`. Live sim: `get_state`, `set_mode` (damp / stand / balance), `set_velocity` (vx, vy, vyaw, duration; vx clamped to 1.6 m/s absolute, 0.4 m/s unless run mode is on; vy ignored), `set_joints` (joint → radians, checked against limits — rejected if outside, never clamped), `set_pose` (stand, wave, sit, bow), `play_sequence` (semicolon-separated console script), `kick`, `reset_ball`, `stop`, plus the `sim_*` versions of the same tools (`sim_status`, `sim_start`, `sim_pause`, `sim_stop`, `sim_reset`, `sim_set_velocity`, `sim_set_run`, `sim_action`, `sim_stick`). Dead-man: motion stops 2 s after the last motion command. Full details: [docs/mcp.md](docs/mcp.md).

## Sim controls

Drive bar, virtual stick, D-pad, keyboard (WASD / arrows drive, K kick, R reset ball, Space stop), command console (`help` lists everything: `walk`, `run`, `turn`, `kick`, `pose`, `runmode on|off`, `joint`, `timeline`, `state`), and the MCP bridge. Full reference: [docs/sim-controls.md](docs/sim-controls.md).

## Docs

- [Build it: open decisions](docs/build-it.md)
- [Decisions log](docs/decisions.md) — the six open decisions plus the decisions made in each site pass
- [Recommended parts](docs/parts.md) (no prices; two items pending supplier quote; mass budget included)
- [Joints (32 DOF)](docs/joints.md)
- [Gait, kick, velocity caps, run mode, dead-man](docs/gait.md)
- [Sim controls and stick](docs/sim-controls.md)
- [MCP server and API](docs/mcp.md)
- [Concept drop](docs/concept-drop.md)
- [Target face reference](docs/reference/si01-target-face.md)
- [CHANGELOG](CHANGELOG.md)

## Develop

```bash
npm install
npm run dev     # http://localhost:5173/superintelligence-beauty-robot/
npm run build   # tsc --noEmit && vite build; static site in dist/
```

Deploy: push to `main` deploys to GitHub Pages via [`.github/workflows/pages.yml`](.github/workflows/pages.yml) (`npm ci` → `npm run build` → deploy `dist`). A TypeScript error fails the deploy, so `npm run build` must pass before pushing.

## Layout

```
index.html                  shell: cinematic intro, landing, nav, MCP/API page, CA footer
drive/index.html            drive app entry
src/shell/                  intro scene (intro.ts), shell bootstrap + teardown hide overlay (main.ts)
src/view/                   robot geometry/materials (si01Parts.ts), scene, buildRobot
src/sim/                    kinematic sim: gait (gait.ts, incl. run), joints, physics, poses
src/api/                    drive API (driveApi.ts), bridge (bridge.ts), sim controls, stick
src/App.tsx                 drive UI: header toggles, joint panel, control bar, hide/record
src/SimControls.tsx         control bar incl. Run toggle
mcp/                        stdio MCP server + bridge + client test
docs/                       build-it, parts, joints, gait, mcp, decisions, sim-controls, concept-drop
public/api/                 static JSON feeds served with the site
public/teardown/index.html  teardown viewer (single file)
```

## License

Apache-2.0. Copyright 2026 Israel Hicks (IzzoSol). See [LICENSE](LICENSE) and [NOTICE](NOTICE).

CA: F5eymT86pT8TEV81WbNviTX9RgyNTJ4jausUgfnipump
