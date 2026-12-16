# SDK examples (SIM, runnable today)

Character created by Tetsuo (@tetsuoai); AgenC: @a_g_e_n_c.
Likeness is priority #1. Mic is out: no microphone anywhere in this
project. Pattern reference only: [docs.asimov.inc](https://docs.asimov.inc/)
SDK quickstart shape — no material from there is copied; these examples
are SI's own, written against `mcp/src/server.ts` (2026-12-14).

Everything here is **SIM**: the examples talk to the MCP server and the
browser simulation. The hardware SDK is **PROPOSAL** in
[sdk-proposal.md](sdk-proposal.md) and does not exist yet; when it does,
it is designed to keep these same verbs (`preflight`, `set_mode`,
`set_velocity`, `stop`) so example code does not change.

## Setup (once)

```sh
cd mcp && npm install && npm run build && cd ..
```

## 1. Data + preflight — sends no motion

```sh
node mcp/examples/data-and-preflight.mjs
```

Connects over stdio, lists the tools, reads `get_joints` (32 DOF) and
`get_parts` filtered to hip (prices are never served), then runs
`preflight` for `set_velocity`. With no Drive page connected, preflight
refuses (`ready=false`, `sent_motion=false`) and names the reason —
that refusal is the expected result, not an error.

## 2. Drive the sim — explicit opt-in

Open the Drive page with `?bridge=1` first (it connects to
`ws://127.0.0.1:8765`; wire format in [protocol.md](protocol.md)),
then:

```sh
node mcp/examples/drive-sim.mjs --i-opened-drive-bridge
```

Without the flag the example exits before connecting, so it can never
move the sim by accident. With it: preflight (aborts if not ready),
`set_mode stand`, `set_velocity vx=0.2` for 1.5 s (walk cap is
0.4 m/s), then an explicit `stop`. The 2 s dead-man also stops the sim
if commands stop arriving — polling `get_state` does not reset it.

## Rules these examples follow

- Preflight before any motion; never send motion on a failed preflight.
- Bounded motion only: `duration_ms` on every drive command.
- Always end with `stop`, even on failure.
- Placeholder joint limits are not safe hardware limits; nothing here
  is a hardware command path.
