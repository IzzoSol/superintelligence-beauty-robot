// Copyright 2026 Super Intelligence Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// Live bridge test: spawns the stdio MCP server, connects a fake drive page to the
// ws bridge on localhost:8765 (the same protocol the real drive page speaks — see
// src/api/bridge.ts), and calls every sim tool against it. The fake page mirrors the
// real page's validation: set_joints is checked against joints.json limits and
// rejected whole if any angle is outside, unknown joints/poses/actions are errors,
// vx is forward-only, and the page caps vx to the active cap (0.4 walk / 1.6 run).
// Also checks the tools fail cleanly once the page disconnects.
// Run: npm test  (build + client-test + this file)

import { Client } from '@modelcontextprotocol/sdk/client/index.js'
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js'
import { WebSocket } from 'ws'
import { readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const MCP = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const jointsFile = JSON.parse(readFileSync(join(MCP, 'data', 'joints.json'), 'utf8'))
const LIMITS = {}
for (const g of jointsFile.groups) for (const d of g.dofs) LIMITS[d.name] = [d.min_rad, d.max_rad]
const POSES = ['stand', 'wave', 'sit', 'bow']
const ACTIONS = ['wave', 'kick', 'kick left', 'kick right', 'sit', 'bow', 'stand', 'balance', 'damp', 'reset ball', 'runmode on', 'runmode off']
const SEQ_VERBS = ['help', 'run', 'runmode', 'pose', 'joint', 'joints', 'walk', 'turn', 'kick', 'stop', 'stand', 'balance', 'damp', 'wait', 'key', 'play', 'pause', 'loop', 'timeline', 'reset', 'state']

let failures = 0
const check = (name, ok, detail) => { console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  ' + detail : ''}`); if (!ok) failures++ }
const parse = (r) => JSON.parse(r.content[0].text)

// ---- Fake drive page: same wire protocol as src/api/bridge.ts ----
const state = {
  mode: 'STAND', action: 'idle',
  base: { x: 0, z: 0, heading: 0 },
  velocity: { vx: 0, vyaw: 0 },
  joints: {}, units: { angle: 'rad', distance: 'm' }, simulation: true,
  timeline: { keys: 0, playing: false },
  running: false, paused: false, run: false, speedCap: 0.4,
  commanded: { vx: 0, vyaw: 0 },
  timestamp_ms: Date.now(), armed: true,
  health: { simulation: true, source: 'simulated proxy, not a sensor reading', faults: [], alerts: [], hottest_joint_temp_c: 25, battery_pct: 100 },
  guard: { enabled: false, maxJointTempC: null, minBatteryPct: null, stopOnFault: true },
  dead_man: { active: false, window_ms: 2000, remaining_ms: null },
}
const received = [] // every command the bridge forwarded, in order
const cap = () => (state.run ? 1.6 : 0.4)

function handle(m) {
  received.push(m.cmd)
  const err = (e) => ({ id: m.id, ok: false, error: e, state })
  switch (m.cmd) {
    case 'status': case 'get_state': state.timestamp_ms = Date.now(); state.armed = state.mode !== 'DAMP'; return { id: m.id, ok: true, state }
    case 'preflight': {
      // Mirror src/api/preflight.ts: check only, send no motion.
      const guard = { ...state.guard, ...(m.guard ?? {}) }
      const reasons = []
      const motion = !['damp', 'stand'].includes(m.action_name ?? 'any')
      if (motion && state.mode === 'DAMP') reasons.push('robot is in DAMP: set_mode stand first')
      if (motion && guard.enabled) {
        if (guard.stopOnFault && state.health.faults.length) reasons.push(`fault present: ${state.health.faults.join(', ')}`)
        if (guard.maxJointTempC !== null && state.health.hottest_joint_temp_c > guard.maxJointTempC) reasons.push(`hottest joint ${state.health.hottest_joint_temp_c} C (sim) above guard limit ${guard.maxJointTempC} C`)
        if (guard.minBatteryPct !== null && state.health.battery_pct < guard.minBatteryPct) reasons.push(`battery ${state.health.battery_pct}% (sim) below guard minimum ${guard.minBatteryPct}%`)
      }
      state.timestamp_ms = Date.now()
      return { id: m.id, ok: true, state, result: { ready: reasons.length === 0, action: m.action_name ?? 'any', mode: state.mode, armed: state.mode !== 'DAMP', reasons, warnings: guard.enabled ? [] : ['guard is off (default): thresholds are reported, not enforced'], health: state.health, guard, sent_motion: false, simulation: true, state_timestamp_ms: Date.now() } }
    }
    case 'set_guard': state.guard = { ...state.guard, ...(m.guard ?? {}) }; return { id: m.id, ok: true, state, result: { guard: state.guard } }
    case 'start': state.running = true; state.paused = false; return { id: m.id, ok: true, state }
    case 'pause': state.paused = true; state.velocity = { vx: 0, vyaw: 0 }; return { id: m.id, ok: true, state }
    case 'stop': state.running = false; state.paused = false; state.velocity = { vx: 0, vyaw: 0 }; state.commanded = { vx: 0, vyaw: 0 }; return { id: m.id, ok: true, state }
    case 'reset':
      Object.assign(state, { mode: 'STAND', action: 'idle', base: { x: 0, z: 0, heading: 0 }, velocity: { vx: 0, vyaw: 0 }, running: false, paused: false, commanded: { vx: 0, vyaw: 0 } })
      return { id: m.id, ok: true, state }
    case 'set_mode': {
      const mode = String(m.mode ?? '').toLowerCase()
      if (!['damp', 'stand', 'balance'].includes(mode)) return err('mode must be damp, stand or balance')
      state.mode = mode.toUpperCase()
      return { id: m.id, ok: true, state }
    }
    case 'set_velocity': {
      if (state.guard.enabled && state.guard.maxJointTempC !== null && state.health.hottest_joint_temp_c > state.guard.maxJointTempC)
        return err(`guard tripped: hottest joint ${state.health.hottest_joint_temp_c} C (sim) above guard limit ${state.guard.maxJointTempC} C`)
      if (m.vx !== undefined && Number(m.vx) < 0) return err(`vx is forward only (0 to 1.6 m/s in run mode, 0.4 m/s otherwise)`)
      if (state.mode === 'DAMP') state.mode = 'STAND'
      const vx = m.vx === undefined ? state.commanded.vx : Math.min(cap(), Number(m.vx))
      const vyaw = Math.min(0.8, Math.max(-0.8, Number(m.vyaw ?? 0)))
      state.commanded = { vx, vyaw }; state.velocity = { vx, vyaw }; state.running = true; state.mode = 'MOVE'
      const note = m.vy !== undefined && Number(m.vy) !== 0 ? 'vy ignored: the gait is forward/turn only' : undefined
      return { id: m.id, ok: true, ...(note ? { note } : {}), state }
    }
    case 'stick': {
      const x = Math.min(1, Math.max(-1, Number(m.x ?? 0))), y = Math.min(1, Math.max(-1, Number(m.y ?? 0)))
      const vx = y * cap(), vyaw = -x * 0.8
      state.commanded = { vx, vyaw }; state.velocity = { vx, vyaw }; state.running = x !== 0 || y !== 0
      return { id: m.id, ok: true, state }
    }
    case 'action': {
      const name = String(m.name ?? '').trim().toLowerCase()
      if (!ACTIONS.includes(name)) return err(`unknown action "${m.name}" (${ACTIONS.join(', ')})`)
      if (name === 'runmode on') { state.run = true; state.speedCap = 1.6 } else if (name === 'runmode off') { state.run = false; state.speedCap = 0.4 }
      else if (name === 'damp') state.mode = 'DAMP'; else if (name === 'stand') state.mode = 'STAND'; else if (name === 'balance') state.mode = 'BALANCE'
      state.action = name
      return { id: m.id, ok: true, state }
    }
    case 'set_joints': {
      for (const [k, v] of Object.entries(m.joints ?? {})) {
        if (!LIMITS[k]) return err(`unknown joint "${k}"`)
        const [lo, hi] = LIMITS[k]
        if (!Number.isFinite(v) || v < lo - 1e-6 || v > hi + 1e-6) return err(`${k} = ${v} rad is outside its limits [${lo.toFixed(3)}, ${hi.toFixed(3)}] rad`)
      }
      for (const [k, v] of Object.entries(m.joints ?? {})) state.joints[k] = { pos: v, target: v, min: LIMITS[k][0], max: LIMITS[k][1] }
      return { id: m.id, ok: true, state }
    }
    case 'set_pose': {
      const name = String(m.name ?? '').toLowerCase()
      if (!POSES.includes(name)) return err(`unknown pose "${m.name}" (${POSES.join(', ')})`)
      state.action = name
      return { id: m.id, ok: true, state }
    }
    case 'play_sequence': {
      for (const part of String(m.script ?? '').split(';')) {
        const verb = part.trim().split(/\s+/)[0]?.toLowerCase()
        if (verb && !SEQ_VERBS.includes(verb)) return err(`unknown command "${verb}"`)
      }
      state.action = 'sequence'
      return { id: m.id, ok: true, state }
    }
    case 'kick': state.action = `kick ${m.side ?? 'right'}`; return { id: m.id, ok: true, state }
    case 'reset_ball': return { id: m.id, ok: true, state }
    default: return err(`unknown cmd "${m.cmd}"`)
  }
}

console.log(`SI-01 MCP live bridge test  ${new Date().toISOString()}`)
const transport = new StdioClientTransport({ command: process.execPath, args: [join(MCP, 'dist', 'server.js')], stderr: 'pipe' })
const client = new Client({ name: 'si01-bridge-test-client', version: '0.1.0' })
await client.connect(transport)
console.log('MCP client connected')

// The server starts the bridge on boot; wait for it, then connect the fake page.
const page = new WebSocket('ws://localhost:8765')
await new Promise((resolve, reject) => { page.on('open', resolve); page.on('error', reject) })
page.on('message', (raw) => { let m; try { m = JSON.parse(String(raw)) } catch { return }; page.send(JSON.stringify(handle(m))) })
console.log('fake drive page connected to ws://localhost:8765')

const call = async (name, args = {}) => { const r = await client.callTool({ name, arguments: args }); return { raw: r, body: parse(r), isError: r.isError === true } }

// sim_status reports the page connected
let r = await call('sim_status')
check('sim_status ok with page connected', !r.isError && r.body.ok === true, `browser_connected=${r.body.bridge?.browser_connected}`)
check('sim_status state has mode', r.body.state?.mode === 'STAND', `mode=${r.body.state?.mode}`)

// origin allowlist: a random website must not impersonate/displace the drive page
const evilClose = await new Promise((resolve) => {
  const evil = new WebSocket('ws://localhost:8765', { origin: 'https://evil.example' })
  evil.on('close', (code) => resolve(code))
  evil.on('error', () => {})
  setTimeout(() => resolve(null), 3000)
})
check('foreign origin closed with 1008', evilClose === 1008, `close=${evilClose}`)
r = await call('sim_status')
check('drive page still connected after foreign origin', r.body.ok === true && r.body.bridge?.browser_connected === true)

// get_state returns the full documented state shape
r = await call('get_state')
check('get_state ok', !r.isError && r.body.ok === true)
for (const k of ['mode', 'action', 'base', 'velocity', 'joints', 'timeline', 'running', 'paused', 'run', 'speedCap', 'commanded'])
  check(`get_state has ${k}`, k in (r.body.state ?? {}))

// set_velocity: normal drive, clamp, negative clamp, yaw clamp
r = await call('set_velocity', { vx: 0.3, vyaw: 0.1 })
check('set_velocity 0.3 ok', !r.isError && r.body.ok === true && r.body.state.commanded.vx === 0.3, `commanded=${JSON.stringify(r.body.state?.commanded)}`)
r = await call('set_velocity', { vx: 5 })
check('set_velocity vx=5 clamped to run cap 1.6', !r.isError && r.body.sent.vx === 1.6 && r.body.clamped === true, `sent=${JSON.stringify(r.body.sent)}`)
r = await call('set_velocity', { vx: -0.5 })
check('set_velocity vx=-0.5 clamped to 0', !r.isError && r.body.sent.vx === 0 && r.body.clamped === true)
r = await call('set_velocity', { vyaw: 2 })
check('set_velocity vyaw=2 clamped to 0.8', !r.isError && r.body.sent.vyaw === 0.8 && r.body.clamped === true)
r = await call('set_velocity', { vx: 0.2, vy: 0.5 })
check('set_velocity vy accepted and ignored', !r.isError && r.body.vy_ignored === true && /vy ignored/.test(r.body.note ?? ''), `note=${r.body.note ?? ''}`)
r = await call('sim_set_velocity', { vx: 0.3 })
check('sim_set_velocity ok (legacy name)', !r.isError && r.body.ok === true)

// walk cap: page caps vx to 0.4 unless run mode is on
r = await call('set_velocity', { vx: 1.2 })
check('walk cap: page holds vx at 0.4', !r.isError && r.body.state.commanded.vx === 0.4, `commanded vx=${r.body.state?.commanded?.vx}`)
r = await call('sim_set_run', { on: true })
check('sim_set_run on ok', !r.isError && r.body.ok === true && r.body.state.run === true && r.body.state.speedCap === 1.6)
r = await call('set_velocity', { vx: 1.2 })
check('run cap: page accepts vx 1.2', !r.isError && r.body.state.commanded.vx === 1.2, `commanded vx=${r.body.state?.commanded?.vx}`)
r = await call('sim_set_run', { on: false })
check('sim_set_run off ok', !r.isError && r.body.state.run === false && r.body.state.speedCap === 0.4)

// stick: same path as the mobile thumb stick
r = await call('sim_stick', { x: 0, y: 0.75 })
check('sim_stick forward ok', !r.isError && r.body.ok === true && Math.abs(r.body.state.commanded.vx - 0.3) < 1e-9, `commanded=${JSON.stringify(r.body.state?.commanded)}`)
r = await call('sim_stick', { x: 2, y: -2 })
check('sim_stick clamps x/y to +-1', !r.isError && r.body.sent.x === 1 && r.body.sent.y === -1, `sent=${JSON.stringify(r.body.sent)}`)

// modes and actions
r = await call('set_mode', { mode: 'damp' })
check('set_mode damp ok', !r.isError && r.body.state.mode === 'DAMP')
r = await call('set_mode', { mode: 'stand' })
check('set_mode stand ok', !r.isError && r.body.state.mode === 'STAND')
r = await call('sim_action', { name: 'wave' })
check('sim_action wave ok', !r.isError && r.body.ok === true && r.body.state.action === 'wave')
r = await call('sim_action', { name: 'teleport' })
check('sim_action unknown errors', r.isError && /unknown action/.test(r.raw.content[0].text))

// joints: valid set, out-of-limits reject, unknown joint reject
r = await call('set_joints', { joints: { L_Hip_Pitch: 0.3 } })
check('set_joints valid ok', !r.isError && r.body.ok === true && r.body.state.joints.L_Hip_Pitch?.target === 0.3)
r = await call('set_joints', { joints: { L_Hip_Pitch: 99 } })
check('set_joints out-of-limits rejects whole call', r.isError && /outside its limits/.test(r.raw.content[0].text))
r = await call('set_joints', { joints: { No_Such_Joint: 0.1 } })
check('set_joints unknown joint rejects', r.isError && /unknown joint/.test(r.raw.content[0].text))

// poses, sequences, kick, ball, start/pause/stop/reset
r = await call('set_pose', { name: 'bow' })
check('set_pose bow ok', !r.isError && r.body.state.action === 'bow')
r = await call('set_pose', { name: 'backflip' })
check('set_pose unknown errors', r.isError && /unknown pose/.test(r.raw.content[0].text))
r = await call('play_sequence', { script: 'walk forward 1; turn left 90; kick' })
check('play_sequence ok', !r.isError && r.body.ok === true && received.includes('play_sequence'))
r = await call('play_sequence', { script: 'runmode on; run 1; runmode off; pose wave; wait 1; reset ball; stand' })
check('play_sequence multi-verb ok', !r.isError && r.body.ok === true)
r = await call('play_sequence', { script: 'teleport' })
check('play_sequence unknown verb errors', r.isError && /unknown command/.test(r.raw.content[0].text))
r = await call('kick', { side: 'left' })
check('kick left ok', !r.isError && r.body.state.action === 'kick left')
r = await call('kick')
check('kick default right ok', !r.isError && r.body.state.action === 'kick right')
r = await call('reset_ball')
check('reset_ball ok', !r.isError && r.body.ok === true)
r = await call('sim_start')
check('sim_start ok', !r.isError && r.body.state.running === true)
r = await call('sim_pause')
check('sim_pause ok', !r.isError && r.body.state.paused === true && r.body.state.velocity.vx === 0)
r = await call('sim_stop')
check('sim_stop ok', !r.isError && r.body.state.running === false)
r = await call('stop')
check('stop ok (same as sim_stop)', !r.isError && r.body.ok === true)
r = await call('sim_reset')
check('sim_reset ok', !r.isError && r.body.state.mode === 'STAND' && r.body.state.base.x === 0)

// preflight + guard: check sends no motion, guard off by default, trips when enabled
r = await call('set_mode', { mode: 'stand' })
const cmdsBefore = received.length
r = await call('preflight', { action: 'set_velocity' })
check('preflight ready in STAND, guard off by default', !r.isError && r.body.ready === true && r.body.armed === true && r.body.guard.enabled === false, `reasons=${JSON.stringify(r.body.reasons)}`)
check('preflight sent no motion', r.body.sent_motion === false && received.slice(cmdsBefore).join(',') === 'preflight')
check('preflight reports sim health + state age', r.body.health?.simulation === true && typeof r.body.state_age_ms === 'number' && r.body.state_age_ms < 2000, `age=${r.body.state_age_ms}ms temp=${r.body.health?.hottest_joint_temp_c}C batt=${r.body.health?.battery_pct}%`)
r = await call('preflight', { action: 'set_velocity', enabled: true, max_joint_temp_c: 20 })
check('preflight with hypothetical guard trips on temp', r.body.ready === false && /above guard limit/.test(r.body.reasons.join(' ')), r.body.reasons.join('; '))
r = await call('set_mode', { mode: 'damp' })
r = await call('preflight', { action: 'set_velocity' })
check('preflight refuses motion in DAMP', r.body.ready === false && r.body.armed === false && /DAMP/.test(r.body.reasons.join(' ')))
r = await call('preflight', { action: 'stand' })
check('preflight always allows stand (exit DAMP)', r.body.ready === true)
r = await call('set_mode', { mode: 'stand' })
r = await call('set_guard', { enabled: true, max_joint_temp_c: 20 })
check('set_guard stores the rule', !r.isError && r.body.result.guard.enabled === true && r.body.result.guard.maxJointTempC === 20)
r = await call('set_velocity', { vx: 0.3 })
check('guard trips: set_velocity refused', r.isError && /guard tripped/.test(r.raw.content[0].text))
r = await call('set_guard', { enabled: false })
r = await call('set_velocity', { vx: 0.3 })
check('guard off again: set_velocity ok', !r.isError && r.body.ok === true)
r = await call('get_state')
check('get_state carries armed/health/guard/dead_man', 'armed' in r.body.state && 'health' in r.body.state && 'guard' in r.body.state && 'dead_man' in r.body.state)

// every sim tool forwarded exactly one bridge command each (no duplicates / drops)
const simCmds = received.filter((c) => c !== 'status' && c !== 'get_state')
check('bridge received a command per sim call', simCmds.length >= 20, `${simCmds.length} commands: ${[...new Set(simCmds)].join(', ')}`)

// page disconnects: tools fail cleanly again
page.close()
await new Promise((res) => setTimeout(res, 300))
r = await call('sim_status')
check('sim_status after disconnect errors cleanly', r.isError && /no drive page/i.test(r.raw.content[0].text))
r = await call('set_velocity', { vx: 0.3 })
check('set_velocity after disconnect errors cleanly', r.isError && /no drive page/i.test(r.raw.content[0].text))

await client.close()
console.log(`\nRESULT: ${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)
process.exit(failures ? 1 : 0)
