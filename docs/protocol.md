# Bridge wire protocol (SIM, live in the browser sim)

Character created by Tetsuo (@tetsuoai); AgenC: @a_g_e_n_c.
Likeness is priority #1. Mic is out: no microphone anywhere in this
project. Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/)
— no material from there is copied; this protocol is SI's own, read
off `mcp/src/bridge.ts` and `src/api/bridge.ts` (2026-12-14).

Labels: everything on this page is **SIM** — it drives the browser
simulation, never hardware. The hardware equivalent is **PROPOSAL**
in [sdk-proposal.md](sdk-proposal.md) and does not exist yet.

## Transport

- The MCP server (`mcp/`) hosts a WebSocket server on
  `ws://127.0.0.1:8765` (override with `SI01_BRIDGE_PORT`). It binds
  loopback only; it is not reachable from the network.
- The Drive page connects as a client, but only when opened with
  `?bridge=1` (query or hash). Without that flag the page never
  dials out.
- One page at a time: a new accepted connection closes the previous
  page socket.
- Origin allowlist: connections carrying a browser `Origin` header
  are accepted only from `https://izzosol.github.io` (the published
  site) or `http://localhost` / `http://127.0.0.1` (local dev, any
  port). Any other origin is closed with code 1008 and does not
  replace the connected page. Connections with no `Origin` header
  (local tools, the test suite's fake page) are accepted — see
  [../SECURITY.md](../SECURITY.md) for what that does and does not
  protect against.
- On connect the page sends one hello frame:
  `{"type":"hello","role":"drive","state":{...}}`.
- If the socket drops, the page stops the sim (dead-man behaviour)
  and retries the connection every 2 s.

## Request / reply

Each command is one JSON text frame from server to page:

```json
{"id": 7, "cmd": "set_velocity", "vx": 0.3, "vyaw": 0.1}
```

`id` is a server-side incrementing integer; extra fields are
command-specific (below). The page always replies with one frame:

```json
{"id": 7, "ok": true, "cmd": "set_velocity", "state": { "...": "..." }}
```

- `ok:false` plus `error` (string) when the command was rejected —
  unknown `cmd`, non-numeric `vx`/`vyaw`, negative `vx`, unknown
  `play_sequence` verb, out-of-limits `set_joints` (whole call
  rejected, never silently clamped).
- `note` appears when something was accepted-but-adjusted, e.g.
  `vy` non-zero: `"vy ignored: the gait is forward/turn only"`.
- `result` appears for `preflight` and `set_guard` only.
- `state` is the full drive state on every reply (same shape as the
  MCP `get_state` tool; schema in `/api/state-schema.json`), plus
  `running`, `paused`, `run`, `speedCap`, `commanded` and
  `dead_man: {active, window_ms: 2000, remaining_ms}`.
- Invalid JSON from the server gets `{"ok":false,"error":"invalid JSON"}`
  with no `id`.
- The server waits 3 s for a reply (`sendCommand` timeout); on
  timeout the MCP tool returns `ok:false` — it never retries a
  motion command on its own.
- With no page connected, motion tools fail cleanly with an error
  naming the bridge URL and the `?bridge=1` fix. Nothing is queued.

## Commands

| cmd | fields | effect |
|---|---|---|
| `status` / `get_state` | — | no motion; reply state only |
| `preflight` | `action_name`, `guard` | no motion; `result` = readiness report |
| `set_guard` | `guard` | set user-owned guard thresholds; `result` echoes them |
| `start` / `pause` / `stop` / `reset` | — | sim transport; stop zeroes velocity and clears queued actions |
| `set_mode` | `mode`: `damp` \| `stand` \| `balance` | damp refuses drive commands until stand |
| `set_velocity` | `vx` (0–1.6 m/s, page caps to 0.4 unless run mode), `vyaw` (±0.8 rad/s), `vy` (accepted, ignored), `duration_ms` (≤10 s) | starts driving; see dead-man |
| `stick` | `x`, `y` in [-1, 1], `duration_ms` (≤10 s) | virtual thumb stick, same path as mobile |
| `action` | `name`: wave, kick, kick left/right, sit, bow, stand, balance, damp, reset ball, runmode on/off | named action; runmode goes through the control layer so the speed cap actually changes |
| `set_joints` | `joints` {name: radians}, `duration_s` (default 0.8, max 10) | reject-not-clamp against the 32 DOF limits |
| `set_pose` | `name`: stand, wave, sit, bow | pose preset |
| `play_sequence` | `script`, semicolon-separated console verbs | verbs validated against the console list before running, so a typo errors instead of silently no-opping |
| `kick` | `side`: left \| right | 1.8 s keyframed kick |
| `reset_ball` | — | ball back to start |

## Dead-man (2 s)

While the bridge is driving, if no motion command arrives for
2,000 ms the page releases the stick and stops. Read-only commands
(`status`, `get_state`, `preflight`) do **not** reset the timer —
polling state cannot keep the robot moving. `duration_ms` on
`set_velocity`/`stick` is capped at 10 s. Socket close while
driving also stops immediately.

## Versioning

There is no version field yet; the MCP server reports name
`si01-data`, version `0.2.0`. Additive fields (`note`, `result`,
new state keys) have been the pattern so far. If a breaking change
is ever needed, it must bump the MCP version and this page in the
same commit — the bridge test (`mcp/test/bridge-test.mjs`) speaks
this protocol with a fake page and is the executable check.
