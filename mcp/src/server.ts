#!/usr/bin/env node
// Copyright 2026 Super Intelligence Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// SI-01 stdio MCP server: read-only tools over the public data feeds
// (parts, joints, build decisions, gait). Never returns prices.

import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js'
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js'
import { readFileSync, existsSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { z } from 'zod'
import { bridgeInfo, sendCommand, startBridgeServer } from './bridge.js'

const HERE = dirname(fileURLToPath(import.meta.url))
// Works from mcp/dist (built) or when run from the repo root.
const DATA_DIRS = [resolve(HERE, '..', 'data'), resolve(HERE, '..', '..', 'data'), resolve(process.cwd(), 'mcp', 'data')]

type Json = Record<string, unknown>

/** Drop any price-like field defensively, whatever the data files contain. */
const PRICE_KEY = /price|cost|usd|\$|amount/i
function stripPrices(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(stripPrices)
  if (v && typeof v === 'object') {
    const out: Json = {}
    for (const [k, val] of Object.entries(v as Json)) if (!PRICE_KEY.test(k)) out[k] = stripPrices(val)
    return out
  }
  return v
}

function load(name: string): Json {
  for (const d of DATA_DIRS) {
    const p = join(d, name)
    if (existsSync(p)) return stripPrices(JSON.parse(readFileSync(p, 'utf8'))) as Json
  }
  throw new Error(`data file not found: ${name}`)
}

const text = (data: unknown) => ({ content: [{ type: 'text' as const, text: JSON.stringify(data, null, 2) }] })
const fail = (msg: string) => ({ isError: true, content: [{ type: 'text' as const, text: msg }] })

// Absolute forward cap: 1.6 m/s in run mode, 0.4 m/s walking. The drive page enforces the
// active mode cap; the MCP clamps to the absolute cap and the reply state shows the
// speed the page actually accepted, so a client can see the mode cap in effect.
const RUN_MAX_VX = 1.6
const WALK_MAX_VX = 0.4

const server = new McpServer({ name: 'si01-data', version: '0.2.0' })

server.registerTool(
  'get_parts',
  {
    title: 'Get SI-01 parts',
    description: 'Recommended build parts for Super Intelligence Beauty (SI-01), with subsystem, supplier, supplier URL, material, quantity and status. Optional filters by subsystem and status (case-insensitive substring). No prices.',
    inputSchema: {
      subsystem: z.string().optional().describe('Filter: substring of the subsystem, e.g. "hip", "knee", "battery"'),
      status: z.string().optional().describe('Filter: substring of the status, e.g. "sourced"'),
    },
  },
  async ({ subsystem, status }) => {
    try {
      const data = load('parts.json')
      const all = (data.parts as Json[]) ?? []
      const has = (v: unknown, q?: string) => !q || String(v ?? '').toLowerCase().includes(q.toLowerCase())
      const parts = all.filter((p) => has(p.subsystem, subsystem) || has(p.part, subsystem)).filter((p) => has(p.status, status))
      return text({ ...data, count: parts.length, total: all.length, filters: { subsystem: subsystem ?? null, status: status ?? null }, parts })
    } catch (e) {
      return fail((e as Error).message)
    }
  },
)

const simple = (tool: string, file: string, title: string, description: string) =>
  server.registerTool(tool, { title, description, inputSchema: {} }, async () => {
    try { return text(load(file)) } catch (e) { return fail((e as Error).message) }
  })

simple('get_joints', 'joints.json', 'Get SI-01 joints', 'Joint groups, degrees of freedom, axes, limits and units for SI-01 (32 DOF).')
simple('get_decisions', 'decisions.json', 'Get SI-01 build decisions', 'Open build decisions for SI-01 and what the design sheet does or does not specify.')
simple('get_gait', 'gait.json', 'Get SI-01 gait specs', 'Gait parameters used by the SI-01 drive simulation: cadence, step length, stance/swing timing, foot lift, pelvis motion, velocity limits and kick keyframes.')

type Reply = { ok: boolean; error?: string; note?: string; result?: unknown; state?: Record<string, unknown> }
const simResult = (r: Reply, extra: Record<string, unknown> = {}) =>
  r.ok
    ? text({ ok: true, ...extra, ...(r.note ? { note: r.note } : {}), state: r.state })
    : { isError: true, content: [{ type: 'text' as const, text: JSON.stringify({ ok: false, error: r.error, bridge: bridgeInfo() }, null, 2) }] }

const simTool = (name: string, description: string, cmd: string) =>
  server.registerTool(name, { title: name, description, inputSchema: {} }, async () => {
    const r = await sendCommand(cmd)
    return name === 'sim_status' ? simResult(r, { bridge: bridgeInfo() }) : simResult(r)
  })

simTool('sim_status', 'Live state of the drive simulation (mode, action, running/paused, velocity, position) and whether a drive page is connected to the bridge.', 'status')
simTool('sim_start', 'Start/play the simulation: walk with the current speed and turn settings. Needs the drive page open with ?bridge=1.', 'start')
simTool('sim_pause', 'Pause the simulation: velocity goes to 0, speed/turn settings are kept. Needs the drive page open with ?bridge=1.', 'pause')
simTool('sim_stop', 'Stop the simulation: zeroes velocity and clears queued actions. Needs the drive page open with ?bridge=1.', 'stop')
simTool('sim_reset', 'Reset the robot to the standing pose at the start position and reset the ball. Needs the drive page open with ?bridge=1.', 'reset')

server.registerTool(
  'sim_set_velocity',
  {
    title: 'sim_set_velocity',
    description: 'Drive the simulated robot: vx forward 0 to 1.6 m/s (1.6 only in run mode — see sim_set_run — otherwise the page caps it to the 0.4 m/s walk cap), vyaw turn -0.8 to 0.8 rad/s (+ = left). Values are clamped to the gait limits; the reply state shows the speed the page actually accepted. The page stops 2 s after the last motion command (dead-man), so call it again to keep moving, or pass duration_ms to stop after that time. Needs the drive page open with ?bridge=1.',
    inputSchema: {
      vx: z.number().optional().describe('forward speed in m/s, clamped to 0..1.6 (default: keep current; the page caps to 0.4 unless run mode is on)'),
      vyaw: z.number().optional().describe('turn rate in rad/s, clamped to -0.8..0.8 (default 0)'),
      duration_ms: z.number().optional().describe('stop after this many ms (max 10000); otherwise the 2 s dead-man stops it'),
    },
  },
  async ({ vx, vyaw, duration_ms }) => {
    const cvx = vx === undefined ? undefined : Math.min(RUN_MAX_VX, Math.max(0, vx))
    const cyaw = vyaw === undefined ? 0 : Math.min(0.8, Math.max(-0.8, vyaw))
    const extra: Record<string, unknown> = { vyaw: cyaw }
    if (cvx !== undefined) extra.vx = cvx
    if (duration_ms !== undefined) extra.duration_ms = Math.min(10000, Math.max(0, duration_ms))
    const r = await sendCommand('set_velocity', extra)
    return simResult(r, { sent: extra, clamped: (vx !== undefined && cvx !== vx) || (vyaw !== undefined && cyaw !== vyaw), walk_cap_m_s: WALK_MAX_VX, run_cap_m_s: RUN_MAX_VX })
  },
)

server.registerTool(
  'sim_set_run',
  {
    title: 'sim_set_run',
    description: 'Run mode on/off. On: the speed cap rises to 1.6 m/s and the running gait blends in (legs cycling, arms pumping, forward lean) over ~0.25 s. Off: the cap eases back to the 0.4 m/s walk cap and the walk gait blends back. Walk / stand / balance keep working either way, and the dead-man stop still applies. Needs the drive page open with ?bridge=1.',
    inputSchema: { on: z.boolean().describe('true = run mode on, false = run mode off') },
  },
  async ({ on }) => simResult(await sendCommand('action', { name: on ? 'runmode on' : 'runmode off' }), { run: on }),
)

server.registerTool(
  'sim_action',
  {
    title: 'sim_action',
    description: 'Run a simulated action: wave, kick, kick left, kick right, sit, bow, stand, balance, damp, reset ball, runmode on, runmode off, expression neutral, expression singing, expression smirk, expression shout. Needs the drive page open with ?bridge=1.',
    inputSchema: { name: z.string().describe('action name, e.g. "wave" or "kick"') },
  },
  async ({ name }) => simResult(await sendCommand('action', { name }), { action: name }),
)

server.registerTool(
  'sim_stick',
  {
    title: 'sim_stick',
    description: 'Drive the simulated robot with the virtual analog stick: x, y in [-1, 1]. y > 0 forward, y < 0 back (vx up to the active cap: 0.4 m/s walking, 1.6 m/s in run mode — see sim_set_run); x > 0 right, x < 0 left (vyaw up to 0.8 rad/s). Same path as the mobile thumb stick. Optional duration_ms releases the stick after that time; otherwise the 2 s dead-man stops it. Needs the drive page open with ?bridge=1.',
    inputSchema: {
      x: z.number().describe('left/right deflection, -1..1 (+ = right)'),
      y: z.number().describe('forward/back deflection, -1..1 (+ = forward)'),
      duration_ms: z.number().optional().describe('release the stick after this many ms (max 10000)'),
    },
  },
  async ({ x, y, duration_ms }) => {
    const cx = Math.min(1, Math.max(-1, x)), cy = Math.min(1, Math.max(-1, y))
    const extra: Record<string, unknown> = { x: cx, y: cy }
    if (duration_ms !== undefined) extra.duration_ms = duration_ms
    return simResult(await sendCommand('stick', extra), { sent: extra })
  },
)

// ---- Tools named in the public API docs (MCP / API page, docs/mcp.md) ----
// These are the same verbs as window.si01 in the drive page. The sim_* tools above
// are the same operations under their older names; both sets stay working.

server.registerTool(
  'get_state',
  {
    title: 'get_state',
    description: 'Live state of the drive simulation: mode, action, joints (radians, with limits), velocity, base position, timeline, plus running/paused/run/speedCap/commanded. Same state as sim_status. Needs the drive page open with ?bridge=1.',
    inputSchema: {},
  },
  async () => simResult(await sendCommand('get_state'), { bridge: bridgeInfo() }),
)

server.registerTool(
  'set_mode',
  {
    title: 'set_mode',
    description: 'Set the sim mode: stand (stand up, ready), balance (balance in place), damp (motors damped — drive commands are refused until stand). Needs the drive page open with ?bridge=1.',
    inputSchema: { mode: z.enum(['damp', 'stand', 'balance']).describe('mode to set') },
  },
  async ({ mode }) => simResult(await sendCommand('set_mode', { mode }), { mode }),
)

server.registerTool(
  'set_velocity',
  {
    title: 'set_velocity',
    description: 'Drive the simulated robot: vx forward 0 to 1.6 m/s (1.6 only in run mode — see sim_set_run — otherwise the page caps it to the 0.4 m/s walk cap), vyaw turn -0.8 to 0.8 rad/s (+ = left). vy is accepted and ignored: the gait is forward/turn only. duration_ms stops after that time; otherwise the 2 s dead-man stops it. Needs the drive page open with ?bridge=1.',
    inputSchema: {
      vx: z.number().optional().describe('forward speed in m/s, clamped to 0..1.6 (default: keep current; the page caps to 0.4 unless run mode is on)'),
      vy: z.number().optional().describe('sideways speed in m/s — accepted and ignored, the gait is forward/turn only'),
      vyaw: z.number().optional().describe('turn rate in rad/s, clamped to -0.8..0.8 (default 0)'),
      duration_ms: z.number().optional().describe('stop after this many ms (max 10000); otherwise the 2 s dead-man stops it'),
    },
  },
  async ({ vx, vy, vyaw, duration_ms }) => {
    const cvx = vx === undefined ? undefined : Math.min(RUN_MAX_VX, Math.max(0, vx))
    const cyaw = vyaw === undefined ? 0 : Math.min(0.8, Math.max(-0.8, vyaw))
    const extra: Record<string, unknown> = { vyaw: cyaw }
    if (cvx !== undefined) extra.vx = cvx
    if (vy !== undefined) extra.vy = vy
    if (duration_ms !== undefined) extra.duration_ms = Math.min(10000, Math.max(0, duration_ms))
    const r = await sendCommand('set_velocity', extra)
    return simResult(r, { sent: extra, clamped: (vx !== undefined && cvx !== vx) || (vyaw !== undefined && cyaw !== vyaw), vy_ignored: vy !== undefined && vy !== 0, walk_cap_m_s: WALK_MAX_VX, run_cap_m_s: RUN_MAX_VX })
  },
)

server.registerTool(
  'set_joints',
  {
    title: 'set_joints',
    description: 'Set joints by name, angles in radians. Every angle is checked against the joint limits and the whole call is rejected if any one is outside — never silently clamped. The move eases in over duration_s (default 0.8 s, max 10 s). Joint names are the 32 DOF names from get_joints (e.g. L_Hip_Pitch, R_Knee, Waist_Yaw). Needs the drive page open with ?bridge=1.',
    inputSchema: {
      joints: z.record(z.string(), z.number()).describe('joint name -> angle in radians'),
      duration_s: z.number().optional().describe('ease time in seconds, 0.1..10 (default 0.8)'),
    },
  },
  async ({ joints, duration_s }) => simResult(await sendCommand('set_joints', { joints, duration_s }), { set: Object.keys(joints) }),
)

server.registerTool(
  'set_pose',
  {
    title: 'set_pose',
    description: 'Set a pose preset: stand, wave, sit, bow. Needs the drive page open with ?bridge=1.',
    inputSchema: { name: z.string().describe('pose name, e.g. "wave" or "bow"') },
  },
  async ({ name }) => simResult(await sendCommand('set_pose', { name }), { pose: name }),
)

server.registerTool(
  'play_sequence',
  {
    title: 'play_sequence',
    description: 'Run console commands as a script, separated by semicolons, e.g. "walk forward 1; turn left 90; kick". Commands: walk [forward|back] <m>, run <m> (run mode on), turn <left|right> <deg>, kick [left|right], pose <name>, stand, balance, damp, runmode on|off, stop, wait <s>, key [t]. Needs the drive page open with ?bridge=1.',
    inputSchema: { script: z.string().describe('semicolon-separated console script') },
  },
  async ({ script }) => simResult(await sendCommand('play_sequence', { script }), { queued: script }),
)

server.registerTool(
  'kick',
  {
    title: 'kick',
    description: 'Kick the ball: 1.8 s keyframed kick (weight shift, lift, wind-up, strike, recover). Needs the drive page open with ?bridge=1.',
    inputSchema: { side: z.enum(['left', 'right']).optional().describe('which leg kicks (default right)') },
  },
  async ({ side }) => simResult(await sendCommand('kick', { side: side ?? 'right' }), { kick: side ?? 'right' }),
)

server.registerTool(
  'reset_ball',
  {
    title: 'reset_ball',
    description: 'Reset the ball to its start position. Needs the drive page open with ?bridge=1.',
    inputSchema: {},
  },
  async () => simResult(await sendCommand('reset_ball')),
)

server.registerTool(
  'stop',
  {
    title: 'stop',
    description: 'Stop the simulation: zeroes velocity and clears queued actions. Same as sim_stop. Needs the drive page open with ?bridge=1.',
    inputSchema: {},
  },
  async () => simResult(await sendCommand('stop')),
)


// ---- Preflight + guard + module checklist ----
// Preflight checks before motion and sends nothing: the page evaluates mode,
// armed-equivalent, sim health (faults/alerts/hottest-joint/battery proxies)
// and the guard rule, and reports ready + reasons. Without a live page it
// refuses cleanly instead of guessing. The guard is user-owned, off by default.

const guardSchema = {
  enabled: z.boolean().optional().describe('turn the guard rule on/off (default off)'),
  max_joint_temp_c: z.number().min(-50).max(300).nullable().optional().describe('refuse motion above this hottest-joint temperature in C (sim proxy, 25 idle to 60 max, so a sim trip needs a limit under 60); -50..300, null clears (default null)'),
  min_battery_pct: z.number().min(0).max(100).nullable().optional().describe('refuse motion below this battery % (sim value is fixed at 100, so this only trips on a hardware bridge); 0..100, null clears (default null)'),
  stop_on_fault: z.boolean().optional().describe('refuse motion while any fault is present (default true when guard is on)'),
}
const toGuard = (g: Record<string, unknown> = {}) => ({
  ...(g.enabled !== undefined ? { enabled: g.enabled } : {}),
  ...(g.max_joint_temp_c !== undefined ? { maxJointTempC: g.max_joint_temp_c } : {}),
  ...(g.min_battery_pct !== undefined ? { minBatteryPct: g.min_battery_pct } : {}),
  ...(g.stop_on_fault !== undefined ? { stopOnFault: g.stop_on_fault } : {}),
})

server.registerTool(
  'preflight',
  {
    title: 'preflight',
    description: 'Check before motion, send nothing. Reports mode, armed-equivalent (not DAMP), sim health (faults, alerts, hottest-joint temp and battery proxies — simulation values, not sensors), guard verdict, state age, and ready + reasons for the named action. Optional guard fields test thresholds without storing them. Refuses (ready:false) without live state. Needs the drive page open with ?bridge=1.',
    inputSchema: {
      action: z.enum(['stand', 'balance', 'damp', 'set_velocity', 'set_joints', 'set_pose', 'kick', 'play_sequence', 'any']).optional().describe('action you are about to send (default any)'),
      max_state_age_ms: z.number().optional().describe('refuse if the returned state is older than this (default 2000)'),
      ...guardSchema,
    },
  },
  async ({ action, max_state_age_ms, ...g }) => {
    const r = await sendCommand('preflight', { action_name: action ?? 'any', guard: toGuard(g) })
    if (!r.ok || !r.result) return text({ ok: false, ready: false, action: action ?? 'any', reasons: [`no live state: ${r.error ?? 'drive page did not answer'}`], sent_motion: false, simulation: true, bridge: bridgeInfo() })
    const result = r.result as Record<string, unknown>
    const age = typeof result.state_timestamp_ms === 'number' ? Math.max(0, Date.now() - result.state_timestamp_ms) : null
    const maxAge = max_state_age_ms ?? 2000
    const reasons = [...((result.reasons as string[]) ?? [])]
    if (age !== null && age > maxAge) reasons.push(`state is ${age} ms old, over the ${maxAge} ms limit`)
    return text({ ok: true, ...result, ready: reasons.length === 0, reasons, state_age_ms: age, state: r.state })
  },
)

server.registerTool(
  'set_guard',
  {
    title: 'set_guard',
    description: 'Set the user-owned guard rule on the drive page (off by default). While enabled, motion verbs (set_velocity, set_joints, set_pose, play_sequence, kick, balance, plus bridge start/stick/action) are refused and velocity is zeroed if a fault is present (stop_on_fault), the hottest-joint sim temperature exceeds max_joint_temp_c, or the sim battery falls below min_battery_pct. damp/stand always stay available. Needs the drive page open with ?bridge=1.',
    inputSchema: guardSchema,
  },
  async (g) => {
    const r = await sendCommand('set_guard', { guard: toGuard(g) })
    return r.ok ? text({ ok: true, result: r.result, state: r.state }) : simResult(r)
  },
)

// Teardown module checklist: parts.json entries grouped into build modules with
// accounted counts (entries, total quantity, sourced vs pending). Counts are
// computed from the data file, never hand-written. Left/right parts are mirror
// pairs: label actuator IDs before assembly and do not swap sides.
const MODULES: { id: string; label: string; match: RegExp; mirror: boolean }[] = [
  { id: 'head', label: 'Head and neck', match: /neck|head/i, mirror: false },
  { id: 'torso', label: 'Torso and waist', match: /waist/i, mirror: false },
  { id: 'arms', label: 'Arms (shoulder, elbow, wrist, fingers)', match: /shoulder|elbow|wrist|finger/i, mirror: true },
  { id: 'legs', label: 'Legs and pelvis (hip, knee, ankle)', match: /hip|knee|ankle/i, mirror: true },
  { id: 'structure', label: 'Structure, shell and fasteners', match: /frame|shell|fastener|joint bearings/i, mirror: false },
  { id: 'power', label: 'Power (battery, BMS, distribution)', match: /battery|power/i, mirror: false },
  { id: 'compute', label: 'Compute and sensors', match: /compute|imu|sensors|encoders/i, mirror: false },
  { id: 'optional', label: 'Optional props', match: /optional/i, mirror: false },
]

server.registerTool(
  'get_module_checklist',
  {
    title: 'get_module_checklist',
    description: 'Build-module checklist computed from parts.json: per module (head, torso, arms, legs, structure, power, compute, optional) the accounted entry count, total quantity, sourced vs pending counts and subsystem names. Mirror modules (arms, legs) carry a left/right warning: label joint/actuator IDs before assembly. No prices, no drive page needed.',
    inputSchema: {},
  },
  async () => {
    try {
      const all = (load('parts.json').parts as Json[]) ?? []
      const used = new Set<Json>()
      const modules = MODULES.map((m) => {
        const parts = all.filter((p) => !used.has(p) && m.match.test(String(p.subsystem ?? '')))
        parts.forEach((p) => used.add(p))
        return {
          id: m.id, label: m.label,
          entries: parts.length,
          quantity: parts.reduce((n, p) => n + (Number(p.qty) || 0), 0),
          sourced: parts.filter((p) => String(p.status ?? '').toLowerCase() === 'sourced').length,
          pending: parts.filter((p) => String(p.status ?? '').toLowerCase() !== 'sourced').length,
          subsystems: [...new Set(parts.map((p) => String(p.subsystem)))],
          ...(m.mirror ? { mirror_warning: 'left/right mirror pair: label each joint/actuator ID (see get_joints) before assembly; do not swap sides' } : {}),
        }
      })
      const unassigned = all.filter((p) => !used.has(p))
      return text({ robot: 'Super Intelligence Beauty (SI-01)', simulation: true, total_entries: all.length, accounted: all.length - unassigned.length, unassigned: unassigned.map((p) => p.subsystem), modules })
    } catch (e) {
      return fail((e as Error).message)
    }
  },
)

startBridgeServer()
await server.connect(new StdioServerTransport())
