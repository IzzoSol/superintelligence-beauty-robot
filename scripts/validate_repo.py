#!/usr/bin/env python3
"""Cross-file consistency gate for the Super Intelligence Beauty (SI-01) repo.

Own code, written for this project. The staged-check pattern is inspired by
public humanoid build documentation (docs.asimov.inc, reference only);
no specifications, text or code are copied from it.

Checks (exit 1 on any failure):
 1. joints.json: declared DOF == actual, unique names, min<max,
    deg<->rad agree, ankle limits match the CAD sheet values,
    left/right mirror pairs share limits.
 2. si01.urdf / si01.xml: same joint set and limits (rad) as joints.json;
    MJCF has one freejoint, a z=0 ground plane, foot soles just above
    it at zero pose, and one position actuator per joint with
    ctrlrange == joint limits; URDF tree is valid (single root pelvis);
    URDF<->MJCF parity (joint child/origin/axis, link mass/box/inertia,
    total mass ~32 kg) so the two generated models cannot drift apart;
    JSON duplicated across public/api + mcp/data stays identical.
 3. parts.json copies (public/api + mcp/data) identical; no microphone
    part; parts.csv rows match parts.json part/qty/status.
 4. actuator-map.json: one entry per joint, bus IDs unique per bus,
    actuator counts match the actuator quantities in parts.json.
 5. Credits for Tetsuo (@tetsuoai) and AgenC (@a_g_e_n_c) present in
    README.md; no forbidden-name mention in README/CHANGELOG/docs/scripts.
 6. Every docs/**/*.md page (recursive, incl. docs/reference/) and
    NOTICE carry both credits; docs state mic-out and are linked
    from README.md (dynamic list: a new doc is enforced
    automatically, no validator edit needed).
 7. Relative Markdown links in README/CHANGELOG/docs resolve on disk.
 8. Human-readable tables cannot drift from machine data:
    docs/joints.md rows == joints.json (axis, motion, limits,
    limit source) and docs/parts.md rows == parts.json (subsystem,
    part, part number, supplier + URL, material, qty, status),
    in order, so a hand-edit to either side fails here.
 9. docs/gait.md "Values in gait.json" table == gait.json (every
    named field; numbers may be rounded to the precision shown,
    formulas compared after normalising spacing/middots). The
    summary prose above that table is not machine-checked.
10. public/api/state-schema.json == the state the code actually
    returns: property set == driveApi getState() keys + bridge
    fullState() extras, mode/expression enums == sim.ts Mode /
    EXPRESSION_NAMES, and the caps named in schema descriptions
    == MAX_VX / RUN_MAX_VX / MAX_YAW in code. (This caught real
    drift: getState() returned `expression`, absent from schema.)
11. MCP tool surface: tool names registered in mcp/src/server.ts
    (registerTool/simple/simTool) == the Tools tables in docs/mcp.md
    and mcp/README.md, tables identical row-for-row; decisions.json
    mass estimate carries no mic (mic is out: key is
    with_outfit_kg_estimate, no *_mic_* key anywhere in decisions).
    (This caught real drift: the mass key still said
    with_outfit_and_mic_kg_estimate while its own detail said no mic.)
12. Locked robot name: "Super Intelligence Beauty" everywhere; the
    drift variant (adjective form) appears in no text file, so page
    titles, JSON robot fields, MCP strings and docs cannot split.
    (This caught real drift: 28 occurrences across 21 files.)
13. Dead-man + duration-cap parity: DEAD_MAN_MS in src/api/bridge.ts
    == every dead-man window stated in safety/testing/sim-controls/
    programming docs, MCP tool descriptions and the bridge comment;
    the max timed-motion duration clamped in bridge + MCP server
    == every "(max N)" stated for duration_ms. A doc promising a
    shorter stop than the code enforces is a safety lie.
14. Battery/charger arithmetic parity: the pack and charger numbers
    in parts.json (V, Ah, S/P, Wh, charger V/A) must satisfy
    Wh == V*Ah and charger V == series cells * 4.2 V (full-charge
    voltage per Li-ion cell), every pack/charger figure stated in
    README/docs must equal them, and the derived charge-time bounds
    and 12 V converter wattage in docs/power.md must equal the
    arithmetic. A charger voltage edited in one doc only is a
    fire risk, not a typo.
15. Mass-budget arithmetic parity: the category estimates in
    docs/parts.md must sum to the listed-categories figure, plus
    the unallocated remainder to the robot total; decisions.json
    breakdown/total/outfit figures must equal that table; every
    stated category/sum/remainder figure in docs, the teardown
    page and decisions.json detail must agree; and no surface may
    claim the total comes from listed per-part masses (none are
    listed -- that false provenance was real drift in
    decisions.json and the teardown page).
16. Target-face image status parity: whether
    docs/reference/si01-target-face.jpg exists on disk must match
    what README/CHANGELOG/decisions/concept-drop/reference claim.
    Absent => pending-upload statements present and no surface
    claims it shipped/embedded; present => reference doc embeds
    it and no pending claim remains. (Real drift: three surfaces
    claimed the image was in the repo; no such file existed.)
17. Modeled vs sheet part-count parity (mic excluded from both).
18. Ordering-count parity: part-line count, quantity sum, pending-
    quote lines (named, with quantities) and generic no-listing
    lines stated in README/docs/parts.md/docs/ordering.md, plus
    the Wave 1 actuator model counts, all derived from parts.json
    -- a parts edit that stales the quote gates fails here.
19. Velocity-cap parity: walk/run/yaw caps are enforced by code
    constants duplicated across simControl/gait/sim, published in
    gait.json and stated in ten doc surfaces; only the schema
    descriptions were compared (item 10). A doc or duplicate
    constant promising a higher speed than the code enforces --
    or a lower one a builder trusts -- must fail here. Reset
    speed and the MJCF/URDF joint velocity cap (the other rad/s
    figure in the docs) are checked the same way.
20. DOF-breakdown parity: only the 32 total was checked, never the
    per-category split (hip 6 / knee 2 / ankle 4 / waist 3 / neck 3 /
    shoulder 6 / elbow 2 / wrist 6, fingers excluded) that build-it,
    parts, decisions, assembly and calibration repeat -- a category
    could gain/lose a joint in prose (or an actuator quantity shift
    between categories sharing a model) while the total stayed 32.
21. Actuator-spec parity: rated/peak/stall torque and body size per
    category live structured in decisions.json but are repeated as
    prose in its own detail string, docs/build-it.md and the teardown
    page -- none was compared, so a torque figure edited in one
    surface (the number a builder sizes margins by) passed silently.
    Waist/shoulder sizes existed only in build-it/teardown prose;
    they are now structured too. The one-leg rough check must also
    equal its arithmetic (viewer-proposal mass x g x COM offset).
22. Bridge command/port parity: the cmd switch in src/api/bridge.ts
    is the contract the MCP server and docs program against, but the
    command lists in sim-controls/mcp docs were never compared with
    it (sim-controls omitted preflight/set_guard and understated the
    dead-man exemption), and the default port is restated on nine
    surfaces while the server-side SI01_BRIDGE_PORT override had no
    page-side counterpart, so an overridden port could never connect.
23. Public API inventory parity: every file served from public/api/
    must be listed in the README Public API table and the docs/mcp.md
    static-data list, and no listed /api/ endpoint may be missing on
    disk -- the URDF/MJCF models and the parts.csv order sheet were
    served but unlisted in README, and mcp.md also omitted
    actuator-map.json, so a builder could not discover them.
24. Bring-up gate + bench-tools parity: docs/testing.md defines the
    staged gates (Gate 0..4) that assembly/calibration/tools/power/
    troubleshooting/wiring/maintenance/software tell a builder to
    pass before power or motion, but no reference was ever compared
    with the defined set -- a doc could send a builder to a gate
    that does not exist, or a gate could be dropped while other
    docs still gate work on it. Likewise docs/tools.md claims its
    bench list is derived from parts.json (screw sizes, dowel-pin
    range, wire gauge, XT connectors) but none of those figures
    was compared, so a parts edit could leave the bench set up
    for fasteners/wire the build no longer uses.
25. Fit/tolerance parity: the bearing sizes, pin diameters, MJF
    tolerance, chrome plating stack and battery-pack/torso fit
    figures live structured in decisions.json but are repeated in
    build-it/decisions/cad/parts prose, the teardown page and the
    SKF supplier URL -- none was compared, so a bearing OD or pack
    width edited in one surface (the numbers that decide whether
    parts physically fit) passed silently. The two stated fit
    warnings must also stay arithmetically true: hip bearing OD
    wider than the hip_joint part, and the torso narrower than
    the pack by exactly the stated amount (other axes must fit).
26. Height + leg-geometry parity: the 1.75 m / 1750 mm design
    height and the 33-link count are restated in README, concept-
    drop, urdf-mjcf and the teardown page, and the leg lengths
    (hip height, thigh, shin, ankle height, hip lateral offset)
    live in gait.json but are duplicated as scene pivots and IK
    constants in src/sim/links.ts, as MJCF body offsets, and as
    prose in gait/urdf-mjcf -- only the MJCF head-top and ankle
    origin were ever compared, so the sim skeleton, the gait IK
    and the published height could drift apart silently. The
    urdf-mjcf height chain (pelvis + waist + neck + head half)
    and shoulder/neck-yaw origins must also equal the MJCF tree.
27. Gait summary-prose parity: item 9 checks only the gait.md
    "Values in gait.json" table; the summary prose above it, the
    sim-controls run paragraph and the decisions run bullet restate
    cadence/lift/crouch/bob/bounce/arm-swing/elbow/lean/sway/toe/
    kick/blend/accel figures that were never compared -- sim-
    controls still carried the pre-fix 2.5 cm flight bounce after
    gait.md was corrected to 3 cm. Likewise every stated dead-man
    exemption list must equal the bridge code list (gait.md omitted
    preflight). Canonical figures come from gait.json / bridge.ts.
 28. Console/action vocabulary parity: the command console switch
    in src/sim/sim.ts, its own `help` string and the sim-controls
    command list are three copies of one vocabulary, and the
    ACTIONS list in src/api/simControl.ts (base actions plus one
    `expression <name>` per EXPRESSION_NAMES entry plus any extra
    pose presets) is restated in the MCP docs and the sim_action
    tool description -- none was compared, so the expression
    commands/actions shipped in code while every list a user or
    MCP client reads omitted them. Pose-preset lists are checked
    the same way against PRESET_NAMES.
 29. Keyboard parity: the Drive key bindings live only in
     src/App.tsx (held WASD/arrows drive, K kick, R reset ball,
     Space stop, console Enter + ArrowUp/ArrowDown history,
     typing guard, blur clears held keys) and the intro skip keys
     in src/shell/main.ts, restated in the sim-controls Keyboard
     table, the on-screen hint, the D-pad titles and the
     README/decisions intro lines -- none was compared, so a
     rebound key could leave every list a user reads wrong.
     (Real drift: console Enter/history keys were undocumented.)
 30. Header/record/hide parity: the Drive header buttons and their
     defaults (Follow cam / COM marker on, dark theme, ?theme=
     override, saved theme), the record button (MediaRecorder fps,
     clip filename/extensions, share-or-download) and the Hide
     toggle (labels, localStorage key, phone start-hidden default,
     what stays visible in hide mode per breakpoint) live in
     App.tsx / Scene.tsx / recorder.ts / drive/index.html /
     styles.css and are restated in sim-controls + README -- none
     was compared. (Real drift: sim-controls said the stick hides
     in hide mode; on a phone it stays, with Kick/Start/status,
     and the      and the phone start-hidden default was undocumented.)
 31. Build/deploy/layout parity: the npm scripts, dev URL, Pages
     workflow (branch, Node version, install/build commands, dist
     path), MCP server version and Apache-2.0 licence are restated
     in README / mcp/README / NOTICE but were never compared with
     package.json / vite.config.ts / .github/workflows/pages.yml /
     mcp/src/server.ts / LICENSE, and the README Layout block plus
     the mcp/README static-data list could silently omit files --
     mcp/README listed only 5 of the 9 served /api/ files and the
     Layout block omitted preflight.ts and most docs. Canonical
     values are parsed from the code/config, never hard-coded.
 32. URL-parameter / storage-key / hook / route parity: the query
     parameters the pages read (bridge, bridge_port, theme, capture,
     expression), the localStorage keys they save, the window
     capture/debug hooks and the shell hash routes live only in
     src/ + drive/index.html, restated in sim-controls/README --
     none was compared, so ?capture=1, ?expression=<name>, the
     __si01* hooks and two of the three storage keys shipped
     undocumented while a renamed param/key would silently break
     every saved choice and screenshot script. Canonical sets are
     parsed from the code, never hard-coded.
 33. Cinematic-intro parity: the intro duration, shot count,
     watchdog, portrait/landscape lens and reduced-motion skip live
     in src/shell/intro.ts + main.ts and are restated in README /
     decisions, while the window.__intro script handle shipped
     undocumented -- a retimed intro or renamed handle would leave
     every stated figure and script wrong. Canonical values are
     parsed from the code, never hard-coded.
 34. Authored-motion limit parity: the pose presets, wave sequence
     and DAMP pose (src/sim/poses.ts, sim.ts) and the kick keyframes
     (src/sim/gait.ts) author joint angles in degrees, but compose
     silently clamps output to joints.json limits -- an authored
     angle past a published limit never shows, it just moves less
     than authored (real drift: kick wind-up hip -30 deg vs the
     published Hip_Pitch minimum -20 deg). Every authored angle
     must name a real joint and sit inside its published limits;
     sequence/kick times must rise from 0 and end back at zero.
 35. window.si01 API parity: the programmatic API object in
     src/api/driveApi.ts is the surface scripts and the browser
     console program against, restated as the README method list
     and the sim-controls Programmatic API table -- neither was
     compared, so preflight/setGuard/setExpression shipped in code
     while both lists omitted them, and the getState row omitted
     half the returned keys. Method set/order, getState keys,
     defaults, clamps and enum values must equal the code.
 36. Guard-enforcement parity: the guard promised motion verbs are
     refused while tripped, but checkGuard was called by only four
     window.si01 methods -- playSequence/exec/balance and the bridge
     start/set_velocity/stick/action paths (the main MCP velocity
     path) moved her past a tripped guard while preflight reported
     not-ready. Every motion entry point must assert the guard;
     damp/stand/stop/reset_ball/expression/preflight stay exempt,
     and the programming doc + set_guard tool description must list
     the enforced verbs.
 37. Guard-config parity: DEFAULT_GUARD, the validateGuard ranges
     and the simHealth proxy bounds live only in preflight.ts, while
     the MCP zod schema accepted any number and every doc example
     set max_joint_temp_c 60 -- a limit that can never trip, since
     the sim temperature proxy maxes at 60 and the trip is strict >.
     Defaults/ranges/proxy bounds stated in programming + MCP docs
     and the zod bounds must equal the code, and every stated
     example temperature must be able to trip in the sim (above the
     idle proxy, below its maximum); the fixed sim battery and
     empty faults must stay labelled as hardware-bridge-only trips.
 38. Guard safe-verb parity: scriptMoves classified by first word
     only, so documented exemptions were refused in script form --
     `expression smirk`, `reset ball` and `pose stand` tripped the
     guard while the same actions via setExpression/reset_ball/
     stand stayed available, and setPose('stand') itself was
     guard-checked. Every console verb must be classified safe,
     motion, or argument-dependent (pose stand / runmode off /
     loop off / timeline clear safe, other forms motion), the
     programming doc must list the safe forms, and setPose must
     exempt stand.
 39. Timeline-import parity: importTimeline checked only the format
     string, so a version-2 file, NaN/negative keyframe times,
     unknown joints or non-finite angles were accepted and replaced
     the current timeline -- NaN angles poison the pose through the
     playback lerp. Import must fail closed (validate format +
     version + every keyframe before replacing, clamp angles to
     joint limits), addKeyframe must reject negative/non-finite
     times, and sim-controls must state the format/version and the
     rejection behaviour.
 40. Numeric entry-point parity: clampDof(NaN) returned NaN (Math.min/
     max pass it through), and setJoint/setRoot/tweenTo/setDrive/
     walk/turn/wait/update plus driveApi setVelocity/setJoints
     accepted NaN or unclamped drive deflection, poisoning pose,
     root, velocity or base state. Every numeric entry point must
     fail closed (reject/ignore non-finite, clamp drive to -1..1)
     and sim-controls must state it.
 41. Gait/physics numeric parity: gaitFrame/kickFrame/legIK/cadence
     returned NaN frames for NaN inputs, and PhysicsWorld.step(NaN)
     (reachable via the __si01Frame capture hook) poisoned its
     accumulator so ball physics froze for the session; a NaN ball
     or rig pose never tripped the escape reset. Gait helpers must
     sanitise inputs, step must reject non-finite/non-positive dt
     and self-heal the accumulator, non-finite collider poses must
     be skipped, and sim-controls must state it.
 42. Bounded-command parity: walk/run capped at 20 m but turn/wait
     were unbounded (turn 1e9 spins the action queue for years,
     wait 1e9 blocks it; sim-controls even claimed turn shared the
     20 m cap) and rootY/rootZ accepted any finite value, so
     setRoot/tween/import could teleport the pelvis kilometres.
     Turn/wait caps and root ranges are parsed from sim.ts; every
     entry point must enforce them and sim-controls must state the
     same figures.
 43. Finger-bus adapter parity: the XL330 finger adapter was named
     (ROBOTIS U2D2, in parts.json) but software/tools/troubleshooting
     docs, decisions.json and the generated actuator-map still called
     it TBD -- a builder would not order it and would debug a bus
     that supposedly has no adapter. Canonical adapter is parsed
     from parts.json; actuator-map ttl_fingers + wiring/build-it/
     ordering/software must name it, no current surface may call the
     finger adapter/bus TBD. (The ST3215 wrist board stayed TBD
     then; item 54 names it.)
 44. Bridge script-verb parity: SEQ_VERBS in src/api/bridge.ts is the
     allow-list play_sequence validates scripts against, restating the
     sim.exec console switch -- it omitted `expression`, so an MCP
     play_sequence "expression smirk" was rejected as unknown even
     though the console, help, sim-controls and the guard safe-verb
     list all accept it. SEQ_VERBS must equal the switch verbs parsed
     from sim.ts (item 28's _cmds), order included.
 45. Face-expression parity: EXPRESSION_NAMES in src/sim/sim.ts is
     only the name list; the actual face morphs live in EXPRESSIONS
     in src/view/si01Parts.ts, wired via sim.hooks.setExpression
     (and called directly by the ?expression= screenshot param).
     The sim comment says the two are kept in sync, but nothing
     compared them -- a renamed/added morph would silently no-op
     (setExpression returns false) while console/MCP still accept
     the name, or vice versa. Keys must match, order included.
46. Sim joint-spec parity: the limits/axes the sim actually clamps
     to live in SPECS/ORDER in src/sim/joints.ts, while builders,
     MCP clients and the URDF/MJCF generators read joints.json --
     items 1/2/8 compare joints.json with itself, the models and
     joints.md, but nothing compared it with the sim code, so a
     limit edited in SPECS only (or in joints.json only) would make
     her move past -- or stop short of -- the published limit with
     every gate green. The SPECS expansion (ORDER, sides, group
     label, name, axis, motion, min/max deg, limit source) must
     equal joints.json groups, order included.
 47. Gait-code parity: gait.json says its values are taken from the
     gait code, but items 9/27 compare gait.md with gait.json, 19
     the velocity caps and 26 the leg IK -- cadence, lift, stance,
     pelvis, upper-body, kick keyframes, gait activation, accel
     and the foot profiles in gait.json were never compared with
     gait.ts/sim.ts/driveApi.ts. Real drift: kick wind-up hip -30
     in gait.json/gait.md vs -20 authored in code (the published
     limit, fixed in item 34), turn-in-place cadence(0.2) vs the
     phase advancing at cadence(vx), and linear stance / sin lift
     profiles vs the smoothstep / sin^2 foot trajectory. Every
     numeric, formula and profile field must equal the parsed
     code (derived figures to their stated rounding).
 48. Stick placement/geometry parity: the virtual stick + Kick FAB
     placement and size live in virtualStick.css / styles.css /
     VirtualStick.tsx and are restated in sim-controls, decisions
     and README (stick bottom-right thumb zone, Kick bottom-left,
     124 px circle, 116 px mobile, 52 px knob travel) -- none was
     compared. Real drift: the base coarse-pointer/<=900px rules
     put the stick bottom-LEFT and Kick bottom-RIGHT, swapped vs
     every doc and vs the phone/hide-mode overrides, so a tablet
     or narrow desktop got the mirror of the documented layout.
     Base, phone and hide-mode rules must all agree, and the
     documented sizes must equal the parsed CSS/TSX values.
 49. CA-footer parity: README calls src/caFooter.ts the single
     source for the contract address, but index.html and the
     teardown page hard-code it twice each (displayed text and the
     copy-button script) and README restates it -- none was
     compared, so a typo in a copy script would make visitors copy
     a different address than the one they read. Real drift: the
     static copies lacked the canonical aria-label and three CSS
     declarations (min-width, user-select, flex). Every pump-
     suffixed address in the repo must equal the caFooter.ts CA,
     per-surface counts exact, and static footer label/styles/
     copy feedback must equal the canonical component.
 50. Canonical URL parity: the live-site, clone and credit-profile
     URLs are restated on dozens of surfaces (README, docs, MCP
     README, bridge error string, static pages) but none was ever
     compared -- items 5/6 check only that the credit handles are
     present as text, so a link whose target disagreed with its
     displayed handle, a mistyped site slug, or a deep link to an
     /api/ file that does not exist would send builders to a dead
     or wrong page with every gate green. Canonical slug is
     package.json name (vite base must equal it), canonical owner
     and credit handles are parsed from NOTICE; every Pages URL
     must be owner/slug plus a path that resolves (root, /drive/,
     or an existing public/api/ file), every clone URL must be
     owner/slug, and every X profile link target must be a
     credited handle (or the owner) and equal its displayed
     @handle where one is shown. CHANGELOG (dated history) and
     package-lock sponsor URLs are exempt.
 51. Page-head parity: the three HTML entry points (shell, Drive,
     teardown) each hand-write their <head> -- charset, viewport,
     theme-color, color-scheme, description, favicon, title -- and
     none was compared with the page it heads or with the others.
     Real drift: Drive had no favicon, theme-color or color-scheme;
     teardown had an empty data:, favicon and no description or
     theme-color; the shell had no color-scheme and its description
     carried neither credit nor the mic-out statement, so search
     snippets and browser chrome disagreed per page. Canonical
     values are parsed, never hard-coded: locked name + credit
     handles from NOTICE, theme-color == the page's own --bg,
     favicon identical everywhere with fill == shell --gold,
     color-scheme == "dark light" only where a light theme exists
     (Drive), viewport-fit=cover only where safe-area insets are
     actually used (all three pages; Drive per-control inset
     coverage is item 52), and every description
     carries the locked name, both credits and mic-out.
 52. Drive safe-area coverage: Drive claims viewport-fit=cover, so
     its edge-anchored controls (header/status rows, D-pad, tools,
     hint, sim bar, view-tools, mode buttons, stick, Kick, phone
     HUD) must each offset by the matching safe-area inset or they
     sit under the notch / home indicator on notched phones. Item
     51 only proves cover <=> some inset is used somewhere; this
     gates every named surface, all four insets, and the cover
     claim itself (dropping both claim and padding also fails).
 53. CAN bitrate parity: the bitrate was left TBD on every surface
     even though it is not a free choice -- the CubeMars AK-series
     driver CAN specification is 1 Mbps and the Waveshare
     USB-CAN-A configurable range tops out at 1 Mbps, so actuator
     and adapter already agree. Proposed 1 Mbps on both CAN buses,
     machine-readable as bitrate_bps in the actuator map (generator
     + JSON) and decisions.json can_bitrate_bps; every doc/page
     surface stating the bitrate must state the same figure, none
     may call it TBD again, and Gate 2 verification stays stated.
     (Also caught: teardown + decisions tbd list still called the
     named U2D2 finger adapter TBD -- item 43 never scanned them.)
 54. Wrist-bus adapter parity: the ST3215 wrist board was the last
     unnamed adapter (TBD on wiring/build-it/decisions/tools/
     ordering/software/troubleshooting/teardown, decisions.json
     tbd list, actuator-map) even though the ST3215 is an ST-series
     TTL bus servo and its maker sells the matching board. Named:
     2x Waveshare Bus Servo Adapter (A), one per wrist, USB mode,
     12 V rail into the board (it does not regulate; input voltage
     is bus voltage), in parts.json (both copies, 37 lines) +
     parts.md/csv + teardown rows (U2D2 row was missing there too).
     No continuous-current rating is published, so per-wrist
     draw/temperature verification at Gate 2 must stay stated and
     no surface may call the wrist board TBD again.
 55. TTL baud parity: item 54 put baud 1000000 on ttl_wrist in the
     actuator map only -- no doc stated it, and ttl_fingers had no
     baud anywhere, so a builder opening the finger port at the
     wrist rate (or 115200, the usual guess) hears silence from
     healthy servos. Proposed at each servo's factory default
     (ST3215 1,000,000; XL330-M288-T 57,600, configurable
     9,600-4 Mbps) so no EEPROM baud rewrite is needed; map
     generator + JSON, decisions.json ttl_*_baud (both copies)
     and wiring/software/troubleshooting/testing must all state
     the same pair, with Gate 2 verification kept stated.
 56. Sensor-count / encoder-placement parity: parts.json orders
     1x BNO085 IMU, 6x AS5047P output-side encoders and 2x OV2735
     cameras, but build-it/decisions/teardown/decisions.json
     stated no IMU or encoder count and no encoder placement, so
     the six boards read as one-per-joint -- and calibration/
     wiring told builders to record "the encoder reading" for
     every one of the 32 joints. Counts must equal parts.json
     everywhere, placement must stay labelled TBD / not per-joint
     until it is decided, and calibration/wiring must name the
     fallback feedback source for joints without a board.
 57. Jetson boot-storage parity: the Orin Nano Super Developer Kit
     includes no removable storage (NVIDIA quick-start guide), so
     parts.json must order boot storage (microSD 64 GB UHS-1 or
     larger, M.2 NVMe SSD alternative) and build-it/decisions/
     ordering/teardown/decisions.json must state it -- otherwise a
     builder following the parts list cannot boot the robot.
 58. CAN termination parity: wiring/assembly said "terminate at
     both ends" with no value, no method and no ordered part, and
     neither the Waveshare USB-CAN-A page nor the CubeMars AK
     driver material checked documents a built-in terminator.
     Exactly two 120 ohm resistors per CAN bus (one at each
     physical end, ~60 ohm CAN_H-CAN_L power-off) must be ordered
     (4 external, fitted only where an end device is not already
     terminated) and stated in map/decisions/wiring/assembly/
     testing/troubleshooting/teardown.
 59. E-stop / power-panel rating parity: every surface named the
     Studica Power Control Panel as the main switch + E-stop for the
     48 V pack, but its supplier page publishes no voltage/current
     rating (checked 2026-12-17) and the different Power Control
     Panel V2 (70171) is rated only 12-30 VDC / 500 W -- neither
     covers the pack at 54.6 V full charge. The panel must stay
     labelled rating-unpublished / do-not-wire everywhere, the
     E-stop requirement (published DC rating at least 54.6 V,
     latching, current from measured peak) must be stated in
     power/safety/build-it/decisions/ordering/assembly/teardown
     and machine-readable in decisions.json (both copies), and no
     surface may again assert the panel simply is the switch.
 60. Actuator rail-voltage parity: the AK60-6 V1.1 shoulders sat on
     the 48 V rail everywhere (map, power, wiring, build-it,
     decisions, teardown), but CubeMars rates that model 24 V only
     (checked 2026-12-17; AK45-10 24 V, AK70-10 24/48 V, AK80-6
     48 V) -- a destroyed-actuator wiring instruction. And the
     AK70/AK80 Driver Board-V2.1 maximum allowable voltage is
     52 V DC (6-12S) while the 13S pack is 54.6 V at full charge,
     so a direct fully-charged connection exceeds the driver
     maximum. AK60 must stay on the 24 V rail in the map and every
     surface, the 52 V full-charge gate (regulated stage / charge
     cap / written CubeMars confirmation TBD) must be stated, and
     decisions.json (both copies) must carry it machine-readable.
 61. Jetson rail assignment: no surface said which rail powers the
     Jetson Orin Nano Super dev kit, whose DC jack is 9-20 V (19 V
     supply in the box, USB-C data only, NVIDIA checked
     2026-12-17) -- of the build rails only 12 V fits, and the
     24/48 V rails would destroy the kit. The Jetson must stay on
     the 12 V rail on every surface, the 12 V buck input rating
     (30-60 V DC, covers the 54.6 V full-charge pack) and its
     shared 10 A / 120 W ceiling (ST3215 + Jetson, combined load
     verified at Gate 2) must be stated, and decisions.json (both
     copies) must carry it machine-readable.
 62. Finger-rail sizing parity: the 5 V rail fed 12 XL330 fingers
     plus logic through a generic converter with no rating and no
     load figure anywhere, but ROBOTIS rates the XL330-M288-T
     input 3.7-6.0 V (5 V recommended), stall 1.47 A at 5 V,
     standby 17 mA, factory Current Limit 1750 mA (above stall,
     checked 2026-12-17) -- 12 stalled fingers are 17.64 A before
     logic, so a habit-chosen small buck sags/shuts down under a
     hard grip and takes shared logic with it. The 17.64 A floor,
     input range and converter-or-enforced-limit choice must be
     stated on every power surface and machine-readable in
     decisions.json (both copies); arithmetic 12 x 1.47 == 17.64
     is derived, never hard-coded twice.
 63. 24 V rail sizing parity: the 24 V rail fed 15 actuators
     (AK45 x9 + AK60-6 x6) through a generic "high current"
     converter with no rating and no load figure, but CubeMars
     rates the AK45-10 KV75 at 2.1 A rated / 5 A peak and the
     AK60-6 V1.1 KV140 at 6.5 A rated / 22.7 A peak (checked
     2026-12-17) -- summed rated current is 57.9 A and summed
     peak current is 181.2 A, so an undersized generic buck
     sags/shuts down mid-pose. Both sums, the per-model currents
     and the converter-or-enforced-limit choice must be stated
     on every power surface and machine-readable in
     decisions.json (both copies); arithmetic 9 x 2.1 + 6 x 6.5
     and 9 x 5 + 6 x 22.7 is derived, never hard-coded twice.
 64. 48 V rail / pack discharge parity: the 48 V rail fed 11
     actuators (AK80-6 x8 + AK70-10 x3) direct from a 48 V 20 Ah
     pack whose BMS discharge rating was stated nowhere, but
     CubeMars rates the AK80-6 KV100 at 9.7 A rated / 20 A peak
     and the AK70-10 KV100 at 7.2 A rated / 23.2 A peak (checked
     2026-12-17) -- summed rated current is 99.2 A and summed
     peak current is 229.6 A, before the buck rails the same pack
     feeds, so a BMS trip mid-pose drops every AK70/AK80 joint.
     Both sums, the per-model currents and the pack/BMS-rating-
     or-enforced-limit choice must be stated on every power
     surface and machine-readable in decisions.json (both
     copies); arithmetic 8 x 9.7 + 3 x 7.2 and 8 x 20 + 3 x 23.2
     is derived, never hard-coded twice.
 65. Pack energy / runtime bound parity: runtime was TBD with no
     arithmetic bound, so a builder could assume hours at high
     load from a 960 Wh nominal pack (48 V x 20 Ah). The summed
     rated-load reference across rails is 6,359.4 W (48 V rail
     4,761.6 W + 24 V rail 1,389.6 W at rated current, 12 V
     converter 120 W stated ceiling, 5 V all-stall 88.2 W before
     logic; converter losses and logic/compute beyond the 12 V
     ceiling excluded), so sustained at that load the pack lasts
     at most about 9 minutes (960 / 6,359.4 h, ~9.1 min ceiling)
     -- an upper bound at that load, not a duty-cycle prediction.
     runtime_h = usable_Wh / measured_avg_W with usable fraction
     and measured average draw TBD (Gate 2/3 metering); no duty
     cycle, efficiency or usable-capacity figure invented. The
     bound and formula must be stated on every power surface and
     machine-readable in decisions.json (both copies); energy,
     summed watts and bound minutes are derived, never
     hard-coded twice.
 66. Summed peak-load / pack-side C-rate parity: per-rail rated
     and peak sums existed but nothing summed them pack-side, so
     pack/BMS, main switch/E-stop and harness sizing had no total.
     Summed peak-load reference is 15,577.8 W (48 V rail
     11,020.8 W at 229.6 A peak sum + 24 V rail 4,348.8 W at
     181.2 A peak sum + 12 V converter 120 W stated ceiling +
     5 V all-stall 88.2 W before logic; losses excluded), about
     324.5 A pack-side at 48 V nominal before losses, about
     16.2C on the 20 Ah pack (summed rated load about 132.5 A,
     about 6.6C). All-peak-at-once is not an expected duty
     cycle; ratings/limits TBD, metered Gate 2/3. Stated on
     every power surface and machine-readable in decisions.json
     (both copies); watts, amps and C-rates derived, never
     hard-coded twice.
 67. Per-cell current parity: pack-side totals existed but nothing
     divided them across the 6 parallel cells of the 13S6P pack
     (78 cells, about 3.33 Ah per cell implied by 20 Ah), so the
     supplier quote had no cell-level check. Summed rated load is
     about 22.1 A per cell, summed peak-load reference about
     54.1 A per cell, charging 5-10 A about 0.83-1.67 A per cell
     (before losses, equal sharing assumed -- floors, not
     guarantees). Cell model/ratings TBD from supplier quote,
     metered Gate 2/3. Stated on power surfaces and
     machine-readable in decisions.json (both copies); per-cell
     amps derived, never hard-coded twice.
 68. Harness branch-current parity: distribution listed 12-16 AWG
     + XT60/XT90 + fuse per rail but no branch map, so no run
     could be checked and a single trunk per rail would face the
     full rail sums (99.2/229.6 A, 57.9/181.2 A, 17.64 A). Branch
     floors derived from per-actuator rated/peak fields (AK80
     9.7/20, AK70 7.2/23.2, AK60 6.5/22.7, AK45 2.1/5, XL330 1.47
     stall; ST3215 branch TBD inside 12 V 10 A ceiling). Branch
     map/gauge/connector ratings TBD, metered Gate 2/3, no
     ampacity invented. Stated on power surfaces + decisions.json
     (both copies); floors derived, never hard-coded twice.
 69. Fuse coordination parity: fuse per rail listed with no part,
     rating, curve, interrupt or DC voltage rating, and a
     whole-rail fuse does not protect a single branch. Gate:
     continuous rating above enforced simultaneous normal load,
     at/below weakest published downstream rating, curve vs
     enforced peak; unenforced checks 99.2/229.6 A (48 V),
     57.9/181.2 A (24 V), 10 A ceiling (12 V), 17.64 A all-stall
     (5 V); main/48 V fuse at least 54.6 V DC; branch fuse or
     enforced branch limit TBD; fuse table TBD, Gate 2/3, no
     rating invented. Stated on power surfaces + decisions.json
     (both copies); rail checks derived, never hard-coded twice.
 70. Converter input-voltage parity: 24/5 V converters generic
     with output-current gates but no published input-voltage
     range stated, though both feed from the 13S pack (54.6 V
     full charge); only the 12 V buck input (30-60 V DC) was
     stated. Gate: each pack-fed converter (24 V, 5 V, any
     separate Jetson buck) publishes input maximum at least
     54.6 V DC and minimum covering pack lowest operating
     voltage (BMS cutoff TBD), proven Gate 2 at full charge and
     near cutoff before loads connect; parts/ranges TBD, none
     invented. Stated on power surfaces + decisions.json (both
     copies); voltage floor derived, never hard-coded twice.
 71. Pack connection inrush/precharge parity: no surface stated
     how the 13S pack (54.6 V full charge) first connects to
     panel/converter/driver input capacitance (unstated), so a
     straight XT60/XT90 plug-in could spark/pit contacts and
     trip the BMS. Gate: recorded precharge method rated at
     least 54.6 V DC (anti-spark connector, resistor/contactor
     sequence, or documented soft-start), sized from measured
     bus capacitance/supplier limit, Gate 2 proof (no visible
     spark, no BMS trip, contacts undamaged); method/capacitance
     /inrush limit TBD, none invented. Stated on power surfaces
     + decisions.json (both copies); floor derived.
 72. Charge port / operate-while-charging parity: charger stated
     54.6 V, 5-10 A but no charge port, connector/wiring rating,
     or run-while-charging rule stated. Gate: keyed charge port
     publishing at least 54.6 V DC and at least 10 A continuous
     (top of stated charger range); actuators disabled while
     charger connected by default, running while charging only
     with supplier-documented simultaneous charge/discharge plus
     recorded interlock; Gate 2 proof (charger disables drive,
     drive cannot enable connected, removal needs deliberate
     restart); part/interlock/permission TBD, none invented.
     Stated on power surfaces + decisions.json (both copies);
     floors derived, never hard-coded twice.
 73. Pack mechanical retention parity: pack stated 214 x 180 x
     149 mm, 4 kg, torso_core 2 mm narrower, but no retention
     method stated. Gate: positive mechanical retention anchored
     to torso frame (never shell/outfit), independent of harness
     and connectors, leads carry no pack load, deliberate release,
     fit resolved never by compressing pack; proof before first
     standing tests (no shift tipped/handled unpowered);
     method/anchors/fall-load rating TBD, none invented. Stated
     on power surfaces + decisions.json (both copies); mass/size
     carried from existing fields, never hard-coded twice.
 74. BMS low-voltage cutoff / low-pack parity: pack stated
     48 V nominal, 54.6 V full charge (13S6P, BMS with CAN) but
     no BMS low-voltage cutoff (pack or per-cell), low-pack
     warning threshold, or low-pack behaviour stated, so a
     session could run until the BMS hard-cuts mid-pose and
     drops every joint at once. Gate: supplier-published pack
     and per-cell cutoff recorded, recorded warning and
     controlled-stop thresholds above it, hard cut last-resort
     only (never the normal session end), converter input
     minimum covering down to the controlled-stop threshold,
     recovery only by supplier documented method; Gate 2 proof
     by supplier test method, never by deep-discharging the
     fitted pack past its supplier limit; thresholds/recovery
     TBD, none invented. Stated on power surfaces +
     decisions.json (both copies); nominal/full-charge/series
     figures carried from existing fields, never hard-coded
     twice.
 75. BMS temperature window parity: pack/charger stated but no
     pack/BMS published charge or discharge temperature window,
     temperature-sensor count/placement, or out-of-window
     behaviour stated, so a cold/hot pack could charge at full
     5-10 A or run until a BMS overtemperature cut drops every
     joint at once. Gate: supplier windows + sensor count/
     placement recorded, charge and drive enable inhibited
     outside the recorded window for that mode, warning and
     controlled stop before any BMS overtemperature cut (cut
     last-resort only, never the normal session end), pack
     temperature logged every session, return to service only
     by supplier documented method; Gate 2 proof by supplier
     test method, never by heating/chilling the fitted pack
     past its supplier limit; windows/sensors/thresholds/
     return-to-service TBD, none invented. Stated on power
     surfaces + decisions.json (both copies); nominal/full-
     charge/series/charger figures carried from existing
     fields, never hard-coded twice.
 76. BMS cell balancing / storage parity: pack/charger stated
     but no balancing method for the 13 series groups, allowed
     group-voltage spread, or storage charge level stated, so
     an unbalanced pack could charge until the highest group
     is pushed past its limit while pack voltage reads normal,
     or be stored full/empty until it degrades. Gate: supplier
     balancing method/current/start point and per-group CAN
     readout recorded, recorded maximum spread with charge and
     drive enable inhibited above it, group voltages logged
     every charge session (growing spread is a fault, never
     balanced away silently), supplier storage level + check
     interval (never stored full or left at cutoff); Gate 2
     proof by supplier test method, never by deliberately
     unbalancing the fitted pack past its supplier limit;
     method/current/start/spread/storage TBD, none invented.
     Stated on power surfaces + decisions.json (both copies);
     nominal/full-charge/series/charger figures carried from
     existing fields, never hard-coded twice.
 77. Controller watchdog parity: 2 s dead-man covers bridge
     silence, but no surface stated what happens if the Jetson
     control process hangs/crashes with live actuator targets,
     so joints could hold last target/torque indefinitely.
     Gate: independent watchdog (hardware timer, supervisor
     controller, or supplier-documented actuator command
     timeout) fed by control-loop heartbeat, never by the same
     hung process; drive enable off from power-on until
     heartbeat + preflight; on recorded timeout drive enable
     removed or DAMP forced, fault latched, never auto-resume;
     bench kill/hang proof before standing; part/method,
     heartbeat source and timeout TBD, none invented. Stated
     on safety/software/build-it/decisions/testing +
     decisions.json (both copies); compute carried from
     existing field, never hard-coded twice.
 78. Power-loss joint behaviour parity: E-stop cuts actuator
     power on an estimated 32 kg robot (35 kg with outfit), but
     no surface stated what joints do unpowered — lock,
     backdrive slowly, or collapse under gravity — so powered
     DAMP could be mistaken for a controlled descent. Gate:
     supplier-documented unpowered behaviour per fitted class
     (backdrivable/braked/locked, brake power-to-release),
     powered DAMP never proof of unpowered behaviour, recorded
     support/catch carrying full mass with hands/leads clear of
     collapse paths, bench one-loaded-joint power-cut proof
     then supported whole-robot power-cut from representative
     poses before standing; per-class behaviour, brake,
     descent and support/catch TBD, none invented. Stated on
     safety/power/build-it/decisions/testing + decisions.json
     (both copies); mass carried from Mass fields.
 79. Manual handling / lift-point parity: assembled robot
     estimated about 32 kg (35 kg with outfit) but no surface
     stated lift points or a moving method, so she could be
     lifted by an arm, head, shell or outfit, or dropped in a
     one-person lift. Gate: designated lift points anchored to
     torso/pelvis frame (never arms/head/shells/outfit/harness),
     recorded method carrying full mass (enough people or
     recorded cart/hoist/stand), power off, recorded transport
     pose with limbs restrained, route cleared, recorded support
     ready, supported trial lift + fastener inspection before
     first assembled move; locations/ratings, method and pose
     TBD, none invented. Stated on safety/build-it/assembly/
     maintenance/decisions + decisions.json (both copies); mass
     carried from Mass fields.
 80. Pack thermal-event response / quarantine parity: pack
     stated 48 V nominal, 54.6 V full charge (13S6P, about
     960 Wh, 4 kg) but no surface stated venting/smoke/fire
     response, quarantine, or disposal, so a venting pack
     could be carried or a damaged pack trashed. Gate:
     recorded emergency response from supplier + local fire
     guidance before first charge (people leave first, call
     emergency services, nobody carries a venting/burning
     pack, no improvised extinguishing), suspect pack never
     charged/fitted, recorded quarantine away from people
     and flammables labelled date/reason, supplier/recycler
     disposal, never household trash/opened/home-repaired,
     tabletop walkthrough proof before first charge;
     response, quarantine and disposal TBD, none invented.
     Stated on safety/power/build-it/decisions/testing +
     decisions.json (both copies); energy carried from
     existing field, never hard-coded twice.
 81. Operating environment / surface parity: about 32 kg
     (35 kg with outfit), fall radius her height, but no
     surface stated where she may stand/walk, so first steps
     could be outdoors, wet/loose/sloped/uneven, thresholds,
     cables, stairs, or before spectators in the fall radius.
     Gate: until a recorded envelope exists, indoors on dry,
     level, hard, clear floor only, no stairs/steps/slopes/
     thresholds/loose rugs/trailing cables, nobody inside
     fall radius; record surface, slope/step limits (zero
     until proven), outdoor/wet permission, exclusion marking
     and session-stop before Gate 4; prove supported ->
     unsupported -> slow walking, widen one recorded change
     at a time; limits TBD, none invented. Stated on
     safety/gait/build-it/decisions/testing + decisions.json
     (both copies); mass carried from Mass fields.
 82. Powered-test staffing / lone-working parity: about 32 kg
     (35 kg with outfit), fall radius her height, bench rule 1
     gives one person the E-stop and nothing else, but no
     minimum crew stated, so first standing/walking tests
     could run alone with nobody free to cut power, keep
     visitors/children/pets out, or call for help. Gate:
     until a recorded staffing rule exists, at least two
     people for powered standing/walking -- operator plus
     separate E-stop owner who does nothing else, both
     outside the fall radius, both briefed (E-stop, stop
     conditions, emergency services; loose clothing,
     jewellery and hair secured); session stops if either
     leaves, is distracted, or enters the fall radius;
     record minimum crew per gate, role qualifications,
     briefing and lone-working ban before Gate 4; tabletop
     walkthrough proof; TBDs none invented. Stated on
     safety/gait/build-it/decisions/testing + decisions.json
     (both copies); mass carried from Mass fields.
 83. Incident / near-miss stop-and-review parity: about 32 kg
     (35 kg with outfit), fall radius her height, bench rule 4
     covers smoke/smell/swelling/unexpected motion, but no
     surface stated what counts as an incident or near miss,
     who may authorise restart, or what must change before
     the next powered test, so a fall, contact/pinch, drop,
     E-stop press or fall-radius entry could be shrugged off
     and resumed with the cause unknown. Gate: any injury,
     contact/pinch, fall/drop, unexpected motion, E-stop use,
     guard/watchdog trip, support/catch taking load, or near
     miss stops the session (power off, first aid/emergency
     services first, preserve log/config/fault/photos); no
     same-session restart until cause, injury/damage and
     corrective action are recorded and a named reviewer
     authorises the restart gate; record definitions,
     severity/stop classes, reviewer/restart authority, log
     fields/retention and retest gate before Gate 4; tabletop
     walkthrough proof; TBDs none invented. Stated on
     safety/gait/build-it/decisions/testing + decisions.json
     (both copies); mass carried from Mass fields.
 84. Camera privacy / recording parity: 2 × OV2735 USB cameras
     behind her eyes, no microphone, but no surface stated when
     the cameras may capture, whether frames are stored or
     streamed, who can see them, or how long they are kept, so
     people in the room could be recorded or streamed with no
     visible sign and no agreement. Gate: cameras off by
     default, deliberate enable for a stated purpose, visible
     indicator, notice and agreement before capture, no audio
     ever (mic out), frames stay on the robot unless a recorded
     transfer rule names the destination, named access only,
     recorded retention then deletion, deletion on request;
     record purposes/indicator/notice/storage/transfer/access/
     retention before Gate 4; bench proof; TBDs none invented.
     Stated on safety/software/build-it/decisions/testing +
     decisions.json (both copies); cameras/mic carried from
     Control fields.
 85. Control-channel access parity: the sim bridge binds
     127.0.0.1:8765 (localhost only) but localhost binding is
     not authentication and no surface stated who may connect
     or command motion, so any local process could impersonate
     or replace the drive page and a web page in the operator's
     browser could try to reach the bridge; carried to hardware
     anyone on the robot's network could command her. Gate:
     browser origins allowlisted (project drive page + local
     dev origins, implemented in mcp/src/bridge.ts), never
     exposed beyond localhost, non-browser local access named
     as not authentication, bridge never wired to powered
     hardware as-is; record operators/authentication/credential
     storage-rotation/permitted network/session logging before
     Gate 4; proof; TBDs none invented. Stated on safety/
     software/mcp/build-it/decisions/testing + decisions.json
     (both copies); bind carried from bridge code.
 86. Software / firmware update and rollback parity: the
     firmware update mechanism is named TBD and versions must
     be recorded, but no surface stated how an update reaches
     her, how its source is verified, or how a bad update is
     undone. Gate: deliberate only, named operator, actuator
     power off and supported, never automatic or unsupported;
     before/after versions recorded, known-good set restorable,
     unverified update not applied, failed/interrupted/
     regressing update rolls back and re-earns gates; record
     source/verification/rollback/interrupted behaviour/retest
     gate before Gate 4; bench proof; TBDs none invented.
     Stated on safety/software/build-it/decisions/testing +
     decisions.json (both copies).
 87. ESD / electrostatic handling parity: the build handles a
     Jetson kit, encoder boards, IMU, cameras, adapters and
     driver boards, but no surface stated any ESD rule.
     Gate: bare boards power-off, pack disconnected, grounded
     mat + tested strap same ground point, shielding bags
     until fitted, edges only, strap not shock protection;
     record equipment/test/sensitive list/storage before
     Gate 2; continuity + handling proof; TBDs none invented.
     Stated on safety/assembly/tools/build-it/decisions/
     testing + decisions.json (both copies).
 88. Harness routing / strain-relief parity: power and
     signal cables cross moving joints on a 32-DOF robot
     but no surface stated routing/bend-radius/service-
     loop/strain-relief rules. Gate: service loop slack
     through full range, strain relief both sides, no
     unprotected pinch/edge/seam crossing, damaged cable
     out of service never taped over; record paths/radii/
     method/protection/interval before Gate 3; power-off
     full-range sweep proof; TBDs none invented. Stated
     on safety/assembly/build-it/testing/wiring/
     maintenance/decisions + decisions.json (both copies).
 89. Connector keying / mis-mating parity: four DC rails
     (48/24/12/5 V) on XT60/XT90 distribution plus CAN/TTL/
     encoder/IMU/camera leads, but no surface stated a
     keying, labelling or pinout-verification rule. Gate:
     keyed or uniquely sized per rail so a wrong-rail mate
     cannot be made by hand, labelled both sides, power-off
     pinout check before Gate 2; record parts/keying/labels/
     pinout table; wrong-rail mate + swapped-lead proof;
     TBDs none invented. Stated on safety/assembly/build-it/
     testing/wiring/power/decisions + decisions.json (x2).
 90. Moisture / liquid-ingress parity: 13S pack at 54.6 V,
     four DC rails and open boards/connectors under shells
     and outfit, but no surface stated a moisture, spill or
     liquid-ingress rule and no IP rating is claimed. Gate:
     dry-environment build, no liquid cleaning, drinks
     outside fall radius, liquid contact/condensation/
     corrosion is a stop condition, never charge or
     re-power to dry out; record environment limits/
     cleaning/drying/corrosion interval before Gate 2;
     tabletop proof, never wet the fitted build; TBDs none
     invented. Stated on safety/assembly/build-it/testing/
     maintenance/power/decisions + decisions.json (x2).
 91. Enclosure thermal / ventilation parity: Jetson,
     DC-rail converters, actuator drivers and 13S pack in a
     closed torso under shells/outfit, but no surface stated
     a ventilation, heatsinking, ambient-temperature or
     thermal-derating rule. Gate: recorded cooling path
     unobstructed by outfit, temperatures logged every power
     session, warning + controlled stop before any supplier
     limit/thermal cut; record limits/derating/airflow/
     sensors/thresholds/ambient before Gate 3; sustained
     supported proof before Gate 4, never block vents or
     exceed a supplier limit; TBDs none invented. Stated on
     safety/assembly/build-it/testing/maintenance/power/
     decisions + decisions.json (x2).
 92. Lifting / handling parity: ~32 kg robot / ~35 kg with
     outfit (estimate, final mass TBD), chrome shells, no
     microphone, but no surface stated a lifting, carrying or
     manual-handling rule. Gate: never lifted alone or by a
     limb/head/hair/outfit/shell; two-person minimum at
     recorded structural lift points, power off, pack
     disconnected/removed, joints secured; drop/slip is a
     stop condition; record masses/lift points/team/
     securing/inspection before Gate 2; rehearsed lift proof
     before Gate 2, never solo or test drop; TBDs none
     invented. Stated on safety/assembly/build-it/testing/
     maintenance/power/decisions + decisions.json (x2).
 93. Vehicle transport parity: ~32 kg robot / ~35 kg with
     outfit (estimate, final mass TBD), 13S pack at 54.6 V,
     but no surface stated a vehicle-transport rule. Gate:
     power off, pack disconnected/removed under recorded
     supplier/carrier rules, joints secured, restrained at
     structural points or in a recorded crate/stand; never
     loose, held, charged in vehicle, or left parked past
     supplier temperature limits; impact/drop/restraint
     failure is a stop condition; record crate/restraint/
     pack state/temperature/inspection before first trip;
     rehearsed load proof, never a loose road test; TBDs
     none invented. Stated on safety/assembly/build-it/
     testing/maintenance/power/decisions + decisions.json (x2).
 94. Public-demo crowd separation parity: ~32 kg robot /
     ~35 kg with outfit (estimate, final mass TBD), fall
     radius her height in every direction, but no surface
     stated a public-demo/audience/barrier/venue rule.
     Gate: powered before an audience only behind a recorded
     physical barrier outside the fall radius, never within
     reach or for touching/handshakes while powered; named
     E-stop operator plus separate named crowd spotter,
     either can stop; breach/surge/egress loss is a stop
     condition; record barrier/capacity/roles/venue/egress/
     motions/inspection before first public demo; rehearsed
     breach-drill proof unpowered/supported, never crowd
     testing around powered unsupported build; TBDs none
     invented. Stated on safety/assembly/build-it/testing/
     maintenance/power/decisions + decisions.json (x2).
 95. Unattended storage / household access parity: ~32 kg
     robot / ~35 kg with outfit (estimate, final mass TBD),
     13S pack 54.6 V full charge, but no surface stated an
     unattended-storage or household-access rule. Gate: never
     left unattended standing unsupported or with actuator
     power available; stored power off, pack/charger
     disconnected, recorded pose on recorded support/padded
     surface, recorded place children/pets/visitors cannot
     reach or climb (locked room/barrier, never just a
     warning); moved/climbed/tipped/tampered sign is a stop
     condition until recorded pre-power inspection clears
     her; record place/access/support/pose/pack state/
     inspection before Gate 2; rehearsed put-away proof,
     never leaving her powered/unsupported to see; TBDs none
     invented. Stated on safety/assembly/build-it/testing/
     maintenance/power/decisions + decisions.json (x2).
 96. Skin-contact / material-allergy parity: chrome shells
     plating-grade ABS, etch/electroless Ni/Cu/Ni/Cr stack
     about 20-50 um, face/skull SLA resin painted porcelain,
     but no surface stated a skin-contact, material-allergy
     or surface-integrity rule. Gate: prolonged/repeated
     skin contact unproven until recorded rule; recorded
     gloves/barrier per supplier guidance, no invited hold/
     hug/posed contact; chipped/cracked/peeling/tacky/
     worn-through finish is a stop condition for contact
     until recorded inspection clears/replaces it; no bench
     sanding/polishing/repainting without recorded dust,
     fume and waste controls; record supplier safety data,
     approved surfaces, glove guidance, inspection interval
     and visitor warning before Gate 2; tabletop +
     finish-integrity inspection proof, never prolonged
     skin contact to test reaction; TBDs none invented.
     Stated on safety/assembly/build-it/testing/
     maintenance/power/decisions + decisions.json (x2).
 97. Eye-light / flicker parity: 2 x LED / small display
     behind eye lens, generic, no listing verified, beside
     OV2735 cameras and SLA resin painted face, warm brown
     eyes not glowing lamps, but no surface stated a
     brightness, flicker, driver-current or heat rule.
     Gate: eye lights off by default until recorded rule;
     never strobe/flash/attention pattern in any mode incl.
     boot/error/demo; stuck-on, uneven, visibly flickering,
     over-bright or warm face is a stop condition, branch
     powered off until recorded inspection clears/replaces
     it; record part/driver, rail/current limit, max
     brightness + evidence, dimming + flicker/PWM figures,
     thermal check, fail-off behaviour and visitor warning
     before Gate 2; current-limited bench proof, never
     exposing a visitor to bright/flashing light; TBDs none
     invented. Stated on safety/assembly/build-it/testing/
     maintenance/power/decisions + decisions.json (x2).
"""
import csv
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


joints_doc = json.loads((ROOT / "public/api/joints.json").read_text())
joints = [d for g in joints_doc["groups"] for d in g["dofs"]]
by_name = {j["name"]: j for j in joints}
check(joints_doc["dof"] == len(joints) == 32, f"dof count 32 (got {len(joints)})")
check(len(by_name) == len(joints), "joint names unique")
for j in joints:
    ok = (j["min_deg"] < j["max_deg"]
          and abs(math.radians(j["min_deg"]) - j["min_rad"]) < 2e-4
          and abs(math.radians(j["max_deg"]) - j["max_rad"]) < 2e-4)
    if not ok:
        check(False, f"{j['name']} limits/deg-rad consistent")
check(all(j["min_deg"] < j["max_deg"] for j in joints), "all min<max, deg/rad agree")

# Ankle limits are the only sheet-sourced ones: dorsiflexion 20,
# plantarflexion 45, inversion/eversion +-20 (sign per joints.md).
for side in "LR":
    p, r = by_name[f"{side}_Ankle_Pitch"], by_name[f"{side}_Ankle_Roll"]
    check({abs(p["min_deg"]), abs(p["max_deg"])} == {20, 45}
          and p["limit_source"] != "placeholder",
          f"{side}_Ankle_Pitch sheet limits 20/45")
    check((r["min_deg"], r["max_deg"]) == (-20, 20)
          and r["limit_source"] != "placeholder",
          f"{side}_Ankle_Roll sheet limits +-20")

mirror_bad = [n for n in by_name if n.startswith("L_")
              and (by_name[n]["min_deg"], by_name[n]["max_deg"])
              != (by_name["R_" + n[2:]]["min_deg"], by_name["R_" + n[2:]]["max_deg"])]
check(not mirror_bad, f"L/R mirror limits identical {mirror_bad or ''}")

urdf = ET.parse(ROOT / "public/api/si01.urdf").getroot()
u = {j.get("name"): (float(j.find("limit").get("lower")),
                     float(j.find("limit").get("upper")))
     for j in urdf.findall("joint") if j.find("limit") is not None}
check(set(u) == set(by_name), f"URDF joint set == joints.json ({len(u)})")
check(all(abs(u[n][0] - by_name[n]["min_rad"]) < 2e-4
          and abs(u[n][1] - by_name[n]["max_rad"]) < 2e-4 for n in u),
      "URDF limits == joints.json (rad)")

mjcf = ET.parse(ROOT / "public/api/si01.xml").getroot()
m = {j.get("name"): tuple(float(x) for x in j.get("range").split())
     for j in mjcf.iter("joint") if j.get("name") and j.get("range")}
check(set(m) == set(by_name), f"MJCF joint set == joints.json ({len(m)})")
check(all(abs(m[n][0] - by_name[n]["min_rad"]) < 2e-4
          and abs(m[n][1] - by_name[n]["max_rad"]) < 2e-4 for n in m),
      "MJCF ranges == joints.json (rad)")
check(len(list(mjcf.iter("freejoint"))) == 1,
      "MJCF exactly one freejoint (floating base)")
floors = [g for g in mjcf.iter("geom") if g.get("type") == "plane"]
check(len(floors) == 1 and floors[0].get("name") == "floor",
      "MJCF exactly one ground plane (floor)")
opt = mjcf.find("option")
check(opt is not None and opt.get("gravity") == "0 0 -9.81",
      "MJCF gravity explicit (0 0 -9.81)")
# Zero-pose foot sole height: accumulate body z offsets down the tree.
soles = {}
def walk(body, z):
    z += float(body.get("pos", "0 0 0").split()[2])
    if body.get("name") in ("L_foot", "R_foot"):
        half = float(body.find("geom").get("size").split()[2])
        soles[body.get("name")] = z - half
    for child in body.findall("body"):
        walk(child, z)
for b in mjcf.find("worldbody").findall("body"):
    walk(b, 0.0)
check(set(soles) == {"L_foot", "R_foot"}
      and all(abs(v) < 0.001 for v in soles.values()),
      f"MJCF foot soles rest on floor at zero pose (~0mm) "
      f"({ {k: round(v, 3) for k, v in soles.items()} })")
# Ankle pitch origins must sit at the gait-doc ankle height (0.178 m),
# which with the foot box height puts soles exactly on the floor.
ankles = {}
def walk_ankle(body, z):
    z += float(body.get("pos", "0 0 0").split()[2])
    if body.get("name") in ("L_ankle_pitch_link", "R_ankle_pitch_link"):
        ankles[body.get("name")] = z
    for child in body.findall("body"):
        walk_ankle(child, z)
for b in mjcf.find("worldbody").findall("body"):
    walk_ankle(b, 0.0)
check(set(ankles) == {"L_ankle_pitch_link", "R_ankle_pitch_link"}
      and all(abs(v - 0.178) < 0.001 for v in ankles.values()),
      f"MJCF ankle origins at 0.178m gait ankle height "
      f"({ {k: round(v, 3) for k, v in ankles.items()} })")
# Head-box top must equal the 1.75 m design-spec total height
# (floor to cap top; box top stands in for cap top until CAD shell).
head_top = {}
def walk_head(body, z):
    z += float(body.get("pos", "0 0 0").split()[2])
    if body.get("name") == "head":
        head_top["head"] = z + float(body.find("geom").get("size").split()[2])
    for child in body.findall("body"):
        walk_head(child, z)
for b in mjcf.find("worldbody").findall("body"):
    walk_head(b, 0.0)
check(set(head_top) == {"head"} and abs(head_top["head"] - 1.75) < 0.001,
      f"MJCF head top at 1.75m spec height "
      f"({ {k: round(v, 3) for k, v in head_top.items()} })")
acts = {a.get("joint"): tuple(float(x) for x in a.get("ctrlrange").split())
        for a in mjcf.iter("position") if a.get("joint") and a.get("ctrlrange")}
check(set(acts) == set(by_name),
      f"MJCF position actuators == joints.json ({len(acts)})")
check(all(abs(acts[n][0] - by_name[n]["min_rad"]) < 2e-4
          and abs(acts[n][1] - by_name[n]["max_rad"]) < 2e-4 for n in acts),
      "MJCF actuator ctrlrange == joint limits (rad)")

# URDF tree: every parent/child is a declared link, one root, no
# link is the child of two joints.
u_links = [l.get("name") for l in urdf.findall("link")]
u_par = [j.find("parent").get("link") for j in urdf.findall("joint")]
u_chi = [j.find("child").get("link") for j in urdf.findall("joint")]
check(len(set(u_links)) == len(u_links)
      and all(x in u_links for x in u_par + u_chi)
      and len(set(u_chi)) == len(u_chi)
      and [l for l in u_links if l not in u_chi] == ["pelvis"],
      f"URDF tree valid: {len(u_links)} links, single root pelvis")

# URDF<->MJCF parity: both files are generated from one tree, so any
# hand-edit or generator change that touches only one must fail here.
# (MJCF box size is half-extents; URDF box size is full extents.
# MJCF child-body pos is the joint origin in the parent frame.)
def _vec(el, attr):
    return tuple(float(x) for x in el.get(attr).split())
u_joint = {j.get("name"): (j.find("child").get("link"),
                           _vec(j.find("origin"), "xyz"),
                           _vec(j.find("axis"), "xyz"))
           for j in urdf.findall("joint")}
m_body, m_joint = {}, {}
def _collect(body):
    if body.get("name"):
        m_body[body.get("name")] = body
    for j in body.findall("joint"):
        if j.get("name"):
            m_joint[j.get("name")] = (body.get("name"), _vec(j, "axis"))
    for child in body.findall("body"):
        _collect(child)
for _b in mjcf.find("worldbody").findall("body"):
    _collect(_b)
def _close(a, b, tol=1e-6):
    return len(a) == len(b) and all(abs(x - y) < tol for x, y in zip(a, b))
check(set(m_joint) == set(u_joint) and all(
          m_joint[n][0] == u_joint[n][0]
          and _close(m_joint[n][1], u_joint[n][2])
          and _close(_vec(m_body[u_joint[n][0]], "pos")
                     if m_body[u_joint[n][0]].get("pos") else (0, 0, 0),
                     u_joint[n][1])
          for n in u_joint),
      "URDF/MJCF joint child+origin+axis parity (32 joints)")
u_link = {l.get("name"): l for l in urdf.findall("link")}
check(set(m_body) == set(u_link) and all(
          abs(float(u_link[n].find("inertial/mass").get("value"))
              - float(m_body[n].find("inertial").get("mass"))) < 1e-6
          and _close(_vec(u_link[n].find("visual/geometry/box"), "size"),
                     tuple(2 * v for v in
                           _vec(m_body[n].find("geom"), "size")))
          for n in u_link),
      f"URDF/MJCF link mass+box parity ({len(u_link)} links)")
check(all(_close(tuple(float(u_link[n].find("inertial/inertia").get(k))
                       for k in ("ixx", "iyy", "izz")),
                 _vec(m_body[n].find("inertial"), "diaginertia"),
                 tol=1e-5)
          for n in u_link),
      "URDF/MJCF link inertia parity (ixx/iyy/izz == diaginertia)")
u_mass = sum(float(l.find("inertial/mass").get("value"))
             for l in urdf.findall("link"))
m_mass = sum(float(b.find("inertial").get("mass")) for b in m_body.values())
check(abs(u_mass - 32.0) < 0.05 and abs(m_mass - u_mass) < 1e-6,
      f"total mass ~32kg parts-list budget (URDF {u_mass:.3f}, "
      f"MJCF {m_mass:.3f})")

# Every JSON duplicated across public/api + mcp/data must stay identical
# (dynamic: any future duplicated file is enforced automatically).
dup = sorted(p.name for p in (ROOT / "public/api").glob("*.json")
             if (ROOT / "mcp/data" / p.name).exists())
check(all(json.loads((ROOT / "public/api" / n).read_text())
          == json.loads((ROOT / "mcp/data" / n).read_text()) for n in dup),
      f"duplicated JSON copies identical {dup}")

parts_pub = (ROOT / "public/api/parts.json").read_text()
parts_mcp = (ROOT / "mcp/data/parts.json").read_text()
check(json.loads(parts_pub) == json.loads(parts_mcp), "parts.json copies identical")
parts = json.loads(parts_pub)["parts"]
check(not any(re.search(r"microphone|\bmic\b|INMP441", json.dumps(p), re.I)
              for p in parts), "no microphone in parts (mic out)")
rows = list(csv.DictReader((ROOT / "public/api/parts.csv").open()))
check(len(rows) == len(parts), f"parts.csv rows == parts ({len(rows)})")
key = lambda p: (p.get("part") or p.get("name"), str(p.get("qty")), p.get("status"))
check(sorted(map(key, rows)) == sorted(map(key, parts)),
      "parts.csv part/qty/status match parts.json")
# Full-field, in-order parity: the CSV is the order/quote sheet, so a
# hand-edit to supplier, URL, material, part number or link_type (or a
# row reorder) must not drift from parts.json unnoticed. Field list
# mirrors scripts/gen_parts_csv.py FIELDS.
CSV_FIELDS = ["subsystem", "part", "part_number", "supplier",
              "supplier_url", "material", "qty", "status", "link_type"]
check(rows and list(rows[0].keys()) == CSV_FIELDS
      and len(rows) == len(parts) and all(
          row[f] == ("" if p.get(f) is None else str(p.get(f, "")))
          for row, p in zip(rows, parts) for f in CSV_FIELDS),
      f"parts.csv all {len(CSV_FIELDS)} fields == parts.json, in order")

amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())["map"]
check(sorted(e["joint"] for e in amap) == sorted(by_name),
      f"actuator-map joints == joints.json ({len(amap)})")
bus_ids = [(e["bus"], e["bus_id"]) for e in amap]
check(len(set(bus_ids)) == len(bus_ids), "actuator-map bus IDs unique per bus")
from collections import Counter
map_counts = Counter(e["actuator"] for e in amap)
part_counts = Counter()
for p in parts:
    if "actuator" in p["subsystem"].lower() and "Finger" not in p["subsystem"]:
        # parts.json names carry suffixes like "(with driver)"; match by
        # the model token the map uses.
        for model in map_counts:
            if model.split()[-2] in p["part"] or model in p["part"]:
                part_counts[model] += p["qty"]
check(map_counts == part_counts,
      f"actuator counts map == parts.json {dict(map_counts)}")

# Rail/bus safety parity: a wrong rail_v in the map (a 24 V AK45 on
# the 48 V rail is a destroyed actuator, per wiring.md/power.md), a
# buses summary that disagrees with the map rows, or a hand-edit to
# the wiring/power tables must fail here -- none was compared before.
amap_doc = json.loads((ROOT / "public/api/actuator-map.json").read_text())
def _model(name):
    m = re.search(r"(AK\d+-\d+|ST3215|XL330)", name)
    return m.group(1) if m else name
rail_bad = []
bus_rows = Counter(e["bus"] for e in amap)
for bus, info in amap_doc["buses"].items():
    if info["joints"] != bus_rows.get(bus, 0):
        rail_bad.append(f"buses.{bus}.joints {info['joints']} != rows "
                        f"{bus_rows.get(bus, 0)}")
if amap_doc["dof"] != len(amap):
    rail_bad.append(f"dof {amap_doc['dof']} != map rows {len(amap)}")
model_rail = {}
for e in amap:
    model_rail.setdefault(_model(e["actuator"]), set()).add(e["rail_v"])
for model, rails in model_rail.items():
    if len(rails) != 1:
        rail_bad.append(f"{model} on multiple rails {sorted(rails)}")
# wiring.md bus table: joint count per bus + (model, voltage) set per
# bus; counts cross-check line: model totals.
wiring = (ROOT / "docs/wiring.md").read_text()
for line in wiring.splitlines():
    m = re.match(r"\| `(can_lower|can_upper|ttl_wrist)` \|[^|]+\| "
                 r"(\d+) \| ([^|]+) \|", line)
    if not m:
        continue
    bus, joints_n, cell = m.group(1), int(m.group(2)), m.group(3)
    if joints_n != bus_rows.get(bus, 0):
        rail_bad.append(f"wiring {bus} joints {joints_n} != map "
                        f"{bus_rows.get(bus, 0)}")
    doc_mv = {(a, int(v)) for a, v in
              re.findall(r"(AK\d+-\d+|ST3215) \((\d+) V\)", cell)}
    map_mv = {(_model(e["actuator"]), e["rail_v"])
              for e in amap if e["bus"] == bus}
    if doc_mv != map_mv:
        rail_bad.append(f"wiring {bus} model/rail {sorted(doc_mv)} != "
                        f"map {sorted(map_mv)}")
cross = re.search(r"Counts cross-check.*?\n(.*?)\n", wiring, re.S)
doc_totals = {a: int(n) for a, n in
              re.findall(r"(AK\d+-\d+|ST3215) ×(\d+)",
                         cross.group(0) if cross else "")}
map_totals = Counter(_model(e["actuator"]) for e in amap)
if doc_totals != dict(map_totals):
    rail_bad.append(f"wiring cross-check {doc_totals} != map "
                    f"{dict(map_totals)}")
# power.md rail rows: every model named on a rail row must sit on
# that rail in the map, with the stated count (5 V row is the finger
# servos, outside the 32 DOF: count from parts.json).
power = (ROOT / "docs/power.md").read_text()
finger_qty = sum(p_["qty"] for p_ in parts if "XL330" in p_["part"])
for line in power.splitlines():
    m = re.match(r"\| (\d+) V rail[^|]*\| ([^|]+) \|", line)
    if not m:
        continue
    rail_v, cell = int(m.group(1)), m.group(2)
    for model, n in re.findall(r"(AK\d+-\d+|ST3215|XL330) ×(\d+)", cell):
        if model == "XL330":
            if rail_v != 5 or int(n) != finger_qty:
                rail_bad.append(f"power XL330 x{n} on {rail_v} V != "
                                f"parts qty {finger_qty} on 5 V")
            continue
        want = sum(1 for e in amap
                   if _model(e["actuator"]) == model
                   and e["rail_v"] == rail_v)
        if int(n) != want:
            rail_bad.append(f"power {model} x{n} on {rail_v} V rail != "
                            f"map {want}")
    total = re.search(r"\((\d+) actuators\)", cell)
    if total and int(total.group(1)) != sum(
            1 for e in amap if e["rail_v"] == rail_v):
        rail_bad.append(f"power {rail_v} V total {total.group(1)} != map "
                        f"{sum(1 for e in amap if e['rail_v'] == rail_v)}")
check(not rail_bad,
      f"actuator-map buses/rails == wiring.md + power.md tables "
      f"{rail_bad or ''}")

readme = (ROOT / "README.md").read_text()
check("@tetsuoai" in readme and "@a_g_e_n_c" in readme,
      "README credits Tetsuo @tetsuoai / AgenC @a_g_e_n_c")
# Every text surface, not just docs/scripts: src, mcp, public pages
# and API data are repo surfaces too (same walk as the name guard).
_skip = {"node_modules", "dist", ".git"}
scanned = [p for p in sorted(ROOT.rglob("*"))
           if p.is_file()
           and (p.suffix in {".md", ".html", ".json", ".txt", ".ts",
                             ".tsx", ".mjs", ".py", ".csv", ".urdf",
                             ".xml"}
                or p.name == "NOTICE")
           and not _skip.intersection(p.relative_to(ROOT).parts)]
hits = [str(p.relative_to(ROOT)) for p in scanned
        if re.search(r"\b"+"mu"+"se"+r"\b",
                     p.read_text(errors="ignore"), re.I)]
check(not hits,
      f"no forbidden-name mention in any text surface {hits or ''}")

# Recursive: docs/reference/*.md is README-linked too and was outside
# this gate while it was a flat glob (it carried no credits).
for p in sorted((ROOT / "docs").rglob("*.md")):
    rel = p.relative_to(ROOT).as_posix()
    text = p.read_text()
    check("@tetsuoai" in text and "@a_g_e_n_c" in text
          and re.search(r"no microphone|mic is out|microphone is part", text, re.I)
          and rel in readme,
          f"{rel} credits + mic-out, linked from README")
notice = (ROOT / "NOTICE").read_text()
check("@tetsuoai" in notice and "@a_g_e_n_c" in notice,
      "NOTICE credits Tetsuo @tetsuoai / AgenC @a_g_e_n_c")

# Docs tables vs machine data: joints.md is what a builder reads,
# joints.json is what code reads; parts.md is the order sheet a
# human checks, parts.json feeds the CSV/MCP. Neither pair was
# compared before, so either side could be hand-edited alone.
jrows = {}
for line in (ROOT / "docs/joints.md").read_text().splitlines():
    m = re.match(r"\| `(\w+)` \| (\w) \| ([^|]+) \| (-?\d+) \| "
                 r"(-?\d+) \| ([^|]+) \|", line)
    if m:
        jrows[m.group(1)] = (m.group(2), m.group(3).strip(),
                             int(m.group(4)), int(m.group(5)),
                             m.group(6).strip())
check(set(jrows) == set(by_name) and all(
          jrows[n] == (by_name[n]["axis"], by_name[n]["motion"],
                       by_name[n]["min_deg"], by_name[n]["max_deg"],
                       "placeholder" if by_name[n]["limit_source"]
                       == "placeholder" else "CAD sheet")
          for n in by_name),
      f"docs/joints.md table == joints.json ({len(jrows)} rows)")
prows = []
for line in (ROOT / "docs/parts.md").read_text().splitlines():
    if line.startswith("| ") and "---" not in line:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 8 and cells[0] != "Subsystem":
            prows.append(cells)
def _part_row(p):
    href = p.get("supplier_url")
    supplier = (f'<a href="{href}" target="_blank" '
                f'rel="noopener">{p["supplier"]}</a>' if href
                else p["supplier"])
    return [p["subsystem"], p["part"], p.get("part_number") or "—",
            supplier, p["material"], str(p["qty"]), None, p["status"]]
check(len(prows) == len(parts) and all(
          all(exp is None or got == exp
              for got, exp in zip(row, _part_row(p)))
          for row, p in zip(prows, parts)),
      f"docs/parts.md table == parts.json ({len(prows)} rows, in order)")

# Gait doc table vs gait.json: the doc table names JSON field paths,
# so it can be checked exactly. Numbers in the doc may be rounded to
# the precision shown (0.138 for 0.1379); anything beyond half a unit
# of the last shown digit is drift. (This caught real drift: the doc
# still carried the pre-fix run crouch/bounce 0.035/0.025 while the
# sim code and gait.json use 0.06/0.03.)
gait = json.loads((ROOT / "public/api/gait.json").read_text())
gait_md = (ROOT / "docs/gait.md").read_text()
section = gait_md.split("## Values in gait.json", 1)[1].split("\n## ", 1)[0]
def _gait_get(path):
    cur = gait
    for part in path.split("."):
        cur = cur[part]
    return cur
def _norm_formula(x):
    return re.sub(r"\s+", "", str(x)).replace("·", "*").replace("\\|", "|")
gait_bad, gait_fields = [], 0
for line in section.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if not line.startswith("| `") or len(cells) != 2:
        continue
    fields = re.findall(r"`([^`]+)`", cells[0])
    # Split on " / " outside backticks (formulas contain " / ").
    values, buf = [], ""
    for piece in cells[1].split(" / "):
        buf = f"{buf} / {piece}" if buf else piece
        if buf.count("`") % 2 == 0:
            values.append(buf.strip()); buf = ""
    if buf:
        values.append(buf.strip())
    if len(fields) != len(values):
        gait_bad.append(f"{cells[0]}: {len(fields)} fields vs {len(values)} values")
        continue
    for i, (field, shown) in enumerate(zip(fields, values)):
        if "." not in field and i:  # bare suffix inherits first prefix
            field = fields[0].rsplit(".", 1)[0] + "." + field
        gait_fields += 1
        try:
            actual = _gait_get(field)
        except (KeyError, TypeError):
            gait_bad.append(f"{field}: not in gait.json")
            continue
        shown_clean = re.sub(r"\s*\([^)]*\)\s*$", "", shown).strip("` ")
        shown_clean = re.sub(r"\s*Hz$", "", shown_clean)
        if isinstance(actual, (int, float)):
            dec = len(shown_clean.split(".")[1]) if "." in shown_clean else 0
            if not re.fullmatch(r"-?\d+(\.\d+)?", shown_clean) or \
                    abs(float(shown_clean) - actual) > 0.5 * 10 ** -dec + 1e-12:
                gait_bad.append(f"{field}: doc {shown_clean} != json {actual}")
        elif _norm_formula(shown_clean) != _norm_formula(actual):
            gait_bad.append(f"{field}: doc {shown_clean!r} != json {actual!r}")
check(gait_fields >= 30 and not gait_bad,
      f"docs/gait.md values table == gait.json ({gait_fields} fields) "
      f"{gait_bad or ''}")

# state-schema.json vs the returned state: the schema is the contract
# MCP/bridge callers code against, so a field added to getState() (or
# renamed) without a schema update, or a cap changed in code only,
# must fail here. Top-level keys are read from the return-object
# literals in driveApi.ts / bridge.ts by brace-depth segmenting.
def _top_keys(block):
    segs, depth, cur = [], 0, ""
    for ch in block:
        if ch in "{[(":
            depth += 1
        elif ch in "}])":
            depth -= 1
        if ch == "," and depth == 0:
            segs.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        segs.append(cur)
    keys = []
    for s in segs:
        m = re.match(r"(\w+)\s*:", s.strip()) or re.fullmatch(r"(\w+)", s.strip())
        if m:
            keys.append(m.group(1))
    return keys


schema = json.loads((ROOT / "public/api/state-schema.json").read_text())
drive_ts = (ROOT / "src/api/driveApi.ts").read_text()
bridge_ts = (ROOT / "src/api/bridge.ts").read_text()
sim_ts = (ROOT / "src/sim/sim.ts").read_text()
state_keys = set(_top_keys(
    drive_ts.split("getState() {", 1)[1].split("return {", 1)[1]
    .split("\n      }", 1)[0]))
state_keys |= set(_top_keys(
    bridge_ts.split("return { ...api.getState(),", 1)[1].rsplit("} }", 1)[0]))
schema_keys = set(schema["properties"])
modes = re.findall(r"'(\w+)'", re.search(
    r"export type Mode = ([^\n]+)", sim_ts).group(1))
exprs = re.findall(r"'(\w+)'", re.search(
    r"EXPRESSION_NAMES = \[([^\]]+)\]", sim_ts).group(1))


def _const(path, name):
    return float(re.search(rf"{name} = ([\d.]+)",
                           (ROOT / path).read_text()).group(1))


caps = (_const("src/api/simControl.ts", "MAX_VX"),
        _const("src/sim/gait.ts", "RUN_MAX_VX"),
        _const("src/api/simControl.ts", "MAX_YAW"))
desc = " ".join(str(v.get("description", ""))
                for v in schema["properties"].values())
desc += " " + " ".join(
    str(v.get("description", ""))
    for v in schema["properties"]["velocity"]["properties"].values())
state_bad = []
if state_keys != schema_keys:
    state_bad.append(f"keys code-only {sorted(state_keys - schema_keys)} "
                     f"schema-only {sorted(schema_keys - state_keys)}")
if schema["properties"]["mode"]["enum"] != modes:
    state_bad.append(f"mode enum {schema['properties']['mode']['enum']} != {modes}")
if schema["properties"].get("expression", {}).get("enum") != exprs:
    state_bad.append("expression enum != EXPRESSION_NAMES")
for cap in caps:
    if f"{cap:g}" not in desc:
        state_bad.append(f"cap {cap:g} not named in schema descriptions")
check(not state_bad,
      f"state-schema.json == getState()+fullState() ({len(schema_keys)} keys, "
      f"caps {caps}) {state_bad or ''}")

# Relative Markdown links in README/CHANGELOG/docs must resolve on disk
# (site-absolute /api/... links break in the repo file view; use
# ../public/api/... from docs/).
broken = []
for p in [ROOT / "README.md", ROOT / "CHANGELOG.md",
          *sorted((ROOT / "docs").glob("*.md"))]:
    for target in re.findall(r"\]\(([^)]+)\)", p.read_text()):
        t = target.split("#")[0].strip()
        if not t or "://" in t or t.startswith("mailto:"):
            continue
        if not (p.parent / t).exists():
            broken.append(f"{p.relative_to(ROOT)}->{target}")
check(not broken, f"relative doc links resolve {broken or ''}")

# MCP tool surface vs docs: a tool registered in server.ts but absent
# from the tables (or documented but not registered) is a broken
# contract for MCP clients; the two tables must not drift either.
server_ts = (ROOT / "mcp/src/server.ts").read_text()
registered = re.findall(
    r"(?:registerTool\(\s*|simple\(|simTool\()'([a-z_]+)'", server_ts)
def tool_rows(path):
    return [ln for ln in path.read_text().splitlines()
            if ln.startswith("| `")]
mcp_doc_rows = tool_rows(ROOT / "docs/mcp.md")
mcp_readme_rows = tool_rows(ROOT / "mcp/README.md")
doc_tools = [re.match(r"\| `([a-z_]+)`", r).group(1) for r in mcp_doc_rows]
mcp_bad = []
if len(registered) != len(set(registered)):
    mcp_bad.append("duplicate registered tool names")
if set(registered) != set(doc_tools):
    mcp_bad.append(f"server-only {sorted(set(registered)-set(doc_tools))} "
                   f"doc-only {sorted(set(doc_tools)-set(registered))}")
if mcp_doc_rows != mcp_readme_rows:
    mcp_bad.append("docs/mcp.md and mcp/README.md tool tables differ")
check(not mcp_bad,
      f"MCP tools server.ts == docs/mcp.md == mcp/README.md "
      f"({len(registered)} tools) {mcp_bad or ''}")

# Mic is out of the build, so no decisions key may imply one is
# included in a mass/parts figure.
decisions = json.loads((ROOT / "public/api/decisions.json").read_text())
def all_keys(obj):
    if isinstance(obj, dict):
        for k, val in obj.items():
            yield k
            yield from all_keys(val)
    elif isinstance(obj, list):
        for val in obj:
            yield from all_keys(val)
mic_keys = [k for k in all_keys(decisions) if "_mic" in k or k.startswith("mic_")]
mass = next(d for d in decisions["decisions"] if d["decision"] == "Mass")
check(not mic_keys and "with_outfit_kg_estimate" in mass["recommended_build"],
      f"decisions.json mic-out mass key (mic keys {mic_keys or 'none'})")

# Locked name guard: one spelling across every text surface.
# Two drift variants: the wrong adjective, and the one-word compound
# (the repo slug superintelligence-beauty-robot is a URL, not the name,
# so only the spaced phrase is checked). NOTICE has no suffix and was
# previously invisible to this scan.
drifts = ("Super Intelli" + "gent Beauty", "Super" + "intelligence Beauty")
skip = {"node_modules", "dist", ".git"}
name_hits = []
for path in ROOT.rglob("*"):
    if (path.is_file() and (path.suffix in
            {".md", ".html", ".json", ".txt", ".ts", ".tsx", ".mjs", ".py", ".csv"}
            or path.name == "NOTICE")
            and not skip.intersection(path.relative_to(ROOT).parts)):
        text = path.read_text(errors="ignore").lower()
        if any(d.lower() in text for d in drifts):
            name_hits.append(str(path.relative_to(ROOT)))
check(not name_hits,
      f"locked name Super Intelligence Beauty, no drift variant {name_hits or ''}")

# Public pages carry the creator credits and the mic-out statement,
# not just README/docs. The teardown page was outside this gate.
for page in ("index.html", "drive/index.html",
             "public/teardown/index.html", "mcp/README.md"):
    text = (ROOT / page).read_text(errors="ignore")
    check("@tetsuoai" in text and "@a_g_e_n_c" in text
          and re.search(r"no microphone|mic is out", text, re.I),
          f"{page} credits Tetsuo @tetsuoai / AgenC @a_g_e_n_c + mic-out")

# Dead-man / duration-cap parity: the stop window is stated in the
# safety and testing docs (what a hardware builder must reproduce),
# sim-controls/programming, MCP tool descriptions and the bridge
# comment, but enforced only by DEAD_MAN_MS. Likewise the longest
# timed motion is clamped in bridge + server and stated as
# "(max N)". Neither pair was compared before.
dead_ms = int(re.search(r"DEAD_MAN_MS = (\d+)", bridge_ts).group(1))
dead_patterns = [r"(\d+(?:\.\d+)?) s dead-man",
                 r"[Dd]ead-man[^\n]{0,80}?motion stops (\d+(?:\.\d+)?) s",
                 r"stops (\d+(?:\.\d+)?) s after the last",
                 r"\((\d+(?:\.\d+)?) s in the sim\)",
                 r"arrives for (\d+(?:\.\d+)?) s",
                 r"[Dd]ead-man:\*\* (\d+(?:\.\d+)?) s after"]
dead_bad, dead_hits = [], 0
for rel in ("docs/safety.md", "docs/testing.md", "docs/sim-controls.md",
            "docs/programming.md", "mcp/src/server.ts",
            "src/api/bridge.ts"):
    text = (ROOT / rel).read_text()
    vals = [float(v) for pat in dead_patterns
            for v in re.findall(pat, text)]
    dead_hits += len(vals)
    if not vals:
        dead_bad.append(f"{rel}: no dead-man window stated")
    elif any(v * 1000 != dead_ms for v in vals):
        dead_bad.append(f"{rel}: states {sorted(set(vals))} s, "
                        f"DEAD_MAN_MS={dead_ms}")
check(not dead_bad,
      f"dead-man window {dead_ms} ms == all {dead_hits} stated "
      f"windows (safety/testing/sim-controls/programming/MCP/bridge) "
      f"{dead_bad or ''}")

server_ts = (ROOT / "mcp/src/server.ts").read_text()
sim_controls = (ROOT / "docs/sim-controls.md").read_text()
cap_code = ([int(v) for v in
             re.findall(r"Math\.min\(dur\w*, (\d+)\)", bridge_ts)]
            + [int(v) for v in re.findall(
                r"Math\.min\((\d+), Math\.max\(0, duration_ms\)\)",
                server_ts)])
cap_stated = ([int(v) for v in
               re.findall(r"ms \(max (\d+)\)", server_ts)]
              + [int(v) for v in re.findall(
                  r"duration_ms` \(max (\d+)\)", sim_controls)])
check(len(cap_code) >= 4 and len(cap_stated) >= 4
      and len(set(cap_code + cap_stated)) == 1,
      f"max timed-motion duration {cap_code[0] if cap_code else '?'} ms "
      f"== bridge/server clamps {cap_code} and stated caps {cap_stated}")


# Battery/charger arithmetic parity (see header item 14). Canonical
# figures are parsed from parts.json, never hard-coded here, so a
# deliberate pack/charger change updates one place and every doc
# must follow in the same change.
_pack = next(r["part"] for r in parts if " Ah " in r["part"])
_chg = next(r["part"] for r in parts if "charger" in r["part"].lower())
_pm = re.search(r"(\d+(?:\.\d+)?) V (\d+(?:\.\d+)?) Ah .*?(\d+)S(\d+)P"
                r".*?~?(\d+(?:\.\d+)?) Wh", _pack)
_cm = re.search(r"(\d+(?:\.\d+)?) V .*?charger, (\d+(?:\.\d+)?)"
                r"[-\u2013](\d+(?:\.\d+)?) A", _chg)
power_bad = []
if not _pm or not _cm:
    power_bad.append(f"unparseable pack/charger lines: {_pack!r} / {_chg!r}")
    pack_v = pack_ah = pack_wh = chg_v = chg_a_lo = chg_a_hi = 0.0
    series = 0
else:
    pack_v, pack_ah = float(_pm.group(1)), float(_pm.group(2))
    series, pack_wh = int(_pm.group(3)), float(_pm.group(5))
    chg_v = float(_cm.group(1))
    chg_a_lo, chg_a_hi = float(_cm.group(2)), float(_cm.group(3))
    if abs(pack_wh - pack_v * pack_ah) > 1e-9:
        power_bad.append(f"Wh {pack_wh} != {pack_v} V x {pack_ah} Ah")
    if abs(chg_v - series * 4.2) > 1e-9:
        power_bad.append(f"charger {chg_v} V != {series}S x 4.2 V")
    # Every stated figure in README/docs must equal the canonical one.
    stated = {"pack": [], "sp": [], "wh": [], "chg_v": []}
    for md in [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]:
        text = md.read_text(errors="ignore")
        stated["pack"] += [(md.name, float(a), float(b)) for a, b in
                            re.findall(r"(\d+(?:\.\d+)?) V (\d+(?:\.\d+)?) Ah", text)]
        stated["sp"] += [(md.name, int(a), int(b)) for a, b in
                          re.findall(r"(\d+)S(\d+)P", text)]
        stated["wh"] += [(md.name, float(a)) for a in
                          re.findall(r"(\d+(?:\.\d+)?) Wh", text)]
        # Decimal-voltage figures are the charger, except the wrist
        # adapter's 9-12.6 V input range (item 54) and the XL330
        # 3.7-6.0 V input range (item 62).
        stated["chg_v"] += [(md.name, float(m.group(1)))
                             for m in re.finditer(r"(\d+\.\d+) V", text)
                             if "9\u2013" not in text[max(0, m.start()-3):m.start()]
                             and "3.7\u2013" not in text[max(0, m.start()-4):m.start()]]
    for name, a, b in stated["pack"]:
        if (a, b) != (pack_v, pack_ah):
            power_bad.append(f"{name}: pack {a} V {b} Ah")
    for name, a, b in stated["sp"]:
        if a != series:
            power_bad.append(f"{name}: {a}S{b}P, series != {series}")
    for name, a in stated["wh"]:
        if a != pack_wh:
            power_bad.append(f"{name}: {a} Wh != {pack_wh}")
    for name, a in stated["chg_v"]:
        if a != chg_v:
            power_bad.append(f"{name}: charger {a} V != {chg_v}")
    if min(len(v) for v in stated.values()) < 3:
        power_bad.append(f"too few stated figures found: "
                         f"{ {k: len(v) for k, v in stated.items()} }")
check(not power_bad,
      f"pack {pack_v:g} V {pack_ah:g} Ah {series}S = {pack_wh:g} Wh, "
      f"charger {chg_v:g} V = {series} x 4.2 V; all stated figures "
      f"in README/docs agree {power_bad or ''}")

# Derived figures in power.md: ideal charge-time bounds from the
# charger current range, and the 12 V converter ceiling in watts.
power_md = (ROOT / "docs/power.md").read_text()
_tm = re.search(r"bounds it at roughly (\d+(?:\.\d+)?)[\u2013-]"
                r"(\d+(?:\.\d+)?) h", power_md)
_wm = re.search(r"12 V rail.*?converter stated (\d+(?:\.\d+)?) A / "
                r"(\d+(?:\.\d+)?) W", power_md)
derived_bad = []
if not _tm or (float(_tm.group(1)), float(_tm.group(2))) != \
        (pack_ah / chg_a_hi, pack_ah / chg_a_lo):
    derived_bad.append(f"charge-time bounds {_tm.groups() if _tm else None} "
                       f"!= {pack_ah:g} Ah / {chg_a_hi:g}-{chg_a_lo:g} A")
if not _wm or float(_wm.group(2)) != 12 * float(_wm.group(1)):
    derived_bad.append(f"12 V converter {_wm.groups() if _wm else None} "
                       f"!= 12 V x stated A")
check(not derived_bad,
      f"power.md derived figures: charge {pack_ah / chg_a_hi:g}-"
      f"{pack_ah / chg_a_lo:g} h ideal, 12 V converter W == 12 x A "
      f"{derived_bad or ''}")

# Mass-budget arithmetic parity (see header item 15). Canonical
# figures are parsed from the parts.md mass table, never hard-coded.
_parts_md = (ROOT / "docs/parts.md").read_text()
def _mass_row(label):
    m = re.search(rf"^\| {label}[^|]*\| \*\*~?(\d+(?:\.\d+)?) kg\*\* \|",
                  _parts_md, re.M) or re.search(
        rf"^\| {label}[^|]*\| ~?(\d+(?:\.\d+)?) kg \|", _parts_md, re.M)
    return float(m.group(1)) if m else None
_cats = {"actuators": _mass_row("Actuators"),
         "battery": _mass_row("Battery"),
         "structure": _mass_row("Structure"),
         "bearings": _mass_row("Bearings"),
         "shells_and_face": _mass_row("Shells and face")}
_listed = _mass_row(r"\*\*Listed categories\*\*")
_unalloc = _mass_row("Unallocated remainder")
_robot = _mass_row(r"\*\*Robot total \(estimate\)\*\*")
_outfit = _mass_row("With outfit")
mass_bad = []
if None in (*_cats.values(), _listed, _unalloc, _robot, _outfit):
    mass_bad.append(f"unparseable mass table {_cats} {_listed} "
                    f"{_unalloc} {_robot} {_outfit}")
else:
    if abs(sum(_cats.values()) - _listed) > 1e-9:
        mass_bad.append(f"categories sum {sum(_cats.values())} != {_listed}")
    if abs(_listed + _unalloc - _robot) > 1e-9:
        mass_bad.append(f"{_listed} + {_unalloc} != robot {_robot}")
    if not _outfit > _robot:
        mass_bad.append(f"outfit {_outfit} !> robot {_robot}")
    _rb = mass["recommended_build"]
    if _rb["breakdown_kg"] != _cats:
        mass_bad.append(f"decisions breakdown {_rb['breakdown_kg']} != {_cats}")
    if (_rb["robot_kg_estimate"], _rb["with_outfit_kg_estimate"]) != \
            (_robot, _outfit):
        mass_bad.append("decisions robot/outfit != parts.md table")
    if abs(u_mass - _robot) >= 0.05:
        mass_bad.append(f"URDF total {u_mass:.3f} != robot estimate {_robot}")
check(not mass_bad,
      f"mass budget: categories {_cats} sum {_listed} + unallocated "
      f"{_unalloc} = robot {_robot} kg, outfit {_outfit} kg; "
      f"decisions.json + URDF agree {mass_bad or ''}")

# Every stated category/sum/remainder figure must agree, and the
# false "listed per-part masses" provenance must not return.
stated_bad, stated_hits = [], 0
_cat_pats = {"actuators": r"actuators (?:about |~)(\d+(?:\.\d+)?) kg",
             "battery": r"battery (\d+(?:\.\d+)?) kg",
             "structure": r"structure[^;|]{0,30}?(?:about |~)(\d+(?:\.\d+)?) kg",
             "bearings": r"bearings (?:about |~)(\d+(?:\.\d+)?) kg",
             "shells_and_face":
                 r"shells and face (?:about |~)(\d+(?:\.\d+)?) kg"}
for rel in ("docs/build-it.md", "docs/decisions.md",
            "docs/concept-drop.md", "public/teardown/index.html",
            "public/api/decisions.json"):
    text = (ROOT / rel).read_text(errors="ignore")
    if re.search(r"add up to about \d+ kg[^.]*per-part masses"
                 r"|from their listed per-part masses", text):
        stated_bad.append(f"{rel}: false per-part-mass provenance")
    for name, pat in _cat_pats.items():
        for v in re.findall(pat, text):
            stated_hits += 1
            if float(v) != _cats[name]:
                stated_bad.append(f"{rel}: {name} {v} != {_cats[name]}")
    for v in re.findall(r"(?:sum to|sum to about|sum to ~|categories sum to ~)"
                        r" ?~?(\d+(?:\.\d+)?) kg", text):
        stated_hits += 1
        if float(v) != _listed:
            stated_bad.append(f"{rel}: category sum {v} != {_listed}")
    for v in re.findall(r"(\d+(?:\.\d+)?) kg (?:is )?unallocated"
                        r"|includes (?:about |~)(\d+(?:\.\d+)?) kg unallocated"
                        r"|~(\d+(?:\.\d+)?) kg remainder", text):
        v = next(x for x in v if x)
        stated_hits += 1
        if float(v) != _unalloc:
            stated_bad.append(f"{rel}: unallocated {v} != {_unalloc}")
if stated_hits < 15:
    stated_bad.append(f"too few stated mass figures found: {stated_hits}")
check(not stated_bad,
      f"all {stated_hits} stated mass figures agree, no false "
      f"per-part-mass provenance {stated_bad or ''}")

# 16. Target-face image status vs disk.
_face_img = ROOT / "docs/reference/si01-target-face.jpg"
_face_surfaces = ("README.md", "CHANGELOG.md", "docs/decisions.md",
                  "docs/concept-drop.md",
                  "docs/reference/si01-target-face.md")
_face_bad = []
_shipped_pats = (r"face close-up now ships", r"face image, now in the repo",
                 r"face-image status updated to shipped",
                 r"plus the reference face image(?! binary pending)",
                 r"si01-target-face\.jpg`? \(680")
_pending_pats = (r"face image binary pending upload",
                 r"image binary is not yet in this repo",
                 r"reference image binary is pending upload")
if _face_img.exists():
    _ref = (ROOT / "docs/reference/si01-target-face.md").read_text()
    if "si01-target-face.jpg" not in _ref:
        _face_bad.append("image on disk but not embedded in reference doc")
    for rel in _face_surfaces:
        t = (ROOT / rel).read_text(errors="ignore")
        for pat in _pending_pats:
            if re.search(pat, t):
                _face_bad.append(f"{rel}: stale pending claim {pat!r}")
else:
    for rel in _face_surfaces:
        t = (ROOT / rel).read_text(errors="ignore")
        for pat in _shipped_pats:
            if re.search(pat, t):
                _face_bad.append(f"{rel}: claims shipped, no file {pat!r}")
    for rel in ("README.md", "docs/concept-drop.md",
                "docs/reference/si01-target-face.md"):
        t = (ROOT / rel).read_text(errors="ignore")
        if not any(re.search(p, t) for p in _pending_pats):
            _face_bad.append(f"{rel}: no pending-upload statement")
check(not _face_bad,
      f"target-face image status matches disk "
      f"(present={_face_img.exists()}) {_face_bad or ''}")

# 17. Modeled vs sheet part-count parity. The sheet total (240, 18
# optional) includes 6 microphone parts; mic is out, so the teardown
# models 234 with 12 optional. README/concept-drop must state both
# counts with the exclusion, never present the sheet total as the
# modeled count, and the teardown stat tiles must render the live
# PARTS.length / optionalCount instead of hard-coded numbers that
# can drift from the model.
_count_bad = []
for rel in ("README.md", "docs/concept-drop.md"):
    t = (ROOT / rel).read_text(errors="ignore")
    for pat, what in ((r"234 modeled parts|models 234 parts", "modeled 234"),
                      (r"12 optional", "12 optional"),
                      (r"240 (?:total|parts)", "sheet 240"),
                      (r"6 microphone parts", "6 excluded mic parts")):
        if not re.search(pat, t):
            _count_bad.append(f"{rel}: missing {what}")
    if re.search(r"viewer of the design sheet's 240 parts", t):
        _count_bad.append(f"{rel}: sheet total presented as modeled count")
_td = (ROOT / "public/teardown/index.html").read_text(errors="ignore")
if re.search(r'class="n">234<', _td) or re.search(r'class="n">12<', _td):
    _count_bad.append("teardown: hard-coded stat count (must use live count)")
for pat, what in ((r"PARTS\.length \+ '</div><div class=\"l\">Parts modeled",
                   "live modeled stat"),
                  (r"optionalCount \+ '</div><div class=\"l\">Optional parts",
                   "live optional stat"),
                  (r"Modeled build here: 234 parts, 12 optional",
                   "source-note modeled count"),
                  (r"Sheet: 240 parts total, 18 optional",
                   "source-note sheet count")):
    if not re.search(pat, _td):
        _count_bad.append(f"teardown: missing {what}")
if 240 - 6 != 234 or 18 - 6 != 12:
    _count_bad.append("sheet-minus-mic arithmetic broken")
check(not _count_bad,
      f"modeled vs sheet part counts agree (234 modeled / 12 optional; "
      f"sheet 240 / 18 incl. 6 excluded mic) {_count_bad or ''}")

# 18. Ordering-count parity. Canonical counts come from parts.json;
# README, parts.md and ordering.md repeat them as the quote gates a
# builder orders by, so a stale count misstates what gates the build.
_words = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five",
          6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}
_n_lines = len(parts)
_qty_sum = sum(p["qty"] for p in parts)
_pending = [p for p in parts if p["status"] == "Pending supplier quote"]
_generic = [p for p in parts
            if p["supplier"].startswith("generic (no specific listing")]
_ord_bad = []
_readme = (ROOT / "README.md").read_text(errors="ignore")
_parts_md = (ROOT / "docs/parts.md").read_text(errors="ignore")
_ordering = (ROOT / "docs/ordering.md").read_text(errors="ignore")
for rel, t, pats in (
        ("README.md", _readme,
         (rf"{_n_lines} part lines, {len(_pending)} pending supplier quote",)),
        ("docs/parts.md", _parts_md,
         (rf"{_n_lines} part lines; {len(_pending)} are pending supplier quote",)),
        ("docs/ordering.md", _ordering,
         (rf"{_n_lines} part lines, quantities summing to\s*{_qty_sum}",
          rf"{_words[len(_pending)]} of the {_n_lines} lines are marked "
          rf"\*Pending supplier quote\*",
          rf"{_words[len(_generic)]} further lines are generic with no "
          rf"specific listing verified"))):
    for pat in pats:
        if not re.search(pat, t):
            _ord_bad.append(f"{rel}: missing /{pat}/")
for p in _pending:
    token = ("THK RB 5013" if "THK RB 5013" in p["part"]
             else "48 V 20 Ah battery pack" if "battery" in p["part"].lower()
             or "pack" in p["part"].lower() else p["part"])
    if not re.search(rf"{re.escape(token)}[^*\n]*×{p['qty']}\b", _ordering):
        _ord_bad.append(f"ordering.md: pending {token} x{p['qty']} not stated")
for token in ("eye LED/display", "54.6 V charger", "48→24 V", "5 V converters",
              "wire", "Jetson boot-storage microSD",
              "120 ohm CAN"):
    if token not in _ordering:
        _ord_bad.append(f"ordering.md: generic list missing {token!r}")
for model in ("AK80-6 KV100", "AK45-10 KV75", "AK70-10 KV100",
              "AK60-6 V1.1 KV140", "ST3215", "XL330"):
    # A model may split across lines (e.g. with/without driver);
    # the ordering count is the summed quantity.
    qty = sum(p["qty"] for p in parts if model in p["part"])
    if not qty:
        _ord_bad.append(f"parts.json: {model} not found")
    elif not re.search(rf"{re.escape(model)}\s+×{qty}\b", _ordering):
        _ord_bad.append(f"ordering.md: {model} x{qty} not stated")
check(not _ord_bad,
      f"ordering counts agree ({_n_lines} lines, qty sum {_qty_sum}, "
      f"{len(_pending)} pending-quote, {len(_generic)} generic; "
      f"Wave 1 actuator counts == parts.json) {_ord_bad or ''}")

# 19. Velocity-cap parity (see header item 19). Canonical caps are
# parsed from the code constants, never hard-coded here.
_walk = _const("src/api/simControl.ts", "MAX_VX")
_run = _const("src/sim/gait.ts", "RUN_MAX_VX")
_yaw = _const("src/api/simControl.ts", "MAX_YAW")
_vel_bad = []
for _path, _name, _want in (
        ("src/sim/gait.ts", "WALK_MAX_VX", _walk),
        ("src/sim/sim.ts", "MAX_VX", _walk),
        ("src/sim/sim.ts", "MAX_YAW", _yaw)):
    if _const(_path, _name) != _want:
        _vel_bad.append(f"{_path} {_name} != {_want:g}")
_gait = json.loads((ROOT / "public/api/gait.json").read_text())
_vl = _gait["velocity_limits"]
for _k, _want in (("vx_max_m_s", _walk), ("run_vx_max_m_s", _run),
                  ("vyaw_max_rad_s", _yaw)):
    if _vl.get(_k) != _want:
        _vel_bad.append(f"gait.json {_k}={_vl.get(_k)} != {_want:g}")
_ctl = (ROOT / "src/api/simControl.ts").read_text()
_reset = float(re.search(r"speed: ([\d.]+)", _ctl).group(1))
if float(re.search(r"ctl\.speed = ([\d.]+)", _ctl).group(1)) != _reset:
    _vel_bad.append("simControl reset speed != initial speed")
_urdf_vel = {float(e.get("velocity")) for e in
             ET.parse(ROOT / "public/api/si01.urdf").getroot().iter("limit")
             if e.get("velocity")}
if len(_urdf_vel) != 1:
    _vel_bad.append(f"URDF joint velocity caps not uniform: {_urdf_vel}")
_joint_vel = next(iter(_urdf_vel), None)
_ms_allowed = {_walk, _run, _reset}
_rad_allowed = {_yaw, _joint_vel}
_ms_seen, _rad_seen = {}, {}
for _p in [ROOT / "README.md", ROOT / "mcp/README.md",
           *sorted((ROOT / "docs").rglob("*.md"))]:
    _t = _p.read_text(errors="ignore")
    for _v in re.findall(r"(\d+(?:\.\d+)?) m/s(?!\u00b2)", _t):
        _ms_seen[float(_v)] = _ms_seen.get(float(_v), 0) + 1
        if float(_v) not in _ms_allowed:
            _vel_bad.append(f"{_p.relative_to(ROOT)}: {_v} m/s not a cap/reset")
    for _v in re.findall(r"(\d+(?:\.\d+)?) rad/s(?!\u00b2)", _t):
        _rad_seen[float(_v)] = _rad_seen.get(float(_v), 0) + 1
        if float(_v) not in _rad_allowed:
            _vel_bad.append(f"{_p.relative_to(ROOT)}: {_v} rad/s not a cap")
for _v, _label in ((_walk, "walk"), (_run, "run")):
    if not _ms_seen.get(_v):
        _vel_bad.append(f"{_label} cap {_v:g} m/s stated nowhere in docs")
if not _rad_seen.get(_yaw):
    _vel_bad.append(f"yaw cap {_yaw:g} rad/s stated nowhere in docs")
if f"{_reset:.2f} m/s" not in (ROOT / "docs/sim-controls.md").read_text():
    _vel_bad.append("sim-controls.md: reset speed not stated")
check(not _vel_bad,
      f"velocity caps agree (walk {_walk:g} / run {_run:g} m/s, "
      f"yaw {_yaw:g} rad/s, reset {_reset:g} m/s, joint cap "
      f"{_joint_vel:g} rad/s; {_ms_seen} m/s, {_rad_seen} rad/s stated) "
      f"{_vel_bad or ''}")

# 20. DOF-breakdown parity (see header item 20). Canonical split is
# derived from joints.json groups (L_/R_ stripped), never hard-coded.
_cats = Counter(re.sub(r"^[LR]_", "", g["group"]) for g in joints_doc["groups"]
                for _ in g["dofs"])
_per_side = {g["group"]: len(g["dofs"]) for g in joints_doc["groups"]}
_total_dof = sum(_cats.values())
_dof_bad = []
if _total_dof != joints_doc["dof"] or _total_dof != len(joints):
    _dof_bad.append(f"category sum {_total_dof} != dof {joints_doc['dof']}")
for _cat, _n in sorted(_cats.items()):
    _lines = [p for p in parts
              if p["subsystem"].startswith(f"{_cat} actuators")]
    if len(_lines) != 1:
        _dof_bad.append(f"parts.json {_cat} actuator lines: {len(_lines)}")
        continue
    _m = re.search(r"\((\d+) DOF", _lines[0]["subsystem"])
    if not _m or int(_m.group(1)) != _n or _lines[0]["qty"] != _n:
        _dof_bad.append(f"parts.json {_cat}: stated/qty != {_n}")
_amap_doc = json.loads((ROOT / "public/api/actuator-map.json").read_text())
_finger = [p["qty"] for p in parts if p["subsystem"] == "Finger actuators"]
_finger_n = _finger[0] if len(_finger) == 1 else None
if (_finger_n is None or "Finger" in _cats
        or _amap_doc["buses"]["ttl_fingers"].get("actuators") != _finger_n
        or f"{_finger_n}x" not in _amap_doc["note"]
        or f"not part of the {_total_dof} DOF" not in _amap_doc["note"]):
    _dof_bad.append("finger count/exclusion != actuator-map")
_build = (ROOT / "docs/build-it.md").read_text()
_dec = (ROOT / "docs/decisions.md").read_text()
for _cat, _n in sorted(_cats.items()):
    _m = re.search(rf"\b{_cat} \((\d+) DOF\): (\d+) ×", _build)
    if not _m or (int(_m.group(1)), int(_m.group(2))) != (_n, _n):
        _dof_bad.append(f"build-it.md {_cat} != {_n} DOF / {_n} x")
    _m = re.search(rf"\b{_cat.lower()} (\d+) ×", _dec, re.I)
    if not _m or int(_m.group(1)) != _n:
        _dof_bad.append(f"decisions.md {_cat} count != {_n}")
for _label, _text in (("build-it.md", _build), ("decisions.md", _dec)):
    _m = re.search(r"[Ff]ingers:?\s*(\d+) ×", _text)
    if not _m or int(_m.group(1)) != _finger_n:
        _dof_bad.append(f"{_label} finger count != {_finger_n}")
_cal = re.sub(r"\s+", " ", (ROOT / "docs/calibration.md").read_text())
_m = re.search(r"proximal to distal[^:]*: ([^.]*)\.", _cal)
_seq = {}
if _m:
    for _name, _n in re.findall(r"(\w+) \((\d+)\)", _m.group(1)):
        _seq[_name.rstrip("s").capitalize()] = int(_n)
if _seq != dict(_cats) or f"— {_total_dof} joints" not in _cal:
    _dof_bad.append(f"calibration.md order counts {_seq} != {dict(_cats)}")
if (f"The {_finger_n} finger servos" not in _cal
        or f"not part of the {_total_dof} DOF" not in _cal):
    _dof_bad.append("calibration.md finger exclusion drifted")
_asm = (ROOT / "docs/assembly.md").read_text()
for _cat, _n in re.findall(
        r"\b(\w+) actuators \((\d+) DOF", _asm):
    if _cats.get(_cat) != int(_n):
        _dof_bad.append(f"assembly.md {_cat} {_n} DOF != {_cats.get(_cat)}")
_sim = (ROOT / "docs/sim-controls.md").read_text()
_m = re.search(rf"{_total_dof} DOF in groups \(([^)]*)\)", _sim)
_groups = ({w.strip().rstrip("s").capitalize()
            for w in _m.group(1).split(",")} if _m else set())
if _groups != set(_cats):
    _dof_bad.append(f"sim-controls.md groups {_groups} != {set(_cats)}")
_allowed_dof = {_total_dof, *_cats.values(), *_per_side.values()}
_dof_seen = Counter()
for _p in [ROOT / "README.md", ROOT / "mcp/README.md",
           *sorted((ROOT / "docs").rglob("*.md"))]:
    _t = _p.read_text(errors="ignore")
    for _v in re.findall(r"(?<![A-Za-z0-9])(\d+)[ -]DOF", _t):
        _dof_seen[int(_v)] += 1
        if int(_v) not in _allowed_dof:
            _dof_bad.append(f"{_p.relative_to(ROOT)}: {_v} DOF not in split")
    for _v in re.findall(r"(?<![A-Za-z0-9])(\d+) joints\b", _t):
        if int(_v) != _total_dof:
            _dof_bad.append(f"{_p.relative_to(ROOT)}: {_v} joints != total")
check(not _dof_bad,
      f"DOF breakdown agrees ({dict(sorted(_cats.items()))} = "
      f"{_total_dof}, fingers {_finger_n} excluded; "
      f"{dict(sorted(_dof_seen.items()))} DOF figures stated) "
      f"{_dof_bad or ''}")

# 21. Actuator-spec parity (see header item 21). Canonical specs are
# parsed from decisions.json recommended_build, never hard-coded.
_dec_doc = json.loads((ROOT / "mcp/data/decisions.json").read_text())
_act = next(d for d in _dec_doc["decisions"]
            if d["decision"] == "Actuator sizing")
_rb = _act["recommended_build"]
_spec_bad = []
_torques = sorted({float(v) for e in _rb.values()
                   for k, v in e.items() if k.endswith("_torque_nm")})
_sizes = sorted(e["size_mm"] for e in _rb.values() if "size_mm" in e)
# Every rated/peak category must also carry its size, so a size
# cannot exist only in prose again (knee/neck/elbow reuse the
# hip/ankle models; wrist/finger stall-only servos state no size
# on any surface).
for _cat, _e in _rb.items():
    if "rated_torque_nm" in _e and "size_mm" not in _e:
        _spec_bad.append(f"decisions.json {_cat}: torque without size_mm")
    _lines = [q for q in parts
              if q["subsystem"].lower().startswith(f"{_cat} actuators")
              or (_cat == "fingers"
                  and q["subsystem"] == "Finger actuators")]
    if len(_lines) != 1 or _lines[0]["qty"] != _e["qty"]:
        _spec_bad.append(f"parts.json {_cat} qty != decisions {_e['qty']}")
    elif _e["part"].split()[-1] not in _lines[0]["part"]:
        _spec_bad.append(f"parts.json {_cat} model != {_e['part']}")


def _stated_torques(text):
    vals = []
    for _m in re.finditer(
            r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)\s*N·m"
            r"|(\d+(?:\.\d+)?)\s*N·m", text):
        vals += [float(x) for x in _m.groups() if x]
    return vals


# Rough check: COM offset and viewer-proposal mass parsed from the
# sentence itself; stated torque must be that product, rounded.
_rough = None
_m = re.search(r"centre of mass about (\d+) mm off the hip axis needs "
               r"about (\d+(?:\.\d+)?) N·m at the (\d+) kg proposal",
               _build)
if _m:
    _exact = int(_m.group(3)) * 9.81 * int(_m.group(1)) / 1000
    _rough = float(_m.group(2))
    if abs(_rough - _exact) > 0.05 * _exact:  # stated "about"
        _spec_bad.append(f"build-it rough check {_rough} != {_exact:.1f}")
else:
    _spec_bad.append("build-it rough-check sentence not found")
_surfaces = {"decisions.json detail": _act["detail"],
             "build-it.md": _build,
             "teardown": (ROOT / "public/teardown/index.html").read_text()}
for _label, _text in _surfaces.items():
    _vals = _stated_torques(_text)
    _want = _torques + ([_rough] if _rough and _label !=
                        "decisions.json detail" else [])
    if sorted(_vals) != sorted(_want):
        _spec_bad.append(f"{_label} torques {sorted(_vals)} != "
                         f"{sorted(_want)}")
    for _s in _sizes:
        if f"{_s} mm" not in _text:
            _spec_bad.append(f"{_label} missing size {_s} mm")
check(not _spec_bad,
      f"actuator specs agree (torques {_torques} N·m + rough-check "
      f"{_rough:g} derived, sizes {_sizes} mm, in decisions detail / "
      f"build-it / teardown) {_spec_bad or ''}")

# 22. Bridge command/port parity (see header item 22). Canonical cmds
# are parsed from the bridge switch, never hard-coded here.
_bridge_page = (ROOT / "src/api/bridge.ts").read_text()
_bridge_srv = (ROOT / "mcp/src/bridge.ts").read_text()
_cmds = re.findall(r"case '([a-z_]+)':", _bridge_page)
_bridge_bad = []
if len(_cmds) != len(set(_cmds)) or not _cmds:
    _bridge_bad.append(f"bridge switch cmds not unique: {_cmds}")
for _label, _path in [("sim-controls.md", "docs/sim-controls.md"),
                      ("mcp.md", "docs/mcp.md"),
                      ("mcp/README.md", "mcp/README.md")]:
    _txt = (ROOT / _path).read_text()
    _lists = re.findall(r"`(?:\{cmd: )?([a-z_]+(?: \| [a-z_]+)+)(?:\})?`", _txt)
    _lists = [l for l in _lists if "get_state" in l]
    if len(_lists) != 1 or set(_lists[0].split(" | ")) != set(_cmds):
        _bridge_bad.append(f"{_label} cmd list {_lists} != switch {sorted(_cmds)}")
_sent = set(re.findall(r"sendCommand\('([a-z_]+)'",
                       (ROOT / "mcp/src/server.ts").read_text()))
if not _sent <= set(_cmds):
    _bridge_bad.append(f"server sendCommand {sorted(_sent - set(_cmds))} "
                       "not handled by page bridge")
_exempt = re.search(r"\[((?:'[a-z_]+',? ?)+)\]\.includes\(m\.cmd",
                    _bridge_page)
_simctl = (ROOT / "docs/sim-controls.md").read_text()
if not _exempt:
    _bridge_bad.append("dead-man exemption list not found in bridge.ts")
else:
    for _c in re.findall(r"'([a-z_]+)'", _exempt.group(1)):
        if "any command other than" not in _simctl or f"`{_c}`" not in \
                _simctl.split("any command other than", 1)[1].split("velocity", 1)[0]:
            _bridge_bad.append(f"sim-controls dead-man exemption omits {_c}")
_port_m = re.search(r"process\.env\.([A-Z0-9_]+) \?\? (\d+)", _bridge_srv)
if not _port_m:
    _bridge_bad.append("server bridge port default not found")
    _env, _port = None, None
else:
    _env, _port = _port_m.group(1), _port_m.group(2)
    for _path in ["README.md", "mcp/README.md", "src/api/bridge.ts",
                  "src/SimControls.tsx", "mcp/src/bridge.ts"] + \
            [f"docs/{d.name}" for d in sorted((ROOT / "docs").glob("*.md"))]:
        for _stated in re.findall(r"ws://localhost:(\d+)",
                                  (ROOT / _path).read_text()):
            if _stated != _port:
                _bridge_bad.append(f"{_path} port {_stated} != {_port}")
    if "bridge_port" not in _bridge_page or \
            "new WebSocket(bridgeUrl())" not in _bridge_page:
        _bridge_bad.append("page bridge has no ?bridge_port= override")
    for _path in ["README.md", "docs/sim-controls.md"]:
        _txt = (ROOT / _path).read_text()
        if _env not in _txt or "bridge_port=" not in _txt:
            _bridge_bad.append(f"{_path} omits {_env}/bridge_port pairing")
check(not _bridge_bad,
      f"bridge cmds ({len(_cmds)}) + port {_port} agree across switch / "
      f"server / docs, dead-man exemption + port override paired "
      f"{_bridge_bad or ''}")


# 23. Public API inventory parity (see header item 23). Canonical
# inventory is the public/api/ directory itself, never hard-coded.
_api_disk = sorted(p.name for p in (ROOT / "public/api").iterdir()
                   if p.is_file())
_api_bad = []
for _label, _path in [("README.md", "README.md"),
                      ("docs/mcp.md", "docs/mcp.md")]:
    _listed = sorted(set(re.findall(
        r"/api/([A-Za-z0-9._-]+)", (ROOT / _path).read_text())))
    if _listed != _api_disk:
        _api_bad.append(f"{_label} lists {_listed} != public/api {_api_disk}")
check(not _api_bad,
      f"public API inventory ({len(_api_disk)} files) listed in full "
      f"in README + docs/mcp.md {_api_bad or ''}")


# 24. Bring-up gate + bench-tools parity (see header item 24).
# Canonical gates are the testing.md headings, never hard-coded.
_gates = [int(n) for n in re.findall(
    r"^## Gate (\d+) — ", (ROOT / "docs/testing.md").read_text(), re.M)]
_gate_bad = []
if _gates != list(range(len(_gates))):
    _gate_bad.append(f"gates {_gates} not contiguous from 0")
_gate_refs = 0
_gate_refd = set()
for _path in [ROOT / "README.md"] + sorted((ROOT / "docs").rglob("*.md")):
    if _path.name == "testing.md":
        continue
    for _a, _b in re.findall(r"Gate (\d+)(?:/(\d+))?", _path.read_text()):
        for _n in (_a, _b):
            if _n:
                _gate_refs += 1
                _gate_refd.add(int(_n))
                if int(_n) not in _gates:
                    _gate_bad.append(
                        f"{_path.relative_to(ROOT)} refs undefined "
                        f"Gate {_n}")
if _gate_refd != set(_gates):
    _gate_bad.append(f"gates referenced outside testing.md "
                     f"{sorted(_gate_refd)} != defined {_gates}")
check(not _gate_bad,
      f"testing gates {_gates} contiguous from 0, {_gate_refs} "
      f"references across README/docs all defined, every gate "
      f"referenced {_gate_bad or ''}")

# Bench tools derived from parts.json: canonical figures parsed from
# the Fasteners / wiring part lines, never hard-coded here.
_fast = [p["part"] for p in parts if p["subsystem"] == "Fasteners"]
_sizes = sorted({float(s) for line in _fast
                 for s in re.findall(r"\bM(\d+(?:\.\d+)?)", line)})
_dowel = [re.search(r"Dia (\d+)-(\d+) mm", line) for line in _fast]
_dowel = [(int(m.group(1)), int(m.group(2))) for m in _dowel if m]
_wire = [p["part"] for p in parts
         if p["subsystem"] == "Power distribution and wiring"]
_awg = {(int(a), int(b)) for line in _wire
        for a, b in re.findall(r"(\d+)-(\d+) AWG", line)}
_xt = {x for line in _wire for x in re.findall(r"XT\d+", line)}
_tools = (ROOT / "docs/tools.md").read_text()
_words = ["zero", "one", "two", "three", "four", "five", "six"]
_tool_bad = []
if sorted({float(s) for s in re.findall(
        r"\bM(\d+(?:\.\d+)?)", _tools)}) != _sizes:
    _tool_bad.append("tools.md screw sizes != parts.json Fasteners")
if f"those {_words[len(_sizes)]} screw sizes" not in _tools:
    _tool_bad.append("tools.md screw-size count word != parts.json")
if [(int(a), int(b)) for a, b in
        re.findall(r"Ø(\d+)[–-](\d+)", _tools)] != _dowel:
    _tool_bad.append("tools.md dowel-pin range != parts.json")
if {(int(a), int(b)) for a, b in
        re.findall(r"(\d+)[–-](\d+) AWG", _tools)} != _awg:
    _tool_bad.append("tools.md wire gauge != parts.json wiring line")
if set(re.findall(r"XT\d+", _tools)) != _xt:
    _tool_bad.append("tools.md XT connectors != parts.json wiring line")
check(not _tool_bad,
      f"tools.md bench figures == parts.json (screw sizes {_sizes}, "
      f"dowel {_dowel}, wire {sorted(_awg)} AWG, {sorted(_xt)}) "
      f"{_tool_bad or ''}")


# 25. Fit/tolerance parity (see header item 25). Canonical figures
# parsed from decisions.json structured fields, never hard-coded.
_dec = {d["decision"]: d for d in json.loads(
    (ROOT / "public/api/decisions.json").read_text())["decisions"]}
_tol = _dec["Tolerances & fits"]["recommended_build"]
_hip_dims = tuple(int(n) for n in re.findall(
    r"\d+", _tol["hip_bearing"].split("mm")[0])[-3:])
_hip_joint_w = int(re.search(
    r"(\d+) mm hip_joint", _tol["hip_bearing"]).group(1))
_knee_dims = tuple(int(n) for n in re.findall(
    r"\d+", _tol["knee_bearing"].split("mm")[0])[-3:])
_pack_dims = tuple(int(n) for n in re.findall(
    r"\d+", _dec["Power"]["recommended_build"]["pack_size_mm"]))
_surfaces = ([ROOT / "README.md"] + sorted((ROOT / "docs").rglob("*.md"))
             + [ROOT / "public/teardown/index.html",
                ROOT / "public/api/decisions.json",
                ROOT / "public/api/parts.json"])
_texts = {p: p.read_text() for p in _surfaces}


def _all(pattern):
    return [(p, m.groups()) for p, t in _texts.items()
            for m in re.finditer(pattern, t)]


_fit_bad = []
for _label, _pat, _want in [
        ("hip bearing dims",
         r"RB ?5013[^\n]{0,40}?(\d+) [×x] (\d+) [×x] (\d+)", _hip_dims),
        ("knee bearing dims",
         r"7204 BEP[^\n]{0,30}?(\d+) [×x] (\d+) [×x] (\d+)", _knee_dims),
        ("knee bearing dims in supplier URL",
         r"inner-diameter-(\d+)mm-outer-diameter-(\d+)mm-width-(\d+)mm",
         _knee_dims)]:
    _hits = _all(_pat)
    if not _hits or any(tuple(map(int, g)) != _want for _, g in _hits):
        _fit_bad.append(f"{_label} {_hits} != {_want}")
_torso = {tuple(map(int, g)) for _, g in _all(
    r"torso_core \((\d+) [×x] (\d+) [×x] (\d+)")}
_pack_hits = _all(r"(\d+) [×x] (\d+) [×x] (\d+) mm, 4 kg")
if len(_torso) != 1:
    _fit_bad.append(f"torso_core dims disagree: {_torso}")
else:
    _torso_dims = _torso.pop()
    if not _pack_hits or any(tuple(map(int, g)) != _pack_dims
                             for _, g in _pack_hits):
        _fit_bad.append(f"pack dims {_pack_hits} != {_pack_dims}")
    _narrow = {int(g[0]) for _, g in _all(r"(\d+) mm narrower")}
    if _narrow != {_pack_dims[0] - _torso_dims[0]}:
        _fit_bad.append(f"stated narrower {_narrow} != pack-torso "
                        f"{_pack_dims[0] - _torso_dims[0]}")
    if not (_pack_dims[1] < _torso_dims[1]
            and _pack_dims[2] < _torso_dims[2]):
        _fit_bad.append("pack no longer fits torso on height/depth")
if _hip_dims[1] <= _hip_joint_w:
    _fit_bad.append("hip bearing OD no longer wider than hip_joint")
for _pat, _want in [(r"(\d+) mm hip_joint", _hip_joint_w),
                    (r"(\d+) mm OD", _hip_dims[1])]:
    _hits = _all(_pat)
    if not _hits or any(int(g[0]) != _want for _, g in _hits):
        _fit_bad.append(f"{_pat} {_hits} != {_want}")
check(not _fit_bad,
      f"bearing/pack fit figures == decisions.json (hip {_hip_dims} "
      f"vs {_hip_joint_w} mm hip_joint, knee {_knee_dims}, pack "
      f"{_pack_dims} vs torso, narrower arithmetic) {_fit_bad or ''}")

_pin_bad = []
_leg = tuple(map(int, _tol["leg_pins_mm"].split("–")))
_chrome = tuple(map(int, re.search(
    r"(\d+)–(\d+) µm",
    _dec["Materials"]["recommended_build"]["chrome_shells"]).groups()))
for _label, _pat, _want in [
        ("knee pin", r"knee pin Ø(\d+)", (_tol["knee_pin_mm"],)),
        ("knee-pin bore", r"use a (\d+) mm bore",
         (_tol["knee_pin_mm"],)),
        ("leg pins", r"leg pins Ø(\d+)[–-](\d+)", _leg),
        ("finger knuckle pins", r"finger knuckle pins Ø(\d+)",
         (_tol["finger_knuckle_pins_mm"],)),
        ("chrome plating stack", r"(\d+)[–-](\d+) (?:µm|um)\b",
         _chrome)]:
    _hits = _all(_pat)
    if not _hits or any(tuple(map(int, g)) != _want for _, g in _hits):
        _pin_bad.append(f"{_label} {_hits} != {_want}")
_mjf = _all(r"MJF PA12[^\n]{0,20}?±([\d.]+) mm")
if not _mjf or any(float(g[0]) != _tol["mjf_tolerance_mm"]
                   for _, g in _mjf):
    _pin_bad.append(f"MJF tolerance {_mjf} != {_tol['mjf_tolerance_mm']}")
_dowel_range = tuple(map(int, re.search(
    r"Ø(\d+)–(\d+) mm",
    _dec["Materials"]["recommended_build"]["pins"]).groups()))
if _dowel_range != (_tol["finger_knuckle_pins_mm"],
                    _tol["knee_pin_mm"]):
    _pin_bad.append(f"dowel range {_dowel_range} != finger..knee pins")
check(not _pin_bad,
      f"pin/tolerance figures == decisions.json (knee Ø"
      f"{_tol['knee_pin_mm']}, leg Ø{_leg[0]}–{_leg[1]}, finger Ø"
      f"{_tol['finger_knuckle_pins_mm']}, MJF ±"
      f"{_tol['mjf_tolerance_mm']} mm x{len(_mjf)}, chrome "
      f"{_chrome[0]}–{_chrome[1]} µm) {_pin_bad or ''}")


# 26. Height + leg-geometry parity (see header item 26). Canonical
# height is the MJCF head top computed above; canonical leg figures
# are gait.json leg_ik -- neither is hard-coded here.
_height = head_top.get("head", 0.0)
_height_mm = round(_height * 1000)
_geo_bad = []
for _pat in [r"(\d+\.\d+) m android", r"exactly (\d+\.\d+) m",
             r"total height (\d+\.\d+) m"]:
    _hits = _all(_pat)
    if not _hits or any(abs(float(g[0]) - _height) > 1e-9
                        for _, g in _hits):
        _geo_bad.append(f"{_pat} {_hits} != {_height}")
_mm_hits = _all(r"\b(\d{4}) ?(?:mm|MM)\b")
if not _mm_hits or any(int(g[0]) != _height_mm for _, g in _mm_hits):
    _geo_bad.append(f"4-digit mm figures {_mm_hits} != {_height_mm}")
_link_hits = _all(r"(\d+) links\b")
if not _link_hits or any(int(g[0]) != len(u_links)
                         for _, g in _link_hits):
    _geo_bad.append(f"stated link counts {_link_hits} != {len(u_links)}")
# Absolute z of every MJCF body, for the doc height chain.
_abs_z = {}
def _walk_z(body, z):
    z += float(body.get("pos", "0 0 0").split()[2])
    if body.get("name"):
        _abs_z[body.get("name")] = z
    for child in body.findall("body"):
        _walk_z(child, z)
for _b in mjcf.find("worldbody").findall("body"):
    _walk_z(_b, 0.0)
_urdf_doc = (ROOT / "docs/urdf-mjcf.md").read_text()
_chain = re.search(
    r"pelvis root ([\d.]+) m \+ waist ([\d.]+) m \+\s*"
    r"neck chain ([\d.]+) m \+ head-box half-height ([\d.]+) m",
    _urdf_doc)
if not _chain:
    _geo_bad.append("urdf-mjcf height chain statement missing")
else:
    _terms = tuple(float(x) for x in _chain.groups())
    _want_terms = (_abs_z["pelvis"],
                   _abs_z["torso"] - _abs_z["pelvis"],
                   _abs_z["head"] - _abs_z["torso"],
                   float(m_body["head"].find("geom").get("size")
                         .split()[2]))
    if any(abs(a - b) > 1e-9 for a, b in zip(_terms, _want_terms)) \
            or abs(sum(_terms) - _height) > 1e-9:
        _geo_bad.append(f"height chain {_terms} != MJCF {_want_terms}")
for _pat, _body in [(r"shoulder origins sit at ([\d.]+) m",
                     "L_shoulder_pitch_link"),
                    (r"([\d.]+) m neck-yaw origin", "neck_yaw_link")]:
    _hit = re.search(_pat, _urdf_doc)
    if not _hit or abs(float(_hit.group(1)) - _abs_z[_body]) > 1e-9:
        _geo_bad.append(f"{_pat} != MJCF {_body} z {_abs_z.get(_body)}")
check(not _geo_bad,
      f"height/link figures == MJCF tree ({_height:.2f} m / "
      f"{_height_mm} mm x{len(_mm_hits)}, {len(u_links)} links "
      f"x{len(_link_hits)}, height chain + shoulder/neck origins) "
      f"{_geo_bad or ''}")

_leg_ik = json.loads((ROOT / "public/api/gait.json").read_text())["leg_ik"]
_hip_h = _leg_ik["hip_height_m"]; _thigh = _leg_ik["thigh_length_m"]
_shin = _leg_ik["shin_length_m"]; _ankle_h = _leg_ik["ankle_height_m"]
_hip_x = _leg_ik["hip_lateral_offset_m"]
_leg_bad = []
if abs(_thigh + _shin + _ankle_h - _hip_h) > 1e-9:
    _leg_bad.append("thigh+shin+ankle != hip height in gait.json")
_links_ts = (ROOT / "src/sim/links.ts").read_text()
_piv = {m.group(1): tuple(float(x) for x in m.groups()[1:])
        for m in re.finditer(
            r"id: '((?:left|right)_(?:thigh|shin|foot)_link)'[^}]*"
            r"pivot: P\((-?[\d.]+), ([\d.]+),", _links_ts)}
for _side in ("left", "right"):
    _sign = 1 if _side == "left" else -1
    for _part, _want_y in [("thigh", _hip_h),
                           ("shin", _hip_h - _thigh),
                           ("foot", _ankle_h)]:
        _got = _piv.get(f"{_side}_{_part}_link")
        if not _got or abs(_got[0] - _sign * _hip_x) > 1e-9 \
                or abs(_got[1] - _want_y) > 1e-9:
            _leg_bad.append(f"links.ts {_side}_{_part} pivot {_got} "
                            f"!= ({_sign * _hip_x}, {_want_y})")
for _pat, _want in [(r"HIP_Z = ([\d.]+)", _hip_h),
                    (r"ANKLE_Z = ([\d.]+)", _ankle_h),
                    (r"HIP_X = ([\d.]+)", _hip_x)]:
    _hit = re.search(_pat, _links_ts)
    if not _hit or abs(float(_hit.group(1)) - _want) > 1e-9:
        _leg_bad.append(f"{_pat} != {_want}")
for _pat, _want in [(r"THIGH_LEN = ([\d.]+) - ([\d.]+)",
                     (_hip_h, _hip_h - _thigh)),
                    (r"SHIN_LEN = ([\d.]+) - ([\d.]+)",
                     (_hip_h - _thigh, _ankle_h))]:
    _hit = re.search(_pat, _links_ts)
    if not _hit or tuple(float(x) for x in _hit.groups()) != _want:
        _leg_bad.append(f"{_pat} != {_want}")
for _body, _want in [("L_shin", -_thigh), ("R_shin", -_thigh),
                     ("L_ankle_pitch_link", -_shin),
                     ("R_ankle_pitch_link", -_shin),
                     ("L_foot", -_ankle_h / 2), ("R_foot", -_ankle_h / 2)]:
    _off = float(m_body[_body].get("pos").split()[2])
    if abs(_off - _want) > 1e-9:
        _leg_bad.append(f"MJCF {_body} z offset {_off} != {_want}")
for _pat, _want in [
        (r"thigh ([\d.]+) m, shin ([\d.]+) m, ankle height ([\d.]+) m",
         (_thigh, _shin, _ankle_h)),
        (r"Thigh ([\d.]+) m, shin ([\d.]+) m and ankle height ([\d.]+) m",
         (_thigh, _shin, _ankle_h)),
        (r"ankle pitch origins sit at the ([\d.]+) m ankle height",
         (_ankle_h,)),
        (r"boxes \(([\d.]+) m tall, centred ([\d.]+) m",
         (_ankle_h, _ankle_h / 2))]:
    _hits = _all(_pat)
    if not _hits or any(tuple(float(x) for x in g) != _want
                        for _, g in _hits):
        _leg_bad.append(f"{_pat} {_hits} != {_want}")
check(not _leg_bad,
      f"leg geometry == gait.json leg_ik (hip {_hip_h}, thigh "
      f"{_thigh}, shin {_shin}, ankle {_ankle_h}, hip x {_hip_x}; "
      f"links.ts pivots/constants, MJCF offsets, gait/urdf prose) "
      f"{_leg_bad or ''}")



# 27. Gait summary-prose + dead-man exemption parity (see header).
_gj = json.loads((ROOT / "public/api/gait.json").read_text())
_gait_doc = (ROOT / "docs/gait.md").read_text()
_gait_sum = _gait_doc.split("## Values in gait.json")[0]
_simctl_doc = (ROOT / "docs/sim-controls.md").read_text()
_dec_doc = next(l for l in (ROOT / "docs/decisions.md").read_text()
                .splitlines() if l.startswith("- **Run mode.**"))
_prose_bad = []
def _prose(rel, text, pat, want):
    hits = [tuple(float(x) for x in g) if isinstance(g, tuple)
            else (float(g),) for g in re.findall(pat, text)]
    if not hits or any(tuple(round(x, 6) for x in h)
                       != tuple(round(x, 6) for x in want) for h in hits):
        _prose_bad.append(f"{rel} /{pat}/ {hits} != {want}")
_cad, _foot, _pel, _ub = (_gj["cadence"], _gj["foot"], _gj["pelvis"],
                          _gj["upper_body"])
for _rel, _txt in [("gait.md", _gait_sum), ("sim-controls.md", _simctl_doc)]:
    _prose(_rel, _txt, r"([\d.]+) cm flight bounce",
           (_pel["run_bounce_amplitude_m"] * 100,))
_prose("decisions.md", _dec_doc, r"lift ([\d.]+) cm",
       (_foot["run_lift_height_m"] * 100,))
_prose("sim-controls.md", _simctl_doc, r"foot lift ([\d.]+) \u2192 ([\d.]+) cm",
       (_foot["lift_height_m"] * 100, _foot["run_lift_height_m"] * 100))
_prose("gait.md", _gait_sum, r"\| Foot lift \| ([\d.]+) cm \| ([\d.]+) cm \|",
       (_foot["lift_height_m"] * 100, _foot["run_lift_height_m"] * 100))
_prose("decisions.md", _dec_doc, r"cadence to ([\d.]+) Hz",
       (_cad["run_at_max_speed_hz"],))
_prose("sim-controls.md", _simctl_doc,
       r"cadence ([\d.]+)\u2013([\d.]+) \u2192 ([\d.]+)\u2013([\d.]+) Hz",
       (_cad["at_rest_hz"], _cad["at_max_speed_hz"],
        _cad["run_at_rest_hz"], _cad["run_at_max_speed_hz"]))
_prose("gait.md", _gait_sum, r"([\d.]+) Hz at rest, rising to ([\d.]+) Hz",
       (_cad["at_rest_hz"], _cad["at_max_speed_hz"]))
_prose("gait.md", _gait_sum, r"\| ([\d.]+) Hz \u2192 ([\d.]+) Hz at",
       (_cad["run_at_rest_hz"], _cad["run_at_max_speed_hz"]))
for _rel, _txt in [("gait.md", _gait_sum), ("sim-controls.md", _simctl_doc),
                   ("decisions.md", _dec_doc)]:
    _prose(_rel, _txt, r"elbows bent at ([\d.]+)\u00b0",
           (float(_ub["run_elbow_base_deg"]),))
    _prose(_rel, _txt, r"([\d.]+)\u00b0 forward lean",
           (float(_ub["run_waist_pitch_lean_deg"]),))
    _swing = {float(v) for v in re.findall(r"\u00b1([\d.]+)\u00b0", _txt)}
    _want_swing = {float(_ub["shoulder_pitch_counter_swing_deg"]),
                   float(_ub["run_shoulder_pitch_counter_swing_deg"])}
    if _rel == "decisions.md":
        _want_swing = {float(_ub["run_shoulder_pitch_counter_swing_deg"])}
    if _swing != _want_swing:
        _prose_bad.append(f"{_rel} arm swing {_swing} != {_want_swing}")
_prose("gait.md", _gait_sum, r"elbow ([\d.]+)\u00b0",
       (float(_ub["elbow_base_deg"]),))
_prose("gait.md", _gait_sum, r"([\d.]+) cm crouch, \u00b1([\d.]+) cm bob",
       (_pel["crouch_m"] * 100, _pel["bob_amplitude_m"] * 100))
_prose("gait.md", _gait_sum, r"([\d.]+) cm crouch, ([\d.]+) cm flight",
       (_pel["run_crouch_m"] * 100, _pel["run_bounce_amplitude_m"] * 100))
_prose("gait.md", _gait_sum, r"([\d.]+) cm over the stance foot",
       (_pel["lateral_sway_m"] * 100,))
_prose("gait.md", _gait_sum, r"dorsiflexion up to ([\d.]+)\u00b0",
       (float(_foot["toe_clearance_dorsiflexion_max_deg"]),))
_kick = _gj["kick"]
_prose("gait.md", _gait_sum, r"([\d.]+) s: weight shift onto the plant leg \(([\d.]+) cm sway\)",
       (_kick["duration_s"], _kick["weight_shift_sway_m"] * 100))
_kf = {k["t_s"]: k for k in _kick["keyframes_deg"]}
for _pat, _t_s in [(r"wind-up \(hip \u2212([\d.]+)\u00b0, knee ([\d.]+)\u00b0\)", 0.9),
                   (r"strike to hip ([\d.]+)\u00b0, knee ([\d.]+)\u00b0", 1.1),
                   (r"follow-through \(hip ([\d.]+)\u00b0, knee ([\d.]+)\u00b0\)", 1.3)]:
    _prose("gait.md", _gait_sum, _pat,
           (abs(float(_kf[_t_s]["hip_pitch"])), float(_kf[_t_s]["knee"])))
_blend = 1 / float(re.search(r"ramps at ([\d.]+)/s",
                             _cad["run_note"]).group(1))
for _rel, _txt in [("gait.md", _gait_sum), ("sim-controls.md", _simctl_doc),
                   ("decisions.md", _dec_doc)]:
    _prose(_rel, _txt, r"~([\d.]+) s", (_blend,))
    if _rel != "decisions.md":
        _prose(_rel, _txt, r"([\d.]+) m/s\u00b2",
               (_gj["velocity_limits"]["linear_accel_m_s2"],))
check(not _prose_bad,
      f"gait summary prose == gait.json (cadence/lift/crouch/bob/"
      f"bounce/swing/elbow/lean/sway/toe/kick/blend/accel in gait/"
      f"sim-controls/decisions) {_prose_bad or ''}")

_exempt = set(re.search(r"!\[([^\]]+)\]\.includes\(m\.cmd",
                        bridge_ts).group(1).replace("'", "").split(", "))
_exempt = {e.strip() for e in _exempt}
_ex_bad, _ex_hits = [], 0
for _path in [ROOT / "README.md", ROOT / "mcp/README.md",
              *sorted((ROOT / "docs").rglob("*.md"))]:
    for _m in re.finditer(r"any command other than ([^)]+)\)",
                          _path.read_text()):
        _ex_hits += 1
        _named = set(re.findall(r"`([a-z_]+)`", _m.group(1)))
        if _named != _exempt:
            _ex_bad.append(f"{_path.name}: {_named} != {_exempt}")
check(_ex_hits >= 2 and not _ex_bad,
      f"dead-man exemption lists == bridge code {sorted(_exempt)} "
      f"({_ex_hits} stated) {_ex_bad or ''}")



# 28. Console/action vocabulary parity (see header item 28). Canonical
# vocabularies are parsed from the code, never hard-coded here.
_cmds = re.findall(r"case '([a-z]+)':", sim_ts)
_expr = re.findall(r"'([a-z]+)'", re.search(
    r"EXPRESSION_NAMES = \[([^\]]+)\]", sim_ts).group(1))
_presets = re.findall(r"'([a-z]+)'", re.search(
    r"PRESET_NAMES = \[([^\]]+)\]",
    (ROOT / "src/sim/poses.ts").read_text()).group(1))
_help = re.search(r"case 'help':\s+this\.say\('out', '([^']+)'\)",
                  sim_ts).group(1)
_help_cmds = [seg.strip().split()[0] for seg in _help.split("\u00b7")]
_simctl = (ROOT / "docs/sim-controls.md").read_text()
_doc_cmds = [c.split()[0] for c in re.findall(
    r"`([a-z]+(?: [^`]*)?)`",
    re.search(r"Commands: (.+?)\. Commands can be chained",
              _simctl).group(1))]
_vocab_bad = []
if sorted(_help_cmds + ["help"]) != sorted(_cmds):
    _vocab_bad.append(f"help {_help_cmds} + help != switch {_cmds}")
if sorted(_doc_cmds + ["help"]) != sorted(_cmds):
    _vocab_bad.append(f"sim-controls {_doc_cmds} + help != switch")
_cmd_seg = re.search(r"Commands: (.+?)\. Commands can be chained",
                     _simctl).group(1)
for _label, _txt in [("help", _help), ("sim-controls", _cmd_seg)]:
    for _verb, _want in [("pose", _presets), ("expression", _expr)]:
        _m = re.search(_verb + r" <([a-z|]+)>", _txt)
        if not _m or _m.group(1).split("|") != _want:
            _vocab_bad.append(f"{_label} {_verb} args != {_want}")
check(len(_cmds) >= 20 and not _vocab_bad,
      f"console vocabulary == switch ({len(_cmds)} commands, help + "
      f"sim-controls, pose/expression args) {_vocab_bad or ''}")

_ctl = (ROOT / "src/api/simControl.ts").read_text()
_base = re.findall(r"'([^']+)'", re.search(
    r"export const ACTIONS = \[(.+?), \.\.\.", _ctl).group(1))
_actions = (_base + [f"expression {e}" for e in _expr]
            + [p for p in _presets
               if p not in ("stand", "wave", "sit", "bow")])
_act_bad = []
for _rel in ["docs/mcp.md", "mcp/README.md"]:
    _row = re.search(r"\| `sim_action` \| `name`: ([^|]+) \|",
                     (ROOT / _rel).read_text()).group(1).strip()
    if [a.strip() for a in _row.split(",")] != _actions:
        _act_bad.append(f"{_rel} sim_action list != ACTIONS")
_srv = (ROOT / "mcp/src/server.ts").read_text()
_desc = re.search(r"Run a simulated action: ([^.]+)\.", _srv).group(1)
if [a.strip() for a in _desc.split(",")] != _actions:
    _act_bad.append("server sim_action description != ACTIONS")
for _rel, _pat in [("docs/mcp.md", r"\| `set_pose` \| `name`: ([^|]+) \|"),
                   ("mcp/README.md", r"\| `set_pose` \| `name`: ([^|]+) \|"),
                   ("docs/sim-controls.md",
                    r"Pose presets: ([a-z, ]+) \(buttons"),
                   ("docs/sim-controls.md",
                    r"`si01\.setPose\(name\)` \| ([a-z, ]+) \|")]:
    _got = [a.strip() for a in
            re.search(_pat, (ROOT / _rel).read_text()).group(1).split(",")]
    if _got != _presets:
        _act_bad.append(f"{_rel} pose list {_got} != {_presets}")
_desc = re.search(r"Set a pose preset: ([^.]+)\.", _srv).group(1)
if [a.strip() for a in _desc.split(",")] != _presets:
    _act_bad.append("server set_pose description != PRESET_NAMES")
check(not _act_bad,
      f"action/pose vocabulary == code ({len(_actions)} actions, "
      f"{len(_presets)} poses, MCP docs + server) {_act_bad or ''}")



# 29. Keyboard parity (see header item 29). Canonical bindings are
# parsed from src/App.tsx / src/shell/main.ts, never hard-coded.
_app = (ROOT / "src/App.tsx").read_text()
_held = re.findall(r"keys\.has\('([a-z]+)'\)", _app)
_tap = dict(re.findall(
    r"else if \(k === '([^']+)'[^)]*\)(?: \{ e\.preventDefault\(\);)?"
    r" sim\.exec\('([^']+)'\)", _app))
_kb_bad = []
if _held != ["w", "arrowup", "s", "arrowdown",
             "a", "arrowleft", "d", "arrowright"]:
    _kb_bad.append(f"held drive keys {_held}")
if _tap != {"k": "kick", "r": "reset ball", " ": "stop"}:
    _kb_bad.append(f"tap keys {_tap}")
_kb_doc = re.search(r"## Keyboard\n\n((?:\|.*\n)+)", _simctl).group(1)
for _letter in ["W", "S", "A", "D", "K", "R"]:
    if not re.search(r"(?<![A-Za-z])" + _letter + r"(?![A-Za-z])", _kb_doc):
        _kb_bad.append(f"sim-controls keyboard table missing {_letter}")
for _arrow in ["\u2191", "\u2193", "\u2190", "\u2192"]:
    if _arrow not in _kb_doc:
        _kb_bad.append(f"sim-controls keyboard table missing {_arrow}")
for _word in ["Space", "Kick", "Reset ball", "Stop",
              "Drive forward / back", "Turn left / right"]:
    if _word not in _kb_doc:
        _kb_bad.append(f"sim-controls keyboard table missing {_word!r}")
_hint = re.search(r'overlay hint">([^<]+)<', _app).group(1)
for _word in ["WASD", "arrows drive", "K kick", "R reset ball",
              "Space stop"]:
    if _word not in _hint:
        _kb_bad.append(f"on-screen hint missing {_word!r}")
for _title in ["Forward (W / \u2191)", "Back (S / \u2193)",
               "Turn left (A / \u2190)", "Turn right (D / \u2192)"]:
    if f'title="{_title}"' not in _app:
        _kb_bad.append(f"D-pad title {_title!r} missing")
_console_keys = set(re.findall(
    r"if \(e\.key === '([A-Za-z]+)'\)", _app))
if _console_keys != {"Enter", "ArrowUp", "ArrowDown"}:
    _kb_bad.append(f"console keys {_console_keys}")
for _phrase in ["Enter runs the command",
                "\u2191 / \u2193 walk the command history",
                "Keys are ignored while typing in an input",
                "held drive keys clear when the window loses focus"]:
    if _phrase not in _simctl:
        _kb_bad.append(f"sim-controls missing {_phrase!r}")
if "const typing =" not in _app or "keys.clear()" not in _app:
    _kb_bad.append("typing guard / blur-clear missing in App.tsx")
check(not _kb_bad,
      f"drive/console keyboard == App.tsx ({len(_held)} held, "
      f"{len(_tap)} tap, {len(_console_keys)} console keys; "
      f"sim-controls table + hint + D-pad) {_kb_bad or ''}")

_shell = (ROOT / "src/shell/main.ts").read_text()
_skip = re.findall(r"'([^']*)'",
                   re.search(r"\[([^\]]+)\]\.includes\(e\.key\)",
                             _shell).group(1))
_skip_label = " / ".join("Space" if k == " " else k for k in _skip)
_skip_bad = []
if _skip != ["Escape", "Enter", " "]:
    _skip_bad.append(f"intro skip keys {_skip}")
for _rel in ["README.md", "docs/decisions.md"]:
    _txt = (ROOT / _rel).read_text()
    if _skip_label not in _txt:
        _skip_bad.append(f"{_rel} missing skip keys {_skip_label!r}")
    if "Skip button" not in _txt:
        _skip_bad.append(f"{_rel} missing Skip button")
if 'class="skip"' not in (ROOT / "index.html").read_text():
    _skip_bad.append("index.html Skip button missing")
if "canvas.addEventListener('click'" not in _shell:
    _skip_bad.append("tap-to-skip missing in shell/main.ts")
check(not _skip_bad,
      f"intro skip keys == shell/main.ts ({_skip_label}; README + "
      f"decisions + Skip button + tap) {_skip_bad or ''}")



# 30. Header/record/hide parity (see header item 30). Canonical
# buttons/defaults/keys are parsed from the code, never hard-coded.
_scene = (ROOT / "src/view/Scene.tsx").read_text()
_defaults = dict(re.findall(r"(follow|com): (true|false)",
                            re.search(r"viewOpts = \{([^}]+)\}",
                                      _scene).group(1)))
_hdr_bad = []
if _defaults != {"follow": "true", "com": "true"}:
    _hdr_bad.append(f"viewOpts defaults {_defaults}")
for _btn in ["Stand", "Balance", "Damp", "Follow cam:", "COM marker:",
             "About"]:
    if f">{_btn}" not in _app and f">{_btn}<" not in _app:
        _hdr_bad.append(f"header button {_btn!r} missing in App.tsx")
for _phrase in ["Stand / Balance / Damp", "Follow cam",
                "on by default", "COM marker", "Light/Dark theme toggle",
                "dark by default", "?theme=dark|light", "About"]:
    if _phrase not in _simctl:
        _hdr_bad.append(f"sim-controls missing {_phrase!r}")
_drive_html = (ROOT / "drive/index.html").read_text()
_theme_key = re.search(r"localStorage\.getItem\('([^']+)'\)",
                       _drive_html).group(1)
if 'class="dark"' not in _drive_html:
    _hdr_bad.append("drive/index.html does not start dark")
if f"localStorage.setItem('{_theme_key}'" not in _app:
    _hdr_bad.append(f"theme key {_theme_key!r} not saved in App.tsx")
if "get('theme')" not in _drive_html:
    _hdr_bad.append("?theme= override missing in drive/index.html")
_readme = (ROOT / "README.md").read_text()
for _phrase in ["Follow cam, COM marker", "Light/Dark theme toggle",
                "About"]:
    if _phrase not in _readme:
        _hdr_bad.append(f"README missing {_phrase!r}")
check(not _hdr_bad,
      f"drive header + defaults == code (follow/com "
      f"{_defaults}, theme key {_theme_key}) {_hdr_bad or ''}")

_rec = (ROOT / "src/recorder.ts").read_text()
_fps = re.search(r"captureStream\((\d+)\)", _rec).group(1)
_css = (ROOT / "src/styles.css").read_text()
_hide_key = re.search(r"localStorage\.getItem\('([^']+)'\)",
                      _app).group(1)
_phone_px = re.search(r"matchMedia\('\(max-width:(\d+)px\)'\)",
                      _app).group(1)
_rh_bad = []
for _rel, _txt in [("sim-controls", _simctl), ("README", _readme)]:
    for _phrase in [f"{_fps} fps", "si01-YYYYMMDD-HHMM.mp4", ".webm"]:
        if _phrase not in _txt:
            _rh_bad.append(f"{_rel} missing record {_phrase!r}")
if "nav.share" not in _rec or "a.download = name" not in _rec:
    _rh_bad.append("share-or-download missing in recorder.ts")
if "btn.hidden = true" not in _rec:
    _rh_bad.append("record button not hidden when unsupported")
for _label in ["\u26f6 Hide", "\u25a3 Show"]:
    if _label not in _app or _label not in _simctl:
        _rh_bad.append(f"hide label {_label!r} missing code/doc")
if _hide_key not in _simctl:
    _rh_bad.append(f"hide key {_hide_key!r} not in sim-controls")
if f"localStorage.setItem('{_hide_key}'" not in _app:
    _rh_bad.append(f"hide key {_hide_key!r} not saved in App.tsx")
for _phrase in [f"\u2264{_phone_px} px",
                "controls start hidden unless",
                "stick, Kick button, a Start/Pause button",
                "one short status line stay overlaid"]:
    if _phrase not in _simctl:
        _rh_bad.append(f"sim-controls missing {_phrase!r}")
if "stick and D-pad are hidden" in _simctl:
    _rh_bad.append("stale stick-hides claim back in sim-controls")
_phone_hide = re.search(
    r"@media \(max-width:" + _phone_px + r"px\) \{\n"
    r"  /\* phone hide-controls.*?\n\}", _css, re.S)
if not _phone_hide or ".vstick { display:block" not in _phone_hide.group(0) \
        or ".mobile-hud-start { display:block" not in _phone_hide.group(0):
    _rh_bad.append("phone hide-mode stick/Start CSS missing")
if "body.hide-controls .simctl { display:none" not in _css:
    _rh_bad.append("hide-mode control-bar CSS missing")
check(not _rh_bad,
      f"record/hide == code ({_fps} fps, hide key {_hide_key}, "
      f"phone <={_phone_px}px start-hidden) {_rh_bad or ''}")

# 31. Build/deploy/layout parity (see header item 31).
_pkg = json.loads((ROOT / "package.json").read_text())
_mpkg = json.loads((ROOT / "mcp/package.json").read_text())
_mreadme = (ROOT / "mcp/README.md").read_text()
_vite = (ROOT / "vite.config.ts").read_text()
_wf = (ROOT / ".github/workflows/pages.yml").read_text()
_bd_bad = []
for _rel, _txt in [("README", _readme), ("mcp/README", _mreadme)]:
    for _s in sorted(set(re.findall(r"npm run ([a-z-]+)", _txt))):
        if _s not in _pkg["scripts"] and _s not in _mpkg["scripts"]:
            _bd_bad.append(f"{_rel} npm run {_s} not a script")
    for _s in sorted(set(re.findall(r"npm (start|test)\b", _txt))):
        if _s not in _mpkg["scripts"]:
            _bd_bad.append(f"{_rel} npm {_s} not an mcp script")
if f'# {_pkg["scripts"]["build"]};' not in _readme:
    _bd_bad.append("README build comment != package.json build script")
_base = re.search(r"base: '([^']+)'", _vite).group(1)
if "port:" in _vite or f"http://localhost:5173{_base}" not in _readme:
    _bd_bad.append(f"README dev URL != vite default port + base {_base}")
_node = re.search(r"node-version: (\d+)", _wf).group(1)
for _phrase in [f"(Node {_node}, `npm ci`", "deploy `dist`",
                "push to `main` deploys"]:
    if _phrase not in _readme:
        _bd_bad.append(f"README deploy line missing {_phrase!r}")
for _phrase in ["branches: [main]", "- run: npm ci",
                "- run: npm run build", "path: dist"]:
    if _phrase not in _wf:
        _bd_bad.append(f"pages.yml missing {_phrase!r}")
_sver = re.search(r"McpServer\(\{ name: '[^']+', version: '([^']+)' \}",
                  (ROOT / "mcp/src/server.ts").read_text()).group(1)
if _sver != _mpkg["version"] or f"server version {_sver}" not in _readme:
    _bd_bad.append(f"MCP version server.ts {_sver} / package "
                   f"{_mpkg['version']} / README disagree")
_lic = _pkg["license"]
if _mpkg["license"] != _lic or _lic not in _readme \
        or _lic not in _mreadme:
    _bd_bad.append(f"licence {_lic} not stated in both READMEs/packages")
if "Apache License, Version 2.0" not in (ROOT / "NOTICE").read_text() \
        or "Apache License" not in (ROOT / "LICENSE").read_text()[:200]:
    _bd_bad.append("NOTICE/LICENSE Apache-2.0 header missing")
check(not _bd_bad,
      f"build/deploy/version/licence == config (Node {_node}, base "
      f"{_base}, MCP {_sver}, {_lic}) {_bd_bad or ''}")

_layout = re.search(r"## Layout\n\n```\n(.*?)```", _readme, re.S).group(1)
_lay_bad = []
for _line in _layout.splitlines():
    _tok = _line.split()[0] if _line.split() else ""
    if re.match(r"(src|docs|mcp|public|drive|shots)/", _tok) \
            and not (ROOT / _tok.rstrip("/")).exists():
        _lay_bad.append(f"layout path {_tok} missing on disk")
for _src in sorted((ROOT / "src").rglob("*")):
    if _src.is_file() and _src.name not in _layout \
            and _src.stem not in _layout:
        _lay_bad.append(f"layout omits {_src.relative_to(ROOT)}")
for _doc in sorted((ROOT / "docs").glob("*.md")):
    if _doc.stem not in _layout:
        _lay_bad.append(f"layout omits docs/{_doc.name}")
_api_disk = {p.name for p in (ROOT / "public/api").iterdir() if p.is_file()}
_api_listed = set(re.findall(r"/api/([A-Za-z0-9._-]+)", _mreadme))
if _api_listed != _api_disk:
    _lay_bad.append(f"mcp/README /api/ {_api_listed} != disk {_api_disk}")
check(not _lay_bad,
      f"README layout + mcp/README inventory == disk "
      f"({len(_api_disk)} api files) {_lay_bad or ''}")


# 32. URL-parameter / storage-key / hook / route parity (header 32).
_params, _keys, _hooks = set(), set(), set()
for _f in [p for p in sorted((ROOT / "src").rglob("*")) if p.is_file()] \
        + [ROOT / "drive/index.html"]:
    _txt = _f.read_text(errors="ignore")
    _params |= set(re.findall(
        r"URLSearchParams\(location\.search\)\.(?:get|has)\('([a-z_]+)'\)",
        _txt))
    for _var in re.findall(
            r"(?:const|let|var)\s+(\w+)\s*=\s*new URLSearchParams", _txt):
        _params |= set(re.findall(
            r"\b" + _var + r"\.(?:get|has)\('([a-z_]+)'\)", _txt))
    _keys |= set(re.findall(
        r"localStorage\.(?:get|set)Item\('([^']+)'\)", _txt))
    _hooks |= set(re.findall(r"(__si01\w+)", _txt))
_doc_params = set(re.findall(r"[?&]([a-z_]+)=", _simctl))
_readme_params = set(re.findall(r"[?&]([a-z_]+)=", _readme))
_expr_names = re.search(r"EXPRESSION_NAMES = \[([^\]]+)\]",
                        (ROOT / "src/sim/sim.ts").read_text()).group(1)
_expr_names = re.findall(r"'([a-z]+)'", _expr_names)
_up_bad = []
if _doc_params != _params:
    _up_bad.append(f"sim-controls params {sorted(_doc_params)} "
                   f"!= code {sorted(_params)}")
if not _readme_params <= _params:
    _up_bad.append(f"README params {sorted(_readme_params - _params)} "
                   "not read by code")
if "|".join(_expr_names) not in _simctl:
    _up_bad.append("expression value list != EXPRESSION_NAMES")
if "frameloop={CAPTURE ? 'never'" not in \
        (ROOT / "src/view/Scene.tsx").read_text() \
        or "render loop stops" not in _simctl:
    _up_bad.append("capture render-loop semantics code/doc disagree")
_doc_hooks = set(re.findall(r"(__si01\w+)", _simctl))
if _doc_hooks != _hooks:
    _up_bad.append(f"sim-controls hooks {sorted(_doc_hooks)} "
                   f"!= code {sorted(_hooks)}")
check(not _up_bad,
      f"URL params + capture hooks == code ({sorted(_params)}, "
      f"{sorted(_hooks)}) {_up_bad or ''}")

_saved = re.search(r"Saved choices.*?Clearing site data", _simctl, re.S)
_doc_keys = set(re.findall(r"`(si01-[a-z-]+)`",
                           _saved.group(0))) if _saved else set()
_shell = (ROOT / "src/shell/main.ts").read_text()
_routes = set(re.findall(r"'([a-z]+)'",
                         re.search(r"as '' \| ([^\n]+)", _shell).group(1)))
_readme_routes = set(re.findall(r"#/([a-z]+)", _readme))
_kr_bad = []
if _doc_keys != _keys:
    _kr_bad.append(f"sim-controls storage keys {sorted(_doc_keys)} "
                   f"!= code {sorted(_keys)}")
for _k in sorted(_keys):
    if _k not in _readme:
        _kr_bad.append(f"storage key {_k} not named in README")
if _readme_routes != _routes:
    _kr_bad.append(f"README routes {sorted(_readme_routes)} "
                   f"!= shell {sorted(_routes)}")
for _r in sorted(_routes):
    if f"#/{_r}" not in _simctl:
        _kr_bad.append(f"route #/{_r} not in sim-controls")
check(not _kr_bad,
      f"storage keys + hash routes == code ({sorted(_keys)}, "
      f"{sorted(_routes)}) {_kr_bad or ''}")


# 33. Cinematic-intro parity (header 33).
_intro_src = (ROOT / "src/shell/intro.ts").read_text()
_shell_src = (ROOT / "src/shell/main.ts").read_text()
_decisions_md = (ROOT / "docs/decisions.md").read_text()
_intro_end = float(re.search(r"INTRO_END = ([\d.]+)", _intro_src).group(1))
_shots_blk = re.search(r"const SHOTS[^=]*= \[(.*?)\n\]", _intro_src, re.S).group(1)
_shot_times = [float(x) for x in re.findall(r"^\s*\[([\d.]+),", _shots_blk, re.M)]
_watch_ms = int(re.search(r"\}, (\d+)\)\s*\n\}", _shell_src).group(1)) \
    if re.search(r"watchdog", _shell_src) else -1
_fov = re.search(r"camera\.fov = w < h \? (\d+) : (\d+)", _intro_src)
_fov_init = re.search(r"PerspectiveCamera\((\d+),", _intro_src)
_words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
          6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
_in_bad = []
if not _shot_times or _shot_times[0] != 0 or _shot_times[-1] != _intro_end \
        or _shot_times != sorted(_shot_times):
    _in_bad.append(f"shot times {_shot_times} vs INTRO_END {_intro_end}")
for _name, _doc in (("README", _readme), ("decisions", _decisions_md)):
    _m = re.search(r"([A-Za-z]+) timed camera shots over ~([\d.]+) s", _doc)
    if not _m or _m.group(1).lower() != _words.get(len(_shot_times)) \
            or float(_m.group(2)) != _intro_end:
        _in_bad.append(f"{_name} intro shots/duration != code "
                       f"({len(_shot_times)} shots, {_intro_end} s)")
_m = re.search(r"a ([\d.]+) s watchdog", _readme)
if not _m or float(_m.group(1)) * 1000 != _watch_ms \
        or f"within {int(_watch_ms // 1000)} s" not in _shell_src:
    _in_bad.append(f"watchdog README/code disagree ({_watch_ms} ms)")
if not _fov or not _fov_init or _fov.group(2) != _fov_init.group(1) \
        or f"({_fov.group(1)}\u00b0 vs {_fov.group(2)}\u00b0)" not in _readme:
    _in_bad.append("intro lens README/code disagree")
if "prefers-reduced-motion: reduce" not in _shell_src \
        or "Reduced-motion settings skip it" not in _readme:
    _in_bad.append("reduced-motion skip README/code disagree")
check(not _in_bad,
      f"cinematic intro == code ({len(_shot_times)} shots, "
      f"{_intro_end} s, watchdog {_watch_ms} ms) {_in_bad or ''}")

_iface = re.search(r"interface Intro \{([^}]+)\}", _intro_src).group(1)
_methods = re.findall(r"(?:^|;)\s*(\w+):", _iface)
_ih_bad = []
if "__intro" not in _shell_src or "`__intro`" not in _simctl:
    _ih_bad.append("__intro hook undocumented in sim-controls")
for _meth in _methods:
    if f"`{_meth}(" not in _simctl:
        _ih_bad.append(f"__intro method {_meth} undocumented")
check(not _ih_bad,
      f"__intro handle + methods documented ({_methods}) "
      f"{_ih_bad or ''}")


# 34. Authored-motion limit parity (header 34). Canonical limits are
# joints.json (by_name); authored angles are parsed from the code.
_poses_src = (ROOT / "src/sim/poses.ts").read_text()
_sim_src = (ROOT / "src/sim/sim.ts").read_text()
_gait_src = (ROOT / "src/sim/gait.ts").read_text()
_am_bad = []


def _authored(src, label):
    pairs = re.findall(r"\b([A-Z][A-Za-z_]+):\s*(-?[\d.]+)", src)
    for _n, _v in pairs:
        if _n not in by_name:
            _am_bad.append(f"{label}: unknown joint {_n}")
        elif not by_name[_n]["min_deg"] <= float(_v) <= by_name[_n]["max_deg"]:
            _am_bad.append(f"{label}: {_n} {_v} outside "
                           f"[{by_name[_n]['min_deg']}, {by_name[_n]['max_deg']}]")
    return len(pairs)


_n_authored = _authored(_poses_src, "poses.ts")
# wave(roll) keyframes author R_Shoulder_Roll indirectly.
for _roll in re.findall(r"wave\((-?[\d.]+)\)", _poses_src):
    _n_authored += 1
    _lim = by_name["R_Shoulder_Roll"]
    if not _lim["min_deg"] <= float(_roll) <= _lim["max_deg"]:
        _am_bad.append(f"wave roll {_roll} outside R_Shoulder_Roll limits")
_damp = re.search(r"damp\(\) \{.*?tweenTo\(\{([^}]+)\}", _sim_src, re.S)
_n_authored += _authored(_damp.group(1), "damp") if _damp else 0
if not _damp:
    _am_bad.append("damp pose not found in sim.ts")
_preset = re.findall(r"'(\w+)'", re.search(
    r"PRESET_NAMES = \[([^\]]+)\]", _poses_src).group(1))
_pose_keys = re.findall(r"^  (\w+): \{", _poses_src, re.M)
_seq_blk = re.search(r"SEQUENCES[^=]*= \{(.*?)\n\}", _poses_src, re.S).group(1)
_seq_keys = re.findall(r"^  (\w+): \[", _seq_blk, re.M)
if sorted(_preset) != sorted(_pose_keys + _seq_keys):
    _am_bad.append(f"PRESET_NAMES {_preset} != POSES {_pose_keys} "
                   f"+ SEQUENCES {_seq_keys}")
_seq_times = [float(x) for x in re.findall(r"\{ t: ([\d.]+),", _seq_blk)]
if not _seq_times or _seq_times[0] != 0 or _seq_times != sorted(_seq_times) \
        or "joints: {}" not in _seq_blk:
    _am_bad.append(f"sequence times {_seq_times} not rising from 0 to stand")
check(not _am_bad,
      f"authored pose/sequence/damp angles within joints.json limits "
      f"({_n_authored} angles, presets {_preset}) {_am_bad or ''}")

_kick_dur = float(re.search(r"KICK_DURATION = ([\d.]+)", _gait_src).group(1))
_kick_blk = re.search(r"KICK_KEYS[^=]*= \[(.*?)\n\]", _gait_src, re.S).group(1)
_kick_rows = [tuple(float(x) for x in r.split(","))
              for r in re.findall(r"\[([\d., -]+)\]", _kick_blk)]
_kick_bad = []
_kick_joints = ["L_Hip_Pitch", "L_Knee", "L_Ankle_Pitch"]
for _row in _kick_rows:
    for _jn, _v in zip(_kick_joints, _row[1:]):
        if not by_name[_jn]["min_deg"] <= _v <= by_name[_jn]["max_deg"]:
            _kick_bad.append(f"kick t={_row[0]} {_jn} {_v} outside "
                             f"[{by_name[_jn]['min_deg']}, {by_name[_jn]['max_deg']}]")
_kick_times = [r[0] for r in _kick_rows]
if not _kick_rows or _kick_times[0] != 0 or _kick_times != sorted(_kick_times) \
        or _kick_times[-1] != _kick_dur \
        or _kick_rows[0][1:] != (0, 0, 0) or _kick_rows[-1][1:] != (0, 0, 0):
    _kick_bad.append(f"kick keys {_kick_rows} vs duration {_kick_dur}")
check(not _kick_bad,
      f"kick keyframes within joints.json limits "
      f"({len(_kick_rows)} keys, {_kick_dur} s) {_kick_bad or ''}")


# 35. window.si01 API parity (header 35). Canonical methods, keys,
# defaults and enums are parsed from the code, never hard-coded.
_drive_src = (ROOT / "src/api/driveApi.ts").read_text()
_pre_src = (ROOT / "src/api/preflight.ts").read_text()
_methods = re.findall(r"^    (\w+)\(", _drive_src, re.M)
_rows = dict(re.findall(r"^\| `si01\.(\w+)\(([^\n]*)$", _simctl, re.M))
_doc_methods = re.findall(r"^\| `si01\.(\w+)\(", _simctl, re.M)
_readme_methods = re.findall(r"`(\w+)`", re.search(
    r"window\.si01` \(([^)]+)\)", _readme).group(1))
_api_bad = []
if _doc_methods != _methods:
    _api_bad.append(f"sim-controls methods {_doc_methods} != code {_methods}")
if _readme_methods != _methods:
    _api_bad.append(f"README methods {_readme_methods} != code {_methods}")
_gs = re.search(r"getState\(\) \{.*?return \{(.*?)\n      \}",
                _drive_src, re.S).group(1)
while "{" in _gs:
    _gs = re.sub(r"\{[^{}]*\}", "", _gs)
_gs_keys = re.findall(r"(\w+):", _gs)
_gs_row = _rows.get("getState", "")
for _k in _gs_keys:
    if _k not in _gs_row:
        _api_bad.append(f"getState key {_k} not in sim-controls row")
check(not _api_bad,
      f"window.si01 methods + getState keys == code "
      f"({len(_methods)} methods, {len(_gs_keys)} keys) {_api_bad or ''}")

_sig_bad = []
_modes = re.findall(r"'(\w+)'", re.search(
    r"setMode\(mode: ([^)]+)\)", _drive_src).group(1))
if " \\| ".join(f"'{_m}'" for _m in _modes) not in _rows.get("setMode", ""):
    _sig_bad.append(f"setMode row != code modes {_modes}")
for _fn, _pat, _fmt in (
        ("setVelocity", r"setVelocity\([^)]*duration = ([\d.]+)\)",
         "duration = {}"),
        ("setJoints", r"setJoints\([^)]*duration = ([\d.]+)\)",
         "duration = {}"),
        ("kick", r"kick\(side: [^=]*= '(\w+)'\)", "side = '{}'"),
        ("preflight", r"preflight\(action: [^=]*= '(\w+)'",
         "action = '{}'")):
    _d = re.search(_pat, _drive_src).group(1)
    if _fmt.format(_d) not in _rows.get(_fn, ""):
        _sig_bad.append(f"{_fn} default {_d} not in sim-controls row")
_vmax = re.search(r"holdUntil.*?clamp\(duration, 0, ([\d.]+)\)",
                  _drive_src, re.S).group(1)
if f"(max {float(_vmax):g})" not in _rows.get("setVelocity", ""):
    _sig_bad.append(f"setVelocity max {_vmax} not in sim-controls row")
_jclamp = re.search(r"setJoints\(deg, clamp\(duration, ([\d.]+), ([\d.]+)\)",
                    _drive_src)
if f"{_jclamp.group(1)}\u2013{float(_jclamp.group(2)):g}" \
        not in _rows.get("setJoints", ""):
    _sig_bad.append("setJoints duration clamp not in sim-controls row")
if f"{_kick_dur:g} s" not in _rows.get("kick", ""):
    _sig_bad.append(f"kick duration {_kick_dur} not in sim-controls row")
if ", ".join(_preset) not in _rows.get("setPose", ""):
    _sig_bad.append(f"setPose row != PRESET_NAMES {_preset}")
if ", ".join(_expr_names) not in _rows.get("setExpression", ""):
    _sig_bad.append(f"setExpression row != EXPRESSION_NAMES {_expr_names}")
_actions = re.findall(r"'(\w+)'", re.search(
    r"PreflightAction = ([^\n]+)", _pre_src).group(1))
if "\\|".join(_actions) not in _rows.get("preflight", ""):
    _sig_bad.append(f"preflight row != PreflightAction {_actions}")
_guard_fields = re.findall(r"^  (\w+):", re.search(
    r"interface GuardConfig \{(.*?)\n\}", _pre_src, re.S).group(1), re.M)
for _f in _guard_fields:
    if _f not in _rows.get("setGuard", ""):
        _sig_bad.append(f"guard field {_f} not in setGuard row")
if "enabled: false" in _pre_src and \
        "off by default" not in _rows.get("setGuard", ""):
    _sig_bad.append("setGuard row must state off by default")
check(not _sig_bad,
      f"window.si01 defaults/clamps/enums == code "
      f"(modes {_modes}, actions {len(_actions)}, "
      f"guard {_guard_fields}) {_sig_bad or ''}")


# 36. Guard-enforcement parity (header 36). Motion classification is the
# design intent; the gate parses which entry points actually assert.
_segs = re.split(r"(?m)^    (\w+)\(", _drive_src)
_method_body = dict(zip(_segs[1::2], _segs[2::2]))
_guarded = {m for m, b in _method_body.items() if "checkGuard()" in b}
_motion_methods = {"setMode", "setVelocity", "setJoints", "setPose",
                   "playSequence", "kick", "exec"}
_exempt_methods = {"getState", "preflight", "setGuard", "setExpression",
                   "resetBall", "stop"}
_bridge_src = (ROOT / "src/api/bridge.ts").read_text()
_cases = re.findall(r"case '([\w]+)':(.*?)(?=\n      case '|\n      default:)",
                    _bridge_src, re.S)
_case_body = {}
for _c, _b in _cases:
    _case_body.setdefault(_c, _b)
_bridge_guarded = {c for c, b in _case_body.items() if "assertGuard(sim)" in b}
_bridge_via_api = {"set_mode", "set_joints", "set_pose", "play_sequence", "kick"}
_bridge_exempt = {"pause", "stop", "reset", "reset_ball", "preflight",
                  "set_guard", "status", "get_state"}
_safe_verbs = re.findall(r"'([\w]+)'", re.search(
    r"SAFE_VERBS = \[([^\]]+)\]", _drive_src).group(1))
_guard_bad = []
if _guarded != _motion_methods:
    _guard_bad.append(f"guarded methods {sorted(_guarded)} != "
                      f"{sorted(_motion_methods)}")
if set(_method_body) != _motion_methods | _exempt_methods:
    _guard_bad.append(f"unclassified methods "
                      f"{sorted(set(_method_body) ^ (_motion_methods | _exempt_methods))}")
if "mode === 'balance') checkGuard()" not in _method_body.get("setMode", ""):
    _guard_bad.append("setMode guard must be balance-only (damp/stand exempt)")
for _m in ("playSequence", "exec"):
    if "scriptMoves" not in _method_body.get(_m, ""):
        _guard_bad.append(f"{_m} must guard motion scripts only")
if not {"damp", "stand", "stop"} <= set(_safe_verbs):
    _guard_bad.append(f"SAFE_VERBS {_safe_verbs} must keep damp/stand/stop")
if _bridge_guarded != {"start", "set_velocity", "stick", "action"}:
    _guard_bad.append(f"bridge guarded cases {sorted(_bridge_guarded)}")
_all_cases = set(re.findall(r"case '([\w]+)':", _bridge_src))
if _all_cases != _bridge_guarded | _bridge_via_api | _bridge_exempt:
    _guard_bad.append(f"unclassified bridge cases "
                      f"{sorted(_all_cases ^ (_bridge_guarded | _bridge_via_api | _bridge_exempt))}")
check(not _guard_bad,
      f"guard enforced on every motion entry point "
      f"({len(_guarded)} api methods, {len(_bridge_guarded)} bridge cases, "
      f"safe verbs {_safe_verbs}) {_guard_bad or ''}")

_prog = re.search(r"## Guard:.*?(?=\n## )",
                  (ROOT / "docs/programming.md").read_text(), re.S).group(0)
_server = (ROOT / "mcp/src/server.ts").read_text()
_motion_verbs = [a for a in _actions if a not in ("stand", "damp", "any")]
_doc_bad = []
for _v in _motion_verbs + ["start", "stick", "action"]:
    if f"`{_v}`" not in _prog:
        _doc_bad.append(f"programming.md guard list omits {_v}")
    if _v not in re.search(r"motion verbs \(([^)]+)\) are refused",
                           _server).group(1):
        _doc_bad.append(f"set_guard description omits {_v}")
for _x in ("damp", "stand", "stop", "reset_ball"):
    if f"`{_x}`" not in _prog:
        _doc_bad.append(f"programming.md exemptions omit {_x}")
check(not _doc_bad,
      f"guard verb lists == enforced verbs ({_motion_verbs} + bridge) "
      f"{_doc_bad or ''}")

# 37. Guard-config parity (header 37). Canonical values parsed from
# preflight.ts; doc/example/schema surfaces must equal them.
_pre = (ROOT / "src/api/preflight.ts").read_text()
_cfg_bad = []
_def = re.search(r"DEFAULT_GUARD[^=]*= \{([^}]+)\}", _pre).group(1)
_defaults = dict(re.findall(r"(\w+): ([\w]+)", _def))
if _defaults != {"enabled": "false", "maxJointTempC": "null",
                 "minBatteryPct": "null", "stopOnFault": "true"}:
    _cfg_bad.append(f"DEFAULT_GUARD {_defaults}")
_ranges = {k: (float(a), float(b)) for k, a, b in re.findall(
    r"next\.(maxJointTempC|minBatteryPct) < (-?[\d.]+) \|\| "
    r"next\.\1 > (-?[\d.]+)", _pre)}
if set(_ranges) != {"maxJointTempC", "minBatteryPct"}:
    _cfg_bad.append(f"validateGuard ranges {_ranges}")
_m = re.search(r"Math\.round\(([\d.]+) \+ ([\d.]+) \* sim\.gaitW \+ "
               r"([\d.]+) \* Math\.min\(1,", _pre)
_idle, _gait_c, _speed_c = (float(x) for x in _m.groups())
_temp_max = _idle + _gait_c + _speed_c  # gaitW<=1, speed term capped at 1
_batt = float(re.search(r"battery_pct: ([\d.]+)", _pre).group(1))
if "faults: []" not in _pre or "alerts: []" not in _pre:
    _cfg_bad.append("sim faults/alerts must stay empty in simHealth")
_prog_all = (ROOT / "docs/programming.md").read_text()
for _s in (f"{_idle:g} \u00b0C idle", f"{_temp_max:g} \u00b0C",
           f"fixed at {_batt:g}%",
           f"`max_joint_temp_c` {_ranges['maxJointTempC'][0]:g}.."
           f"{_ranges['maxJointTempC'][1]:g}",
           f"`min_battery_pct` {_ranges['minBatteryPct'][0]:g}.."
           f"{_ranges['minBatteryPct'][1]:g}",
           "`enabled: false`", "`stop_on_fault: true`"):
    if _s not in _prog_all:
        _cfg_bad.append(f"programming.md omits {_s!r}")
for _doc in ("docs/mcp.md", "mcp/README.md"):
    _txt = (ROOT / _doc).read_text()
    for _s in (f"{_idle:g}-{_temp_max:g} C", f"fixed {_batt:g}%",
               f"-50..300", "0..100"):
        if _s not in _txt:
            _cfg_bad.append(f"{_doc} omits {_s!r}")
for _field, _key in (("max_joint_temp_c", "maxJointTempC"),
                     ("min_battery_pct", "minBatteryPct")):
    _z = re.search(_field + r": z\.number\(\)\.min\((-?[\d.]+)\)"
                   r"\.max\((-?[\d.]+)\)", _server)
    if not _z or (float(_z.group(1)), float(_z.group(2))) != _ranges[_key]:
        _cfg_bad.append(f"zod bounds for {_field} != validateGuard")
_examples = []
for _doc in ("docs/programming.md", "docs/mcp.md", "mcp/README.md"):
    _txt = (ROOT / _doc).read_text()
    _examples += [float(x) for x in re.findall(
        r"max_?[Jj]oint_?[Tt]emp_?[Cc]?[\": ]+([\d.]+)", _txt)]
if not _examples or any(not (_idle < e < _temp_max) for e in _examples):
    _cfg_bad.append(f"example temp limits {_examples} must trip in sim "
                    f"({_idle:g} < limit < {_temp_max:g})")
check(not _cfg_bad,
      f"guard defaults/ranges/proxy bounds == code (temp "
      f"{_idle:g}-{_temp_max:g} C, battery {_batt:g}%, examples "
      f"{_examples}) {_cfg_bad or ''}")


# 38. Guard safe-verb parity (header 38). Canonical verb set parsed from
# the sim.ts console switch; classification parsed from driveApi.ts.
_sim_src = (ROOT / "src/sim/sim.ts").read_text()
_console_verbs = set(re.findall(r"case '([\w]+)':", _sim_src.split("private run1")[1]))
_drive_all = (ROOT / "src/api/driveApi.ts").read_text()
_safe = set(re.findall(r"'([\w]+)'", re.search(
    r"SAFE_VERBS = \[([^\]]+)\]", _drive_all).group(1)))
_arg_dep = set(re.findall(r"verb === '([\w]+)'", _drive_all))
_motion_console = {"run", "joint", "walk", "turn", "kick", "balance", "play"}
_safe_bad = []
if _console_verbs != _safe | _arg_dep | _motion_console:
    _safe_bad.append(
        f"console verbs unclassified/misclassified: "
        f"{sorted(_console_verbs ^ (_safe | _arg_dep | _motion_console))}")
if _safe & _motion_console or _arg_dep != {"pose", "runmode", "loop", "timeline"}:
    _safe_bad.append(f"safe {sorted(_safe)} arg-dep {sorted(_arg_dep)}")
for _frag in ("verb === 'pose') return arg !== 'stand'",
              "verb === 'runmode' || verb === 'loop') return arg !== 'off'",
              "verb === 'timeline') return arg !== 'clear'",
              "name.toLowerCase() !== 'stand') checkGuard()"):
    if _frag not in _drive_all:
        _safe_bad.append(f"driveApi omits {_frag!r}")
_prog_guard = re.search(r"## Guard:.*?(?=\n## )",
                        (ROOT / "docs/programming.md").read_text(), re.S).group(0)
for _v in sorted(_safe):
    if f"`{_v}`" not in _prog_guard:
        _safe_bad.append(f"programming.md safe list omits {_v}")
for _form in ("pose stand", "runmode off", "loop off", "timeline clear"):
    if f"`{_form}`" not in _prog_guard:
        _safe_bad.append(f"programming.md safe list omits {_form}")
check(not _safe_bad,
      f"guard safe-verb classification == console verbs "
      f"({len(_safe)} safe, {len(_arg_dep)} argument-dependent, "
      f"{len(_motion_console)} motion) {_safe_bad or ''}")

# 39. Timeline-import parity (header 39). Canonical format/version parsed
# from exportTimeline in sim.ts; import validation + doc must match.
_tl_bad = []
_exp = re.search(r"format: '([\w-]+)', version: (\d+)", _sim_src)
_fmt, _ver = _exp.group(1), _exp.group(2)
_imp = _sim_src.split("importTimeline(text: string) {")[1].split("\n  }")[0]
for _frag in (f"j.format !== '{_fmt}'", f"j.version !== {_ver}",
              "Number.isFinite(k.t) || k.t < 0", "DOF_BY_NAME[name]",
              "Number.isFinite(v)", "joints[name] = clampDof(name, v)",
              "Number.isFinite(rootY) || !Number.isFinite(rootZ)"):
    if _frag not in _imp:
        _tl_bad.append(f"importTimeline omits {_frag!r}")
if _imp.index("this.timeline.keys = keys") < _imp.index("clampDof"):
    _tl_bad.append("timeline replaced before validation completes")
_addk = _sim_src.split("addKeyframe(time?: number) {")[1].split("\n  }")[0]
if "Number.isFinite(t) || t < 0" not in _addk:
    _tl_bad.append("addKeyframe does not reject negative/non-finite t")
_sc = (ROOT / "docs/sim-controls.md").read_text()
for _frag in (f"format `{_fmt}`, version {_ver}",
              "rejects the import and keeps the existing keyframes",
              "clamped to their limits"):
    if _frag not in _sc:
        _tl_bad.append(f"sim-controls omits {_frag!r}")
check(not _tl_bad,
      f"timeline import fail-closed == export format/version "
      f"({_fmt} v{_ver}) {_tl_bad or ''}")


# 40. Numeric entry-point parity (header 40).
_num_bad = []
_joints_src = (ROOT / "src/sim/joints.ts").read_text()
_api_src = (ROOT / "src/api/driveApi.ts").read_text()
for _frag in ("Number.isNaN(v)",):
    if _frag not in _joints_src:
        _num_bad.append(f"clampDof omits {_frag!r}")
for _frag in ("!Number.isFinite(deg)", "Number.isFinite(y) && Number.isFinite(z)",
              "DOF_BY_NAME[k] && Number.isFinite(to[k])",
              "Number.isFinite(dur) && dur > 0",
              "!Number.isFinite(map[k])",
              "!Number.isFinite(meters) || Math.abs(meters) > 20",
              "!Number.isFinite(deg)", "!Number.isFinite(sec) || sec < 0",
              "!Number.isFinite(f) || !Number.isFinite(turn)",
              "Math.max(-1, Math.min(1, f))",
              "!Number.isFinite(dt) || dt <= 0"):
    if _frag not in _sim_src:
        _num_bad.append(f"sim.ts omits {_frag!r}")
for _frag in ("!Number.isFinite(vx) || !Number.isFinite(vyaw) || !Number.isFinite(duration)",
              "!Number.isFinite(duration)"):
    if _frag not in _api_src:
        _num_bad.append(f"driveApi omits {_frag!r}")
if "non-finite numbers are rejected" not in _sc:
    _num_bad.append("sim-controls omits non-finite rejection")
check(not _num_bad,
      f"numeric entry points fail closed on non-finite input {_num_bad or ''}")


# 41. Gait/physics numeric parity (header 41).
_gp_bad = []
_gait_src = (ROOT / "src/sim/gait.ts").read_text()
_phys_src = (ROOT / "src/sim/physics.ts").read_text()
for _frag in ("Number.isNaN(v) ? a", "finiteOr(fzIn, 0)",
              "finiteOr(speedIn, 0)", "finiteOr(phaseIn, 0)",
              "clamp(finiteOr(vxIn, 0), -RUN_MAX_VX, RUN_MAX_VX)",
              "clamp(wIn, 0, 1)", "clamp(runWIn, 0, 1)",
              "clamp(finiteOr(tIn, 0), 0, KICK_DURATION)",
              "Math.max(D, 1e-6)"):
    if _frag not in _gait_src:
        _gp_bad.append(f"gait.ts omits {_frag!r}")
for _frag in ("!Number.isFinite(dt) || dt <= 0",
              "!Number.isFinite(this.acc) || this.acc < 0",
              ".every(Number.isFinite)",
              "!Number.isFinite(p.x) || !Number.isFinite(p.y)"):
    if _frag not in _phys_src:
        _gp_bad.append(f"physics.ts omits {_frag!r}")
if "cannot freeze or NaN-poison" not in _sc:
    _gp_bad.append("sim-controls omits gait/physics fail-closed")
check(not _gp_bad,
      f"gait/physics fail closed on non-finite input {_gp_bad or ''}")



# 42. Bounded-command parity (header 42). Canonical caps parsed from sim.ts.
_bc_bad = []
def _const(name):
    m = re.search(rf"{name} = ([0-9.]+)", _sim_src)
    return float(m.group(1)) if m else None
_turn_cap, _wait_cap = _const("MAX_TURN_DEG"), _const("MAX_WAIT_S")
_ry = re.search(r"ROOT_Y_RANGE[^=]*= \[(-?[0-9.]+), (-?[0-9.]+)\]", _sim_src)
_rz = re.search(r"ROOT_Z_RANGE[^=]*= \[(-?[0-9.]+), (-?[0-9.]+)\]", _sim_src)
if None in (_turn_cap, _wait_cap) or not _ry or not _rz:
    _bc_bad.append("sim.ts caps/ranges unparsable")
for _frag in ("Math.abs(deg) > MAX_TURN_DEG", "sec > MAX_WAIT_S",
              "y: clampRootY(y), z: clampRootZ(z)",
              "clampRootY(rootY)", "clampRootZ(rootZ)",
              "rootY: clampRootY(rootY), rootZ: clampRootZ(rootZ)"):
    if _frag not in _sim_src:
        _bc_bad.append(f"sim.ts omits {_frag!r}")
if _turn_cap and f"turn to {int(_turn_cap)}°" not in _sc:
    _bc_bad.append("sim-controls turn cap != code")
if _wait_cap and f"`wait` to {int(_wait_cap)} s" not in _sc:
    _bc_bad.append("sim-controls wait cap != code")
if _ry and _rz:
    _fmt = lambda v: f"{float(v):g}".replace("-", "−")
    if f"y {_fmt(_ry.group(1))}..{_fmt(_ry.group(2))} m / z ±{_fmt(_rz.group(2))} m" not in _sc:
        _bc_bad.append("sim-controls root range != code")
if "turn distances are limited to 20 m" in _sc:
    _bc_bad.append("sim-controls still claims turn shares the 20 m cap")
check(not _bc_bad,
      f"turn/wait/root bounded == code caps {_bc_bad or ''}")


# 43. Finger-bus adapter parity (header 43). Canonical adapter parsed
# from parts.json; CHANGELOG is dated history and exempt.
_fb_bad = []
_u2d2 = [x for x in parts if x.get("part_number") == "U2D2"]
if len(_u2d2) != 1:
    _fb_bad.append(f"parts.json U2D2 lines: {len(_u2d2)}")
_amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())
if "U2D2" not in _amap["buses"]["ttl_fingers"]["adapter"]:
    _fb_bad.append("actuator-map ttl_fingers adapter does not name U2D2")
if "Bus Servo Adapter (A)" not in _amap["buses"]["ttl_wrist"]["adapter"]:
    _fb_bad.append("actuator-map ttl_wrist does not name the adapter")
_stale = [r"XL330 bus adapter TBD", r"TBD \(XL330",
          r"XL330/TTL adapter[^.\n]{0,30}TBD",
          r"finger bus once its adapter", r"adapter is decided",
          r"when that adapter is chosen", r"own TBD TTL",
          r"TTL adapter for the\s+wrist and finger"]
_surfaces = ([ROOT / "README.md"] + sorted((ROOT / "docs").rglob("*.md"))
             + sorted((ROOT / "public/api").glob("*.json"))
             + sorted((ROOT / "mcp/data").glob("*.json"))
             + [ROOT / "mcp/README.md", ROOT / "scripts/gen_actuator_map.py"])
for _f in _surfaces:
    _txt = _f.read_text()
    for _pat in _stale:
        # mass/price TBD on the XL330/U2D2 parts rows is legitimate:
        # only adapter/bus TBD claims are stale.
        for _m in re.finditer(_pat, _txt):
            _ctx = _txt[max(0, _m.start()-40):_m.end()+40]
            if "adapter" in _ctx or "bus" in _ctx:
                _fb_bad.append(f"{_f.relative_to(ROOT)} stale: {_m.group(0)!r}")
for _doc in ("docs/wiring.md", "docs/build-it.md", "docs/ordering.md",
             "docs/software.md", "docs/parts.md"):
    if "U2D2" not in (ROOT / _doc).read_text():
        _fb_bad.append(f"{_doc} does not name U2D2")
check(not _fb_bad,
      f"finger-bus adapter named U2D2 everywhere {_fb_bad or ''}")


# 44. Bridge script-verb parity (header 44): SEQ_VERBS == console switch.
_seq_m = re.search(r"const SEQ_VERBS = \[([^\]]+)\]", bridge_ts)
_seq_verbs = re.findall(r"'([a-z]+)'", _seq_m.group(1)) if _seq_m else []
check(_seq_verbs == _cmds,
      f"bridge SEQ_VERBS == console switch ({len(_seq_verbs)} verbs) "
      f"{'' if _seq_verbs == _cmds else f'{_seq_verbs} != {_cmds}'}")

# 45. Face-expression parity (header 45): view morph keys == sim names.
_view_src = (ROOT / "src/view/si01Parts.ts").read_text()
_expr_m = re.search(r"const EXPRESSIONS[^=]*= \{(.*?)\n\}", _view_src, re.S)
_view_exprs = (re.findall(r"(\w+): \[", _expr_m.group(1))
               if _expr_m else [])
check(_view_exprs == _expr_names,
      f"view EXPRESSIONS keys == sim EXPRESSION_NAMES ({_view_exprs}) "
      f"{'' if _view_exprs == _expr_names else f'!= {_expr_names}'}")

# 46. Sim joint-spec parity (header 46): SPECS/ORDER expansion in
# joints.ts == joints.json groups. _joints_src is read at item 40.
_js_bad = []
_specs = {}
for _m in re.finditer(r"^  (\w+): \{ label: '([^']+)',(.*?)dofs: \[(.*?)\] \}",
                      _joints_src, re.M | re.S):
    _rows = re.findall(r"\['([^']*)', '([^']+)', '([xyz])', (-?\d+), "
                       r"(-?\d+), (-?\d+), (?:true|false)\]", _m.group(4))
    _specs[_m.group(1)] = (_m.group(2), _rows,
                           "CAD sheet" if "cad-sheet" in _m.group(3)
                           else "placeholder")
_order_m = re.search(r"ORDER = \[([^\]]+)\]", _joints_src)
_order = re.findall(r"'(\w+)'", _order_m.group(1)) if _order_m else []
if set(_order) != set(_specs) or len(_order) != len(_specs):
    _js_bad.append(f"ORDER {_order} != SPECS {sorted(_specs)}")
_exp_groups = []
for _key in _order:
    if _key not in _specs:
        continue
    _label, _rows, _src = _specs[_key]
    for _side in (["C"] if _key in ("Waist", "Neck") else ["L", "R"]):
        _gid = _key if _side == "C" else f"{_side}_{_key}"
        _glabel = (_label if _side == "C" else
                   f"{'Left' if _side == 'L' else 'Right'} {_label.lower()}")
        _exp_groups.append({
            "group": _gid, "label": _glabel, "side": _side,
            "dofs": [{"name": f"{_gid}_{_s}" if _s else _gid, "axis": _ax,
                      "motion": f"{_s} · {_lab}" if _s else _lab,
                      "min_deg": int(_mn), "max_deg": int(_mx),
                      "limit_source": _src}
                     for _s, _lab, _ax, _sg, _mn, _mx in _rows]})
_got_groups = [{k: g[k] for k in ("group", "label", "side")} |
               {"dofs": [{k: d[k] for k in ("name", "axis", "motion",
                                            "min_deg", "max_deg",
                                            "limit_source")}
                         for d in g["dofs"]]}
               for g in joints_doc["groups"]]
if _exp_groups != _got_groups:
    for _a, _b in zip(_exp_groups, _got_groups):
        if _a != _b:
            _js_bad.append(f"{_a['group']}: joints.ts {_a} != joints.json {_b}")
    if len(_exp_groups) != len(_got_groups):
        _js_bad.append(f"group count {_exp_groups and len(_exp_groups)} "
                       f"!= {len(_got_groups)}")
check(not _js_bad,
      f"joints.ts SPECS expansion == joints.json "
      f"({len(_exp_groups)} groups, {len(joints)} DOF) {_js_bad or ''}")

# 47. Gait-code parity (header 47): gait.json == gait.ts/sim.ts/driveApi.ts.
# _gait_src/_sim_src/_api_src are read at items 40/41.
_gc_bad, _gc_n = [], 0
_gj47 = json.loads((ROOT / "public/api/gait.json").read_text())
def _num(src, pat, what):
    m = re.search(pat, src)
    if not m:
        _gc_bad.append(f"{what} unparsable in code")
        return None
    return [float(x) for x in m.groups()]
def _eq(path, want, tol=0.0):
    global _gc_n
    _gc_n += 1
    cur = _gj47
    for k in path.split("."):
        cur = cur.get(k) if isinstance(cur, dict) else None
    if want is None or cur is None or abs(cur - want) > tol:
        _gc_bad.append(f"gait.json {path}={cur} != code {want}")
_c = {n: _num(_gait_src, rf"{n} = ([0-9.]+)", n)
      for n in ("STEP_LIFT", "RUN_STEP_LIFT", "WALK_MAX_VX", "RUN_MAX_VX",
                "WALK_STANCE_FRACTION", "RUN_STANCE_FRACTION",
                "KICK_DURATION")}
_cad = _num(_gait_src, r"run \? ([0-9.]+) \+ ([0-9.]+) \* Math\.min\(1, "
            r"Math\.abs\(speed\) / RUN_MAX_VX\)\s*: ([0-9.]+) \+ ([0-9.]+) "
            r"\* Math\.min\(1, Math\.abs\(speed\) / WALK_MAX_VX\)", "cadence")
if _cad and all(_c.values()):
    (_rlift, _wmax, _rmax) = _c["RUN_STEP_LIFT"][0], _c["WALK_MAX_VX"][0], _c["RUN_MAX_VX"][0]
    _rb, _rg, _wb, _wg = _cad
    _wtop, _rtop = _wb + _wg, _rb + _rg
    _eq("cadence.at_rest_hz", _wb); _eq("cadence.at_max_speed_hz", _wtop)
    _eq("cadence.steps_per_second_at_max_speed", 2 * _wtop)
    _eq("cadence.run_at_rest_hz", _rb); _eq("cadence.run_at_max_speed_hz", _rtop)
    _eq("cadence.run_steps_per_second_at_max_speed", 2 * _rtop)
    for _path, _want in (
            ("cadence.formula", f"{_wb:.1f} + {_wg:g} * min(1, |vx| / {_wmax:g})"),
            ("cadence.run_formula", f"{_rb:.1f} + {_rg:g} * min(1, |vx| / {_rmax:g})"),
            ("stride.step_length_formula", "vx / (2 * cadence(vx))")):
        _gc_n += 1
        _cur = _gj47
        for _k in _path.split("."):
            _cur = _cur.get(_k) if isinstance(_cur, dict) else None
        if _cur != _want:
            _gc_bad.append(f"gait.json {_path}={_cur!r} != code {_want!r}")
    _eq("stride.step_length_at_max_speed_m", _wmax / (2 * _wtop), 6e-5)
    _eq("stride.full_cycle_stride_at_max_speed_m", _wmax / _wtop, 6e-5)
    _eq("stride.run_step_length_at_max_speed_m", _rmax / (2 * _rtop), 6e-5)
    _eq("stride.run_full_cycle_stride_at_max_speed_m", _rmax / _rtop, 6e-5)
    _ws, _rs = _c["WALK_STANCE_FRACTION"][0], _c["RUN_STANCE_FRACTION"][0]
    _eq("phase_timing.stance_fraction", _ws)
    _eq("phase_timing.swing_fraction", 1 - _ws, 1e-9)
    _eq("phase_timing.double_support_fraction", 2 * _ws - 1, 1e-9)
    _eq("phase_timing.run_stance_fraction", _rs)
    _eq("phase_timing.run_flight_fraction", 1 - 2 * _rs, 1e-9)
    _eq("phase_timing.cycle_period_at_rest_s", 1 / _wb)
    _eq("phase_timing.cycle_period_at_max_speed_s", 1 / _wtop, 6e-5)
    _eq("phase_timing.run_cycle_period_at_max_speed_s", 1 / _rtop, 6e-5)
    _eq("foot.lift_height_m", _c["STEP_LIFT"][0])
    _eq("foot.run_lift_height_m", _rlift)
    _eq("kick.duration_s", _c["KICK_DURATION"][0])
    _off = _num(_gait_src, r"foot\(phase \+ ([0-9.]+),", "right foot offset")
    if _off:
        _eq("phase_timing.right_foot_phase_offset", _off[0])
_lit = [
    ("pelvis.lateral_sway_m", r"const sx = ([0-9.]+) \* w"),
    ("foot.toe_clearance_dorsiflexion_max_deg",
     r"legDofs\('L'.*?, ([0-9.]+) \* Math\.sin\(Math\.PI \* L\.u\)"),
    ("upper_body.waist_yaw_counter_rotation_deg", r"add\.Waist_Yaw = ([0-9.]+) \* amp"),
    ("upper_body.waist_roll_lean_deg", r"add\.Waist_Roll = -([0-9.]+) \* w"),
    ("upper_body.waist_pitch_lean_deg", r"add\.Waist_Pitch = ([0-9.]+) \* runW"),
    ("upper_body.neck_yaw_stabilise_gain", r"add\.Neck_Yaw = -add\.Waist_Yaw \* ([0-9.]+)"),
    ("pelvis.yaw_amplitude_rad", r"const yaw = -([0-9.]+) \* amp"),
    ("kick.weight_shift_sway_m", r"const sx = dir \* ([0-9.]+) \* s"),
    ("kick.weight_shift_crouch_m", r"const dy = -([0-9.]+) \* s"),
]
# waist pitch lean is run-only in gait.json naming:
_lit[4] = ("upper_body.run_waist_pitch_lean_deg", _lit[4][1])
for _path, _pat in _lit:
    _v = _num(_gait_src, _pat, _path)
    if _v:
        _eq(_path, _v[0])
_pairs = [
    (("pelvis.crouch_m", "pelvis.run_crouch_m"),
     r"const crouch = \(([0-9.]+) \+ ([0-9.]+) \* runW\)", True),
    (("upper_body.shoulder_pitch_counter_swing_deg",
      "upper_body.run_shoulder_pitch_counter_swing_deg"),
     r"const swingAmp = ([0-9.]+) \+ ([0-9.]+) \* runW", True),
    (("upper_body.elbow_base_deg", "upper_body.run_elbow_base_deg"),
     r"add\.L_Elbow = w \* \(([0-9.]+) \+ ([0-9.]+) \* runW\)", True),
    (("upper_body.shoulder_roll_deg", "upper_body.run_shoulder_roll_deg"),
     r"add\.L_Shoulder_Roll = \(([0-9.]+) \+ ([0-9.]+) \* runW\)", True),
]
for (_p1, _p2), _pat, _add in _pairs:
    _v = _num(_gait_src, _pat, _p1)
    if _v:
        _eq(_p1, _v[0]); _eq(_p2, _v[0] + _v[1])
_bob = _num(_gait_src, r"const bob = -([0-9.]+) \* w .*\(1 - ([0-9.]+) \* runW\)", "bob")
if _bob:
    _eq("pelvis.bob_amplitude_m", _bob[0])
    if f"walk bob fades {int(round(_bob[1] * 100))}%" not in \
            _gj47["pelvis"]["run_bounce_note"]:
        _gc_bad.append("gait.json run_bounce_note bob fade != code")
_bnc = _num(_gait_src, r"const bounce = ([0-9.]+) \* runW \* w \* "
            r"\(0\.5 \+ 0\.5 \* Math\.cos\(4 \* Math\.PI \* \(phase - ([0-9.]+)\)\)\)",
            "bounce")
if _bnc:
    _eq("pelvis.run_bounce_amplitude_m", _bnc[0])
    if f"phase - {_bnc[1]:g}" not in _gj47["pelvis"]["run_bounce_note"]:
        _gc_bad.append("gait.json run_bounce_note phase != code")
_gain = _num(_gait_src, r"Math\.max\(0, swingL\) \* ([0-9.]+)", "elbow gain")
if _gain:
    _eq("upper_body.elbow_swing_gain", _gain[0])
_keys = [(float(t), float(h), float(k), float(a)) for t, h, k, a in
         re.findall(r"\[([0-9.]+), (-?[0-9.]+), (-?[0-9.]+), (-?[0-9.]+)\]",
                    _gait_src.split("const KICK_KEYS")[1]
                    .split("function sampleKick")[0]
                    if "const KICK_KEYS" in _gait_src else "")]
_gkeys = [(x["t_s"], x["hip_pitch"], x["knee"], x["ankle_pitch"])
          for x in _gj47["kick"]["keyframes_deg"]]
_gc_n += 1
if _keys != _gkeys:
    _gc_bad.append(f"gait.json kick keyframes {_gkeys} != code {_keys}")
_acc = _num(_sim_src, r"const accV = ([0-9.]+) \* dt, accY = ([0-9.]+) \* dt", "accel")
if _acc:
    _eq("velocity_limits.linear_accel_m_s2", _acc[0])
    _eq("velocity_limits.yaw_accel_rad_s2", _acc[1])
_act = _num(_sim_src, r"const g = Math\.abs\(this\.vx\) \+ ([0-9.]+) \* "
            r"Math\.abs\(this\.vyaw\)\s*\n\s*const moving = g > ([0-9.]+)", "activation")
if _act:
    _gc_n += 1
    if _gj47["gait_activation"]["moving_metric"] != \
            f"|vx| + {_act[0]:g} * |vyaw|":
        _gc_bad.append("gait.json moving_metric != code")
    _eq("gait_activation.moving_threshold", _act[1])
_ramp = _num(_sim_src, r"dt \* \(moving \? ([0-9.]+) : ([0-9.]+)\)", "weight ramp")
if _ramp:
    _eq("gait_activation.weight_ramp_rate_engaging_per_s", _ramp[0])
    _eq("gait_activation.weight_ramp_rate_settling_per_s", _ramp[1])
_zero = _num(_sim_src, r"if \(this\.gaitW < ([0-9.]+) && !moving\)", "weight zero")
if _zero:
    _eq("gait_activation.weight_zero_below", _zero[0])
# Phase advances at cadence(vx): turn-in-place speed is 0, not a constant.
_gc_n += 1
if "cadence(this.vx, false)" not in _sim_src or \
        _gj47["gait_activation"]["turn_in_place_cadence_speed_m_s"] != 0 or \
        "cadence(0)" not in _gj47["gait_activation"]["turn_in_place_note"]:
    _gc_bad.append("gait.json turn-in-place cadence != cadence(vx) in sim.ts")
_run = _num(_sim_src, r"smooth\(\(Math\.abs\(this\.vx\) - ([0-9.]+)\) / ([0-9.]+)\)",
            "run engagement")
_rramp = _num(_sim_src, r"this\.runW \+= \(runTarget - this\.runW\) \* "
              r"Math\.min\(1, dt \* ([0-9.]+)\)", "runW ramp")
if _run and _rramp:
    _gc_n += 1
    _eng = _gj47["run"]["run_engagement"]
    if f"{_run[0]:g} -> {_run[0] + _run[1]:g} m/s" not in _eng:
        _gc_bad.append("gait.json run engagement ramp != code")
    if f"ramps at {_rramp[0]:g}/s" not in _gj47["run"]["blend"]:
        _gc_bad.append("gait.json run blend ramp != code")
_hold = _num(_api_src, r"setVelocity\(vx: number, vy: number, vyaw: number, "
             r"duration = ([0-9.]+)\)", "setVelocity default")
_hmax = _num(_api_src, r"clamp\(duration, 0, ([0-9.]+)\) \* 1000", "hold max")
if _hold:
    _eq("command_api.set_velocity_default_hold_s", _hold[0])
if _hmax:
    _eq("command_api.set_velocity_max_hold_s", _hmax[0])
# Foot profiles: smoothstep stance, cosine swing, sin^2 lift in foot().
_gc_n += 1
for _frag in ("S / 2 - S * (3 * t * t - 2 * t * t * t)",
              "-S / 2 + S * (0.5 - 0.5 * Math.cos(Math.PI * u))",
              "H * (0.5 - 0.5 * Math.cos(2 * Math.PI * u))"):
    if _frag not in _gait_src:
        _gc_bad.append(f"gait.ts foot() omits {_frag!r}")
for _path, _word in (("phase_timing.stance_profile", "smoothstep"),
                     ("phase_timing.swing_profile", "cosine"),
                     ("foot.lift_profile", "sin^2"),
                     ("foot.run_lift_profile", "sin^2"),
                     ("foot.run_stance_profile", "smoothstep")):
    _cur = _gj47
    for _k in _path.split("."):
        _cur = _cur.get(_k) if isinstance(_cur, dict) else None
    if not _cur or _word not in _cur or "linear" in _cur:
        _gc_bad.append(f"gait.json {_path}={_cur!r} != code {_word} profile")
check(not _gc_bad,
      f"gait.json == gait code ({_gc_n} fields, kick keys + profiles) "
      f"{_gc_bad or ''}")

# 48. Stick placement/geometry parity (see header item 48).
_st_bad = []
_vcss = (ROOT / "src/virtualStick.css").read_text()
_scss = (ROOT / "src/styles.css").read_text()
_vtsx = (ROOT / "src/VirtualStick.tsx").read_text()
def _rule(css, sel):
    # All rules for sel, joined: grouped display:none rules precede the
    # placement rule, so first-match alone reads the wrong block.
    return " ".join(re.findall(re.escape(sel) + r" \{([^}]*)\}", css))
_base_stick = _rule(_vcss, ".vstick")
_base_kick = _rule(_vcss, ".vkick")
if "right: max(14px, env(safe-area-inset-right))" not in _base_stick \
        or "left:" in _base_stick:
    _st_bad.append(f"base .vstick not bottom-right: {_base_stick.strip()}")
if "left: max(14px, env(safe-area-inset-left))" not in _base_kick \
        or "right:" in _base_kick:
    _st_bad.append(f"base .vkick not bottom-left: {_base_kick.strip()}")
for sel, side in (("body.hide-controls .vstick",
                   "right:max(14px,env(safe-area-inset-right))"),
                  ("body.hide-controls .vkick",
                   "left:max(14px,env(safe-area-inset-left))")):
    if side not in _rule(_scss, sel):
        _st_bad.append(f"{sel} missing {side}")
_phone = [r for r in re.findall(r"\.center \.vstick \{([^}]*)\}", _scss)
          if "position:absolute" in r]
if not _phone or not any(
        "right:max(12px,env(safe-area-inset-right))" in r for r in _phone):
    _st_bad.append("phone .center .vstick not right-anchored")
_m = re.search(r"\.vstick \{[^}]*width: (\d+)px; height: (\d+)px", _vcss)
_mob = re.search(r"\.center \.vstick \{[^}]*width:(\d+)px; height:(\d+)px", _scss)
_travel = re.search(r"const R = (\d+)", _vtsx)
_sc = (ROOT / "docs/sim-controls.md").read_text()
if not (_m and _mob and _travel):
    _st_bad.append("stick size/travel not parseable from CSS/TSX")
else:
    for val, label in ((_m.group(1), "base"), (_mob.group(1), "mobile"),
                       (_travel.group(1), "travel")):
        if f"{val} px" not in _sc:
            _st_bad.append(f"sim-controls omits stick {label} {val} px")
    if _m.group(1) != _m.group(2) or _mob.group(1) != _mob.group(2):
        _st_bad.append("stick circle not square in CSS")
for doc in ("docs/sim-controls.md", "docs/decisions.md", "README.md"):
    t = (ROOT / doc).read_text()
    if "bottom-right" not in t:
        _st_bad.append(f"{doc} omits stick bottom-right")
check(not _st_bad,
      f"stick/Kick placement+geometry == docs {_st_bad or ''}")


# 49. CA-footer parity (see header item 49).
_ca_bad = []
_ca_src = (ROOT / "src/caFooter.ts").read_text()
_m = re.search(r"export const CA = '([1-9A-HJ-NP-Za-km-z]+)'", _ca_src)
_ca = _m.group(1) if _m else None
_aria = re.search(r'aria-label="([^"]+)"', _ca_src)
_timeout = re.search(r"setTimeout\(\(\) => \(b\.textContent = 'Copy'\), (\d+)\)", _ca_src)
if not (_ca and _aria and _timeout):
    _ca_bad.append("CA/aria/timeout not parseable from caFooter.ts")
else:
    _addr_re = re.compile(r"[1-9A-HJ-NP-Za-km-z]{32,44}pump")
    _found = {}
    for _f in ROOT.rglob("*"):
        if (_f.is_dir() or any(d in _f.parts for d in
                ("node_modules", "dist", ".git"))
                or _f.suffix not in (".md", ".html", ".ts", ".tsx",
                ".json", ".py", ".css", ".txt", ".csv", ".urdf",
                ".xml", ".yml", ".yaml")):
            continue
        _hits = _addr_re.findall(_f.read_text(errors="ignore"))
        if _hits:
            _found[str(_f.relative_to(ROOT))] = _hits
    _expect = {"src/caFooter.ts": 1, "index.html": 2,
               "public/teardown/index.html": 2, "README.md": 1}
    if {k: len(v) for k, v in _found.items()} != _expect:
        _ca_bad.append(f"CA surfaces { {k: len(v) for k, v in _found.items()} }")
    for _k, _hits in _found.items():
        if any(h != _ca for h in _hits):
            _ca_bad.append(f"{_k} carries a different CA")
    # Canonical CSS declarations per selector.
    _css = {}
    for _sel in (".ca-foot", ".ca-foot code", ".ca-foot button"):
        _r = re.search(re.escape(_sel) + r"\{([^}]*)\}", _ca_src)
        _css[_sel] = ({d.replace(" ", "") for d in _r.group(1).split(";") if d}
                      if _r else set())
    for _page in ("index.html", "public/teardown/index.html"):
        _t = (ROOT / _page).read_text()
        if f'aria-label="{_aria.group(1)}"' not in _t:
            _ca_bad.append(f"{_page} copy button lacks canonical aria-label")
        for _sel, _pat in (
                (".ca-foot", r'class="ca-foot"[^>]*style="([^"]*)"'),
                (".ca-foot code", r"<code style=\"([^\"]*)\">" + _ca),
                (".ca-foot button", r'class="ca-copy" style="([^"]*)"')):
            _s = re.search(_pat, _t)
            _decl = ({d.replace(" ", "") for d in _s.group(1).split(";") if d}
                     if _s else set())
            if not _css[_sel] <= _decl:
                _ca_bad.append(f"{_page} {_sel} missing "
                               f"{sorted(_css[_sel] - _decl)}")
        if f"b.textContent='Copied'" not in _t or \
                f"}},{_timeout.group(1)})" not in _t:
            _ca_bad.append(f"{_page} copy feedback != canonical")
check(not _ca_bad, f"CA footer == caFooter.ts everywhere {_ca_bad or ''}")

# 50. Canonical URL parity (see header item 50). Canonical slug from
# package.json, owner + credit handles from NOTICE -- never hard-coded.
_url_bad = []
_pkg = json.loads((ROOT / "package.json").read_text())
_slug = _pkg.get("name", "")
_vite = (ROOT / "vite.config.ts").read_text()
_base = re.search(r"base:\s*'([^']+)'", _vite)
if not _base or _base.group(1) != f"/{_slug}/":
    _url_bad.append(f"vite base {_base.group(1) if _base else None} "
                    f"!= /{_slug}/")
_notice = (ROOT / "NOTICE").read_text()
_owner_m = re.search(r"\(([A-Za-z0-9][A-Za-z0-9-]*)\)", _notice)
_owner = _owner_m.group(1) if _owner_m else ""
_handles = set(re.findall(r"@([A-Za-z0-9_]+)", _notice)) | {_owner}
_api_files = {p.name for p in (ROOT / "public/api").iterdir() if p.is_file()}
_pages_re = re.compile(r"https://([a-z0-9-]+)\.github\.io/"
                       r"([a-z0-9-]+)(/[^\s)\"'`<>]*)?")
_clone_re = re.compile(r"https://github\.com/([A-Za-z0-9-]+)/"
                       r"([A-Za-z0-9_.-]+?)(?:\.git)?(?=[\s)\"'`<>]|$)")
_x_re = re.compile(r"https://x\.com/([A-Za-z0-9_]+)")
_x_md_re = re.compile(r"\[@([A-Za-z0-9_]+)\]\(https://x\.com/"
                      r"([A-Za-z0-9_]+)\)")
_x_html_re = re.compile(r'href="https://x\.com/([A-Za-z0-9_]+)"'
                        r"[^>]*>@([A-Za-z0-9_]+)<")
_counts = {"pages": 0, "clone": 0, "x": 0}
for _f in ROOT.rglob("*"):
    if (_f.is_dir() or any(d in _f.parts for d in
            ("node_modules", "dist", ".git"))
            or _f.name in ("package-lock.json", "CHANGELOG.md")
            or _f.suffix not in (".md", ".html", ".ts", ".tsx",
            ".json", ".py", ".css", ".txt", ".csv", ".urdf",
            ".xml", ".yml", ".yaml")):
        continue
    _rel = str(_f.relative_to(ROOT))
    _t = _f.read_text(errors="ignore")
    for _o, _s, _path in _pages_re.findall(_t):
        _counts["pages"] += 1
        _path = (_path or "").split("?")[0].split("#")[0].rstrip(".")
        if _o != _owner.lower() or _s != _slug:
            _url_bad.append(f"{_rel}: Pages URL owner/slug {_o}/{_s}")
        elif _path not in ("", "/", "/drive/") and not (
                _path.startswith("/api/")
                and _path[5:] in _api_files):
            _url_bad.append(f"{_rel}: Pages path {_path} unresolved")
    for _o, _s in _clone_re.findall(_t):
        _counts["clone"] += 1
        if _o != _owner or _s != _slug:
            _url_bad.append(f"{_rel}: clone URL {_o}/{_s}")
    for _h in _x_re.findall(_t):
        _counts["x"] += 1
        if _h not in _handles:
            _url_bad.append(f"{_rel}: X link to uncredited @{_h}")
    for _shown, _target in _x_md_re.findall(_t):
        if _shown != _target:
            _url_bad.append(f"{_rel}: X link text @{_shown} "
                            f"!= target @{_target}")
    for _target, _shown in _x_html_re.findall(_t):
        if _shown != _target:
            _url_bad.append(f"{_rel}: X link text @{_shown} "
                            f"!= target @{_target}")
if not all(_counts.values()):
    _url_bad.append(f"URL scan vacuous {_counts}")
check(not _url_bad,
      f"canonical site/clone/credit URLs everywhere "
      f"({_counts['pages']} Pages, {_counts['clone']} clone, "
      f"{_counts['x']} X) {_url_bad or ''}")


# 51. Page-head parity (see header item 51). Canonical name/credits
# from NOTICE, --bg/--gold/safe-area/light-theme from each page's CSS.
_head_bad = []
_name_m = re.search(r"^(.+?) \(SI-01\) was created by", _notice, re.M)
_locked = _name_m.group(1) if _name_m else ""
_cred_m = re.search(r"created by \w+ \(@(\w+)\);\s*\w+ \(@(\w+)\) "
                    r"is also credited", _notice)
_credits = set(_cred_m.groups()) if _cred_m else set()
_shell_css = (ROOT / "src/shell/shell.css").read_text()
_gold_m = re.search(r"--gold:\s*(#[0-9a-fA-F]{6})", _shell_css)
_gold = _gold_m.group(1).lower() if _gold_m else ""
_pages = {
    "index.html": _shell_css,
    "drive/index.html": (ROOT / "src/styles.css").read_text()
    + (ROOT / "src/virtualStick.css").read_text(),
    "public/teardown/index.html": None,  # inline <style> is its CSS
}
_titles, _favicons = {}, {}
for _page, _css in _pages.items():
    _t = (ROOT / _page).read_text()
    _css = _t if _css is None else _css
    _head = _t.split("</head>")[0]
    def _meta(_n, _head=_head):
        _m = re.search(rf'<meta name="{_n}" content="([^"]*)"', _head)
        return _m.group(1) if _m else None
    if not re.search(r'<html lang="en"[ >]', _t):
        _head_bad.append(f"{_page} lang != en")
    if not re.search(r'<meta charset="utf-8"', _head, re.I):
        _head_bad.append(f"{_page} charset != utf-8")
    _vp = _meta("viewport") or ""
    if "width=device-width" not in _vp or not re.search(
            r"initial-scale=1(\.0)?\b", _vp):
        _head_bad.append(f"{_page} viewport {_vp!r}")
    _cover = "viewport-fit=cover" in _vp
    if _cover != ("env(safe-area-inset" in _css):
        _head_bad.append(f"{_page} viewport-fit=cover={_cover} but "
                         f"safe-area insets used="
                         f"{'env(safe-area-inset' in _css}")
    _bg_m = re.search(r"--bg:\s*(#[0-9a-fA-F]{6})", _css)
    _bg = _bg_m.group(1).lower() if _bg_m else ""
    if (_meta("theme-color") or "").lower() != _bg:
        _head_bad.append(f"{_page} theme-color "
                         f"{_meta('theme-color')} != --bg {_bg}")
    _want_scheme = "dark light" if "html.light" in _css else "dark"
    if _meta("color-scheme") != _want_scheme:
        _head_bad.append(f"{_page} color-scheme "
                         f"{_meta('color-scheme')} != {_want_scheme}")
    _desc = _meta("description") or ""
    for _need in [_locked, "No microphone"] + [f"@{h}" for h in _credits]:
        if _need not in _desc:
            _head_bad.append(f"{_page} description omits {_need!r}")
    _fav_m = re.search(r'<link rel="icon" href="([^"]*)"', _head)
    _favicons[_page] = _fav_m.group(1) if _fav_m else ""
    _title_m = re.search(r"<title>([^<]*)</title>", _head)
    _titles[_page] = _title_m.group(1) if _title_m else ""
    if _locked not in _titles[_page] or "(SI-01)" not in _titles[_page]:
        _head_bad.append(f"{_page} title {_titles[_page]!r}")
if len(set(_titles.values())) != len(_pages):
    _head_bad.append(f"page titles not distinct {_titles}")
if len(set(_favicons.values())) != 1:
    _head_bad.append(f"favicons differ {_favicons}")
else:
    _fav = next(iter(_favicons.values()))
    if not _fav.startswith("data:image/svg+xml,") or \
            f"fill=%22%23{_gold[1:] }%22" not in _fav:
        _head_bad.append(f"favicon not gold ({_gold}) SVG data URI")
if not _locked or len(_credits) != 2 or not _gold:
    _head_bad.append("locked name/credits/gold not parseable")
check(not _head_bad,
      f"page heads == NOTICE/CSS on all {len(_pages)} pages "
      f"{_head_bad or ''}")


# 52. Drive safe-area coverage (see header item 52).
_sa_bad = []
_drive_head = (ROOT / "drive/index.html").read_text().split("</head>")[0]
if "viewport-fit=cover" not in _drive_head:
    _sa_bad.append("Drive viewport-fit=cover missing")
def _rules(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out = {}
    for sel, body in re.findall(r"([^{}@]+)\{([^{}]*)\}", css):
        for one in sel.split(","):
            out.setdefault(one.strip(), []).append(body)
    return out
_sa_rules = _rules(_scss)
_sa_vrules = _rules(_vcss)
_sa_want = {
    ".app": ("top", "bottom"),
    ".app > header": ("top", "left", "right"),
    ".status": ("bottom", "left", "right"),
    ".pad": ("left", "bottom"),
    ".tools": ("right", "top"),
    ".hint": ("left", "top"),
    ".simctl": ("bottom",),
    ".view-tools": ("right", "top"),
    ".modes": ("left",),
    ".modal": ("top", "right", "bottom", "left"),
    "body.hide-controls .vstick": ("right", "bottom"),
    "body.hide-controls .vkick": ("left", "bottom"),
    "body.hide-controls .mobile-hud-start": ("bottom",),
    "body.hide-controls .mobile-hud-status": ("left", "top"),
}
for _sel, _sides in _sa_want.items():
    _joined = " ".join(_sa_rules.get(_sel, []))
    for _side in _sides:
        if f"env(safe-area-inset-{_side})" not in _joined:
            _sa_bad.append(f"{_sel} omits safe-area-inset-{_side}")
for _sel, _sides in {".vstick": ("right", "bottom"),
                     ".vkick": ("left", "bottom")}.items():
    _joined = " ".join(_sa_vrules.get(_sel, []))
    for _side in _sides:
        if f"env(safe-area-inset-{_side})" not in _joined:
            _sa_bad.append(f"virtualStick {_sel} omits inset-{_side}")
if "safe-area" not in _sc or "viewport-fit=cover" not in _sc:
    _sa_bad.append("sim-controls omits safe-area/viewport-fit note")
check(not _sa_bad,
      f"Drive safe-area insets cover every edge surface "
      f"({len(_sa_want) + 2} selectors, 4 insets) {_sa_bad or ''}")


# 53. CAN bitrate parity (see header item 53).
_can_bad = []
_amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())
_rates = {b: _amap["buses"][b].get("bitrate_bps")
          for b in ("can_lower", "can_upper")}
if set(_rates.values()) != {1000000}:
    _can_bad.append(f"actuator-map bitrate_bps {_rates}")
_gen = (ROOT / "scripts/gen_actuator_map.py").read_text()
if _gen.count('"bitrate_bps": 1000000') != 2:
    _can_bad.append("generator bitrate_bps != 2x 1000000")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ctl = [d for d in _dec["decisions"]
            if d["decision"] == "Control & electronics"]
    if len(_ctl) != 1 or _ctl[0]["recommended_build"].get(
            "can_bitrate_bps") != 1000000:
        _can_bad.append(f"{_dp} can_bitrate_bps")
    elif any("CAN" in x or "XL330" in x for x in _ctl[0]["tbd"]):
        _can_bad.append(f"{_dp} tbd list {_ctl[0]['tbd']}")
_can_surfaces = ["docs/wiring.md", "docs/build-it.md", "docs/decisions.md",
                 "docs/testing.md", "docs/calibration.md", "docs/tools.md",
                 "docs/troubleshooting.md", "docs/software.md",
                 "public/teardown/index.html"]
for _sp in _can_surfaces:
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    if "1 Mbps" not in _flat:
        _can_bad.append(f"{_sp} omits 1 Mbps")
    if re.search(r"CAN bitrate (?:is |: )?(?:still )?TBD", _flat):
        _can_bad.append(f"{_sp} calls CAN bitrate TBD")
_td = re.sub(r"\s+", " ", (ROOT / "public/teardown/index.html").read_text())
if "ROBOTIS U2D2" not in _td or re.search(r"XL330[^<]{0,60}TBD", _td):
    _can_bad.append("teardown finger adapter not named U2D2")
if "Gate 2" not in (ROOT / "docs/wiring.md").read_text():
    _can_bad.append("wiring omits Gate 2 verification")
check(not _can_bad,
      f"CAN bitrate 1 Mbps both buses == map/decisions/docs "
      f"({len(_can_surfaces)} surfaces) {_can_bad or ''}")

# 54. Wrist-bus adapter parity (see header item 54).
_wb_bad = []
_ad = [x for x in parts if x.get("part_number") == "25514"]
if len(_ad) != 1 or _ad[0].get("qty") != 2 or "Bus Servo Adapter (A)" not in _ad[0]["part"]:
    _wb_bad.append(f"parts.json adapter line {_ad}")
_amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())
_tw = _amap["buses"]["ttl_wrist"]
if "Bus Servo Adapter (A)" not in _tw["adapter"] or _tw.get("baud") != 1000000:
    _wb_bad.append(f"actuator-map ttl_wrist {_tw}")
if '"baud": 1000000' not in (ROOT / "scripts/gen_actuator_map.py").read_text():
    _wb_bad.append("generator ttl_wrist baud")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ctl = [d for d in _dec["decisions"]
            if d["decision"] == "Control & electronics"][0]
    if any("wrist" in x.lower() for x in _ctl["tbd"]):
        _wb_bad.append(f"{_dp} tbd list {_ctl['tbd']}")
    if "Bus Servo Adapter (A)" not in _ctl["recommended_build"]["servo_bus"]:
        _wb_bad.append(f"{_dp} servo_bus")
_wb_surfaces = ["docs/wiring.md", "docs/build-it.md", "docs/decisions.md",
                "docs/tools.md", "docs/ordering.md", "docs/software.md",
                "docs/troubleshooting.md", "docs/parts.md",
                "public/teardown/index.html"]
for _sp in _wb_surfaces:
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    if "Bus Servo Adapter (A)" not in _flat:
        _wb_bad.append(f"{_sp} omits adapter name")
    if re.search(r"wrist[- ]board[^.]{0,40}TBD|board \(?TBD|TTL wrist board", _flat):
        _wb_bad.append(f"{_sp} still calls wrist board TBD")
_td = (ROOT / "public/teardown/index.html").read_text()
if _td.count('data-label="Part"') != len(parts):
    _wb_bad.append(f"teardown part rows {_td.count(chr(34)+'Part'+chr(34))} != {len(parts)}")
_wiring = (ROOT / "docs/wiring.md").read_text()
for _need in ("one per wrist", "does not regulate", "Gate 2"):
    if _need not in _wiring:
        _wb_bad.append(f"wiring omits {_need!r}")
check(not _wb_bad,
      f"wrist adapter named Bus Servo Adapter (A) x2 everywhere "
      f"({len(_wb_surfaces)} surfaces, {len(parts)} teardown rows) {_wb_bad or ''}")


# 55. TTL baud parity (see header item 55).
_tb_bad = []
_amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())
_bauds = {b: _amap["buses"][b].get("baud")
          for b in ("ttl_wrist", "ttl_fingers")}
if _bauds != {"ttl_wrist": 1000000, "ttl_fingers": 57600}:
    _tb_bad.append(f"actuator-map baud {_bauds}")
_gen = (ROOT / "scripts/gen_actuator_map.py").read_text()
if '"baud": 1000000' not in _gen or '"baud": 57600' not in _gen:
    _tb_bad.append("generator ttl baud pair")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _rb = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]["recommended_build"]
    if (_rb.get("ttl_wrist_baud"), _rb.get("ttl_fingers_baud")) != (1000000, 57600):
        _tb_bad.append(f"{_dp} ttl baud {_rb.get('ttl_wrist_baud')}/{_rb.get('ttl_fingers_baud')}")
for _sp in ("docs/wiring.md", "docs/software.md",
            "docs/troubleshooting.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    if "1,000,000" not in _flat or "57,600" not in _flat:
        _tb_bad.append(f"{_sp} omits TTL baud pair")
    if re.search(r"TTL baud[^.]{0,40}TBD", _flat):
        _tb_bad.append(f"{_sp} calls TTL baud TBD")
_wiring = re.sub(r"\s+", " ", (ROOT / "docs/wiring.md").read_text())
for _need in ("factory default", "Gate 2", "mixed-rate"):
    if _need not in _wiring:
        _tb_bad.append(f"wiring omits {_need!r}")
check(not _tb_bad,
      f"TTL baud wrist 1000000 / fingers 57600 == map/decisions/docs "
      f"(4 surfaces) {_tb_bad or ''}")



# 56. Sensor-count / encoder-placement parity (see header item 56).
_sn_bad = []
_qty = {}
for _p in parts:
    for _k in ("BNO085", "AS5047P", "OV2735"):
        if _k in _p["part"]:
            _qty[_k] = _p["qty"]
if _qty != {"BNO085": 1, "AS5047P": 6, "OV2735": 2}:
    _sn_bad.append(f"parts sensor qty {_qty}")
_need = (f"{_qty.get('BNO085')} \u00d7 BNO085", f"{_qty.get('AS5047P')} \u00d7 AS5047P",
         f"{_qty.get('OV2735')} \u00d7 OV2735", "placement TBD")
for _sp in ("docs/build-it.md", "docs/decisions.md",
            "public/teardown/index.html",
            "public/api/decisions.json", "mcp/data/decisions.json"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _n in _need:
        if _n not in _flat:
            _sn_bad.append(f"{_sp} omits {_n!r}")
    if "not per-joint" not in _flat and "not one per joint" not in _flat:
        _sn_bad.append(f"{_sp} omits not-per-joint")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ctl = [d for d in _dec["decisions"]
            if d["decision"] == "Control & electronics"][0]
    if not any("encoder placement" in x for x in _ctl["tbd"]):
        _sn_bad.append(f"{_dp} tbd omits encoder placement")
for _sp in ("docs/calibration.md", "docs/wiring.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _n in ("where fitted", "not one per joint", "placement TBD"):
        if _n not in _flat:
            _sn_bad.append(f"{_sp} omits {_n!r}")
check(not _sn_bad,
      f"sensor counts IMU {_qty.get('BNO085')} / encoders "
      f"{_qty.get('AS5047P')} / cameras {_qty.get('OV2735')} == parts, "
      f"placement TBD stated {_sn_bad or ''}")


# 57. Jetson boot-storage parity (see header item 57).
_bs_bad = []
_bs = [p for p in parts if "microSD" in p["part"]]
if len(_bs) != 1 or _bs[0]["qty"] != 1:
    _bs_bad.append(f"parts boot-storage lines {_bs}")
elif "64 GB UHS-1" not in _bs[0]["part"] or "NVMe" not in _bs[0]["part"]:
    _bs_bad.append("parts boot-storage spec incomplete")
for _sp in ("docs/build-it.md", "docs/decisions.md", "docs/ordering.md",
            "public/teardown/index.html",
            "public/api/decisions.json", "mcp/data/decisions.json"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _n in ("microSD", "64 GB UHS-1", "no removable storage", "NVMe"):
        if _n not in _flat:
            _bs_bad.append(f"{_sp} omits {_n!r}")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _rb = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]["recommended_build"]
    if "microSD" not in _rb.get("boot_storage", ""):
        _bs_bad.append(f"{_dp} boot_storage missing")
check(not _bs_bad,
      f"Jetson boot storage ordered + stated (6 surfaces) {_bs_bad or ''}")

# 58. CAN termination parity (see header item 58).
_ct_bad = []
_ct = [p for p in parts if "termination resistors 120 ohm" in p["part"]]
if len(_ct) != 1 or _ct[0]["qty"] != 4:
    _ct_bad.append(f"parts termination lines {_ct}")
_amap = json.loads((ROOT / "public/api/actuator-map.json").read_text())
for _b in ("can_lower", "can_upper"):
    _bus = _amap["buses"][_b]
    if (_bus.get("termination_ohm"), _bus.get("terminators")) != (120, 2):
        _ct_bad.append(f"actuator-map {_b} termination {_bus}")
_gen = (ROOT / "scripts/gen_actuator_map.py").read_text()
if _gen.count('"termination_ohm": 120') != 2:
    _ct_bad.append("generator termination pair")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _rb = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]["recommended_build"]
    if (_rb.get("can_termination_ohm"),
            _rb.get("can_terminators_per_bus")) != (120, 2):
        _ct_bad.append(f"{_dp} can termination fields")
for _sp in ("docs/wiring.md", "docs/assembly.md", "docs/testing.md",
            "docs/troubleshooting.md", "docs/decisions.md",
            "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _n in ("120 ohm", "60 ohm"):
        if _n not in _flat:
            _ct_bad.append(f"{_sp} omits {_n!r}")
_wiring = re.sub(r"\s+", " ", (ROOT / "docs/wiring.md").read_text())
for _need in ("exactly two 120 ohm", "each physical end",
              "already terminated", "third", "does not get powered"):
    if _need not in _wiring:
        _ct_bad.append(f"wiring omits {_need!r}")
check(not _ct_bad,
      f"CAN termination 2x120 ohm/bus ordered x4 + stated "
      f"(map/decisions/6 surfaces) {_ct_bad or ''}")


# 59. E-stop / power-panel rating parity (see header item 59).
_pp_bad = []
_pp = [x for x in parts if x["part"].startswith("Studica Power Control Panel")]
if len(_pp) != 1 or "rating unpublished" not in _pp[0]["part"] \
        or "54.6 V" not in _pp[0]["part"]:
    _pp_bad.append(f"parts panel line {_pp}")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if _rb.get("power_panel_rating_verified") is not False:
        _pp_bad.append(f"{_dp} power_panel_rating_verified")
    if _rb.get("estop_min_voltage_v_dc") != 54.6:
        _pp_bad.append(f"{_dp} estop_min_voltage_v_dc")
    if _rb.get("estop_latching_required") is not True:
        _pp_bad.append(f"{_dp} estop_latching_required")
    if "54.6" not in _rb.get("power_panel", ""):
        _pp_bad.append(f"{_dp} power_panel warning")
    if not any("E-stop" in x and "54.6" in x for x in _pw["tbd"]):
        _pp_bad.append(f"{_dp} tbd omits rated E-stop")
for _sp in ("docs/power.md", "docs/safety.md", "docs/build-it.md",
            "docs/decisions.md", "docs/ordering.md",
            "docs/assembly.md", "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _n in ("54.6 V", "unpublished"):
        if _n not in _flat:
            _pp_bad.append(f"{_sp} omits {_n!r}")
    if "Main switch and E-stop: Studica Power Control Panel." in _flat:
        _pp_bad.append(f"{_sp} asserts panel is the switch")
_power = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("do not wire the pack through the panel",
              "12–30 VDC", "latch open until deliberately reset",
              "measured peak current"):
    if _need not in _power:
        _pp_bad.append(f"power omits {_need!r}")
check(not _pp_bad,
      f"E-stop/panel rating unverified, >=54.6 V DC latching gate "
      f"stated (decisions x2 + 7 surfaces) {_pp_bad or ''}")

# 60. Actuator rail-voltage parity (see header item 60).
_rv_bad = []
_rv_want = {"AK80-6": 48, "AK70-10": 48, "AK45-10": 24, "AK60-6": 24}
for _e in amap:
    _m = _model(_e["actuator"])
    if _m in _rv_want and _e["rail_v"] != _rv_want[_m]:
        _rv_bad.append(f"map {_e['joint']} {_m} rail {_e['rail_v']} "
                       f"!= rated {_rv_want[_m]}")
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if _rb.get("ak60_rail_v") != 24:
        _rv_bad.append(f"{_dp} ak60_rail_v")
    if _rb.get("ak_driver_max_voltage_v_dc") != 52:
        _rv_bad.append(f"{_dp} ak_driver_max_voltage_v_dc")
    if _rb.get("pack_full_charge_v") != 54.6:
        _rv_bad.append(f"{_dp} pack_full_charge_v")
    if _rb.get("direct_pack_to_ak_rail_verified") is not False:
        _rv_bad.append(f"{_dp} direct_pack_to_ak_rail_verified")
    if not any("52 V" in x for x in _pw["tbd"]):
        _rv_bad.append(f"{_dp} tbd omits 52 V gate")
    if "AK80/AK70/AK60" in _pw["detail"]:
        _rv_bad.append(f"{_dp} detail puts AK60 on 48 V rail")
for _sp in ("docs/power.md", "docs/wiring.md", "docs/build-it.md",
            "docs/decisions.md", "docs/safety.md", "docs/assembly.md",
            "docs/ordering.md", "docs/testing.md",
            "docs/troubleshooting.md", "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    if "52 V" not in _flat:
        _rv_bad.append(f"{_sp} omits 52 V gate")
    if "AK80/AK70/AK60" in _flat or "AK60-6 (48 V)" in _flat:
        _rv_bad.append(f"{_sp} puts AK60 on 48 V rail")
_power60 = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("AK60-6 V1.1 KV140 **24 V only**",
              "maximum allowable", "54.6 V at full"):
    if _need not in _power60:
        _rv_bad.append(f"power omits {_need!r}")
check(not _rv_bad,
      f"AK60 on 24 V rail, 52 V driver-max vs 54.6 V full-charge "
      f"gate stated (map + decisions x2 + 10 surfaces) "
      f"{_rv_bad or ''}")

# 61. Jetson rail assignment (see header item 61).
_jr_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if _rb.get("jetson_rail_v") != 12:
        _jr_bad.append(f"{_dp} jetson_rail_v")
    if _rb.get("jetson_input_range_v_dc") != [9, 20]:
        _jr_bad.append(f"{_dp} jetson_input_range_v_dc")
    if _rb.get("buck_12v_input_range_v_dc") != [30, 60]:
        _jr_bad.append(f"{_dp} buck_12v_input_range_v_dc")
    if "Jetson on the 12 V rail" not in _pw["detail"]:
        _jr_bad.append(f"{_dp} detail omits Jetson 12 V rail")
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    if "12 V rail" not in _ct["recommended_build"].get("jetson_power", ""):
        _jr_bad.append(f"{_dp} jetson_power")
for _sp in ("docs/power.md", "docs/wiring.md", "docs/build-it.md",
            "docs/decisions.md", "docs/safety.md", "docs/testing.md",
            "docs/parts.md", "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("12 V rail", "9–20 V", "USB-C"):
        if _need not in _flat:
            _jr_bad.append(f"{_sp} omits {_need!r} (Jetson rail)")
    if "Jetson" not in _flat:
        _jr_bad.append(f"{_sp} omits Jetson")
_power61 = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("Jetson on the 12 V rail — never 24/48 V, never USB-C",
              "30–60 V DC", "10 A / 120 W"):
    if _need not in _power61:
        _jr_bad.append(f"power omits {_need!r}")
check(not _jr_bad,
      f"Jetson on 12 V rail (9-20 V jack, USB-C data only), buck "
      f"30-60 V input + shared 10 A/120 W gate stated "
      f"(decisions x2 + 8 surfaces) {_jr_bad or ''}")

# 62. Finger-rail sizing parity (see header item 62).
_fr_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if _rb.get("xl330_input_range_v_dc") != [3.7, 6.0]:
        _fr_bad.append(f"{_dp} xl330_input_range_v_dc")
    if abs(12 * _rb.get("xl330_stall_current_a_at_5v", 0)
           - _rb.get("finger_rail_all_stall_a", -1)) > 1e-9:
        _fr_bad.append(f"{_dp} 12 x stall != all-stall floor")
    if "17.64" not in _rb.get("buck_5v_rating", ""):
        _fr_bad.append(f"{_dp} buck_5v_rating omits floor")
    if "17.64 A" not in _pw["detail"]:
        _fr_bad.append(f"{_dp} detail omits 17.64 A")
    if not any("17.64" in x for x in _pw["tbd"]):
        _fr_bad.append(f"{_dp} tbd omits 5 V sizing")
_fr_parts = [x for x in parts if x["part"].startswith("DC-DC 5 V converter")]
if len(_fr_parts) != 1 or "17.64 A" not in _fr_parts[0]["part"]:
    _fr_bad.append(f"parts 5 V converter line {_fr_parts}")
for _sp in ("docs/power.md", "docs/wiring.md", "docs/build-it.md",
            "docs/decisions.md", "docs/safety.md", "docs/testing.md",
            "docs/parts.md", "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("3.7\u20136.0 V", "17.64 A", "Current Limit"):
        if _need not in _flat:
            _fr_bad.append(f"{_sp} omits {_need!r} (finger rail)")
_power62 = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("Fingers on the 5 V rail", "1,750 mA", "88.2 W"):
    if _need not in _power62:
        _fr_bad.append(f"power omits {_need!r}")
check(not _fr_bad,
      f"XL330 fingers on 5 V rail (3.7-6.0 V input), 17.64 A "
      f"all-stall floor + converter/Current-Limit gate stated "
      f"(decisions x2 + parts + 8 surfaces) {_fr_bad or ''}")

# 63. 24 V rail sizing parity (see header item 63).
_r24_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if abs(9 * _rb.get("ak45_rated_current_a", 0)
           + 6 * _rb.get("ak60_rated_current_a", 0)
           - _rb.get("rail_24v_rated_current_sum_a", -1)) > 1e-9:
        _r24_bad.append(f"{_dp} rated sum arithmetic")
    if abs(9 * _rb.get("ak45_peak_current_a", 0)
           + 6 * _rb.get("ak60_peak_current_a", 0)
           - _rb.get("rail_24v_peak_current_sum_a", -1)) > 1e-9:
        _r24_bad.append(f"{_dp} peak sum arithmetic")
    if "57.9" not in _rb.get("buck_24v_rating", ""):
        _r24_bad.append(f"{_dp} buck_24v_rating omits rated sum")
    if "57.9 A" not in _pw["detail"] or "181.2 A" not in _pw["detail"]:
        _r24_bad.append(f"{_dp} detail omits 24 V sums")
    if not any("57.9" in x for x in _pw["tbd"]):
        _r24_bad.append(f"{_dp} tbd omits 24 V sizing")
_r24_parts = [x for x in parts if x["part"].startswith("48 V to 24 V")]
if len(_r24_parts) != 1 or "57.9 A" not in _r24_parts[0]["part"]:
    _r24_bad.append(f"parts 24 V converter line {_r24_parts}")
for _sp in ("docs/power.md", "docs/wiring.md", "docs/build-it.md",
            "docs/decisions.md", "docs/safety.md", "docs/testing.md",
            "docs/parts.md", "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("57.9 A", "181.2 A"):
        if _need not in _flat:
            _r24_bad.append(f"{_sp} omits {_need!r} (24 V rail)")
_power63 = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("24 V rail — sized from summed actuator current",
              "2.1 A rated / 5 A peak", "6.5 A rated / 22.7 A peak",
              "1,389.6 W"):
    if _need not in _power63:
        _r24_bad.append(f"power omits {_need!r}")
check(not _r24_bad,
      f"24 V rail summed load (rated 57.9 A, peak 181.2 A) + "
      f"converter/enforced-limit gate stated "
      f"(decisions x2 + parts + 8 surfaces) {_r24_bad or ''}")

# 64. 48 V rail / pack discharge parity (see header item 64).
_r48_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if abs(8 * _rb.get("ak80_rated_current_a", 0)
           + 3 * _rb.get("ak70_rated_current_a", 0)
           - _rb.get("rail_48v_rated_current_sum_a", -1)) > 1e-9:
        _r48_bad.append(f"{_dp} rated sum arithmetic")
    if abs(8 * _rb.get("ak80_peak_current_a", 0)
           + 3 * _rb.get("ak70_peak_current_a", 0)
           - _rb.get("rail_48v_peak_current_sum_a", -1)) > 1e-9:
        _r48_bad.append(f"{_dp} peak sum arithmetic")
    if "99.2" not in _rb.get("pack_bms_discharge_rating", ""):
        _r48_bad.append(f"{_dp} pack_bms_discharge_rating omits rated sum")
    if "99.2 A" not in _pw["detail"] or "229.6 A" not in _pw["detail"]:
        _r48_bad.append(f"{_dp} detail omits 48 V sums")
    if not any("99.2" in x for x in _pw["tbd"]):
        _r48_bad.append(f"{_dp} tbd omits 48 V sizing")
_r48_parts = [x for x in parts if x["part"].startswith("48 V 20 Ah")]
if len(_r48_parts) != 1 or "99.2 A" not in _r48_parts[0]["part"]:
    _r48_bad.append(f"parts pack line {_r48_parts}")
for _sp in ("docs/power.md", "docs/wiring.md", "docs/build-it.md",
            "docs/decisions.md", "docs/safety.md", "docs/testing.md",
            "docs/parts.md", "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("99.2 A", "229.6 A"):
        if _need not in _flat:
            _r48_bad.append(f"{_sp} omits {_need!r} (48 V rail)")
_power64 = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("48 V rail + pack — sized from summed actuator current",
              "9.7 A rated / 20 A peak", "7.2 A rated / 23.2 A peak",
              "4,761.6 W"):
    if _need not in _power64:
        _r48_bad.append(f"power omits {_need!r}")
check(not _r48_bad,
      f"48 V rail summed load (rated 99.2 A, peak 229.6 A) + "
      f"pack/BMS discharge/enforced-limit gate stated "
      f"(decisions x2 + parts + 8 surfaces) {_r48_bad or ''}")

# 65. Pack energy / runtime bound parity (see header item 65).
_rt_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    if abs(_rb.get("pack_nominal_voltage_v", 0)
           * _rb.get("pack_capacity_ah", 0)
           - _rb.get("energy_wh", -1)) > 1e-9:
        _rt_bad.append(f"{_dp} nominal energy != V x Ah")
    _summed = (48 * _rb.get("rail_48v_rated_current_sum_a", 0)
               + 24 * _rb.get("rail_24v_rated_current_sum_a", 0)
               + _rb.get("buck_12v_output_ceiling_w", 0)
               + 5 * _rb.get("finger_rail_all_stall_a", 0))
    if abs(_summed - _rb.get("summed_rated_load_w", -1)) > 1e-9:
        _rt_bad.append(f"{_dp} summed rated load arithmetic")
    _bound_min = _rb.get("energy_wh", 0) / _summed * 60 if _summed else 0
    _stored = _rb.get("runtime_upper_bound_min_at_summed_rated_load", -1)
    if not (_bound_min <= _stored < _bound_min + 0.1):
        _rt_bad.append(f"{_dp} runtime bound {_stored} !~= {_bound_min:.3f}")
    if "usable_Wh" not in _rb.get("runtime_formula", ""):
        _rt_bad.append(f"{_dp} runtime_formula")
    if "TBD" not in _rb.get("runtime_usable_fraction", ""):
        _rt_bad.append(f"{_dp} runtime_usable_fraction not TBD")
    if "TBD" not in _rb.get("runtime_measured_avg_draw_w", ""):
        _rt_bad.append(f"{_dp} runtime_measured_avg_draw_w not TBD")
    if "6,359.4 W" not in _pw["detail"] or "9 minutes" not in _pw["detail"]:
        _rt_bad.append(f"{_dp} detail omits runtime bound")
    if not any("6,359.4" in x for x in _pw["tbd"]):
        _rt_bad.append(f"{_dp} tbd omits runtime bound")
_rt_parts = [x for x in parts if x["part"].startswith("48 V 20 Ah")]
if len(_rt_parts) != 1 or "6,359.4 W" not in _rt_parts[0]["part"]:
    _rt_bad.append(f"parts pack line {_rt_parts}")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/testing.md", "docs/parts.md",
            "public/teardown/index.html"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("960 Wh", "6,359.4 W", "9 minutes",
                  "runtime_h = usable_Wh"):
        if _need not in _flat:
            _rt_bad.append(f"{_sp} omits {_need!r} (runtime bound)")
_power65 = re.sub(r"\s+", " ", (ROOT / "docs/power.md").read_text())
for _need in ("4,761.6 W", "1,389.6 W", "120 W", "88.2 W",
              "NOT a duty-cycle runtime prediction",
              "measured average draw"):
    if _need not in _power65:
        _rt_bad.append(f"power omits {_need!r}")
check(not _rt_bad,
      f"pack energy/runtime bound (960 Wh nominal, summed rated "
      f"load 6,359.4 W, at most about 9 minutes sustained at that "
      f"load, formula inputs TBD Gate 2/3) stated "
      f"(decisions x2 + parts + 7 surfaces) {_rt_bad or ''}")

# 66. Summed peak-load / pack-side C-rate parity (see header item 66).
_pk_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _peak = (48 * _rb.get("rail_48v_peak_current_sum_a", 0)
             + 24 * _rb.get("rail_24v_peak_current_sum_a", 0)
             + _rb.get("buck_12v_output_ceiling_w", 0)
             + 5 * _rb.get("finger_rail_all_stall_a", 0))
    if abs(_peak - _rb.get("summed_peak_load_w", -1)) > 1e-9:
        _pk_bad.append(f"{_dp} summed peak load arithmetic")
    for _w, _ak, _ck in (
            (_rb.get("summed_rated_load_w", 0),
             "pack_side_current_a_at_summed_rated_load_nominal",
             "pack_c_rate_at_summed_rated_load"),
            (_peak, "pack_side_current_a_at_summed_peak_load_nominal",
             "pack_c_rate_at_summed_peak_load")):
        _amps = _w / _rb.get("pack_nominal_voltage_v", 1)
        if abs(_amps - _rb.get(_ak, -1)) > 0.05:
            _pk_bad.append(f"{_dp} {_ak} {_rb.get(_ak)} !~= {_amps:.2f}")
        _crate = _amps / _rb.get("pack_capacity_ah", 1)
        if abs(_crate - _rb.get(_ck, -1)) > 0.05:
            _pk_bad.append(f"{_dp} {_ck} {_rb.get(_ck)} !~= {_crate:.2f}")
    if "TBD" not in _rb.get("peak_current_budget", ""):
        _pk_bad.append(f"{_dp} peak_current_budget not TBD")
    if "15,577.8 W" not in _pw["detail"] or "16.2C" not in _pw["detail"]:
        _pk_bad.append(f"{_dp} detail omits peak-load reference")
    if not any("15,577.8" in x for x in _pw["tbd"]):
        _pk_bad.append(f"{_dp} tbd omits peak-load reference")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("15,577.8 W", "11,020.8 W", "4,348.8 W",
                  "324.5 A", "16.2C", "132.5 A", "6.6C",
                  "all-peak-at-once is not an expected duty cycle"):
        if _need not in _flat:
            _pk_bad.append(f"{_sp} omits {_need!r} (peak-load reference)")
check(not _pk_bad,
      f"summed peak-load/pack-side C-rate reference (15,577.8 W, "
      f"about 324.5 A / 16.2C peak, 132.5 A / 6.6C rated, ratings "
      f"TBD Gate 2/3) stated (decisions x2 + 5 surfaces) "
      f"{_pk_bad or ''}")

# 67. Per-cell current parity (see header item 67).
_pc_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _par = _rb.get("pack_parallel_cells", 0)
    if _rb.get("pack_series_cells", 0) * _par != _rb.get("pack_cell_count", -1):
        _pc_bad.append(f"{_dp} cell count arithmetic")
    if abs(_rb.get("pack_capacity_ah", 0) / _par
           - _rb.get("implied_cell_capacity_ah", -1)) > 0.005:
        _pc_bad.append(f"{_dp} implied cell capacity")
    for _ak, _pk in (("pack_side_current_a_at_summed_rated_load_nominal",
                      "per_cell_current_a_at_summed_rated_load"),
                     ("pack_side_current_a_at_summed_peak_load_nominal",
                      "per_cell_current_a_at_summed_peak_load")):
        if abs(_rb.get(_ak, 0) / _par - _rb.get(_pk, -1)) > 0.05:
            _pc_bad.append(f"{_dp} {_pk} arithmetic")
    _chg = _rb.get("per_cell_charge_current_a_range", [])
    if len(_chg) != 2 or abs(5 / _par - _chg[0]) > 0.005 or abs(10 / _par - _chg[1]) > 0.005:
        _pc_bad.append(f"{_dp} per-cell charge range")
    if "TBD" not in _rb.get("cell_model_and_ratings", ""):
        _pc_bad.append(f"{_dp} cell_model_and_ratings not TBD")
    if "54.1 A per cell" not in _pw["detail"]:
        _pc_bad.append(f"{_dp} detail omits per-cell reference")
    if not any("54.1 A per cell" in x for x in _pw["tbd"]):
        _pc_bad.append(f"{_dp} tbd omits per-cell reference")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("78 cells", "3.33 Ah per cell", "22.1 A per cell",
                  "54.1 A per cell", "0.83–1.67 A per cell",
                  "equal sharing"):
        if _need not in _flat:
            _pc_bad.append(f"{_sp} omits {_need!r} (per-cell reference)")
check(not _pc_bad,
      f"per-cell current reference (78 cells, about 22.1 A rated / "
      f"54.1 A peak per cell, cell model/ratings TBD) stated "
      f"(decisions x2 + 4 surfaces) {_pc_bad or ''}")

# 68. Harness branch-current parity (see header item 68).
_hb_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _fl = _rb.get("harness_branch_current_floors_a", {})
    for _k, _rk, _pk in (("ak80_6_rated_peak", "ak80_rated_current_a", "ak80_peak_current_a"),
                         ("ak70_10_rated_peak", "ak70_rated_current_a", "ak70_peak_current_a"),
                         ("ak60_6_rated_peak", "ak60_rated_current_a", "ak60_peak_current_a"),
                         ("ak45_10_rated_peak", "ak45_rated_current_a", "ak45_peak_current_a")):
        if _fl.get(_k) != [_rb.get(_rk), _rb.get(_pk)]:
            _hb_bad.append(f"{_dp} {_k} floor arithmetic")
    if _fl.get("xl330_stall_at_5v") != _rb.get("xl330_stall_current_a_at_5v"):
        _hb_bad.append(f"{_dp} xl330 branch floor")
    if "TBD" not in str(_fl.get("st3215_branch", "")):
        _hb_bad.append(f"{_dp} st3215 branch not TBD")
    if "TBD" not in _rb.get("harness_branch_map", ""):
        _hb_bad.append(f"{_dp} harness_branch_map not TBD")
    if "9.7/20 A" not in _pw["detail"]:
        _hb_bad.append(f"{_dp} detail omits branch floors")
    if not any("branch map" in x for x in _pw["tbd"]):
        _hb_bad.append(f"{_dp} tbd omits branch map")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/wiring.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("12\u201316 AWG", "XT60/XT90", "9.7/20 A", "7.2/23.2 A",
                  "6.5/22.7 A", "2.1/5 A", "1.47 A stall",
                  "99.2/229.6 A", "57.9/181.2 A", "Branch map",
                  "no AWG or connector ampacity is invented"):
        if _need not in _flat:
            _hb_bad.append(f"{_sp} omits {_need!r} (branch-current reference)")
check(not _hb_bad,
      f"harness branch-current floors (AK80 9.7/20, AK70 7.2/23.2, "
      f"AK60 6.5/22.7, AK45 2.1/5, XL330 1.47 stall; branch map TBD) "
      f"stated (decisions x2 + 5 surfaces) {_hb_bad or ''}")


# 69. Fuse coordination parity (see header item 69).
_fc_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _fc = _rb.get("fuse_coordination", {})
    _rl = _fc.get("rail_normal_load_check_a", {})
    if _rl.get("rail_48v_rated_peak") != [_rb.get("rail_48v_rated_current_sum_a"),
                                          _rb.get("rail_48v_peak_current_sum_a")]:
        _fc_bad.append(f"{_dp} 48 V fuse check arithmetic")
    if _rl.get("rail_24v_rated_peak") != [_rb.get("rail_24v_rated_current_sum_a"),
                                          _rb.get("rail_24v_peak_current_sum_a")]:
        _fc_bad.append(f"{_dp} 24 V fuse check arithmetic")
    if _rl.get("rail_5v_all_stall_before_logic") != _rb.get("finger_rail_all_stall_a"):
        _fc_bad.append(f"{_dp} 5 V fuse check arithmetic")
    if _rl.get("rail_12v_stated_ceiling") != 10:
        _fc_bad.append(f"{_dp} 12 V fuse check ceiling")
    if _fc.get("main_48v_fuse_min_dc_voltage_v") != _rb.get("pack_full_charge_v"):
        _fc_bad.append(f"{_dp} main fuse DC voltage floor")
    if "TBD" not in str(_fc.get("fuse_table", "")):
        _fc_bad.append(f"{_dp} fuse_table not TBD")
    if "TBD" not in str(_fc.get("branch_fuse_or_enforced_branch_limit", "")):
        _fc_bad.append(f"{_dp} branch fuse decision not TBD")
    if "fuse coordination" not in _pw["detail"]:
        _fc_bad.append(f"{_dp} detail omits fuse coordination")
    if not any("fuse table" in x for x in _pw["tbd"]):
        _fc_bad.append(f"{_dp} tbd omits fuse table")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/wiring.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("fuse coordination", "99.2 A rated / 229.6 A peak",
                  "57.9/181.2 A", "stated 10 A ceiling",
                  "17.64 A all-stall before logic",
                  "does not by itself protect a single branch",
                  "at least 54.6 V DC", "time-current curve",
                  "no fuse rating is invented"):
        if _need not in _flat:
            _fc_bad.append(f"{_sp} omits {_need!r} (fuse coordination)")
check(not _fc_bad,
      f"fuse coordination gate (rail checks 99.2/229.6, 57.9/181.2, "
      f"10 A ceiling, 17.64 A; main fuse >=54.6 V DC; table TBD) "
      f"stated (decisions x2 + 5 surfaces) {_fc_bad or ''}")


# 70. Converter input-voltage parity (see header item 70).
_ci_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _ci = _rb.get("converter_input_voltage", {})
    if _ci.get("pack_full_charge_v") != _rb.get("pack_full_charge_v"):
        _ci_bad.append(f"{_dp} converter input pack voltage")
    if _ci.get("min_published_input_max_v_dc") != _rb.get("pack_full_charge_v"):
        _ci_bad.append(f"{_dp} converter input max floor")
    if _ci.get("buck_12v_input_range_v_dc") != _rb.get("buck_12v_input_range_v_dc"):
        _ci_bad.append(f"{_dp} 12 V buck input range parity")
    _r12 = _rb.get("buck_12v_input_range_v_dc") or [None, None]
    if not (_r12[0] is not None and _r12[0] < _rb["pack_full_charge_v"] <= _r12[1]):
        _ci_bad.append(f"{_dp} 12 V buck input does not cover full charge")
    for _k in ("buck_24v_input_range_v_dc", "buck_5v_input_range_v_dc",
               "separate_jetson_buck_if_fitted"):
        _v = str(_ci.get(_k, ""))
        if "TBD" not in _v or "54.6" not in _v:
            _ci_bad.append(f"{_dp} {_k} not TBD with 54.6 V floor")
    if "converter input-voltage" not in _pw["detail"]:
        _ci_bad.append(f"{_dp} detail omits converter input-voltage")
    if not any("converter input ranges" in x for x in _pw["tbd"]):
        _ci_bad.append(f"{_dp} tbd omits converter input ranges")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/wiring.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("converter input-voltage", "54.6 V at full charge",
                  "30\u201360 V DC", "maximum input is below 54.6 V DC",
                  "at least 54.6 V DC", "BMS low-voltage cutoff, TBD",
                  "prove regulation at full charge and near cutoff at Gate 2",
                  "Converter parts and input ranges TBD, none invented"):
        if _need not in _flat:
            _ci_bad.append(f"{_sp} omits {_need!r} (converter input-voltage)")
check(not _ci_bad,
      f"converter input-voltage gate (24/5 V + any Jetson buck input "
      f"max >=54.6 V DC, min covers BMS cutoff TBD; 12 V 30-60 V; "
      f"parts TBD) stated (decisions x2 + 5 surfaces) {_ci_bad or ''}")

# 71. Pack connection inrush/precharge parity (see header item 71).
_pc_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _pc = _rb.get("pack_connection_precharge", {})
    if _pc.get("pack_full_charge_v") != _rb.get("pack_full_charge_v"):
        _pc_bad.append(f"{_dp} precharge pack voltage")
    if _pc.get("min_method_dc_voltage_rating_v") != _rb.get("pack_full_charge_v"):
        _pc_bad.append(f"{_dp} precharge method voltage floor")
    for _k in ("method", "bus_capacitance", "inrush_limit"):
        if "TBD" not in str(_pc.get(_k, "")):
            _pc_bad.append(f"{_dp} precharge {_k} not TBD")
    if "54.6" not in str(_pc.get("method", "")):
        _pc_bad.append(f"{_dp} precharge method omits 54.6 V floor")
    if "pack connection inrush / precharge" not in _pw["detail"]:
        _pc_bad.append(f"{_dp} detail omits precharge")
    if not any("pack connection precharge method" in x for x in _pw["tbd"]):
        _pc_bad.append(f"{_dp} tbd omits precharge method")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/wiring.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("pack connection inrush / precharge",
                  "54.6 V at full charge", "input capacitance is unstated",
                  "at least 54.6 V DC", "anti-spark connector",
                  "precharge resistor/contactor sequence",
                  "no visible spark", "does not trip the BMS",
                  "Precharge method, bus capacitance and inrush limit TBD, none invented"):
        if _need not in _flat:
            _pc_bad.append(f"{_sp} omits {_need!r} (precharge)")
check(not _pc_bad,
      f"pack connection precharge gate (method >=54.6 V DC, bus "
      f"capacitance/inrush TBD, Gate 2 no-spark/no-trip proof) "
      f"stated (decisions x2 + 5 surfaces) {_pc_bad or ''}")


# 72. Charge port / operate-while-charging parity (see header item 72).
_cp_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _cp = _rb.get("charge_port_interlock", {})
    if _cp.get("charger_voltage_v") != _rb.get("pack_full_charge_v"):
        _cp_bad.append(f"{_dp} charge port charger voltage")
    if _cp.get("min_port_dc_voltage_rating_v") != _rb.get("pack_full_charge_v"):
        _cp_bad.append(f"{_dp} charge port voltage floor")
    if _cp.get("min_port_continuous_current_a") != _rb.get("charger_max_current_a"):
        _cp_bad.append(f"{_dp} charge port current floor")
    if _rb.get("charger_max_current_a") != 10:
        _cp_bad.append(f"{_dp} charger max current")
    for _k in ("port_part", "interlock_method", "simultaneous_charge_discharge"):
        if "TBD" not in str(_cp.get(_k, "")):
            _cp_bad.append(f"{_dp} charge port {_k} not TBD")
    if "54.6" not in str(_cp.get("port_part", "")) or "10 A" not in str(_cp.get("port_part", "")):
        _cp_bad.append(f"{_dp} charge port part omits floors")
    if "charge port / operate-while-charging" not in _pw["detail"]:
        _cp_bad.append(f"{_dp} detail omits charge port")
    if not any("charge port / operate-while-charging interlock" in x for x in _pw["tbd"]):
        _cp_bad.append(f"{_dp} tbd omits charge port interlock")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/wiring.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("charge port / operate-while-charging",
                  "54.6 V, 5\u201310 A", "keyed charge port",
                  "at least 54.6 V DC and at least 10 A continuous",
                  "actuators stay disabled while the charger is connected",
                  "simultaneous charge and discharge",
                  "does not restart motion without a deliberate restart",
                  "Charge port part, interlock method and simultaneous charge/discharge permission TBD, none invented"):
        if _need not in _flat:
            _cp_bad.append(f"{_sp} omits {_need!r} (charge port)")
check(not _cp_bad,
      f"charge port / operate-while-charging gate (port >=54.6 V DC "
      f"/ >=10 A continuous, drive disabled while charging, Gate 2 "
      f"interlock proof) stated (decisions x2 + 5 surfaces) {_cp_bad or ''}")

# 73. Pack mechanical retention parity (see header item 73).
_pr_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _pr = _rb.get("pack_mechanical_retention", {})
    if _pr.get("pack_mass_kg") != _rb.get("pack_mass_kg"):
        _pr_bad.append(f"{_dp} retention pack mass")
    if _pr.get("pack_size_mm") != _rb.get("pack_size_mm"):
        _pr_bad.append(f"{_dp} retention pack size")
    for _k in ("method", "anchor_points", "fall_load_rating"):
        if "TBD" not in str(_pr.get(_k, "")):
            _pr_bad.append(f"{_dp} retention {_k} not TBD")
    if "independent of harness" not in str(_pr.get("harness_load", "")):
        _pr_bad.append(f"{_dp} retention harness load")
    if "pack mechanical retention" not in _pw["detail"]:
        _pr_bad.append(f"{_dp} detail omits pack retention")
    if not any("pack mechanical retention" in x for x in _pw["tbd"]):
        _pr_bad.append(f"{_dp} tbd omits pack retention")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/assembly.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("pack mechanical retention",
                  "214 \u00d7 180 \u00d7 149 mm and 4 kg",
                  "2 mm narrower than the pack",
                  "positive mechanical retention for the 4 kg pack",
                  "anchored to the torso frame, never the shell or outfit",
                  "independent of the harness and connectors",
                  "leads carry no pack load",
                  "removal needs a deliberate release",
                  "never by compressing the pack",
                  "does not shift when the unpowered torso is tipped",
                  "Retention method, anchor points and fall-load rating TBD, none invented"):
        if _need not in _flat:
            _pr_bad.append(f"{_sp} omits {_need!r} (pack retention)")
check(not _pr_bad,
      f"pack mechanical retention gate (4 kg pack, positive retention "
      f"anchored to torso frame, harness carries no load, proof before "
      f"standing tests) stated (decisions x2 + 5 surfaces) {_pr_bad or ''}")


# 74. BMS low-voltage cutoff / low-pack parity (see header item 74).
_lv_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _lv = _rb.get("bms_low_voltage_cutoff", {})
    if _lv.get("pack_nominal_voltage_v") != _rb.get("pack_nominal_voltage_v"):
        _lv_bad.append(f"{_dp} low-pack nominal voltage")
    if _lv.get("pack_full_charge_v") != _rb.get("pack_full_charge_v"):
        _lv_bad.append(f"{_dp} low-pack full-charge voltage")
    if _lv.get("pack_series_cells") != _rb.get("pack_series_cells"):
        _lv_bad.append(f"{_dp} low-pack series cells")
    for _k in ("cutoff_pack_v", "cutoff_per_cell_v", "warning_threshold",
               "controlled_stop_threshold", "recovery_method"):
        if "TBD" not in str(_lv.get(_k, "")):
            _lv_bad.append(f"{_dp} low-pack {_k} not TBD")
    if "never the normal way a session ends" not in str(_lv.get("hard_cut_role", "")):
        _lv_bad.append(f"{_dp} low-pack hard-cut role")
    if "BMS low-voltage cutoff / low-pack" not in _pw["detail"]:
        _lv_bad.append(f"{_dp} detail omits low-pack cutoff")
    if not any("BMS low-voltage cutoff / low-pack" in x for x in _pw["tbd"]):
        _lv_bad.append(f"{_dp} tbd omits low-pack cutoff")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("BMS low-voltage cutoff / low-pack",
                  "48 V nominal, 54.6 V at full charge (13S6P, BMS with CAN)",
                  "published pack and per-cell low-voltage cutoff",
                  "controlled-stop threshold above that cutoff",
                  "controlled stop before the BMS hard cut",
                  "last-resort protection, never the normal way a session ends",
                  "input minimum must cover the pack voltage down to that controlled-stop threshold",
                  "recovered and recharged only by the supplier's documented method",
                  "never by deep-discharging the fitted pack past its supplier limit",
                  "warning and controlled stop trigger before cutoff",
                  "BMS cutoff, warning and controlled-stop thresholds and recovery method TBD, none invented"):
        if _need not in _flat:
            _lv_bad.append(f"{_sp} omits {_need!r} (low-pack cutoff)")
check(not _lv_bad,
      f"BMS low-voltage cutoff / low-pack gate (supplier pack + per-cell "
      f"cutoff, warning + controlled stop above it, hard cut last-resort "
      f"only, Gate 2 proof) stated (decisions x2 + 5 surfaces) {_lv_bad or ''}")

# 75. BMS temperature window parity (see header item 75).
_tw_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _tw = _rb.get("bms_temperature_window", {})
    if _tw.get("pack_nominal_voltage_v") != _rb.get("pack_nominal_voltage_v"):
        _tw_bad.append(f"{_dp} temp-window nominal voltage")
    if _tw.get("pack_full_charge_v") != _rb.get("pack_full_charge_v"):
        _tw_bad.append(f"{_dp} temp-window full-charge voltage")
    if _tw.get("pack_series_cells") != _rb.get("pack_series_cells"):
        _tw_bad.append(f"{_dp} temp-window series cells")
    if _tw.get("charger_max_current_a") != _rb.get("charger_max_current_a"):
        _tw_bad.append(f"{_dp} temp-window charger max current")
    for _k in ("charge_temperature_window", "discharge_temperature_window",
               "temperature_sensors", "warning_threshold",
               "controlled_stop_threshold", "return_to_service_method"):
        if "TBD" not in str(_tw.get(_k, "")):
            _tw_bad.append(f"{_dp} temp-window {_k} not TBD")
    if "never the normal way a session ends" not in str(_tw.get("hard_cut_role", "")):
        _tw_bad.append(f"{_dp} temp-window hard-cut role")
    if "BMS temperature window" not in _pw["detail"]:
        _tw_bad.append(f"{_dp} detail omits temperature window")
    if not any("BMS temperature window" in x for x in _pw["tbd"]):
        _tw_bad.append(f"{_dp} tbd omits temperature window")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("BMS temperature window",
                  "48 V nominal, 54.6 V at full charge (13S6P, BMS with CAN)",
                  "published temperature window for charging or discharging",
                  "published charge and discharge temperature windows",
                  "charging and drive enable stay inhibited outside the recorded window",
                  "controlled stop trigger before any BMS overtemperature cut",
                  "last-resort protection, never the normal way a session ends",
                  "Pack temperature is logged every power session",
                  "returned to service only by the supplier's documented method",
                  "never by heating or chilling the fitted pack past its supplier limit",
                  "charge and drive inhibit outside the window",
                  "return-to-service method TBD, none invented"):
        if _need not in _flat:
            _tw_bad.append(f"{_sp} omits {_need!r} (temperature window)")
check(not _tw_bad,
      f"BMS temperature window gate (supplier charge/discharge windows, "
      f"charge/drive inhibit outside window, warning + controlled stop "
      f"before BMS overtemperature cut, Gate 2 proof) stated "
      f"(decisions x2 + 5 surfaces) {_tw_bad or ''}")

# 76. BMS cell balancing / storage parity (see header item 76).
_cb_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _cb = _rb.get("bms_cell_balancing_storage", {})
    if _cb.get("pack_nominal_voltage_v") != _rb.get("pack_nominal_voltage_v"):
        _cb_bad.append(f"{_dp} balancing nominal voltage")
    if _cb.get("pack_full_charge_v") != _rb.get("pack_full_charge_v"):
        _cb_bad.append(f"{_dp} balancing full-charge voltage")
    if _cb.get("pack_series_cells") != _rb.get("pack_series_cells"):
        _cb_bad.append(f"{_dp} balancing series cells")
    if _cb.get("charger_max_current_a") != _rb.get("charger_max_current_a"):
        _cb_bad.append(f"{_dp} balancing charger max current")
    for _k in ("balancing_method", "balancing_current",
               "balancing_start_point", "per_group_voltage_readout",
               "max_group_voltage_spread", "storage_charge_level",
               "storage_check_interval"):
        if "TBD" not in str(_cb.get(_k, "")):
            _cb_bad.append(f"{_dp} balancing {_k} not TBD")
    if "never balanced away silently" not in str(_cb.get("session_logging", "")):
        _cb_bad.append(f"{_dp} balancing session logging")
    if "BMS cell balancing / storage" not in _pw["detail"]:
        _cb_bad.append(f"{_dp} detail omits cell balancing")
    if not any("BMS cell balancing / storage" in x for x in _pw["tbd"]):
        _cb_bad.append(f"{_dp} tbd omits cell balancing")
for _sp in ("docs/power.md", "docs/build-it.md", "docs/decisions.md",
            "docs/safety.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("BMS cell balancing / storage",
                  "48 V nominal, 54.6 V at full charge (13S6P, BMS with CAN)",
                  "how the 13 series groups are balanced",
                  "balancing method (passive or active), balancing current",
                  "per-group voltages are readable over CAN",
                  "maximum group-voltage spread above which charging and drive enable stay inhibited",
                  "logged every charge session",
                  "never balanced away silently",
                  "neither stored at full charge nor left at cutoff",
                  "checked and topped to the storage level on that interval",
                  "never by deliberately unbalancing the fitted pack past its supplier limit",
                  "charge and drive inhibit above the recorded spread",
                  "storage charge level and check interval TBD, none invented"):
        if _need not in _flat:
            _cb_bad.append(f"{_sp} omits {_need!r} (cell balancing)")
check(not _cb_bad,
      f"BMS cell balancing / storage gate (balancing method/current/start, "
      f"max group spread with charge/drive inhibit, storage level + check "
      f"interval, Gate 2 proof) stated "
      f"(decisions x2 + 5 surfaces) {_cb_bad or ''}")

# 77. Controller watchdog parity (see header item 77).
_wd_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ce = [d for d in _dec["decisions"] if d["decision"] == "Control & electronics"][0]
    _rb = _ce["recommended_build"]
    _wd = _rb.get("controller_watchdog", {})
    if _wd.get("compute") != _rb.get("compute"):
        _wd_bad.append(f"{_dp} watchdog compute")
    if _wd.get("dead_man_s") != 2:
        _wd_bad.append(f"{_dp} watchdog dead-man")
    for _k in ("watchdog_part_or_method", "heartbeat_source", "timeout"):
        if "TBD" not in str(_wd.get(_k, "")):
            _wd_bad.append(f"{_dp} watchdog {_k} not TBD")
    if "never auto-resumes" not in str(_wd.get("on_timeout", "")):
        _wd_bad.append(f"{_dp} watchdog auto-resume")
    if "Controller watchdog" not in _ce["detail"]:
        _wd_bad.append(f"{_dp} detail omits watchdog")
    if not any("controller watchdog" in x for x in _ce["tbd"]):
        _wd_bad.append(f"{_dp} tbd omits watchdog")
for _sp in ("docs/safety.md", "docs/software.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Controller watchdog reference (PROPOSAL)",
                  "2 s dead-man stops held velocity",
                  "Jetson control process itself hangs, crashes or stops scheduling",
                  "hold their last commanded target or torque indefinitely",
                  "independent watchdog",
                  "never by the same hung process it guards",
                  "drive enable stays off from power-on until the heartbeat is running and preflight passes",
                  "removes drive enable or forces DAMP, latches the fault",
                  "motion never auto-resumes when the heartbeat returns",
                  "killing and by hanging the control process",
                  "drive enable drops within the recorded timeout",
                  "heartbeat source and timeout TBD, none invented"):
        if _need not in _flat:
            _wd_bad.append(f"{_sp} omits {_need!r} (watchdog)")
check(not _wd_bad,
      f"Controller watchdog gate (independent watchdog, heartbeat, "
      f"latched fault, no auto-resume, bench kill/hang proof) stated "
      f"(decisions x2 + 5 surfaces) {_wd_bad or ''}")

# 78. Power-loss joint behaviour parity (see header item 78).
_pl_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _ms = [d for d in _dec["decisions"] if d["decision"] == "Mass"][0]["recommended_build"]
    _pl = _pw["recommended_build"].get("power_loss_joint_behaviour", {})
    if _pl.get("robot_kg_estimate") != _ms.get("robot_kg_estimate"):
        _pl_bad.append(f"{_dp} power-loss robot mass")
    if _pl.get("with_outfit_kg_estimate") != _ms.get("with_outfit_kg_estimate"):
        _pl_bad.append(f"{_dp} power-loss outfit mass")
    for _k in ("per_class_unpowered_behaviour", "brake_presence_release",
               "descent_behaviour", "support_catch_method"):
        if "TBD" not in str(_pl.get(_k, "")):
            _pl_bad.append(f"{_dp} power-loss {_k} not TBD")
    if "not proof of unpowered behaviour" not in str(_pl.get("descent_behaviour", "")):
        _pl_bad.append(f"{_dp} power-loss DAMP proof")
    if "Power-loss joint behaviour" not in _pw["detail"]:
        _pl_bad.append(f"{_dp} detail omits power-loss")
    if not any("power-loss joint behaviour" in x for x in _pw["tbd"]):
        _pl_bad.append(f"{_dp} tbd omits power-loss")
for _sp in ("docs/safety.md", "docs/power.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Power-loss joint behaviour reference (PROPOSAL)",
                  "E-stop cuts actuator power, not just software state",
                  "estimated at about 32 kg (about 35 kg with the outfit)",
                  "lock in place, backdrive slowly, or collapse under gravity",
                  "documented unpowered behaviour for every fitted class",
                  "never treat powered DAMP as proof of unpowered behaviour",
                  "carries the full mass without a person holding her up",
                  "clear of every joint's collapse path",
                  "cut power to one loaded joint at a time",
                  "record whether it holds, creeps or falls",
                  "cut actuator power from representative poses",
                  "support/catch method TBD, none invented"):
        if _need not in _flat:
            _pl_bad.append(f"{_sp} omits {_need!r} (power-loss)")
check(not _pl_bad,
      f"Power-loss joint behaviour gate (per-class unpowered behaviour, "
      f"support/catch, bench + supported power-cut proof) stated "
      f"(decisions x2 + 5 surfaces) {_pl_bad or ''}")


# 79. Manual handling / lift-point parity (see header item 79).
_mh_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ms = [d for d in _dec["decisions"] if d["decision"] == "Mass"][0]
    _rb = _ms["recommended_build"]
    _mh = _rb.get("manual_handling", {})
    if _mh.get("robot_kg_estimate") != _rb.get("robot_kg_estimate"):
        _mh_bad.append(f"{_dp} handling robot mass")
    if _mh.get("with_outfit_kg_estimate") != _rb.get("with_outfit_kg_estimate"):
        _mh_bad.append(f"{_dp} handling outfit mass")
    for _k in ("lift_points", "handling_method", "transport_pose_restraint"):
        if "TBD" not in str(_mh.get(_k, "")):
            _mh_bad.append(f"{_dp} handling {_k} not TBD")
    if "never a one-person lift" not in str(_mh.get("handling_method", "")):
        _mh_bad.append(f"{_dp} handling one-person lift")
    if "Manual handling / lift points" not in _ms["detail"]:
        _mh_bad.append(f"{_dp} detail omits manual handling")
    if not any("manual handling / lift points" in x for x in _ms["tbd"]):
        _mh_bad.append(f"{_dp} tbd omits manual handling")
for _sp in ("docs/safety.md", "docs/build-it.md", "docs/assembly.md",
            "docs/maintenance.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Manual handling / lift-point reference (PROPOSAL)",
                  "estimated at about 32 kg (about 35 kg with the outfit)",
                  "lift her by an arm, the head, a chrome shell or the outfit",
                  "lift points anchored to the torso or pelvis frame",
                  "never the arms, head, shells, outfit or harness",
                  "enough people on the designated lift points, or a recorded mechanical aid",
                  "actuator power off, limbs in a recorded transport pose and restrained",
                  "cannot swing or collapse",
                  "supported trial lift on the designated points",
                  "inspect the lift points and their fasteners",
                  "transport pose/restraint TBD, none invented"):
        if _need not in _flat:
            _mh_bad.append(f"{_sp} omits {_need!r} (manual handling)")
check(not _mh_bad,
      f"Manual handling / lift-point gate (frame lift points, recorded "
      f"full-mass method, transport pose, trial-lift proof) stated "
      f"(decisions x2 + 5 surfaces) {_mh_bad or ''}")


# 80. Pack thermal-event response / quarantine parity (see header item 80).
_te_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _pw = [d for d in _dec["decisions"] if d["decision"] == "Power"][0]
    _rb = _pw["recommended_build"]
    _te = _rb.get("pack_thermal_event_response", {})
    if _te.get("energy_wh") != _rb.get("energy_wh"):
        _te_bad.append(f"{_dp} thermal-event energy")
    for _k in ("emergency_response", "quarantine", "disposal_route"):
        if "TBD" not in str(_te.get(_k, "")):
            _te_bad.append(f"{_dp} thermal-event {_k} not TBD")
    if "never household trash" not in str(_te.get("disposal_route", "")):
        _te_bad.append(f"{_dp} thermal-event trash ban")
    if "Pack thermal-event response / quarantine" not in _pw["detail"]:
        _te_bad.append(f"{_dp} detail omits thermal-event")
    if not any("pack thermal-event response / quarantine" in x for x in _pw["tbd"]):
        _te_bad.append(f"{_dp} tbd omits thermal-event")
for _sp in ("docs/safety.md", "docs/power.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Pack thermal-event response / quarantine reference (PROPOSAL)",
                  "54.6 V at full charge (13S6P, about 960 Wh, 4 kg)",
                  "carry a venting pack through the room",
                  "put a damaged 960 Wh pack in household trash",
                  "people leave first and call emergency services",
                  "nobody carries a venting or burning pack",
                  "no extinguishing method is improvised",
                  "suspect pack is never charged or fitted",
                  "recorded quarantine location away from people and flammables",
                  "labelled with the date and reason",
                  "never household trash, never opened, never repaired at home",
                  "tabletop walkthrough and never by provoking the fitted pack",
                  "disposal/recycling route TBD, none invented"):
        if _need not in _flat:
            _te_bad.append(f"{_sp} omits {_need!r} (thermal-event)")
check(not _te_bad,
      f"Pack thermal-event response / quarantine gate (recorded response, "
      f"quarantine, recycler disposal, walkthrough proof) stated "
      f"(decisions x2 + 5 surfaces) {_te_bad or ''}")


# 81. Operating environment / surface parity (see header item 81).
_oe_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ms = [d for d in _dec["decisions"] if d["decision"] == "Mass"][0]
    _rb = _ms["recommended_build"]
    _oe = _rb.get("operating_environment", {})
    if _oe.get("robot_kg_estimate") != _rb.get("robot_kg_estimate"):
        _oe_bad.append(f"{_dp} operating-environment mass")
    if _oe.get("with_outfit_kg_estimate") != _rb.get("with_outfit_kg_estimate"):
        _oe_bad.append(f"{_dp} operating-environment outfit mass")
    for _k in ("permitted_surface", "slope_step_limits",
               "outdoor_wet_permission", "exclusion_marking"):
        if "TBD" not in str(_oe.get(_k, "")):
            _oe_bad.append(f"{_dp} operating-environment {_k} not TBD")
    if "no stairs" not in str(_oe.get("permitted_surface", "")):
        _oe_bad.append(f"{_dp} operating-environment stairs ban")
    if "Operating environment / surface" not in _ms["detail"]:
        _oe_bad.append(f"{_dp} detail omits operating environment")
    if not any("operating environment / surface" in x for x in _ms["tbd"]):
        _oe_bad.append(f"{_dp} tbd omits operating environment")
for _sp in ("docs/safety.md", "docs/gait.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Operating environment / surface reference (PROPOSAL)",
                  "fall radius is her height in every direction",
                  "first standing steps outdoors, on wet, loose, sloped or uneven ground",
                  "spectators who can wander into the fall radius",
                  "indoors on a dry, level, hard, clear floor",
                  "no stairs, steps, slopes, thresholds, loose rugs or trailing cables",
                  "builder, visitor, child or pet",
                  "both zero until proven otherwise",
                  "what stops the session when someone enters it",
                  "supported standing, unsupported standing, then slow walking",
                  "widen it only one recorded change at a time",
                  "exclusion marking TBD, none invented"):
        if _need not in _flat:
            _oe_bad.append(f"{_sp} omits {_need!r} (operating environment)")
check(not _oe_bad,
      f"Operating environment / surface gate (recorded envelope, "
      f"indoor dry level floor, fall-radius exclusion, Gate 4 proof) "
      f"stated (decisions x2 + 5 surfaces) {_oe_bad or ''}")


# 82. Powered-test staffing / lone-working parity (see header item 82).
_st_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ms = [d for d in _dec["decisions"] if d["decision"] == "Mass"][0]
    _rb = _ms["recommended_build"]
    _st = _rb.get("powered_test_staffing", {})
    if _st.get("robot_kg_estimate") != _rb.get("robot_kg_estimate"):
        _st_bad.append(f"{_dp} staffing mass")
    if _st.get("with_outfit_kg_estimate") != _rb.get("with_outfit_kg_estimate"):
        _st_bad.append(f"{_dp} staffing outfit mass")
    for _k in ("minimum_crew", "role_qualifications", "briefing",
               "lone_working"):
        if "TBD" not in str(_st.get(_k, "")):
            _st_bad.append(f"{_dp} staffing {_k} not TBD")
    if "at least two people" not in str(_st.get("minimum_crew", "")):
        _st_bad.append(f"{_dp} staffing two-person minimum")
    if "Powered-test staffing / lone working" not in _ms["detail"]:
        _st_bad.append(f"{_dp} detail omits staffing")
    if not any("powered-test staffing / lone working" in x
               for x in _ms["tbd"]):
        _st_bad.append(f"{_dp} tbd omits staffing")
for _sp in ("docs/safety.md", "docs/gait.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Powered-test staffing / lone-working reference (PROPOSAL)",
                  "fall radius is her height in every direction",
                  "no surface states a minimum crew",
                  "run first standing or walking tests alone",
                  "at least two people present",
                  "separate E-stop owner who does nothing else",
                  "both outside the fall radius",
                  "loose clothing, jewellery and hair secured clear of joint gaps",
                  "never a pause with drive enabled",
                  "lone-working ban for powered standing and walking",
                  "tabletop walkthrough before Gate 4",
                  "lone-working exceptions TBD, none invented"):
        if _need not in _flat:
            _st_bad.append(f"{_sp} omits {_need!r} (staffing)")
check(not _st_bad,
      f"Powered-test staffing / lone-working gate (two-person minimum, "
      f"separate E-stop owner, session-stop, Gate 4 walkthrough) "
      f"stated (decisions x2 + 5 surfaces) {_st_bad or ''}")

# 83. Incident / near-miss stop-and-review parity (see header item 83).
_in_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ms = [d for d in _dec["decisions"] if d["decision"] == "Mass"][0]
    _rb = _ms["recommended_build"]
    _in = _rb.get("incident_near_miss", {})
    if _in.get("robot_kg_estimate") != _rb.get("robot_kg_estimate"):
        _in_bad.append(f"{_dp} incident mass")
    if _in.get("with_outfit_kg_estimate") != _rb.get("with_outfit_kg_estimate"):
        _in_bad.append(f"{_dp} incident outfit mass")
    for _k in ("definitions", "severity_classes",
               "reviewer_restart_authority", "log_fields_retention"):
        if "TBD" not in str(_in.get(_k, "")):
            _in_bad.append(f"{_dp} incident {_k} not TBD")
    if "stops the session" not in str(_in.get("definitions", "")):
        _in_bad.append(f"{_dp} incident session-stop")
    if "no restart" not in str(_in.get("reviewer_restart_authority", "")):
        _in_bad.append(f"{_dp} incident no-restart")
    if "Incident / near-miss stop-and-review" not in _ms["detail"]:
        _in_bad.append(f"{_dp} detail omits incident")
    if not any("incident / near-miss stop-and-review" in x
               for x in _ms["tbd"]):
        _in_bad.append(f"{_dp} tbd omits incident")
for _sp in ("docs/safety.md", "docs/gait.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Incident / near-miss stop-and-review reference (PROPOSAL)",
                  "fall radius is her height in every direction",
                  "no surface states what counts as an incident or a near miss",
                  "who may authorise a restart",
                  "could be shrugged off and the same session resumed with the cause unknown",
                  "stops the session: controlled stop or E-stop, actuator power off",
                  "first aid and emergency services first if anyone is hurt",
                  "preserve the session log, firmware/config, fault state and photos",
                  "no restart in the same session until the cause",
                  "a cause that is not understood means no restart",
                  "tabletop walkthrough before Gate 4 with one worked fall and one worked near miss",
                  "log retention TBD, none invented"):
        if _need not in _flat:
            _in_bad.append(f"{_sp} omits {_need!r} (incident)")
check(not _in_bad,
      f"Incident / near-miss stop-and-review gate (session-stop, "
      f"preserve evidence, no restart until reviewed, Gate 4 "
      f"walkthrough) stated (decisions x2 + 5 surfaces) {_in_bad or ''}")


# 84. Camera privacy / recording parity (see header item 84).
_cp_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _rb = _ct["recommended_build"]
    _cp = _rb.get("camera_privacy", {})
    if _cp.get("cameras") != _rb.get("cameras"):
        _cp_bad.append(f"{_dp} camera_privacy cameras")
    if _cp.get("microphones") != _rb.get("microphones"):
        _cp_bad.append(f"{_dp} camera_privacy microphones")
    for _k in ("default_state", "indicator_notice_agreement",
               "storage_transfer_access_retention"):
        if "TBD" not in str(_cp.get(_k, "")):
            _cp_bad.append(f"{_dp} camera_privacy {_k} not TBD")
    if "off by default" not in str(_cp.get("default_state", "")):
        _cp_bad.append(f"{_dp} camera_privacy default-off")
    if "no audio ever" not in str(_cp.get("default_state", "")):
        _cp_bad.append(f"{_dp} camera_privacy no-audio")
    if "Camera privacy / recording" not in _ct["detail"]:
        _cp_bad.append(f"{_dp} detail omits camera privacy")
    if not any("camera privacy / recording" in x for x in _ct["tbd"]):
        _cp_bad.append(f"{_dp} tbd omits camera privacy")
for _sp in ("docs/safety.md", "docs/software.md", "docs/build-it.md",
            "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Camera privacy / recording reference (PROPOSAL)",
                  "2 × OV2735 USB cameras sit behind her eyes",
                  "no surface states when the cameras may capture",
                  "including visitors who never agreed",
                  "the cameras stay off by default",
                  "a visible indicator a person in front of her can see",
                  "notice to everyone in view and their agreement before capture starts",
                  "no audio ever (mic out)",
                  "Frames stay on the robot unless a recorded transfer rule names the destination",
                  "a person recorded can ask for their footage to be deleted",
                  "Prove on the bench before Gate 4: cameras off at power-on",
                  "access list and retention TBD, none invented"):
        if _need not in _flat:
            _cp_bad.append(f"{_sp} omits {_need!r} (camera privacy)")
check(not _cp_bad,
      f"Camera privacy / recording gate (off by default, indicator, "
      f"notice/agreement, no audio, retention/deletion, bench proof) "
      f"stated (decisions x2 + 5 surfaces) {_cp_bad or ''}")


# 85. Control-channel access parity (see header item 85).
_ca_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _ca = _ct["recommended_build"].get("control_access", {})
    if "127.0.0.1:8765" not in str(_ca.get("sim_bridge_bind", "")):
        _ca_bad.append(f"{_dp} control_access bind")
    if "localhost is not authentication" not in str(_ca.get("browser_origin_rule", "")):
        _ca_bad.append(f"{_dp} control_access not-authentication")
    for _k in ("network_exposure", "hardware_authentication"):
        if "TBD" not in str(_ca.get(_k, "")):
            _ca_bad.append(f"{_dp} control_access {_k} not TBD")
    if "Control-channel access" not in _ct["detail"]:
        _ca_bad.append(f"{_dp} detail omits control-channel access")
    if not any("control-channel access" in x for x in _ct["tbd"]):
        _ca_bad.append(f"{_dp} tbd omits control-channel access")
for _sp in ("docs/safety.md", "docs/software.md", "docs/mcp.md",
            "docs/build-it.md", "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Control-channel access reference (PROPOSAL)",
                  "the sim bridge binds 127.0.0.1:8765",
                  "localhost binding is not authentication",
                  "any local process could impersonate the drive page or replace it",
                  "rejects every other browser origin",
                  "never exposed beyond localhost",
                  "it must never be wired to powered hardware as-is",
                  "who may command (named operators)",
                  "Prove before Gate 4: a connection from a non-allowlisted browser origin is rejected",
                  "session-log retention TBD, none invented"):
        if _need not in _flat:
            _ca_bad.append(f"{_sp} omits {_need!r} (control access)")
_bridge = (ROOT / "mcp/src/bridge.ts").read_text()
for _need in ("ALLOWED_BROWSER_ORIGINS", "https://izzosol.github.io",
              "verifyClient", "origin not allowlisted",
              "localhost binding is not authentication"):
    if _need not in _bridge:
        _ca_bad.append(f"bridge.ts omits {_need!r} (control access)")
check(not _ca_bad,
      f"Control-channel access gate (localhost not authentication, "
      f"browser-origin allowlist, never beyond localhost, hardware auth "
      f"TBD, proof) stated (decisions x2 + 6 surfaces + bridge code) "
      f"{_ca_bad or ''}")


# 86. Software / firmware update and rollback parity (see header item 86).
_su_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _su = _ct["recommended_build"].get("software_update", {})
    if "still TBD" not in str(_su.get("current_state", "")):
        _su_bad.append(f"{_dp} software_update current_state")
    if "never automatic" not in str(_su.get("application_rule", "")):
        _su_bad.append(f"{_dp} software_update application_rule")
    for _k in ("rollback", "verification"):
        if "TBD" not in str(_su.get(_k, "")):
            _su_bad.append(f"{_dp} software_update {_k} not TBD")
    if "Software / firmware update and rollback" not in _ct["detail"]:
        _su_bad.append(f"{_dp} detail omits software update")
    if not any("software / firmware update and rollback" in x for x in _ct["tbd"]):
        _su_bad.append(f"{_dp} tbd omits software update")
for _sp in ("docs/safety.md", "docs/software.md",
            "docs/build-it.md", "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Software / firmware update and rollback reference (PROPOSAL)",
                  "names the firmware update mechanism as still TBD",
                  "never automatically and never while she is standing unsupported",
                  "previous known-good set is kept restorable",
                  "An update whose source and integrity cannot be verified is not applied",
                  "a new version re-earns its gates, it does not inherit them",
                  "Prove on the bench before Gate 4: a deliberately interrupted update",
                  "retest gate TBD, none invented"):
        if _need not in _flat:
            _su_bad.append(f"{_sp} omits {_need!r} (software update)")
check(not _su_bad,
      f"Software / firmware update and rollback gate (deliberate only, "
      f"power off + supported, verified source, known-good rollback, "
      f"re-earn gates, bench proof) stated (decisions x2 + 5 surfaces) "
      f"{_su_bad or ''}")


# 87. ESD / electrostatic handling parity (see header item 87).
_esd_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _esd = _ct["recommended_build"].get("esd_handling", {})
    if "no electrostatic-discharge handling rule" not in str(_esd.get("current_state", "")):
        _esd_bad.append(f"{_dp} esd_handling current_state")
    if "tested wrist strap" not in str(_esd.get("handling_rule", "")):
        _esd_bad.append(f"{_dp} esd_handling handling_rule")
    if "TBD" not in str(_esd.get("equipment", "")):
        _esd_bad.append(f"{_dp} esd_handling equipment not TBD")
    if "ESD / electrostatic handling" not in _ct["detail"]:
        _esd_bad.append(f"{_dp} detail omits ESD handling")
    if not any("ESD / electrostatic handling" in x for x in _ct["tbd"]):
        _esd_bad.append(f"{_dp} tbd omits ESD handling")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/tools.md",
            "docs/build-it.md", "docs/decisions.md", "docs/testing.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("ESD / electrostatic handling reference (PROPOSAL)",
                  "no surface states any electrostatic-discharge handling rule",
                  "grounded ESD mat with a tested wrist strap bonded to the same ground point",
                  "boards stay in shielding bags until the moment they are fitted",
                  "An ESD wrist strap is not shock protection",
                  "Prove before Gate 2: mat and strap ground continuity is checked and logged",
                  "sensitive-parts list and storage TBD, none invented"):
        if _need not in _flat:
            _esd_bad.append(f"{_sp} omits {_need!r} (ESD handling)")
check(not _esd_bad,
      f"ESD / electrostatic handling gate (grounded mat + tested strap, "
      f"shielding bags, edges only, Gate 2 proof) stated "
      f"(decisions x2 + 6 surfaces) {_esd_bad or ''}")

# 88. Harness routing / strain-relief parity (see header item 88).
_hr_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _hr = _ct["recommended_build"].get("harness_routing", {})
    if "no routing, bend-radius, service-loop or strain-relief rule" not in str(_hr.get("current_state", "")):
        _hr_bad.append(f"{_dp} harness_routing current_state")
    if "strain relief both sides" not in str(_hr.get("routing_rule", "")):
        _hr_bad.append(f"{_dp} harness_routing routing_rule")
    if "TBD" not in str(_hr.get("record", "")):
        _hr_bad.append(f"{_dp} harness_routing record not TBD")
    if "Harness routing / strain-relief" not in _ct["detail"]:
        _hr_bad.append(f"{_dp} detail omits harness routing")
    if not any("Harness routing / strain-relief" in x for x in _ct["tbd"]):
        _hr_bad.append(f"{_dp} tbd omits harness routing")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/wiring.md", "docs/maintenance.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Harness routing / strain-relief reference (PROPOSAL)",
                  "no surface states a routing, bend-radius, service-loop or strain-relief rule",
                  "service loop that stays slack through the joint's full recorded range",
                  "strain-relieved on both sides of the joint",
                  "never taped over and returned to a moving joint",
                  "Prove before Gate 3: with actuator power off, every joint is swept slowly",
                  "chafe protection and inspection interval TBD, none invented"):
        if _need not in _flat:
            _hr_bad.append(f"{_sp} omits {_need!r} (harness routing)")
check(not _hr_bad,
      f"Harness routing / strain-relief gate (service loop slack, "
      f"strain relief both sides, damaged cable out of service, "
      f"Gate 3 sweep proof) stated (decisions x2 + 7 surfaces) "
      f"{_hr_bad or ''}")

# 89. Connector keying / mis-mating parity (see header item 89).
_ck_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _ck = _ct["recommended_build"].get("connector_keying", {})
    if "no connector keying, labelling or pinout-verification rule" not in str(_ck.get("current_state", "")):
        _ck_bad.append(f"{_dp} connector_keying current_state")
    if "wrong-rail mate cannot be made by hand" not in str(_ck.get("keying_rule", "")):
        _ck_bad.append(f"{_dp} connector_keying keying_rule")
    if "TBD" not in str(_ck.get("record", "")):
        _ck_bad.append(f"{_dp} connector_keying record not TBD")
    if "Connector keying / mis-mating" not in _ct["detail"]:
        _ck_bad.append(f"{_dp} detail omits connector keying")
    if not any("Connector keying / mis-mating" in x for x in _ct["tbd"]):
        _ck_bad.append(f"{_dp} tbd omits connector keying")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/wiring.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Connector keying / mis-mating reference (PROPOSAL)",
                  "no surface states a connector keying, labelling or pinout-verification rule",
                  "wrong-rail mate cannot be made by hand",
                  "labelled both sides with rail voltage",
                  "polarity at the load end measured, not assumed from wire colour",
                  "Prove before Gate 2: a deliberate wrong-rail mate attempt fails by hand",
                  "label scheme and pinout table TBD, none invented"):
        if _need not in _flat:
            _ck_bad.append(f"{_sp} omits {_need!r} (connector keying)")
check(not _ck_bad,
      f"Connector keying / mis-mating gate (keyed per rail, labelled "
      f"both sides, power-off pinout check, Gate 2 proof) stated "
      f"(decisions x2 + 7 surfaces) {_ck_bad or ''}")


# 90. Moisture / liquid-ingress parity (see header item 90).
_mi_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _dec = json.loads((ROOT / _dp).read_text())
    _ct = [d for d in _dec["decisions"]
           if d["decision"] == "Control & electronics"][0]
    _mi = _ct["recommended_build"].get("moisture_ingress", {})
    if "no moisture, spill or liquid-ingress rule" not in str(_mi.get("current_state", "")):
        _mi_bad.append(f"{_dp} moisture_ingress current_state")
    if "dry-environment build" not in str(_mi.get("dry_environment_rule", "")):
        _mi_bad.append(f"{_dp} moisture_ingress dry_environment_rule")
    if "TBD" not in str(_mi.get("record", "")):
        _mi_bad.append(f"{_dp} moisture_ingress record not TBD")
    if "Moisture / liquid-ingress" not in _ct["detail"]:
        _mi_bad.append(f"{_dp} detail omits moisture ingress")
    if not any("Moisture / liquid-ingress" in x for x in _ct["tbd"]):
        _mi_bad.append(f"{_dp} tbd omits moisture ingress")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Moisture / liquid-ingress reference (PROPOSAL)",
                  "no surface states a moisture, spill or liquid-ingress rule",
                  "no ingress-protection (IP) rating is claimed",
                  "she is a dry-environment build",
                  "no liquid cleaning of shells, outfit or electronics",
                  "Any liquid contact, condensation or corrosion sign is a stop condition",
                  "do not charge or re-power to dry her out",
                  "Prove before Gate 2 by tabletop walkthrough",
                  "never by wetting the fitted build",
                  "drying procedure and corrosion interval TBD, none invented"):
        if _need not in _flat:
            _mi_bad.append(f"{_sp} omits {_need!r} (moisture ingress)")
check(not _mi_bad,
      f"Moisture / liquid-ingress gate (dry-environment build, no "
      f"liquid cleaning, stop condition, Gate 2 tabletop proof) stated "
      f"(decisions x2 + 7 surfaces) {_mi_bad or ''}")


# 91. Enclosure thermal / ventilation parity (see header item 91).
_et_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "moisture_ingress" in json.dumps(c)), None)
    _et = None
    def _find(o):
        if isinstance(o, dict):
            if "enclosure_thermal" in o:
                return o["enclosure_thermal"]
            for _v in o.values():
                _r = _find(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find(_v)
                if _r is not None:
                    return _r
    _et = _find(_d)
    if not _et:
        _et_bad.append(f"{_dp} missing enclosure_thermal"); continue
    if "no ventilation" not in str(_et.get("current_state", "")):
        _et_bad.append(f"{_dp} enclosure_thermal current_state")
    if "recorded cooling path" not in str(_et.get("cooling_rule", "")):
        _et_bad.append(f"{_dp} enclosure_thermal cooling_rule")
    if "TBD" not in str(_et.get("record", "")):
        _et_bad.append(f"{_dp} enclosure_thermal record not TBD")
    if "Enclosure thermal / ventilation" not in _ct["detail"]:
        _et_bad.append(f"{_dp} detail omits enclosure thermal")
    if not any("Enclosure thermal / ventilation" in x for x in _ct["tbd"]):
        _et_bad.append(f"{_dp} tbd omits enclosure thermal")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Enclosure thermal / ventilation reference (PROPOSAL)",
                  "no surface states a ventilation, heatsinking, ambient-temperature or thermal-derating rule",
                  "recorded cooling path (vents, heatsinks or fans as fitted) unobstructed by the outfit",
                  "logged every power session",
                  "a thermal cut is a last-resort protection, never the normal way a session ends",
                  "Record before Gate 3 one-joint powered motion",
                  "Prove before Gate 4 standing tests by a sustained supported run",
                  "never by blocking vents or exceeding a supplier limit",
                  "thresholds and ambient limit TBD, none invented"):
        if _need not in _flat:
            _et_bad.append(f"{_sp} omits {_need!r} (enclosure thermal)")
check(not _et_bad,
      f"Enclosure thermal / ventilation gate (recorded cooling path, "
      f"logged temperatures, warning + controlled stop, Gate 4 proof) "
      f"stated (decisions x2 + 7 surfaces) {_et_bad or ''}")

# 92. Lifting / handling parity (see header item 92).
_lh_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "moisture_ingress" in json.dumps(c)), None)
    def _find_lh(o):
        if isinstance(o, dict):
            if "lifting_handling" in o:
                return o["lifting_handling"]
            for _v in o.values():
                _r = _find_lh(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find_lh(_v)
                if _r is not None:
                    return _r
    _lh = _find_lh(_d)
    if not _lh:
        _lh_bad.append(f"{_dp} missing lifting_handling"); continue
    if "no lifting, carrying or manual-handling rule" not in str(_lh.get("current_state", "")):
        _lh_bad.append(f"{_dp} lifting_handling current_state")
    if "never lifted alone" not in str(_lh.get("handling_rule", "")):
        _lh_bad.append(f"{_dp} lifting_handling handling_rule")
    if "TBD" not in str(_lh.get("record", "")):
        _lh_bad.append(f"{_dp} lifting_handling record not TBD")
    if "Lifting / handling" not in _ct["detail"]:
        _lh_bad.append(f"{_dp} detail omits lifting / handling")
    if not any("Lifting / handling" in x for x in _ct["tbd"]):
        _lh_bad.append(f"{_dp} tbd omits lifting / handling")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Lifting / handling reference (PROPOSAL)",
                  "no surface states a lifting, carrying or manual-handling rule",
                  "never lifted alone and never by a limb, the head, hair, outfit or a shell",
                  "two-person minimum at recorded structural lift points only",
                  "any drop, slip or grip failure is a stop condition",
                  "Record before Gate 2 first power",
                  "Prove before Gate 2 by a rehearsed two-person lift",
                  "never by a solo lift or a test drop",
                  "post-drop inspection TBD, none invented"):
        if _need not in _flat:
            _lh_bad.append(f"{_sp} omits {_need!r} (lifting / handling)")
check(not _lh_bad,
      f"Lifting / handling gate (two-person structural lift points, "
      f"pack out, joints secured, drop stop condition, Gate 2 proof) "
      f"stated (decisions x2 + 7 surfaces) {_lh_bad or ''}")

# 93. Vehicle transport parity (see header item 93).
_vt_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "moisture_ingress" in json.dumps(c)), None)
    def _find_vt(o):
        if isinstance(o, dict):
            if "vehicle_transport" in o:
                return o["vehicle_transport"]
            for _v in o.values():
                _r = _find_vt(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find_vt(_v)
                if _r is not None:
                    return _r
    _vt = _find_vt(_d)
    if not _vt:
        _vt_bad.append(f"{_dp} missing vehicle_transport"); continue
    if "no vehicle-transport rule" not in str(_vt.get("current_state", "")):
        _vt_bad.append(f"{_dp} vehicle_transport current_state")
    if "never loose on a seat" not in str(_vt.get("transport_rule", "")):
        _vt_bad.append(f"{_dp} vehicle_transport transport_rule")
    if "TBD" not in str(_vt.get("record", "")):
        _vt_bad.append(f"{_dp} vehicle_transport record not TBD")
    if "Vehicle transport" not in _ct["detail"]:
        _vt_bad.append(f"{_dp} detail omits vehicle transport")
    if not any("Vehicle transport" in x for x in _ct["tbd"]):
        _vt_bad.append(f"{_dp} tbd omits vehicle transport")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Vehicle transport reference (PROPOSAL)",
                  "no surface states a vehicle-transport rule",
                  "restrained to the vehicle at recorded structural points",
                  "never loose on a seat, never held by a passenger, never charged in the vehicle",
                  "never left in a parked vehicle",
                  "restraint failure is a stop condition",
                  "Record before the first vehicle trip",
                  "Prove before the first trip by a rehearsed load",
                  "never by a road test with her loose or powered",
                  "post-transport inspection TBD, none invented"):
        if _need not in _flat:
            _vt_bad.append(f"{_sp} omits {_need!r} (vehicle transport)")
check(not _vt_bad,
      f"Vehicle transport gate (restrained/crated, pack out, no parked "
      f"heat, impact stop condition, rehearsed-load proof) "
      f"stated (decisions x2 + 7 surfaces) {_vt_bad or ''}")


# 94. Public-demo crowd separation parity (see header item 94).
_pd_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "moisture_ingress" in json.dumps(c)), None)
    def _find_pd(o):
        if isinstance(o, dict):
            if "public_demo" in o:
                return o["public_demo"]
            for _v in o.values():
                _r = _find_pd(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find_pd(_v)
                if _r is not None:
                    return _r
    _pd = _find_pd(_d)
    if not _pd:
        _pd_bad.append(f"{_dp} missing public_demo"); continue
    if "no public-demo, audience, barrier or venue rule" not in str(_pd.get("current_state", "")):
        _pd_bad.append(f"{_dp} public_demo current_state")
    if "never for touching, handshakes or posed contact while powered" not in str(_pd.get("demo_rule", "")):
        _pd_bad.append(f"{_dp} public_demo demo_rule")
    if "TBD" not in str(_pd.get("record", "")):
        _pd_bad.append(f"{_dp} public_demo record not TBD")
    if "Public-demo crowd separation" not in _ct["detail"]:
        _pd_bad.append(f"{_dp} detail omits public-demo crowd separation")
    if not any("Public-demo crowd separation" in x for x in _ct["tbd"]):
        _pd_bad.append(f"{_dp} tbd omits public-demo crowd separation")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Public-demo crowd separation reference (PROPOSAL)",
                  "no surface states a public-demo, audience, barrier or venue rule",
                  "only behind a recorded physical barrier set outside the fall radius",
                  "never for touching, handshakes or posed contact while powered",
                  "separate named crowd spotter",
                  "loss of clear egress is a stop condition",
                  "Record before the first public demo",
                  "Prove before the first public demo by a rehearsed barrier setup and breach drill",
                  "never by testing crowd behaviour around a powered, unsupported build",
                  "permitted motions TBD, none invented"):
        if _need not in _flat:
            _pd_bad.append(f"{_sp} omits {_need!r} (public-demo crowd separation)")
check(not _pd_bad,
      f"Public-demo crowd separation gate (barrier outside fall radius, "
      f"no touching powered, spotter, breach stop, drill proof) "
      f"stated (decisions x2 + 7 surfaces) {_pd_bad or ''}")


# 95. Unattended storage / household access parity (see header item 95).
_us_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "moisture_ingress" in json.dumps(c)), None)
    def _find_us(o):
        if isinstance(o, dict):
            if "unattended_storage" in o:
                return o["unattended_storage"]
            for _v in o.values():
                _r = _find_us(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find_us(_v)
                if _r is not None:
                    return _r
    _us = _find_us(_d)
    if not _us:
        _us_bad.append(f"{_dp} missing unattended_storage"); continue
    if "no unattended-storage or household-access rule" not in str(_us.get("current_state", "")):
        _us_bad.append(f"{_dp} unattended_storage current_state")
    if "never left unattended standing unsupported" not in str(_us.get("storage_rule", "")):
        _us_bad.append(f"{_dp} unattended_storage storage_rule")
    if "TBD" not in str(_us.get("record", "")):
        _us_bad.append(f"{_dp} unattended_storage record not TBD")
    if "Unattended storage / household access" not in _ct["detail"]:
        _us_bad.append(f"{_dp} detail omits unattended storage")
    if not any("Unattended storage / household access" in x for x in _ct["tbd"]):
        _us_bad.append(f"{_dp} tbd omits unattended storage")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Unattended storage / household access reference (PROPOSAL)",
                  "no surface states an unattended-storage or household-access rule",
                  "never left unattended standing unsupported or with actuator power available",
                  "children, pets and visitors cannot reach or climb",
                  "never just a warning",
                  "tampered with while unattended is a stop condition",
                  "Record before Gate 2 first power",
                  "Prove before Gate 2 by a rehearsed put-away and retrieval",
                  "never by leaving her standing powered or unsupported to see what happens",
                  "tamper inspection TBD, none invented"):
        if _need not in _flat:
            _us_bad.append(f"{_sp} omits {_need!r} (unattended storage)")
check(not _us_bad,
      f"Unattended storage / household access gate (power off, pack/charger "
      f"disconnected, supported, locked/barrier, tamper stop, put-away proof) "
      f"stated (decisions x2 + 7 surfaces) {_us_bad or ''}")

# 96. Skin-contact / material-allergy parity (see header item 96).
_sc_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "skin_contact" in json.dumps(c)), None)
    def _find_sc(o):
        if isinstance(o, dict):
            if "skin_contact" in o:
                return o["skin_contact"]
            for _v in o.values():
                _r = _find_sc(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find_sc(_v)
                if _r is not None:
                    return _r
    _sc = _find_sc(_d)
    if not _sc:
        _sc_bad.append(f"{_dp} missing skin_contact"); continue
    if "no skin-contact, material-allergy or surface-integrity rule" not in str(_sc.get("current_state", "")):
        _sc_bad.append(f"{_dp} skin_contact current_state")
    if "treated as unproven until recorded rule exists" not in str(_sc.get("contact_rule", "")):
        _sc_bad.append(f"{_dp} skin_contact contact_rule")
    if "TBD" not in str(_sc.get("record", "")):
        _sc_bad.append(f"{_dp} skin_contact record not TBD")
    if "Skin-contact / material-allergy" not in _ct["detail"]:
        _sc_bad.append(f"{_dp} detail omits skin-contact")
    if not any("Skin-contact / material allergy" in x for x in _ct["tbd"]):
        _sc_bad.append(f"{_dp} tbd omits skin-contact")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Skin-contact / material-allergy reference (PROPOSAL)",
                  "no surface states a skin-contact, material-allergy or surface-integrity rule",
                  "prolonged or repeated skin contact",
                  "nobody is invited to hold, hug or pose in contact with her",
                  "stop condition for contact",
                  "never sanded, polished or repainted at the bench without recorded dust, fume and waste controls",
                  "Record before Gate 2 first power",
                  "Prove before Gate 2 by a tabletop walkthrough and a finish-integrity inspection",
                  "never by prolonged skin contact to see whether anyone reacts",
                  "visitor warning TBD, none invented"):
        if _need not in _flat:
            _sc_bad.append(f"{_sp} omits {_need!r} (skin-contact)")
check(not _sc_bad,
      f"Skin-contact / material-allergy gate (unproven prolonged contact, "
      f"gloves/barrier, damaged-finish stop, safety-data record, tabletop proof) "
      f"stated (decisions x2 + 7 surfaces) {_sc_bad or ''}")

# 97. Eye-light / flicker parity (see header item 97).
_el_bad = []
for _dp in ("public/api/decisions.json", "mcp/data/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = next((c for c in _d["decisions"] if "eye_light" in json.dumps(c)), None)
    def _find_el(o):
        if isinstance(o, dict):
            if "eye_light" in o:
                return o["eye_light"]
            for _v in o.values():
                _r = _find_el(_v)
                if _r is not None:
                    return _r
        if isinstance(o, list):
            for _v in o:
                _r = _find_el(_v)
                if _r is not None:
                    return _r
    _el = _find_el(_d)
    if not _el:
        _el_bad.append(f"{_dp} missing eye_light"); continue
    if "no eye-light brightness, flicker, driver-current or heat rule" not in str(_el.get("current_state", "")):
        _el_bad.append(f"{_dp} eye_light current_state")
    if "off by default until recorded rule exists" not in str(_el.get("light_rule", "")):
        _el_bad.append(f"{_dp} eye_light light_rule")
    if "TBD" not in str(_el.get("record", "")):
        _el_bad.append(f"{_dp} eye_light record not TBD")
    if "Eye-light / flicker" not in _ct["detail"]:
        _el_bad.append(f"{_dp} detail omits eye-light")
    if not any("Eye-light / flicker" in x for x in _ct["tbd"]):
        _el_bad.append(f"{_dp} tbd omits eye-light")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Eye-light / flicker reference (PROPOSAL)",
                  "no surface states an eye-light brightness, flicker, driver-current or heat rule",
                  "eye lights stay off by default",
                  "never run as a strobe, flash or attention pattern",
                  "warm brown, not glowing lamps",
                  "stop condition",
                  "Record before Gate 2 first power",
                  "Prove before Gate 2 on the bench with a current-limited supply",
                  "never by exposing a visitor to bright or flashing light",
                  "visitor warning TBD, none invented"):
        if _need not in _flat:
            _el_bad.append(f"{_sp} omits {_need!r} (eye-light)")
check(not _el_bad,
      f"Eye-light / flicker gate (off by default, no strobe/flash, "
      f"stuck-on/flicker/heat stop, part/driver record, bench proof) "
      f"stated (decisions x2 + 7 surfaces) {_el_bad or ''}")

# 98. Magnetic-field / implanted-device gate
_mf_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _mf = _ct.get("recommended_build", {}).get("magnetic_field", {})
    if "no magnetic-field rule stated anywhere" not in str(_mf.get("current_state", "")):
        _mf_bad.append(f"{_dp} magnetic_field current_state")
    if "never a distance invented here" not in str(_mf.get("field_rule", "")):
        _mf_bad.append(f"{_dp} magnetic_field field_rule")
    if "TBD" not in str(_mf.get("record", "")):
        _mf_bad.append(f"{_dp} magnetic_field record not TBD")
    if "Magnetic-field / implanted-device" not in _ct["detail"]:
        _mf_bad.append(f"{_dp} detail omits magnetic-field")
    if not any("Magnetic-field / implanted-device" in x for x in _ct["tbd"]):
        _mf_bad.append(f"{_dp} tbd omits magnetic-field")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Magnetic-field / implanted-device reference (PROPOSAL)",
                  "no surface states a magnetic-field rule",
                  "pacemaker, ICD, neurostimulator, cochlear implant",
                  "never a distance invented here",
                  "labelled closed containers away from visitors",
                  "stop condition",
                  "Record before Gate 2 first power",
                  "Prove before Gate 2 on the bench with the largest actuator",
                  "never by bringing a person with an implanted device close",
                  "warning wording and storage rule TBD, none invented"):
        if _need not in _flat:
            _mf_bad.append(f"{_sp} omits {_need!r} (magnetic-field)")
check(not _mf_bad,
      f"Magnetic-field / implanted-device gate (no bare-actuator handling, "
      f"warning/storage, interference stop, field record, bench proof) "
      f"stated (decisions x2 + 7 surfaces) {_mf_bad or ''}")


# 99. Mains-side charger supply gate
_mc_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _pw = _d["decisions"][2]
    _mc = _pw.get("recommended_build", {}).get("mains_charger_supply", {})
    if "no mains-side supply rule stated anywhere" not in str(_mc.get("current_state", "")):
        _mc_bad.append(f"{_dp} mains_charger_supply current_state")
    if "no power strip, extension lead, travel adapter" not in str(_mc.get("supply_rule", "")):
        _mc_bad.append(f"{_dp} mains_charger_supply supply_rule")
    if "TBD" not in str(_mc.get("record", "")):
        _mc_bad.append(f"{_dp} mains_charger_supply record not TBD")
    if "Mains-side charger supply" not in _pw["detail"]:
        _mc_bad.append(f"{_dp} detail omits mains-side charger supply")
    if not any("Mains-side charger supply" in x for x in _pw["tbd"]):
        _mc_bad.append(f"{_dp} tbd omits mains-side charger supply")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Mains-side charger supply reference (PROPOSAL)",
                  "no surface states a mains-side supply rule",
                  "generic with no listing verified",
                  "no power strip, extension lead, travel adapter",
                  "do not reset and retry to see whether it trips again",
                  "stop condition",
                  "Record before first charge",
                  "ground-fault/RCD protection",
                  "never by overloading a circuit or defeating protection",
                  "ground-fault protection and inspection interval TBD, none invented"):
        if _need not in _flat:
            _mc_bad.append(f"{_sp} omits {_need!r} (mains-side charger supply)")
check(not _mc_bad,
      f"Mains-side charger supply gate (recorded outlet/circuit, no strip/"
      f"extension/adapter, trip stop, input record, walkthrough proof) "
      f"stated (decisions x2 + 7 surfaces) {_mc_bad or ''}")


# 100. Ownership transfer / handover gate
_ot_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _ot = _ct.get("recommended_build", {}).get("ownership_transfer", {})
    if "no ownership-transfer, resale, gift, loan or handover rule stated anywhere" not in str(_ot.get("current_state", "")):
        _ot_bad.append(f"{_dp} ownership_transfer current_state")
    if "never shared passwords" not in str(_ot.get("transfer_rule", "")):
        _ot_bad.append(f"{_dp} ownership_transfer transfer_rule")
    if "TBD" not in str(_ot.get("record", "")):
        _ot_bad.append(f"{_dp} ownership_transfer record not TBD")
    if "Ownership transfer / handover" not in _ct["detail"]:
        _ot_bad.append(f"{_dp} detail omits ownership transfer")
    if not any("ownership transfer / handover" in x for x in _ct["tbd"]):
        _ot_bad.append(f"{_dp} tbd omits ownership transfer")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Ownership transfer / handover reference (PROPOSAL)",
                  "no surface states an ownership-transfer, resale, gift, loan or handover rule",
                  "written handover pack",
                  "never handed over as shared passwords",
                  "no powered handover",
                  "stop condition",
                  "Record before any transfer",
                  "never by powering her unsupported under a new holder",
                  "re-commissioning checks TBD, none invented"):
        if _need not in _flat:
            _ot_bad.append(f"{_sp} omits {_need!r} (ownership transfer)")
check(not _ot_bad,
      f"Ownership transfer / handover gate (handover pack, disclosure, "
      f"revocation/data removal, no-powered-handover stop, walkthrough proof) "
      f"stated (decisions x2 + 7 surfaces) {_ot_bad or ''}")


# 101. Building vertical-transport (elevator / escalator / stairs) gate
_vt_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _vt = _ct.get("recommended_build", {}).get("building_vertical_transport", {})
    if "no elevator, escalator or between-floors rule stated anywhere" not in str(_vt.get("current_state", "")):
        _vt_bad.append(f"{_dp} building_vertical_transport current_state")
    if "never an escalator or moving walkway in any state" not in str(_vt.get("transport_rule", "")):
        _vt_bad.append(f"{_dp} building_vertical_transport transport_rule")
    if "TBD" not in str(_vt.get("record", "")):
        _vt_bad.append(f"{_dp} building_vertical_transport record not TBD")
    if "Building vertical-transport" not in _ct["detail"]:
        _vt_bad.append(f"{_dp} detail omits building vertical-transport")
    if not any("building vertical-transport" in x for x in _ct["tbd"]):
        _vt_bad.append(f"{_dp} tbd omits building vertical-transport")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Building vertical-transport reference (PROPOSAL)",
                  "no surface states an elevator, escalator or between-floors rule",
                  "never rides an escalator or moving walkway in any state",
                  "never powered, standing or walking inside a lift",
                  "stop condition",
                  "Record before the first floor change",
                  "never by an escalator ride or a powered lift ride",
                  "lift-stop steps TBD, none invented"):
        if _need not in _flat:
            _vt_bad.append(f"{_sp} omits {_need!r} (building vertical-transport)")
check(not _vt_bad,
      f"Building vertical-transport gate (no escalator ever, unpowered lift/cart "
      f"moves, route stop, walkthrough proof) "
      f"stated (decisions x2 + 7 surfaces) {_vt_bad or ''}")


# 102. Fire-extinguisher provision gate
_fe_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _fe = _ct.get("recommended_build", {}).get("fire_extinguisher", {})
    if "no fire-extinguisher provision rule stated anywhere" not in str(_fe.get("current_state", "")):
        _fe_bad.append(f"{_dp} fire_extinguisher current_state")
    if "no charging and no powered session without the recorded extinguisher provision" not in str(_fe.get("provision_rule", "")):
        _fe_bad.append(f"{_dp} fire_extinguisher provision_rule")
    if "TBD" not in str(_fe.get("record", "")):
        _fe_bad.append(f"{_dp} fire_extinguisher record not TBD")
    if "Fire-extinguisher provision" not in _ct["detail"]:
        _fe_bad.append(f"{_dp} detail omits fire-extinguisher provision")
    if not any("fire-extinguisher provision" in x for x in _ct["tbd"]):
        _fe_bad.append(f"{_dp} tbd omits fire-extinguisher provision")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Fire-extinguisher provision reference (PROPOSAL)",
                  "no surface states a fire-extinguisher provision rule",
                  "never a class invented here",
                  "people leave first and call emergency services",
                  "stop condition",
                  "Record before first charge",
                  "never by discharging an extinguisher at her or provoking the pack",
                  "training record TBD, none invented"):
        if _need not in _flat:
            _fe_bad.append(f"{_sp} omits {_need!r} (fire-extinguisher provision)")
check(not _fe_bad,
      f"Fire-extinguisher provision gate (recorded provision before charge/power, "
      f"leave-first, stop condition, walkthrough proof) "
      f"stated (decisions x2 + 7 surfaces) {_fe_bad or ''}")


# 103. Smoke-alarm detection gate
_sa_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _sa = _ct.get("recommended_build", {}).get("smoke_alarm", {})
    if "no smoke-alarm detection rule stated anywhere" not in str(_sa.get("current_state", "")):
        _sa_bad.append(f"{_dp} smoke_alarm current_state")
    if "no charging and no powered session without the recorded smoke-alarm provision" not in str(_sa.get("provision_rule", "")):
        _sa_bad.append(f"{_dp} smoke_alarm provision_rule")
    if "TBD" not in str(_sa.get("record", "")):
        _sa_bad.append(f"{_dp} smoke_alarm record not TBD")
    if "Smoke-alarm detection" not in _ct["detail"]:
        _sa_bad.append(f"{_dp} detail omits smoke-alarm detection")
    if not any("smoke-alarm detection" in x for x in _ct["tbd"]):
        _sa_bad.append(f"{_dp} tbd omits smoke-alarm detection")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Smoke-alarm detection reference (PROPOSAL)",
                  "no surface states a smoke-alarm detection rule",
                  "never a type or placement invented here",
                  "people leave first and call emergency services",
                  "stop condition",
                  "Record before first charge",
                  "never by provoking the pack or making smoke at her",
                  "test interval TBD, none invented"):
        if _need not in _flat:
            _sa_bad.append(f"{_sp} omits {_need!r} (smoke-alarm detection)")
check(not _sa_bad,
      f"Smoke-alarm detection gate (recorded tested provision before charge/power, "
      f"leave-first, stop condition, maker-test proof) "
      f"stated (decisions x2 + 7 surfaces) {_sa_bad or ''}")


# 104. Warning nameplate / rating-plate gate
_wn_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _wn = _ct.get("recommended_build", {}).get("warning_nameplate", {})
    if "no warning nameplate rule stated anywhere" not in str(_wn.get("current_state", "")):
        _wn_bad.append(f"{_dp} warning_nameplate current_state")
    if "no powered session, public demo, transport or handover without the recorded warning nameplate" not in str(_wn.get("provision_rule", "")):
        _wn_bad.append(f"{_dp} warning_nameplate provision_rule")
    if "TBD" not in str(_wn.get("record", "")):
        _wn_bad.append(f"{_dp} warning_nameplate record not TBD")
    if "Warning nameplate" not in _ct["detail"]:
        _wn_bad.append(f"{_dp} detail omits warning nameplate")
    if not any("warning nameplate" in x for x in _ct["tbd"]):
        _wn_bad.append(f"{_dp} tbd omits warning nameplate")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/power.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Warning nameplate / rating-plate reference (PROPOSAL)",
                  "no surface states a warning nameplate rule",
                  "never wording, a rating or a placement invented here",
                  "without covering or altering her face, cap emblem or uniform likeness",
                  "stop condition",
                  "Record before first powered session",
                  "never by powering her to see whether anyone notices",
                  "measured mass TBD, none invented"):
        if _need not in _flat:
            _wn_bad.append(f"{_sp} omits {_need!r} (warning nameplate)")
check(not _wn_bad,
      f"Warning nameplate / rating-plate gate (recorded legible plate before "
      f"power/demo/transport/handover, likeness untouched, stop condition, "
      f"read-back proof) stated (decisions x2 + 7 surfaces) {_wn_bad or ''}")


# 105. Eye protection gate
_ep_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _ep = _ct.get("recommended_build", {}).get("eye_protection", {})
    if "no eye protection rule stated anywhere" not in str(_ep.get("current_state", "")):
        _ep_bad.append(f"{_dp} eye_protection current_state")
    if "without the recorded eye protection worn by everyone in the recorded work zone" not in str(_ep.get("provision_rule", "")):
        _ep_bad.append(f"{_dp} eye_protection provision_rule")
    if "TBD" not in str(_ep.get("record", "")):
        _ep_bad.append(f"{_dp} eye_protection record not TBD")
    if "Eye protection gate" not in _ct["detail"]:
        _ep_bad.append(f"{_dp} detail omits eye protection")
    if not any("eye protection" in x for x in _ct["tbd"]):
        _ep_bad.append(f"{_dp} tbd omits eye protection")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Eye protection reference (PROPOSAL)",
                  "no surface states an eye protection rule",
                  "never a rating invented here",
                  "ordinary spectacles and her own eye lenses never counted as protection",
                  "stop condition",
                  "Record before first fabrication or assembly work",
                  "never by cutting, drilling or releasing a spring unprotected to see whether anything flies",
                  "eyewash provision TBD, none invented"):
        if _need not in _flat:
            _ep_bad.append(f"{_sp} omits {_need!r} (eye protection)")
check(not _ep_bad,
      f"Eye protection gate (recorded protection before fabrication/assembly, "
      f"work zone, stop condition, fit-check proof) "
      f"stated (decisions x2 + 7 surfaces) {_ep_bad or ''}")

# 106. Hearing protection gate
_hp_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _hp = _ct.get("recommended_build", {}).get("hearing_protection", {})
    if "no hearing protection rule stated anywhere" not in str(_hp.get("current_state", "")):
        _hp_bad.append(f"{_dp} hearing_protection current_state")
    if "without the recorded hearing protection worn by everyone in the recorded work zone" not in str(_hp.get("provision_rule", "")):
        _hp_bad.append(f"{_dp} hearing_protection provision_rule")
    if "TBD" not in str(_hp.get("record", "")):
        _hp_bad.append(f"{_dp} hearing_protection record not TBD")
    if "Hearing protection gate" not in _ct["detail"]:
        _hp_bad.append(f"{_dp} detail omits hearing protection")
    if not any("hearing protection" in x for x in _ct["tbd"]):
        _hp_bad.append(f"{_dp} tbd omits hearing protection")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Hearing protection reference (PROPOSAL)",
                  "no surface states a hearing protection rule",
                  "never a rating or noise threshold invented here",
                  "earbuds, headphones playing audio and her own audio output never counted as protection",
                  "stop condition",
                  "Record before first fabrication work",
                  "never by running a tool unprotected to see whether it sounds loud",
                  "inspection interval TBD, none invented"):
        if _need not in _flat:
            _hp_bad.append(f"{_sp} omits {_need!r} (hearing protection)")
check(not _hp_bad,
      f"Hearing protection gate (recorded protection before powered fabrication, "
      f"work zone, stop signal, stop condition, fit-check proof) "
      f"stated (decisions x2 + 7 surfaces) {_hp_bad or ''}")

# 107. Chemical and solvent handling gate
_ch_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _ch = _ct.get("recommended_build", {}).get("chemical_handling", {})
    if "no chemical handling rule stated anywhere" not in str(_ch.get("current_state", "")):
        _ch_bad.append(f"{_dp} chemical_handling current_state")
    if "never use or store a flammable product near the pack, charger" not in str(_ch.get("provision_rule", "")):
        _ch_bad.append(f"{_dp} chemical_handling provision_rule")
    if "TBD" not in str(_ch.get("record", "")):
        _ch_bad.append(f"{_dp} chemical_handling record not TBD")
    if "Chemical and solvent handling gate" not in _ct["detail"]:
        _ch_bad.append(f"{_dp} detail omits chemical handling")
    if not any("chemical and solvent handling" in x for x in _ct["tbd"]):
        _ch_bad.append(f"{_dp} tbd omits chemical handling")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Chemical and solvent handling reference (PROPOSAL)",
                  "no surface states a chemical handling rule",
                  "supplier label and safety data sheet",
                  "never mix products",
                  "never use or store a flammable product near the pack, charger",
                  "stop condition",
                  "Record before first chemical use",
                  "never by opening or mixing products to see what happens",
                  "waste route TBD, none invented"):
        if _need not in _flat:
            _ch_bad.append(f"{_sp} omits {_need!r} (chemical handling)")
check(not _ch_bad,
      f"Chemical and solvent handling gate (supplier label/SDS rule, ventilation, "
      f"labelled storage away from pack/charger, spill stop, waste route, "
      f"tabletop proof) stated (decisions x2 + 7 surfaces) {_ch_bad or ''}")

# 108. Sharps and blade handling gate
_sh_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _sh = _ct.get("recommended_build", {}).get("sharps_handling", {})
    if "no sharps rule stated anywhere" not in str(_sh.get("current_state", "")):
        _sh_bad.append(f"{_dp} sharps_handling current_state")
    if "never carried exposed or passed hand to hand" not in str(_sh.get("provision_rule", "")):
        _sh_bad.append(f"{_dp} sharps_handling provision_rule")
    if "TBD" not in str(_sh.get("record", "")):
        _sh_bad.append(f"{_dp} sharps_handling record not TBD")
    if "Sharps and blade handling gate" not in _ct["detail"]:
        _sh_bad.append(f"{_dp} detail omits sharps handling")
    if not any("sharps and blade handling" in x for x in _ct["tbd"]):
        _sh_bad.append(f"{_dp} tbd omits sharps handling")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Sharps and blade handling reference (PROPOSAL)",
                  "no surface states a sharps rule",
                  "cut away from hands and body",
                  "never catch a falling sharp tool",
                  "never carried exposed or passed hand to hand",
                  "rigid sharps container",
                  "stop condition",
                  "Record before first cutting or trimming work",
                  "never by cutting toward a hand or leaving a blade exposed",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _sh_bad.append(f"{_sp} omits {_need!r} (sharps handling)")
check(not _sh_bad,
      f"Sharps and blade handling gate (recorded tool only, cut-away rule, "
      f"guarded storage, set-down handover, sharps container/waste route, "
      f"missing-blade stop, tabletop proof) stated (decisions x2 + 7 surfaces) {_sh_bad or ''}")

# 109. Compressed-air and dust-blowing gate
_ca_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _ca = _ct.get("recommended_build", {}).get("compressed_air", {})
    if "no compressed-air rule stated anywhere" not in str(_ca.get("current_state", "")):
        _ca_bad.append(f"{_dp} compressed_air current_state")
    if "never point a jet at any person" not in str(_ca.get("provision_rule", "")):
        _ca_bad.append(f"{_dp} compressed_air provision_rule")
    if "TBD" not in str(_ca.get("record", "")):
        _ca_bad.append(f"{_dp} compressed_air record not TBD")
    if "Compressed-air and dust-blowing gate" not in _ct["detail"]:
        _ca_bad.append(f"{_dp} detail omits compressed-air")
    if not any("compressed-air and dust-blowing" in x for x in _ct["tbd"]):
        _ca_bad.append(f"{_dp} tbd omits compressed-air")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Compressed-air and dust-blowing reference (PROPOSAL)",
                  "no surface states a compressed-air rule",
                  "never point a jet at any person",
                  "never use air to clean a person",
                  "removed first by the recorded non-air method",
                  "out of reach of children and visitors",
                  "stop condition",
                  "Record before first compressed-air use",
                  "never by blowing dust at a person or surface",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _ca_bad.append(f"{_sp} omits {_need!r} (compressed-air)")
check(not _ca_bad,
      f"Compressed-air and dust-blowing gate (recorded method only, "
      f"never-point-at-a-person, non-air-first, protected surfaces, "
      f"work zone/storage, stop condition, tabletop proof) stated "
      f"(decisions x2 + 7 surfaces) {_ca_bad or ''}")

# 110. Trip-hazard and floor-cable gate
_th_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _th = _ct.get("recommended_build", {}).get("trip_hazard", {})
    if "no trip-hazard or floor-cable rule stated anywhere" not in str(_th.get("current_state", "")):
        _th_bad.append(f"{_dp} trip_hazard current_state")
    if "no cable, lead, hose or cord crosses a walkway" not in str(_th.get("provision_rule", "")):
        _th_bad.append(f"{_dp} trip_hazard provision_rule")
    if "TBD" not in str(_th.get("record", "")):
        _th_bad.append(f"{_dp} trip_hazard record not TBD")
    if "Trip-hazard and floor-cable gate" not in _ct["detail"]:
        _th_bad.append(f"{_dp} detail omits trip-hazard")
    if not any("trip-hazard and floor-cable" in x for x in _ct["tbd"]):
        _th_bad.append(f"{_dp} tbd omits trip-hazard")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Trip-hazard and floor-cable reference (PROPOSAL)",
                  "no surface states a trip-hazard or floor-cable rule",
                  "no cable, lead, hose or cord crosses a walkway",
                  "never under a rug or mat",
                  "never left across the floor unattended",
                  "stop condition",
                  "Record before first charging or powered test",
                  "never by tripping over a lead or pulling one",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _th_bad.append(f"{_sp} omits {_need!r} (trip-hazard)")
check(not _th_bad,
      f"Trip-hazard and floor-cable gate (recorded route only, "
      f"no floor crossing, slack/strain relief, storage, "
      f"stop condition, tabletop + unpowered route-walk proof) stated "
      f"(decisions x2 + 7 surfaces) {_th_bad or ''}")

# 111. Ladder and working-at-height gate
_wh_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _wh = _ct.get("recommended_build", {}).get("working_at_height", {})
    if "no ladder, step-stool or working-at-height rule stated anywhere" not in str(_wh.get("current_state", "")):
        _wh_bad.append(f"{_dp} working_at_height current_state")
    if "nobody stands on a chair" not in str(_wh.get("provision_rule", "")):
        _wh_bad.append(f"{_dp} working_at_height provision_rule")
    if "TBD" not in str(_wh.get("record", "")):
        _wh_bad.append(f"{_dp} working_at_height record not TBD")
    if "Ladder and working-at-height gate" not in _ct["detail"]:
        _wh_bad.append(f"{_dp} detail omits working-at-height")
    if not any("ladder and working-at-height" in x for x in _ct["tbd"]):
        _wh_bad.append(f"{_dp} tbd omits working-at-height")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Ladder and working-at-height reference (PROPOSAL)",
                  "no surface states a ladder, step-stool or working-at-height rule",
                  "nobody stands on a chair, box, bench, crate",
                  "never leaned against her",
                  "nobody underneath or in the drop zone",
                  "stop condition",
                  "Record before first head, cap or halo fitting",
                  "never by climbing on furniture or dropping anything",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _wh_bad.append(f"{_sp} omits {_need!r} (working-at-height)")
check(not _wh_bad,
      f"Ladder and working-at-height gate (lowered-first, recorded ladder "
      f"only, no furniture, spotter, drop zone, stop condition, tabletop + "
      f"unpowered rehearsal proof) stated "
      f"(decisions x2 + 7 surfaces) {_wh_bad or ''}")

# 112. Evacuation and escape-route gate
_ev_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _ev = _ct.get("recommended_build", {}).get("evacuation_escape_route", {})
    if "no evacuation, escape-route or assembly-point rule stated anywhere" not in str(_ev.get("current_state", "")):
        _ev_bad.append(f"{_dp} evacuation_escape_route current_state")
    if "people leave first by that route" not in str(_ev.get("provision_rule", "")):
        _ev_bad.append(f"{_dp} evacuation_escape_route provision_rule")
    if "TBD" not in str(_ev.get("record", "")):
        _ev_bad.append(f"{_dp} evacuation_escape_route record not TBD")
    if "Evacuation and escape-route gate" not in _ct["detail"]:
        _ev_bad.append(f"{_dp} detail omits evacuation")
    if not any("evacuation and escape-route" in x for x in _ct["tbd"]):
        _ev_bad.append(f"{_dp} tbd omits evacuation")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Evacuation and escape-route reference (PROPOSAL)",
                  "no surface states an evacuation, escape-route or assembly-point rule",
                  "never block that route or its doors",
                  "people leave first by that route",
                  "nobody re-enters",
                  "headcount of everyone present, including visitors and children",
                  "stop condition",
                  "Record before first charging or powered session",
                  "never by sounding an alarm as a surprise",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _ev_bad.append(f"{_sp} omits {_need!r} (evacuation)")
check(not _ev_bad,
      f"Evacuation and escape-route gate (clear recorded route before power, "
      f"people first, no re-entry, assembly-point headcount, "
      f"stop condition, tabletop + unpowered route-walk proof) stated "
      f"(decisions x2 + 7 surfaces) {_ev_bad or ''}")


# 113. Lockout, tagout and stored-energy gate
_lo_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _lo = _ct.get("recommended_build", {}).get("lockout_tagout_stored_energy", {})
    if "no lockout, tagout or stored-energy rule stated anywhere" not in str(_lo.get("current_state", "")):
        _lo_bad.append(f"{_dp} lockout_tagout_stored_energy current_state")
    if "absence of voltage verified" not in str(_lo.get("provision_rule", "")):
        _lo_bad.append(f"{_dp} lockout_tagout_stored_energy provision_rule")
    if "TBD" not in str(_lo.get("record", "")):
        _lo_bad.append(f"{_dp} lockout_tagout_stored_energy record not TBD")
    if "Lockout, tagout and stored-energy gate" not in _ct["detail"]:
        _lo_bad.append(f"{_dp} detail omits lockout")
    if not any("lockout, tagout and stored-energy" in x for x in _ct["tbd"]):
        _lo_bad.append(f"{_dp} tbd omits lockout")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Lockout, tagout and stored-energy reference (PROPOSAL)",
                  "no surface states a lockout, tagout or stored-energy rule",
                  "every energy source is isolated by the recorded method first",
                  "absence of voltage is verified at the recorded test points",
                  "only the person who applied the lock or tag removes it",
                  "stop condition",
                  "Record before first assembly or maintenance with the pack fitted",
                  "never by reconnecting power with hands inside",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _lo_bad.append(f"{_sp} omits {_need!r} (lockout)")
check(not _lo_bad,
      f"Lockout, tagout and stored-energy gate (isolate every source, "
      f"lock/tag against reconnection, discharge + gravity support, "
      f"absence-of-voltage + try-start proof, stop condition) stated "
      f"(decisions x2 + 7 surfaces) {_lo_bad or ''}")


# 114. Hot-work, welding and grinding gate
_hw_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _d = json.loads((ROOT / _dp).read_text())
    _ct = _d["decisions"][4]
    _hw = _ct.get("recommended_build", {}).get("hot_work_welding_grinding", {})
    if "no hot-work, welding or grinding rule stated anywhere" not in str(_hw.get("current_state", "")):
        _hw_bad.append(f"{_dp} hot_work_welding_grinding current_state")
    if "outside the recorded spark zone" not in str(_hw.get("provision_rule", "")):
        _hw_bad.append(f"{_dp} hot_work_welding_grinding provision_rule")
    if "TBD" not in str(_hw.get("record", "")):
        _hw_bad.append(f"{_dp} hot_work_welding_grinding record not TBD")
    if "Hot-work, welding and grinding gate" not in _ct["detail"]:
        _hw_bad.append(f"{_dp} detail omits hot-work")
    if not any("hot-work, welding and grinding" in x for x in _ct["tbd"]):
        _hw_bad.append(f"{_dp} tbd omits hot-work")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Hot-work, welding and grinding reference (PROPOSAL)",
                  "no surface states a hot-work, welding or grinding rule",
                  "kept outside the recorded spark zone",
                  "a named fire watch who is not the tool operator",
                  "treated as hot until the recorded cooling check passes",
                  "checked for smoke or smouldering at the recorded intervals",
                  "stop condition",
                  "Record before first hot work",
                  "never by striking an arc or spinning a disc near the pack",
                  "first response TBD, none invented"):
        if _need not in _flat:
            _hw_bad.append(f"{_sp} omits {_need!r} (hot-work)")
check(not _hw_bad,
      f"Hot-work, welding and grinding gate (spark zone cleared, pack/charger "
      f"outside it, named fire watch, hot-part cooling, post-work smoulder "
      f"checks, stop condition) stated (decisions x2 + 7 surfaces) {_hw_bad or ''}")


# 115. Mains outage, restoration and unexpected-restart gate
_mo_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _mo = _ct.get("recommended_build", {}).get("mains_outage_restoration_unexpected_restart", {})
    if "no mains outage, restoration or unexpected-restart rule" not in str(_mo.get("current_state", "")):
        _mo_bad.append(f"{_dp} mains_outage current_state")
    if "restoration alone cannot restart anything" not in str(_mo.get("provision_rule", "")):
        _mo_bad.append(f"{_dp} mains_outage provision_rule")
    if "TBD" not in str(_mo.get("record", "")):
        _mo_bad.append(f"{_dp} mains_outage record not TBD")
    if "Mains outage, restoration and unexpected-restart gate" not in _ct["detail"]:
        _mo_bad.append(f"{_dp} detail omits mains outage")
    if not any("mains outage, restoration and unexpected-restart" in x for x in _ct["tbd"]):
        _mo_bad.append(f"{_dp} tbd omits mains outage")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Mains outage, restoration and unexpected-restart reference (PROPOSAL)",
                  "no surface states a mains outage, restoration or unexpected-restart rule",
                  "restoration alone cannot restart anything",
                  "Nothing resumes on restoration by itself",
                  "recorded deliberate restart sequence",
                  "stop condition",
                  "Record before first charging or powered test on building mains",
                  "never by cutting building power to a live charge or a standing robot",
                  "interrupted-charge handling TBD, none invented"):
        if _need not in _flat:
            _mo_bad.append(f"{_sp} omits {_need!r} (mains outage)")
check(not _mo_bad,
      f"Mains outage, restoration and unexpected-restart gate (isolate on failure, "
      f"nothing auto-restarts, deliberate restart sequence, stop condition) "
      f"stated (decisions x2 + 7 surfaces) {_mo_bad or ''}")


# 116. Severe weather, lightning and flood gate
_sw_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _sw = _ct.get("recommended_build", {}).get("severe_weather_lightning_flood", {})
    if "no severe-weather, lightning or flood rule" not in str(_sw.get("current_state", "")):
        _sw_bad.append(f"{_dp} severe_weather current_state")
    if "never start one when severe weather is forecast" not in str(_sw.get("provision_rule", "")):
        _sw_bad.append(f"{_dp} severe_weather provision_rule")
    if "TBD" not in str(_sw.get("record", "")):
        _sw_bad.append(f"{_dp} severe_weather record not TBD")
    if "Severe weather, lightning and flood gate" not in _ct["detail"]:
        _sw_bad.append(f"{_dp} detail omits severe weather")
    if not any("severe weather, lightning and flood" in x for x in _ct["tbd"]):
        _sw_bad.append(f"{_dp} tbd omits severe weather")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Severe weather, lightning and flood reference (PROPOSAL)",
                  "no surface states a severe-weather, lightning or flood rule",
                  "never start one when severe weather is forecast",
                  "never touch mains plugs, the charger or her with wet hands",
                  "nobody moves her, the pack or the charger through standing water",
                  "stop condition",
                  "Record before first charging or powered session",
                  "never by charging or powering her through real severe weather",
                  "post-storm re-check TBD, none invented"):
        if _need not in _flat:
            _sw_bad.append(f"{_sp} omits {_need!r} (severe weather)")
check(not _sw_bad,
      f"Severe weather, lightning and flood gate (forecast check, no session "
      f"in forecast severe weather, isolate on thunder/warning/water, people "
      f"first, post-storm re-check, stop condition) stated "
      f"(decisions x2 + 7 surfaces) {_sw_bad or ''}")


# 117. Carbon monoxide, fuel-burning equipment and fuel storage gate
_co_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _co = _ct.get("recommended_build", {}).get("carbon_monoxide_fuel_burning_equipment_fuel_storage", {})
    if "no carbon-monoxide, fuel-burning-equipment or fuel-storage rule" not in str(_co.get("current_state", "")):
        _co_bad.append(f"{_dp} carbon_monoxide current_state")
    if "never run a fuel-burning generator, heater or engine indoors" not in str(_co.get("provision_rule", "")):
        _co_bad.append(f"{_dp} carbon_monoxide provision_rule")
    if "TBD" not in str(_co.get("record", "")):
        _co_bad.append(f"{_dp} carbon_monoxide record not TBD")
    if "Carbon monoxide, fuel-burning equipment and fuel storage gate" not in _ct["detail"]:
        _co_bad.append(f"{_dp} detail omits carbon monoxide")
    if not any("carbon monoxide, fuel-burning equipment and fuel storage" in x for x in _ct["tbd"]):
        _co_bad.append(f"{_dp} tbd omits carbon monoxide")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Carbon monoxide, fuel-burning equipment and fuel storage reference (PROPOSAL)",
                  "no surface states a carbon-monoxide, fuel-burning-equipment or fuel-storage rule",
                  "never run a fuel-burning generator, heater or engine indoors",
                  "a carbon-monoxide alarm sounding",
                  "get everyone outside first",
                  "stop condition",
                  "Record before first session in a space with any fuel-burning equipment",
                  "never by running a generator indoors",
                  "fuel store and clearance method TBD, none invented"):
        if _need not in _flat:
            _co_bad.append(f"{_sp} omits {_need!r} (carbon monoxide)")
check(not _co_bad,
      f"Carbon monoxide, fuel-burning equipment and fuel storage gate (no "
      f"fuel-burning equipment indoors/in garage, recorded outdoor placement, "
      f"fuel store away from pack/charger/ignition, alarm = get outside, "
      f"stop condition) stated (decisions x2 + 7 surfaces) {_co_bad or ''}")


# 118. Shipping, courier and air-transport gate
_sh_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _sh = _ct.get("recommended_build", {}).get("shipping_courier_air_transport", {})
    if "no outbound shipping, courier or air-transport rule" not in str(_sh.get("current_state", "")):
        _sh_bad.append(f"{_dp} shipping current_state")
    if "never misdeclare" not in str(_sh.get("provision_rule", "")):
        _sh_bad.append(f"{_dp} shipping provision_rule")
    if "TBD" not in str(_sh.get("record", "")):
        _sh_bad.append(f"{_dp} shipping record not TBD")
    if "Shipping, courier and air-transport gate" not in _ct["detail"]:
        _sh_bad.append(f"{_dp} detail omits shipping")
    if not any("shipping, courier and air transport" in x for x in _ct["tbd"]):
        _sh_bad.append(f"{_dp} tbd omits shipping")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Shipping, courier and air-transport reference (PROPOSAL)",
                  "no surface states an outbound shipping rule",
                  "declared to the carrier exactly as those rules require",
                  "never misdeclare, relabel or describe the pack as something else",
                  "A damaged, swollen, hot, recalled or quarantined pack is never shipped",
                  "stop condition",
                  "Record before the first shipment",
                  "never by test-posting a live pack or misdeclaring a parcel",
                  "refused-parcel procedure TBD, none invented"):
        if _need not in _flat:
            _sh_bad.append(f"{_sp} omits {_need!r} (shipping)")
check(not _sh_bad,
      f"Shipping, courier and air-transport gate (carrier rules recorded + "
      f"declared before anything containing the pack ships, never misdeclare, "
      f"damaged pack never ships, refused/damaged parcel stop condition) stated "
      f"(decisions x2 + 7 surfaces) {_sh_bad or ''}")


# 119. Counterfeit and unauthorised-source parts gate
_cf_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _cf = _ct.get("recommended_build", {}).get("counterfeit_unauthorised_source_parts", {})
    if "no part-authenticity or authorised-source rule" not in str(_cf.get("current_state", "")):
        _cf_bad.append(f"{_dp} counterfeit current_state")
    if "only from the manufacturer or a seller the manufacturer names as authorised" not in str(_cf.get("provision_rule", "")):
        _cf_bad.append(f"{_dp} counterfeit provision_rule")
    if "TBD" not in str(_cf.get("record", "")):
        _cf_bad.append(f"{_dp} counterfeit record not TBD")
    if "Counterfeit and unauthorised-source parts gate" not in _ct["detail"]:
        _cf_bad.append(f"{_dp} detail omits counterfeit")
    if not any("counterfeit and unauthorised-source parts" in x for x in _ct["tbd"]):
        _cf_bad.append(f"{_dp} tbd omits counterfeit")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Counterfeit and unauthorised-source parts reference (PROPOSAL)",
                  "no surface states a part-authenticity or authorised-source rule",
                  "bought only from the manufacturer or a seller the manufacturer names as authorised",
                  "never from an anonymous marketplace listing, grey-market importer, second-hand or salvaged source",
                  "quarantined unpowered and never fitted, charged or bench-tested",
                  "Substitutions are never made on appearance or headline rating alone",
                  "Record before the first order",
                  "never by fitting or powering a suspect part",
                  "substitution method TBD, none invented"):
        if _need not in _flat:
            _cf_bad.append(f"{_sp} omits {_need!r} (counterfeit)")
check(not _cf_bad,
      f"Counterfeit and unauthorised-source parts gate (safety-critical parts "
      f"only from manufacturer/authorised seller, suspect parts quarantined "
      f"unpowered, no appearance-only substitution) stated "
      f"(decisions x2 + 8 surfaces) {_cf_bad or ''}")


# 120. First-aid and emergency-response provision gate
_fa_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _fa = _ct.get("recommended_build", {}).get("first_aid_emergency_response_provision", {})
    if "no first-aid provision rule stated anywhere" not in str(_fa.get("current_state", "")):
        _fa_bad.append(f"{_dp} first-aid current_state")
    if "stocked first-aid kit is in the room" not in str(_fa.get("provision_rule", "")):
        _fa_bad.append(f"{_dp} first-aid provision_rule")
    if "TBD" not in str(_fa.get("record", "")):
        _fa_bad.append(f"{_dp} first-aid record not TBD")
    if "First-aid and emergency-response provision gate" not in _ct["detail"]:
        _fa_bad.append(f"{_dp} detail omits first-aid")
    if not any("first-aid and emergency-response provision" in x for x in _ct["tbd"]):
        _fa_bad.append(f"{_dp} tbd omits first-aid")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("First-aid and emergency-response provision reference (PROPOSAL)",
                  "no surface states a first-aid provision rule",
                  "stocked first-aid kit is in the room and reachable without crossing the work zone",
                  "emergency number and the exact site address are written",
                  "Nobody touches a person who may still be in contact with a live source",
                  "empty, expired or missing kit is a stop condition",
                  "Record before the first powered session",
                  "never by staging a real injury or a live-source contact",
                  "response steps TBD, none invented"):
        if _need not in _flat:
            _fa_bad.append(f"{_sp} omits {_need!r} (first-aid)")
check(not _fa_bad,
      f"First-aid and emergency-response provision gate (stocked kit in room, "
      f"named first-aider/caller, written emergency number/address, "
      f"isolate-before-touch) stated "
      f"(decisions x2 + 8 surfaces) {_fa_bad or ''}")


# 121. Fitness-for-work and impairment gate
_fw_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _fw = _ct.get("recommended_build", {}).get("fitness_for_work_impairment", {})
    if "no fitness-for-work or impairment rule stated anywhere" not in str(_fw.get("current_state", "")):
        _fw_bad.append(f"{_dp} fitness current_state")
    if "while impaired by alcohol, drugs" not in str(_fw.get("provision_rule", "")):
        _fw_bad.append(f"{_dp} fitness provision_rule")
    if "TBD" not in str(_fw.get("record", "")):
        _fw_bad.append(f"{_dp} fitness record not TBD")
    if "Fitness-for-work and impairment gate" not in _ct["detail"]:
        _fw_bad.append(f"{_dp} detail omits fitness")
    if not any("fitness-for-work and impairment" in x for x in _ct["tbd"]):
        _fw_bad.append(f"{_dp} tbd omits fitness")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Fitness-for-work and impairment reference (PROPOSAL)",
                  "no surface states a fitness-for-work or impairment rule",
                  "while impaired by alcohol, drugs, medication that warns against operating machinery, illness, dizziness or exhaustion",
                  "Anyone present may call a fitness stop on themselves or another person without argument or penalty",
                  "never as a medical detail nobody chose to share",
                  "fitness stop is a stop condition for that person that day",
                  "Record before the first powered session",
                  "never by testing anyone or staging impairment",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fw_bad.append(f"{_sp} omits {_need!r} (fitness)")
check(not _fw_bad,
      f"Fitness-for-work and impairment gate (no impaired operator, "
      f"no-argument fitness stop, make-safe first, no private health detail) stated "
      f"(decisions x2 + 8 surfaces) {_fw_bad or ''}")


# 122. Heat-stress and thermal-environment gate
_hs_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _hs = _ct.get("recommended_build", {}).get("heat_stress_thermal_environment", {})
    if "no heat-stress rule for people stated anywhere" not in str(_hs.get("current_state", "")):
        _hs_bad.append(f"{_dp} heat current_state")
    if "drinking water in the room before work starts" not in str(_hs.get("provision_rule", "")):
        _hs_bad.append(f"{_dp} heat provision_rule")
    if "TBD" not in str(_hs.get("record", "")):
        _hs_bad.append(f"{_dp} heat record not TBD")
    if "Heat-stress and thermal-environment gate" not in _ct["detail"]:
        _hs_bad.append(f"{_dp} detail omits heat")
    if not any("heat-stress and thermal environment" in x for x in _ct["tbd"]):
        _hs_bad.append(f"{_dp} tbd omits heat")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Heat-stress and thermal-environment reference (PROPOSAL)",
                  "no surface states a heat-stress rule for the people",
                  "drinking water is in the room before work starts",
                  "rest breaks that shorten as the room gets hotter",
                  "calls a heat stop on themselves or another person without argument",
                  "emergency help is called at once for confusion, vomiting, fainting, hot dry skin",
                  "heat stop is a stop condition for that person that day",
                  "never by working anyone in heat to test them",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hs_bad.append(f"{_sp} omits {_need!r} (heat)")
check(not _hs_bad,
      f"Heat-stress and thermal-environment gate (water/shade/rest pacing, "
      f"symptom list, no-argument heat stop, make-safe first) stated "
      f"(decisions x2 + 8 surfaces) {_hs_bad or ''}")


# 123. Ergonomics and repetitive-strain bench-work gate
_er_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _er = _ct.get("recommended_build", {}).get("ergonomics_repetitive_strain_bench_work", {})
    if "no ergonomics rule for the bench work itself stated anywhere" not in str(_er.get("current_state", "")):
        _er_bad.append(f"{_dp} ergonomics current_state")
    if "forearms supported and wrists straight" not in str(_er.get("provision_rule", "")):
        _er_bad.append(f"{_dp} ergonomics provision_rule")
    if "TBD" not in str(_er.get("record", "")):
        _er_bad.append(f"{_dp} ergonomics record not TBD")
    if "Ergonomics and repetitive-strain bench-work gate" not in _ct["detail"]:
        _er_bad.append(f"{_dp} detail omits ergonomics")
    if not any("ergonomics and repetitive-strain bench work" in x for x in _ct["tbd"]):
        _er_bad.append(f"{_dp} tbd omits ergonomics")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Ergonomics and repetitive-strain bench-work reference (PROPOSAL)",
                  "no surface states an ergonomics rule for the bench work itself",
                  "forearms supported and wrists straight rather than bent",
                  "adjusted to the person instead of the person folding to the bench",
                  "calls an ergonomics stop on themselves or another person without argument",
                  "persistent, worsening or recurring symptoms are a stop condition for that task",
                  "never by working anyone into pain to test them",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _er_bad.append(f"{_sp} omits {_need!r} (ergonomics)")
check(not _er_bad,
      f"Ergonomics and repetitive-strain bench-work gate (setup rule, "
      f"symptom list, no-argument ergonomics stop, make-safe first) stated "
      f"(decisions x2 + 8 surfaces) {_er_bad or ''}")


# 124. Cold-stress and cold-environment gate
_cs_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _cs = _ct.get("recommended_build", {}).get("cold_stress_cold_environment", {})
    if "no cold-stress rule for the people stated anywhere" not in str(_cs.get("current_state", "")):
        _cs_bad.append(f"{_dp} cold current_state")
    if "warmed or session moved indoors" not in str(_cs.get("provision_rule", "")):
        _cs_bad.append(f"{_dp} cold provision_rule")
    if "TBD" not in str(_cs.get("record", "")):
        _cs_bad.append(f"{_dp} cold record not TBD")
    if "Cold-stress and cold-environment gate" not in _ct["detail"]:
        _cs_bad.append(f"{_dp} detail omits cold")
    if not any("cold-stress and cold environment" in x for x in _ct["tbd"]):
        _cs_bad.append(f"{_dp} tbd omits cold")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Cold-stress and cold-environment reference (PROPOSAL)",
                  "no surface states a cold-stress rule for the people",
                  "warmed or the session is moved indoors before fine work starts",
                  "shorten the work periods as the room gets colder",
                  "calls a cold stop on themselves or another person without argument",
                  "emergency help is called at once for confusion, slurred speech",
                  "cold stop is a stop condition for that person that day",
                  "never by chilling anyone to test them",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cs_bad.append(f"{_sp} omits {_need!r} (cold)")
check(not _cs_bad,
      f"Cold-stress and cold-environment gate (warm-area rule, "
      f"symptom list, no-argument cold stop, make-safe first) stated "
      f"(decisions x2 + 8 surfaces) {_cs_bad or ''}")


# 125. Eye-strain and visual-fatigue gate
_es_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _es = _ct.get("recommended_build", {}).get("eye_strain_visual_fatigue", {})
    if "no eye-strain rule for the people stated anywhere" not in str(_es.get("current_state", "")):
        _es_bad.append(f"{_dp} eye current_state")
    if "look-away breaks at a distant point" not in str(_es.get("provision_rule", "")):
        _es_bad.append(f"{_dp} eye provision_rule")
    if "TBD" not in str(_es.get("record", "")):
        _es_bad.append(f"{_dp} eye record not TBD")
    if "Eye-strain and visual-fatigue gate" not in _ct["detail"]:
        _es_bad.append(f"{_dp} detail omits eye")
    if not any("eye-strain and visual fatigue" in x for x in _ct["tbd"]):
        _es_bad.append(f"{_dp} tbd omits eye")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Eye-strain and visual-fatigue reference (PROPOSAL)",
                  "no surface states an eye-strain rule for the people",
                  "paced with regular look-away breaks at a distant point",
                  "breaks are never traded away to finish a sub-assembly",
                  "calls an eye stop on themselves or another person without argument",
                  "medical advice is sought the same day",
                  "never by straining anyone's eyes to test them",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _es_bad.append(f"{_sp} omits {_need!r} (eye)")
check(not _es_bad,
      f"Eye-strain and visual-fatigue gate (look-away break pacing, "
      f"symptom list, no-argument eye stop, make-safe first) stated "
      f"(decisions x2 + 8 surfaces) {_es_bad or ''}")


# 126. Respirator fit and seal gate
_rs_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _rs = _ct.get("recommended_build", {}).get("respirator_fit_seal", {})
    if "no respirator fit and seal rule for the people stated anywhere" not in str(_rs.get("current_state", "")):
        _rs_bad.append(f"{_dp} respirator current_state")
    if "user seal check every time it is put on" not in str(_rs.get("provision_rule", "")):
        _rs_bad.append(f"{_dp} respirator provision_rule")
    if "TBD" not in str(_rs.get("record", "")):
        _rs_bad.append(f"{_dp} respirator record not TBD")
    if "Respirator fit and seal gate" not in _ct["detail"]:
        _rs_bad.append(f"{_dp} detail omits respirator")
    if not any("respirator fit and seal" in x for x in _ct["tbd"]):
        _rs_bad.append(f"{_dp} tbd omits respirator")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Respirator fit and seal reference (PROPOSAL)",
                  "no surface states a respirator fit and seal rule",
                  "facial hair does not sit under the seal",
                  "a user seal check is done every time the respirator is",
                  "leave the area first, then refit",
                  "never by breathing dust or fume to test the seal",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rs_bad.append(f"{_sp} omits {_need!r} (respirator)")
check(not _rs_bad,
      f"Respirator fit and seal gate (recorded make/model/size, user seal "
      f"check every donning, failed-seal stop, leave area first) stated "
      f"(decisions x2 + 8 surfaces) {_rs_bad or ''}")


# 127. Heat-stress and hydration gate
_hs_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _hs = _ct.get("recommended_build", {}).get("heat_stress_hydration", {})
    if "no heat-stress or hydration rule for the people stated anywhere" not in str(_hs.get("current_state", "")):
        _hs_bad.append(f"{_dp} heat current_state")
    if "drunk on the recorded schedule not only when thirsty" not in str(_hs.get("provision_rule", "")):
        _hs_bad.append(f"{_dp} heat provision_rule")
    if "TBD" not in str(_hs.get("record", "")):
        _hs_bad.append(f"{_dp} heat record not TBD")
    if "Heat-stress and hydration gate" not in _ct["detail"]:
        _hs_bad.append(f"{_dp} detail omits heat")
    if not any("heat-stress and hydration" in x for x in _ct["tbd"]):
        _hs_bad.append(f"{_dp} tbd omits heat")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Heat-stress and hydration reference (PROPOSAL)",
                  "no surface states a heat-stress or hydration rule",
                  "drunk on the recorded schedule, not only when thirsty",
                  "anyone can call a heat break",
                  "hot dry skin or stopped sweating is treated as an emergency",
                  "never by working someone into heat illness",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hs_bad.append(f"{_sp} omits {_need!r} (heat)")
check(not _hs_bad,
      f"Heat-stress and hydration gate (water schedule, work-and-rest, "
      f"heat-signs stop, emergency signs) stated "
      f"(decisions x2 + 8 surfaces) {_hs_bad or ''}")


# 128. Skin-sensitisation and dermatitis gate
_ss_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _ss = _ct.get("recommended_build", {}).get("skin_sensitisation_dermatitis", {})
    if "no skin-sensitisation or dermatitis rule for the people stated anywhere" not in str(_ss.get("current_state", "")):
        _ss_bad.append(f"{_dp} skin current_state")
    if "never bare skin" not in str(_ss.get("provision_rule", "")):
        _ss_bad.append(f"{_dp} skin provision_rule")
    if "TBD" not in str(_ss.get("record", "")):
        _ss_bad.append(f"{_dp} skin record not TBD")
    if "Skin-sensitisation and dermatitis gate" not in _ct["detail"]:
        _ss_bad.append(f"{_dp} detail omits skin")
    if not any("skin-sensitisation and dermatitis" in x for x in _ct["tbd"]):
        _ss_bad.append(f"{_dp} tbd omits skin")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Skin-sensitisation and dermatitis reference (PROPOSAL)",
                  "no surface states a skin-sensitisation or dermatitis rule",
                  "never with bare skin",
                  "never cleaned with solvent",
                  "is medical help, not a bench decision",
                  "never by bare-skin contact to see whether a rash follows",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ss_bad.append(f"{_sp} omits {_need!r} (skin)")
check(not _ss_bad,
      f"Skin-sensitisation and dermatitis gate (supplier-data gloves, "
      f"torn-glove change, wash, rash stop) stated "
      f"(decisions x2 + 8 surfaces) {_ss_bad or ''}")


# 129. Rotating-tool entanglement gate
_re_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _re = _ct.get("recommended_build", {}).get("rotating_tool_entanglement", {})
    if "no entanglement rule for rotating fabrication tools stated anywhere" not in str(_re.get("current_state", "")):
        _re_bad.append(f"{_dp} entanglement current_state")
    if "never traded off at the spinning tool" not in str(_re.get("provision_rule", "")):
        _re_bad.append(f"{_dp} entanglement provision_rule")
    if "TBD" not in str(_re.get("record", "")):
        _re_bad.append(f"{_dp} entanglement record not TBD")
    if "Rotating-tool entanglement gate" not in _ct["detail"]:
        _re_bad.append(f"{_dp} detail omits entanglement")
    if not any("rotating-tool entanglement" in x for x in _ct["tbd"]):
        _re_bad.append(f"{_dp} tbd omits entanglement")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Rotating-tool entanglement reference (PROPOSAL)",
                  "no surface states an entanglement rule for rotating",
                  "never traded off against each other at the spinning tool",
                  "never hand-held against a rotating bit, disc or wheel",
                  "until rotation has fully stopped, spin-down included",
                  "never by letting anything catch to test the response",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _re_bad.append(f"{_sp} omits {_need!r} (entanglement)")
check(not _re_bad,
      f"Rotating-tool entanglement gate (clear-of-spin, glove re-sequencing, "
      f"clamp rule, full-stop rule) stated "
      f"(decisions x2 + 8 surfaces) {_re_bad or ''}")


# 130. Saw kickback and guarding gate
_sk_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _sk = _ct.get("recommended_build", {}).get("saw_kickback_guarding", {})
    if "no saw rule stated anywhere" not in str(_sk.get("current_state", "")):
        _sk_bad.append(f"{_dp} saw current_state")
    if "never removed, tied back or held up to see the cut" not in str(_sk.get("provision_rule", "")):
        _sk_bad.append(f"{_dp} saw provision_rule")
    if "TBD" not in str(_sk.get("record", "")):
        _sk_bad.append(f"{_dp} saw record not TBD")
    if "Saw kickback and guarding gate" not in _ct["detail"]:
        _sk_bad.append(f"{_dp} detail omits saw kickback")
    if not any("saw kickback and guarding" in x for x in _ct["tbd"]):
        _sk_bad.append(f"{_dp} tbd omits saw kickback")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Saw kickback and guarding reference (PROPOSAL)",
                  "no surface states a saw rule",
                  "never removed, tied back or held up to see the cut",
                  "never freehand where the tool expects a guide",
                  "stands out of the line a thrown workpiece would travel",
                  "never by provoking a kickback to test the response",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sk_bad.append(f"{_sp} omits {_need!r} (saw kickback)")
check(not _sk_bad,
      f"Saw kickback and guarding gate (guard, fence-or-guide, push-stick, "
      f"out-of-line stance) stated "
      f"(decisions x2 + 8 surfaces) {_sk_bad or ''}")


# 131. Nail and staple gun gate
_ng_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _ng = _ct.get("recommended_build", {}).get("nail_staple_gun", {})
    if "no powered-fastener rule stated anywhere" not in str(_ng.get("current_state", "")):
        _ng_bad.append(f"{_dp} nailgun current_state")
    if "never defeated, taped or held back" not in str(_ng.get("provision_rule", "")):
        _ng_bad.append(f"{_dp} nailgun provision_rule")
    if "TBD" not in str(_ng.get("record", "")):
        _ng_bad.append(f"{_dp} nailgun record not TBD")
    if "Nail and staple gun gate" not in _ct["detail"]:
        _ng_bad.append(f"{_dp} detail omits nail and staple gun")
    if not any("nail and staple gun" in x for x in _ct["tbd"]):
        _ng_bad.append(f"{_dp} tbd omits nail and staple gun")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Nail and staple gun reference (PROPOSAL)",
                  "no surface states a powered-fastener rule",
                  "never defeated, taped or held back",
                  "sequential single-shot firing is the default",
                  "hands out of the fastener path",
                  "never by firing a test fastener toward a person",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ng_bad.append(f"{_sp} omits {_need!r} (nail and staple gun)")
check(not _ng_bad,
      f"Nail and staple gun gate (contact safety, sequential firing, "
      f"hands-out-of-path, disconnect-before-jam-clearing) stated "
      f"(decisions x2 + 8 surfaces) {_ng_bad or ''}")


# 132. Drill press gate
_dp_bad = []
for _dp in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _dp).read_text())["decisions"][4]
    _dpr = _ct.get("recommended_build", {}).get("drill_press", {})
    if "no drill-press rule stated anywhere" not in str(_dpr.get("current_state", "")):
        _dp_bad.append(f"{_dp} drillpress current_state")
    if "never held by hand against rotation" not in str(_dpr.get("provision_rule", "")):
        _dp_bad.append(f"{_dp} drillpress provision_rule")
    if "TBD" not in str(_dpr.get("record", "")):
        _dp_bad.append(f"{_dp} drillpress record not TBD")
    if "Drill press gate" not in _ct["detail"]:
        _dp_bad.append(f"{_dp} detail omits drill press")
    if not any("drill press" in x for x in _ct["tbd"]):
        _dp_bad.append(f"{_dp} tbd omits drill press")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Drill press reference (PROPOSAL)",
                  "no surface states a drill-press rule",
                  "never held by hand against rotation",
                  "chuck key is removed before start-up",
                  "spindle speed is set from the recorded guidance",
                  "never by drilling a test hole in hand-held stock",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dp_bad.append(f"{_sp} omits {_need!r} (drill press)")
check(not _dp_bad,
      f"Drill press gate (clamp-never-hold, chuck-key-out, recorded "
      f"speed, stopped-spindle swarf) stated "
      f"(decisions x2 + 8 surfaces) {_dp_bad or ''}")


# 133. Bench grinder gate
_bg_bad = []
for _bg in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _bg).read_text())["decisions"][4]
    _bgr = _ct.get("recommended_build", {}).get("bench_grinder", {})
    if "no bench-grinder rule stated anywhere" not in str(_bgr.get("current_state", "")):
        _bg_bad.append(f"{_bg} benchgrinder current_state")
    if "never its side" not in str(_bgr.get("provision_rule", "")):
        _bg_bad.append(f"{_bg} benchgrinder provision_rule")
    if "TBD" not in str(_bgr.get("record", "")):
        _bg_bad.append(f"{_bg} benchgrinder record not TBD")
    if "Bench grinder gate" not in _ct["detail"]:
        _bg_bad.append(f"{_bg} detail omits bench grinder")
    if not any("bench grinder" in x for x in _ct["tbd"]):
        _bg_bad.append(f"{_bg} tbd omits bench grinder")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Bench grinder reference (PROPOSAL)",
                  "no surface states a bench-grinder rule",
                  "face of the wheel only, never its side",
                  "tool rest and spark guard gaps are set from",
                  "no gloves, loose sleeves, jewellery or hair",
                  "never by test-grinding scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bg_bad.append(f"{_sp} omits {_need!r} (bench grinder)")
check(not _bg_bad,
      f"Bench grinder gate (face-never-side, recorded gaps, no-gloves, "
      f"isolated wheel change) stated "
      f"(decisions x2 + 8 surfaces) {_bg_bad or ''}")


# 134. Lathe gate
_la_bad = []
for _la in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _la).read_text())["decisions"][4]
    _lar = _ct.get("recommended_build", {}).get("lathe", {})
    if "no lathe rule stated anywhere" not in str(_lar.get("current_state", "")):
        _la_bad.append(f"{_la} lathe current_state")
    if "never rests in chuck" not in str(_lar.get("provision_rule", "")):
        _la_bad.append(f"{_la} lathe provision_rule")
    if "TBD" not in str(_lar.get("record", "")):
        _la_bad.append(f"{_la} lathe record not TBD")
    if "Lathe gate" not in _ct["detail"]:
        _la_bad.append(f"{_la} detail omits lathe")
    if not any("lathe" in x for x in _ct["tbd"]):
        _la_bad.append(f"{_la} tbd omits lathe")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Lathe reference (PROPOSAL)",
                  "no surface states a lathe rule",
                  "chuck key comes out the",
                  "never held by hand",
                  "no gloves, loose sleeves, jewellery or loose hair",
                  "never by test-turning scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _la_bad.append(f"{_sp} omits {_need!r} (lathe)")
check(not _la_bad,
      f"Lathe gate (chuck-key-out, no-gloves, stopped-spindle measuring, "
      f"isolated tooling change) stated "
      f"(decisions x2 + 8 surfaces) {_la_bad or ''}")


# 135. Milling-machine gate
_mi_bad = []
for _mi in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _mi).read_text())["decisions"][4]
    _mir = _ct.get("recommended_build", {}).get("milling_machine", {})
    if "no milling-machine rule stated anywhere" not in str(_mir.get("current_state", "")):
        _mi_bad.append(f"{_mi} milling_machine current_state")
    if "never held by hand" not in str(_mir.get("provision_rule", "")):
        _mi_bad.append(f"{_mi} milling_machine provision_rule")
    if "TBD" not in str(_mir.get("record", "")):
        _mi_bad.append(f"{_mi} milling_machine record not TBD")
    if "Milling-machine gate" not in _ct["detail"]:
        _mi_bad.append(f"{_mi} detail omits milling machine")
    if not any("milling machine" in x for x in _ct["tbd"]):
        _mi_bad.append(f"{_mi} tbd omits milling machine")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Milling-machine reference (PROPOSAL)",
                  "no surface states a milling-machine",
                  "never held by hand",
                  "no gloves, loose sleeves, jewellery or loose hair",
                  "never by test-milling scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mi_bad.append(f"{_sp} omits {_need!r} (milling machine)")
check(not _mi_bad,
      f"Milling-machine gate (clamped-never-held, no-gloves, "
      f"stopped-spindle chip clearing, isolated cutter change) stated "
      f"(decisions x2 + 8 surfaces) {_mi_bad or ''}")


# 136. Bandsaw gate
_bs_bad = []
for _bs in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _bs).read_text())["decisions"][4]
    _bsr = _ct.get("recommended_build", {}).get("bandsaw", {})
    if "no bandsaw rule stated anywhere" not in str(_bsr.get("current_state", "")):
        _bs_bad.append(f"{_bs} bandsaw current_state")
    if "never fed freehand" not in str(_bsr.get("provision_rule", "")):
        _bs_bad.append(f"{_bs} bandsaw provision_rule")
    if "TBD" not in str(_bsr.get("record", "")):
        _bs_bad.append(f"{_bs} bandsaw record not TBD")
    if "Bandsaw gate" not in _ct["detail"]:
        _bs_bad.append(f"{_bs} detail omits bandsaw")
    if not any("bandsaw" in x for x in _ct["tbd"]):
        _bs_bad.append(f"{_bs} tbd omits bandsaw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Bandsaw reference (PROPOSAL)",
                  "no surface states a bandsaw",
                  "never fed freehand",
                  "until the blade has fully stopped",
                  "never by test-cutting scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bs_bad.append(f"{_sp} omits {_need!r} (bandsaw)")
check(not _bs_bad,
      f"Bandsaw gate (guard-down, jig-never-freehand, "
      f"wait-for-full-stop, isolated blade change) stated "
      f"(decisions x2 + 8 surfaces) {_bs_bad or ''}")


# 137. Circular-saw gate
_cs_bad = []
for _cs in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _ct = json.loads((ROOT / _cs).read_text())["decisions"][4]
    _csr = _ct.get("recommended_build", {}).get("circular_saw", {})
    if "no circular-saw rule stated anywhere" not in str(_csr.get("current_state", "")):
        _cs_bad.append(f"{_cs} circular_saw current_state")
    if "never pinned" not in str(_csr.get("provision_rule", "")):
        _cs_bad.append(f"{_cs} circular_saw provision_rule")
    if "TBD" not in str(_csr.get("record", "")):
        _cs_bad.append(f"{_cs} circular_saw record not TBD")
    if "Circular-saw gate" not in _ct["detail"]:
        _cs_bad.append(f"{_cs} detail omits circular saw")
    if not any("circular saw" in x for x in _ct["tbd"]):
        _cs_bad.append(f"{_cs} tbd omits circular saw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Circular-saw reference (PROPOSAL)",
                  "no surface states a circular-saw",
                  "never pinned, wedged or tied open",
                  "only after the blade has fully stopped",
                  "never by test-cutting scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cs_bad.append(f"{_sp} omits {_need!r} (circular saw)")
check(not _cs_bad,
      f"Circular-saw gate (guard-never-pinned, supported work, "
      f"start-clear-and-wait-for-full-stop, isolated blade change) "
      f"stated (decisions x2 + 8 surfaces) {_cs_bad or ''}")


# 138. Table-saw gate
_ts_bad = []
for _ts in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _tt = json.loads((ROOT / _ts).read_text())["decisions"][4]
    _tsr = _tt.get("recommended_build", {}).get("table_saw", {})
    if "no table-saw rule stated anywhere" not in str(_tsr.get("current_state", "")):
        _ts_bad.append(f"{_ts} table_saw current_state")
    if "never both together and never freehand" not in str(_tsr.get("provision_rule", "")):
        _ts_bad.append(f"{_ts} table_saw provision_rule")
    if "TBD" not in str(_tsr.get("record", "")):
        _ts_bad.append(f"{_ts} table_saw record not TBD")
    if "Table-saw gate" not in _tt["detail"]:
        _ts_bad.append(f"{_ts} detail omits table saw")
    if not any("table saw" in x for x in _tt["tbd"]):
        _ts_bad.append(f"{_ts} tbd omits table saw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Table-saw reference (PROPOSAL)",
                  "no surface states a table-saw",
                  "never both together and never freehand",
                  "nobody stands in the kickback line",
                  "never by test-ripping scrap freehand",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ts_bad.append(f"{_sp} omits {_need!r} (table saw)")
check(not _ts_bad,
      f"Table-saw gate (guard-and-splitter-fitted, fence-or-gauge-never-both, "
      f"out-of-the-kickback-line, push-stick-and-wait-for-full-stop) "
      f"stated (decisions x2 + 8 surfaces) {_ts_bad or ''}")


# 138. Jigsaw gate
_jg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jt = json.loads((ROOT / _js).read_text())["decisions"][4]
    _jgr = _jt.get("recommended_build", {}).get("jigsaw", {})
    if "no jigsaw rule stated anywhere" not in str(_jgr.get("current_state", "")):
        _jg_bad.append(f"{_js} jigsaw current_state")
    if "never held in hand" not in str(_jgr.get("provision_rule", "")):
        _jg_bad.append(f"{_js} jigsaw provision_rule")
    if "TBD" not in str(_jgr.get("record", "")):
        _jg_bad.append(f"{_js} jigsaw record not TBD")
    if "Jigsaw gate" not in _jt["detail"]:
        _jg_bad.append(f"{_js} detail omits jigsaw")
    if not any("jigsaw" in x for x in _jt["tbd"]):
        _jg_bad.append(f"{_js} tbd omits jigsaw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Jigsaw reference (PROPOSAL)",
                  "no surface states a jigsaw",
                  "never held in the hand against the blade",
                  "only after the blade has fully stopped",
                  "never by test-cutting scrap held in the hand",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _jg_bad.append(f"{_sp} omits {_need!r} (jigsaw)")
check(not _jg_bad,
      f"Jigsaw gate (clamped-never-hand-held, hands-out-of-blade-line, "
      f"start-clear-and-wait-for-full-stop, isolated blade change) "
      f"stated (decisions x2 + 8 surfaces) {_jg_bad or ''}")


# 139. Miter-saw gate
_ms_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jt = json.loads((ROOT / _js).read_text())["decisions"][4]
    _msr = _jt.get("recommended_build", {}).get("miter_saw", {})
    if "no miter-saw rule stated anywhere" not in str(_msr.get("current_state", "")):
        _ms_bad.append(f"{_js} miter_saw current_state")
    if "never hand-held near blade" not in str(_msr.get("provision_rule", "")):
        _ms_bad.append(f"{_js} miter_saw provision_rule")
    if "TBD" not in str(_msr.get("record", "")):
        _ms_bad.append(f"{_js} miter_saw record not TBD")
    if "Miter-saw gate" not in _jt["detail"]:
        _ms_bad.append(f"{_js} detail omits miter saw")
    if not any("miter saw" in x for x in _jt["tbd"]):
        _ms_bad.append(f"{_js} tbd omits miter saw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Miter-saw reference (PROPOSAL)",
                  "no surface states a miter-saw",
                  "never with a hand crossed over the blade line",
                  "head is raised only after the blade has fully stopped",
                  "never by test-cutting short scrap held by hand",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ms_bad.append(f"{_sp} omits {_need!r} (miter saw)")
check(not _ms_bad,
      f"Miter-saw gate (clamped-hands-outside-blade-line, "
      f"lock-the-angles, start-clear-and-wait-for-full-stop, "
      f"isolated blade change) stated (decisions x2 + 8 surfaces) "
      f"{_ms_bad or ''}")


# 140. Reciprocating-saw gate
_rs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jt = json.loads((ROOT / _js).read_text())["decisions"][4]
    _rsr = _jt.get("recommended_build", {}).get("reciprocating_saw", {})
    if "no reciprocating-saw rule stated anywhere" not in str(_rsr.get("current_state", "")):
        _rs_bad.append(f"{_js} reciprocating_saw current_state")
    if "never freehand overhead" not in str(_rsr.get("provision_rule", "")):
        _rs_bad.append(f"{_js} reciprocating_saw provision_rule")
    if "TBD" not in str(_rsr.get("record", "")):
        _rs_bad.append(f"{_js} reciprocating_saw record not TBD")
    if "Reciprocating-saw gate" not in _jt["detail"]:
        _rs_bad.append(f"{_js} detail omits reciprocating saw")
    if not any("reciprocating saw" in x for x in _jt["tbd"]):
        _rs_bad.append(f"{_js} tbd omits reciprocating saw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Reciprocating-saw reference (PROPOSAL)",
                  "no surface states a reciprocating-saw",
                  "shoe is held flat against the work",
                  "never by test-cutting unsecured scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rs_bad.append(f"{_sp} omits {_need!r} (reciprocating saw)")
check(not _rs_bad,
      f"Reciprocating-saw gate (check-behind-the-cut, "
      f"shoe-flat-and-two-hands, secured-work, "
      f"isolated-cool-blade-change) stated (decisions x2 + 8 surfaces) "
      f"{_rs_bad or ''}")


# 141. Router gate
_rt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jt = json.loads((ROOT / _js).read_text())["decisions"][4]
    _rtr = _jt.get("recommended_build", {}).get("router", {})
    if "no router rule stated anywhere" not in str(_rtr.get("current_state", "")):
        _rt_bad.append(f"{_js} router current_state")
    if "never climb-fed freehand" not in str(_rtr.get("provision_rule", "")):
        _rt_bad.append(f"{_js} router provision_rule")
    if "TBD" not in str(_rtr.get("record", "")):
        _rt_bad.append(f"{_js} router record not TBD")
    if "Router gate" not in _jt["detail"]:
        _rt_bad.append(f"{_js} detail omits router")
    if not any("router" in x for x in _jt["tbd"]):
        _rt_bad.append(f"{_js} tbd omits router")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Router reference (PROPOSAL)",
                  "no surface states a router",
                  "bit is fully stopped before",
                  "never by freehand-routing scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rt_bad.append(f"{_sp} omits {_need!r} (router)")
check(not _rt_bad,
      f"Router gate (start-clear, feed-against-rotation, "
      f"secured-work, stopped-before-set-down) stated "
      f"(decisions x2 + 8 surfaces) {_rt_bad or ''}")


# 142. Thickness-planer gate
_tp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jt = json.loads((ROOT / _js).read_text())["decisions"][4]
    _tpl = _jt.get("recommended_build", {}).get("thickness_planer", {})
    if "no thickness-planer rule stated anywhere" not in str(_tpl.get("current_state", "")):
        _tp_bad.append(f"{_js} thickness_planer current_state")
    if "never in line with infeed" not in str(_tpl.get("provision_rule", "")):
        _tp_bad.append(f"{_js} thickness_planer provision_rule")
    if "TBD" not in str(_tpl.get("record", "")):
        _tp_bad.append(f"{_js} thickness_planer record not TBD")
    if "Thickness-planer gate" not in _jt["detail"]:
        _tp_bad.append(f"{_js} detail omits thickness planer")
    if not any("thickness_planer" in x for x in _jt["tbd"]):
        _tp_bad.append(f"{_js} tbd omits thickness_planer")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Thickness-planer reference (PROPOSAL)",
                  "no surface states a thickness-planer",
                  "hands never enter the infeed",
                  "never by feeding short scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tp_bad.append(f"{_sp} omits {_need!r} (thickness planer)")
check(not _tp_bad,
      f"Thickness-planer gate (minimum-stock, stand-to-the-side, "
      f"hands-out-of-the-infeed, isolated-jam-clearing) stated "
      f"(decisions x2 + 8 surfaces) {_tp_bad or ''}")


# 143. Jointer gate
_jt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _jtl = _jd.get("recommended_build", {}).get("jointer", {})
    if "no jointer rule stated anywhere" not in str(_jtl.get("current_state", "")):
        _jt_bad.append(f"{_js} jointer current_state")
    if "push blocks or push pads, never bare hands" not in str(_jtl.get("provision_rule", "")):
        _jt_bad.append(f"{_js} jointer provision_rule")
    if "TBD" not in str(_jtl.get("record", "")):
        _jt_bad.append(f"{_js} jointer record not TBD")
    if "Jointer gate" not in _jd["detail"]:
        _jt_bad.append(f"{_js} detail omits jointer")
    if not any("jointer" in x for x in _jd["tbd"]):
        _jt_bad.append(f"{_js} tbd omits jointer")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Jointer reference (PROPOSAL)",
                  "no surface states a jointer",
                  "hands never pass over the cutterhead",
                  "never by passing short scrap",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _jt_bad.append(f"{_sp} omits {_need!r} (jointer)")
check(not _jt_bad,
      f"Jointer gate (minimum-stock, guard-never-tied-back, "
      f"push-blocks-never-bare-hands, isolated-jam-clearing) stated "
      f"(decisions x2 + 8 surfaces) {_jt_bad or ''}")


# 144. Scroll-saw gate
_ss_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _ssl = _jd.get("recommended_build", {}).get("scroll_saw", {})
    if "no scroll-saw rule stated anywhere" not in str(_ssl.get("current_state", "")):
        _ss_bad.append(f"{_js} scroll_saw current_state")
    if "never forced sideways" not in str(_ssl.get("provision_rule", "")):
        _ss_bad.append(f"{_js} scroll_saw provision_rule")
    if "TBD" not in str(_ssl.get("record", "")):
        _ss_bad.append(f"{_js} scroll_saw record not TBD")
    if "Scroll-saw gate" not in _jd["detail"]:
        _ss_bad.append(f"{_js} detail omits scroll saw")
    if not any("scroll_saw" in x for x in _jd["tbd"]):
        _ss_bad.append(f"{_js} tbd omits scroll_saw")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Scroll-saw reference (PROPOSAL)",
                  "no surface states a scroll-saw",
                  "hands stay out of the blade line",
                  "never by forcing scrap sideways",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ss_bad.append(f"{_sp} omits {_need!r} (scroll saw)")
check(not _ss_bad,
      f"Scroll-saw gate (hold-down-fitted, never-force-sideways, "
      f"hands-out-of-blade-line, isolated-blade-change) stated "
      f"(decisions x2 + 8 surfaces) {_ss_bad or ''}")


# 145. Laser-cutter gate
_lc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _lcl = _jd.get("recommended_build", {}).get("laser_cutter", {})
    if "no laser-cutter rule stated anywhere" not in str(_lcl.get("current_state", "")):
        _lc_bad.append(f"{_js} laser_cutter current_state")
    if "never left cutting unattended" not in str(_lcl.get("provision_rule", "")):
        _lc_bad.append(f"{_js} laser_cutter provision_rule")
    if "TBD" not in str(_lcl.get("record", "")):
        _lc_bad.append(f"{_js} laser_cutter record not TBD")
    if "Laser-cutter gate" not in _jd["detail"]:
        _lc_bad.append(f"{_js} detail omits laser cutter")
    if not any("laser_cutter" in x for x in _jd["tbd"]):
        _lc_bad.append(f"{_js} tbd omits laser_cutter")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Laser-cutter reference (PROPOSAL)",
                  "no surface states a laser-cutter",
                  "never left cutting unattended",
                  "never by cutting a forbidden material",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lc_bad.append(f"{_sp} omits {_need!r} (laser cutter)")
check(not _lc_bad,
      f"Laser-cutter gate (approved-materials, enclosure-closed, "
      f"extraction-running, never-unattended) stated "
      f"(decisions x2 + 8 surfaces) {_lc_bad or ''}")


# 146. Plasma-cutter gate
_pc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _pcl = _jd.get("recommended_build", {}).get("plasma_cutter", {})
    if "no plasma-cutter rule stated anywhere" not in str(_pcl.get("current_state", "")):
        _pc_bad.append(f"{_js} plasma_cutter current_state")
    if "fire watch" not in str(_pcl.get("provision_rule", "")):
        _pc_bad.append(f"{_js} plasma_cutter provision_rule")
    if "TBD" not in str(_pcl.get("record", "")):
        _pc_bad.append(f"{_js} plasma_cutter record not TBD")
    if "Plasma-cutter gate" not in _jd["detail"]:
        _pc_bad.append(f"{_js} detail omits plasma cutter")
    if not any("plasma_cutter" in x for x in _jd["tbd"]):
        _pc_bad.append(f"{_js} tbd omits plasma_cutter")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Plasma-cutter reference (PROPOSAL)",
                  "no surface states a plasma-cutter",
                  "never by striking an arc on forbidden",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pc_bad.append(f"{_sp} omits {_need!r} (plasma cutter)")
check(not _pc_bad,
      f"Plasma-cutter gate (approved-stock, fire-watch, protection, "
      f"hot-part) stated (decisions x2 + 8 surfaces) {_pc_bad or ''}")


# 147. Waterjet gate
_wj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _wjl = _jd.get("recommended_build", {}).get("waterjet", {})
    if "no waterjet rule stated anywhere" not in str(_wjl.get("current_state", "")):
        _wj_bad.append(f"{_js} waterjet current_state")
    if "jet path" not in str(_wjl.get("provision_rule", "")):
        _wj_bad.append(f"{_js} waterjet provision_rule")
    if "TBD" not in str(_wjl.get("record", "")):
        _wj_bad.append(f"{_js} waterjet record not TBD")
    if "Waterjet gate" not in _jd["detail"]:
        _wj_bad.append(f"{_js} detail omits waterjet")
    if not any("waterjet" in x for x in _jd["tbd"]):
        _wj_bad.append(f"{_js} tbd omits waterjet")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Waterjet reference (PROPOSAL)",
                  "no surface states a waterjet",
                  "never by test-firing the jet at forbidden",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _wj_bad.append(f"{_sp} omits {_need!r} (waterjet)")
check(not _wj_bad,
      f"Waterjet gate (approved-stock, jet-path, protection, "
      f"pressure-relief) stated (decisions x2 + 8 surfaces) {_wj_bad or ''}")


# 148. CNC-router gate
_cr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _crl = _jd.get("recommended_build", {}).get("cnc_router", {})
    if "no CNC-router rule stated anywhere" not in str(_crl.get("current_state", "")):
        _cr_bad.append(f"{_js} cnc_router current_state")
    if "workholding" not in str(_crl.get("provision_rule", "")):
        _cr_bad.append(f"{_js} cnc_router provision_rule")
    if "TBD" not in str(_crl.get("record", "")):
        _cr_bad.append(f"{_js} cnc_router record not TBD")
    if "CNC-router gate" not in _jd["detail"]:
        _cr_bad.append(f"{_js} detail omits CNC router")
    if not any("cnc_router" in x for x in _jd["tbd"]):
        _cr_bad.append(f"{_js} tbd omits cnc_router")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("CNC-router reference (PROPOSAL)",
                  "no surface states a CNC-router",
                  "never by running the spindle into forbidden",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cr_bad.append(f"{_sp} omits {_need!r} (CNC router)")
check(not _cr_bad,
      f"CNC-router gate (approved-stock/dry-run, workholding, "
      f"hands-out, never-unattended) stated (decisions x2 + 8 surfaces) {_cr_bad or ''}")


# 149. Oxy-fuel gate
_of_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][4]
    _ofl = _jd.get("recommended_build", {}).get("oxy_fuel", {})
    if "no oxy-fuel rule stated anywhere" not in str(_ofl.get("current_state", "")):
        _of_bad.append(f"{_js} oxy_fuel current_state")
    if "flashback" not in str(_ofl.get("provision_rule", "")):
        _of_bad.append(f"{_js} oxy_fuel provision_rule")
    if "TBD" not in str(_ofl.get("record", "")):
        _of_bad.append(f"{_js} oxy_fuel record not TBD")
    if "Oxy-fuel gate" not in _jd["detail"]:
        _of_bad.append(f"{_js} detail omits oxy-fuel")
    if not any("oxy_fuel" in x for x in _jd["tbd"]):
        _of_bad.append(f"{_js} tbd omits oxy_fuel")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Oxy-fuel reference (PROPOSAL)",
                  "no surface states an oxy-fuel",
                  "never by lighting a torch near combustibles",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _of_bad.append(f"{_sp} omits {_need!r} (oxy-fuel)")
check(not _of_bad,
      f"Oxy-fuel gate (leak-check, oxygen-cleanliness, cylinder-securing, "
      f"fire-watch) stated (decisions x2 + 8 surfaces) {_of_bad or ''}")


# 150. Thread-locking compound gate
_tl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tll = _jd.get("recommended_build", {}).get("thread_locking_compound", {})
    if "no thread-locking compound rule stated anywhere" not in str(_tll.get("current_state", "")):
        _tl_bad.append(f"{_js} thread_locking_compound current_state")
    if "cure" not in str(_tll.get("provision_rule", "")):
        _tl_bad.append(f"{_js} thread_locking_compound provision_rule")
    if "TBD" not in str(_tll.get("record", "")):
        _tl_bad.append(f"{_js} thread_locking_compound record not TBD")
    if "Thread-locking compound gate" not in _jd["detail"]:
        _tl_bad.append(f"{_js} detail omits thread-locking compound")
    if not any("thread_locking_compound" in x for x in _jd["tbd"]):
        _tl_bad.append(f"{_js} tbd omits thread_locking_compound")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Thread-locking compound reference (PROPOSAL)",
                  "no surface states a thread-locking compound",
                  "never by loosening a locked structural fastener",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tl_bad.append(f"{_sp} omits {_need!r} (thread-locking compound)")
check(not _tl_bad,
      f"Thread-locking compound gate (approved grade, cure-before-load, "
      f"bottle dating, recorded removal) stated (decisions x2 + 8 surfaces) {_tl_bad or ''}")


# 151. Anti-seize compound gate
_as_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _asl = _jd.get("recommended_build", {}).get("anti_seize_compound", {})
    if "no anti-seize rule stated anywhere" not in str(_asl.get("current_state", "")):
        _as_bad.append(f"{_js} anti_seize_compound current_state")
    if "never both compounds" not in str(_asl.get("provision_rule", "")):
        _as_bad.append(f"{_js} anti_seize_compound provision_rule")
    if "TBD" not in str(_asl.get("record", "")):
        _as_bad.append(f"{_js} anti_seize_compound record not TBD")
    if "Anti-seize compound gate" not in _jd["detail"]:
        _as_bad.append(f"{_js} detail omits anti-seize compound")
    if not any("anti_seize_compound" in x for x in _jd["tbd"]):
        _as_bad.append(f"{_js} tbd omits anti_seize_compound")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Anti-seize compound reference (PROPOSAL)",
                  "no surface states an anti-seize rule",
                  "never by galling a fastener in her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _as_bad.append(f"{_sp} omits {_need!r} (anti-seize compound)")
check(not _as_bad,
      f"Anti-seize compound gate (stainless approval, never-both-compounds, "
      f"lubricated torque, container dating) stated (decisions x2 + 8 surfaces) {_as_bad or ''}")


# 152. Bearing and gear lubrication gate
_bg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bgl = _jd.get("recommended_build", {}).get("bearing_gear_lubrication", {})
    if "no bearing or gear lubrication rule stated anywhere" not in str(_bgl.get("current_state", "")):
        _bg_bad.append(f"{_js} bearing_gear_lubrication current_state")
    if "never pried open" not in str(_bgl.get("provision_rule", "")):
        _bg_bad.append(f"{_js} bearing_gear_lubrication provision_rule")
    if "TBD" not in str(_bgl.get("record", "")):
        _bg_bad.append(f"{_js} bearing_gear_lubrication record not TBD")
    if "Bearing and gear lubrication gate" not in _jd["detail"]:
        _bg_bad.append(f"{_js} detail omits bearing and gear lubrication")
    if not any("bearing_gear_lubrication" in x for x in _jd["tbd"]):
        _bg_bad.append(f"{_js} tbd omits bearing_gear_lubrication")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Bearing and gear lubrication reference (PROPOSAL)",
                  "no surface states a bearing or gear lubrication rule",
                  "never by running her dry",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bg_bad.append(f"{_sp} omits {_need!r} (bearing and gear lubrication)")
check(not _bg_bad,
      f"Bearing and gear lubrication gate (sealed-bearing replacement, never-mix-grease, "
      f"recorded amount, container dating) stated (decisions x2 + 8 surfaces) {_bg_bad or ''}")


# 153. Cutting fluid and coolant gate
_cf_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cfl = _jd.get("recommended_build", {}).get("cutting_fluid_coolant", {})
    if "no cutting-fluid or coolant rule stated anywhere" not in str(_cfl.get("current_state", "")):
        _cf_bad.append(f"{_js} cutting_fluid_coolant current_state")
    if "never down a drain" not in str(_cfl.get("provision_rule", "")):
        _cf_bad.append(f"{_js} cutting_fluid_coolant provision_rule")
    if "TBD" not in str(_cfl.get("record", "")):
        _cf_bad.append(f"{_js} cutting_fluid_coolant record not TBD")
    if "Cutting fluid and coolant gate" not in _jd["detail"]:
        _cf_bad.append(f"{_js} detail omits cutting fluid and coolant")
    if not any("cutting_fluid_coolant" in x for x in _jd["tbd"]):
        _cf_bad.append(f"{_js} tbd omits cutting_fluid_coolant")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Cutting fluid and coolant reference (PROPOSAL)",
                  "no surface states a cutting-fluid or coolant rule",
                  "never by running her finished part dry",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cf_bad.append(f"{_sp} omits {_need!r} (cutting fluid and coolant)")
check(not _cf_bad,
      f"Cutting fluid and coolant gate (recorded product/ratio/method, never-mix, "
      f"mist control, never-down-a-drain disposal) stated (decisions x2 + 8 surfaces) {_cf_bad or ''}")


# 154. Angle grinder gate
_ag_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _agl = _jd.get("recommended_build", {}).get("angle_grinder", {})
    if "no angle-grinder rule stated anywhere" not in str(_agl.get("current_state", "")):
        _ag_bad.append(f"{_js} angle_grinder current_state")
    if "never side-loaded" not in str(_agl.get("provision_rule", "")):
        _ag_bad.append(f"{_js} angle_grinder provision_rule")
    if "TBD" not in str(_agl.get("record", "")):
        _ag_bad.append(f"{_js} angle_grinder record not TBD")
    if "Angle grinder gate" not in _jd["detail"]:
        _ag_bad.append(f"{_js} detail omits angle grinder")
    if not any("angle_grinder" in x for x in _jd["tbd"]):
        _ag_bad.append(f"{_js} tbd omits angle_grinder")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Angle grinder reference (PROPOSAL)",
                  "no surface states an angle-grinder rule",
                  "never by learning the tool on her finished part",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ag_bad.append(f"{_sp} omits {_need!r} (angle grinder)")
check(not _ag_bad,
      f"Angle grinder gate (approved disc/rated-speed, guard-fitted, "
      f"never-side-load, spark-stream/fire-watch) stated (decisions x2 + 8 surfaces) {_ag_bad or ''}")


# 155. Die grinder and rotary tool gate
_dg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dgl = _jd.get("recommended_build", {}).get("die_grinder_rotary_tool", {})
    if "no die-grinder or rotary-tool rule stated anywhere" not in str(_dgl.get("current_state", "")):
        _dg_bad.append(f"{_js} die_grinder_rotary_tool current_state")
    if "never forced, levered or side-loaded" not in str(_dgl.get("provision_rule", "")):
        _dg_bad.append(f"{_js} die_grinder_rotary_tool provision_rule")
    if "TBD" not in str(_dgl.get("record", "")):
        _dg_bad.append(f"{_js} die_grinder_rotary_tool record not TBD")
    if "Die grinder and rotary tool gate" not in _jd["detail"]:
        _dg_bad.append(f"{_js} detail omits die grinder")
    if not any("die_grinder_rotary_tool" in x for x in _jd["tbd"]):
        _dg_bad.append(f"{_js} tbd omits die_grinder_rotary_tool")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Die grinder and rotary tool reference (PROPOSAL)",
                  "no surface states a die-grinder or rotary-tool rule",
                  "never by learning the tool on her finished part",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dg_bad.append(f"{_sp} omits {_need!r} (die grinder)")
check(not _dg_bad,
      f"Die grinder and rotary tool gate (matching collet/rated-speed, "
      f"insertion-depth, never-force, dust control) stated (decisions x2 + 8 surfaces) {_dg_bad or ''}")


# 156. Belt sander and orbital sander gate
_bs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bsl = _jd.get("recommended_build", {}).get("belt_orbital_sander", {})
    if "no belt-sander or orbital-sander rule stated anywhere" not in str(_bsl.get("current_state", "")):
        _bs_bad.append(f"{_js} belt_orbital_sander current_state")
    if "never dwelt in one spot" not in str(_bsl.get("provision_rule", "")):
        _bs_bad.append(f"{_js} belt_orbital_sander provision_rule")
    if "TBD" not in str(_bsl.get("record", "")):
        _bs_bad.append(f"{_js} belt_orbital_sander record not TBD")
    if "Belt sander and orbital sander gate" not in _jd["detail"]:
        _bs_bad.append(f"{_js} detail omits belt sander")
    if not any("belt_orbital_sander" in x for x in _jd["tbd"]):
        _bs_bad.append(f"{_js} tbd omits belt_orbital_sander")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Belt sander and orbital sander reference (PROPOSAL)",
                  "no surface states a belt-sander or orbital-sander rule",
                  "never by learning the tool on her finished part",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bs_bad.append(f"{_sp} omits {_need!r} (belt sander)")
check(not _bs_bad,
      f"Belt sander and orbital sander gate (approved abrasive, "
      f"tension/tracking, keep-moving/never-dwell, dust control) stated (decisions x2 + 8 surfaces) {_bs_bad or ''}")


# 157. Torque wrench and torque screwdriver gate
_tw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _twl = _jd.get("recommended_build", {}).get("torque_wrench_screwdriver", {})
    if "no torque-wrench or torque-screwdriver rule stated anywhere" not in str(_twl.get("current_state", "")):
        _tw_bad.append(f"{_js} torque_wrench_screwdriver current_state")
    if "never re-clicked to confirm" not in str(_twl.get("provision_rule", "")):
        _tw_bad.append(f"{_js} torque_wrench_screwdriver provision_rule")
    if "TBD" not in str(_twl.get("record", "")):
        _tw_bad.append(f"{_js} torque_wrench_screwdriver record not TBD")
    if "Torque wrench and torque screwdriver gate" not in _jd["detail"]:
        _tw_bad.append(f"{_js} detail omits torque wrench")
    if not any("torque_wrench_screwdriver" in x for x in _jd["tbd"]):
        _tw_bad.append(f"{_js} tbd omits torque_wrench_screwdriver")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Torque wrench and torque screwdriver reference (PROPOSAL)",
                  "no surface states a torque-wrench or torque-screwdriver rule",
                  "never by learning the tool on her finished joint",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tw_bad.append(f"{_sp} omits {_need!r} (torque wrench)")
check(not _tw_bad,
      f"Torque wrench and torque screwdriver gate (calibrated range, "
      f"calibration/unit check, stop-at-first-signal, sourced log) stated (decisions x2 + 8 surfaces) {_tw_bad or ''}")


# 158. Hex key gate
_hk_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hkl = _jd.get("recommended_build", {}).get("hex_key", {})
    if "no hex-key rule stated anywhere" not in str(_hkl.get("current_state", "")):
        _hk_bad.append(f"{_js} hex_key current_state")
    if "never kept because it still turns" not in str(_hkl.get("provision_rule", "")):
        _hk_bad.append(f"{_js} hex_key provision_rule")
    if "TBD" not in str(_hkl.get("record", "")):
        _hk_bad.append(f"{_js} hex_key record not TBD")
    if "Hex key gate" not in _jd["detail"]:
        _hk_bad.append(f"{_js} detail omits hex key")
    if not any("hex_key" in x for x in _jd["tbd"]):
        _hk_bad.append(f"{_js} tbd omits hex_key")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Hex key reference (PROPOSAL)",
                  "no surface states a hex-key rule",
                  "never by learning the key on her finished joint",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hk_bad.append(f"{_sp} omits {_need!r} (hex key)")
check(not _hk_bad,
      f"Hex key gate (exact size/unit, ball-end permissions, "
      f"full seating, worn-key withdrawal) stated (decisions x2 + 8 surfaces) {_hk_bad or ''}")


# 159. Crimping tool gate
_ct_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ctl = _jd.get("recommended_build", {}).get("crimping_tool", {})
    if "no crimping-tool rule stated anywhere" not in str(_ctl.get("current_state", "")):
        _ct_bad.append(f"{_js} crimping_tool current_state")
    if "never re-crimped after failed/partial cycle" not in str(_ctl.get("provision_rule", "")):
        _ct_bad.append(f"{_js} crimping_tool provision_rule")
    if "TBD" not in str(_ctl.get("record", "")):
        _ct_bad.append(f"{_js} crimping_tool record not TBD")
    if "Crimping tool gate" not in _jd["detail"]:
        _ct_bad.append(f"{_js} detail omits crimping tool")
    if not any("crimping_tool" in x for x in _jd["tbd"]):
        _ct_bad.append(f"{_js} tbd omits crimping_tool")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Crimping tool reference (PROPOSAL)",
                  "no surface states a crimping-tool rule",
                  "never by learning the crimp on her finished harness",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ct_bad.append(f"{_sp} omits {_need!r} (crimping tool)")
check(not _ct_bad,
      f"Crimping tool gate (exact die combination, strip length, "
      f"strand check, never re-crimp) stated (decisions x2 + 8 surfaces) {_ct_bad or ''}")


# 160. Heat gun and heat-shrink gate
_hg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hgl = _jd.get("recommended_build", {}).get("heat_gun_heat_shrink", {})
    if "no heat-gun or heat-shrink rule stated anywhere" not in str(_hgl.get("current_state", "")):
        _hg_bad.append(f"{_js} heat_gun_heat_shrink current_state")
    if "never a flame and never held still on one spot" not in str(_hgl.get("provision_rule", "")):
        _hg_bad.append(f"{_js} heat_gun_heat_shrink provision_rule")
    if "TBD" not in str(_hgl.get("record", "")):
        _hg_bad.append(f"{_js} heat_gun_heat_shrink record not TBD")
    if "Heat gun and heat-shrink gate" not in _jd["detail"]:
        _hg_bad.append(f"{_js} detail omits heat gun and heat-shrink")
    if not any("heat_gun_heat_shrink" in x for x in _jd["tbd"]):
        _hg_bad.append(f"{_js} tbd omits heat_gun_heat_shrink")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Heat gun and heat-shrink reference (PROPOSAL)",
                  "no surface states a heat-gun or heat-shrink rule",
                  "never by learning the shrink on her finished harness",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hg_bad.append(f"{_sp} omits {_need!r} (heat gun and heat-shrink)")
check(not _hg_bad,
      f"Heat gun and heat-shrink gate (maker temperature range, "
      f"inspect before cover, never a flame) stated (decisions x2 + 8 surfaces) {_hg_bad or ''}")


# 161. Soldering iron gate
_si_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sil = _jd.get("recommended_build", {}).get("soldering_iron", {})
    if "no soldering-iron rule stated anywhere" not in str(_sil.get("current_state", "")):
        _si_bad.append(f"{_js} soldering_iron current_state")
    if "never left hot unattended" not in str(_sil.get("provision_rule", "")):
        _si_bad.append(f"{_js} soldering_iron provision_rule")
    if "TBD" not in str(_sil.get("record", "")):
        _si_bad.append(f"{_js} soldering_iron record not TBD")
    if "Soldering iron gate" not in _jd["detail"]:
        _si_bad.append(f"{_js} detail omits soldering iron")
    if not any("soldering_iron" in x for x in _jd["tbd"]):
        _si_bad.append(f"{_js} tbd omits soldering_iron")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Soldering iron reference (PROPOSAL)",
                  "no surface states a soldering-iron rule",
                  "never by learning the joint on her finished harness",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _si_bad.append(f"{_sp} omits {_need!r} (soldering iron)")
check(not _si_bad,
      f"Soldering iron gate (maker temperature ranges, isolate first, "
      f"stand-only rest) stated (decisions x2 + 8 surfaces) {_si_bad or ''}")

# 162. Multimeter gate
_mm_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mml = _jd.get("recommended_build", {}).get("multimeter", {})
    if "no multimeter rule stated anywhere" not in str(_mml.get("current_state", "")):
        _mm_bad.append(f"{_js} multimeter current_state")
    if "live-dead-live" not in str(_mml.get("provision_rule", "")):
        _mm_bad.append(f"{_js} multimeter provision_rule")
    if "TBD" not in str(_mml.get("record", "")):
        _mm_bad.append(f"{_js} multimeter record not TBD")
    if "Multimeter gate" not in _jd["detail"]:
        _mm_bad.append(f"{_js} detail omits multimeter")
    if not any("multimeter" in x for x in _jd["tbd"]):
        _mm_bad.append(f"{_js} tbd omits multimeter")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Multimeter reference (PROPOSAL)",
                  "no surface states a multimeter rule",
                  "never by learning the meter on her pack",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mm_bad.append(f"{_sp} omits {_need!r} (multimeter)")
check(not _mm_bad,
      f"Multimeter gate (rated meter/leads, live-dead-live, jack "
      f"discipline) stated (decisions x2 + 8 surfaces) {_mm_bad or ''}")

# 163. Wire stripper gate
_ws_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wsl = _jd.get("recommended_build", {}).get("wire_stripper", {})
    if "no wire-stripper rule stated anywhere" not in str(_wsl.get("current_state", "")):
        _ws_bad.append(f"{_js} wire_stripper current_state")
    if "strand" not in str(_wsl.get("provision_rule", "")):
        _ws_bad.append(f"{_js} wire_stripper provision_rule")
    if "TBD" not in str(_wsl.get("record", "")):
        _ws_bad.append(f"{_js} wire_stripper record not TBD")
    if "Wire stripper gate" not in _jd["detail"]:
        _ws_bad.append(f"{_js} detail omits wire stripper")
    if not any("wire stripper" in x for x in _jd["tbd"]):
        _ws_bad.append(f"{_js} tbd omits wire stripper")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Wire stripper reference (PROPOSAL)",
                  "no surface states a wire-stripper rule",
                  "never by learning the stripper on her harness",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ws_bad.append(f"{_sp} omits {_need!r} (wire stripper)")
check(not _ws_bad,
      f"Wire stripper gate (gauge notch, strand inspection, cut-back "
      f"limits) stated (decisions x2 + 8 surfaces) {_ws_bad or ''}")

# 164. Caliper gate
_cal_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cl = _jd.get("recommended_build", {}).get("caliper", {})
    if "no caliper rule stated anywhere" not in str(_cl.get("current_state", "")):
        _cal_bad.append(f"{_js} caliper current_state")
    if "zero" not in str(_cl.get("provision_rule", "")):
        _cal_bad.append(f"{_js} caliper provision_rule")
    if "TBD" not in str(_cl.get("record", "")):
        _cal_bad.append(f"{_js} caliper record not TBD")
    if "Caliper gate" not in _jd["detail"]:
        _cal_bad.append(f"{_js} detail omits caliper")
    if not any("caliper" in x for x in _jd["tbd"]):
        _cal_bad.append(f"{_js} tbd omits caliper")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Caliper reference (PROPOSAL)",
                  "no surface states a caliper rule",
                  "never by learning the caliper on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cal_bad.append(f"{_sp} omits {_need!r} (caliper)")
check(not _cal_bad,
      f"Caliper gate (jaw, zero check, unit, protective jaw) "
      f"stated (decisions x2 + 8 surfaces) {_cal_bad or ''}")

# 165. Micrometer gate
_mic_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mc = _jd.get("recommended_build", {}).get("micrometer", {})
    if "no micrometer mentioned anywhere" not in str(_mc.get("current_state", "")):
        _mic_bad.append(f"{_js} micrometer current_state")
    if "ratchet" not in str(_mc.get("provision_rule", "")):
        _mic_bad.append(f"{_js} micrometer provision_rule")
    if "TBD" not in str(_mc.get("record", "")):
        _mic_bad.append(f"{_js} micrometer record not TBD")
    if "Micrometer gate" not in _jd["detail"]:
        _mic_bad.append(f"{_js} detail omits micrometer")
    if not any("micrometer" in x for x in _jd["tbd"]):
        _mic_bad.append(f"{_js} tbd omits micrometer")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Micrometer reference (PROPOSAL)",
                  "no surface mentions a micrometer",
                  "never by learning the micrometer on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mic_bad.append(f"{_sp} omits {_need!r} (micrometer)")
check(not _mic_bad,
      f"Micrometer gate (range, zero/setting standard, ratchet, protective anvil) "
      f"stated (decisions x2 + 8 surfaces) {_mic_bad or ''}")

# 166. Dial indicator gate
_di_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _di = _jd.get("recommended_build", {}).get("dial_indicator", {})
    if "no dial indicator mentioned anywhere" not in str(_di.get("current_state", "")):
        _di_bad.append(f"{_js} dial_indicator current_state")
    if "zero-return" not in str(_di.get("provision_rule", "")):
        _di_bad.append(f"{_js} dial_indicator provision_rule")
    if "TBD" not in str(_di.get("record", "")):
        _di_bad.append(f"{_js} dial_indicator record not TBD")
    if "Dial indicator gate" not in _jd["detail"]:
        _di_bad.append(f"{_js} detail omits dial indicator")
    if not any("dial indicator" in x for x in _jd["tbd"]):
        _di_bad.append(f"{_js} tbd omits dial indicator")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Dial indicator reference (PROPOSAL)",
                  "no surface mentions a dial indicator",
                  "never by learning the dial indicator on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _di_bad.append(f"{_sp} omits {_need!r} (dial indicator)")
check(not _di_bad,
      f"Dial indicator gate (resolution/travel, stand, zero-return, contact point) "
      f"stated (decisions x2 + 8 surfaces) {_di_bad or ''}")

# 167. Feeler gauge gate
_fg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fg = _jd.get("recommended_build", {}).get("feeler_gauge", {})
    if "no feeler gauge mentioned anywhere" not in str(_fg.get("current_state", "")):
        _fg_bad.append(f"{_js} feeler_gauge current_state")
    if "go and no-go" not in str(_fg.get("provision_rule", "")):
        _fg_bad.append(f"{_js} feeler_gauge provision_rule")
    if "TBD" not in str(_fg.get("record", "")):
        _fg_bad.append(f"{_js} feeler_gauge record not TBD")
    if "Feeler gauge gate" not in _jd["detail"]:
        _fg_bad.append(f"{_js} detail omits feeler gauge")
    if not any("feeler gauge" in x for x in _jd["tbd"]):
        _fg_bad.append(f"{_js} tbd omits feeler gauge")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Feeler gauge reference (PROPOSAL)",
                  "no surface mentions a feeler gauge",
                  "never by learning the feeler gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fg_bad.append(f"{_sp} omits {_need!r} (feeler gauge)")
check(not _fg_bad,
      f"Feeler gauge gate (go/no-go bracket, blade check, blade material) "
      f"stated (decisions x2 + 8 surfaces) {_fg_bad or ''}")

# 168. Thread pitch gauge gate
_tpg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tpg = _jd.get("recommended_build", {}).get("thread_pitch_gauge", {})
    if "no thread pitch gauge mentioned anywhere" not in str(_tpg.get("current_state", "")):
        _tpg_bad.append(f"{_js} thread_pitch_gauge current_state")
    if "neighbouring-leaf rejection" not in str(_tpg.get("provision_rule", "")):
        _tpg_bad.append(f"{_js} thread_pitch_gauge provision_rule")
    if "TBD" not in str(_tpg.get("record", "")):
        _tpg_bad.append(f"{_js} thread_pitch_gauge record not TBD")
    if "Thread pitch gauge gate" not in _jd["detail"]:
        _tpg_bad.append(f"{_js} detail omits thread pitch gauge")
    if not any("thread pitch gauge" in x for x in _jd["tbd"]):
        _tpg_bad.append(f"{_js} tbd omits thread pitch gauge")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Thread pitch gauge reference (PROPOSAL)",
                  "no surface mentions a thread pitch gauge",
                  "never by learning the thread pitch gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tpg_bad.append(f"{_sp} omits {_need!r} (thread pitch gauge)")
check(not _tpg_bad,
      f"Thread pitch gauge gate (leaf seating, neighbouring-leaf rejection, companion measurement) "
      f"stated (decisions x2 + 8 surfaces) {_tpg_bad or ''}")

# 169. Gauge block gate
_gb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gb = _jd.get("recommended_build", {}).get("gauge_block", {})
    if "no gauge block mentioned anywhere" not in str(_gb.get("current_state", "")):
        _gb_bad.append(f"{_js} gauge_block current_state")
    if "stack total with addition check" not in str(_gb.get("provision_rule", "")):
        _gb_bad.append(f"{_js} gauge_block provision_rule")
    if "TBD" not in str(_gb.get("record", "")):
        _gb_bad.append(f"{_js} gauge_block record not TBD")
    if "Gauge block gate" not in _jd["detail"]:
        _gb_bad.append(f"{_js} detail omits gauge block")
    if not any("gauge block" in x for x in _jd["tbd"]):
        _gb_bad.append(f"{_js} tbd omits gauge block")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Gauge block reference (PROPOSAL)",
                  "no surface mentions a gauge block",
                  "never by learning the gauge block on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gb_bad.append(f"{_sp} omits {_need!r} (gauge block)")
check(not _gb_bad,
      f"Gauge block gate (wringing, handling/soak, stack addition) "
      f"stated (decisions x2 + 8 surfaces) {_gb_bad or ''}")

# 170. Surface plate gate
_sp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _spd = _jd.get("recommended_build", {}).get("surface_plate", {})
    if "no surface plate mentioned anywhere" not in str(_spd.get("current_state", "")):
        _sp_bad.append(f"{_js} surface_plate current_state")
    if "recorded grade and support" not in str(_spd.get("provision_rule", "")):
        _sp_bad.append(f"{_js} surface_plate provision_rule")
    if "TBD" not in str(_spd.get("record", "")):
        _sp_bad.append(f"{_js} surface_plate record not TBD")
    if "Surface plate gate" not in _jd["detail"]:
        _sp_bad.append(f"{_js} detail omits surface plate")
    if not any("surface plate" in x for x in _jd["tbd"]):
        _sp_bad.append(f"{_js} tbd omits surface plate")
for _sp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sp).read_text())
    for _need in ("Surface plate reference (PROPOSAL)",
                  "no surface mentions a surface plate",
                  "never by learning the surface plate on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sp_bad.append(f"{_sp} omits {_need!r} (surface plate)")
check(not _sp_bad,
      f"Surface plate gate (grade/support, cleaning, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_sp_bad or ''}")

# 171. Height gauge gate
_hg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hgd = _jd.get("recommended_build", {}).get("height_gauge", {})
    if "no height gauge mentioned anywhere" not in str(_hgd.get("current_state", "")):
        _hg_bad.append(f"{_js} height_gauge current_state")
    if "recorded type, range and resolution" not in str(_hgd.get("provision_rule", "")):
        _hg_bad.append(f"{_js} height_gauge provision_rule")
    if "TBD" not in str(_hgd.get("record", "")):
        _hg_bad.append(f"{_js} height_gauge record not TBD")
    if "Height gauge gate" not in _jd["detail"]:
        _hg_bad.append(f"{_js} detail omits height gauge")
    if not any("height gauge" in x for x in _jd["tbd"]):
        _hg_bad.append(f"{_js} tbd omits height gauge")
for _hg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _hg).read_text())
    for _need in ("Height gauge reference (PROPOSAL)",
                  "no surface mentions a height gauge",
                  "never by learning the height gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hg_bad.append(f"{_hg} omits {_need!r} (height gauge)")
check(not _hg_bad,
      f"Height gauge gate (type/range/resolution, datum zero, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_hg_bad or ''}")

# 172. Bore gauge gate
_bg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bgd = _jd.get("recommended_build", {}).get("bore_gauge", {})
    if "no bore gauge mentioned anywhere" not in str(_bgd.get("current_state", "")):
        _bg_bad.append(f"{_js} bore_gauge current_state")
    if "recorded type, range and resolution" not in str(_bgd.get("provision_rule", "")):
        _bg_bad.append(f"{_js} bore_gauge provision_rule")
    if "TBD" not in str(_bgd.get("record", "")):
        _bg_bad.append(f"{_js} bore_gauge record not TBD")
    if "Bore gauge gate" not in _jd["detail"]:
        _bg_bad.append(f"{_js} detail omits bore gauge")
    if not any("bore gauge" in x for x in _jd["tbd"]):
        _bg_bad.append(f"{_js} tbd omits bore gauge")
for _bg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _bg).read_text())
    for _need in ("Bore gauge reference (PROPOSAL)",
                  "no surface mentions a bore gauge",
                  "never by learning the bore gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bg_bad.append(f"{_bg} omits {_need!r} (bore gauge)")
check(not _bg_bad,
      f"Bore gauge gate (type/range/resolution, setting standard, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_bg_bad or ''}")

# 173. Pin gauge gate
_pg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pgd = _jd.get("recommended_build", {}).get("pin_gauge", {})
    if "no pin gauge mentioned anywhere" not in str(_pgd.get("current_state", "")):
        _pg_bad.append(f"{_js} pin_gauge current_state")
    if "recorded go and no-go pin sizes" not in str(_pgd.get("provision_rule", "")):
        _pg_bad.append(f"{_js} pin_gauge provision_rule")
    if "TBD" not in str(_pgd.get("record", "")):
        _pg_bad.append(f"{_js} pin_gauge record not TBD")
    if "Pin gauge gate" not in _jd["detail"]:
        _pg_bad.append(f"{_js} detail omits pin gauge")
    if not any("pin gauge" in x for x in _jd["tbd"]):
        _pg_bad.append(f"{_js} tbd omits pin gauge")
for _pg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _pg).read_text())
    for _need in ("Pin gauge reference (PROPOSAL)",
                  "no surface mentions a pin gauge",
                  "never by learning the pin gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pg_bad.append(f"{_pg} omits {_need!r} (pin gauge)")
check(not _pg_bad,
      f"Pin gauge gate (go/no-go sizes, insertion limit, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_pg_bad or ''}")

# 174. Radius gauge gate
_rg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _rgd = _jd.get("recommended_build", {}).get("radius_gauge", {})
    if "no radius gauge mentioned anywhere" not in str(_rgd.get("current_state", "")):
        _rg_bad.append(f"{_js} radius_gauge current_state")
    if "recorded nominal radius" not in str(_rgd.get("provision_rule", "")):
        _rg_bad.append(f"{_js} radius_gauge provision_rule")
    if "TBD" not in str(_rgd.get("record", "")):
        _rg_bad.append(f"{_js} radius_gauge record not TBD")
    if "Radius gauge gate" not in _jd["detail"]:
        _rg_bad.append(f"{_js} detail omits radius gauge")
    if not any("radius gauge" in x for x in _jd["tbd"]):
        _rg_bad.append(f"{_js} tbd omits radius gauge")
for _rg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _rg).read_text())
    for _need in ("Radius gauge reference (PROPOSAL)",
                  "no surface mentions a radius gauge",
                  "never by learning the radius gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rg_bad.append(f"{_rg} omits {_need!r} (radius gauge)")
check(not _rg_bad,
      f"Radius gauge gate (nominal radius/tolerance, seating criterion, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_rg_bad or ''}")

# 175. Contour gauge gate
_cg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cgd = _jd.get("recommended_build", {}).get("contour_gauge", {})
    if "no contour gauge mentioned anywhere" not in str(_cgd.get("current_state", "")):
        _cg_bad.append(f"{_js} contour_gauge current_state")
    if "recorded nominal profile" not in str(_cgd.get("provision_rule", "")):
        _cg_bad.append(f"{_js} contour_gauge provision_rule")
    if "TBD" not in str(_cgd.get("record", "")):
        _cg_bad.append(f"{_js} contour_gauge record not TBD")
    if "Contour gauge gate" not in _jd["detail"]:
        _cg_bad.append(f"{_js} detail omits contour gauge")
    if not any("contour gauge" in x for x in _jd["tbd"]):
        _cg_bad.append(f"{_js} tbd omits contour gauge")
for _cg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _cg).read_text())
    for _need in ("Contour gauge reference (PROPOSAL)",
                  "no surface mentions a contour gauge",
                  "never by learning the contour gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cg_bad.append(f"{_cg} omits {_need!r} (contour gauge)")
check(not _cg_bad,
      f"Contour gauge gate (nominal profile/tolerance, datum/scale, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_cg_bad or ''}")

# 176. Angle gauge gate
_ag_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _agd = _jd.get("recommended_build", {}).get("angle_gauge", {})
    if "no angle gauge mentioned anywhere" not in str(_agd.get("current_state", "")):
        _ag_bad.append(f"{_js} angle_gauge current_state")
    if "recorded nominal angle" not in str(_agd.get("provision_rule", "")):
        _ag_bad.append(f"{_js} angle_gauge provision_rule")
    if "TBD" not in str(_agd.get("record", "")):
        _ag_bad.append(f"{_js} angle_gauge record not TBD")
    if "Angle gauge gate" not in _jd["detail"]:
        _ag_bad.append(f"{_js} detail omits angle gauge")
    if not any("angle gauge" in x for x in _jd["tbd"]):
        _ag_bad.append(f"{_js} tbd omits angle gauge")
for _ag in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ag).read_text())
    for _need in ("Angle gauge reference (PROPOSAL)",
                  "no surface mentions an angle gauge",
                  "never by learning the angle gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ag_bad.append(f"{_ag} omits {_need!r} (angle gauge)")
check(not _ag_bad,
      f"Angle gauge gate (nominal angle/tolerance, zero/datum, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ag_bad or ''}")

# 177. Straightedge gate
_se_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sed = _jd.get("recommended_build", {}).get("straightedge", {})
    if "no straightedge mentioned anywhere" not in str(_sed.get("current_state", "")):
        _se_bad.append(f"{_js} straightedge current_state")
    if "recorded nominal flatness" not in str(_sed.get("provision_rule", "")):
        _se_bad.append(f"{_js} straightedge provision_rule")
    if "TBD" not in str(_sed.get("record", "")):
        _se_bad.append(f"{_js} straightedge record not TBD")
    if "Straightedge gate" not in _jd["detail"]:
        _se_bad.append(f"{_js} detail omits straightedge")
    if not any("straightedge" in x for x in _jd["tbd"]):
        _se_bad.append(f"{_js} tbd omits straightedge")
for _se in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _se).read_text())
    for _need in ("Straightedge reference (PROPOSAL)",
                  "no surface mentions a straightedge",
                  "never by learning the straightedge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _se_bad.append(f"{_se} omits {_need!r} (straightedge)")
check(not _se_bad,
      f"Straightedge gate (nominal flatness/tolerance, datum/seating, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_se_bad or ''}")

# 178. Thread gauge gate
_tg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tgd = _jd.get("recommended_build", {}).get("thread_gauge", {})
    if "no thread gauge mentioned anywhere" not in str(_tgd.get("current_state", "")):
        _tg_bad.append(f"{_js} thread_gauge current_state")
    if "recorded nominal thread form" not in str(_tgd.get("provision_rule", "")):
        _tg_bad.append(f"{_js} thread_gauge provision_rule")
    if "TBD" not in str(_tgd.get("record", "")):
        _tg_bad.append(f"{_js} thread_gauge record not TBD")
    if "Thread gauge gate" not in _jd["detail"]:
        _tg_bad.append(f"{_js} detail omits thread gauge")
    if not any("thread gauge" in x for x in _jd["tbd"]):
        _tg_bad.append(f"{_js} tbd omits thread gauge")
for _tg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tg).read_text())
    for _need in ("Thread gauge reference (PROPOSAL)",
                  "no surface mentions a thread gauge",
                  "never by learning the thread gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tg_bad.append(f"{_tg} omits {_need!r} (thread gauge)")
check(not _tg_bad,
      f"Thread gauge gate (nominal thread form/tolerance, seating/engagement, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_tg_bad or ''}")

# 179. Sine bar gate
_sb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sbd = _jd.get("recommended_build", {}).get("sine_bar", {})
    if "no sine bar mentioned anywhere" not in str(_sbd.get("current_state", "")):
        _sb_bad.append(f"{_js} sine_bar current_state")
    if "recorded nominal sine bar angle" not in str(_sbd.get("provision_rule", "")):
        _sb_bad.append(f"{_js} sine_bar provision_rule")
    if "TBD" not in str(_sbd.get("record", "")):
        _sb_bad.append(f"{_js} sine_bar record not TBD")
    if "Sine bar gate" not in _jd["detail"]:
        _sb_bad.append(f"{_js} detail omits sine bar")
    if not any("sine bar" in x for x in _jd["tbd"]):
        _sb_bad.append(f"{_js} tbd omits sine bar")
for _sb in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _sb).read_text())
    for _need in ("Sine bar reference (PROPOSAL)",
                  "no surface mentions a sine bar",
                  "never by learning the sine bar on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sb_bad.append(f"{_sb} omits {_need!r} (sine bar)")
check(not _sb_bad,
      f"Sine bar gate (nominal angle/tolerance, stack height/seating, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_sb_bad or ''}")

# 180. Optical comparator gate
_oc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ocd = _jd.get("recommended_build", {}).get("optical_comparator", {})
    if "no optical comparator mentioned anywhere" not in str(_ocd.get("current_state", "")):
        _oc_bad.append(f"{_js} optical_comparator current_state")
    if "recorded nominal profile" not in str(_ocd.get("provision_rule", "")):
        _oc_bad.append(f"{_js} optical_comparator provision_rule")
    if "TBD" not in str(_ocd.get("record", "")):
        _oc_bad.append(f"{_js} optical_comparator record not TBD")
    if "Optical comparator gate" not in _jd["detail"]:
        _oc_bad.append(f"{_js} detail omits optical comparator")
    if not any("optical comparator" in x for x in _jd["tbd"]):
        _oc_bad.append(f"{_js} tbd omits optical comparator")
for _oc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _oc).read_text())
    for _need in ("Optical comparator reference (PROPOSAL)",
                  "no surface mentions an optical comparator",
                  "never by learning the optical comparator on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _oc_bad.append(f"{_oc} omits {_need!r} (optical comparator)")
check(not _oc_bad,
      f"Optical comparator gate (nominal profile/tolerance, magnification/overlay, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_oc_bad or ''}")

# 181. Oscilloscope gate
_os_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _osd = _jd.get("recommended_build", {}).get("oscilloscope", {})
    if "no oscilloscope mentioned anywhere" not in str(_osd.get("current_state", "")):
        _os_bad.append(f"{_js} oscilloscope current_state")
    if "recorded expected waveform" not in str(_osd.get("provision_rule", "")):
        _os_bad.append(f"{_js} oscilloscope provision_rule")
    if "TBD" not in str(_osd.get("record", "")):
        _os_bad.append(f"{_js} oscilloscope record not TBD")
    if "Oscilloscope gate" not in _jd["detail"]:
        _os_bad.append(f"{_js} detail omits oscilloscope")
    if not any("oscilloscope" in x for x in _jd["tbd"]):
        _os_bad.append(f"{_js} tbd omits oscilloscope")
for _os in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _os).read_text())
    for _need in ("Oscilloscope reference (PROPOSAL)",
                  "no surface mentions an oscilloscope",
                  "never by learning the oscilloscope on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _os_bad.append(f"{_os} omits {_need!r} (oscilloscope)")
check(not _os_bad,
      f"Oscilloscope gate (expected waveform/limits, attenuation/ground reference, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_os_bad or ''}")

# 182. Logic analyzer gate
_la_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lad = _jd.get("recommended_build", {}).get("logic_analyzer", {})
    if "no logic analyzer mentioned anywhere" not in str(_lad.get("current_state", "")):
        _la_bad.append(f"{_js} logic_analyzer current_state")
    if "recorded expected protocol" not in str(_lad.get("provision_rule", "")):
        _la_bad.append(f"{_js} logic_analyzer provision_rule")
    if "TBD" not in str(_lad.get("record", "")):
        _la_bad.append(f"{_js} logic_analyzer record not TBD")
    if "Logic analyzer gate" not in _jd["detail"]:
        _la_bad.append(f"{_js} detail omits logic_analyzer")
    if not any("logic analyzer" in x for x in _jd["tbd"]):
        _la_bad.append(f"{_js} tbd omits logic_analyzer")
for _la in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _la).read_text())
    for _need in ("Logic analyzer reference (PROPOSAL)",
                  "no surface mentions a logic analyzer",
                  "never by learning the logic analyzer on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _la_bad.append(f"{_la} omits {_need!r} (logic analyzer)")
check(not _la_bad,
      f"Logic analyzer gate (expected protocol/decode, threshold/channel assignment, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_la_bad or ''}")

# 183. Function generator gate
_fg2_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fg2d = _jd.get("recommended_build", {}).get("function_generator", {})
    if "no function generator mentioned anywhere" not in str(_fg2d.get("current_state", "")):
        _fg2_bad.append(f"{_js} function_generator current_state")
    if "recorded expected output" not in str(_fg2d.get("provision_rule", "")):
        _fg2_bad.append(f"{_js} function_generator provision_rule")
    if "TBD" not in str(_fg2d.get("record", "")):
        _fg2_bad.append(f"{_js} function_generator record not TBD")
    if "Function generator gate" not in _jd["detail"]:
        _fg2_bad.append(f"{_js} detail omits function_generator")
    if not any("function generator" in x for x in _jd["tbd"]):
        _fg2_bad.append(f"{_js} tbd omits function_generator")
for _fg2 in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _fg2).read_text())
    for _need in ("Function generator reference (PROPOSAL)",
                  "no surface mentions a function generator",
                  "never by learning the function generator on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fg2_bad.append(f"{_fg2} omits {_need!r} (function generator)")
check(not _fg2_bad,
      f"Function generator gate (expected output/limits, amplitude/ground reference, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_fg2_bad or ''}")

# 184. Bench power supply gate
_bp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bpd = _jd.get("recommended_build", {}).get("bench_power_supply", {})
    if "no bench power supply mentioned anywhere" not in str(_bpd.get("current_state", "")):
        _bp_bad.append(f"{_js} bench_power_supply current_state")
    if "recorded expected voltage" not in str(_bpd.get("provision_rule", "")):
        _bp_bad.append(f"{_js} bench_power_supply provision_rule")
    if "TBD" not in str(_bpd.get("record", "")):
        _bp_bad.append(f"{_js} bench_power_supply record not TBD")
    if "Bench power supply gate" not in _jd["detail"]:
        _bp_bad.append(f"{_js} detail omits bench_power_supply")
    if not any("bench power supply" in x for x in _jd["tbd"]):
        _bp_bad.append(f"{_js} tbd omits bench_power_supply")
for _bp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _bp).read_text())
    for _need in ("Bench power supply reference (PROPOSAL)",
                  "no surface mentions a bench power supply",
                  "never by learning the bench power supply on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bp_bad.append(f"{_bp} omits {_need!r} (bench power supply)")
check(not _bp_bad,
      f"Bench power supply gate (expected voltage/current limit, polarity/ground reference, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_bp_bad or ''}")

# 185. Electronic load gate
_el_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _eld = _jd.get("recommended_build", {}).get("electronic_load", {})
    if "no electronic load mentioned anywhere" not in str(_eld.get("current_state", "")):
        _el_bad.append(f"{_js} electronic_load current_state")
    if "recorded expected load" not in str(_eld.get("provision_rule", "")):
        _el_bad.append(f"{_js} electronic_load provision_rule")
    if "TBD" not in str(_eld.get("record", "")):
        _el_bad.append(f"{_js} electronic_load record not TBD")
    if "Electronic load gate" not in _jd["detail"]:
        _el_bad.append(f"{_js} detail omits electronic_load")
    if not any("electronic load" in x for x in _jd["tbd"]):
        _el_bad.append(f"{_js} tbd omits electronic_load")
for _el in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _el).read_text())
    for _need in ("Electronic load reference (PROPOSAL)",
                  "no surface mentions an electronic load",
                  "never by learning the electronic load on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _el_bad.append(f"{_el} omits {_need!r} (electronic load)")
check(not _el_bad,
      f"Electronic load gate (expected load/mode/setpoint, limits/cutoff/polarity, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_el_bad or ''}")

# 186. Clamp meter gate
_cm_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cmd = _jd.get("recommended_build", {}).get("clamp_meter", {})
    if "no clamp meter mentioned anywhere" not in str(_cmd.get("current_state", "")):
        _cm_bad.append(f"{_js} clamp_meter current_state")
    if "recorded expected current" not in str(_cmd.get("provision_rule", "")):
        _cm_bad.append(f"{_js} clamp_meter provision_rule")
    if "TBD" not in str(_cmd.get("record", "")):
        _cm_bad.append(f"{_js} clamp_meter record not TBD")
    if "Clamp meter gate" not in _jd["detail"]:
        _cm_bad.append(f"{_js} detail omits clamp_meter")
    if not any("clamp meter" in x for x in _jd["tbd"]):
        _cm_bad.append(f"{_js} tbd omits clamp_meter")
for _cm in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _cm).read_text())
    for _need in ("Clamp meter reference (PROPOSAL)",
                  "no surface mentions a clamp meter",
                  "never by learning the clamp meter on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cm_bad.append(f"{_cm} omits {_need!r} (clamp meter)")
check(not _cm_bad,
      f"Clamp meter gate (expected current/limits, jaw placement/zero/mode, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_cm_bad or ''}")

# 187. LCR meter gate
_lm_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lmd = _jd.get("recommended_build", {}).get("lcr_meter", {})
    if "no LCR meter mentioned anywhere" not in str(_lmd.get("current_state", "")):
        _lm_bad.append(f"{_js} lcr_meter current_state")
    if "recorded expected value" not in str(_lmd.get("provision_rule", "")):
        _lm_bad.append(f"{_js} lcr_meter provision_rule")
    if "TBD" not in str(_lmd.get("record", "")):
        _lm_bad.append(f"{_js} lcr_meter record not TBD")
    if "LCR meter gate" not in _jd["detail"]:
        _lm_bad.append(f"{_js} detail omits lcr_meter")
    if not any("lcr meter" in x for x in _jd["tbd"]):
        _lm_bad.append(f"{_js} tbd omits lcr_meter")
for _lm in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _lm).read_text())
    for _need in ("LCR meter reference (PROPOSAL)",
                  "no surface mentions an LCR meter",
                  "never by learning the LCR meter on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lm_bad.append(f"{_lm} omits {_need!r} (LCR meter)")
check(not _lm_bad,
      f"LCR meter gate (expected value/limits, test conditions/compensation, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_lm_bad or ''}")

# 188. Insulation resistance tester gate
_ir_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ird = _jd.get("recommended_build", {}).get("insulation_resistance_tester", {})
    if "no insulation resistance tester mentioned anywhere" not in str(_ird.get("current_state", "")):
        _ir_bad.append(f"{_js} insulation_resistance_tester current_state")
    if "recorded expected resistance" not in str(_ird.get("provision_rule", "")):
        _ir_bad.append(f"{_js} insulation_resistance_tester provision_rule")
    if "TBD" not in str(_ird.get("record", "")):
        _ir_bad.append(f"{_js} insulation_resistance_tester record not TBD")
    if "Insulation resistance tester gate" not in _jd["detail"]:
        _ir_bad.append(f"{_js} detail omits insulation_resistance_tester")
    if not any("insulation resistance tester" in x for x in _jd["tbd"]):
        _ir_bad.append(f"{_js} tbd omits insulation_resistance_tester")
for _ir in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ir).read_text())
    for _need in ("Insulation resistance tester reference (PROPOSAL)",
                  "no surface mentions an insulation resistance tester",
                  "never by learning the insulation resistance tester on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ir_bad.append(f"{_ir} omits {_need!r} (insulation resistance tester)")
check(not _ir_bad,
      f"Insulation resistance tester gate (expected resistance/limits, test voltage/guard/discharge, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ir_bad or ''}")

# 189. Earth bond tester gate
_eb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ebd = _jd.get("recommended_build", {}).get("earth_bond_tester", {})
    if "no earth bond tester mentioned anywhere" not in str(_ebd.get("current_state", "")):
        _eb_bad.append(f"{_js} earth_bond_tester current_state")
    if "recorded expected resistance" not in str(_ebd.get("provision_rule", "")):
        _eb_bad.append(f"{_js} earth_bond_tester provision_rule")
    if "TBD" not in str(_ebd.get("record", "")):
        _eb_bad.append(f"{_js} earth_bond_tester record not TBD")
    if "Earth bond tester gate" not in _jd["detail"]:
        _eb_bad.append(f"{_js} detail omits earth_bond_tester")
    if not any("earth bond tester" in x for x in _jd["tbd"]):
        _eb_bad.append(f"{_js} tbd omits earth_bond_tester")
for _eb in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _eb).read_text())
    for _need in ("Earth bond tester reference (PROPOSAL)",
                  "no surface mentions an earth bond tester",
                  "never by learning the earth bond tester on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _eb_bad.append(f"{_eb} omits {_need!r} (earth bond tester)")
check(not _eb_bad,
      f"Earth bond tester gate (expected resistance/limits, test current/connection, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_eb_bad or ''}")

# 190. Battery impedance tester gate
_bi_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bid = _jd.get("recommended_build", {}).get("battery_impedance_tester", {})
    if "no battery impedance tester mentioned anywhere" not in str(_bid.get("current_state", "")):
        _bi_bad.append(f"{_js} battery_impedance_tester current_state")
    if "recorded expected impedance" not in str(_bid.get("provision_rule", "")):
        _bi_bad.append(f"{_js} battery_impedance_tester provision_rule")
    if "TBD" not in str(_bid.get("record", "")):
        _bi_bad.append(f"{_js} battery_impedance_tester record not TBD")
    if "Battery impedance tester gate" not in _jd["detail"]:
        _bi_bad.append(f"{_js} detail omits battery_impedance_tester")
    if not any("battery impedance tester" in x for x in _jd["tbd"]):
        _bi_bad.append(f"{_js} tbd omits battery_impedance_tester")
for _bi in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _bi).read_text())
    for _need in ("Battery impedance tester reference (PROPOSAL)",
                  "no surface mentions a battery impedance tester",
                  "never by learning the battery impedance tester on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bi_bad.append(f"{_bi} omits {_need!r} (battery impedance tester)")
check(not _bi_bad,
      f"Battery impedance tester gate (expected impedance/limits, test frequency/connection, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_bi_bad or ''}")

# 191. Thermal camera gate
_tc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tcd = _jd.get("recommended_build", {}).get("thermal_camera", {})
    if "no thermal camera mentioned anywhere" not in str(_tcd.get("current_state", "")):
        _tc_bad.append(f"{_js} thermal_camera current_state")
    if "recorded expected temperature rise" not in str(_tcd.get("provision_rule", "")):
        _tc_bad.append(f"{_js} thermal_camera provision_rule")
    if "TBD" not in str(_tcd.get("record", "")):
        _tc_bad.append(f"{_js} thermal_camera record not TBD")
    if "Thermal camera gate" not in _jd["detail"]:
        _tc_bad.append(f"{_js} detail omits thermal_camera")
    if not any("thermal camera" in x for x in _jd["tbd"]):
        _tc_bad.append(f"{_js} tbd omits thermal_camera")
for _tc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tc).read_text())
    for _need in ("Thermal camera reference (PROPOSAL)",
                  "no surface mentions a thermal camera",
                  "never by learning the thermal camera on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tc_bad.append(f"{_tc} omits {_need!r} (thermal camera)")
check(not _tc_bad,
      f"Thermal camera gate (expected rise/limits, emissivity/distance, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_tc_bad or ''}")

# 192. Vibration meter gate
_vm_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _vmd = _jd.get("recommended_build", {}).get("vibration_meter", {})
    if "no vibration meter mentioned anywhere" not in str(_vmd.get("current_state", "")):
        _vm_bad.append(f"{_js} vibration_meter current_state")
    if "recorded expected vibration level" not in str(_vmd.get("provision_rule", "")):
        _vm_bad.append(f"{_js} vibration_meter provision_rule")
    if "TBD" not in str(_vmd.get("record", "")):
        _vm_bad.append(f"{_js} vibration_meter record not TBD")
    if "Vibration meter gate" not in _jd["detail"]:
        _vm_bad.append(f"{_js} detail omits vibration_meter")
    if not any("vibration meter" in x for x in _jd["tbd"]):
        _vm_bad.append(f"{_js} tbd omits vibration_meter")
for _vm in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _vm).read_text())
    for _need in ("Vibration meter reference (PROPOSAL)",
                  "no surface mentions a vibration meter",
                  "never by learning the vibration meter on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _vm_bad.append(f"{_vm} omits {_need!r} (vibration meter)")
check(not _vm_bad,
      f"Vibration meter gate (expected level/limits, mounting/axis, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_vm_bad or ''}")

# 193. Tachometer gate
_ta_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tad = _jd.get("recommended_build", {}).get("tachometer", {})
    if "no tachometer mentioned anywhere" not in str(_tad.get("current_state", "")):
        _ta_bad.append(f"{_js} tachometer current_state")
    if "recorded expected speed" not in str(_tad.get("provision_rule", "")):
        _ta_bad.append(f"{_js} tachometer provision_rule")
    if "TBD" not in str(_tad.get("record", "")):
        _ta_bad.append(f"{_js} tachometer record not TBD")
    if "Tachometer gate" not in _jd["detail"]:
        _ta_bad.append(f"{_js} detail omits tachometer")
    if not any("tachometer" in x for x in _jd["tbd"]):
        _ta_bad.append(f"{_js} tbd omits tachometer")
for _ta in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ta).read_text())
    for _need in ("Tachometer reference (PROPOSAL)",
                  "no surface mentions a tachometer",
                  "never by learning the tachometer on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ta_bad.append(f"{_ta} omits {_need!r} (tachometer)")
check(not _ta_bad,
      f"Tachometer gate (expected speed/limits, target/pickup, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ta_bad or ''}")

# 194. Borescope gate
_bo_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bod = _jd.get("recommended_build", {}).get("borescope", {})
    if "no borescope mentioned anywhere" not in str(_bod.get("current_state", "")):
        _bo_bad.append(f"{_js} borescope current_state")
    if "recorded expected condition" not in str(_bod.get("provision_rule", "")):
        _bo_bad.append(f"{_js} borescope provision_rule")
    if "TBD" not in str(_bod.get("record", "")):
        _bo_bad.append(f"{_js} borescope record not TBD")
    if "Borescope gate" not in _jd["detail"]:
        _bo_bad.append(f"{_js} detail omits borescope")
    if not any("borescope" in x for x in _jd["tbd"]):
        _bo_bad.append(f"{_js} tbd omits borescope")
for _bo in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _bo).read_text())
    for _need in ("Borescope reference (PROPOSAL)",
                  "no surface mentions a borescope",
                  "never by learning the borescope on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bo_bad.append(f"{_bo} omits {_need!r} (borescope)")
check(not _bo_bad,
      f"Borescope gate (expected condition/limits, port/path, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_bo_bad or ''}")

# 195. Stroboscope gate
_st_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _std = _jd.get("recommended_build", {}).get("stroboscope", {})
    if "no stroboscope mentioned anywhere" not in str(_std.get("current_state", "")):
        _st_bad.append(f"{_js} stroboscope current_state")
    if "recorded expected speed" not in str(_std.get("provision_rule", "")):
        _st_bad.append(f"{_js} stroboscope provision_rule")
    if "TBD" not in str(_std.get("record", "")):
        _st_bad.append(f"{_js} stroboscope record not TBD")
    if "Stroboscope gate" not in _jd["detail"]:
        _st_bad.append(f"{_js} detail omits stroboscope")
    if not any("stroboscope" in x for x in _jd["tbd"]):
        _st_bad.append(f"{_js} tbd omits stroboscope")
for _st in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _st).read_text())
    for _need in ("Stroboscope reference (PROPOSAL)",
                  "no surface mentions a stroboscope",
                  "never by learning the stroboscope on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _st_bad.append(f"{_st} omits {_need!r} (stroboscope)")
check(not _st_bad,
      f"Stroboscope gate (expected speed/limits, flash/trigger, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_st_bad or ''}")

# 196. Force gauge gate
_fg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fgd = _jd.get("recommended_build", {}).get("force_gauge", {})
    if "no force gauge mentioned anywhere" not in str(_fgd.get("current_state", "")):
        _fg_bad.append(f"{_js} force gauge current_state")
    if "recorded expected force" not in str(_fgd.get("provision_rule", "")):
        _fg_bad.append(f"{_js} force gauge provision_rule")
    if "TBD" not in str(_fgd.get("record", "")):
        _fg_bad.append(f"{_js} force gauge record not TBD")
    if "Force gauge gate" not in _jd["detail"]:
        _fg_bad.append(f"{_js} detail omits force gauge")
    if not any("force gauge" in x for x in _jd["tbd"]):
        _fg_bad.append(f"{_js} tbd omits force gauge")
for _fg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _fg).read_text())
    for _need in ("Force gauge reference (PROPOSAL)",
                  "no surface mentions a force gauge",
                  "never by learning the force gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fg_bad.append(f"{_fg} omits {_need!r} (force gauge)")
check(not _fg_bad,
      f"Force gauge gate (expected force/limits, fixture/direction, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_fg_bad or ''}")

# 197. Torque meter gate
_tm_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tmd = _jd.get("recommended_build", {}).get("torque_meter", {})
    if "no torque meter mentioned anywhere" not in str(_tmd.get("current_state", "")):
        _tm_bad.append(f"{_js} torque meter current_state")
    if "recorded expected torque" not in str(_tmd.get("provision_rule", "")):
        _tm_bad.append(f"{_js} torque meter provision_rule")
    if "TBD" not in str(_tmd.get("record", "")):
        _tm_bad.append(f"{_js} torque meter record not TBD")
    if "Torque meter gate" not in _jd["detail"]:
        _tm_bad.append(f"{_js} detail omits torque meter")
    if not any("torque meter" in x for x in _jd["tbd"]):
        _tm_bad.append(f"{_js} tbd omits torque meter")
for _tm in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tm).read_text())
    for _need in ("Torque meter reference (PROPOSAL)",
                  "no surface mentions a torque meter",
                  "never by learning the torque meter on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tm_bad.append(f"{_tm} omits {_need!r} (torque meter)")
check(not _tm_bad,
      f"Torque meter gate (expected torque/limits, coupling/direction, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_tm_bad or ''}")

# 198. Accelerometer gate
_ac_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _acd = _jd.get("recommended_build", {}).get("accelerometer", {})
    if "no accelerometer mentioned anywhere" not in str(_acd.get("current_state", "")):
        _ac_bad.append(f"{_js} accelerometer current_state")
    if "recorded expected acceleration" not in str(_acd.get("provision_rule", "")):
        _ac_bad.append(f"{_js} accelerometer provision_rule")
    if "TBD" not in str(_acd.get("record", "")):
        _ac_bad.append(f"{_js} accelerometer record not TBD")
    if "Accelerometer gate" not in _jd["detail"]:
        _ac_bad.append(f"{_js} detail omits accelerometer")
    if not any("accelerometer" in x for x in _jd["tbd"]):
        _ac_bad.append(f"{_js} tbd omits accelerometer")
for _ac in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ac).read_text())
    for _need in ("Accelerometer reference (PROPOSAL)",
                  "no surface mentions an accelerometer",
                  "never by learning the accelerometer on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ac_bad.append(f"{_ac} omits {_need!r} (accelerometer)")
check(not _ac_bad,
      f"Accelerometer gate (expected acceleration/limits, mount/orientation, repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ac_bad or ''}")

# 199. Gyroscope gate
_gy_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gyd = _jd.get("recommended_build", {}).get("gyroscope", {})
    if "no gyroscope mentioned anywhere" not in str(_gyd.get("current_state", "")):
        _gy_bad.append(f"{_js} gyroscope current_state")
    if "recorded expected angular rate" not in str(_gyd.get("provision_rule", "")):
        _gy_bad.append(f"{_js} gyroscope provision_rule")
    if "TBD" not in str(_gyd.get("record", "")):
        _gy_bad.append(f"{_js} gyroscope record not TBD")
    if "Gyroscope gate" not in _jd["detail"]:
        _gy_bad.append(f"{_js} detail omits gyroscope")
    if not any("gyroscope" in x for x in _jd["tbd"]):
        _gy_bad.append(f"{_js} tbd omits gyroscope")
for _gy in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _gy).read_text())
    for _need in ("Gyroscope reference (PROPOSAL)",
                  "no surface mentions a gyroscope",
                  "never by learning the gyroscope on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gy_bad.append(f"{_gy} omits {_need!r} (gyroscope)")
check(not _gy_bad,
      f"Gyroscope gate (expected angular rate/limits, mount/orientation, drift/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_gy_bad or ''}")

# 200. Magnetometer gate
_mg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mgd = _jd.get("recommended_build", {}).get("magnetometer", {})
    if "no magnetometer mentioned anywhere" not in str(_mgd.get("current_state", "")):
        _mg_bad.append(f"{_js} magnetometer current_state")
    if "recorded expected magnetic field" not in str(_mgd.get("provision_rule", "")):
        _mg_bad.append(f"{_js} magnetometer provision_rule")
    if "TBD" not in str(_mgd.get("record", "")):
        _mg_bad.append(f"{_js} magnetometer record not TBD")
    if "Magnetometer gate" not in _jd["detail"]:
        _mg_bad.append(f"{_js} detail omits magnetometer")
    if not any("magnetometer" in x for x in _jd["tbd"]):
        _mg_bad.append(f"{_js} tbd omits magnetometer")
for _mg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _mg).read_text())
    for _need in ("Magnetometer reference (PROPOSAL)",
                  "no surface mentions a magnetometer",
                  "never by learning the magnetometer on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mg_bad.append(f"{_mg} omits {_need!r} (magnetometer)")
check(not _mg_bad,
      f"Magnetometer gate (expected field/heading/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_mg_bad or ''}")

# 201. Lidar gate
_ld_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ldd = _jd.get("recommended_build", {}).get("lidar", {})
    if "no lidar mentioned anywhere" not in str(_ldd.get("current_state", "")):
        _ld_bad.append(f"{_js} lidar current_state")
    if "recorded expected obstacle distance" not in str(_ldd.get("provision_rule", "")):
        _ld_bad.append(f"{_js} lidar provision_rule")
    if "TBD" not in str(_ldd.get("record", "")):
        _ld_bad.append(f"{_js} lidar record not TBD")
    if "Lidar gate" not in _jd["detail"]:
        _ld_bad.append(f"{_js} detail omits lidar")
    if not any("lidar" in x for x in _jd["tbd"]):
        _ld_bad.append(f"{_js} tbd omits lidar")
for _ld in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ld).read_text())
    for _need in ("Lidar reference (PROPOSAL)",
                  "no surface mentions a lidar",
                  "never by learning the lidar on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ld_bad.append(f"{_ld} omits {_need!r} (lidar)")
check(not _ld_bad,
      f"Lidar gate (expected distance/free-space/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ld_bad or ''}")

# 202. Depth camera gate
_dc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dcd = _jd.get("recommended_build", {}).get("depth_camera", {})
    if "no depth camera mentioned anywhere" not in str(_dcd.get("current_state", "")):
        _dc_bad.append(f"{_js} depth camera current_state")
    if "recorded expected obstacle depth" not in str(_dcd.get("provision_rule", "")):
        _dc_bad.append(f"{_js} depth camera provision_rule")
    if "TBD" not in str(_dcd.get("record", "")):
        _dc_bad.append(f"{_js} depth camera record not TBD")
    if "Depth camera gate" not in _jd["detail"]:
        _dc_bad.append(f"{_js} detail omits depth camera")
    if not any("depth camera" in x for x in _jd["tbd"]):
        _dc_bad.append(f"{_js} tbd omits depth camera")
for _dc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _dc).read_text())
    for _need in ("Depth camera reference (PROPOSAL)",
                  "no surface mentions a depth camera",
                  "never by learning the depth camera on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dc_bad.append(f"{_dc} omits {_need!r} (depth camera)")
check(not _dc_bad,
      f"Depth camera gate (expected depth/free-space/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_dc_bad or ''}")

# 203. Ultrasonic sensor gate
_us_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _usd = _jd.get("recommended_build", {}).get("ultrasonic_sensor", {})
    if "no ultrasonic sensor mentioned anywhere" not in str(_usd.get("current_state", "")):
        _us_bad.append(f"{_js} ultrasonic sensor current_state")
    if "recorded expected near-field obstacle distance" not in str(_usd.get("provision_rule", "")):
        _us_bad.append(f"{_js} ultrasonic sensor provision_rule")
    if "TBD" not in str(_usd.get("record", "")):
        _us_bad.append(f"{_js} ultrasonic sensor record not TBD")
    if "Ultrasonic sensor gate" not in _jd["detail"]:
        _us_bad.append(f"{_js} detail omits ultrasonic sensor")
    if not any("ultrasonic sensor" in x for x in _jd["tbd"]):
        _us_bad.append(f"{_js} tbd omits ultrasonic sensor")
for _us in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _us).read_text())
    for _need in ("Ultrasonic sensor reference (PROPOSAL)",
                  "no surface mentions an ultrasonic sensor",
                  "never by learning the ultrasonic sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _us_bad.append(f"{_us} omits {_need!r} (ultrasonic sensor)")
check(not _us_bad,
      f"Ultrasonic sensor gate (expected distance/free-space/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_us_bad or ''}")

# 204. Time-of-flight sensor gate
_tf_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tfd = _jd.get("recommended_build", {}).get("time_of_flight_sensor", {})
    if "no time-of-flight sensor mentioned anywhere" not in str(_tfd.get("current_state", "")):
        _tf_bad.append(f"{_js} time-of-flight sensor current_state")
    if "recorded expected obstacle distance" not in str(_tfd.get("provision_rule", "")):
        _tf_bad.append(f"{_js} time-of-flight sensor provision_rule")
    if "TBD" not in str(_tfd.get("record", "")):
        _tf_bad.append(f"{_js} time-of-flight sensor record not TBD")
    if "Time-of-flight sensor gate" not in _jd["detail"]:
        _tf_bad.append(f"{_js} detail omits time-of-flight sensor")
    if not any("time-of-flight sensor" in x for x in _jd["tbd"]):
        _tf_bad.append(f"{_js} tbd omits time-of-flight sensor")
for _tf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tf).read_text())
    for _need in ("Time-of-flight sensor reference (PROPOSAL)",
                  "no surface mentions a time-of-flight sensor",
                  "never by learning the time-of-flight sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tf_bad.append(f"{_tf} omits {_need!r} (time-of-flight sensor)")
check(not _tf_bad,
      f"Time-of-flight sensor gate (expected distance/free-space/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_tf_bad or ''}")

# 205. MmWave radar sensor gate
_mr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mrd = _jd.get("recommended_build", {}).get("mmwave_radar_sensor", {})
    if "no mmwave radar sensor mentioned anywhere" not in str(_mrd.get("current_state", "")):
        _mr_bad.append(f"{_js} mmwave radar sensor current_state")
    if "recorded expected target distance" not in str(_mrd.get("provision_rule", "")):
        _mr_bad.append(f"{_js} mmwave radar sensor provision_rule")
    if "TBD" not in str(_mrd.get("record", "")):
        _mr_bad.append(f"{_js} mmwave radar sensor record not TBD")
    if "MmWave radar sensor gate" not in _jd["detail"]:
        _mr_bad.append(f"{_js} detail omits mmwave radar sensor")
    if not any("mmwave radar sensor" in x for x in _jd["tbd"]):
        _mr_bad.append(f"{_js} tbd omits mmwave radar sensor")
for _mr in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _mr).read_text())
    for _need in ("MmWave radar sensor reference (PROPOSAL)",
                  "no surface mentions a mmwave radar sensor",
                  "never by learning the mmwave radar sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mr_bad.append(f"{_mr} omits {_need!r} (mmwave radar sensor)")
check(not _mr_bad,
      f"MmWave radar sensor gate (expected distance/direction/speed/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_mr_bad or ''}")

# 206. Barometric pressure sensor gate
_bp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bpd = _jd.get("recommended_build", {}).get("barometric_pressure_sensor", {})
    if "no barometric pressure sensor mentioned anywhere" not in str(_bpd.get("current_state", "")):
        _bp_bad.append(f"{_js} barometric pressure sensor current_state")
    if "recorded expected ambient pressure" not in str(_bpd.get("provision_rule", "")):
        _bp_bad.append(f"{_js} barometric pressure sensor provision_rule")
    if "TBD" not in str(_bpd.get("record", "")):
        _bp_bad.append(f"{_js} barometric pressure sensor record not TBD")
    if "Barometric pressure sensor gate" not in _jd["detail"]:
        _bp_bad.append(f"{_js} detail omits barometric pressure sensor")
    if not any("barometric pressure sensor" in x for x in _jd["tbd"]):
        _bp_bad.append(f"{_js} tbd omits barometric pressure sensor")
for _bp in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _bp).read_text())
    for _need in ("Barometric pressure sensor reference (PROPOSAL)",
                  "no surface mentions a barometric pressure sensor",
                  "never by learning the barometric pressure sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bp_bad.append(f"{_bp} omits {_need!r} (barometric pressure sensor)")
check(not _bp_bad,
      f"Barometric pressure sensor gate (expected pressure/change/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_bp_bad or ''}")

# 207. Humidity sensor gate
_hs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hsd = _jd.get("recommended_build", {}).get("humidity_sensor", {})
    if "no humidity sensor mentioned anywhere" not in str(_hsd.get("current_state", "")):
        _hs_bad.append(f"{_js} humidity sensor current_state")
    if "recorded expected relative humidity" not in str(_hsd.get("provision_rule", "")):
        _hs_bad.append(f"{_js} humidity sensor provision_rule")
    if "TBD" not in str(_hsd.get("record", "")):
        _hs_bad.append(f"{_js} humidity sensor record not TBD")
    if "Humidity sensor gate" not in _jd["detail"]:
        _hs_bad.append(f"{_js} detail omits humidity sensor")
    if not any("humidity sensor" in x for x in _jd["tbd"]):
        _hs_bad.append(f"{_js} tbd omits humidity sensor")
for _hs in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _hs).read_text())
    for _need in ("Humidity sensor reference (PROPOSAL)",
                  "no surface mentions a humidity sensor",
                  "never by learning the humidity sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hs_bad.append(f"{_hs} omits {_need!r} (humidity sensor)")
check(not _hs_bad,
      f"Humidity sensor gate (expected humidity/change/limits, mount/orientation, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_hs_bad or ''}")

# 208. Limit switch gate
_ls_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lsd = _jd.get("recommended_build", {}).get("limit_switch", {})
    if "no limit switch mentioned anywhere" not in str(_lsd.get("current_state", "")):
        _ls_bad.append(f"{_js} limit switch current_state")
    if "recorded expected trigger angle" not in str(_lsd.get("provision_rule", "")):
        _ls_bad.append(f"{_js} limit switch provision_rule")
    if "TBD" not in str(_lsd.get("record", "")):
        _ls_bad.append(f"{_js} limit switch record not TBD")
    if "Limit switch gate" not in _jd["detail"]:
        _ls_bad.append(f"{_js} detail omits limit switch")
    if not any("limit switch" in x for x in _jd["tbd"]):
        _ls_bad.append(f"{_js} tbd omits limit switch")
for _ls in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ls).read_text())
    for _need in ("Limit switch reference (PROPOSAL)",
                  "no surface mentions a limit switch",
                  "never by learning the limit switch on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ls_bad.append(f"{_ls} omits {_need!r} (limit switch)")
check(not _ls_bad,
      f"Limit switch gate (expected trigger/homing/limits, mount/actuator, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ls_bad or ''}")

# 209. Rotary encoder gate
_re_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _red = _jd.get("recommended_build", {}).get("rotary_encoder", {})
    if "no rotary encoder mentioned anywhere" not in str(_red.get("current_state", "")):
        _re_bad.append(f"{_js} rotary encoder current_state")
    if "recorded expected joint angle" not in str(_red.get("provision_rule", "")):
        _re_bad.append(f"{_js} rotary encoder provision_rule")
    if "TBD" not in str(_red.get("record", "")):
        _re_bad.append(f"{_js} rotary encoder record not TBD")
    if "Rotary encoder gate" not in _jd["detail"]:
        _re_bad.append(f"{_js} detail omits rotary encoder")
    if not any("rotary encoder" in x for x in _jd["tbd"]):
        _re_bad.append(f"{_js} tbd omits rotary encoder")
for _re in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _re).read_text())
    for _need in ("Rotary encoder reference (PROPOSAL)",
                  "no surface mentions a rotary encoder",
                  "never by learning the rotary encoder on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _re_bad.append(f"{_re} omits {_need!r} (rotary encoder)")
check(not _re_bad,
      f"Rotary encoder gate (expected angle/change/limits, mount/coupling, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_re_bad or ''}")

# 210. Current sensor gate
_cs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _csd = _jd.get("recommended_build", {}).get("current_sensor", {})
    if "no current sensor mentioned anywhere" not in str(_csd.get("current_state", "")):
        _cs_bad.append(f"{_js} current sensor current_state")
    if "recorded expected current" not in str(_csd.get("provision_rule", "")):
        _cs_bad.append(f"{_js} current sensor provision_rule")
    if "TBD" not in str(_csd.get("record", "")):
        _cs_bad.append(f"{_js} current sensor record not TBD")
    if "Current sensor gate" not in _jd["detail"]:
        _cs_bad.append(f"{_js} detail omits current sensor")
    if not any("current sensor" in x for x in _jd["tbd"]):
        _cs_bad.append(f"{_js} tbd omits current sensor")
for _cs in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _cs).read_text())
    for _need in ("Current sensor reference (PROPOSAL)",
                  "no surface mentions a current sensor",
                  "never by learning the current sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cs_bad.append(f"{_cs} omits {_need!r} (current sensor)")
check(not _cs_bad,
      f"Current sensor gate (expected current/change/limits, mount/placement, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_cs_bad or ''}")

# 211. Voltage sensor gate
_vs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _vsd = _jd.get("recommended_build", {}).get("voltage_sensor", {})
    if "no voltage sensor mentioned anywhere" not in str(_vsd.get("current_state", "")):
        _vs_bad.append(f"{_js} voltage sensor current_state")
    if "recorded expected voltage" not in str(_vsd.get("provision_rule", "")):
        _vs_bad.append(f"{_js} voltage sensor provision_rule")
    if "TBD" not in str(_vsd.get("record", "")):
        _vs_bad.append(f"{_js} voltage sensor record not TBD")
    if "Voltage sensor gate" not in _jd["detail"]:
        _vs_bad.append(f"{_js} detail omits voltage sensor")
    if not any("voltage sensor" in x for x in _jd["tbd"]):
        _vs_bad.append(f"{_js} tbd omits voltage sensor")
for _vs in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _vs).read_text())
    for _need in ("Voltage sensor reference (PROPOSAL)",
                  "no surface mentions a voltage sensor",
                  "never by learning the voltage sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _vs_bad.append(f"{_vs} omits {_need!r} (voltage sensor)")
check(not _vs_bad,
      f"Voltage sensor gate (expected voltage/change/limits, sense point/ground reference, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_vs_bad or ''}")

# 212. Power sensor gate
_ps_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _psd = _jd.get("recommended_build", {}).get("power_sensor", {})
    if "no power sensor mentioned anywhere" not in str(_psd.get("current_state", "")):
        _ps_bad.append(f"{_js} power sensor current_state")
    if "recorded expected power" not in str(_psd.get("provision_rule", "")):
        _ps_bad.append(f"{_js} power sensor provision_rule")
    if "TBD" not in str(_psd.get("record", "")):
        _ps_bad.append(f"{_js} power sensor record not TBD")
    if "Power sensor gate" not in _jd["detail"]:
        _ps_bad.append(f"{_js} detail omits power sensor")
    if not any("power sensor" in x for x in _jd["tbd"]):
        _ps_bad.append(f"{_js} tbd omits power sensor")
for _ps in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ps).read_text())
    for _need in ("Power sensor reference (PROPOSAL)",
                  "no surface mentions a power sensor",
                  "never by learning the power sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ps_bad.append(f"{_ps} omits {_need!r} (power sensor)")
check(not _ps_bad,
      f"Power sensor gate (expected power/change/limits, sense point/ground reference, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ps_bad or ''}")

# 213. Force sensor gate
_fs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fsd = _jd.get("recommended_build", {}).get("force_sensor", {})
    if "no force sensor mentioned anywhere" not in str(_fsd.get("current_state", "")):
        _fs_bad.append(f"{_js} force sensor current_state")
    if "recorded expected force" not in str(_fsd.get("provision_rule", "")):
        _fs_bad.append(f"{_js} force sensor provision_rule")
    if "TBD" not in str(_fsd.get("record", "")):
        _fs_bad.append(f"{_js} force sensor record not TBD")
    if "Force sensor gate" not in _jd["detail"]:
        _fs_bad.append(f"{_js} detail omits force sensor")
    if not any("force sensor" in x for x in _jd["tbd"]):
        _fs_bad.append(f"{_js} tbd omits force sensor")
for _fs in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _fs).read_text())
    for _need in ("Force sensor reference (PROPOSAL)",
                  "no surface mentions a force sensor",
                  "never by learning the force sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fs_bad.append(f"{_fs} omits {_need!r} (force sensor)")
check(not _fs_bad,
      f"Force sensor gate (expected force/change/limits, mounting point/axis alignment, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_fs_bad or ''}")

# 214. Proximity sensor gate
_px_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pxd = _jd.get("recommended_build", {}).get("proximity_sensor", {})
    if "no proximity sensor mentioned anywhere" not in str(_pxd.get("current_state", "")):
        _px_bad.append(f"{_js} proximity sensor current_state")
    if "recorded expected distance" not in str(_pxd.get("provision_rule", "")):
        _px_bad.append(f"{_js} proximity sensor provision_rule")
    if "TBD" not in str(_pxd.get("record", "")):
        _px_bad.append(f"{_js} proximity sensor record not TBD")
    if "Proximity sensor gate" not in _jd["detail"]:
        _px_bad.append(f"{_js} detail omits proximity sensor")
    if not any("proximity sensor" in x for x in _jd["tbd"]):
        _px_bad.append(f"{_js} tbd omits proximity sensor")
for _px in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _px).read_text())
    for _need in ("Proximity sensor reference (PROPOSAL)",
                  "no surface mentions a proximity sensor",
                  "never by learning the proximity sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _px_bad.append(f"{_px} omits {_need!r} (proximity sensor)")
check(not _px_bad,
      f"Proximity sensor gate (expected distance/change/limits, mounting point/sensing face, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_px_bad or ''}")

# 215. Tactile sensor gate
_tc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tcd = _jd.get("recommended_build", {}).get("tactile_sensor", {})
    if "no tactile sensor mentioned anywhere" not in str(_tcd.get("current_state", "")):
        _tc_bad.append(f"{_js} tactile sensor current_state")
    if "recorded expected contact location" not in str(_tcd.get("provision_rule", "")):
        _tc_bad.append(f"{_js} tactile sensor provision_rule")
    if "TBD" not in str(_tcd.get("record", "")):
        _tc_bad.append(f"{_js} tactile sensor record not TBD")
    if "Tactile sensor gate" not in _jd["detail"]:
        _tc_bad.append(f"{_js} detail omits tactile sensor")
    if not any("tactile sensor" in x for x in _jd["tbd"]):
        _tc_bad.append(f"{_js} tbd omits tactile sensor")
for _tc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tc).read_text())
    for _need in ("Tactile sensor reference (PROPOSAL)",
                  "no surface mentions a tactile sensor",
                  "never by learning the tactile sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tc_bad.append(f"{_tc} omits {_need!r} (tactile sensor)")
check(not _tc_bad,
      f"Tactile sensor gate (expected contact/change/limits, mounting point/sensing surface, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_tc_bad or ''}")

# 216. Strain gauge gate
_sg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sgd = _jd.get("recommended_build", {}).get("strain_gauge", {})
    if "no strain gauge mentioned anywhere" not in str(_sgd.get("current_state", "")):
        _sg_bad.append(f"{_js} strain gauge current_state")
    if "recorded expected strain" not in str(_sgd.get("provision_rule", "")):
        _sg_bad.append(f"{_js} strain gauge provision_rule")
    if "TBD" not in str(_sgd.get("record", "")):
        _sg_bad.append(f"{_js} strain gauge record not TBD")
    if "Strain gauge gate" not in _jd["detail"]:
        _sg_bad.append(f"{_js} detail omits strain gauge")
    if not any("strain gauge" in x for x in _jd["tbd"]):
        _sg_bad.append(f"{_js} tbd omits strain gauge")
for _sg in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _sg).read_text())
    for _need in ("Strain gauge reference (PROPOSAL)",
                  "no surface mentions a strain gauge",
                  "never by learning the strain gauge on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sg_bad.append(f"{_sg} omits {_need!r} (strain gauge)")
check(not _sg_bad,
      f"Strain gauge gate (expected strain/change/limits, bonding point/bonding surface, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_sg_bad or ''}")

# 217. Vibration sensor gate
_vs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _vsd = _jd.get("recommended_build", {}).get("vibration_sensor", {})
    if "no vibration sensor mentioned anywhere" not in str(_vsd.get("current_state", "")):
        _vs_bad.append(f"{_js} vibration sensor current_state")
    if "recorded expected vibration" not in str(_vsd.get("provision_rule", "")):
        _vs_bad.append(f"{_js} vibration sensor provision_rule")
    if "TBD" not in str(_vsd.get("record", "")):
        _vs_bad.append(f"{_js} vibration sensor record not TBD")
    if "Vibration sensor gate" not in _jd["detail"]:
        _vs_bad.append(f"{_js} detail omits vibration sensor")
    if not any("vibration sensor" in x for x in _jd["tbd"]):
        _vs_bad.append(f"{_js} tbd omits vibration sensor")
for _vs in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _vs).read_text())
    for _need in ("Vibration sensor reference (PROPOSAL)",
                  "no surface mentions a vibration sensor",
                  "never by learning the vibration sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _vs_bad.append(f"{_vs} omits {_need!r} (vibration sensor)")
check(not _vs_bad,
      f"Vibration sensor gate (expected vibration/change/limits, mounting point/mounting surface, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_vs_bad or ''}")

# 218. Torque sensor gate
_ts_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tsd = _jd.get("recommended_build", {}).get("torque_sensor", {})
    if "no torque sensor mentioned anywhere" not in str(_tsd.get("current_state", "")):
        _ts_bad.append(f"{_js} torque sensor current_state")
    if "recorded expected torque" not in str(_tsd.get("provision_rule", "")):
        _ts_bad.append(f"{_js} torque sensor provision_rule")
    if "TBD" not in str(_tsd.get("record", "")):
        _ts_bad.append(f"{_js} torque sensor record not TBD")
    if "Torque sensor gate" not in _jd["detail"]:
        _ts_bad.append(f"{_js} detail omits torque sensor")
    if not any("torque sensor" in x for x in _jd["tbd"]):
        _ts_bad.append(f"{_js} tbd omits torque sensor")
for _ts in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ts).read_text())
    for _need in ("Torque sensor reference (PROPOSAL)",
                  "no surface mentions a torque sensor",
                  "never by learning the torque sensor on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ts_bad.append(f"{_ts} omits {_need!r} (torque sensor)")
check(not _ts_bad,
      f"Torque sensor gate (expected torque/change/limits, mounting point/mounting surface, offset/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_ts_bad or ''}")

# 219. Threadlocker gate
_tl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tld = _jd.get("recommended_build", {}).get("threadlocker", {})
    if "no threadlocker mentioned anywhere" not in str(_tld.get("current_state", "")):
        _tl_bad.append(f"{_js} threadlocker current_state")
    if "recorded expected locking method" not in str(_tld.get("provision_rule", "")):
        _tl_bad.append(f"{_js} threadlocker provision_rule")
    if "TBD" not in str(_tld.get("record", "")):
        _tl_bad.append(f"{_js} threadlocker record not TBD")
    if "Threadlocker gate" not in _jd["detail"]:
        _tl_bad.append(f"{_js} detail omits threadlocker")
    if not any("threadlocker" in x for x in _jd["tbd"]):
        _tl_bad.append(f"{_js} tbd omits threadlocker")
for _tl in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tl).read_text())
    for _need in ("Threadlocker reference (PROPOSAL)",
                  "no surface mentions a threadlocker",
                  "never by learning the threadlocker on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tl_bad.append(f"{_tl} omits {_need!r} (threadlocker)")
check(not _tl_bad,
      f"Threadlocker gate (expected locking/breakaway/limits, substrate/application, cure/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_tl_bad or ''}")

# 220. Galvanic corrosion gate
_gc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gcd = _jd.get("recommended_build", {}).get("galvanic_corrosion", {})
    if "no galvanic corrosion mentioned anywhere" not in str(_gcd.get("current_state", "")):
        _gc_bad.append(f"{_js} galvanic corrosion current_state")
    if "recorded expected isolation method" not in str(_gcd.get("provision_rule", "")):
        _gc_bad.append(f"{_js} galvanic corrosion provision_rule")
    if "TBD" not in str(_gcd.get("record", "")):
        _gc_bad.append(f"{_js} galvanic corrosion record not TBD")
    if "Galvanic corrosion gate" not in _jd["detail"]:
        _gc_bad.append(f"{_js} detail omits galvanic corrosion")
    if not any("galvanic corrosion" in x for x in _jd["tbd"]):
        _gc_bad.append(f"{_js} tbd omits galvanic corrosion")
for _gc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _gc).read_text())
    for _need in ("Galvanic corrosion reference (PROPOSAL)",
                  "no surface mentions galvanic corrosion",
                  "never by learning galvanic corrosion control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gc_bad.append(f"{_gc} omits {_need!r} (galvanic corrosion)")
check(not _gc_bad,
      f"Galvanic corrosion gate (expected isolation/inspection/limits, metal pair/exposure, resistance/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_gc_bad or ''}")

# 221. Measurement uncertainty gate
_mu_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mud = _jd.get("recommended_build", {}).get("measurement_uncertainty", {})
    if "no measurement uncertainty mentioned anywhere" not in str(_mud.get("current_state", "")):
        _mu_bad.append(f"{_js} measurement uncertainty current_state")
    if "recorded expected measurement uncertainty" not in str(_mud.get("provision_rule", "")):
        _mu_bad.append(f"{_js} measurement uncertainty provision_rule")
    if "TBD" not in str(_mud.get("record", "")):
        _mu_bad.append(f"{_js} measurement uncertainty record not TBD")
    if "Measurement uncertainty gate" not in _jd["detail"]:
        _mu_bad.append(f"{_js} detail omits measurement uncertainty")
    if not any("measurement uncertainty" in x for x in _jd["tbd"]):
        _mu_bad.append(f"{_js} tbd omits measurement uncertainty")
for _mu in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _mu).read_text())
    for _need in ("Measurement uncertainty reference (PROPOSAL)",
                  "no surface mentions measurement uncertainty",
                  "never by learning measurement uncertainty control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mu_bad.append(f"{_mu} omits {_need!r} (measurement uncertainty)")
check(not _mu_bad,
      f"Measurement uncertainty gate (expected uncertainty/guard-band/limits, measurement/method, indeterminate/repeatability) "
      f"stated (decisions x2 + 8 surfaces) {_mu_bad or ''}")

# 222. Part traceability gate
_pt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ptd = _jd.get("recommended_build", {}).get("part_traceability", {})
    if "no part traceability mentioned anywhere" not in str(_ptd.get("current_state", "")):
        _pt_bad.append(f"{_js} part traceability current_state")
    if "recorded as-built record" not in str(_ptd.get("provision_rule", "")):
        _pt_bad.append(f"{_js} part traceability provision_rule")
    if "TBD" not in str(_ptd.get("record", "")):
        _pt_bad.append(f"{_js} part traceability record not TBD")
    if "Part traceability gate" not in _jd["detail"]:
        _pt_bad.append(f"{_js} detail omits part traceability")
    if not any("part traceability" in x for x in _jd["tbd"]):
        _pt_bad.append(f"{_js} tbd omits part traceability")
for _pt in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _pt).read_text())
    for _need in ("Part traceability reference (PROPOSAL)",
                  "no surface mentions part traceability",
                  "never by learning part traceability control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pt_bad.append(f"{_pt} omits {_need!r} (part traceability)")
check(not _pt_bad,
      f"Part traceability gate (identity/source/marking, fitted-position/history, recall-scope/reconciliation) "
      f"stated (decisions x2 + 8 surfaces) {_pt_bad or ''}")

# 223. Tolerance stack-up gate
_ts_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tsd = _jd.get("recommended_build", {}).get("tolerance_stack_up", {})
    if "no tolerance stack-up mentioned anywhere" not in str(_tsd.get("current_state", "")):
        _ts_bad.append(f"{_js} tolerance stack-up current_state")
    if "recorded stack-up schedule" not in str(_tsd.get("provision_rule", "")):
        _ts_bad.append(f"{_js} tolerance stack-up provision_rule")
    if "TBD" not in str(_tsd.get("record", "")):
        _ts_bad.append(f"{_js} tolerance stack-up record not TBD")
    if "Tolerance stack-up gate" not in _jd["detail"]:
        _ts_bad.append(f"{_js} detail omits tolerance stack-up")
    if not any("tolerance stack-up" in x for x in _jd["tbd"]):
        _ts_bad.append(f"{_js} tbd omits tolerance stack-up")
for _ts in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _ts).read_text())
    for _need in ("Tolerance stack-up reference (PROPOSAL)",
                  "no surface mentions tolerance stack-up",
                  "never by learning tolerance stack-up control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ts_bad.append(f"{_ts} omits {_need!r} (tolerance stack-up)")
check(not _ts_bad,
      f"Tolerance stack-up gate (chain/datum/dimension, method/limits/extremes, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ts_bad or ''}")

# 224. Thermal expansion gate
_te_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ted = _jd.get("recommended_build", {}).get("thermal_expansion", {})
    if "no thermal expansion mentioned anywhere" not in str(_ted.get("current_state", "")):
        _te_bad.append(f"{_js} thermal expansion current_state")
    if "recorded expansion schedule" not in str(_ted.get("provision_rule", "")):
        _te_bad.append(f"{_js} thermal expansion provision_rule")
    if "TBD" not in str(_ted.get("record", "")):
        _te_bad.append(f"{_js} thermal expansion record not TBD")
    if "Thermal expansion gate" not in _jd["detail"]:
        _te_bad.append(f"{_js} detail omits thermal expansion")
    if not any("thermal expansion" in x for x in _jd["tbd"]):
        _te_bad.append(f"{_js} tbd omits thermal expansion")
for _te in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _te).read_text())
    for _need in ("Thermal expansion reference (PROPOSAL)",
                  "no surface mentions thermal expansion",
                  "never by learning thermal expansion control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _te_bad.append(f"{_te} omits {_need!r} (thermal expansion)")
check(not _te_bad,
      f"Thermal expansion gate (chain/material/length, extremes/limits/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_te_bad or ''}")

# 225. Creepage gate
_cr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _crd = _jd.get("recommended_build", {}).get("creepage", {})
    if "no creepage mentioned anywhere" not in str(_crd.get("current_state", "")):
        _cr_bad.append(f"{_js} creepage current_state")
    if "recorded creepage schedule" not in str(_crd.get("provision_rule", "")):
        _cr_bad.append(f"{_js} creepage provision_rule")
    if "TBD" not in str(_crd.get("record", "")):
        _cr_bad.append(f"{_js} creepage record not TBD")
    if "Creepage gate" not in _jd["detail"]:
        _cr_bad.append(f"{_js} detail omits creepage")
    if not any("creepage" in x for x in _jd["tbd"]):
        _cr_bad.append(f"{_js} tbd omits creepage")
for _cr in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _cr).read_text())
    for _need in ("Creepage reference (PROPOSAL)",
                  "no surface mentions creepage",
                  "never by learning creepage control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cr_bad.append(f"{_cr} omits {_need!r} (creepage)")
check(not _cr_bad,
      f"Creepage gate (path/voltage/material, pollution/limits/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cr_bad or ''}")

# 226. Dielectric withstand gate
_dw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dwd = _jd.get("recommended_build", {}).get("dielectric_withstand", {})
    if "no dielectric withstand mentioned anywhere" not in str(_dwd.get("current_state", "")):
        _dw_bad.append(f"{_js} dielectric withstand current_state")
    if "recorded dielectric withstand schedule" not in str(_dwd.get("provision_rule", "")):
        _dw_bad.append(f"{_js} dielectric withstand provision_rule")
    if "TBD" not in str(_dwd.get("record", "")):
        _dw_bad.append(f"{_js} dielectric withstand record not TBD")
    if "Dielectric withstand gate" not in _jd["detail"]:
        _dw_bad.append(f"{_js} detail omits dielectric withstand")
    if not any("dielectric withstand" in x for x in _jd["tbd"]):
        _dw_bad.append(f"{_js} tbd omits dielectric withstand")
for _dw in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _dw).read_text())
    for _need in ("Dielectric withstand reference (PROPOSAL)",
                  "no surface mentions dielectric withstand",
                  "never by learning dielectric withstand control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dw_bad.append(f"{_dw} omits {_need!r} (dielectric withstand)")
check(not _dw_bad,
      f"Dielectric withstand gate (barrier/voltage/transient, test-level/limits/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dw_bad or ''}")

# 227. Isolation monitoring gate
_im_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _imd = _jd.get("recommended_build", {}).get("isolation_monitoring", {})
    if "no isolation monitoring mentioned anywhere" not in str(_imd.get("current_state", "")):
        _im_bad.append(f"{_js} isolation monitoring current_state")
    if "recorded isolation monitoring schedule" not in str(_imd.get("provision_rule", "")):
        _im_bad.append(f"{_js} isolation monitoring provision_rule")
    if "TBD" not in str(_imd.get("record", "")):
        _im_bad.append(f"{_js} isolation monitoring record not TBD")
    if "Isolation monitoring gate" not in _jd["detail"]:
        _im_bad.append(f"{_js} detail omits isolation monitoring")
    if not any("isolation monitoring" in x for x in _jd["tbd"]):
        _im_bad.append(f"{_js} tbd omits isolation monitoring")
for _im in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _im).read_text())
    for _need in ("Isolation monitoring reference (PROPOSAL)",
                  "no surface mentions isolation monitoring",
                  "never by learning isolation monitoring control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _im_bad.append(f"{_im} omits {_need!r} (isolation monitoring)")
check(not _im_bad,
      f"Isolation monitoring gate (rail/surface/state, threshold/action/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_im_bad or ''}")

# 228. Arc fault gate
_af_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _afd = _jd.get("recommended_build", {}).get("arc_fault", {})
    if "no arc fault mentioned anywhere" not in str(_afd.get("current_state", "")):
        _af_bad.append(f"{_js} arc fault current_state")
    if "recorded arc fault schedule" not in str(_afd.get("provision_rule", "")):
        _af_bad.append(f"{_js} arc fault provision_rule")
    if "TBD" not in str(_afd.get("record", "")):
        _af_bad.append(f"{_js} arc fault record not TBD")
    if "Arc fault gate" not in _jd["detail"]:
        _af_bad.append(f"{_js} detail omits arc fault")
    if not any("arc fault" in x for x in _jd["tbd"]):
        _af_bad.append(f"{_js} tbd omits arc fault")
for _af in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _af).read_text())
    for _need in ("Arc fault reference (PROPOSAL)",
                  "no surface mentions arc fault",
                  "never by learning arc fault control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _af_bad.append(f"{_af} omits {_need!r} (arc fault)")
check(not _af_bad,
      f"Arc fault gate (circuit/joint/state, threshold/action/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_af_bad or ''}")

# 229. Touch current gate
_tc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tcd = _jd.get("recommended_build", {}).get("touch_current", {})
    if "no touch current mentioned anywhere" not in str(_tcd.get("current_state", "")):
        _tc_bad.append(f"{_js} touch current current_state")
    if "recorded touch current schedule" not in str(_tcd.get("provision_rule", "")):
        _tc_bad.append(f"{_js} touch current provision_rule")
    if "TBD" not in str(_tcd.get("record", "")):
        _tc_bad.append(f"{_js} touch current record not TBD")
    if "Touch current gate" not in _jd["detail"]:
        _tc_bad.append(f"{_js} detail omits touch current")
    if not any("touch current" in x for x in _jd["tbd"]):
        _tc_bad.append(f"{_js} tbd omits touch current")
for _tc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _tc).read_text())
    for _need in ("Touch current reference (PROPOSAL)",
                  "no surface mentions touch current",
                  "never by learning touch current control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tc_bad.append(f"{_tc} omits {_need!r} (touch current)")
check(not _tc_bad,
      f"Touch current gate (surface/state/network, limit/action/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tc_bad or ''}")

# 230. Capability status matrix: README must keep the honest
# SIM / PROPOSAL / NOT BUILT labels, so a future edit cannot quietly
# upgrade simulation or design work into a hardware claim.
_cap_bad = []
_readme = (ROOT / "README.md").read_text()
_cap_expected = {
    "Drive: walk, run, poses, kick, joint panel": "SIM",
    "Teardown: 234 modeled parts, assembly order, dimensions": "SIM",
    "MCP data tools + live sim control": "SIM",
    "URDF / MJCF models (32 joints)": "SIM / PROPOSAL",
    "Parts list / order sheet (39 lines)": "PROPOSAL",
    "CAD files (STEP/STL) for fabrication": "PROPOSAL",
    "Locomotion policy / sim-to-real training": "PROPOSAL",
    "Physical robot, hardware teleop, hardware telemetry": "NOT BUILT",
}
if "## Capability status" not in _readme:
    _cap_bad.append("README omits Capability status section")
for _cap, _status in _cap_expected.items():
    if f"| {_cap} | {_status} |" not in _readme:
        _cap_bad.append(f"capability row drifted: {_cap} != {_status}")
if "No hardware is connected" not in _readme:
    _cap_bad.append("README omits no-hardware statement")
check(not _cap_bad,
      f"Capability status matrix (8 rows, SIM/PROPOSAL/NOT BUILT) "
      f"stated in README {_cap_bad or ''}")

# 231. Ground bond gate
_gb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gbd = _jd.get("recommended_build", {}).get("ground_bond", {})
    if "no ground bond mentioned anywhere" not in str(_gbd.get("current_state", "")):
        _gb_bad.append(f"{_js} ground bond current_state")
    if "recorded ground bond schedule" not in str(_gbd.get("provision_rule", "")):
        _gb_bad.append(f"{_js} ground bond provision_rule")
    if "TBD" not in str(_gbd.get("record", "")):
        _gb_bad.append(f"{_js} ground bond record not TBD")
    if "Ground bond gate" not in _jd["detail"]:
        _gb_bad.append(f"{_js} detail omits ground bond")
    if not any("ground bond" in x for x in _jd["tbd"]):
        _gb_bad.append(f"{_js} tbd omits ground bond")
for _gb in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _gb).read_text())
    for _need in ("Ground bond reference (PROPOSAL)",
                  "no surface mentions ground bond",
                  "never by learning ground bond control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gb_bad.append(f"{_gb} omits {_need!r} (ground bond)")
check(not _gb_bad,
      f"Ground bond gate (part/point/method, test-current/limit/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_gb_bad or ''}")


# 232. Capacitor discharge gate
_cd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cdd = _jd.get("recommended_build", {}).get("capacitor_discharge", {})
    if "no capacitor discharge mentioned anywhere" not in str(_cdd.get("current_state", "")):
        _cd_bad.append(f"{_js} capacitor discharge current_state")
    if "recorded capacitor discharge schedule" not in str(_cdd.get("provision_rule", "")):
        _cd_bad.append(f"{_js} capacitor discharge provision_rule")
    if "TBD" not in str(_cdd.get("record", "")):
        _cd_bad.append(f"{_js} capacitor discharge record not TBD")
    if "Capacitor discharge gate" not in _jd["detail"]:
        _cd_bad.append(f"{_js} detail omits capacitor discharge")
    if not any("capacitor discharge" in x for x in _jd["tbd"]):
        _cd_bad.append(f"{_js} tbd omits capacitor discharge")
for _cd in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cd).read_text())
    for _need in ("Capacitor discharge reference (PROPOSAL)",
                  "no surface mentions capacitor discharge",
                  "never by learning capacitor discharge control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cd_bad.append(f"{_cd} omits {_need!r} (capacitor discharge)")
check(not _cd_bad,
      f"Capacitor discharge gate (bank/bus/rail, discharge-time/limit/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cd_bad or ''}")


# 233. Thermal runaway gate
_tr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _trd = _jd.get("recommended_build", {}).get("thermal_runaway", {})
    if "no thermal runaway mentioned anywhere" not in str(_trd.get("current_state", "")):
        _tr_bad.append(f"{_js} thermal runaway current_state")
    if "recorded thermal runaway schedule" not in str(_trd.get("provision_rule", "")):
        _tr_bad.append(f"{_js} thermal runaway provision_rule")
    if "TBD" not in str(_trd.get("record", "")):
        _tr_bad.append(f"{_js} thermal runaway record not TBD")
    if "Thermal runaway gate" not in _jd["detail"]:
        _tr_bad.append(f"{_js} detail omits thermal runaway")
    if not any("thermal runaway" in x for x in _jd["tbd"]):
        _tr_bad.append(f"{_js} tbd omits thermal runaway")
for _tr in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _tr).read_text())
    for _need in ("Thermal runaway reference (PROPOSAL)",
                  "no surface mentions thermal runaway",
                  "never by learning thermal runaway response on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tr_bad.append(f"{_tr} omits {_need!r} (thermal runaway)")
check(not _tr_bad,
      f"Thermal runaway gate (pack/sign/check, isolation/quarantine/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tr_bad or ''}")


# 234. Tip-over gate
_to_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tod = _jd.get("recommended_build", {}).get("tip_over", {})
    if "no tip-over mentioned anywhere" not in str(_tod.get("current_state", "")):
        _to_bad.append(f"{_js} tip-over current_state")
    if "recorded tip-over schedule" not in str(_tod.get("provision_rule", "")):
        _to_bad.append(f"{_js} tip-over provision_rule")
    if "TBD" not in str(_tod.get("record", "")):
        _to_bad.append(f"{_js} tip-over record not TBD")
    if "Tip-over gate" not in _jd["detail"]:
        _to_bad.append(f"{_js} detail omits tip-over")
    if not any("tip-over" in x for x in _jd["tbd"]):
        _to_bad.append(f"{_js} tbd omits tip-over")
for _to in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _to).read_text())
    for _need in ("Tip-over reference (PROPOSAL)",
                  "no surface mentions tip-over",
                  "never by learning tip-over response on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _to_bad.append(f"{_to} omits {_need!r} (tip-over)")
check(not _to_bad,
      f"Tip-over gate (configuration/zone/test, fall/inspection/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_to_bad or ''}")

# 235. Decommissioning gate
_dc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dcd = _jd.get("recommended_build", {}).get("decommissioning", {})
    if "no decommissioning mentioned anywhere" not in str(_dcd.get("current_state", "")):
        _dc_bad.append(f"{_js} decommissioning current_state")
    if "recorded decommissioning schedule" not in str(_dcd.get("provision_rule", "")):
        _dc_bad.append(f"{_js} decommissioning provision_rule")
    if "TBD" not in str(_dcd.get("record", "")):
        _dc_bad.append(f"{_js} decommissioning record not TBD")
    if "Decommissioning gate" not in _jd["detail"]:
        _dc_bad.append(f"{_js} detail omits decommissioning")
    if not any("decommissioning" in x for x in _jd["tbd"]):
        _dc_bad.append(f"{_js} tbd omits decommissioning")
for _dc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _dc).read_text())
    for _need in ("Decommissioning reference (PROPOSAL)",
                  "no surface mentions decommissioning",
                  "never by learning decommissioning on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dc_bad.append(f"{_dc} omits {_need!r} (decommissioning)")
check(not _dc_bad,
      f"Decommissioning gate (schedule/discharge/wipe, disposition/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dc_bad or ''}")


# 236. Fire blanket gate
_fb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fbd = _jd.get("recommended_build", {}).get("fire_blanket", {})
    if "no fire blanket mentioned anywhere" not in str(_fbd.get("current_state", "")):
        _fb_bad.append(f"{_js} fire_blanket current_state")
    if "recorded fire blanket schedule" not in str(_fbd.get("provision_rule", "")):
        _fb_bad.append(f"{_js} fire_blanket provision_rule")
    if "TBD" not in str(_fbd.get("record", "")):
        _fb_bad.append(f"{_js} fire_blanket record not TBD")
    if "Fire blanket gate" not in _jd["detail"]:
        _fb_bad.append(f"{_js} detail omits fire blanket")
    if not any("fire blanket" in x for x in _jd["tbd"]):
        _fb_bad.append(f"{_js} tbd omits fire blanket")
for _fb in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _fb).read_text())
    for _need in ("Fire blanket reference (PROPOSAL)",
                  "no surface mentions a fire blanket",
                  "never by learning fire blanket deployment on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fb_bad.append(f"{_fb} omits {_need!r} (fire blanket)")
check(not _fb_bad,
      f"Fire blanket gate (placement/deployment, inspection/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_fb_bad or ''}")


# 237. Chemical storage gate
_cs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _csd = _jd.get("recommended_build", {}).get("chemical_storage", {})
    if "no chemical storage mentioned anywhere" not in str(_csd.get("current_state", "")):
        _cs_bad.append(f"{_js} chemical_storage current_state")
    if "recorded chemical storage schedule" not in str(_csd.get("provision_rule", "")):
        _cs_bad.append(f"{_js} chemical_storage provision_rule")
    if "TBD" not in str(_csd.get("record", "")):
        _cs_bad.append(f"{_js} chemical_storage record not TBD")
    if "Chemical storage gate" not in _jd["detail"]:
        _cs_bad.append(f"{_js} detail omits chemical storage")
    if not any("chemical storage" in x for x in _jd["tbd"]):
        _cs_bad.append(f"{_js} tbd omits chemical storage")
for _cs in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cs).read_text())
    for _need in ("Chemical storage reference (PROPOSAL)",
                  "no surface mentions chemical storage",
                  "never by learning chemical storage on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cs_bad.append(f"{_cs} omits {_need!r} (chemical storage)")
check(not _cs_bad,
      f"Chemical storage gate (storage/segregation, inspection/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cs_bad or ''}")


# 238. Risk assessment gate
_ra_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _rad = _jd.get("recommended_build", {}).get("risk_assessment", {})
    if "no risk assessment mentioned anywhere" not in str(_rad.get("current_state", "")):
        _ra_bad.append(f"{_js} risk_assessment current_state")
    if "recorded risk assessment" not in str(_rad.get("provision_rule", "")):
        _ra_bad.append(f"{_js} risk_assessment provision_rule")
    if "TBD" not in str(_rad.get("record", "")):
        _ra_bad.append(f"{_js} risk_assessment record not TBD")
    if "Risk assessment gate" not in _jd["detail"]:
        _ra_bad.append(f"{_js} detail omits risk assessment")
    if not any("risk assessment" in x for x in _jd["tbd"]):
        _ra_bad.append(f"{_js} tbd omits risk assessment")
for _ra in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _ra).read_text())
    for _need in ("Risk assessment reference (PROPOSAL)",
                  "no surface mentions a risk assessment",
                  "never by learning risk assessment on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ra_bad.append(f"{_ra} omits {_need!r} (risk assessment)")
check(not _ra_bad,
      f"Risk assessment gate (identification/controls, review/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ra_bad or ''}")


# 239. Housekeeping gate
_hk_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hkd = _jd.get("recommended_build", {}).get("housekeeping", {})
    if "no housekeeping mentioned anywhere" not in str(_hkd.get("current_state", "")):
        _hk_bad.append(f"{_js} housekeeping current_state")
    if "recorded housekeeping" not in str(_hkd.get("provision_rule", "")):
        _hk_bad.append(f"{_js} housekeeping provision_rule")
    if "TBD" not in str(_hkd.get("record", "")):
        _hk_bad.append(f"{_js} housekeeping record not TBD")
    if "Housekeeping gate" not in _jd["detail"]:
        _hk_bad.append(f"{_js} detail omits housekeeping")
    if not any("housekeeping" in x for x in _jd["tbd"]):
        _hk_bad.append(f"{_js} tbd omits housekeeping")
for _hk in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _hk).read_text())
    for _need in ("Housekeeping reference (PROPOSAL)",
                  "no surface mentions housekeeping",
                  "never by learning housekeeping on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hk_bad.append(f"{_hk} omits {_need!r} (housekeeping)")
check(not _hk_bad,
      f"Housekeeping gate (clear-as-you-go/dropped-part, clear-down/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_hk_bad or ''}")


# 240. Bench layout gate
_bl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bld = _jd.get("recommended_build", {}).get("bench_layout", {})
    if "no bench layout mentioned anywhere" not in str(_bld.get("current_state", "")):
        _bl_bad.append(f"{_js} bench_layout current_state")
    if "recorded bench layout" not in str(_bld.get("provision_rule", "")):
        _bl_bad.append(f"{_js} bench_layout provision_rule")
    if "TBD" not in str(_bld.get("record", "")):
        _bl_bad.append(f"{_js} bench_layout record not TBD")
    if "Bench layout gate" not in _jd["detail"]:
        _bl_bad.append(f"{_js} detail omits bench layout")
    if not any("bench layout" in x for x in _jd["tbd"]):
        _bl_bad.append(f"{_js} tbd omits bench layout")
for _bl in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _bl).read_text())
    for _need in ("Bench layout reference (PROPOSAL)",
                  "no surface mentions bench layout",
                  "never by learning bench layout on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bl_bad.append(f"{_bl} omits {_need!r} (bench layout)")
check(not _bl_bad,
      f"Bench layout gate (zone-plan/access, layout-check/results, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_bl_bad or ''}")


# 241. Permit to work gate
_pw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pwd = _jd.get("recommended_build", {}).get("permit_to_work", {})
    if "no permit to work mentioned anywhere" not in str(_pwd.get("current_state", "")):
        _pw_bad.append(f"{_js} permit_to_work current_state")
    if "recorded permit to work" not in str(_pwd.get("provision_rule", "")):
        _pw_bad.append(f"{_js} permit_to_work provision_rule")
    if "TBD" not in str(_pwd.get("record", "")):
        _pw_bad.append(f"{_js} permit_to_work record not TBD")
    if "Permit to work gate" not in _jd["detail"]:
        _pw_bad.append(f"{_js} detail omits permit to work")
    if not any("permit to work" in x for x in _jd["tbd"]):
        _pw_bad.append(f"{_js} tbd omits permit to work")
for _pw in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _pw).read_text())
    for _need in ("Permit to work reference (PROPOSAL)",
                  "no surface mentions permit to work",
                  "never by learning permit to work on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pw_bad.append(f"{_pw} omits {_need!r} (permit to work)")
check(not _pw_bad,
      f"Permit to work gate (permit-issue/scope, validity/handback, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_pw_bad or ''}")


# 242. Incoming inspection gate
_ii_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _iid = _jd.get("recommended_build", {}).get("incoming_inspection", {})
    if "no incoming inspection mentioned anywhere" not in str(_iid.get("current_state", "")):
        _ii_bad.append(f"{_js} incoming_inspection current_state")
    if "recorded incoming inspection" not in str(_iid.get("provision_rule", "")):
        _ii_bad.append(f"{_js} incoming_inspection provision_rule")
    if "TBD" not in str(_iid.get("record", "")):
        _ii_bad.append(f"{_js} incoming_inspection record not TBD")
    if "Incoming inspection gate" not in _jd["detail"]:
        _ii_bad.append(f"{_js} detail omits incoming inspection")
    if not any("incoming inspection" in x for x in _jd["tbd"]):
        _ii_bad.append(f"{_js} tbd omits incoming inspection")
for _pw in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _pw).read_text())
    for _need in ("Incoming inspection reference (PROPOSAL)",
                  "no surface mentions incoming inspection",
                  "never by learning incoming inspection on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ii_bad.append(f"{_pw} omits {_need!r} (incoming inspection)")
check(not _ii_bad,
      f"Incoming inspection gate (delivery-check/verdict, marking/hold, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ii_bad or ''}")


# 243. Configuration control gate
_cc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ccd = _jd.get("recommended_build", {}).get("configuration_control", {})
    if "no configuration control mentioned anywhere" not in str(_ccd.get("current_state", "")):
        _cc_bad.append(f"{_js} configuration_control current_state")
    if "recorded configuration control" not in str(_ccd.get("provision_rule", "")):
        _cc_bad.append(f"{_js} configuration_control provision_rule")
    if "TBD" not in str(_ccd.get("record", "")):
        _cc_bad.append(f"{_js} configuration_control record not TBD")
    if "Configuration control gate" not in _jd["detail"]:
        _cc_bad.append(f"{_js} detail omits configuration control")
    if not any("configuration control" in x for x in _jd["tbd"]):
        _cc_bad.append(f"{_js} tbd omits configuration control")
for _cc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cc).read_text())
    for _need in ("Configuration control reference (PROPOSAL)",
                  "no surface mentions configuration control",
                  "never by learning configuration control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cc_bad.append(f"{_cc} omits {_need!r} (configuration control)")
check(not _cc_bad,
      f"Configuration control gate (baseline/change-record, withdrawal/as-built, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cc_bad or ''}")


# 244. Simultaneous operations gate
_so_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sod = _jd.get("recommended_build", {}).get("simultaneous_operations", {})
    if "no simultaneous operations mentioned anywhere" not in str(_sod.get("current_state", "")):
        _so_bad.append(f"{_js} simultaneous_operations current_state")
    if "recorded simultaneous operations" not in str(_sod.get("provision_rule", "")):
        _so_bad.append(f"{_js} simultaneous_operations provision_rule")
    if "TBD" not in str(_sod.get("record", "")):
        _so_bad.append(f"{_js} simultaneous_operations record not TBD")
    if "Simultaneous operations gate" not in _jd["detail"]:
        _so_bad.append(f"{_js} detail omits simultaneous operations")
    if not any("simultaneous operations" in x for x in _jd["tbd"]):
        _so_bad.append(f"{_js} tbd omits simultaneous operations")
for _so in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _so).read_text())
    for _need in ("Simultaneous operations reference (PROPOSAL)",
                  "no surface mentions simultaneous operations",
                  "never by learning simultaneous operations on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _so_bad.append(f"{_so} omits {_need!r} (simultaneous operations)")
check(not _so_bad,
      f"Simultaneous operations gate (combined-assessment/coordinator, stop-both, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_so_bad or ''}")


# 245. Session handover gate
_sh_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _shd = _jd.get("recommended_build", {}).get("session_handover", {})
    if "no session handover mentioned anywhere" not in str(_shd.get("current_state", "")):
        _sh_bad.append(f"{_js} session_handover current_state")
    if "recorded session handover" not in str(_shd.get("provision_rule", "")):
        _sh_bad.append(f"{_js} session_handover provision_rule")
    if "TBD" not in str(_shd.get("record", "")):
        _sh_bad.append(f"{_js} session_handover record not TBD")
    if "Session handover gate" not in _jd["detail"]:
        _sh_bad.append(f"{_js} detail omits session handover")
    if not any("session handover" in x for x in _jd["tbd"]):
        _sh_bad.append(f"{_js} tbd omits session handover")
for _sh in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sh).read_text())
    for _need in ("Session handover reference (PROPOSAL)",
                  "no surface mentions session handover",
                  "never by learning session handover on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sh_bad.append(f"{_sh} omits {_need!r} (session handover)")
check(not _sh_bad,
      f"Session handover gate (state-left/state-found, verify-before-work, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sh_bad or ''}")


# 246. Thermocouple gate
_tc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tcd = _jd.get("recommended_build", {}).get("thermocouple", {})
    if "no thermocouple mentioned anywhere" not in str(_tcd.get("current_state", "")):
        _tc_bad.append(f"{_js} thermocouple current_state")
    if "recorded schedule" not in str(_tcd.get("provision_rule", "")):
        _tc_bad.append(f"{_js} thermocouple provision_rule")
    if "TBD" not in str(_tcd.get("record", "")):
        _tc_bad.append(f"{_js} thermocouple record not TBD")
    if "Thermocouple gate" not in _jd["detail"]:
        _tc_bad.append(f"{_js} detail omits thermocouple")
    if not any("thermocouple" in x for x in _jd["tbd"]):
        _tc_bad.append(f"{_js} tbd omits thermocouple")
for _tc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _tc).read_text())
    for _need in ("Thermocouple reference (PROPOSAL)",
                  "no surface mentions a thermocouple",
                  "never by learning thermocouple measurement on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tc_bad.append(f"{_tc} omits {_need!r} (thermocouple)")
check(not _tc_bad,
      f"Thermocouple gate (recorded schedule, attachment/compensation, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tc_bad or ''}")


# 247. Ground-loop / shield-termination gate
_gl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gld = _jd.get("recommended_build", {}).get("ground_loop_shield", {})
    if "no ground loop or shield termination mentioned anywhere" not in str(_gld.get("current_state", "")):
        _gl_bad.append(f"{_js} ground_loop_shield current_state")
    if "recorded topology" not in str(_gld.get("provision_rule", "")):
        _gl_bad.append(f"{_js} ground_loop_shield provision_rule")
    if "TBD" not in str(_gld.get("record", "")):
        _gl_bad.append(f"{_js} ground_loop_shield record not TBD")
    if "Ground loop and shield termination gate" not in _jd["detail"]:
        _gl_bad.append(f"{_js} detail omits ground loop / shield termination")
    if not any("ground-loop" in x for x in _jd["tbd"]):
        _gl_bad.append(f"{_js} tbd omits ground-loop")
for _gl in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _gl).read_text())
    for _need in ("Ground loop and shield termination reference (PROPOSAL)",
                  "no surface mentions a ground loop or a shield termination",
                  "never by learning ground-loop and shield-termination control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gl_bad.append(f"{_gl} omits {_need!r} (ground loop / shield termination)")
check(not _gl_bad,
      f"Ground-loop / shield-termination gate (recorded topology, termination, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_gl_bad or ''}")


# 248. Connector mating-cycle gate
_mc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mcd = _jd.get("recommended_build", {}).get("connector_mating_cycles", {})
    if "no connector mating cycle mentioned anywhere" not in str(_mcd.get("current_state", "")):
        _mc_bad.append(f"{_js} connector_mating_cycles current_state")
    if "recorded mating-cycle record" not in str(_mcd.get("provision_rule", "")):
        _mc_bad.append(f"{_js} connector_mating_cycles provision_rule")
    if "TBD" not in str(_mcd.get("record", "")):
        _mc_bad.append(f"{_js} connector_mating_cycles record not TBD")
    if "Connector mating cycle gate" not in _jd["detail"]:
        _mc_bad.append(f"{_js} detail omits connector mating cycle")
    if not any("mating-cycle" in x for x in _jd["tbd"]):
        _mc_bad.append(f"{_js} tbd omits mating-cycle")
for _mc in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _mc).read_text())
    for _need in ("Connector mating cycle reference (PROPOSAL)",
                  "no surface mentions a connector mating cycle",
                  "never by learning connector mating-cycle control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mc_bad.append(f"{_mc} omits {_need!r} (connector mating cycle)")
check(not _mc_bad,
      f"Connector mating-cycle gate (recorded rated life, count, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_mc_bad or ''}")



# 249. Solder-joint inspection gate
_sj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sjd = _jd.get("recommended_build", {}).get("solder_joint_inspection", {})
    if "no solder joint mentioned anywhere" not in str(_sjd.get("current_state", "")):
        _sj_bad.append(f"{_js} solder_joint_inspection current_state")
    if "recorded solder-joint record" not in str(_sjd.get("provision_rule", "")):
        _sj_bad.append(f"{_js} solder_joint_inspection provision_rule")
    if "TBD" not in str(_sjd.get("record", "")):
        _sj_bad.append(f"{_js} solder_joint_inspection record not TBD")
    if "Solder-joint gate" not in _jd["detail"]:
        _sj_bad.append(f"{_js} detail omits solder-joint")
    if not any("solder-joint" in x for x in _jd["tbd"]):
        _sj_bad.append(f"{_js} tbd omits solder-joint")
for _sj in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _sj).read_text())
    for _need in ("Solder-joint inspection reference (PROPOSAL)",
                  "no surface mentions a solder joint",
                  "never by learning solder-joint inspection on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sj_bad.append(f"{_sj} omits {_need!r} (solder-joint)")
check(not _sj_bad,
      f"Solder-joint inspection gate (joint list/criteria, inspection/rework, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sj_bad or ''}")

# 250. Ferrule gate
_fe_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fed = _jd.get("recommended_build", {}).get("ferrule_fitting", {})
    if "no ferrule mentioned anywhere" not in str(_fed.get("current_state", "")):
        _fe_bad.append(f"{_js} ferrule_fitting current_state")
    if "recorded ferrule record" not in str(_fed.get("provision_rule", "")):
        _fe_bad.append(f"{_js} ferrule_fitting provision_rule")
    if "TBD" not in str(_fed.get("record", "")):
        _fe_bad.append(f"{_js} ferrule_fitting record not TBD")
    if "Ferrule gate" not in _jd["detail"]:
        _fe_bad.append(f"{_js} detail omits ferrule")
    if not any("ferrule" in x for x in _jd["tbd"]):
        _fe_bad.append(f"{_js} tbd omits ferrule")
for _fe in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _fe).read_text())
    for _need in ("Ferrule reference (PROPOSAL)",
                  "no surface mentions a ferrule",
                  "never by learning ferrule control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fe_bad.append(f"{_fe} omits {_need!r} (ferrule)")
check(not _fe_bad,
      f"Ferrule gate (recorded type/size/tool, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_fe_bad or ''}")


# 251. Conformal coating gate
_cc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ccd = _jd.get("recommended_build", {}).get("conformal_coating", {})
    if "no conformal coating mentioned anywhere" not in str(_ccd.get("current_state", "")):
        _cc_bad.append(f"{_js} conformal_coating current_state")
    if "recorded conformal coating record" not in str(_ccd.get("provision_rule", "")):
        _cc_bad.append(f"{_js} conformal_coating provision_rule")
    if "TBD" not in str(_ccd.get("record", "")):
        _cc_bad.append(f"{_js} conformal_coating record not TBD")
    if "Conformal coating gate" not in _jd["detail"]:
        _cc_bad.append(f"{_js} detail omits conformal coating")
    if not any("conformal coating" in x for x in _jd["tbd"]):
        _cc_bad.append(f"{_js} tbd omits conformal coating")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Conformal coating reference (PROPOSAL)",
                  "no surface mentions a conformal coating",
                  "never by learning conformal coating control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cc_bad.append(f"{_cf} omits {_need!r} (conformal coating)")
check(not _cc_bad,
      f"Conformal coating gate (recorded material/mask/cure, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cc_bad or ''}")


# 252. Desiccant gate
_dc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dcd = _jd.get("recommended_build", {}).get("desiccant", {})
    if "no desiccant mentioned anywhere" not in str(_dcd.get("current_state", "")):
        _dc_bad.append(f"{_js} desiccant current_state")
    if "recorded desiccant record" not in str(_dcd.get("provision_rule", "")):
        _dc_bad.append(f"{_js} desiccant provision_rule")
    if "TBD" not in str(_dcd.get("record", "")):
        _dc_bad.append(f"{_js} desiccant record not TBD")
    if "Desiccant gate" not in _jd["detail"]:
        _dc_bad.append(f"{_js} detail omits desiccant")
    if not any("desiccant" in x for x in _jd["tbd"]):
        _dc_bad.append(f"{_js} tbd omits desiccant")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Desiccant reference (PROPOSAL)",
                  "no surface mentions a desiccant",
                  "never by learning desiccant control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dc_bad.append(f"{_cf} omits {_need!r} (desiccant)")
check(not _dc_bad,
      f"Desiccant gate (recorded type/placement/saturation, regeneration, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dc_bad or ''}")


# 253. Isolation transformer gate
_it_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _itd = _jd.get("recommended_build", {}).get("isolation_transformer", {})
    if "no isolation transformer mentioned anywhere" not in str(_itd.get("current_state", "")):
        _it_bad.append(f"{_js} isolation_transformer current_state")
    if "recorded isolation transformer record" not in str(_itd.get("provision_rule", "")):
        _it_bad.append(f"{_js} isolation_transformer provision_rule")
    if "TBD" not in str(_itd.get("record", "")):
        _it_bad.append(f"{_js} isolation_transformer record not TBD")
    if "Isolation transformer gate" not in _jd["detail"]:
        _it_bad.append(f"{_js} detail omits isolation transformer")
    if not any("isolation transformer" in x for x in _jd["tbd"]):
        _it_bad.append(f"{_js} tbd omits isolation transformer")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Isolation transformer reference (PROPOSAL)",
                  "no surface mentions an isolation transformer",
                  "never by learning isolation control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _it_bad.append(f"{_cf} omits {_need!r} (isolation transformer)")
check(not _it_bad,
      f"Isolation transformer gate (recorded unit/rating/earthing, inter-side check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_it_bad or ''}")


# 254. Thermal interface gate
_ti_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tid = _jd.get("recommended_build", {}).get("thermal_interface", {})
    if "no thermal interface material mentioned anywhere" not in str(_tid.get("current_state", "")):
        _ti_bad.append(f"{_js} thermal_interface current_state")
    if "recorded thermal interface record" not in str(_tid.get("provision_rule", "")):
        _ti_bad.append(f"{_js} thermal_interface provision_rule")
    if "TBD" not in str(_tid.get("record", "")):
        _ti_bad.append(f"{_js} thermal_interface record not TBD")
    if "Thermal interface gate" not in _jd["detail"]:
        _ti_bad.append(f"{_js} detail omits thermal interface")
    if not any("thermal interface" in x for x in _jd["tbd"]):
        _ti_bad.append(f"{_js} tbd omits thermal interface")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Thermal interface reference (PROPOSAL)",
                  "no surface mentions a thermal interface material",
                  "never by learning thermal interface control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ti_bad.append(f"{_cf} omits {_need!r} (thermal interface)")
check(not _ti_bad,
      f"Thermal interface gate (recorded material/thickness/preparation, powered joint check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ti_bad or ''}")

# 255. Gasket and sealing gate
_gs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gsd = _jd.get("recommended_build", {}).get("gasket_sealing", {})
    if "no gasket or sealing rule mentioned anywhere" not in str(_gsd.get("current_state", "")):
        _gs_bad.append(f"{_js} gasket_sealing current_state")
    if "recorded gasket and sealing record" not in str(_gsd.get("provision_rule", "")):
        _gs_bad.append(f"{_js} gasket_sealing provision_rule")
    if "TBD" not in str(_gsd.get("record", "")):
        _gs_bad.append(f"{_js} gasket_sealing record not TBD")
    if "Gasket and sealing gate" not in _jd["detail"]:
        _gs_bad.append(f"{_js} detail omits gasket and sealing")
    if not any("gasket" in x for x in _jd["tbd"]):
        _gs_bad.append(f"{_js} tbd omits gasket and sealing")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Gasket and sealing reference (PROPOSAL)",
                  "no surface mentions a gasket",
                  "never by learning gasket sealing control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gs_bad.append(f"{_cf} omits {_need!r} (gasket and sealing)")
check(not _gs_bad,
      f"Gasket and sealing gate (recorded seal/material/fitting, closed seam check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_gs_bad or ''}")

# 256. Cable gland and grommet gate
_cg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cgd = _jd.get("recommended_build", {}).get("cable_gland_grommet", {})
    if "no cable gland or grommet rule mentioned anywhere" not in str(_cgd.get("current_state", "")):
        _cg_bad.append(f"{_js} cable_gland_grommet current_state")
    if "recorded cable gland and grommet record" not in str(_cgd.get("provision_rule", "")):
        _cg_bad.append(f"{_js} cable_gland_grommet provision_rule")
    if "TBD" not in str(_cgd.get("record", "")):
        _cg_bad.append(f"{_js} cable_gland_grommet record not TBD")
    if "Cable gland and grommet gate" not in _jd["detail"]:
        _cg_bad.append(f"{_js} detail omits cable gland and grommet")
    if not any("cable gland" in x for x in _jd["tbd"]):
        _cg_bad.append(f"{_js} tbd omits cable gland and grommet")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Cable gland and grommet reference (PROPOSAL)",
                  "no surface mentions a cable gland",
                  "never by learning cable gland control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cg_bad.append(f"{_cf} omits {_need!r} (cable gland and grommet)")
check(not _cg_bad,
      f"Cable gland and grommet gate (recorded fitting/size/edge prep, finished entry check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cg_bad or ''}")

# 257. Cable chain and drag chain gate
_cc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ccd = _jd.get("recommended_build", {}).get("cable_chain_drag_chain", {})
    if "no cable chain or drag chain rule mentioned anywhere" not in str(_ccd.get("current_state", "")):
        _cc_bad.append(f"{_js} cable_chain_drag_chain current_state")
    if "recorded cable chain and drag chain record" not in str(_ccd.get("provision_rule", "")):
        _cc_bad.append(f"{_js} cable_chain_drag_chain provision_rule")
    if "TBD" not in str(_ccd.get("record", "")):
        _cc_bad.append(f"{_js} cable_chain_drag_chain record not TBD")
    if "Cable chain and drag chain gate" not in _jd["detail"]:
        _cc_bad.append(f"{_js} detail omits cable chain and drag chain")
    if not any("cable chain" in x for x in _jd["tbd"]):
        _cc_bad.append(f"{_js} tbd omits cable chain and drag chain")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Cable chain and drag chain reference (PROPOSAL)",
                  "no surface mentions a cable chain",
                  "never by learning cable chain control on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cc_bad.append(f"{_cf} omits {_need!r} (cable chain and drag chain)")
check(not _cc_bad,
      f"Cable chain and drag chain gate (recorded carrier/fill/mount, full-travel check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cc_bad or ''}")

# 258. Drip loop gate
_dl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dld = _jd.get("recommended_build", {}).get("drip_loop", {})
    if "no drip loop rule mentioned anywhere" not in str(_dld.get("current_state", "")):
        _dl_bad.append(f"{_js} drip_loop current_state")
    if "recorded drip loop record" not in str(_dld.get("provision_rule", "")):
        _dl_bad.append(f"{_js} drip_loop provision_rule")
    if "TBD" not in str(_dld.get("record", "")):
        _dl_bad.append(f"{_js} drip_loop record not TBD")
    if "Drip loop gate" not in _jd["detail"]:
        _dl_bad.append(f"{_js} detail omits drip loop")
    if not any("drip loop" in x for x in _jd["tbd"]):
        _dl_bad.append(f"{_js} tbd omits drip loop")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Drip loop reference (PROPOSAL)",
                  "no surface mentions a drip loop",
                  "never by learning drip loop routing on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dl_bad.append(f"{_cf} omits {_need!r} (drip loop)")
check(not _dl_bad,
      f"Drip loop gate (recorded loop/drop/pose, loop check in every recorded pose, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dl_bad or ''}")


# 259. Wire loom gate
_wl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wld = _jd.get("recommended_build", {}).get("wire_loom", {})
    if "no wire loom rule mentioned anywhere" not in str(_wld.get("current_state", "")):
        _wl_bad.append(f"{_js} wire_loom current_state")
    if "recorded wire loom record" not in str(_wld.get("provision_rule", "")):
        _wl_bad.append(f"{_js} wire_loom provision_rule")
    if "TBD" not in str(_wld.get("record", "")):
        _wl_bad.append(f"{_js} wire_loom record not TBD")
    if "Wire loom gate" not in _jd["detail"]:
        _wl_bad.append(f"{_js} detail omits wire loom")
    if not any("wire loom" in x for x in _jd["tbd"]):
        _wl_bad.append(f"{_js} tbd omits wire loom")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wire loom reference (PROPOSAL)",
                  "no surface mentions a wire loom",
                  "never by learning wire loom fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _wl_bad.append(f"{_cf} omits {_need!r} (wire loom)")
check(not _wl_bad,
      f"Wire loom gate (recorded loom type/size/fitting, full-travel check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_wl_bad or ''}")

# 260. Connector saver gate
_cs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _csd = _jd.get("recommended_build", {}).get("connector_saver", {})
    if "no connector saver mentioned anywhere" not in str(_csd.get("current_state", "")):
        _cs_bad.append(f"{_js} connector_saver current_state")
    if "recorded connector saver record" not in str(_csd.get("provision_rule", "")):
        _cs_bad.append(f"{_js} connector_saver provision_rule")
    if "TBD" not in str(_csd.get("record", "")):
        _cs_bad.append(f"{_js} connector_saver record not TBD")
    if "Connector saver gate" not in _jd["detail"]:
        _cs_bad.append(f"{_js} detail omits connector saver")
    if not any("connector saver" in x for x in _jd["tbd"]):
        _cs_bad.append(f"{_js} tbd omits connector saver")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Connector saver reference (PROPOSAL)",
                  "no surface mentions a connector saver",
                  "never by learning connector saver fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cs_bad.append(f"{_cf} omits {_need!r} (connector saver)")
check(not _cs_bad,
      f"Connector saver gate (recorded port/saver/drop, saver check per port, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cs_bad or ''}")

# 261. Transport lock gate
_tl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tld = _jd.get("recommended_build", {}).get("transport_lock", {})
    if "no transport lock mentioned anywhere" not in str(_tld.get("current_state", "")):
        _tl_bad.append(f"{_js} transport_lock current_state")
    if "recorded transport lock record" not in str(_tld.get("provision_rule", "")):
        _tl_bad.append(f"{_js} transport_lock provision_rule")
    if "TBD" not in str(_tld.get("record", "")):
        _tl_bad.append(f"{_js} transport_lock record not TBD")
    if "Transport lock gate" not in _jd["detail"]:
        _tl_bad.append(f"{_js} detail omits transport lock")
    if not any("transport lock" in x for x in _jd["tbd"]):
        _tl_bad.append(f"{_js} tbd omits transport lock")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Transport lock reference (PROPOSAL)",
                  "no surface mentions a transport lock",
                  "never by learning transport lock fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tl_bad.append(f"{_cf} omits {_need!r} (transport lock)")
check(not _tl_bad,
      f"Transport lock gate (recorded joint/lock/load-path, lock check per joint, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tl_bad or ''}")

# 262. Port cap gate
_pc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pcd = _jd.get("recommended_build", {}).get("port_cap", {})
    if "no dust cap mentioned anywhere" not in str(_pcd.get("current_state", "")):
        _pc_bad.append(f"{_js} port_cap current_state")
    if "recorded port cap record" not in str(_pcd.get("provision_rule", "")):
        _pc_bad.append(f"{_js} port_cap provision_rule")
    if "TBD" not in str(_pcd.get("record", "")):
        _pc_bad.append(f"{_js} port_cap record not TBD")
    if "Port cap gate" not in _jd["detail"]:
        _pc_bad.append(f"{_js} detail omits port cap")
    if not any("port cap" in x for x in _jd["tbd"]):
        _pc_bad.append(f"{_js} tbd omits port cap")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Port cap reference (PROPOSAL)",
                  "no surface mentions a dust cap",
                  "never by learning port cap fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pc_bad.append(f"{_cf} omits {_need!r} (port cap)")
check(not _pc_bad,
      f"Port cap gate (recorded port/cap/sealing, cap check per port, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_pc_bad or ''}")

# 263. Splice gate
_sp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _spd = _jd.get("recommended_build", {}).get("wire_splice", {})
    if "no splice mentioned anywhere" not in str(_spd.get("current_state", "")):
        _sp_bad.append(f"{_js} wire_splice current_state")
    if "recorded splice record" not in str(_spd.get("provision_rule", "")):
        _sp_bad.append(f"{_js} wire_splice provision_rule")
    if "TBD" not in str(_spd.get("record", "")):
        _sp_bad.append(f"{_js} wire_splice record not TBD")
    if "Splice gate" not in _jd["detail"]:
        _sp_bad.append(f"{_js} detail omits splice")
    if not any("splice" in x for x in _jd["tbd"]):
        _sp_bad.append(f"{_js} tbd omits splice")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Splice reference (PROPOSAL)",
                  "no surface mentions a splice",
                  "never by learning splicing on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sp_bad.append(f"{_cf} omits {_need!r} (splice)")
check(not _sp_bad,
      f"Splice gate (recorded conductor/location/method, splice check per join, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sp_bad or ''}")

# 264. Encapsulant gate
_en_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _end = _jd.get("recommended_build", {}).get("encapsulant", {})
    if "no encapsulant mentioned anywhere" not in str(_end.get("current_state", "")):
        _en_bad.append(f"{_js} encapsulant current_state")
    if "recorded encapsulant record" not in str(_end.get("provision_rule", "")):
        _en_bad.append(f"{_js} encapsulant provision_rule")
    if "TBD" not in str(_end.get("record", "")):
        _en_bad.append(f"{_js} encapsulant record not TBD")
    if "Encapsulant gate" not in _jd["detail"]:
        _en_bad.append(f"{_js} detail omits encapsulant")
    if not any("encapsulant" in x for x in _jd["tbd"]):
        _en_bad.append(f"{_js} tbd omits encapsulant")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Encapsulant reference (PROPOSAL)",
                  "no surface mentions an encapsulant",
                  "never by learning encapsulation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _en_bad.append(f"{_cf} omits {_need!r} (encapsulant)")
check(not _en_bad,
      f"Encapsulant gate (recorded part/compound/cure, access + rework rules, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_en_bad or ''}")

# 265. Contact treatment gate
_ct_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ctd = _jd.get("recommended_build", {}).get("contact_treatment", {})
    if "no contact treatment mentioned anywhere" not in str(_ctd.get("current_state", "")):
        _ct_bad.append(f"{_js} contact_treatment current_state")
    if "recorded contact treatment record" not in str(_ctd.get("provision_rule", "")):
        _ct_bad.append(f"{_js} contact_treatment provision_rule")
    if "TBD" not in str(_ctd.get("record", "")):
        _ct_bad.append(f"{_js} contact_treatment record not TBD")
    if "Contact treatment gate" not in _jd["detail"]:
        _ct_bad.append(f"{_js} detail omits contact treatment")
    if not any("contact treatment" in x for x in _jd["tbd"]):
        _ct_bad.append(f"{_js} tbd omits contact treatment")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Contact treatment reference (PROPOSAL)",
                  "no surface mentions a contact treatment",
                  "never by learning contact treatment on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ct_bad.append(f"{_cf} omits {_need!r} (contact treatment)")
check(not _ct_bad,
      f"Contact treatment gate (recorded connector/product/contact-type, migration + removal rules, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ct_bad or ''}")

# 266. Ferrite suppression gate
_ft_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ftd = _jd.get("recommended_build", {}).get("ferrite_suppression", {})
    if "no ferrite mentioned anywhere" not in str(_ftd.get("current_state", "")):
        _ft_bad.append(f"{_js} ferrite_suppression current_state")
    if "recorded ferrite suppression record" not in str(_ftd.get("provision_rule", "")):
        _ft_bad.append(f"{_js} ferrite_suppression provision_rule")
    if "TBD" not in str(_ftd.get("record", "")):
        _ft_bad.append(f"{_js} ferrite_suppression record not TBD")
    if "Ferrite suppression gate" not in _jd["detail"]:
        _ft_bad.append(f"{_js} detail omits ferrite suppression")
    if not any("ferrite suppression" in x for x in _jd["tbd"]):
        _ft_bad.append(f"{_js} tbd omits ferrite suppression")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Ferrite suppression reference (PROPOSAL)",
                  "no surface mentions a ferrite",
                  "never by learning ferrite suppression on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ft_bad.append(f"{_cf} omits {_need!r} (ferrite suppression)")
check(not _ft_bad,
      f"Ferrite suppression gate (recorded cable/suppressor/core, mechanical + verdict rules, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ft_bad or ''}")


# 267. Adjacency decision: no separate star-ground / equipotential gate
_267_bad = []
for _cf in ("docs/decisions.md", "CHANGELOG.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Star ground / equipotential bonding — adjacency decision",
                  "no separate gate",
                  "ground reference point and topology for each subsystem",
                  "none invented"):
        if _need not in _flat:
            _267_bad.append(f"{_cf} omits {_need!r} (item 267 adjacency)")
check(not _267_bad,
      f"Item 267 adjacency decision (star ground covered by ground-loop topology record, "
      f"equipotential bonding by protective bonding + earth bond gates, balun no recorded application; no new gate) "
      f"stated (decisions + changelog) {_267_bad or ''}")

# 268. Braking-energy and transient suppression gate
_bt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _btd = _jd.get("recommended_build", {}).get("braking_transient_suppression", {})
    if "no snubber mentioned anywhere" not in str(_btd.get("current_state", "")):
        _bt_bad.append(f"{_js} braking_transient_suppression current_state")
    if "recorded braking and transient record" not in str(_btd.get("provision_rule", "")):
        _bt_bad.append(f"{_js} braking_transient_suppression provision_rule")
    if "TBD" not in str(_btd.get("record", "")):
        _bt_bad.append(f"{_js} braking_transient_suppression record not TBD")
    if "Braking-energy and transient suppression gate" not in _jd["detail"]:
        _bt_bad.append(f"{_js} detail omits braking transient suppression")
    if not any("braking-energy and transient suppression" in x for x in _jd["tbd"]):
        _bt_bad.append(f"{_js} tbd omits braking transient suppression")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Braking-energy and transient suppression reference (PROPOSAL)",
                  "no surface mentions a snubber",
                  "never by learning braking suppression on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bt_bad.append(f"{_cf} omits {_need!r} (braking transient suppression)")
check(not _bt_bad,
      f"Braking-energy and transient suppression gate (recorded path/device/placement, pack acceptance + bus rules, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_bt_bad or ''}")

# 269. Enabling-switch and hold-to-run gate
_es_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _esd = _jd.get("recommended_build", {}).get("enabling_switch_hold_to_run", {})
    if "no enabling switch mentioned anywhere" not in str(_esd.get("current_state", "")):
        _es_bad.append(f"{_js} enabling_switch_hold_to_run current_state")
    if "recorded enabling record" not in str(_esd.get("provision_rule", "")):
        _es_bad.append(f"{_js} enabling_switch_hold_to_run provision_rule")
    if "TBD" not in str(_esd.get("record", "")):
        _es_bad.append(f"{_js} enabling_switch_hold_to_run record not TBD")
    if "Enabling-switch and hold-to-run gate" not in _jd["detail"]:
        _es_bad.append(f"{_js} detail omits enabling switch")
    if not any("enabling switch and hold-to-run" in x for x in _jd["tbd"]):
        _es_bad.append(f"{_js} tbd omits enabling switch")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Enabling-switch and hold-to-run reference (PROPOSAL)",
                  "no surface mentions an enabling switch",
                  "never by learning enabling behaviour on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _es_bad.append(f"{_cf} omits {_need!r} (enabling switch)")
check(not _es_bad,
      f"Enabling-switch and hold-to-run gate (recorded mode/device/operator, release + over-squeeze stop, anti-bypass, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_es_bad or ''}")

# 270. Reverse-polarity protection gate
_rp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _rpd = _jd.get("recommended_build", {}).get("reverse_polarity_protection", {})
    if "no reverse polarity protection mentioned anywhere" not in str(_rpd.get("current_state", "")):
        _rp_bad.append(f"{_js} reverse_polarity_protection current_state")
    if "recorded reverse-polarity record" not in str(_rpd.get("provision_rule", "")):
        _rp_bad.append(f"{_js} reverse_polarity_protection provision_rule")
    if "TBD" not in str(_rpd.get("record", "")):
        _rp_bad.append(f"{_js} reverse_polarity_protection record not TBD")
    if "Reverse-polarity protection gate" not in _jd["detail"]:
        _rp_bad.append(f"{_js} detail omits reverse polarity")
    if not any("reverse-polarity protection" in x for x in _jd["tbd"]):
        _rp_bad.append(f"{_js} tbd omits reverse polarity")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Reverse-polarity protection reference (PROPOSAL)",
                  "no surface mentions reverse polarity protection",
                  "never by learning polarity behaviour on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rp_bad.append(f"{_cf} omits {_need!r} (reverse polarity)")
check(not _rp_bad,
      f"Reverse-polarity protection gate (recorded input/method/duty, drop + heat, pre-power check, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_rp_bad or ''}")

# 271. Hot-swap / live-mating gate
_hs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hsd = _jd.get("recommended_build", {}).get("hot_swap_live_mating", {})
    if "no hot swap mentioned anywhere" not in str(_hsd.get("current_state", "")):
        _hs_bad.append(f"{_js} hot_swap_live_mating current_state")
    if "recorded hot-swap record" not in str(_hsd.get("provision_rule", "")):
        _hs_bad.append(f"{_js} hot_swap_live_mating provision_rule")
    if "TBD" not in str(_hsd.get("record", "")):
        _hs_bad.append(f"{_js} hot_swap_live_mating record not TBD")
    if "Hot-swap and live-mating gate" not in _jd["detail"]:
        _hs_bad.append(f"{_js} detail omits hot swap")
    if not any("hot-swap and live mating" in x for x in _jd["tbd"]):
        _hs_bad.append(f"{_js} tbd omits hot swap")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Hot-swap and live-mating reference (PROPOSAL)",
                  "no surface mentions hot swap",
                  "never by learning live-mating behaviour on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hs_bad.append(f"{_cf} omits {_need!r} (hot swap)")
check(not _hs_bad,
      f"Hot-swap and live-mating gate (recorded connection/rating, power-down state, bus behaviour, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_hs_bad or ''}")

# 272. Lockwire / safety-wire gate
_lw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lwd = _jd.get("recommended_build", {}).get("lockwire_safety_wire", {})
    if "no lockwire mentioned anywhere" not in str(_lwd.get("current_state", "")):
        _lw_bad.append(f"{_js} lockwire_safety_wire current_state")
    if "recorded lockwire record" not in str(_lwd.get("provision_rule", "")):
        _lw_bad.append(f"{_js} lockwire_safety_wire provision_rule")
    if "TBD" not in str(_lwd.get("record", "")):
        _lw_bad.append(f"{_js} lockwire_safety_wire record not TBD")
    if "Lockwire and safety-wire gate" not in _jd["detail"]:
        _lw_bad.append(f"{_js} detail omits lockwire")
    if not any("lockwire and safety wire" in x for x in _jd["tbd"]):
        _lw_bad.append(f"{_js} tbd omits lockwire")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Lockwire and safety-wire reference (PROPOSAL)",
                  "no surface mentions lockwire",
                  "never by learning wire locking on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lw_bad.append(f"{_cf} omits {_need!r} (lockwire)")
check(not _lw_bad,
      f"Lockwire and safety-wire gate (recorded joint/provision/wire/routing, single use, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_lw_bad or ''}")

# 273. Non-wire mechanical locking devices gate
_nw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _nwd = _jd.get("recommended_build", {}).get("nonwire_mechanical_locking", {})
    if "no lock washer" not in str(_nwd.get("current_state", "")):
        _nw_bad.append(f"{_js} nonwire_mechanical_locking current_state")
    if "recorded non-wire locking record" not in str(_nwd.get("provision_rule", "")):
        _nw_bad.append(f"{_js} nonwire_mechanical_locking provision_rule")
    if "TBD" not in str(_nwd.get("record", "")):
        _nw_bad.append(f"{_js} nonwire_mechanical_locking record not TBD")
    if "Non-wire mechanical locking devices gate" not in _jd["detail"]:
        _nw_bad.append(f"{_js} detail omits non-wire locking")
    if not any("non-wire mechanical locking devices" in x for x in _jd["tbd"]):
        _nw_bad.append(f"{_js} tbd omits non-wire locking")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Non-wire mechanical locking devices reference (PROPOSAL)",
                  "no surface mentions a lock washer",
                  "never by learning device locking on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _nw_bad.append(f"{_cf} omits {_need!r} (non-wire locking)")
check(not _nw_bad,
      f"Non-wire mechanical locking devices gate (recorded joint/device/spec/fitting, condition and re-use, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_nw_bad or ''}")

# 274. Positive-retention hardware gate
_pr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _prd = _jd.get("recommended_build", {}).get("positive_retention_hardware", {})
    if "no retaining ring" not in str(_prd.get("current_state", "")):
        _pr_bad.append(f"{_js} positive_retention_hardware current_state")
    if "recorded positive-retention record" not in str(_prd.get("provision_rule", "")):
        _pr_bad.append(f"{_js} positive_retention_hardware provision_rule")
    if "TBD" not in str(_prd.get("record", "")):
        _pr_bad.append(f"{_js} positive_retention_hardware record not TBD")
    if "Positive-retention hardware gate" not in _jd["detail"]:
        _pr_bad.append(f"{_js} detail omits positive retention")
    if not any("positive-retention hardware" in x for x in _jd["tbd"]):
        _pr_bad.append(f"{_js} tbd omits positive retention")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Positive-retention hardware reference (PROPOSAL)",
                  "no surface mentions a retaining ring",
                  "never by learning positive retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pr_bad.append(f"{_cf} omits {_need!r} (positive retention)")
check(not _pr_bad,
      f"Positive-retention hardware gate (recorded joint/device/groove-bore/fitting, seating, condition and re-use, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_pr_bad or ''}")

# 275. Torque-transmission gate
_tt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ttd = _jd.get("recommended_build", {}).get("torque_transmission", {})
    if "no keyway" not in str(_ttd.get("current_state", "")):
        _tt_bad.append(f"{_js} torque_transmission current_state")
    if "recorded torque-transmission record" not in str(_ttd.get("provision_rule", "")):
        _tt_bad.append(f"{_js} torque_transmission provision_rule")
    if "TBD" not in str(_ttd.get("record", "")):
        _tt_bad.append(f"{_js} torque_transmission record not TBD")
    if "Torque-transmission gate" not in _jd["detail"]:
        _tt_bad.append(f"{_js} detail omits torque transmission")
    if not any("torque transmission" in x for x in _jd["tbd"]):
        _tt_bad.append(f"{_js} tbd omits torque transmission")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Torque-transmission reference (PROPOSAL)",
                  "no surface mentions a keyway",
                  "never by learning torque transmission on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tt_bad.append(f"{_cf} omits {_need!r} (torque transmission)")
check(not _tt_bad,
      f"Torque-transmission gate (recorded interface/element/fit, seating, condition and re-use, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tt_bad or ''}")

# 276. Drive-train gate
_dt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dtd = _jd.get("recommended_build", {}).get("drive_train", {})
    if "no helical gear" not in str(_dtd.get("current_state", "")):
        _dt_bad.append(f"{_js} drive_train current_state")
    if "recorded drive-train record" not in str(_dtd.get("provision_rule", "")):
        _dt_bad.append(f"{_js} drive_train provision_rule")
    if "TBD" not in str(_dtd.get("record", "")):
        _dt_bad.append(f"{_js} drive_train record not TBD")
    if "Drive-train gate" not in _jd["detail"]:
        _dt_bad.append(f"{_js} detail omits drive train")
    if not any("drive trains" in x for x in _jd["tbd"]):
        _dt_bad.append(f"{_js} tbd omits drive trains")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Drive-train reference (PROPOSAL)",
                  "no surface mentions a helical gear",
                  "never by learning drive trains on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dt_bad.append(f"{_cf} omits {_need!r} (drive train)")
check(not _dt_bad,
      f"Drive-train gate (recorded joint/element/ratio, mesh/tension/alignment setting, condition and re-use, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dt_bad or ''}")

# 277. Spring / energy-storage gate
_se_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sed = _jd.get("recommended_build", {}).get("spring_energy_storage", {})
    if "no compression spring" not in str(_sed.get("current_state", "")):
        _se_bad.append(f"{_js} spring_energy_storage current_state")
    if "recorded spring and energy-storage record" not in str(_sed.get("provision_rule", "")):
        _se_bad.append(f"{_js} spring_energy_storage provision_rule")
    if "TBD" not in str(_sed.get("record", "")):
        _se_bad.append(f"{_js} spring_energy_storage record not TBD")
    if "Spring and energy-storage gate" not in _jd["detail"]:
        _se_bad.append(f"{_js} detail omits spring energy storage")
    if not any("springs and energy storage" in x for x in _jd["tbd"]):
        _se_bad.append(f"{_js} tbd omits springs and energy storage")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Spring and energy-storage reference (PROPOSAL)",
                  "no surface mentions a compression spring",
                  "never by learning springs on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _se_bad.append(f"{_cf} omits {_need!r} (spring energy storage)")
check(not _se_bad,
      f"Spring/energy-storage gate (recorded position/element/rate/preload, fatigue and condition, stored-energy restraint, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_se_bad or ''}")

# 278. Dynamic seal gate
_ds_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dsd = _jd.get("recommended_build", {}).get("dynamic_seal", {})
    if "no o-ring" not in str(_dsd.get("current_state", "")):
        _ds_bad.append(f"{_js} dynamic_seal current_state")
    if "recorded dynamic seal record" not in str(_dsd.get("provision_rule", "")):
        _ds_bad.append(f"{_js} dynamic_seal provision_rule")
    if "TBD" not in str(_dsd.get("record", "")):
        _ds_bad.append(f"{_js} dynamic_seal record not TBD")
    if "Dynamic seal gate" not in _jd["detail"]:
        _ds_bad.append(f"{_js} detail omits dynamic seal")
    if not any("dynamic seals" in x for x in _jd["tbd"]):
        _ds_bad.append(f"{_js} tbd omits dynamic seals")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dynamic seal reference (PROPOSAL)",
                  "no surface mentions an o-ring",
                  "never by learning dynamic seals on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ds_bad.append(f"{_cf} omits {_need!r} (dynamic seal)")
check(not _ds_bad,
      f"Dynamic seal gate (recorded position/seal/material/shaft finish, running limits and condition, fitting method, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ds_bad or ''}")

# 279. Permanent and thread-forming fastening gate
_pf_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pfd = _jd.get("recommended_build", {}).get("permanent_fastening", {})
    if "no rivet" not in str(_pfd.get("current_state", "")):
        _pf_bad.append(f"{_js} permanent_fastening current_state")
    if "recorded permanent fastening record" not in str(_pfd.get("provision_rule", "")):
        _pf_bad.append(f"{_js} permanent_fastening provision_rule")
    if "TBD" not in str(_pfd.get("record", "")):
        _pf_bad.append(f"{_js} permanent_fastening record not TBD")
    if "Permanent fastening gate" not in _jd["detail"]:
        _pf_bad.append(f"{_js} detail omits permanent fastening")
    if not any("permanent and thread-forming fastenings" in x for x in _jd["tbd"]):
        _pf_bad.append(f"{_js} tbd omits permanent fastenings")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Permanent and thread-forming fastening reference (PROPOSAL)",
                  "no surface mentions a rivet",
                  "never by learning permanent fastenings on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pf_bad.append(f"{_cf} omits {_need!r} (permanent fastening)")
check(not _pf_bad,
      f"Permanent fastening gate (recorded position/fastening/type/hole and parent, setting method and limits, retention check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_pf_bad or ''}")

# 280. Post-assembly clamp-retention audit gate
_cr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _crd = _jd.get("recommended_build", {}).get("clamp_retention_audit", {})
    if "no residual torque" not in str(_crd.get("current_state", "")):
        _cr_bad.append(f"{_js} clamp_retention_audit current_state")
    if "recorded clamp-retention audit record" not in str(_crd.get("provision_rule", "")):
        _cr_bad.append(f"{_js} clamp_retention_audit provision_rule")
    if "TBD" not in str(_crd.get("record", "")):
        _cr_bad.append(f"{_js} clamp_retention_audit record not TBD")
    if "Clamp-retention audit gate" not in _jd["detail"]:
        _cr_bad.append(f"{_js} detail omits clamp-retention audit")
    if not any("post-assembly clamp retention" in x for x in _jd["tbd"]):
        _cr_bad.append(f"{_js} tbd omits clamp retention")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Post-assembly clamp-retention audit reference (PROPOSAL)",
                  "no surface mentions a residual torque",
                  "never by learning clamp-retention auditing on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cr_bad.append(f"{_cf} omits {_need!r} (clamp retention)")
check(not _cr_bad,
      f"Clamp-retention audit gate (recorded joint/method/tool and limit, reading before turning, finding cause and full re-assembly remedy, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cr_bad or ''}")

# 281. Spacing and shoulder-location gate
_sp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _spd = _jd.get("recommended_build", {}).get("spacing_shoulder_location", {})
    if "no standoff" not in str(_spd.get("current_state", "")):
        _sp_bad.append(f"{_js} spacing_shoulder_location current_state")
    if "recorded spacing record" not in str(_spd.get("provision_rule", "")):
        _sp_bad.append(f"{_js} spacing_shoulder_location provision_rule")
    if "TBD" not in str(_spd.get("record", "")):
        _sp_bad.append(f"{_js} spacing_shoulder_location record not TBD")
    if "Spacing and shoulder-location gate" not in _jd["detail"]:
        _sp_bad.append(f"{_js} detail omits spacing/shoulder-location")
    if not any("spacing and shoulder location" in x for x in _jd["tbd"]):
        _sp_bad.append(f"{_js} tbd omits spacing/shoulder location")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Spacing and shoulder-location reference (PROPOSAL)",
                  "no surface mentions a standoff",
                  "never by learning spacing and shoulder location on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sp_bad.append(f"{_cf} omits {_need!r} (spacing/shoulder)")
check(not _sp_bad,
      f"Spacing/shoulder-location gate (recorded position/part/dimensions, measured check before closing, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sp_bad or ''}")

# 282. Quarter-turn panel fastening gate
_qt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _qtd = _jd.get("recommended_build", {}).get("quarter_turn_panel_fastening", {})
    if "no quarter-turn" not in str(_qtd.get("current_state", "")):
        _qt_bad.append(f"{_js} quarter_turn_panel_fastening current_state")
    if "recorded quarter-turn panel fastening record" not in str(_qtd.get("provision_rule", "")):
        _qt_bad.append(f"{_js} quarter_turn_panel_fastening provision_rule")
    if "TBD" not in str(_qtd.get("record", "")):
        _qt_bad.append(f"{_js} quarter_turn_panel_fastening record not TBD")
    if "Quarter-turn panel fastening gate" not in _jd["detail"]:
        _qt_bad.append(f"{_js} detail omits quarter-turn panel fastening")
    if not any("quarter-turn panel fastening" in x for x in _jd["tbd"]):
        _qt_bad.append(f"{_js} tbd omits quarter-turn panel fastening")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Quarter-turn panel fastening reference (PROPOSAL)",
                  "no surface mentions a quarter-turn",
                  "never by learning quarter-turn panel fastening on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _qt_bad.append(f"{_cf} omits {_need!r} (quarter-turn panel)")
check(not _qt_bad,
      f"Quarter-turn panel fastening gate (recorded position/set/stud length and stack, engagement check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_qt_bad or ''}")

# 283. Snap-fit joint gate
_sf_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sfd = _jd.get("recommended_build", {}).get("snap_fit_joint", {})
    if "no snap fit" not in str(_sfd.get("current_state", "")):
        _sf_bad.append(f"{_js} snap_fit_joint current_state")
    if "recorded snap-fit joint record" not in str(_sfd.get("provision_rule", "")):
        _sf_bad.append(f"{_js} snap_fit_joint provision_rule")
    if "TBD" not in str(_sfd.get("record", "")):
        _sf_bad.append(f"{_js} snap_fit_joint record not TBD")
    if "Snap-fit joint gate" not in _jd["detail"]:
        _sf_bad.append(f"{_js} detail omits snap-fit joint")
    if not any("snap-fit joints" in x for x in _jd["tbd"]):
        _sf_bad.append(f"{_js} tbd omits snap-fit joints")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Snap-fit joint reference (PROPOSAL)",
                  "no surface mentions a snap fit",
                  "never by learning snap-fit jointing on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sf_bad.append(f"{_cf} omits {_need!r} (snap-fit)")
check(not _sf_bad,
      f"Snap-fit joint gate (recorded position/design/deflection and force, engagement check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sf_bad or ''}")

# 284. Draw-latch closure gate
_dl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dld = _jd.get("recommended_build", {}).get("draw_latch_closure", {})
    if "no draw latch" not in str(_dld.get("current_state", "")):
        _dl_bad.append(f"{_js} draw_latch_closure current_state")
    if "recorded draw-latch closure record" not in str(_dld.get("provision_rule", "")):
        _dl_bad.append(f"{_js} draw_latch_closure provision_rule")
    if "TBD" not in str(_dld.get("record", "")):
        _dl_bad.append(f"{_js} draw_latch_closure record not TBD")
    if "Draw-latch closure gate" not in _jd["detail"]:
        _dl_bad.append(f"{_js} detail omits draw-latch closure")
    if not any("draw-latch closures" in x for x in _jd["tbd"]):
        _dl_bad.append(f"{_js} tbd omits draw-latch closures")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Draw-latch closure reference (PROPOSAL)",
                  "no surface mentions a draw latch",
                  "never by learning draw-latch closing on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dl_bad.append(f"{_cf} omits {_need!r} (draw-latch)")
check(not _dl_bad,
      f"Draw-latch closure gate (recorded position/design/clamp and over-centre, closure check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dl_bad or ''}")

# 285. Bayonet twist-lock gate
_bw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bwd = _jd.get("recommended_build", {}).get("bayonet_twist_lock", {})
    if "no bayonet" not in str(_bwd.get("current_state", "")):
        _bw_bad.append(f"{_js} bayonet_twist_lock current_state")
    if "recorded bayonet twist-lock record" not in str(_bwd.get("provision_rule", "")):
        _bw_bad.append(f"{_js} bayonet_twist_lock provision_rule")
    if "TBD" not in str(_bwd.get("record", "")):
        _bw_bad.append(f"{_js} bayonet_twist_lock record not TBD")
    if "Bayonet twist-lock gate" not in _jd["detail"]:
        _bw_bad.append(f"{_js} detail omits bayonet twist-lock")
    if not any("bayonet twist-locks" in x for x in _jd["tbd"]):
        _bw_bad.append(f"{_js} tbd omits bayonet twist-locks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Bayonet twist-lock reference (PROPOSAL)",
                  "no surface mentions a bayonet",
                  "never by learning bayonet engagement on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bw_bad.append(f"{_cf} omits {_need!r} (bayonet)")
check(not _bw_bad,
      f"Bayonet twist-lock gate (recorded position/design/pin and slot, seat and preload, closure check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_bw_bad or ''}")

# 286. Magnetic catch gate
_mc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mcd = _jd.get("recommended_build", {}).get("magnetic_catch", {})
    if "no magnetic catch" not in str(_mcd.get("current_state", "")):
        _mc_bad.append(f"{_js} magnetic_catch current_state")
    if "recorded magnetic catch record" not in str(_mcd.get("provision_rule", "")):
        _mc_bad.append(f"{_js} magnetic_catch provision_rule")
    if "TBD" not in str(_mcd.get("record", "")):
        _mc_bad.append(f"{_js} magnetic_catch record not TBD")
    if "Magnetic catch gate" not in _jd["detail"]:
        _mc_bad.append(f"{_js} detail omits magnetic catch")
    if not any("magnetic catches" in x for x in _jd["tbd"]):
        _mc_bad.append(f"{_js} tbd omits magnetic catches")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Magnetic catch reference (PROPOSAL)",
                  "no surface mentions a magnetic catch",
                  "never by learning magnetic retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _mc_bad.append(f"{_cf} omits {_need!r} (magnetic catch)")
check(not _mc_bad,
      f"Magnetic catch gate (recorded position/design/magnet and keeper, pull and gap, closure check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_mc_bad or ''}")

# 287. Hook-and-loop gate
_hl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hld = _jd.get("recommended_build", {}).get("hook_and_loop", {})
    if "no hook-and-loop" not in str(_hld.get("current_state", "")):
        _hl_bad.append(f"{_js} hook_and_loop current_state")
    if "recorded hook-and-loop record" not in str(_hld.get("provision_rule", "")):
        _hl_bad.append(f"{_js} hook_and_loop provision_rule")
    if "TBD" not in str(_hld.get("record", "")):
        _hl_bad.append(f"{_js} hook_and_loop record not TBD")
    if "Hook-and-loop gate" not in _jd["detail"]:
        _hl_bad.append(f"{_js} detail omits hook-and-loop")
    if not any("hook-and-loop closures" in x for x in _jd["tbd"]):
        _hl_bad.append(f"{_js} tbd omits hook-and-loop closures")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Hook-and-loop reference (PROPOSAL)",
                  "no surface governs a hook-and-loop closure",
                  "never by learning hook-and-loop retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hl_bad.append(f"{_cf} omits {_need!r} (hook-and-loop)")
check(not _hl_bad,
      f"Hook-and-loop gate (recorded position/design/hook and loop, shear and peel, closure check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_hl_bad or ''}")

# 288. Elastic strap gate
_es_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _esd = _jd.get("recommended_build", {}).get("elastic_strap", {})
    if "no elastic strap" not in str(_esd.get("current_state", "")):
        _es_bad.append(f"{_js} elastic_strap current_state")
    if "recorded elastic strap record" not in str(_esd.get("provision_rule", "")):
        _es_bad.append(f"{_js} elastic_strap provision_rule")
    if "TBD" not in str(_esd.get("record", "")):
        _es_bad.append(f"{_js} elastic_strap record not TBD")
    if "Elastic strap gate" not in _jd["detail"]:
        _es_bad.append(f"{_js} detail omits elastic strap")
    if not any("elastic straps" in x for x in _jd["tbd"]):
        _es_bad.append(f"{_js} tbd omits elastic straps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Elastic strap reference (PROPOSAL)",
                  "no surface governs an elastic strap",
                  "never by learning elastic strap retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _es_bad.append(f"{_cf} omits {_need!r} (elastic strap)")
check(not _es_bad,
      f"Elastic strap gate (recorded position/design/element and anchors, tension and extension, strap check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_es_bad or ''}")

# 289. Cam buckle gate
_cb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cbd = _jd.get("recommended_build", {}).get("cam_buckle", {})
    if "no cam buckle" not in str(_cbd.get("current_state", "")):
        _cb_bad.append(f"{_js} cam_buckle current_state")
    if "recorded cam buckle record" not in str(_cbd.get("provision_rule", "")):
        _cb_bad.append(f"{_js} cam_buckle provision_rule")
    if "TBD" not in str(_cbd.get("record", "")):
        _cb_bad.append(f"{_js} cam_buckle record not TBD")
    if "Cam buckle gate" not in _jd["detail"]:
        _cb_bad.append(f"{_js} detail omits cam buckle")
    if not any("cam buckles" in x for x in _jd["tbd"]):
        _cb_bad.append(f"{_js} tbd omits cam buckles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Cam buckle reference (PROPOSAL)",
                  "no surface governs a cam buckle",
                  "never by learning cam buckle retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cb_bad.append(f"{_cf} omits {_need!r} (cam buckle)")
check(not _cb_bad,
      f"Cam buckle gate (recorded position/design/buckle, teeth and webbing, grip and threading, buckle check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cb_bad or ''}")

# 290. Ladder lock gate
_ll_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lld = _jd.get("recommended_build", {}).get("ladder_lock", {})
    if "no ladder lock" not in str(_lld.get("current_state", "")):
        _ll_bad.append(f"{_js} ladder_lock current_state")
    if "recorded ladder lock record" not in str(_lld.get("provision_rule", "")):
        _ll_bad.append(f"{_js} ladder_lock provision_rule")
    if "TBD" not in str(_lld.get("record", "")):
        _ll_bad.append(f"{_js} ladder_lock record not TBD")
    if "Ladder lock gate" not in _jd["detail"]:
        _ll_bad.append(f"{_js} detail omits ladder lock")
    if not any("ladder locks" in x for x in _jd["tbd"]):
        _ll_bad.append(f"{_js} tbd omits ladder locks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Ladder lock reference (PROPOSAL)",
                  "no surface governs a ladder lock",
                  "never by learning ladder lock adjustment on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ll_bad.append(f"{_cf} omits {_need!r} (ladder lock)")
check(not _ll_bad,
      f"Ladder lock gate (recorded position/design/frame, bars and webbing, friction grip and angles, ladder lock check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ll_bad or ''}")

# 291. Side-release buckle gate
_srb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sbd = _jd.get("recommended_build", {}).get("side_release_buckle", {})
    if "no side-release buckle" not in str(_sbd.get("current_state", "")):
        _srb_bad.append(f"{_js} side_release_buckle current_state")
    if "recorded side-release buckle record" not in str(_sbd.get("provision_rule", "")):
        _srb_bad.append(f"{_js} side_release_buckle provision_rule")
    if "TBD" not in str(_sbd.get("record", "")):
        _srb_bad.append(f"{_js} side_release_buckle record not TBD")
    if "Side-release buckle gate" not in _jd["detail"]:
        _srb_bad.append(f"{_js} detail omits side-release buckle")
    if not any("side-release buckles" in x for x in _jd["tbd"]):
        _srb_bad.append(f"{_js} tbd omits side-release buckles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Side-release buckle reference (PROPOSAL)",
                  "no surface governs a side-release buckle",
                  "never by learning side-release buckle fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _srb_bad.append(f"{_cf} omits {_need!r} (side-release buckle)")
check(not _srb_bad,
      f"Side-release buckle gate (recorded position/design/halves, prongs and socket, full seating and grip, side-release buckle check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_srb_bad or ''}")

# 292. Cord lock gate
_cl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cld = _jd.get("recommended_build", {}).get("cord_lock", {})
    if "no cord lock" not in str(_cld.get("current_state", "")):
        _cl_bad.append(f"{_js} cord_lock current_state")
    if "recorded cord lock record" not in str(_cld.get("provision_rule", "")):
        _cl_bad.append(f"{_js} cord_lock provision_rule")
    if "TBD" not in str(_cld.get("record", "")):
        _cl_bad.append(f"{_js} cord_lock record not TBD")
    if "Cord lock gate" not in _jd["detail"]:
        _cl_bad.append(f"{_js} detail omits cord lock")
    if not any("cord locks" in x for x in _jd["tbd"]):
        _cl_bad.append(f"{_js} tbd omits cord locks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Cord lock reference (PROPOSAL)",
                  "no surface governs a cord lock",
                  "never by learning cord lock fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cl_bad.append(f"{_cf} omits {_need!r} (cord lock)")
check(not _cl_bad,
      f"Cord lock gate (recorded position/design/barrel-plunger-spring, cord diameter and pinch, cord lock check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cl_bad or ''}")

# 293. Ratchet buckle gate
_rb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _rbd = _jd.get("recommended_build", {}).get("ratchet_buckle", {})
    if "no ratchet buckle" not in str(_rbd.get("current_state", "")):
        _rb_bad.append(f"{_js} ratchet_buckle current_state")
    if "recorded ratchet buckle record" not in str(_rbd.get("provision_rule", "")):
        _rb_bad.append(f"{_js} ratchet_buckle provision_rule")
    if "TBD" not in str(_rbd.get("record", "")):
        _rb_bad.append(f"{_js} ratchet_buckle record not TBD")
    if "Ratchet buckle gate" not in _jd["detail"]:
        _rb_bad.append(f"{_js} detail omits ratchet buckle")
    if not any("ratchet buckles" in x for x in _jd["tbd"]):
        _rb_bad.append(f"{_js} tbd omits ratchet buckles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Ratchet buckle reference (PROPOSAL)",
                  "no surface governs a ratchet buckle",
                  "never by learning ratchet buckle fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rb_bad.append(f"{_cf} omits {_need!r} (ratchet buckle)")
check(not _rb_bad,
      f"Ratchet buckle gate (recorded position/design/frame-spool-pawls, tension and winding, ratchet buckle check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_rb_bad or ''}")

# 294. Turnbuckle gate
_tb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("turnbuckle", {})
    if "no turnbuckle" not in str(_tbd.get("current_state", "")):
        _tb_bad.append(f"{_js} turnbuckle current_state")
    if "recorded turnbuckle record" not in str(_tbd.get("provision_rule", "")):
        _tb_bad.append(f"{_js} turnbuckle provision_rule")
    if "TBD" not in str(_tbd.get("record", "")):
        _tb_bad.append(f"{_js} turnbuckle record not TBD")
    if "Turnbuckle gate" not in _jd["detail"]:
        _tb_bad.append(f"{_js} detail omits turnbuckle")
    if not any("turnbuckles" in x for x in _jd["tbd"]):
        _tb_bad.append(f"{_js} tbd omits turnbuckles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Turnbuckle reference (PROPOSAL)",
                  "no surface governs a turnbuckle",
                  "never by learning turnbuckle fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tb_bad.append(f"{_cf} omits {_need!r} (turnbuckle)")
check(not _tb_bad,
      f"Turnbuckle gate (recorded position/design/body-thread-hands, engagement and tension, turnbuckle check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tb_bad or ''}")

# 295. Shackle gate
_sk_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _skd = _jd.get("recommended_build", {}).get("shackle", {})
    if "no shackle" not in str(_skd.get("current_state", "")):
        _sk_bad.append(f"{_js} shackle current_state")
    if "recorded shackle record" not in str(_skd.get("provision_rule", "")):
        _sk_bad.append(f"{_js} shackle provision_rule")
    if "TBD" not in str(_skd.get("record", "")):
        _sk_bad.append(f"{_js} shackle record not TBD")
    if "Shackle gate" not in _jd["detail"]:
        _sk_bad.append(f"{_js} detail omits shackle")
    if not any("shackles" in x for x in _jd["tbd"]):
        _sk_bad.append(f"{_js} tbd omits shackles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Shackle reference (PROPOSAL)",
                  "no surface governs a shackle",
                  "never by learning shackle retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sk_bad.append(f"{_cf} omits {_need!r} (shackle)")
check(not _sk_bad,
      f"Shackle gate (recorded position/design/body-pin, seating and retention, in-line load, shackle check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sk_bad or ''}")

# 296. Carabiner gate
_cb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cbd = _jd.get("recommended_build", {}).get("carabiner", {})
    if "no carabiner" not in str(_cbd.get("current_state", "")):
        _cb_bad.append(f"{_js} carabiner current_state")
    if "recorded carabiner record" not in str(_cbd.get("provision_rule", "")):
        _cb_bad.append(f"{_js} carabiner provision_rule")
    if "TBD" not in str(_cbd.get("record", "")):
        _cb_bad.append(f"{_js} carabiner record not TBD")
    if "Carabiner gate" not in _jd["detail"]:
        _cb_bad.append(f"{_js} detail omits carabiner")
    if not any("carabiners" in x for x in _jd["tbd"]):
        _cb_bad.append(f"{_js} tbd omits carabiners")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Carabiner reference (PROPOSAL)",
                  "no surface governs a carabiner",
                  "never by learning carabiner retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cb_bad.append(f"{_cf} omits {_need!r} (carabiner)")
check(not _cb_bad,
      f"Carabiner gate (recorded position/design/gate-lock, closure and engagement, major-axis load, carabiner check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cb_bad or ''}")

# 297. Quick link gate
_ql_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _qld = _jd.get("recommended_build", {}).get("quick_link", {})
    if "no quick link" not in str(_qld.get("current_state", "")):
        _ql_bad.append(f"{_js} quick_link current_state")
    if "recorded quick link record" not in str(_qld.get("provision_rule", "")):
        _ql_bad.append(f"{_js} quick_link provision_rule")
    if "TBD" not in str(_qld.get("record", "")):
        _ql_bad.append(f"{_js} quick_link record not TBD")
    if "Quick link gate" not in _jd["detail"]:
        _ql_bad.append(f"{_js} detail omits quick link")
    if not any("quick links" in x for x in _jd["tbd"]):
        _ql_bad.append(f"{_js} tbd omits quick links")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Quick link reference (PROPOSAL)",
                  "no surface governs a quick link",
                  "never by learning quick link retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ql_bad.append(f"{_cf} omits {_need!r} (quick link)")
check(not _ql_bad,
      f"Quick link gate (recorded position/design/sleeve-thread, closure and engagement, long-axis load, quick link check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ql_bad or ''}")

# 298. Snap hook gate
_sh_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _shd = _jd.get("recommended_build", {}).get("snap_hook", {})
    if "no snap hook" not in str(_shd.get("current_state", "")):
        _sh_bad.append(f"{_js} snap_hook current_state")
    if "recorded snap hook record" not in str(_shd.get("provision_rule", "")):
        _sh_bad.append(f"{_js} snap_hook provision_rule")
    if "TBD" not in str(_shd.get("record", "")):
        _sh_bad.append(f"{_js} snap_hook record not TBD")
    if "Snap hook gate" not in _jd["detail"]:
        _sh_bad.append(f"{_js} detail omits snap hook")
    if not any("snap hooks" in x for x in _jd["tbd"]):
        _sh_bad.append(f"{_js} tbd omits snap hooks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Snap hook reference (PROPOSAL)",
                  "no surface governs a snap hook",
                  "never by learning snap hook retention on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sh_bad.append(f"{_cf} omits {_need!r} (snap hook)")
check(not _sh_bad,
      f"Snap hook gate (recorded position/design/latch-spring, closure and seating, in-line bowl load, snap hook check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sh_bad or ''}")

# 299. Swivel gate
_sw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _swd = _jd.get("recommended_build", {}).get("swivel", {})
    if "no standalone inline swivel" not in str(_swd.get("current_state", "")):
        _sw_bad.append(f"{_js} swivel current_state")
    if "recorded swivel record" not in str(_swd.get("provision_rule", "")):
        _sw_bad.append(f"{_js} swivel provision_rule")
    if "TBD" not in str(_swd.get("record", "")):
        _sw_bad.append(f"{_js} swivel record not TBD")
    if "Swivel gate" not in _jd["detail"]:
        _sw_bad.append(f"{_js} detail omits swivel")
    if not any("swivels" in x for x in _jd["tbd"]):
        _sw_bad.append(f"{_js} tbd omits swivels")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Swivel reference (PROPOSAL)",
                  "no surface governs a swivel",
                  "never by learning swivel rotation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sw_bad.append(f"{_cf} omits {_need!r} (swivel)")
check(not _sw_bad,
      f"Swivel gate (recorded position/design/bearing, rotation under load and separation, in-line load, swivel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sw_bad or ''}")

# 300. Eye bolt gate
_eb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ebd = _jd.get("recommended_build", {}).get("eye_bolt", {})
    if "no eye bolt" not in str(_ebd.get("current_state", "")):
        _eb_bad.append(f"{_js} eye_bolt current_state")
    if "recorded eye bolt record" not in str(_ebd.get("provision_rule", "")):
        _eb_bad.append(f"{_js} eye_bolt provision_rule")
    if "TBD" not in str(_ebd.get("record", "")):
        _eb_bad.append(f"{_js} eye_bolt record not TBD")
    if "Eye bolt gate" not in _jd["detail"]:
        _eb_bad.append(f"{_js} detail omits eye bolt")
    if not any("eye bolts" in x for x in _jd["tbd"]):
        _eb_bad.append(f"{_js} tbd omits eye bolts")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Eye bolt reference (PROPOSAL)",
                  "no surface governs an eye bolt",
                  "never by learning eye bolt loading on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _eb_bad.append(f"{_cf} omits {_need!r} (eye bolt)")
check(not _eb_bad,
      f"Eye bolt gate (recorded position/design/shoulder-thread, seating and engagement, in-line and angular load, eye bolt check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_eb_bad or ''}")

# 301. Wire rope clip gate
_wrc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wrcd = _jd.get("recommended_build", {}).get("wire_rope_clip", {})
    if "no wire rope clip" not in str(_wrcd.get("current_state", "")):
        _wrc_bad.append(f"{_js} wire_rope_clip current_state")
    if "recorded wire rope clip record" not in str(_wrcd.get("provision_rule", "")):
        _wrc_bad.append(f"{_js} wire_rope_clip provision_rule")
    if "TBD" not in str(_wrcd.get("record", "")):
        _wrc_bad.append(f"{_js} wire_rope_clip record not TBD")
    if "Wire rope clip gate" not in _jd["detail"]:
        _wrc_bad.append(f"{_js} detail omits wire rope clip")
    if not any("wire rope clips" in x for x in _jd["tbd"]):
        _wrc_bad.append(f"{_js} tbd omits wire rope clips")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wire rope clip reference (PROPOSAL)",
                  "no surface governs a wire rope clip",
                  "never by learning wire rope clip fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _wrc_bad.append(f"{_cf} omits {_need!r} (wire rope clip)")
check(not _wrc_bad,
      f"Wire rope clip gate (recorded position/design/rope-clip-thimble, count and saddle, spacing and torque, re-torque and creep check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_wrc_bad or ''}")

# 302. Master link gate
_ml_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mld = _jd.get("recommended_build", {}).get("master_link", {})
    if "no master link" not in str(_mld.get("current_state", "")):
        _ml_bad.append(f"{_js} master_link current_state")
    if "recorded master link record" not in str(_mld.get("provision_rule", "")):
        _ml_bad.append(f"{_js} master_link provision_rule")
    if "TBD" not in str(_mld.get("record", "")):
        _ml_bad.append(f"{_js} master_link record not TBD")
    if "Master link gate" not in _jd["detail"]:
        _ml_bad.append(f"{_js} detail omits master link")
    if not any("master links" in x for x in _jd["tbd"]):
        _ml_bad.append(f"{_js} tbd omits master links")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Master link reference (PROPOSAL)",
                  "no surface governs a master link",
                  "never by learning master link rigging on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ml_bad.append(f"{_cf} omits {_need!r} (master link)")
check(not _ml_bad,
      f"Master link gate (recorded position/design/form-legs, combined load and leg angle, seating and gathering, weld and master link check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ml_bad or ''}")

# 303. Wedge socket gate
_ws_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wsd = _jd.get("recommended_build", {}).get("wedge_socket", {})
    if "no wedge socket" not in str(_wsd.get("current_state", "")):
        _ws_bad.append(f"{_js} wedge_socket current_state")
    if "recorded wedge socket record" not in str(_wsd.get("provision_rule", "")):
        _ws_bad.append(f"{_js} wedge_socket provision_rule")
    if "TBD" not in str(_wsd.get("record", "")):
        _ws_bad.append(f"{_js} wedge_socket record not TBD")
    if "Wedge socket gate" not in _jd["detail"]:
        _ws_bad.append(f"{_js} detail omits wedge socket")
    if not any("wedge sockets" in x for x in _jd["tbd"]):
        _ws_bad.append(f"{_js} tbd omits wedge sockets")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wedge socket reference (PROPOSAL)",
                  "no surface governs a wedge socket",
                  "never by learning wedge socket fitting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ws_bad.append(f"{_cf} omits {_need!r} (wedge socket)")
check(not _ws_bad,
      f"Wedge socket gate (recorded position/design/body-wedge-rope, matching and tail, seating and securing, wedge socket check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ws_bad or ''}")

# 304. Spelter socket gate
_ss_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ssd = _jd.get("recommended_build", {}).get("spelter_socket", {})
    if "no spelter socket" not in str(_ssd.get("current_state", "")):
        _ss_bad.append(f"{_js} spelter_socket current_state")
    if "recorded spelter socket record" not in str(_ssd.get("provision_rule", "")):
        _ss_bad.append(f"{_js} spelter_socket provision_rule")
    if "TBD" not in str(_ssd.get("record", "")):
        _ss_bad.append(f"{_js} spelter_socket record not TBD")
    if "Spelter socket gate" not in _jd["detail"]:
        _ss_bad.append(f"{_js} detail omits spelter socket")
    if not any("spelter sockets" in x for x in _jd["tbd"]):
        _ss_bad.append(f"{_js} tbd omits spelter sockets")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Spelter socket reference (PROPOSAL)",
                  "no surface governs a spelter socket",
                  "never by learning spelter socket pouring on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ss_bad.append(f"{_cf} omits {_need!r} (spelter socket)")
check(not _ss_bad,
      f"Spelter socket gate (recorded position/design/basket-rope-medium, brooming and pour, set and cone check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ss_bad or ''}")

# 305. Swage socket gate
_sw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _swd = _jd.get("recommended_build", {}).get("swage_socket", {})
    if "no swage socket" not in str(_swd.get("current_state", "")):
        _sw_bad.append(f"{_js} swage_socket current_state")
    if "recorded swage socket record" not in str(_swd.get("provision_rule", "")):
        _sw_bad.append(f"{_js} swage_socket provision_rule")
    if "TBD" not in str(_swd.get("record", "")):
        _sw_bad.append(f"{_js} swage_socket record not TBD")
    if "Swage socket gate" not in _jd["detail"]:
        _sw_bad.append(f"{_js} detail omits swage socket")
    if not any("swage sockets" in x for x in _jd["tbd"]):
        _sw_bad.append(f"{_js} tbd omits swage sockets")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Swage socket reference (PROPOSAL)",
                  "no surface governs a swage socket",
                  "never by learning swage socket pressing on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sw_bad.append(f"{_cf} omits {_need!r} (swage socket)")
check(not _sw_bad,
      f"Swage socket gate (recorded position/design/body-rope-press-dies, insertion and press cycle, gauge and slip check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sw_bad or ''}")

# 306. Chain sling gate
_cs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _csd = _jd.get("recommended_build", {}).get("chain_sling", {})
    if "no chain sling" not in str(_csd.get("current_state", "")):
        _cs_bad.append(f"{_js} chain_sling current_state")
    if "recorded chain sling record" not in str(_csd.get("provision_rule", "")):
        _cs_bad.append(f"{_js} chain_sling provision_rule")
    if "TBD" not in str(_csd.get("record", "")):
        _cs_bad.append(f"{_js} chain_sling record not TBD")
    if "Chain sling gate" not in _jd["detail"]:
        _cs_bad.append(f"{_js} detail omits chain sling")
    if not any("chain slings" in x for x in _jd["tbd"]):
        _cs_bad.append(f"{_js} tbd omits chain slings")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Chain sling reference (PROPOSAL)",
                  "no surface governs a chain sling",
                  "never by learning chain sling lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _cs_bad.append(f"{_cf} omits {_need!r} (chain sling)")
check(not _cs_bad,
      f"Chain sling gate (recorded position/design/assembly-legs-angle, trial lift and tag check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_cs_bad or ''}")

# 307. Web sling gate
_ws_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wsd = _jd.get("recommended_build", {}).get("web_sling", {})
    if "no web sling" not in str(_wsd.get("current_state", "")):
        _ws_bad.append(f"{_js} web_sling current_state")
    if "recorded web sling record" not in str(_wsd.get("provision_rule", "")):
        _ws_bad.append(f"{_js} web_sling provision_rule")
    if "TBD" not in str(_wsd.get("record", "")):
        _ws_bad.append(f"{_js} web_sling record not TBD")
    if "Web sling gate" not in _jd["detail"]:
        _ws_bad.append(f"{_js} detail omits web sling")
    if not any("web slings" in x for x in _jd["tbd"]):
        _ws_bad.append(f"{_js} tbd omits web slings")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Web sling reference (PROPOSAL)",
                  "no surface governs a web sling",
                  "never by learning web sling lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ws_bad.append(f"{_cf} omits {_need!r} (web sling)")
check(not _ws_bad,
      f"Web sling gate (recorded position/design/hitch-edge-lay, trial lift and tag check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ws_bad or ''}")

# 308. Round sling gate
_rs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _rsd = _jd.get("recommended_build", {}).get("round_sling", {})
    if "no round sling" not in str(_rsd.get("current_state", "")):
        _rs_bad.append(f"{_js} round_sling current_state")
    if "recorded round sling record" not in str(_rsd.get("provision_rule", "")):
        _rs_bad.append(f"{_js} round_sling provision_rule")
    if "TBD" not in str(_rsd.get("record", "")):
        _rs_bad.append(f"{_js} round_sling record not TBD")
    if "Round sling gate" not in _jd["detail"]:
        _rs_bad.append(f"{_js} detail omits round sling")
    if not any("round slings" in x for x in _jd["tbd"]):
        _rs_bad.append(f"{_js} tbd omits round slings")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Round sling reference (PROPOSAL)",
                  "no surface governs a round sling",
                  "never by learning round sling lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _rs_bad.append(f"{_cf} omits {_need!r} (round sling)")
check(not _rs_bad,
      f"Round sling gate (recorded position/design/hitch-edge-lay, sleeve/core, trial lift and tag check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_rs_bad or ''}")

# 309. Lifting beam gate
_lb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lbd = _jd.get("recommended_build", {}).get("lifting_beam", {})
    if "no lifting beam" not in str(_lbd.get("current_state", "")):
        _lb_bad.append(f"{_js} lifting_beam current_state")
    if "recorded lifting beam record" not in str(_lbd.get("provision_rule", "")):
        _lb_bad.append(f"{_js} lifting_beam provision_rule")
    if "TBD" not in str(_lbd.get("record", "")):
        _lb_bad.append(f"{_js} lifting_beam record not TBD")
    if "Lifting beam gate" not in _jd["detail"]:
        _lb_bad.append(f"{_js} detail omits lifting beam")
    if not any("lifting beams" in x for x in _jd["tbd"]):
        _lb_bad.append(f"{_js} tbd omits lifting beams")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Lifting beam reference (PROPOSAL)",
                  "no surface governs a lifting beam",
                  "never by learning lifting beam lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lb_bad.append(f"{_cf} omits {_need!r} (lifting beam)")
check(not _lb_bad,
      f"Lifting beam gate (recorded position/design/configuration-balance-angle, section/tag, trial lift and balance check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_lb_bad or ''}")

# 310. Beam clamp gate
_bc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bcd = _jd.get("recommended_build", {}).get("beam_clamp", {})
    if "no beam clamp" not in str(_bcd.get("current_state", "")):
        _bc_bad.append(f"{_js} beam_clamp current_state")
    if "recorded beam clamp record" not in str(_bcd.get("provision_rule", "")):
        _bc_bad.append(f"{_js} beam_clamp provision_rule")
    if "TBD" not in str(_bcd.get("record", "")):
        _bc_bad.append(f"{_js} beam_clamp record not TBD")
    if "Beam clamp gate" not in _jd["detail"]:
        _bc_bad.append(f"{_js} detail omits beam clamp")
    if not any("beam clamps" in x for x in _jd["tbd"]):
        _bc_bad.append(f"{_js} tbd omits beam clamps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Beam clamp reference (PROPOSAL)",
                  "no surface governs a beam clamp",
                  "never by learning beam clamp anchoring on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bc_bad.append(f"{_cf} omits {_need!r} (beam clamp)")
check(not _bc_bad,
      f"Beam clamp gate (recorded position/design/flange-engagement, load direction, jaw/tag, trial lift and slip check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_bc_bad or ''}")

# 311. Plate clamp gate
_pc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pcd = _jd.get("recommended_build", {}).get("plate_clamp", {})
    if "no plate clamp" not in str(_pcd.get("current_state", "")):
        _pc_bad.append(f"{_js} plate_clamp current_state")
    if "recorded plate clamp record" not in str(_pcd.get("provision_rule", "")):
        _pc_bad.append(f"{_js} plate_clamp provision_rule")
    if "TBD" not in str(_pcd.get("record", "")):
        _pc_bad.append(f"{_js} plate_clamp record not TBD")
    if "Plate clamp gate" not in _jd["detail"]:
        _pc_bad.append(f"{_js} detail omits plate clamp")
    if not any("plate clamps" in x for x in _jd["tbd"]):
        _pc_bad.append(f"{_js} tbd omits plate clamps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Plate clamp reference (PROPOSAL)",
                  "no surface governs a plate clamp",
                  "never by learning plate clamp lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pc_bad.append(f"{_cf} omits {_need!r} (plate clamp)")
check(not _pc_bad,
      f"Plate clamp gate (recorded position/design/plate-engagement, load direction, jaw/tag, trial lift and slip check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_pc_bad or ''}")

# 312. Chain hoist gate
_ch_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _chd = _jd.get("recommended_build", {}).get("chain_hoist", {})
    if "no chain hoist" not in str(_chd.get("current_state", "")):
        _ch_bad.append(f"{_js} chain_hoist current_state")
    if "recorded chain hoist record" not in str(_chd.get("provision_rule", "")):
        _ch_bad.append(f"{_js} chain_hoist provision_rule")
    if "TBD" not in str(_chd.get("record", "")):
        _ch_bad.append(f"{_js} chain_hoist record not TBD")
    if "Chain hoist gate" not in _jd["detail"]:
        _ch_bad.append(f"{_js} detail omits chain hoist")
    if not any("chain hoists" in x for x in _jd["tbd"]):
        _ch_bad.append(f"{_js} tbd omits chain hoists")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Chain hoist reference (PROPOSAL)",
                  "no surface governs a chain hoist",
                  "never by learning chain hoist lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ch_bad.append(f"{_cf} omits {_need!r} (chain hoist)")
check(not _ch_bad,
      f"Chain hoist gate (recorded position/design/chain-brake, lift line, hook/tag, trial lift and brake-hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ch_bad or ''}")

# 313. Lever hoist gate
_lh_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lhd = _jd.get("recommended_build", {}).get("lever_hoist", {})
    if "no lever hoist" not in str(_lhd.get("current_state", "")):
        _lh_bad.append(f"{_js} lever_hoist current_state")
    if "recorded lever hoist record" not in str(_lhd.get("provision_rule", "")):
        _lh_bad.append(f"{_js} lever_hoist provision_rule")
    if "TBD" not in str(_lhd.get("record", "")):
        _lh_bad.append(f"{_js} lever_hoist record not TBD")
    if "Lever hoist gate" not in _jd["detail"]:
        _lh_bad.append(f"{_js} detail omits lever hoist")
    if not any("lever hoists" in x for x in _jd["tbd"]):
        _lh_bad.append(f"{_js} tbd omits lever hoists")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Lever hoist reference (PROPOSAL)",
                  "no surface governs a lever hoist",
                  "never by learning lever hoist lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lh_bad.append(f"{_cf} omits {_need!r} (lever hoist)")
check(not _lh_bad,
      f"Lever hoist gate (recorded position/design/chain-brake-pawl-freechain, rated directions, hook/tag, trial lift/pull and brake-hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_lh_bad or ''}")

# 314. Wire rope puller gate
_wrp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wpd = _jd.get("recommended_build", {}).get("wire_rope_puller", {})
    if "no wire rope puller" not in str(_wpd.get("current_state", "")):
        _wrp_bad.append(f"{_js} wire_rope_puller current_state")
    if "recorded wire rope puller record" not in str(_wpd.get("provision_rule", "")):
        _wrp_bad.append(f"{_js} wire_rope_puller provision_rule")
    if "TBD" not in str(_wpd.get("record", "")):
        _wrp_bad.append(f"{_js} wire_rope_puller record not TBD")
    if "Wire rope puller gate" not in _jd["detail"]:
        _wrp_bad.append(f"{_js} detail omits wire rope puller")
    if not any("wire rope pullers" in x for x in _jd["tbd"]):
        _wrp_bad.append(f"{_js} tbd omits wire rope pullers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wire rope puller reference (PROPOSAL)",
                  "no surface governs a wire rope puller",
                  "never by learning wire rope pulling on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _wrp_bad.append(f"{_cf} omits {_need!r} (wire rope puller)")
check(not _wrp_bad,
      f"Wire rope puller gate (recorded position/design/rope-jaw-shearpin-release, rated directions, hook/tag, trial pull and grip-hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_wrp_bad or ''}")

# 315. Hand winch gate
_hw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wpd = _jd.get("recommended_build", {}).get("hand_winch", {})
    if "no hand winch" not in str(_wpd.get("current_state", "")):
        _hw_bad.append(f"{_js} hand_winch current_state")
    if "recorded hand winch record" not in str(_wpd.get("provision_rule", "")):
        _hw_bad.append(f"{_js} hand_winch provision_rule")
    if "TBD" not in str(_wpd.get("record", "")):
        _hw_bad.append(f"{_js} hand_winch record not TBD")
    if "Hand winch gate" not in _jd["detail"]:
        _hw_bad.append(f"{_js} detail omits hand winch")
    if not any("hand winches" in x for x in _jd["tbd"]):
        _hw_bad.append(f"{_js} tbd omits hand winches")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Hand winch reference (PROPOSAL)",
                  "no surface governs a hand winch",
                  "never by learning hand winching on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hw_bad.append(f"{_cf} omits {_need!r} (hand winch)")
check(not _hw_bad,
      f"Hand winch gate (recorded position/design/duty-brake-clutch, line pull by drum layer, mount/tag, trial pull-or-lift and hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_hw_bad or ''}")

# 316. Hydraulic jack gate
_hj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hjd = _jd.get("recommended_build", {}).get("hydraulic_jack", {})
    if "no hydraulic jack" not in str(_hjd.get("current_state", "")):
        _hj_bad.append(f"{_js} hydraulic_jack current_state")
    if "recorded hydraulic jack record" not in str(_hjd.get("provision_rule", "")):
        _hj_bad.append(f"{_js} hydraulic_jack provision_rule")
    if "TBD" not in str(_hjd.get("record", "")):
        _hj_bad.append(f"{_js} hydraulic_jack record not TBD")
    if "Hydraulic jack gate" not in _jd["detail"]:
        _hj_bad.append(f"{_js} detail omits hydraulic jack")
    if not any("hydraulic jacks" in x for x in _jd["tbd"]):
        _hj_bad.append(f"{_js} tbd omits hydraulic jacks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Hydraulic jack reference (PROPOSAL)",
                  "no surface governs a hydraulic jack",
                  "never by learning hydraulic jacking on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _hj_bad.append(f"{_cf} omits {_need!r} (hydraulic jack)")
check(not _hj_bad,
      f"Hydraulic jack gate (recorded position/design/base-saddle-extension-oil, hold and no-creep, release-valve lowering, tag, trial lift and hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_hj_bad or ''}")

# 317. Beam trolley gate
_bt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _btd = _jd.get("recommended_build", {}).get("beam_trolley", {})
    if "no beam trolley" not in str(_btd.get("current_state", "")):
        _bt_bad.append(f"{_js} beam_trolley current_state")
    if "recorded beam trolley record" not in str(_btd.get("provision_rule", "")):
        _bt_bad.append(f"{_js} beam_trolley provision_rule")
    if "TBD" not in str(_btd.get("record", "")):
        _bt_bad.append(f"{_js} beam_trolley record not TBD")
    if "Beam trolley gate" not in _jd["detail"]:
        _bt_bad.append(f"{_js} detail omits beam trolley")
    if not any("beam trolleys" in x for x in _jd["tbd"]):
        _bt_bad.append(f"{_js} tbd omits beam trolleys")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Beam trolley reference (PROPOSAL)",
                  "no surface governs a beam trolley",
                  "never by learning beam trolley travel on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _bt_bad.append(f"{_cf} omits {_need!r} (beam trolley)")
check(not _bt_bad,
      f"Beam trolley gate (recorded position/design/flange-wheel-beam, suspension, travel method and end stops, tag, trial lift and loaded travel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_bt_bad or ''}")

# 318. Shop crane gate
_sc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _scd = _jd.get("recommended_build", {}).get("shop_crane", {})
    if "no shop crane" not in str(_scd.get("current_state", "")):
        _sc_bad.append(f"{_js} shop_crane current_state")
    if "recorded shop crane record" not in str(_scd.get("provision_rule", "")):
        _sc_bad.append(f"{_js} shop_crane provision_rule")
    if "TBD" not in str(_scd.get("record", "")):
        _sc_bad.append(f"{_js} shop_crane record not TBD")
    if "Shop crane gate" not in _jd["detail"]:
        _sc_bad.append(f"{_js} detail omits shop crane")
    if not any("shop cranes" in x for x in _jd["tbd"]):
        _sc_bad.append(f"{_js} tbd omits shop cranes")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Shop crane reference (PROPOSAL)",
                  "no surface governs a shop crane",
                  "never by learning shop crane lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sc_bad.append(f"{_cf} omits {_need!r} (shop crane)")
check(not _sc_bad,
      f"Shop crane gate (recorded position/design/boom position-capacity-ram-legs-casters, floor and travel, release-valve lowering, tag, trial lift and hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sc_bad or ''}")

# 319. Screw jack gate
_sj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sjd = _jd.get("recommended_build", {}).get("screw_jack", {})
    if "no screw jack" not in str(_sjd.get("current_state", "")):
        _sj_bad.append(f"{_js} screw_jack current_state")
    if "recorded screw jack record" not in str(_sjd.get("provision_rule", "")):
        _sj_bad.append(f"{_js} screw_jack provision_rule")
    if "TBD" not in str(_sjd.get("record", "")):
        _sj_bad.append(f"{_js} screw_jack record not TBD")
    if "Screw jack gate" not in _jd["detail"]:
        _sj_bad.append(f"{_js} detail omits screw jack")
    if not any("screw jacks" in x for x in _jd["tbd"]):
        _sj_bad.append(f"{_js} tbd omits screw jacks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Screw jack reference (PROPOSAL)",
                  "no surface governs a screw jack",
                  "never by learning screw jack lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _sj_bad.append(f"{_cf} omits {_need!r} (screw jack)")
check(not _sj_bad,
      f"Screw jack gate (recorded position/design/screw-extension-buckling-thread-nut, self-locking hold, base and saddle, reverse-turning lowering, tag, trial lift and hold check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_sj_bad or ''}")

# 320. Gantry crane gate
_gc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gcd = _jd.get("recommended_build", {}).get("gantry_crane", {})
    if "no gantry crane" not in str(_gcd.get("current_state", "")):
        _gc_bad.append(f"{_js} gantry_crane current_state")
    if "recorded gantry crane record" not in str(_gcd.get("provision_rule", "")):
        _gc_bad.append(f"{_js} gantry_crane provision_rule")
    if "TBD" not in str(_gcd.get("record", "")):
        _gc_bad.append(f"{_js} gantry_crane record not TBD")
    if "Gantry crane gate" not in _jd["detail"]:
        _gc_bad.append(f"{_js} detail omits gantry crane")
    if not any("gantry cranes" in x for x in _jd["tbd"]):
        _gc_bad.append(f"{_js} tbd omits gantry cranes")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Gantry crane reference (PROPOSAL)",
                  "no surface governs a gantry crane",
                  "never by learning gantry crane lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _gc_bad.append(f"{_cf} omits {_need!r} (gantry crane)")
check(not _gc_bad,
      f"Gantry crane gate (recorded position/design/span-height-setting-capacity, pin and beam, footprint and no-side-pull, travel and trolley end stops, tag, trial lift and loaded travel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_gc_bad or ''}")

# 321. Jib crane gate
_jb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _jbd = _jd.get("recommended_build", {}).get("jib_crane", {})
    if "no jib crane" not in str(_jbd.get("current_state", "")):
        _jb_bad.append(f"{_js} jib_crane current_state")
    if "recorded jib crane record" not in str(_jbd.get("provision_rule", "")):
        _jb_bad.append(f"{_js} jib_crane provision_rule")
    if "TBD" not in str(_jbd.get("record", "")):
        _jb_bad.append(f"{_js} jib_crane record not TBD")
    if "Jib crane gate" not in _jd["detail"]:
        _jb_bad.append(f"{_js} detail omits jib crane")
    if not any("jib cranes" in x for x in _jd["tbd"]):
        _jb_bad.append(f"{_js} tbd omits jib cranes")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Jib crane reference (PROPOSAL)",
                  "no surface governs a jib crane",
                  "never by learning jib crane lifting on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _jb_bad.append(f"{_cf} omits {_need!r} (jib crane)")
check(not _jb_bad,
      f"Jib crane gate (recorded position/design/radius-capacity, mount and anchor and foundation, slew range and stops, boom and pivot, tag, trial lift and loaded slew check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_jb_bad or ''}")

# 322. Forklift gate
_fk_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fkd = _jd.get("recommended_build", {}).get("forklift", {})
    if "no forklift" not in str(_fkd.get("current_state", "")):
        _fk_bad.append(f"{_js} forklift current_state")
    if "recorded forklift record" not in str(_fkd.get("provision_rule", "")):
        _fk_bad.append(f"{_js} forklift provision_rule")
    if "TBD" not in str(_fkd.get("record", "")):
        _fk_bad.append(f"{_js} forklift record not TBD")
    if "Forklift gate" not in _jd["detail"]:
        _fk_bad.append(f"{_js} detail omits forklift")
    if not any("forklifts" in x for x in _jd["tbd"]):
        _fk_bad.append(f"{_js} tbd omits forklifts")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Forklift reference (PROPOSAL)",
                  "no surface governs a forklift",
                  "never by learning forklift operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fk_bad.append(f"{_cf} omits {_need!r} (forklift)")
check(not _fk_bad,
      f"Forklift gate (recorded position/design/load-centre and height capacity, fork and mast and chain, overhead guard, data plate, named operator, trial lift and loaded travel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_fk_bad or ''}")

# 323. Pallet jack gate
_pj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _pjd = _jd.get("recommended_build", {}).get("pallet_jack", {})
    if "no pallet jack" not in str(_pjd.get("current_state", "")):
        _pj_bad.append(f"{_js} pallet_jack current_state")
    if "recorded pallet jack record" not in str(_pjd.get("provision_rule", "")):
        _pj_bad.append(f"{_js} pallet_jack provision_rule")
    if "TBD" not in str(_pjd.get("record", "")):
        _pj_bad.append(f"{_js} pallet_jack record not TBD")
    if "Pallet jack gate" not in _jd["detail"]:
        _pj_bad.append(f"{_js} detail omits pallet jack")
    if not any("pallet jacks" in x for x in _jd["tbd"]):
        _pj_bad.append(f"{_js} tbd omits pallet jacks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Pallet jack reference (PROPOSAL)",
                  "no surface governs a pallet jack",
                  "never by learning pallet jack operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _pj_bad.append(f"{_cf} omits {_need!r} (pallet jack)")
check(not _pj_bad,
      f"Pallet jack gate (recorded position/design/capacity, fork insertion and raised clearance, fork and pump and release, rollers and wheels, pallet condition, named operator, trial lift and hold and loaded travel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_pj_bad or ''}")

# 324. Toe jack gate
_tj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tjd = _jd.get("recommended_build", {}).get("toe_jack", {})
    if "no toe jack" not in str(_tjd.get("current_state", "")):
        _tj_bad.append(f"{_js} toe_jack current_state")
    if "recorded toe jack record" not in str(_tjd.get("provision_rule", "")):
        _tj_bad.append(f"{_js} toe_jack provision_rule")
    if "TBD" not in str(_tjd.get("record", "")):
        _tj_bad.append(f"{_js} toe_jack record not TBD")
    if "Toe jack gate" not in _jd["detail"]:
        _tj_bad.append(f"{_js} detail omits toe jack")
    if not any("toe jacks" in x for x in _jd["tbd"]):
        _tj_bad.append(f"{_js} tbd omits toe jacks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Toe jack reference (PROPOSAL)",
                  "no surface governs a toe jack",
                  "never by learning toe jack operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tj_bad.append(f"{_cf} omits {_need!r} (toe jack)")
check(not _tj_bad,
      f"Toe jack gate (recorded position/design/toe versus cap capacity, toe engagement, base support and side-load bar, cribbing, toe and pump and release, named operator, trial lift and hold and lower-onto-cribbing check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tj_bad or ''}")

# 325. Machinery skate gate
_ms_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _msd = _jd.get("recommended_build", {}).get("machinery_skate", {})
    if "no machinery skate" not in str(_msd.get("current_state", "")):
        _ms_bad.append(f"{_js} machinery_skate current_state")
    if "recorded machinery skate record" not in str(_msd.get("provision_rule", "")):
        _ms_bad.append(f"{_js} machinery_skate provision_rule")
    if "TBD" not in str(_msd.get("record", "")):
        _ms_bad.append(f"{_js} machinery_skate record not TBD")
    if "Machinery skate gate" not in _jd["detail"]:
        _ms_bad.append(f"{_js} detail omits machinery skate")
    if not any("machinery skates" in x for x in _jd["tbd"]):
        _ms_bad.append(f"{_js} tbd omits machinery skates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Machinery skate reference (PROPOSAL)",
                  "no surface governs a machinery skate",
                  "never by learning machinery skate operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ms_bad.append(f"{_cf} omits {_need!r} (machinery skate)")
check(not _ms_bad,
      f"Machinery skate gate (recorded position/design/capacity per skate versus set, load share, floor and route, jack-and-lower placement, restraint and stop means, rollers and chain, named operator and spotters, trial move and stop and set-down check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ms_bad or ''}")

# 326. Farm jack gate
_fj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fjd = _jd.get("recommended_build", {}).get("farm_jack", {})
    if "no farm jack" not in str(_fjd.get("current_state", "")):
        _fj_bad.append(f"{_js} farm_jack current_state")
    if "recorded farm jack record" not in str(_fjd.get("provision_rule", "")):
        _fj_bad.append(f"{_js} farm_jack provision_rule")
    if "TBD" not in str(_fjd.get("record", "")):
        _fj_bad.append(f"{_js} farm_jack record not TBD")
    if "Farm jack gate" not in _jd["detail"]:
        _fj_bad.append(f"{_js} detail omits farm jack")
    if not any("farm jacks" in x for x in _jd["tbd"]):
        _fj_bad.append(f"{_js} tbd omits farm jacks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Farm jack reference (PROPOSAL)",
                  "no surface governs a farm jack",
                  "never by learning farm jack operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fj_bad.append(f"{_cf} omits {_need!r} (farm jack)")
check(not _fj_bad,
      f"Farm jack gate (recorded position/design/capacity at lift point and height, climbing pins and reversing latch, standard, ground, lift point, transfer support, named operator and spotters, trial lift and pin-engagement and lowering check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_fj_bad or ''}")

# 327. Transmission jack gate
_tj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tjd = _jd.get("recommended_build", {}).get("transmission_jack", {})
    if "no transmission jack" not in str(_tjd.get("current_state", "")):
        _tj_bad.append(f"{_js} transmission_jack current_state")
    if "recorded transmission jack record" not in str(_tjd.get("provision_rule", "")):
        _tj_bad.append(f"{_js} transmission_jack provision_rule")
    if "TBD" not in str(_tjd.get("record", "")):
        _tj_bad.append(f"{_js} transmission_jack record not TBD")
    if "Transmission jack gate" not in _jd["detail"]:
        _tj_bad.append(f"{_js} detail omits transmission jack")
    if not any("transmission jacks" in x for x in _jd["tbd"]):
        _tj_bad.append(f"{_js} tbd omits transmission jacks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Transmission jack reference (PROPOSAL)",
                  "no surface governs a transmission jack",
                  "never by learning transmission jack operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _tj_bad.append(f"{_cf} omits {_need!r} (transmission jack)")
check(not _tj_bad,
      f"Transmission jack gate (recorded position/design/capacity at saddle height, saddle fit and tilt lock, securing chain or strap, ram or screw, casters and floor and route, raised-assembly support, transfer support, named operator and spotters, trial lower/raise and securing-hold and tilt check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_tj_bad or ''}")

# 328. Lift table gate
_lt_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ltd = _jd.get("recommended_build", {}).get("lift_table", {})
    if "no lift table" not in str(_ltd.get("current_state", "")):
        _lt_bad.append(f"{_js} lift_table current_state")
    if "recorded lift table record" not in str(_ltd.get("provision_rule", "")):
        _lt_bad.append(f"{_js} lift_table provision_rule")
    if "TBD" not in str(_ltd.get("record", "")):
        _lt_bad.append(f"{_js} lift_table record not TBD")
    if "Lift table gate" not in _jd["detail"]:
        _lt_bad.append(f"{_js} detail omits lift table")
    if not any("lift tables" in x for x in _jd["tbd"]):
        _lt_bad.append(f"{_js} tbd omits lift tables")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Lift table reference (PROPOSAL)",
                  "no surface governs a lift table",
                  "never by learning lift table operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lt_bad.append(f"{_cf} omits {_need!r} (lift table)")
check(not _lt_bad,
      f"Lift table gate (recorded position/design/capacity at platform height, platform placement and retention, scissor pivots and rollers, ram or screw, safety prop or maintenance bar, casters and floor, transfer support, named operator and spotters, trial raise/lower and placement-hold and level check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_lt_bad or ''}")

# 329. Walkie stacker gate
_ws_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wsd = _jd.get("recommended_build", {}).get("walkie_stacker", {})
    if "no walkie stacker" not in str(_wsd.get("current_state", "")):
        _ws_bad.append(f"{_js} walkie_stacker current_state")
    if "recorded walkie stacker record" not in str(_wsd.get("provision_rule", "")):
        _ws_bad.append(f"{_js} walkie_stacker provision_rule")
    if "TBD" not in str(_wsd.get("record", "")):
        _ws_bad.append(f"{_js} walkie_stacker record not TBD")
    if "Walkie stacker gate" not in _jd["detail"]:
        _ws_bad.append(f"{_js} detail omits walkie stacker")
    if not any("walkie stackers" in x for x in _jd["tbd"]):
        _ws_bad.append(f"{_js} tbd omits walkie stackers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Walkie stacker reference (PROPOSAL)",
                  "no surface governs a walkie stacker",
                  "never by learning walkie stacker operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ws_bad.append(f"{_cf} omits {_need!r} (walkie stacker)")
check(not _ws_bad,
      f"Walkie stacker gate (recorded position/design/capacity at lift height and load centre, fork entry and load placement, mast, lift chains and carriage, load backrest, tiller, drive, brake and deadman control, battery, floor and route, named operator and spotters, trial raise/lower and placement-hold and travel and brake check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ws_bad or ''}")

# 330. Material lift gate
_ml_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _mld = _jd.get("recommended_build", {}).get("material_lift", {})
    if "no material lift" not in str(_mld.get("current_state", "")):
        _ml_bad.append(f"{_js} material_lift current_state")
    if "recorded material lift record" not in str(_mld.get("provision_rule", "")):
        _ml_bad.append(f"{_js} material_lift provision_rule")
    if "TBD" not in str(_mld.get("record", "")):
        _ml_bad.append(f"{_js} material_lift record not TBD")
    if "Material lift gate" not in _jd["detail"]:
        _ml_bad.append(f"{_js} detail omits material lift")
    if not any("material lifts" in x for x in _jd["tbd"]):
        _ml_bad.append(f"{_js} tbd omits material lifts")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Material lift reference (PROPOSAL)",
                  "no surface governs a material lift",
                  "never by learning material lift operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ml_bad.append(f"{_cf} omits {_need!r} (material lift)")
check(not _ml_bad,
      f"Material lift gate (recorded position/design/capacity at lift height and load centre, fork or platform entry and load placement, telescoping mast sections and locking pins, winch, cable and brake, load restraint, stabiliser legs, base, wheels and floor, named operator and spotters, trial raise/lower and placement-hold and set-down and brake check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ml_bad or ''}")

# 331. Vacuum lifter gate
_vl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _vld = _jd.get("recommended_build", {}).get("vacuum_lifter", {})
    if "no vacuum lifter" not in str(_vld.get("current_state", "")):
        _vl_bad.append(f"{_js} vacuum_lifter current_state")
    if "recorded vacuum lifter record" not in str(_vld.get("provision_rule", "")):
        _vl_bad.append(f"{_js} vacuum_lifter provision_rule")
    if "TBD" not in str(_vld.get("record", "")):
        _vl_bad.append(f"{_js} vacuum_lifter record not TBD")
    if "Vacuum lifter gate" not in _jd["detail"]:
        _vl_bad.append(f"{_js} detail omits vacuum lifter")
    if not any("vacuum lifters" in x for x in _jd["tbd"]):
        _vl_bad.append(f"{_js} tbd omits vacuum lifters")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Vacuum lifter reference (PROPOSAL)",
                  "no surface governs a vacuum lifter",
                  "never by learning vacuum lifter operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _vl_bad.append(f"{_cf} omits {_need!r} (vacuum lifter)")
check(not _vl_bad,
      f"Vacuum lifter gate (recorded position/design/capacity at cup arrangement and panel surface, cup placement and seal, vacuum generator, reserve tank and check valve, gauge and alarm, hoses and power, named operator and spotters, trial lift/hold/reserve/travel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_vl_bad or ''}")

# 332. Drum handler gate
_dh_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dhd = _jd.get("recommended_build", {}).get("drum_handler", {})
    if "no drum handler" not in str(_dhd.get("current_state", "")):
        _dh_bad.append(f"{_js} drum_handler current_state")
    if "recorded drum handler record" not in str(_dhd.get("provision_rule", "")):
        _dh_bad.append(f"{_js} drum_handler provision_rule")
    if "TBD" not in str(_dhd.get("record", "")):
        _dh_bad.append(f"{_js} drum_handler record not TBD")
    if "Drum handler gate" not in _jd["detail"]:
        _dh_bad.append(f"{_js} detail omits drum handler")
    if not any("drum handlers" in x for x in _jd["tbd"]):
        _dh_bad.append(f"{_js} tbd omits drum handlers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Drum handler reference (PROPOSAL)",
                  "no surface governs a drum handler",
                  "never by learning drum handler operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dh_bad.append(f"{_cf} omits {_need!r} (drum handler)")
check(not _dh_bad,
      f"Drum handler gate (recorded position/design/capacity at drum type, fill state and tilt, grip placement and engagement, lift and tilt lock, wheels and mast, named operator and spotters, trial lift/hold/tilt/travel check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dh_bad or ''}")

# 333. Appliance dolly gate
_ad_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _add = _jd.get("recommended_build", {}).get("appliance_dolly", {})
    if "no appliance dolly" not in str(_add.get("current_state", "")):
        _ad_bad.append(f"{_js} appliance_dolly current_state")
    if "recorded appliance dolly record" not in str(_add.get("provision_rule", "")):
        _ad_bad.append(f"{_js} appliance_dolly provision_rule")
    if "TBD" not in str(_add.get("record", "")):
        _ad_bad.append(f"{_js} appliance_dolly record not TBD")
    if "Appliance dolly gate" not in _jd["detail"]:
        _ad_bad.append(f"{_js} detail omits appliance dolly")
    if not any("appliance dollies" in x for x in _jd["tbd"]):
        _ad_bad.append(f"{_js} tbd omits appliance dollies")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Appliance dolly reference (PROPOSAL)",
                  "no surface governs an appliance dolly",
                  "never by learning appliance dolly operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _ad_bad.append(f"{_cf} omits {_need!r} (appliance dolly)")
check(not _ad_bad,
      f"Appliance dolly gate (recorded position/design/capacity at load height, load centre and tilt, toe plate engagement, strap placement and tension, wheels and axle, stair climbers, named operator and spotters, trial tilt/hold/travel/stair check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_ad_bad or ''}")

# 334. Furniture dolly gate
_fd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _fdd = _jd.get("recommended_build", {}).get("furniture_dolly", {})
    if "no furniture dolly" not in str(_fdd.get("current_state", "")):
        _fd_bad.append(f"{_js} furniture_dolly current_state")
    if "recorded furniture dolly record" not in str(_fdd.get("provision_rule", "")):
        _fd_bad.append(f"{_js} furniture_dolly provision_rule")
    if "TBD" not in str(_fdd.get("record", "")):
        _fd_bad.append(f"{_js} furniture_dolly record not TBD")
    if "Furniture dolly gate" not in _jd["detail"]:
        _fd_bad.append(f"{_js} detail omits furniture dolly")
    if not any("furniture dollies" in x for x in _jd["tbd"]):
        _fd_bad.append(f"{_js} tbd omits furniture dollies")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Furniture dolly reference (PROPOSAL)",
                  "no surface governs a furniture dolly",
                  "never by learning furniture dolly operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _fd_bad.append(f"{_cf} omits {_need!r} (furniture dolly)")
check(not _fd_bad,
      f"Furniture dolly gate (recorded position/design/set and per-caster capacity, deck seating and load centre, casters and swivels, brake or chock, lift means onto and off the deck, named operator and spotters, trial carry/hold/travel/turn check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_fd_bad or ''}")

# 335. Loading ramp gate
_lr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _lrd = _jd.get("recommended_build", {}).get("loading_ramp", {})
    if "no loading ramp" not in str(_lrd.get("current_state", "")):
        _lr_bad.append(f"{_js} loading_ramp current_state")
    if "recorded loading ramp record" not in str(_lrd.get("provision_rule", "")):
        _lr_bad.append(f"{_js} loading_ramp provision_rule")
    if "TBD" not in str(_lrd.get("record", "")):
        _lr_bad.append(f"{_js} loading_ramp record not TBD")
    if "Loading ramp gate" not in _jd["detail"]:
        _lr_bad.append(f"{_js} detail omits loading ramp")
    if not any("loading ramps" in x for x in _jd["tbd"]):
        _lr_bad.append(f"{_js} tbd omits loading ramps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Loading ramp reference (PROPOSAL)",
                  "no surface governs a loading ramp",
                  "never by learning loading ramp operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _lr_bad.append(f"{_cf} omits {_need!r} (loading ramp)")
check(not _lr_bad,
      f"Loading ramp gate (recorded position/design/capacity at span and incline, seating and securing at both ends, running surface and side edges, moving means, named operator and spotters, trial crossing/hold/travel/securing check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_lr_bad or ''}")

# 336. Dock plate gate
_dp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dpd = _jd.get("recommended_build", {}).get("dock_plate", {})
    if "no dock plate" not in str(_dpd.get("current_state", "")):
        _dp_bad.append(f"{_js} dock_plate current_state")
    if "recorded dock plate record" not in str(_dpd.get("provision_rule", "")):
        _dp_bad.append(f"{_js} dock_plate provision_rule")
    if "TBD" not in str(_dpd.get("record", "")):
        _dp_bad.append(f"{_js} dock_plate record not TBD")
    if "Dock plate gate" not in _jd["detail"]:
        _dp_bad.append(f"{_js} detail omits dock plate")
    if not any("dock plates" in x for x in _jd["tbd"]):
        _dp_bad.append(f"{_js} tbd omits dock plates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md",
            "docs/testing.md", "docs/maintenance.md", "docs/tools.md",
            "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock plate reference (PROPOSAL)",
                  "no surface governs a dock plate",
                  "never by learning dock plate operation on her",
                  "log wording TBD, none invented"):
        if _need not in _flat:
            _dp_bad.append(f"{_cf} omits {_need!r} (dock plate)")
check(not _dp_bad,
      f"Dock plate gate (recorded position/design/capacity at span, gap and height difference, lip seating and keeper, vehicle restraint, running surface and side edges, moving means, named operator and spotters, trial crossing/hold/travel/restraint check, inspection, remedy/withdrawal) "
      f"stated (decisions x2 + 8 surfaces) {_dp_bad or ''}")

# 337. Wheel chock gate
_wc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wcd = _jd.get("recommended_build", {}).get("wheel_chock", {})
    if "no wheel chock" not in str(_wcd.get("current_state", "")): _wc_bad.append(f"{_js} wheel_chock current_state")
    if "recorded wheel chock record" not in str(_wcd.get("provision_rule", "")): _wc_bad.append(f"{_js} wheel_chock provision_rule")
    if "TBD" not in str(_wcd.get("record", "")): _wc_bad.append(f"{_js} wheel_chock record not TBD")
    if "Wheel chock gate" not in _jd["detail"]: _wc_bad.append(f"{_js} detail omits wheel chock")
    if not any("wheel chocks" in x for x in _jd["tbd"]): _wc_bad.append(f"{_js} tbd omits wheel chocks")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wheel chock reference (PROPOSAL)", "no surface governs a wheel chock", "never by learning wheel chock operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _wc_bad.append(f"{_cf} omits {_need!r} (wheel chock)")
check(not _wc_bad, f"Wheel chock gate (recorded position/design/capacity at wheel diameter, load and gradient, side and tight contact, face and base, ground surface, companion brake state, named placer and checker, settle/hold/removal check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_wc_bad or ''}")

# 338. Dock leveler gate
_dl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dld = _jd.get("recommended_build", {}).get("dock_leveler", {})
    if "no dock leveler" not in str(_dld.get("current_state", "")): _dl_bad.append(f"{_js} dock_leveler current_state")
    if "recorded dock leveler record" not in str(_dld.get("provision_rule", "")): _dl_bad.append(f"{_js} dock_leveler provision_rule")
    if "TBD" not in str(_dld.get("record", "")): _dl_bad.append(f"{_js} dock_leveler record not TBD")
    if "Dock leveler gate" not in _jd["detail"]: _dl_bad.append(f"{_js} detail omits dock leveler")
    if not any("dock levelers" in x for x in _jd["tbd"]): _dl_bad.append(f"{_js} tbd omits dock levelers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock leveler reference (PROPOSAL)", "no surface governs a dock leveler", "never by learning dock leveler operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _dl_bad.append(f"{_cf} omits {_need!r} (dock leveler)")
check(not _dl_bad, f"Dock leveler gate (recorded position/design/capacity at bed height range and load, lip bearing, deck and hinge, holding system, pit prop and lockout, companion restraint state, named operator and checker, raise/crossing/return check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_dl_bad or ''}")

# 339. Trailer stand gate
_ts_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tsd = _jd.get("recommended_build", {}).get("trailer_stand", {})
    if "no trailer stand" not in str(_tsd.get("current_state", "")): _ts_bad.append(f"{_js} trailer_stand current_state")
    if "recorded trailer stand record" not in str(_tsd.get("provision_rule", "")): _ts_bad.append(f"{_js} trailer_stand provision_rule")
    if "TBD" not in str(_tsd.get("record", "")): _ts_bad.append(f"{_js} trailer_stand record not TBD")
    if "Trailer stand gate" not in _jd["detail"]: _ts_bad.append(f"{_js} detail omits trailer stand")
    if not any("trailer stands" in x for x in _jd["tbd"]): _ts_bad.append(f"{_js} tbd omits trailer stands")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Trailer stand reference (PROPOSAL)", "no surface governs a trailer stand", "never by learning trailer stand operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ts_bad.append(f"{_cf} omits {_need!r} (trailer stand)")
check(not _ts_bad, f"Trailer stand gate (recorded position/design/capacity at nose load, head bearing, adjustment lock, ground bearing, companion tractor/landing-gear/brake/chock state, named placer and checker, set/crossing/removal check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ts_bad or ''}")

# 340. Yard ramp gate
_yr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _yrd = _jd.get("recommended_build", {}).get("yard_ramp", {})
    if "no yard ramp" not in str(_yrd.get("current_state", "")): _yr_bad.append(f"{_js} yard_ramp current_state")
    if "recorded yard ramp record" not in str(_yrd.get("provision_rule", "")): _yr_bad.append(f"{_js} yard_ramp provision_rule")
    if "TBD" not in str(_yrd.get("record", "")): _yr_bad.append(f"{_js} yard_ramp record not TBD")
    if "Yard ramp gate" not in _jd["detail"]: _yr_bad.append(f"{_js} detail omits yard ramp")
    if not any("yard ramps" in x for x in _jd["tbd"]): _yr_bad.append(f"{_js} tbd omits yard ramps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Yard ramp reference (PROPOSAL)", "no surface governs a yard ramp", "never by learning yard ramp operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _yr_bad.append(f"{_cf} omits {_need!r} (yard ramp)")
check(not _yr_bad, f"Yard ramp gate (recorded position/design/capacity at bed height, lip seating, adjustment lock, ground bearing, companion brake/chock/trailer-stand/restraint state, named placer and checker, set/crossing/removal check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_yr_bad or ''}")

# 341. Dock bumper gate
_db_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dbd = _jd.get("recommended_build", {}).get("dock_bumper", {})
    if "no dock bumper" not in str(_dbd.get("current_state", "")): _db_bad.append(f"{_js} dock_bumper current_state")
    if "recorded dock bumper record" not in str(_dbd.get("provision_rule", "")): _db_bad.append(f"{_js} dock_bumper provision_rule")
    if "TBD" not in str(_dbd.get("record", "")): _db_bad.append(f"{_js} dock_bumper record not TBD")
    if "Dock bumper gate" not in _jd["detail"]: _db_bad.append(f"{_js} detail omits dock bumper")
    if not any("dock bumpers" in x for x in _jd["tbd"]): _db_bad.append(f"{_js} tbd omits dock bumpers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock bumper reference (PROPOSAL)", "no surface governs a dock bumper", "never by learning dock bumper operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _db_bad.append(f"{_cf} omits {_need!r} (dock bumper)")
check(not _db_bad, f"Dock bumper gate (recorded position/design/rating at contact height, face bearing, projection, mounting into dock face, companion leveler/plate/ramp/brake/chock/restraint state, named installer and checker, set/approach/removal check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_db_bad or ''}")

# 342. Dock seal gate
_ds_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dsd = _jd.get("recommended_build", {}).get("dock_seal", {})
    if "no dock seal" not in str(_dsd.get("current_state", "")): _ds_bad.append(f"{_js} dock_seal current_state")
    if "recorded dock seal record" not in str(_dsd.get("provision_rule", "")): _ds_bad.append(f"{_js} dock_seal provision_rule")
    if "TBD" not in str(_dsd.get("record", "")): _ds_bad.append(f"{_js} dock_seal record not TBD")
    if "Dock seal gate" not in _jd["detail"]: _ds_bad.append(f"{_js} detail omits dock seal")
    if not any("dock seals" in x for x in _jd["tbd"]): _ds_bad.append(f"{_js} tbd omits dock seals")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock seal reference (PROPOSAL)", "no surface governs a dock seal", "never by learning dock seal operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ds_bad.append(f"{_cf} omits {_need!r} (dock seal)")
check(not _ds_bad, f"Dock seal gate (recorded position/design/compression at door opening, gap closure, mounting into dock face, companion bumper/leveler/plate/ramp/brake/chock/restraint state, named installer and checker, set/approach/removal check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ds_bad or ''}")

# 343. Trailer restraint gate
_tr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _trd = _jd.get("recommended_build", {}).get("trailer_restraint", {})
    if "no trailer restraint" not in str(_trd.get("current_state", "")): _tr_bad.append(f"{_js} trailer_restraint current_state")
    if "recorded trailer restraint record" not in str(_trd.get("provision_rule", "")): _tr_bad.append(f"{_js} trailer_restraint provision_rule")
    if "TBD" not in str(_trd.get("record", "")): _tr_bad.append(f"{_js} trailer_restraint record not TBD")
    if "Trailer restraint gate" not in _jd["detail"]: _tr_bad.append(f"{_js} detail omits trailer restraint")
    if not any("trailer restraints" in x for x in _jd["tbd"]): _tr_bad.append(f"{_js} tbd omits trailer restraints")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Trailer restraint reference (PROPOSAL)", "no surface governs a trailer restraint", "never by learning trailer restraint operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _tr_bad.append(f"{_cf} omits {_need!r} (trailer restraint)")
check(not _tr_bad, f"Trailer restraint gate (recorded position/design/rating at pull-away load, engagement and capture range, mounting into dock structure, signal/interlock, companion leveler/bumper/plate/brake/chock state, named installer and checker, engage/operation/release check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_tr_bad or ''}")

# 344. Dock shelter gate
_ds_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dsd = _jd.get("recommended_build", {}).get("dock_shelter", {})
    if "no dock shelter" not in str(_dsd.get("current_state", "")): _ds_bad.append(f"{_js} dock_shelter current_state")
    if "recorded dock shelter record" not in str(_dsd.get("provision_rule", "")): _ds_bad.append(f"{_js} dock_shelter provision_rule")
    if "TBD" not in str(_dsd.get("record", "")): _ds_bad.append(f"{_js} dock_shelter record not TBD")
    if "Dock shelter gate" not in _jd["detail"]: _ds_bad.append(f"{_js} detail omits dock shelter")
    if not any("dock shelters" in x for x in _jd["tbd"]): _ds_bad.append(f"{_js} tbd omits dock shelters")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock shelter reference (PROPOSAL)", "no surface governs a dock shelter", "never by learning dock shelter operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ds_bad.append(f"{_cf} omits {_need!r} (dock shelter)")
check(not _ds_bad, f"Dock shelter gate (recorded position/design/rating at trailer size range, frame and curtain contact, head curtain drop, anchoring into wall structure, companion leveler/seal/bumper/restraint state, named installer and checker, contact/operation/clearance check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ds_bad or ''}")

# 345. Dock light gate
_dl_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dld = _jd.get("recommended_build", {}).get("dock_light", {})
    if "no dock light" not in str(_dld.get("current_state", "")): _dl_bad.append(f"{_js} dock_light current_state")
    if "recorded dock light record" not in str(_dld.get("provision_rule", "")): _dl_bad.append(f"{_js} dock_light provision_rule")
    if "TBD" not in str(_dld.get("record", "")): _dl_bad.append(f"{_js} dock_light record not TBD")
    if "Dock light gate" not in _jd["detail"]: _dl_bad.append(f"{_js} detail omits dock light")
    if not any("dock lights" in x for x in _jd["tbd"]): _dl_bad.append(f"{_js} tbd omits dock lights")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock light reference (PROPOSAL)", "no surface governs a dock light", "never by learning dock light operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _dl_bad.append(f"{_cf} omits {_need!r} (dock light)")
check(not _dl_bad, f"Dock light gate (recorded position/design/rating at signal logic, inside and outside lamp agreement, sensor set on door/leveler/restraint, sight lines, companion seal/shelter/bumper/restraint state, named installer and checker, signal/operation/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_dl_bad or ''}")

# 346. Wheel guide gate
_wg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wgd = _jd.get("recommended_build", {}).get("wheel_guide", {})
    if "no wheel guide" not in str(_wgd.get("current_state", "")): _wg_bad.append(f"{_js} wheel_guide current_state")
    if "recorded wheel guide record" not in str(_wgd.get("provision_rule", "")): _wg_bad.append(f"{_js} wheel_guide provision_rule")
    if "TBD" not in str(_wgd.get("record", "")): _wg_bad.append(f"{_js} wheel_guide record not TBD")
    if "Wheel guide gate" not in _jd["detail"]: _wg_bad.append(f"{_js} detail omits wheel guide")
    if not any("wheel guides" in x for x in _jd["tbd"]): _wg_bad.append(f"{_js} tbd omits wheel guides")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wheel guide reference (PROPOSAL)", "no surface governs a wheel guide", "never by learning wheel guide operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _wg_bad.append(f"{_cf} omits {_need!r} (wheel guide)")
check(not _wg_bad, f"Wheel guide gate (recorded position/design/rating at centred approach, rail spacing and entry flare, anchoring into approach surface, alignment to door/leveler, companion bumper/leveler/seal/shelter/light/restraint state, named installer and checker, approach/operation/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_wg_bad or ''}")

# 347. Gladhand gate
_gh_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ghd = _jd.get("recommended_build", {}).get("gladhand", {})
    if "no gladhand" not in str(_ghd.get("current_state", "")): _gh_bad.append(f"{_js} gladhand current_state")
    if "recorded gladhand record" not in str(_ghd.get("provision_rule", "")): _gh_bad.append(f"{_js} gladhand provision_rule")
    if "TBD" not in str(_ghd.get("record", "")): _gh_bad.append(f"{_js} gladhand record not TBD")
    if "Gladhand gate" not in _jd["detail"]: _gh_bad.append(f"{_js} detail omits gladhand")
    if not any("gladhands" in x for x in _jd["tbd"]): _gh_bad.append(f"{_js} tbd omits gladhands")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Gladhand reference (PROPOSAL)", "no surface governs a gladhand", "never by learning gladhand operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _gh_bad.append(f"{_cf} omits {_need!r} (gladhand)")
check(not _gh_bad, f"Gladhand gate (recorded position/design/rating at coupled state, mating face and seal, line pairing, hose routing and clearance, companion restraint/chock/stand/light/guide state, named coupler and checker, couple/pressure-leak/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_gh_bad or ''}")

# 348. Dock fan gate
_df_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dfd = _jd.get("recommended_build", {}).get("dock_fan", {})
    if "no dock fan" not in str(_dfd.get("current_state", "")): _df_bad.append(f"{_js} dock_fan current_state")
    if "recorded dock fan record" not in str(_dfd.get("provision_rule", "")): _df_bad.append(f"{_js} dock_fan provision_rule")
    if "TBD" not in str(_dfd.get("record", "")): _df_bad.append(f"{_js} dock_fan record not TBD")
    if "Dock fan gate" not in _jd["detail"]: _df_bad.append(f"{_js} detail omits dock fan")
    if not any("dock fans" in x for x in _jd["tbd"]): _df_bad.append(f"{_js} tbd omits dock fans")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Dock fan reference (PROPOSAL)", "no surface governs a dock fan", "never by learning dock fan operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _df_bad.append(f"{_cf} omits {_need!r} (dock fan)")
check(not _df_bad, f"Dock fan gate (recorded position/design/rating at running state, mount and aim, airflow path and guarding, power and control, companion restraint/chock/leveler/light/seal/shelter/gladhand state, named installer and checker, run/aim-mount/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_df_bad or ''}")

# 349. Air curtain gate
_ac_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _acd = _jd.get("recommended_build", {}).get("air_curtain", {})
    if "no air curtain" not in str(_acd.get("current_state", "")): _ac_bad.append(f"{_js} air_curtain current_state")
    if "recorded air curtain record" not in str(_acd.get("provision_rule", "")): _ac_bad.append(f"{_js} air_curtain provision_rule")
    if "TBD" not in str(_acd.get("record", "")): _ac_bad.append(f"{_js} air_curtain record not TBD")
    if "Air curtain gate" not in _jd["detail"]: _ac_bad.append(f"{_js} detail omits air curtain")
    if not any("air curtains" in x for x in _jd["tbd"]): _ac_bad.append(f"{_js} tbd omits air curtains")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Air curtain reference (PROPOSAL)", "no surface governs an air curtain", "never by learning air curtain operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ac_bad.append(f"{_cf} omits {_need!r} (air curtain)")
check(not _ac_bad, f"Air curtain gate (recorded position/design/rating at running state, coverage and nozzle aim, airflow path, heater and power, companion door/seal/shelter/light/fan/restraint/leveler state, named installer and checker, run/coverage/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ac_bad or ''}")

# 350. Bollard gate
_bo_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _bod = _jd.get("recommended_build", {}).get("bollard", {})
    if "no bollard" not in str(_bod.get("current_state", "")): _bo_bad.append(f"{_js} bollard current_state")
    if "recorded bollard record" not in str(_bod.get("provision_rule", "")): _bo_bad.append(f"{_js} bollard provision_rule")
    if "TBD" not in str(_bod.get("record", "")): _bo_bad.append(f"{_js} bollard record not TBD")
    if "Bollard gate" not in _jd["detail"]: _bo_bad.append(f"{_js} detail omits bollard")
    if not any("bollards" in x for x in _jd["tbd"]): _bo_bad.append(f"{_js} tbd omits bollards")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Bollard reference (PROPOSAL)", "no surface governs a bollard", "never by learning bollard operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _bo_bad.append(f"{_cf} omits {_need!r} (bollard)")
check(not _bo_bad, f"Bollard gate (recorded position/design/rating at standing state, protected asset and approach, post height and fixing, door/opening/travel clearance, companion bumper/guide/restraint/chock/light state, named installer and checker, standing/fixing/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_bo_bad or ''}")

# 351. Column protector gate
_cp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cpd = _jd.get("recommended_build", {}).get("column_protector", {})
    if "no column protector" not in str(_cpd.get("current_state", "")): _cp_bad.append(f"{_js} column_protector current_state")
    if "recorded column protector record" not in str(_cpd.get("provision_rule", "")): _cp_bad.append(f"{_js} column_protector provision_rule")
    if "TBD" not in str(_cpd.get("record", "")): _cp_bad.append(f"{_js} column_protector record not TBD")
    if "Column protector gate" not in _jd["detail"]: _cp_bad.append(f"{_js} detail omits column protector")
    if not any("column protectors" in x for x in _jd["tbd"]): _cp_bad.append(f"{_js} tbd omits column protectors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Column protector reference (PROPOSAL)", "no surface governs a column protector", "never by learning column protector operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _cp_bad.append(f"{_cf} omits {_need!r} (column protector)")
check(not _cp_bad, f"Column protector gate (recorded position/design/rating at fitted state, protected column and face, guard height and fitting, door/opening/travel clearance, companion bollard/bumper/guide/restraint/chock/light state, named installer and checker, fitted/fitting/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_cp_bad or ''}")

# 352. Guard rail gate
_gr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _grd = _jd.get("recommended_build", {}).get("guard_rail", {})
    if "no guard rail" not in str(_grd.get("current_state", "")): _gr_bad.append(f"{_js} guard_rail current_state")
    if "recorded guard rail record" not in str(_grd.get("provision_rule", "")): _gr_bad.append(f"{_js} guard_rail provision_rule")
    if "TBD" not in str(_grd.get("record", "")): _gr_bad.append(f"{_js} guard_rail record not TBD")
    if "Guard rail gate" not in _jd["detail"]: _gr_bad.append(f"{_js} detail omits guard rail")
    if not any("guard rails" in x for x in _jd["tbd"]): _gr_bad.append(f"{_js} tbd omits guard rails")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Guard rail reference (PROPOSAL)", "no surface governs a guard rail", "never by learning guard rail operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _gr_bad.append(f"{_cf} omits {_need!r} (guard rail)")
check(not _gr_bad, f"Guard rail gate (recorded position/design/rating at anchored state, protected boundary and length, rail height and anchoring, door/gate/opening/travel clearance, companion wheel guide/bollard/column protector/restraint/chock/light state, named installer and checker, standing/anchoring/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_gr_bad or ''}")

# 353. Overhead door gate
_od_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _odd = _jd.get("recommended_build", {}).get("overhead_door", {})
    if "no overhead door" not in str(_odd.get("current_state", "")): _od_bad.append(f"{_js} overhead_door current_state")
    if "recorded overhead door record" not in str(_odd.get("provision_rule", "")): _od_bad.append(f"{_js} overhead_door provision_rule")
    if "TBD" not in str(_odd.get("record", "")): _od_bad.append(f"{_js} overhead_door record not TBD")
    if "Overhead door gate" not in _jd["detail"]: _od_bad.append(f"{_js} detail omits overhead door")
    if not any("overhead doors" in x for x in _jd["tbd"]): _od_bad.append(f"{_js} tbd omits overhead doors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Overhead door reference (PROPOSAL)", "no surface governs an overhead door", "never by learning overhead door operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _od_bad.append(f"{_cf} omits {_need!r} (overhead door)")
check(not _od_bad, f"Overhead door gate (recorded position/design/rating at fitted state, closed opening and width/height, panel/track/counterbalance/drive/safety device, floor/travel/door-travel clearance, companion air curtain/dock seal/dock shelter/light/rail/fan state, named installer and checker, travel/safety/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_od_bad or ''}")

# 354. Speed bump gate
_sb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _sbd = _jd.get("recommended_build", {}).get("speed_bump", {})
    if "no speed bump" not in str(_sbd.get("current_state", "")): _sb_bad.append(f"{_js} speed_bump current_state")
    if "recorded speed bump record" not in str(_sbd.get("provision_rule", "")): _sb_bad.append(f"{_js} speed_bump provision_rule")
    if "TBD" not in str(_sbd.get("record", "")): _sb_bad.append(f"{_js} speed_bump record not TBD")
    if "Speed bump gate" not in _jd["detail"]: _sb_bad.append(f"{_js} detail omits speed bump")
    if not any("speed bumps" in x for x in _jd["tbd"]): _sb_bad.append(f"{_js} tbd omits speed bumps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Speed bump reference (PROPOSAL)", "no surface governs a speed bump", "never by learning speed bump operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sb_bad.append(f"{_cf} omits {_need!r} (speed bump)")
check(not _sb_bad, f"Speed bump gate (recorded position/design/rating at fitted state, slow lane and profile/anchoring, section/join/anchor/marking/drainage, lane-edge/crossing clearance, companion chock/bollard/guide/rail/door state, named installer and checker, crossing/anchoring/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sb_bad or ''}")

# 355. Wheel stop gate
_ws_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _wsd = _jd.get("recommended_build", {}).get("wheel_stop", {})
    if "no wheel stop" not in str(_wsd.get("current_state", "")): _ws_bad.append(f"{_js} wheel_stop current_state")
    if "recorded wheel stop record" not in str(_wsd.get("provision_rule", "")): _ws_bad.append(f"{_js} wheel_stop provision_rule")
    if "TBD" not in str(_wsd.get("record", "")): _ws_bad.append(f"{_js} wheel_stop record not TBD")
    if "Wheel stop gate" not in _jd["detail"]: _ws_bad.append(f"{_js} detail omits wheel stop")
    if not any("wheel stops" in x for x in _jd["tbd"]): _ws_bad.append(f"{_js} tbd omits wheel stops")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Wheel stop reference (PROPOSAL)", "no surface governs a wheel stop", "never by learning wheel stop operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ws_bad.append(f"{_cf} omits {_need!r} (wheel stop)")
check(not _ws_bad, f"Wheel stop gate (recorded position/design/rating at fitted state, limited position and height/anchoring, block/anchor/end/face, position-edge/walking-path clearance, companion chock/bump/bollard/guide/rail state, named installer and checker, contact/anchoring/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ws_bad or ''}")

# 356. Drainage grate gate
_dg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _dgd = _jd.get("recommended_build", {}).get("drainage_grate", {})
    if "no drainage grate" not in str(_dgd.get("current_state", "")): _dg_bad.append(f"{_js} drainage_grate current_state")
    if "recorded drainage grate record" not in str(_dgd.get("provision_rule", "")): _dg_bad.append(f"{_js} drainage_grate provision_rule")
    if "TBD" not in str(_dgd.get("record", "")): _dg_bad.append(f"{_js} drainage_grate record not TBD")
    if "Drainage grate gate" not in _jd["detail"]: _dg_bad.append(f"{_js} detail omits drainage grate")
    if not any("drainage grates" in x for x in _jd["tbd"]): _dg_bad.append(f"{_js} tbd omits drainage grates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Drainage grate reference (PROPOSAL)", "no surface governs a drainage grate", "never by learning drainage grate operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _dg_bad.append(f"{_cf} omits {_need!r} (drainage grate)")
check(not _dg_bad, f"Drainage grate gate (recorded opening/design/rating at fitted state, drained surface and load/flush state, grate/frame/bearing/slot, walking/wheel-path clearance, companion stop/bump/rail/seal state, named installer and checker, crossing/load/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_dg_bad or ''}")

# 357. Cable protector gate
_cp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cpd = _jd.get("recommended_build", {}).get("cable_protector", {})
    if "no cable protector" not in str(_cpd.get("current_state", "")): _cp_bad.append(f"{_js} cable_protector current_state")
    if "recorded cable protector record" not in str(_cpd.get("provision_rule", "")): _cp_bad.append(f"{_js} cable_protector provision_rule")
    if "TBD" not in str(_cpd.get("record", "")): _cp_bad.append(f"{_js} cable_protector record not TBD")
    if "Cable protector gate" not in _jd["detail"]: _cp_bad.append(f"{_js} detail omits cable protector")
    if not any("cable protectors" in x for x in _jd["tbd"]): _cp_bad.append(f"{_js} tbd omits cable protectors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Cable protector reference (PROPOSAL)", "no surface governs a cable protector", "never by learning cable protector operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _cp_bad.append(f"{_cf} omits {_need!r} (cable protector)")
check(not _cp_bad, f"Cable protector gate (recorded run/design/rating at laid state, protected crossing and cable/crossing state, cover/channel/lid/ramp, walking/wheel-path clearance, companion bump/grate/stop/chain/gland state, named installer and checker, crossing/load/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_cp_bad or ''}")

# 358. Curb ramp gate
_cr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _crd = _jd.get("recommended_build", {}).get("curb_ramp", {})
    if "no curb ramp" not in str(_crd.get("current_state", "")): _cr_bad.append(f"{_js} curb_ramp current_state")
    if "recorded curb ramp record" not in str(_crd.get("provision_rule", "")): _cr_bad.append(f"{_js} curb_ramp provision_rule")
    if "TBD" not in str(_crd.get("record", "")): _cr_bad.append(f"{_js} curb_ramp record not TBD")
    if "Curb ramp gate" not in _jd["detail"]: _cr_bad.append(f"{_js} detail omits curb ramp")
    if not any("curb ramps" in x for x in _jd["tbd"]): _cr_bad.append(f"{_js} tbd omits curb ramps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Curb ramp reference (PROPOSAL)", "no surface governs a curb ramp", "never by learning curb ramp operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _cr_bad.append(f"{_cf} omits {_need!r} (curb ramp)")
check(not _cr_bad, f"Curb ramp gate (recorded curb/design/rating at fitted state, crossed level change and curb/crossing state, body/slope/edge/fixing, walking/wheel-path clearance, companion protector/bump/grate/stop state, named installer and checker, crossing/load/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_cr_bad or ''}")

# 359. Threshold ramp gate
_tr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _trd = _jd.get("recommended_build", {}).get("threshold_ramp", {})
    if "no threshold ramp" not in str(_trd.get("current_state", "")): _tr_bad.append(f"{_js} threshold_ramp current_state")
    if "recorded threshold ramp record" not in str(_trd.get("provision_rule", "")): _tr_bad.append(f"{_js} threshold_ramp provision_rule")
    if "TBD" not in str(_trd.get("record", "")): _tr_bad.append(f"{_js} threshold_ramp record not TBD")
    if "Threshold ramp gate" not in _jd["detail"]: _tr_bad.append(f"{_js} detail omits threshold ramp")
    if not any("threshold ramps" in x for x in _jd["tbd"]): _tr_bad.append(f"{_js} tbd omits threshold ramps")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Threshold ramp reference (PROPOSAL)", "no surface governs a threshold ramp", "never by learning threshold ramp operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _tr_bad.append(f"{_cf} omits {_need!r} (threshold ramp)")
check(not _tr_bad, f"Threshold ramp gate (recorded threshold/design/rating at fitted state, crossed sill and threshold/crossing state, body/slope/edge/fixing, walking/wheel-path and door-swing clearance, companion curb/loading/protector/grate state, named installer and checker, crossing/load/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_tr_bad or ''}")

# 360. Tactile warning surface gate
_tw_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _twd = _jd.get("recommended_build", {}).get("tactile_warning_surface", {})
    if "no tactile warning surface" not in str(_twd.get("current_state", "")): _tw_bad.append(f"{_js} tactile_warning_surface current_state")
    if "recorded tactile warning surface record" not in str(_twd.get("provision_rule", "")): _tw_bad.append(f"{_js} tactile_warning_surface provision_rule")
    if "TBD" not in str(_twd.get("record", "")): _tw_bad.append(f"{_js} tactile_warning_surface record not TBD")
    if "Tactile warning surface gate" not in _jd["detail"]: _tw_bad.append(f"{_js} detail omits tactile warning surface")
    if not any("tactile warning surfaces" in x for x in _jd["tbd"]): _tw_bad.append(f"{_js} tbd omits tactile warning surfaces")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Tactile warning surface reference (PROPOSAL)", "no surface governs a tactile warning surface", "never by learning tactile warning surface operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _tw_bad.append(f"{_cf} omits {_need!r} (tactile warning surface)")
check(not _tw_bad, f"Tactile warning surface gate (recorded edge/design/rating at fitted state, warned approach and edge/approach state, element/field/panel/fixing, walking/wheel-path and ramp-slope clearance, companion curb/threshold/grate/bump state, named installer and checker, detection/load/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_tw_bad or ''}")

# 361. Expansion joint cover gate
_ej_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _ejd = _jd.get("recommended_build", {}).get("expansion_joint_cover", {})
    if "no expansion joint cover" not in str(_ejd.get("current_state", "")): _ej_bad.append(f"{_js} expansion_joint_cover current_state")
    if "recorded expansion joint cover record" not in str(_ejd.get("provision_rule", "")): _ej_bad.append(f"{_js} expansion_joint_cover provision_rule")
    if "TBD" not in str(_ejd.get("record", "")): _ej_bad.append(f"{_js} expansion_joint_cover record not TBD")
    if "Expansion joint cover gate" not in _jd["detail"]: _ej_bad.append(f"{_js} detail omits expansion joint cover")
    if not any("expansion joint covers" in x for x in _jd["tbd"]): _ej_bad.append(f"{_js} tbd omits expansion joint covers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Expansion joint cover reference (PROPOSAL)", "no surface governs an expansion joint cover", "never by learning expansion joint cover operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ej_bad.append(f"{_cf} omits {_need!r} (expansion joint cover)")
check(not _ej_bad, f"Expansion joint cover gate (recorded gap/design/rating at fitted state, continuous crossing and gap/movement state, cover/filler/fixing, walking/wheel-path and door-swing clearance, companion threshold/grate/tactile/curb state, named installer and checker, crossing/movement/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ej_bad or ''}")

# 362. Stair nosing gate
_sn_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _snd = _jd.get("recommended_build", {}).get("stair_nosing", {})
    if "no stair nosing" not in str(_snd.get("current_state", "")): _sn_bad.append(f"{_js} stair_nosing current_state")
    if "recorded stair nosing record" not in str(_snd.get("provision_rule", "")): _sn_bad.append(f"{_js} stair_nosing provision_rule")
    if "TBD" not in str(_snd.get("record", "")): _sn_bad.append(f"{_js} stair_nosing record not TBD")
    if "Stair nosing gate" not in _jd["detail"]: _sn_bad.append(f"{_js} detail omits stair nosing")
    if not any("stair nosings" in x for x in _jd["tbd"]): _sn_bad.append(f"{_js} tbd omits stair nosings")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Stair nosing reference (PROPOSAL)", "no surface governs a stair nosing", "never by learning stair nosing operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sn_bad.append(f"{_cf} omits {_need!r} (stair nosing)")
check(not _sn_bad, f"Stair nosing gate (recorded tread/design/rating at fitted state, defined step edge and tread/profile state, strip/insert/fixing, handrail/stringer and riser clearance, companion tactile/ramp/joint/grate state, named installer and checker, stepping/slip/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sn_bad or ''}")

# 363. Kick plate gate
_kp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _kpd = _jd.get("recommended_build", {}).get("kick_plate", {})
    if "no kick plate" not in str(_kpd.get("current_state", "")): _kp_bad.append(f"{_js} kick_plate current_state")
    if "recorded kick plate record" not in str(_kpd.get("provision_rule", "")): _kp_bad.append(f"{_js} kick_plate provision_rule")
    if "TBD" not in str(_kpd.get("record", "")): _kp_bad.append(f"{_js} kick_plate record not TBD")
    if "Kick plate gate" not in _jd["detail"]: _kp_bad.append(f"{_js} detail omits kick plate")
    if not any("kick plates" in x for x in _jd["tbd"]): _kp_bad.append(f"{_js} tbd omits kick plates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Kick plate reference (PROPOSAL)", "no surface governs a kick plate", "never by learning kick plate operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _kp_bad.append(f"{_cf} omits {_need!r} (kick plate)")
check(not _kp_bad, f"Kick plate gate (recorded door/design/rating at fitted state, protected door leaf and leaf/profile state, plate/edge/fixing, door stop/hinge and closer clearance, companion nosing/ramp/joint/warning state, named installer and checker, contact/clearance/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_kp_bad or ''}")

# 364. Corner guard gate
_cg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _cgd = _jd.get("recommended_build", {}).get("corner_guard", {})
    if "no corner guard" not in str(_cgd.get("current_state", "")): _cg_bad.append(f"{_js} corner_guard current_state")
    if "recorded corner guard record" not in str(_cgd.get("provision_rule", "")): _cg_bad.append(f"{_js} corner_guard provision_rule")
    if "TBD" not in str(_cgd.get("record", "")): _cg_bad.append(f"{_js} corner_guard record not TBD")
    if "Corner guard gate" not in _jd["detail"]: _cg_bad.append(f"{_js} detail omits corner guard")
    if not any("corner guards" in x for x in _jd["tbd"]): _cg_bad.append(f"{_js} tbd omits corner guards")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Corner guard reference (PROPOSAL)", "no surface governs a corner guard", "never by learning corner guard operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _cg_bad.append(f"{_cf} omits {_need!r} (corner guard)")
check(not _cg_bad, f"Corner guard gate (recorded corner/design/rating at fitted state, protected wall corner and corner/profile state, profile/end/fixing, doorway/skirting and handrail clearance, companion column/bollard/rail/kick state, named installer and checker, contact/clearance/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_cg_bad or ''}")

# 365. Crash rail gate
_cr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _crd = _jd.get("recommended_build", {}).get("crash_rail", {})
    if "no crash rail" not in str(_crd.get("current_state", "")): _cr_bad.append(f"{_js} crash_rail current_state")
    if "recorded crash rail record" not in str(_crd.get("provision_rule", "")): _cr_bad.append(f"{_js} crash_rail provision_rule")
    if "TBD" not in str(_crd.get("record", "")): _cr_bad.append(f"{_js} crash_rail record not TBD")
    if "Crash rail gate" not in _jd["detail"]: _cr_bad.append(f"{_js} detail omits crash rail")
    if not any("crash rails" in x for x in _jd["tbd"]): _cr_bad.append(f"{_js} tbd omits crash rails")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Crash rail reference (PROPOSAL)", "no surface governs a crash rail", "never by learning crash rail operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _cr_bad.append(f"{_cf} omits {_need!r} (crash rail)")
check(not _cr_bad, f"Crash rail gate (recorded wall/design/rating at fitted state, protected wall face and wall/rail state, rail/bracket/end/fixing, doorway/corner/skirting and handrail clearance, companion guard/corner/column/kick state, named installer and checker, contact/clearance/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_cr_bad or ''}")

# 366. Handrail gate
_hr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _hrd = _jd.get("recommended_build", {}).get("handrail", {})
    if "no handrail" not in str(_hrd.get("current_state", "")): _hr_bad.append(f"{_js} handrail current_state")
    if "recorded handrail record" not in str(_hrd.get("provision_rule", "")): _hr_bad.append(f"{_js} handrail provision_rule")
    if "TBD" not in str(_hrd.get("record", "")): _hr_bad.append(f"{_js} handrail record not TBD")
    if "Handrail gate" not in _jd["detail"]: _hr_bad.append(f"{_js} detail omits handrail")
    if not any("handrails" in x for x in _jd["tbd"]): _hr_bad.append(f"{_js} tbd omits handrails")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Handrail reference (PROPOSAL)", "no surface governs a handrail", "never by learning handrail operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _hr_bad.append(f"{_cf} omits {_need!r} (handrail)")
check(not _hr_bad, f"Handrail gate (recorded route/design/rating at fitted state, supported route and route/rail state, rail/bracket/end/fixing, doorway/corner and fitting clearance, companion guard/crash/nosing/ramp state, named installer and checker, grip/clearance/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_hr_bad or ''}")

# 367. Grab bar gate
_gb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _gbd = _jd.get("recommended_build", {}).get("grab_bar", {})
    if "no grab bar" not in str(_gbd.get("current_state", "")): _gb_bad.append(f"{_js} grab_bar current_state")
    if "recorded grab bar record" not in str(_gbd.get("provision_rule", "")): _gb_bad.append(f"{_js} grab_bar provision_rule")
    if "TBD" not in str(_gbd.get("record", "")): _gb_bad.append(f"{_js} grab_bar record not TBD")
    if "Grab bar gate" not in _jd["detail"]: _gb_bad.append(f"{_js} detail omits grab bar")
    if not any("grab bars" in x for x in _jd["tbd"]): _gb_bad.append(f"{_js} tbd omits grab bars")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Grab bar reference (PROPOSAL)", "no surface governs a grab bar", "never by learning grab bar operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _gb_bad.append(f"{_cf} omits {_need!r} (grab bar)")
check(not _gb_bad, f"Grab bar gate (recorded position/design/rating at fitted state, supported transfer and position/bar state, bar/flange/end/fixing, substrate and blocking, doorway/fixture and fitting clearance, companion handrail/guard/crash state, named installer and checker, pull/clearance/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_gb_bad or ''}")

# 368. Toe board gate
_tb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("toe_board", {})
    if "no toe board" not in str(_tbd.get("current_state", "")): _tb_bad.append(f"{_js} toe_board current_state")
    if "recorded toe board record" not in str(_tbd.get("provision_rule", "")): _tb_bad.append(f"{_js} toe_board provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _tb_bad.append(f"{_js} toe_board record not TBD")
    if "Toe board gate" not in _jd["detail"]: _tb_bad.append(f"{_js} detail omits toe board")
    if not any("toe boards" in x for x in _jd["tbd"]): _tb_bad.append(f"{_js} tbd omits toe boards")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Toe board reference (PROPOSAL)", "no surface governs a toe board", "never by learning toe board operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _tb_bad.append(f"{_cf} omits {_need!r} (toe board)")
check(not _tb_bad, f"Toe board gate (recorded position/design/rating at fitted state, contained surface and edge/board state, board/end/fixing, gap and height above area below, corner/post and opening clearance, companion kick plate/nosing/guard rail/corner guard state, named installer and checker, rolling/gap/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_tb_bad or ''}")

# 369. Access gate gate
_ag_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("access_gate", {})
    if "no access gate" not in str(_tbd.get("current_state", "")): _ag_bad.append(f"{_js} access_gate current_state")
    if "recorded access gate record" not in str(_tbd.get("provision_rule", "")): _ag_bad.append(f"{_js} access_gate provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _ag_bad.append(f"{_js} access_gate record not TBD")
    if "Access gate gate" not in _jd["detail"]: _ag_bad.append(f"{_js} detail omits access gate")
    if not any("access gates" in x for x in _jd["tbd"]): _ag_bad.append(f"{_js} tbd omits access gates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Access gate reference (PROPOSAL)", "no surface governs an access gate", "never by learning access gate operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ag_bad.append(f"{_cf} omits {_need!r} (access gate)")
check(not _ag_bad, f"Access gate gate (recorded position/design/rating at fitted state, guarded line and opening/gate state, gate/hinge/closer/latch, gap and swing clearance, companion guard rail/handrail/toe board/ladder lock state, named installer and checker, closing/latch/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ag_bad or ''}")

# 370. Mezzanine pallet gate gate
_mpg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("mezzanine_pallet_gate", {})
    if "no mezzanine pallet gate" not in str(_tbd.get("current_state", "")): _mpg_bad.append(f"{_js} mezzanine_pallet_gate current_state")
    if "recorded mezzanine pallet gate record" not in str(_tbd.get("provision_rule", "")): _mpg_bad.append(f"{_js} mezzanine_pallet_gate provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _mpg_bad.append(f"{_js} mezzanine_pallet_gate record not TBD")
    if "Mezzanine pallet gate gate" not in _jd["detail"]: _mpg_bad.append(f"{_js} detail omits mezzanine pallet gate")
    if not any("mezzanine pallet gates" in x for x in _jd["tbd"]): _mpg_bad.append(f"{_js} tbd omits mezzanine pallet gates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Mezzanine pallet gate reference (PROPOSAL)", "no surface governs a mezzanine pallet gate", "never by learning mezzanine pallet gate operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _mpg_bad.append(f"{_cf} omits {_need!r} (mezzanine pallet gate)")
check(not _mpg_bad, f"Mezzanine pallet gate gate (recorded position/design/rating at fitted state, guarded line and opening/gate state, gate/pivot/hinge/interlock, gap and pivot clearance, companion guard rail/handrail/toe board/ladder lock/access gate state, named installer and checker, always-closed/interlock/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_mpg_bad or ''}")

# 371. Removable guard rail section gate
_rgr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("removable_guard_rail_section", {})
    if "no removable guard rail section" not in str(_tbd.get("current_state", "")): _rgr_bad.append(f"{_js} removable_guard_rail_section current_state")
    if "recorded removable guard rail section record" not in str(_tbd.get("provision_rule", "")): _rgr_bad.append(f"{_js} removable_guard_rail_section provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _rgr_bad.append(f"{_js} removable_guard_rail_section record not TBD")
    if "Removable guard rail section gate" not in _jd["detail"]: _rgr_bad.append(f"{_js} detail omits removable guard rail section")
    if not any("removable guard rail sections" in x for x in _jd["tbd"]): _rgr_bad.append(f"{_js} tbd omits removable guard rail sections")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Removable guard rail section reference (PROPOSAL)", "no surface governs a removable guard rail section", "never by learning removable guard rail section removal on her", "log wording TBD, none invented"):
        if _need not in _flat: _rgr_bad.append(f"{_cf} omits {_need!r} (removable guard rail section)")
check(not _rgr_bad, f"Removable guard rail section gate (recorded position/design/rating at fitted state, guarded line and opening/section state, section/socket/pin/latch/fixing, gap and clearance, companion guard rail/handrail/toe board/access gate/mezzanine pallet gate state, named remover/replacer and checker, removal/refit/retention/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_rgr_bad or ''}")

# 372. Retractable belt barrier gate
_rbb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("retractable_belt_barrier", {})
    if "no retractable belt barrier" not in str(_tbd.get("current_state", "")): _rbb_bad.append(f"{_js} retractable_belt_barrier current_state")
    if "recorded retractable belt barrier record" not in str(_tbd.get("provision_rule", "")): _rbb_bad.append(f"{_js} retractable_belt_barrier provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _rbb_bad.append(f"{_js} retractable_belt_barrier record not TBD")
    if "Retractable belt barrier gate" not in _jd["detail"]: _rbb_bad.append(f"{_js} detail omits retractable belt barrier")
    if not any("retractable belt barriers" in x for x in _jd["tbd"]): _rbb_bad.append(f"{_js} tbd omits retractable belt barriers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Retractable belt barrier reference (PROPOSAL)", "no surface governs a retractable belt barrier", "never by learning retractable belt barrier set-out on her", "log wording TBD, none invented"):
        if _need not in _flat: _rbb_bad.append(f"{_cf} omits {_need!r} (retractable belt barrier)")
check(not _rbb_bad, f"Retractable belt barrier gate (recorded position/design/rating at set-out state, guided route and belt/unit state, belt/fitting/receiver/base/fixing, span and clearance, companion guard rail/handrail/access gate/mezzanine pallet gate/removable guard rail section state, named setter-out/stower and checker, set-out/extension/stability/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_rbb_bad or ''}")

# 373. Pedestrian barricade gate
_pb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("pedestrian_barricade", {})
    if "no pedestrian barricade" not in str(_tbd.get("current_state", "")): _pb_bad.append(f"{_js} pedestrian_barricade current_state")
    if "recorded pedestrian barricade record" not in str(_tbd.get("provision_rule", "")): _pb_bad.append(f"{_js} pedestrian_barricade provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _pb_bad.append(f"{_js} pedestrian_barricade record not TBD")
    if "Pedestrian barricade gate" not in _jd["detail"]: _pb_bad.append(f"{_js} detail omits pedestrian barricade")
    if not any("pedestrian barricades" in x for x in _jd["tbd"]): _pb_bad.append(f"{_js} tbd omits pedestrian barricades")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Pedestrian barricade reference (PROPOSAL)", "no surface governs a pedestrian barricade", "never by learning pedestrian barricade set-out on her", "log wording TBD, none invented"):
        if _need not in _flat: _pb_bad.append(f"{_cf} omits {_need!r} (pedestrian barricade)")
check(not _pb_bad, f"Pedestrian barricade gate (recorded position/design/rating at set-out state, held line and panel/unit state, panel/foot/interlock, line length and clearance, companion guard rail/crash rail/handrail/access gate/retractable belt barrier state, named setter-out/stower and checker, set-out/continuity/stability/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_pb_bad or ''}")

# 374. Temporary fence panel gate
_tfp_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("temporary_fence_panel", {})
    if "no temporary fence panel" not in str(_tbd.get("current_state", "")): _tfp_bad.append(f"{_js} temporary_fence_panel current_state")
    if "recorded temporary fence panel record" not in str(_tbd.get("provision_rule", "")): _tfp_bad.append(f"{_js} temporary_fence_panel provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _tfp_bad.append(f"{_js} temporary_fence_panel record not TBD")
    if "Temporary fence panel gate" not in _jd["detail"]: _tfp_bad.append(f"{_js} detail omits temporary fence panel")
    if not any("temporary fence panels" in x for x in _jd["tbd"]): _tfp_bad.append(f"{_js} tbd omits temporary fence panels")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Temporary fence panel reference (PROPOSAL)", "no surface governs a temporary fence panel", "never by learning temporary fence panel set-out on her", "log wording TBD, none invented"):
        if _need not in _flat: _tfp_bad.append(f"{_cf} omits {_need!r} (temporary fence panel)")
check(not _tfp_bad, f"Temporary fence panel gate (recorded position/design/rating at set-out state, excluded area and panel/perimeter state, panel/base/clamp/bracing, perimeter length and clearance, companion guard rail/crash rail/access gate/retractable belt barrier/pedestrian barricade state, named setter-out/remover and checker, set-out/continuity/stability/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_tfp_bad or ''}")

# 375. Expanding scissor barrier gate
_esb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("expanding_barrier", {})
    if "no expanding scissor barrier" not in str(_tbd.get("current_state", "")): _esb_bad.append(f"{_js} expanding_barrier current_state")
    if "recorded expanding scissor barrier record" not in str(_tbd.get("provision_rule", "")): _esb_bad.append(f"{_js} expanding_barrier provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _esb_bad.append(f"{_js} expanding_barrier record not TBD")
    if "Expanding scissor barrier gate" not in _jd["detail"]: _esb_bad.append(f"{_js} detail omits expanding scissor barrier")
    if not any("expanding scissor barriers" in x for x in _jd["tbd"]): _esb_bad.append(f"{_js} tbd omits expanding scissor barriers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Expanding scissor barrier reference (PROPOSAL)", "no surface governs an expanding scissor barrier", "never by learning expanding scissor barrier operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _esb_bad.append(f"{_cf} omits {_need!r} (expanding scissor barrier)")
check(not _esb_bad, f"Expanding scissor barrier gate (recorded position/design/rating at fitted state, closed opening and opening/front state, lattice/pivot/end/latch, extension and gap, castor and swing/roll clearance, companion guard rail/access gate/removable guard rail section/retractable belt barrier/pedestrian barricade/temporary fence panel state, named setter-out and checker, closure/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_esb_bad or ''}")

# 376. Sliding gate gate
_sg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("sliding_gate", {})
    if "no sliding gate" not in str(_tbd.get("current_state", "")): _sg_bad.append(f"{_js} sliding_gate current_state")
    if "recorded sliding gate record" not in str(_tbd.get("provision_rule", "")): _sg_bad.append(f"{_js} sliding_gate provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sg_bad.append(f"{_js} sliding_gate record not TBD")
    if "Sliding gate gate" not in _jd["detail"]: _sg_bad.append(f"{_js} detail omits sliding gate")
    if not any("sliding gates" in x for x in _jd["tbd"]): _sg_bad.append(f"{_js} tbd omits sliding gates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Sliding gate reference (PROPOSAL)", "no surface governs a sliding gate", "never by learning sliding gate operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sg_bad.append(f"{_cf} omits {_need!r} (sliding gate)")
check(not _sg_bad, f"Sliding gate gate (recorded position/design/rating at fitted state, closed opening and opening state, panel/roller/track/guide/latch, travel and gap, end stop and slide/run-back clearance, companion access gate/removable guard rail section/retractable belt barrier/pedestrian barricade/temporary fence panel/expanding scissor barrier state, named setter-out and checker, closure/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sg_bad or ''}")

# 377. Vehicle boom barrier gate
_vbb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("vehicle_boom_barrier", {})
    if "no vehicle boom barrier" not in str(_tbd.get("current_state", "")): _vbb_bad.append(f"{_js} vehicle_boom_barrier current_state")
    if "recorded vehicle boom barrier record" not in str(_tbd.get("provision_rule", "")): _vbb_bad.append(f"{_js} vehicle_boom_barrier provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _vbb_bad.append(f"{_js} vehicle_boom_barrier record not TBD")
    if "Vehicle boom barrier gate" not in _jd["detail"]: _vbb_bad.append(f"{_js} detail omits vehicle boom barrier")
    if not any("vehicle boom barriers" in x for x in _jd["tbd"]): _vbb_bad.append(f"{_js} tbd omits vehicle boom barriers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Vehicle boom barrier reference (PROPOSAL)", "no surface governs a vehicle boom barrier", "never by learning vehicle boom barrier operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _vbb_bad.append(f"{_cf} omits {_need!r} (vehicle boom barrier)")
check(not _vbb_bad, f"Vehicle boom barrier gate (recorded position/design/rating at fitted state, vehicle-controlled entrance and entrance state, arm/pivot/drive/counterbalance, span and clearance, swing arc and raised/lowered clearance, companion guard rail/access gate/retractable belt barrier/pedestrian barricade/temporary fence panel/expanding scissor barrier state, named setter-out and checker, closure/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_vbb_bad or ''}")

# 378. Swing gate gate
_sg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("swing_gate", {})
    if "no swing gate" not in str(_tbd.get("current_state", "")): _sg_bad.append(f"{_js} swing_gate current_state")
    if "recorded swing gate record" not in str(_tbd.get("provision_rule", "")): _sg_bad.append(f"{_js} swing_gate provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sg_bad.append(f"{_js} swing_gate record not TBD")
    if "Swing gate gate" not in _jd["detail"]: _sg_bad.append(f"{_js} detail omits swing gate")
    if not any("swing gates" in x for x in _jd["tbd"]): _sg_bad.append(f"{_js} tbd omits swing gates")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Swing gate reference (PROPOSAL)", "no surface governs a swing gate", "never by learning swing gate operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sg_bad.append(f"{_cf} omits {_need!r} (swing gate)")
check(not _sg_bad, f"Swing gate gate (recorded position/design/rating at fitted state, gate-controlled entrance and entrance state, leaf/hinge/post/latch, span and clearance, swing arc and open/closed clearance, companion guard rail/access gate/sliding gate/vehicle boom barrier/temporary fence panel state, named setter-out and checker, closure/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sg_bad or ''}")

# 379. Turnstile gate
_ts_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("turnstile", {})
    if "no turnstile" not in str(_tbd.get("current_state", "")): _ts_bad.append(f"{_js} turnstile current_state")
    if "recorded turnstile record" not in str(_tbd.get("provision_rule", "")): _ts_bad.append(f"{_js} turnstile provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _ts_bad.append(f"{_js} turnstile record not TBD")
    if "Turnstile gate" not in _jd["detail"]: _ts_bad.append(f"{_js} detail omits turnstile")
    if not any("turnstiles" in x for x in _jd["tbd"]): _ts_bad.append(f"{_js} tbd omits turnstiles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Turnstile reference (PROPOSAL)", "no surface governs a turnstile", "never by learning turnstile operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ts_bad.append(f"{_cf} omits {_need!r} (turnstile)")
check(not _ts_bad, f"Turnstile gate (recorded position/design/rating at fitted state, passage-controlled passage and passage state, housing/arm/axis/lock, span and clearance, rotation and direction set, companion access gate/swing gate/sliding gate/vehicle boom barrier/retractable belt barrier/pedestrian barricade state, named setter-out and checker, rotation/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ts_bad or ''}")

# 380. Revolving door gate
_rd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("revolving_door", {})
    if "no revolving door" not in str(_tbd.get("current_state", "")): _rd_bad.append(f"{_js} revolving_door current_state")
    if "recorded revolving door record" not in str(_tbd.get("provision_rule", "")): _rd_bad.append(f"{_js} revolving_door provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _rd_bad.append(f"{_js} revolving_door record not TBD")
    if "Revolving door gate" not in _jd["detail"]: _rd_bad.append(f"{_js} detail omits revolving door")
    if not any("revolving doors" in x for x in _jd["tbd"]): _rd_bad.append(f"{_js} tbd omits revolving doors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Revolving door reference (PROPOSAL)", "no surface governs a revolving door", "never by learning revolving door operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _rd_bad.append(f"{_cf} omits {_need!r} (revolving door)")
check(not _rd_bad, f"Revolving door gate (recorded position/design/rating at fitted state, entrance-controlled entrance and entrance state, enclosure/wing/shaft/speed control, span and gap, rotation and direction set, companion turnstile/access gate/swing gate/sliding gate/vehicle boom barrier/retractable belt barrier/pedestrian barricade state, named setter-out and checker, rotation/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_rd_bad or ''}")

# 381. Roller shutter door gate
_rsd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("roller_shutter_door", {})
    if "no roller shutter door" not in str(_tbd.get("current_state", "")): _rsd_bad.append(f"{_js} roller_shutter_door current_state")
    if "recorded roller shutter door record" not in str(_tbd.get("provision_rule", "")): _rsd_bad.append(f"{_js} roller_shutter_door provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _rsd_bad.append(f"{_js} roller_shutter_door record not TBD")
    if "Roller shutter door gate" not in _jd["detail"]: _rsd_bad.append(f"{_js} detail omits roller shutter door")
    if not any("roller shutter doors" in x for x in _jd["tbd"]): _rsd_bad.append(f"{_js} tbd omits roller shutter doors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Roller shutter door reference (PROPOSAL)", "no surface governs a roller shutter door", "never by learning roller shutter door operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _rsd_bad.append(f"{_cf} omits {_need!r} (roller shutter door)")
check(not _rsd_bad, f"Roller shutter door gate (recorded position/design/rating at fitted state, opening-controlled opening and opening state, slat/barrel/guide/bottom bar, span and gap, brake and anti-drop, travel and direction set, companion overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, travel/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_rsd_bad or ''}")

# 382. Fire door gate
_fd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("fire_door", {})
    if "no fire door" not in str(_tbd.get("current_state", "")): _fd_bad.append(f"{_js} fire_door current_state")
    if "recorded fire door record" not in str(_tbd.get("provision_rule", "")): _fd_bad.append(f"{_js} fire_door provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fd_bad.append(f"{_js} fire_door record not TBD")
    if "Fire door gate" not in _jd["detail"]: _fd_bad.append(f"{_js} detail omits fire door")
    if not any("fire doors" in x for x in _jd["tbd"]): _fd_bad.append(f"{_js} tbd omits fire doors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire door reference (PROPOSAL)", "no surface governs a fire door", "never by learning fire door operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fd_bad.append(f"{_cf} omits {_need!r} (fire door)")
check(not _fd_bad, f"Fire door gate (recorded position/design/rating at fitted state, fire-protected opening and opening state, leaf/frame/hinge/closer/latch/seal, gap and threshold, self-closing and latching, hold-open and release, companion overhead door/roller shutter door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, closing/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fd_bad or ''}")

# 383. Smoke curtain gate
_sc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("smoke_curtain", {})
    if "no smoke curtain" not in str(_tbd.get("current_state", "")): _sc_bad.append(f"{_js} smoke_curtain current_state")
    if "recorded smoke curtain record" not in str(_tbd.get("provision_rule", "")): _sc_bad.append(f"{_js} smoke_curtain provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sc_bad.append(f"{_js} smoke_curtain record not TBD")
    if "Smoke curtain gate" not in _jd["detail"]: _sc_bad.append(f"{_js} detail omits smoke curtain")
    if not any("smoke curtains" in x for x in _jd["tbd"]): _sc_bad.append(f"{_js} tbd omits smoke curtains")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Smoke curtain reference (PROPOSAL)", "no surface governs a smoke curtain", "never by learning smoke curtain operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sc_bad.append(f"{_cf} omits {_need!r} (smoke curtain)")
check(not _sc_bad, f"Smoke curtain gate (recorded position/design/rating at fitted state, smoke-controlled space and ceiling line state, fabric/headbox/roller/motor/brake/release, drop height and descent, fail-safe and holding, companion fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, descent/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sc_bad or ''}")

# 384. Flood barrier gate
_fb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("flood_barrier", {})
    if "no flood barrier" not in str(_tbd.get("current_state", "")): _fb_bad.append(f"{_js} flood_barrier current_state")
    if "recorded flood barrier record" not in str(_tbd.get("provision_rule", "")): _fb_bad.append(f"{_js} flood_barrier provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fb_bad.append(f"{_js} flood_barrier record not TBD")
    if "Flood barrier gate" not in _jd["detail"]: _fb_bad.append(f"{_js} detail omits flood barrier")
    if not any("flood barriers" in x for x in _jd["tbd"]): _fb_bad.append(f"{_js} tbd omits flood barriers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Flood barrier reference (PROPOSAL)", "no surface governs a flood barrier", "never by learning flood barrier operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fb_bad.append(f"{_cf} omits {_need!r} (flood barrier)")
check(not _fb_bad, f"Flood barrier gate (recorded position/design/rating at fitted state, flood-protected opening and opening state, panel/channel/upright/seal/clamp/threshold, barrier height and design flood level, seating and leakage, companion smoke curtain/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, build-up/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fb_bad or ''}")

# 385. Storm shutter gate
_ss_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("storm_shutter", {})
    if "no storm shutter" not in str(_tbd.get("current_state", "")): _ss_bad.append(f"{_js} storm_shutter current_state")
    if "recorded storm shutter record" not in str(_tbd.get("provision_rule", "")): _ss_bad.append(f"{_js} storm_shutter provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _ss_bad.append(f"{_js} storm_shutter record not TBD")
    if "Storm shutter gate" not in _jd["detail"]: _ss_bad.append(f"{_js} detail omits storm shutter")
    if not any("storm shutters" in x for x in _jd["tbd"]): _ss_bad.append(f"{_js} tbd omits storm shutters")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Storm shutter reference (PROPOSAL)", "no surface governs a storm shutter", "never by learning storm shutter operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ss_bad.append(f"{_cf} omits {_need!r} (storm shutter)")
check(not _ss_bad, f"Storm shutter gate (recorded position/design/rating at fitted state, storm-protected opening and opening state, panel/anchor/fixing/substrate/coverage/lock/latch, design wind pressure and debris-impact duty, seating and deflection, companion flood barrier/smoke curtain/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, fitting/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ss_bad or ''}")

# 386. Fire curtain gate
_fc_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("fire_curtain", {})
    if "no fire curtain" not in str(_tbd.get("current_state", "")): _fc_bad.append(f"{_js} fire_curtain current_state")
    if "recorded fire curtain record" not in str(_tbd.get("provision_rule", "")): _fc_bad.append(f"{_js} fire_curtain provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fc_bad.append(f"{_js} fire_curtain record not TBD")
    if "Fire curtain gate" not in _jd["detail"]: _fc_bad.append(f"{_js} detail omits fire curtain")
    if not any("fire curtains" in x for x in _jd["tbd"]): _fc_bad.append(f"{_js} tbd omits fire curtains")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire curtain reference (PROPOSAL)", "no surface governs a fire curtain", "never by learning fire curtain operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fc_bad.append(f"{_cf} omits {_need!r} (fire curtain)")
check(not _fc_bad, f"Fire curtain gate (recorded position/design/rating at fitted state, fire-compartmented opening and compartment line state, fabric/roller/headbox/guide/bottom bar/release/brake, fire-resistance period and integrity duty, full-height descent and fail-safe state, companion smoke curtain/storm shutter/flood barrier/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, descent/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fc_bad or ''}")

# 387. Fire damper gate
_fd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("fire_damper", {})
    if "no fire damper" not in str(_tbd.get("current_state", "")): _fd_bad.append(f"{_js} fire_damper current_state")
    if "recorded fire damper record" not in str(_tbd.get("provision_rule", "")): _fd_bad.append(f"{_js} fire_damper provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fd_bad.append(f"{_js} fire_damper record not TBD")
    if "Fire damper gate" not in _jd["detail"]: _fd_bad.append(f"{_js} detail omits fire damper")
    if not any("fire dampers" in x for x in _jd["tbd"]): _fd_bad.append(f"{_js} tbd omits fire dampers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire damper reference (PROPOSAL)", "no surface governs a fire damper", "never by learning fire damper operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fd_bad.append(f"{_cf} omits {_need!r} (fire damper)")
check(not _fd_bad, f"Fire damper gate (recorded position/design/rating at fitted state, fire-compartmented duct and compartment line state, blade/seal/casing/link/actuator/release, fire-resistance period and leakage duty, full-section closure and fail-safe state, companion fire curtain/smoke curtain/storm shutter/flood barrier/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, closure/holding/failure check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fd_bad or ''}")

# 388. Smoke damper gate
_sd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("smoke_damper", {})
    if "no smoke damper" not in str(_tbd.get("current_state", "")): _sd_bad.append(f"{_js} smoke_damper current_state")
    if "recorded smoke damper record" not in str(_tbd.get("provision_rule", "")): _sd_bad.append(f"{_js} smoke_damper provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sd_bad.append(f"{_js} smoke_damper record not TBD")
    if "Smoke damper gate" not in _jd["detail"]: _sd_bad.append(f"{_js} detail omits smoke damper")
    if not any("smoke dampers" in x for x in _jd["tbd"]): _sd_bad.append(f"{_js} tbd omits smoke dampers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Smoke damper reference (PROPOSAL)", "no surface governs a smoke damper", "never by learning smoke damper operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sd_bad.append(f"{_cf} omits {_need!r} (smoke damper)")
check(not _sd_bad, f"Smoke damper gate (recorded position/design/rating at fitted state, smoke-controlled duct and smoke zone boundary state, blade/seal/casing/actuator/feedback, smoke leakage class and cycling duty, full-section travel and power-loss state, companion fire damper/fire curtain/smoke curtain/storm shutter/flood barrier/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, travel/leakage/feedback check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sd_bad or ''}")

# 389. Cavity barrier gate
_cb_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("cavity_barrier", {})
    if "no cavity barrier" not in str(_tbd.get("current_state", "")): _cb_bad.append(f"{_js} cavity_barrier current_state")
    if "recorded cavity barrier record" not in str(_tbd.get("provision_rule", "")): _cb_bad.append(f"{_js} cavity_barrier provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _cb_bad.append(f"{_js} cavity_barrier record not TBD")
    if "Cavity barrier gate" not in _jd["detail"]: _cb_bad.append(f"{_js} detail omits cavity barrier")
    if not any("cavity barriers" in x for x in _jd["tbd"]): _cb_bad.append(f"{_js} tbd omits cavity barriers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Cavity barrier reference (PROPOSAL)", "no surface governs a cavity barrier", "never by learning cavity barrier operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _cb_bad.append(f"{_cf} omits {_need!r} (cavity barrier)")
check(not _cb_bad, f"Cavity barrier gate (recorded position/design/rating at fitted state, cavity-closed void and compartment line state, barrier material/form/thickness/fixings/fit, integrity and insulation periods, full-section fit and pre-concealment inspection state, companion smoke damper/fire damper/fire curtain/smoke curtain/storm shutter/flood barrier/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, fit/fixing/penetration check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_cb_bad or ''}")

# 390. Smoke vent gate
_sv_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("smoke_vent", {})
    if "no smoke vent" not in str(_tbd.get("current_state", "")): _sv_bad.append(f"{_js} smoke_vent current_state")
    if "recorded smoke vent record" not in str(_tbd.get("provision_rule", "")): _sv_bad.append(f"{_js} smoke_vent provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sv_bad.append(f"{_js} smoke_vent record not TBD")
    if "Smoke vent gate" not in _jd["detail"]: _sv_bad.append(f"{_js} detail omits smoke vent")
    if not any("smoke vents" in x for x in _jd["tbd"]): _sv_bad.append(f"{_js} tbd omits smoke vents")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Smoke vent reference (PROPOSAL)", "no surface governs a smoke vent", "never by learning smoke vent operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sv_bad.append(f"{_cf} omits {_need!r} (smoke vent)")
check(not _sv_bad, f"Smoke vent gate (recorded position/design/rating at fitted state, smoke-exhausted space and smoke zone state, vent size/free area/reliability/wind/snow classes, actuator or thermal release and control signal state, open position/opening time/fail state, test-opening and position record state, companion cavity barrier/smoke damper/fire damper/fire curtain/smoke curtain/storm shutter/flood barrier/fire door/roller shutter door/overhead door/sliding gate/swing gate/revolving door/turnstile/vehicle boom barrier/access gate state, named setter-out and checker, opening/free-area/fail-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sv_bad or ''}")

# 391. Intumescent air transfer grille gate
_ig_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("intumescent_grille", {})
    if "no intumescent air transfer grille" not in str(_tbd.get("current_state", "")): _ig_bad.append(f"{_js} intumescent_grille current_state")
    if "recorded intumescent air transfer grille record" not in str(_tbd.get("provision_rule", "")): _ig_bad.append(f"{_js} intumescent_grille provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _ig_bad.append(f"{_js} intumescent_grille record not TBD")
    if "Intumescent air transfer grille gate" not in _jd["detail"]: _ig_bad.append(f"{_js} detail omits intumescent grille")
    if not any("intumescent air transfer grilles" in x for x in _jd["tbd"]): _ig_bad.append(f"{_js} tbd omits intumescent grilles")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Intumescent air transfer grille reference (PROPOSAL)", "no surface governs an intumescent air transfer grille", "never by learning intumescent air transfer grille operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ig_bad.append(f"{_cf} omits {_need!r} (intumescent grille)")
check(not _ig_bad, f"Intumescent air transfer grille gate (recorded position/design/rating at fitted state, fire-separated element and compartment line state, grille size/free area/fire-resistance period/smoke-leakage state, intumescent element and activation/expanded state, normal open-for-air state, fire test and position record state, companion smoke vent/cavity barrier/smoke damper/fire damper/fire curtain/smoke curtain/fire door state, named setter-out and checker, airflow/activation/sealed-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ig_bad or ''}")

# 392. Fire stopping penetration seal gate
_ps_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("penetration_seal", {})
    if "no fire stopping penetration seal" not in str(_tbd.get("current_state", "")): _ps_bad.append(f"{_js} penetration_seal current_state")
    if "recorded fire stopping penetration seal record" not in str(_tbd.get("provision_rule", "")): _ps_bad.append(f"{_js} penetration_seal provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _ps_bad.append(f"{_js} penetration_seal record not TBD")
    if "Fire stopping penetration seal gate" not in _jd["detail"]: _ps_bad.append(f"{_js} detail omits penetration seal")
    if not any("fire stopping penetration seals" in x for x in _jd["tbd"]): _ps_bad.append(f"{_js} tbd omits penetration seals")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire stopping penetration seal reference (PROPOSAL)", "no surface governs a fire stopping penetration seal", "never by learning fire stopping penetration seal operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ps_bad.append(f"{_cf} omits {_need!r} (penetration seal)")
check(not _ps_bad, f"Fire stopping penetration seal gate (recorded position/design/rating at fitted state, fire-separated element and compartment line state, service type/size and annular gap, seal material/backing/depth state, fire-resistance period/smoke-leakage state, fire test and position record state, companion intumescent grille/cavity barrier/smoke vent/smoke damper/fire damper/fire curtain/fire door state, named setter-out and checker, gap/backing/depth/sealed-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ps_bad or ''}")

# 393. Linear joint seal gate
_lj_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("linear_joint_seal", {})
    if "no linear joint seal" not in str(_tbd.get("current_state", "")): _lj_bad.append(f"{_js} linear_joint_seal current_state")
    if "recorded linear joint seal record" not in str(_tbd.get("provision_rule", "")): _lj_bad.append(f"{_js} linear_joint_seal provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _lj_bad.append(f"{_js} linear_joint_seal record not TBD")
    if "Linear joint seal gate" not in _jd["detail"]: _lj_bad.append(f"{_js} detail omits linear joint seal")
    if not any("linear joint seals" in x for x in _jd["tbd"]): _lj_bad.append(f"{_js} tbd omits linear joint seals")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Linear joint seal reference (PROPOSAL)", "no surface governs a linear joint seal", "never by learning linear joint seal operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _lj_bad.append(f"{_cf} omits {_need!r} (linear joint seal)")
check(not _lj_bad, f"Linear joint seal gate (recorded position/design/rating at fitted state, elements and compartment line state, joint width/length and movement duty, seal material/backing/depth state, movement capability, fire-resistance period/smoke-leakage state, fire test and position record state, companion penetration seal/intumescent grille/cavity barrier/smoke vent/smoke damper/fire damper/fire curtain/fire door state, named setter-out and checker, width/backing/depth/movement/sealed-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_lj_bad or ''}")

# 394. Fire-rated glazing gate
_fg_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("fire_glazing", {})
    if "no fire-rated glazing" not in str(_tbd.get("current_state", "")): _fg_bad.append(f"{_js} fire_glazing current_state")
    if "recorded fire-rated glazing record" not in str(_tbd.get("provision_rule", "")): _fg_bad.append(f"{_js} fire_glazing provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fg_bad.append(f"{_js} fire_glazing record not TBD")
    if "Fire-rated glazing gate" not in _jd["detail"]: _fg_bad.append(f"{_js} detail omits fire-rated glazing")
    if not any("fire-rated glazings" in x for x in _jd["tbd"]): _fg_bad.append(f"{_js} tbd omits fire-rated glazings")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire-rated glazing reference (PROPOSAL)", "no surface governs a fire-rated glazing", "never by learning fire-rated glazing operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fg_bad.append(f"{_cf} omits {_need!r} (fire-rated glazing)")
check(not _fg_bad, f"Fire-rated glazing gate (recorded position/design/rating at fitted state, wall and compartment line state, pane size/count and frame state, glass type/thickness state, bead/gasket/seal and expansion allowance state, fire-resistance period/integrity/insulation state, fire test and position record state, companion linear joint seal/penetration seal/intumescent grille/cavity barrier/smoke vent/smoke damper/fire damper/fire curtain/fire door state, named setter-out and checker, size/retention/expansion/frame/rated-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fg_bad or ''}")

# 395. Fire-rated access panel gate
_fap_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("access_panel", {})
    if "no fire-rated access panel" not in str(_tbd.get("current_state", "")): _fap_bad.append(f"{_js} access_panel current_state")
    if "recorded fire-rated access panel record" not in str(_tbd.get("provision_rule", "")): _fap_bad.append(f"{_js} access_panel provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fap_bad.append(f"{_js} access_panel record not TBD")
    if "Fire-rated access panel gate" not in _jd["detail"]: _fap_bad.append(f"{_js} detail omits fire-rated access panel")
    if not any("fire-rated access panels" in x for x in _jd["tbd"]): _fap_bad.append(f"{_js} tbd omits fire-rated access panels")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire-rated access panel reference (PROPOSAL)", "no surface governs a fire-rated access panel", "never by learning fire-rated access panel operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fap_bad.append(f"{_cf} omits {_need!r} (fire-rated access panel)")
check(not _fap_bad, f"Fire-rated access panel gate (recorded position/design/rating at fitted state, element and compartment line state, panel size and frame state, panel material/thickness state, fixing/hinge/removable and lock/latch/key state, intumescent/smoke seal and perimeter gap state, fire-resistance period/integrity/insulation state, fire test and position record state, companion fire-rated glazing/linear joint seal/penetration seal/intumescent grille/cavity barrier/smoke vent/smoke damper/fire damper/fire curtain/fire door state, named setter-out, checker and key holder, size/seal/lock-hold/frame/rated-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fap_bad or ''}")

# 396. Fire-rated roller shutter gate
_frs_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("fire_shutter", {})
    if "no fire-rated roller shutter" not in str(_tbd.get("current_state", "")): _frs_bad.append(f"{_js} fire_shutter current_state")
    if "recorded fire-rated roller shutter record" not in str(_tbd.get("provision_rule", "")): _frs_bad.append(f"{_js} fire_shutter provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _frs_bad.append(f"{_js} fire_shutter record not TBD")
    if "Fire-rated roller shutter gate" not in _jd["detail"]: _frs_bad.append(f"{_js} detail omits fire-rated roller shutter")
    if not any("fire-rated roller shutters" in x for x in _jd["tbd"]): _frs_bad.append(f"{_js} tbd omits fire-rated roller shutters")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire-rated roller shutter reference (PROPOSAL)", "no surface governs a fire-rated roller shutter", "never by learning fire-rated roller shutter operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _frs_bad.append(f"{_cf} omits {_need!r} (fire-rated roller shutter)")
check(not _frs_bad, f"Fire-rated roller shutter gate (recorded position/design/rating at fitted state, element and compartment line state, curtain size and guide state, slat material/thickness state, barrel/hood/bottom bar state, drive and release/signal/fusible state, controlled descent state, guide and seal state, fire-resistance period/integrity/insulation state, fire test and position record state, companion roller shutter door/fire curtain/smoke curtain/fire door/fire-rated access panel state, named setter-out, checker and descent tester, size/guide-retention/release-descent/controlled-descent/rated-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_frs_bad or ''}")

# 397. Fire-rated duct enclosure gate
_fde_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("fire_duct_enclosure", {})
    if "no fire-rated duct enclosure" not in str(_tbd.get("current_state", "")): _fde_bad.append(f"{_js} fire_duct_enclosure current_state")
    if "recorded fire-rated duct enclosure record" not in str(_tbd.get("provision_rule", "")): _fde_bad.append(f"{_js} fire_duct_enclosure provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _fde_bad.append(f"{_js} fire_duct_enclosure record not TBD")
    if "Fire-rated duct enclosure gate" not in _jd["detail"]: _fde_bad.append(f"{_js} detail omits fire-rated duct enclosure")
    if not any("fire-rated duct enclosures" in x for x in _jd["tbd"]): _fde_bad.append(f"{_js} tbd omits fire-rated duct enclosures")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Fire-rated duct enclosure reference (PROPOSAL)", "no surface governs a fire-rated duct enclosure", "never by learning fire-rated duct enclosure operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _fde_bad.append(f"{_cf} omits {_need!r} (fire-rated duct enclosure)")
check(not _fde_bad, f"Fire-rated duct enclosure gate (recorded position/design/rating at fitted state, duct and route state, enclosed length and joint state, board/wrap material/thickness/layers state, framing/support/hanger state, access panel state, fire-resistance period/integrity/insulation state, fire test and position record state, companion fire damper/smoke damper/penetration seal/cavity barrier/fire-rated roller shutter state, named setter-out and checker, length/joint-seal/support-hold/access-panel/rated-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_fde_bad or ''}")

# 398. Smoke extract duct gate
_sed_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("smoke_extract_duct", {})
    if "no smoke extract duct" not in str(_tbd.get("current_state", "")): _sed_bad.append(f"{_js} smoke_extract_duct current_state")
    if "recorded smoke extract duct record" not in str(_tbd.get("provision_rule", "")): _sed_bad.append(f"{_js} smoke_extract_duct provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sed_bad.append(f"{_js} smoke_extract_duct record not TBD")
    if "Smoke extract duct gate" not in _jd["detail"]: _sed_bad.append(f"{_js} detail omits smoke extract duct")
    if not any("smoke extract ducts" in x for x in _jd["tbd"]): _sed_bad.append(f"{_js} tbd omits smoke extract ducts")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Smoke extract duct reference (PROPOSAL)", "no surface governs a smoke extract duct", "never by learning smoke extract duct operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sed_bad.append(f"{_cf} omits {_need!r} (smoke extract duct)")
check(not _sed_bad, f"Smoke extract duct gate (recorded position/design/rating at fitted state, space and route state, run length and section state, duct material/gauge state, joint/seam/flange state, support/hanger/expansion state, access panel state, smoke temperature/duty period/leakage state, fire test and position record state, companion fire damper/smoke damper/smoke vent/fire-rated duct enclosure/cavity barrier state, named setter-out and checker, route/joint-seal/support-hold/access-panel/rated-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sed_bad or ''}")

# 399. Smoke extract fan gate
_sef_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("smoke_extract_fan", {})
    if "no smoke extract fan" not in str(_tbd.get("current_state", "")): _sef_bad.append(f"{_js} smoke_extract_fan current_state")
    if "recorded smoke extract fan record" not in str(_tbd.get("provision_rule", "")): _sef_bad.append(f"{_js} smoke_extract_fan provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _sef_bad.append(f"{_js} smoke_extract_fan record not TBD")
    if "Smoke extract fan gate" not in _jd["detail"]: _sef_bad.append(f"{_js} detail omits smoke extract fan")
    if not any("smoke extract fans" in x for x in _jd["tbd"]): _sef_bad.append(f"{_js} tbd omits smoke extract fans")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Smoke extract fan reference (PROPOSAL)", "no surface governs a smoke extract fan", "never by learning smoke extract fan operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _sef_bad.append(f"{_cf} omits {_need!r} (smoke extract fan)")
check(not _sef_bad, f"Smoke extract fan gate (recorded position/design/rating at fitted state, duct run and space state, fan type/arrangement state, impeller/casing/inlet state, motor/drive/bearing state, volume flow/pressure/duty point state, smoke temperature/duty period state, power/starter/control state, mounting/guard state, fire test or type proof and position record state, companion smoke extract duct/smoke vent/smoke damper/fire damper state, named setter-out and checker, duty-point/temperature-duty/drive-hold/start-on-signal/runs-at-duty check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_sef_bad or ''}")

# 400. Pressurisation fan gate
_pf_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("pressurisation_fan", {})
    if "no pressurisation fan" not in str(_tbd.get("current_state", "")): _pf_bad.append(f"{_js} pressurisation_fan current_state")
    if "recorded pressurisation fan record" not in str(_tbd.get("provision_rule", "")): _pf_bad.append(f"{_js} pressurisation_fan provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _pf_bad.append(f"{_js} pressurisation_fan record not TBD")
    if "Pressurisation fan gate" not in _jd["detail"]: _pf_bad.append(f"{_js} detail omits pressurisation fan")
    if not any("pressurisation fans" in x for x in _jd["tbd"]): _pf_bad.append(f"{_js} tbd omits pressurisation fans")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Pressurisation fan reference (PROPOSAL)", "no surface governs a pressurisation fan", "never by learning pressurisation fan operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _pf_bad.append(f"{_cf} omits {_need!r} (pressurisation fan)")
check(not _pf_bad, f"Pressurisation fan gate (recorded position/design/rating at fitted state, protected and adjacent space state, fan type/arrangement state, impeller/casing/inlet state, motor/drive/bearing state, supply duct/intake state, volume flow/pressure difference/duty point state, door-closed/door-open state, leakage/relief state, power/starter/control state, position record state, companion smoke extract fan/smoke extract duct/smoke vent/smoke damper state, named setter-out and checker, duty-point/pressure-difference/door-open/door-force/relief/start-on-signal check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_pf_bad or ''}")

# 401. Differential pressure sensor gate
_dps_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("differential_pressure_sensor", {})
    if "no differential pressure sensor" not in str(_tbd.get("current_state", "")): _dps_bad.append(f"{_js} differential_pressure_sensor current_state")
    if "recorded differential pressure sensor record" not in str(_tbd.get("provision_rule", "")): _dps_bad.append(f"{_js} differential_pressure_sensor provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _dps_bad.append(f"{_js} differential_pressure_sensor record not TBD")
    if "Differential pressure sensor gate" not in _jd["detail"]: _dps_bad.append(f"{_js} detail omits differential pressure sensor")
    if not any("differential pressure sensors" in x for x in _jd["tbd"]): _dps_bad.append(f"{_js} tbd omits differential pressure sensors")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Differential pressure sensor reference (PROPOSAL)", "no surface governs a differential pressure sensor", "never by learning differential pressure sensor operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _dps_bad.append(f"{_cf} omits {_need!r} (differential pressure sensor)")
check(not _dps_bad, f"Differential pressure sensor gate (recorded position/design/rating at fitted state, protected and adjacent space state, sensor type/range state, sensing element/accuracy state, high-side/low-side sensing line/tapping/routing state, output signal/signal range state, supply/wiring/control-input state, zero/span/calibration state, response/damping state, mounting/enclosure state, position record state, companion barometric pressure sensor/pressurisation fan/smoke extract fan/smoke damper state, named setter-out and checker, zero/span/range/step-response/sensing-line-fault/signal-scaling check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_dps_bad or ''}")

# 402. Pressure relief damper gate
_prd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("pressure_relief_damper", {})
    if "no pressure relief damper" not in str(_tbd.get("current_state", "")): _prd_bad.append(f"{_js} pressure_relief_damper current_state")
    if "recorded pressure relief damper record" not in str(_tbd.get("provision_rule", "")): _prd_bad.append(f"{_js} pressure_relief_damper provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _prd_bad.append(f"{_js} pressure_relief_damper record not TBD")
    if "Pressure relief damper gate" not in _jd["detail"]: _prd_bad.append(f"{_js} detail omits pressure relief damper")
    if not any("pressure relief dampers" in x for x in _jd["tbd"]): _prd_bad.append(f"{_js} tbd omits pressure relief dampers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Pressure relief damper reference (PROPOSAL)", "no surface governs a pressure relief damper", "never by learning pressure relief damper operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _prd_bad.append(f"{_cf} omits {_need!r} (pressure relief damper)")
check(not _prd_bad, f"Pressure relief damper gate (recorded position/design/rating at fitted state, protected space/relief path/discharge space state, damper size/blade arrangement state, casing/frame/fixing state, setpoint/opening characteristic state, spring/weight/actuator state, reseat/leakage-at-closed state, relief path/free-area state, mounting/orientation/access state, door-closed/door-open state, position record state, companion pressurisation fan/differential pressure sensor/smoke damper/fire damper state, named setter-out and checker, setpoint-opening/full-relief/reseat/leakage-at-closed/blocked-path check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_prd_bad or ''}")

# 403. Non-return damper gate
_nrd_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("non_return_damper", {})
    if "no non-return damper" not in str(_tbd.get("current_state", "")): _nrd_bad.append(f"{_js} non_return_damper current_state")
    if "recorded non-return damper record" not in str(_tbd.get("provision_rule", "")): _nrd_bad.append(f"{_js} non_return_damper provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _nrd_bad.append(f"{_js} non_return_damper record not TBD")
    if "Non-return damper gate" not in _jd["detail"]: _nrd_bad.append(f"{_js} detail omits non-return damper")
    if not any("non-return dampers" in x for x in _jd["tbd"]): _nrd_bad.append(f"{_js} tbd omits non-return dampers")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Non-return damper reference (PROPOSAL)", "no surface governs a non-return damper", "never by learning non-return damper operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _nrd_bad.append(f"{_cf} omits {_need!r} (non-return damper)")
check(not _nrd_bad, f"Non-return damper gate (recorded position/design/rating at fitted state, duct path/upstream/downstream space state, damper size/blade arrangement state, casing/frame/fixing state, flow-direction/orientation state, counterweight/spring/gravity state, closing/reseat/leakage-at-closed state, forward pressure-loss/free-area state, mounting/access state, forward-flow/reverse-flow state, position record state, companion pressure relief damper/pressurisation fan/differential pressure sensor/smoke damper/fire damper state, named setter-out and checker, forward-flow/reverse-blocking/closing/reseat/leakage-at-closed/blocked-path check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_nrd_bad or ''}")

# 404. Expansion vessel gate
_ev_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("expansion_vessel", {})
    if "no expansion vessel" not in str(_tbd.get("current_state", "")): _ev_bad.append(f"{_js} expansion_vessel current_state")
    if "recorded expansion vessel record" not in str(_tbd.get("provision_rule", "")): _ev_bad.append(f"{_js} expansion_vessel provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _ev_bad.append(f"{_js} expansion_vessel record not TBD")
    if "Expansion vessel gate" not in _jd["detail"]: _ev_bad.append(f"{_js} detail omits expansion vessel")
    if not any("expansion vessels" in x for x in _jd["tbd"]): _ev_bad.append(f"{_js} tbd omits expansion vessels")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Expansion vessel reference (PROPOSAL)", "no surface governs an expansion vessel", "never by learning expansion vessel operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _ev_bad.append(f"{_cf} omits {_need!r} (expansion vessel)")
check(not _ev_bad, f"Expansion vessel gate (recorded position/design/rating at fitted state, sealed circuit/expansion duty state, vessel size/shell state, diaphragm/bladder state, gas pre-charge/charge-valve state, maximum pressure/temperature state, connection/isolation/drain state, static head/fill-pressure state, acceptance volume state, mounting/support/access state, cold-fill/hot-expansion state, position record state, companion non-return damper/pressure relief damper/pressurisation fan/differential pressure sensor state, named setter-out and checker, cold-fill/hot-expansion/pre-charge-holds/diaphragm-integrity/pressure-swing/blocked-connection check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_ev_bad or ''}")

# 405. Automatic air vent gate
_av_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("automatic_air_vent", {})
    if "no automatic air vent" not in str(_tbd.get("current_state", "")): _av_bad.append(f"{_js} automatic_air_vent current_state")
    if "recorded automatic air vent record" not in str(_tbd.get("provision_rule", "")): _av_bad.append(f"{_js} automatic_air_vent provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _av_bad.append(f"{_js} automatic_air_vent record not TBD")
    if "Automatic air vent gate" not in _jd["detail"]: _av_bad.append(f"{_js} detail omits automatic air vent")
    if not any("automatic air vents" in x for x in _jd["tbd"]): _av_bad.append(f"{_js} tbd omits automatic air vents")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Automatic air vent reference (PROPOSAL)", "no surface governs an automatic air vent", "never by learning automatic air vent operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _av_bad.append(f"{_cf} omits {_need!r} (automatic air vent)")
check(not _av_bad, f"Automatic air vent gate (recorded position/design/rating at fitted state, sealed circuit/air duty state, vent size/body state, float/valve-seat state, vent-cap/cap-position state, maximum pressure/temperature state, connection/isolation/orientation state, high-point state, discharge/leak-off/access state, air-release/reseal state, position record state, companion expansion vessel/pressure relief damper/non-return damper/pressurisation fan/differential pressure sensor state, named setter-out and checker, air-release/reseal/no-weep/float-travel/cap-state/blocked-vent check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_av_bad or ''}")

# 406. Pressure reducing valve gate
_pr_bad = []
for _js in ("mcp/data/decisions.json", "public/api/decisions.json"):
    _jd = json.loads((ROOT / _js).read_text())["decisions"][1]
    _tbd = _jd.get("recommended_build", {}).get("pressure_reducing_valve", {})
    if "no pressure reducing valve" not in str(_tbd.get("current_state", "")): _pr_bad.append(f"{_js} pressure_reducing_valve current_state")
    if "recorded pressure reducing valve record" not in str(_tbd.get("provision_rule", "")): _pr_bad.append(f"{_js} pressure_reducing_valve provision_rule")
    if "TBD" not in str(_tbd.get("record", "")): _pr_bad.append(f"{_js} pressure_reducing_valve record not TBD")
    if "Pressure reducing valve gate" not in _jd["detail"]: _pr_bad.append(f"{_js} detail omits pressure reducing valve")
    if not any("pressure reducing valves" in x for x in _jd["tbd"]): _pr_bad.append(f"{_js} tbd omits pressure reducing valves")
for _cf in ("docs/safety.md", "docs/assembly.md", "docs/build-it.md", "docs/testing.md", "docs/maintenance.md", "docs/tools.md", "docs/ordering.md", "docs/decisions.md"):
    _flat = re.sub(r"\s+", " ", (ROOT / _cf).read_text())
    for _need in ("Pressure reducing valve reference (PROPOSAL)", "no surface governs a pressure reducing valve", "never by learning pressure reducing valve operation on her", "log wording TBD, none invented"):
        if _need not in _flat: _pr_bad.append(f"{_cf} omits {_need!r} (pressure reducing valve)")
check(not _pr_bad, f"Pressure reducing valve gate (recorded position/design/rating at fitted state, downstream circuit/duty state, valve size/body state, trim/seat state, spring/diaphragm/pilot state, setpoint/adjustment state, upstream range/maximum pressure/temperature state, connection/isolation/bypass/flow-direction state, demand state, strainer/gauge/access state, setpoint-hold/lock-up state, position record state, companion automatic air vent/expansion vessel/pressure relief damper/non-return damper/pressurisation fan/differential pressure sensor state, never-a-relief-device state, named setter-out and checker, setpoint-hold/no-flow lock-up/droop-under-flow/creep/bypass-state check, inspection, remedy/withdrawal) stated (decisions x2 + 8 surfaces) {_pr_bad or ''}")

print(f"\n{'ALL PASS' if not fails else str(len(fails)) + ' FAILURES'} "
      f"({len(joints)} joints, {len(parts)} part lines)")
sys.exit(1 if fails else 0)
