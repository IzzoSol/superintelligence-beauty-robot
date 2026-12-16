# Security

Super Intelligence Beauty (SI-01) — character created by Tetsuo
(@tetsuoai); AgenC: @a_g_e_n_c. Likeness is priority #1.
Mic is out: no microphone in the model, parts or BOM.

## What exists today (SIM)

This repo is a static site plus a local MCP server. There is no
backend, no account system, and no hardware connected to anything.
The Drive page is a browser simulation (**SIM**); every hardware
page is **PROPOSAL** and nothing here can move a physical robot.

## The local bridge

The MCP server listens on `ws://127.0.0.1:8765`
(`SI01_BRIDGE_PORT` overrides the port) so the Drive page opened
with `?bridge=1` can receive sim commands. Facts, verified against
`mcp/src/bridge.ts` (2026-12-14):

- Loopback bind only — not reachable from other machines.
- Browser connections are origin-checked: only
  `https://izzosol.github.io` and `http://localhost` /
  `http://127.0.0.1` (any port) are accepted; other origins are
  closed (1008) and cannot displace the connected Drive page. This
  stops an arbitrary website you happen to visit from impersonating
  the Drive page and feeding fake state to your agent.
- Connections with **no** `Origin` header are accepted. That is
  deliberate (local tools and the test suite connect this way), but
  it means any process already running as you on your machine can
  connect and impersonate the page. That is the same trust level as
  the MCP server itself; do not run untrusted local code and expect
  the bridge to protect you from it.
- The bridge carries sim commands and sim state only. It has no
  file, shell or network access, and the page only dials out when
  `?bridge=1` is in the URL.
- A 2 s dead-man stops the sim if motion commands stop arriving;
  read-only polling does not reset it. See
  [docs/protocol.md](docs/protocol.md).

If a hardware backend is ever built (PROPOSAL,
[docs/sdk-proposal.md](docs/sdk-proposal.md)), it must not reuse
this unauthenticated local trust model: physical motion needs its
own authenticated, E-stop-first design per
[docs/safety-bringup.md](docs/safety-bringup.md).

## Reporting a problem

Open a GitHub issue on this repository. For anything you believe is
sensitive, say so in the issue title without posting exploit
details, and a maintainer will arrange a private channel. There is
no bug bounty; this is a fan build project, Apache-2.0.
