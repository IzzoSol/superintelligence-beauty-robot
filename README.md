# Super Intelligence Beauty Robot

**Super Intelligence Beauty (SI-01)**: a browser drive app and an interactive teardown with a full build guide, in one site.

**Live:** https://izzosol.github.io/superintelligence-beauty-robot/ · made by Izzo ([@IzzoSol](https://x.com/IzzoSol))

SI-01 is a 1.75 m android officer concept: porcelain face, glossy black bob, navy double-breasted uniform with gold trim, mirror-chrome articulated hands and legs, chrome heeled boots. The site is a simulation and a build reference — no hardware is connected.

## Modules

- **Cinematic intro** — plays on load on the home page: five timed camera shots over ~9.8 s (light sweep across the chrome legs, crane up the body to the face, title card, pull back to the full figure), with letterbox bars, film grain, corner credits and a progress hairline. Skip by tapping the stage, the Skip button, or Escape / Enter / Space. Reduced-motion settings skip it; a 6 s watchdog lands the page if the intro clock never starts. Portrait phones get a wider lens (48° vs 32°).
- **Drive** (`#/drive`) — drive SI-01 around the floor: WASD / arrows, on-screen D-pad, virtual stick (touch / narrow screens), or the control bar (Start / Pause / Stop / Reset, speed and turn sliders, Wave, Kick, Run). Pose presets (stand, wave, sit, bow), a keyframe timeline (export/import as `si01-drive-timeline` JSON), a command console, and a 32-DOF joint panel with click-to-select on the robot. Kinematic simulation: the gait and kick are procedural animation with two-bone leg IK; only the ball is a rigid body (Rapier), kicked around by kinematic colliders on the feet and shins. The header holds Stand / Balance / Damp, Follow cam, COM marker, a Light/Dark theme toggle and About. A record button saves a video of the canvas (MediaRecorder, 30 fps; shares the clip where the browser supports it, otherwise downloads `si01-YYYYMMDD-HHMM.mp4` / `.webm`). The Hide button hides every panel so the robot fills the screen and stays visible to bring the panels back; the choice persists in `localStorage` (`si01-hide-controls`, theme as `si01-drive-theme`). Screenshot aids `?capture=1` and `?expression=<name>` are documented in [docs/sim-controls.md](docs/sim-controls.md).
  - **Run mode** — the Run toggle raises the forward cap from 0.4 m/s to 1.6 m/s and blends in a real running gait (legs cycling, arms pumping, forward lean) over ~0.25 s. Walk, stand and balance are unchanged. The 2 s dead-man stop still applies.
  - **Mobile** — one-column layout: robot full-width on top, joystick overlaid bottom-right in the thumb zone, D-pad bottom-left, big Stand / Balance / Damp / Reset buttons overlaid on the viewport's left edge, status as one compact line, controls in a strip below, nothing overlapping, no sideways scroll. The Hide button hides every panel so the robot fills the screen; the button itself stays visible to bring the panels back.
- **Teardown** (`#/teardown`) — exploded 3D viewer of the 234 modeled parts (12 optional eye-assembly parts; the design sheet's 240 total / 18 optional includes 6 microphone parts, excluded — mic is out), with search, assembly order, per-part dimensions, Build It guide, joints, recommended parts and the six open build decisions. It is a separate single-file viewer (`public/teardown/index.html`); the shell Hide button is an overlay that hides its panels so the stage fills the screen (the teardown file itself is untouched, the choice persists in `localStorage` as `si01-td-hide`).
- **MCP / API** (`#/api`) — public JSON data and an MCP server that lets any agent read the build data and drive the live sim. The Drive page also exposes a programmatic API as `window.si01` (`getState`, `preflight`, `setGuard`, `setMode`, `setVelocity`, `setJoints`, `setPose`, `playSequence`, `kick`, `setExpression`, `resetBall`, `stop`, `exec` — angles in radians).

Programming her movement (preflight, guard, mode verbs, examples): [docs/programming.md](docs/programming.md). Staged assembly and bring-up testing: [docs/testing.md](docs/testing.md).

Credits: Super Intelligence Beauty (SI-01) was created by Tetsuo ([@tetsuoai](https://x.com/tetsuoai)); AgenC ([@a_g_e_n_c](https://x.com/a_g_e_n_c)) is also credited. No microphone is part of the model or the recommended build.

## Capability status

Honest labels, checked by `scripts/validate_repo.py`: **SIM** runs in
the browser today, **PROPOSAL** is design only, **NOT BUILT** does not
exist yet. Nothing below is hardware.

| Capability | Status | Evidence / limit |
|---|---|---|
| Drive: walk, run, poses, kick, joint panel | SIM | Live site Drive page; kinematic gait, only the ball is a rigid body |
| Teardown: 234 modeled parts, assembly order, dimensions | SIM | Live site teardown viewer; mic parts excluded (mic is out) |
| MCP data tools + live sim control | SIM | `mcp/` stdio server + WebSocket bridge to the Drive page; 2 s dead-man |
| URDF / MJCF models (32 joints) | SIM / PROPOSAL | Generated from `joints.json`; limits/masses are placeholders except ankle limits |
| Parts list / order sheet (39 lines) | PROPOSAL | 2 lines pending supplier quote; no prices published |
| CAD files (STEP/STL) for fabrication | PROPOSAL | Checklist in [docs/cad.md](docs/cad.md); no CAD files yet |
| Locomotion policy / sim-to-real training | PROPOSAL | Plan in [docs/simulation-training.md](docs/simulation-training.md); no trained policy |
| Physical robot, hardware teleop, hardware telemetry | NOT BUILT | No hardware is connected; every control above drives the simulation only |

## Public API (static data, no server needed)

| Endpoint | Contents |
|---|---|
| [`/api/parts.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.json) | Recommended build parts: subsystem, supplier, supplier URL, material, quantity, status. No prices. 39 part lines, 2 pending supplier quote. |
| [`/api/joints.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/joints.json) | 32 DOF with axes and limits (ankle limits from the sheet, the rest placeholders) |
| [`/api/decisions.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/decisions.json) | The six open build decisions with recommended-build numbers |
| [`/api/gait.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/gait.json) | Gait parameters from the drive simulation, including run mode |
| [`/api/actuator-map.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/actuator-map.json) | Joint → actuator → bus → proposed bus ID + voltage rail for all 32 DOF (PROPOSAL; fingers on their own TTL bus) |
| [`/api/state-schema.json`](https://izzosol.github.io/superintelligence-beauty-robot/api/state-schema.json) | JSON schema of `get_state` (mode, action, joints in radians with limits, velocity, base, timeline, plus running/paused/run/speedCap/commanded) |
| [`/api/parts.csv`](https://izzosol.github.io/superintelligence-beauty-robot/api/parts.csv) | Order/quote sheet: one row per part line, generated from `parts.json` by `scripts/gen_parts_csv.py` (do not hand-edit) |
| [`/api/si01.urdf`](https://izzosol.github.io/superintelligence-beauty-robot/api/si01.urdf) | URDF model: 33 links, 32 revolute joints; placeholder limits/masses labelled (PROPOSAL/SIM) |
| [`/api/si01.xml`](https://izzosol.github.io/superintelligence-beauty-robot/api/si01.xml) | MuJoCo MJCF model: same tree as the URDF, floating base, one position actuator per joint (PROPOSAL/SIM) |

## MCP server (`mcp/`)

A Node stdio MCP server (TypeScript, `@modelcontextprotocol/sdk`, server version 0.2.0) with data tools and live sim controls. The sim tools talk to the Drive page through a local WebSocket bridge on `ws://localhost:8765` (port overridable with `SI01_BRIDGE_PORT=<n>`, matched on the page with `?bridge=1&bridge_port=<n>`) — open Drive with `?bridge=1` and the page connects to the server. The server reads its data from `mcp/data/*.json` (local copies of the public feeds) and strips any price-like field before answering.

```bash
cd mcp
npm install
npm run build
npm start          # stdio server; hosts the sim bridge on ws://localhost:8765
npm test           # stdio client test + live bridge test (fake drive page)
```

Client config (any MCP client):

```json
{
  "mcpServers": {
    "si01": { "command": "node", "args": ["/absolute/path/to/superintelligence-beauty-robot/mcp/dist/server.js"] }
  }
}
```

Tools — data: `get_parts` (filter by subsystem/status), `get_joints`, `get_decisions`, `get_gait`. Live sim: `get_state`, `set_mode` (damp / stand / balance), `set_velocity` (vx, vy, vyaw, duration; vx clamped to 0..1.6 m/s, 0.4 m/s unless run mode is on; vy ignored), `set_joints` (joint → radians, checked against limits — rejected if outside, never clamped), `set_pose` (stand, wave, sit, bow), `play_sequence` (semicolon-separated console script), `kick`, `reset_ball`, `stop`, plus the `sim_*` versions of the same tools (`sim_status`, `sim_start`, `sim_pause`, `sim_stop`, `sim_reset`, `sim_set_velocity`, `sim_set_run`, `sim_action`, `sim_stick`). Dead-man: motion stops 2 s after the last bridge command. Full details: [docs/mcp.md](docs/mcp.md).

## Sim controls

Drive bar, virtual stick, D-pad, keyboard (WASD / arrows drive, K kick, R reset ball, Space stop), command console (`help` lists everything: `walk`, `run`, `turn`, `kick`, `pose`, `runmode on|off`, `joint`, `timeline`, `state`), and the MCP bridge. Full reference: [docs/sim-controls.md](docs/sim-controls.md).

## Docs

- [Build it: open decisions](docs/build-it.md)
- [Decisions log](docs/decisions.md) — the six open decisions plus the decisions made in each site pass
- [Recommended parts](docs/parts.md) (no prices; two items pending supplier quote; mass budget included — category estimates, final mass TBD)
- [Joints (32 DOF)](docs/joints.md)
- [Gait, kick, velocity caps, run mode, dead-man](docs/gait.md)
- [Sim controls and stick](docs/sim-controls.md)
- [Wiring, buses and actuator IDs](docs/wiring.md) — joint→actuator→bus map, rails, zero/calibration (PROPOSAL)
- [Assembly order](docs/assembly.md) — module-by-module build sequence, shells last (PROPOSAL until hardware exists)
- [Assembly and bring-up testing](docs/testing.md) — staged gates, stop conditions, safety (SIM/proposal until hardware exists)
- [Ordering](docs/ordering.md) — quote-first waves, receiving inspection, what is not orderable yet (PROPOSAL; no prices published)
- [CAD deliverables](docs/cad.md) — STEP/STL checklist gating Wave 2 fabrication quotes (PROPOSAL; no CAD files yet)
- [Safety](docs/safety.md) — hazards, E-stop, fall radius, bench rules (PROPOSAL until hardware exists)
- [Maintenance](docs/maintenance.md) — fastener torque records (no invented table), witness marks, inspection rhythm, wear log (PROPOSAL until hardware exists)
- [Calibration](docs/calibration.md) — zero offset, sign check and measured stops for all 32 joints; placeholders stay placeholders until measured (PROPOSAL until hardware exists)
- [Power](docs/power.md) — pack, rails and budget; runtime/fuse/converter numbers TBD until measured, never invented (PROPOSAL until hardware exists)
- [Workshop tools](docs/tools.md) — bench setup implied by the parts list; torque/supply/adapter specs TBD with their decisions (PROPOSAL until hardware exists)
- [Troubleshooting](docs/troubleshooting.md) — stop-first fault response, power→bus→calibration→mechanical→software check order, fault log (PROPOSAL until hardware exists)
- [Control software](docs/software.md) — sim verbs to hardware layers, safety layer that can always refuse, software bring-up order (PROPOSAL until hardware exists)
- [Simulation and locomotion training](docs/simulation-training.md) — prerequisites before training means anything, observation/action contract inside the safety layers, sim-to-real gates; no policy trained yet (PROPOSAL)
- [URDF / MJCF models](docs/urdf-mjcf.md) — generated `si01.urdf` / `si01.xml` (33 links, 32 joints); placeholder limits/masses labelled (PROPOSAL/SIM)
- [Programming](docs/programming.md) — preflight, guard, mode verbs and example programs
- [MCP server and API](docs/mcp.md)
- [Concept drop](docs/concept-drop.md)
- [Target face reference](docs/reference/si01-target-face.md) — written spec (reference face image binary pending upload)
- [CHANGELOG](CHANGELOG.md)

## Develop

```bash
npm install
npm run dev     # http://localhost:5173/superintelligence-beauty-robot/
npm run build   # tsc --noEmit && vite build; static site in dist/
```

Deploy: push to `main` deploys to GitHub Pages via [`.github/workflows/pages.yml`](.github/workflows/pages.yml) (Node 22, `npm ci` → `npm run build` → deploy `dist`). A TypeScript error fails the deploy, so `npm run build` must pass before pushing.

## Layout

```
index.html                  shell: cinematic intro, landing, nav, MCP/API page, CA footer
drive/index.html            drive app entry (dark by default; ?theme=dark|light, saved choice in localStorage)
src/main.tsx                drive entry: installs window.si01, mounts App
src/App.tsx                 drive UI: header toggles, joint panel, pose/timeline panels, console,
                            D-pad, record/hide buttons, status bar, CA footer
src/SimControls.tsx         control bar incl. Run toggle and bridge status
src/VirtualStick.tsx        circular virtual stick + Kick button (touch / narrow screens)
src/virtualStick.css        stick visibility: hidden on desktop, shown on coarse pointers / <=900px
src/recorder.ts             canvas recording (MediaRecorder, share-or-download)
src/caFooter.ts             CA footer (single source for the contract address)
src/styles.css              drive layout, incl. one-column mobile and hide-controls mode
src/shell/                  intro scene (intro.ts), shell bootstrap + teardown hide overlay (main.ts),
                            shell.css (letterbox, grain, corner credits, progress, td-hide button)
src/view/                   robot geometry/materials (si01Parts.ts), Scene.tsx, buildRobot, registry,
                            RobotModel (click-to-select, COM marker)
src/sim/                    kinematic sim: gait (gait.ts, incl. run), joints (32 DOF), links (pivots),
                            physics (Rapier ball + foot/shin colliders), poses, sim core
src/api/                    drive API (driveApi.ts, window.si01), bridge (bridge.ts, ws://localhost:8765),
                            sim controls (simControl.ts), stick (stick.ts, shared setStick),
                            preflight/guard (preflight.ts)
mcp/                        stdio MCP server (src/server.ts, src/bridge.ts) + tests (test/client-test.mjs,
                            test/bridge-test.mjs),
                            local data copies (data/*.json), README
docs/                       build-it, parts, joints, gait, mcp, decisions, sim-controls, concept-drop,
                            assembly, testing, ordering, cad, safety, maintenance, calibration, power,
                            tools, troubleshooting, software, simulation-training, urdf-mjcf,
                            programming, wiring, reference/si01-target-face.md (face image pending)
public/api/                 static data served with the site (JSON feeds, parts.csv, URDF/MJCF)
public/teardown/index.html  teardown viewer (single file)
shots/                      local-drive-390.png — mobile Drive screenshot (390x844)
```

## License

Apache-2.0. Copyright 2026 Israel Hicks (IzzoSol). See [LICENSE](LICENSE) and [NOTICE](NOTICE).

CA: F5eymT86pT8TEV81WbNviTX9RgyNTJ4jausUgfnipump
