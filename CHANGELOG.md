# CHANGELOG

All changes are on `main` (2026-12-11, UTC). The site deploys to GitHub Pages on every push to `main`.

## Finish pass — face, run, joints, mobile, intro, MCP (2026-12-11)

Live on main with this pass. Izzo's direction: push everything live — live is main.

- **Face / likeness** — narrower oval head (skull 0.82 / 1.12 / 0.93), slimmer neck, eyes set lower, cap lowered so it does not cover the brow, glossy black hair `#0b0b0f` with clearcoat, porcelain with clearcoat + subtle mottling (face only), eagle badge rebuilt (flatter wings, star-in-circle above, shield on the chest, laurel below, scale 1.2), knee rebuilt as a smooth mechanical joint (distinct radii, gold race rings), boot foot replaced by an extruded side profile (toe taper, arch dip, heel slope), slimmer hands.
- **Run mode** — real running gait: 1.6 m/s cap, lift 12 cm, cadence to 2.45 Hz, arms pumping ±48°, elbows bent 56°, 10° forward lean, flight bounce. Run toggle in the control bar, `runmode on|off` in the console, `run <m>`, `sim_set_run` over MCP. Walk / stand / balance unchanged; dead-man and clamps still apply.
- **Joint polish** — run blend ramps over ~0.25 s, gait phase kept when the gait stops (no leg snap on restart), chrome reads correctly in the intro (environment intensity 0.85, chrome env-map clamp lifted to 1.0).
- **Mobile Drive** — header wraps so Stand / Balance / Damp / Follow cam / COM marker are all visible without horizontal scrolling; no sideways scroll; hide button is now a labelled pill (`⛶ Hide` / `▣ Show`) and stays above the full-screen canvas. Layout pattern: joystick overlaid bottom-right in the thumb zone, D-pad bottom-left, big Stand / Balance / Damp / Reset buttons overlaid on the viewport's left edge (the header mode buttons hide on mobile), status as one compact line — panels, console and joints stay in the flow below and hide behind the single hide toggle.
- **Desktop** — Kick/Reset column moved below the round record/hide buttons (they collided at 1280 wide).
- **Cinematic intro** — letterbox bars, film grain, corner credits, progress hairline; tap-to-skip on the stage (alongside Skip + Escape / Enter / Space); face shot and landing framing given more headroom for the cap.
- **Teardown** — shell hide button (overlay, teardown file untouched): hides header/panels/controls/tabBar/record button inside the iframe, stage fills the viewport, persists in localStorage.
- **MCP (server 0.2.0)** — the tools named in the API docs now exist: `get_state`, `set_mode`, `set_velocity`, `set_joints`, `set_pose`, `play_sequence`, `kick`, `reset_ball`, `stop`, plus `sim_set_run`. Bridge gained `set_mode`, `set_joints`, `set_pose`, `play_sequence`, `kick`, `reset_ball`, `set_velocity` duration. Bridge replies now carry the full documented `get_state` shape. `set_joints` rejects out-of-limit angles. Client test covers the new tools, run values, and clean bridge errors with no page connected.
- **Docs** — full README (every module, build/deploy, API endpoints, MCP setup), decisions log, sim-controls + stick doc, concept-drop note, target-face reference (written spec; binary image owed), gait doc with run mode, MCP docs updated, parts table with mass budget, state schema with run/control fields, `gait.json` run values (site + MCP copies kept identical).

## 2026-12-11 — first ten commits

- `ceefb73` — Mobile drive: hidden-controls mode fills the viewport; hide stick Kick there (23:04)
- `237fdf5` — Mobile drive: controls strip below the full-width viewport so the robot is fully visible; hide duplicate shell CA footer on module routes (23:01)
- `b454bd8` — Mobile: one-column drive, hide-controls toggle, record button, footer CA (22:58)
- `146ec3a` — Drive: sim control bar, mobile virtual stick, `?bridge=1` client; MCP: ws bridge on 8765 with `sim_*` and `sim_stick` tools; decisions.json synced to Build It; docs (22:57)
- `5b0c775` — Build It: recommended-build numbers for all six decisions (docs + site), TBD where unknown; no prices (22:43)
- `0229f92` — MCP: stdio server with get_parts/get_joints/get_decisions/get_gait, gait data feed, client test (22:42)
- `a449376` — Parts: part numbers, link types, clickable supplier links in Build It table and docs; no prices (22:42)
- `6132cc9` — Shell: cinematic intro, landing with Teardown/Drive module buttons, nav + made by Izzo credit, MCP/API page; darker glossy hair (22:41)
- `87698ff` — Site scaffold: drive app, teardown with Build It, public API data, docs, Pages workflow (22:35)
- `bf75f09` — init (22:27)
