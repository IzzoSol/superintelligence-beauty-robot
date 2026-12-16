# Contributing

Super Intelligence Beauty (SI-01) — character created by Tetsuo
(@tetsuoai); AgenC: @a_g_e_n_c. Likeness is priority #1: changes
that make her look less like the reference sheet will not merge.
Mic is out: no microphone in the model, parts or BOM — do not add
one. Licence: Apache-2.0 (see LICENSE / NOTICE).

Reference pattern only: [docs.asimov.inc](https://docs.asimov.inc/)
may be read for how a DIY humanoid project organises docs, parts
and safety. Do not copy material from there (or anywhere) into
this repo — re-implement in your own words and code, and keep SI
numbers SI's own or marked TBD.

## Labels are load-bearing

Every claim carries one label, on the surface where it appears:

- **LIVE** — openable/usable today.
- **SIM** — browser simulation only, no hardware connected.
- **PROPOSAL** — design only, not built or powered.

Never present SIM or PROPOSAL work as live hardware behaviour.
Joint limits marked placeholder are not safe hardware limits.
Prices are dated ranges, not quotes.

## Before you open a PR

```bash
npm install
npm run build                 # tsc --noEmit && vite build; must pass
python3 tools/validate_api.py # data/docs consistency; must ALL PASS
cd mcp && npm test            # MCP client + bridge protocol tests
```

- New docs get linked from README and `public/llms.txt`, and a
  check in `tools/validate_api.py` so they cannot silently rot.
- Data changes (`public/api/*`, `mcp/data/*`) go through the
  generators/validators, not hand-edits to one copy only.
- Bridge protocol changes update `docs/protocol.md` and
  `mcp/test/bridge-test.mjs` in the same PR.
- Safety-relevant numbers (limits, caps, dead-man, guard
  thresholds) need a source or a TBD — never a plausible guess.

## Scope

Buildable-from-this-repo is the goal: parts, pricing, order gates,
assembly order, per-part dimensions, CAD/URDF/MJCF, movement
programming, safety bring-up. Open decisions live in
`docs/decisions.md` / `/api/decisions.json`; a PR that needs one
settled should say which, and propose the evidence that settles it.
