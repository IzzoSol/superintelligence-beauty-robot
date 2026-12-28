// Local bridge: only active with ?bridge=1. The page connects as a WebSocket client to the
// MCP server on ws://localhost:8765, accepts JSON commands and replies with state.
// Dead-man: if no command arrives for 2 s while the bridge is driving, velocity goes to 0.
import { action, activeCap, ctl, pause, reset, setRun, setSpeed, setTurn, start, stop, MAX_YAW, RUN_MAX_VX } from './simControl'
import { releaseStick, setStick, stick } from './stick'
import { assertGuard, createDriveApi } from './driveApi'
import { sim } from '../sim/sim'

// Full programmatic API (window.si01): set_mode / set_joints / set_pose / play_sequence / kick /
// reset_ball live here so the MCP tools named in the docs actually work over the bridge.
const api = createDriveApi(sim)

export const BRIDGE_URL = 'ws://localhost:8765'

/** Bridge URL actually dialled: default port, or ?bridge_port=<n> when the
 * MCP server was started with SI01_BRIDGE_PORT=<n> (the page cannot read
 * the server's environment, so the override must be told to both sides). */
export function bridgeUrl() {
  try {
    const p = Number(new URLSearchParams(location.search).get('bridge_port'))
    if (Number.isInteger(p) && p >= 1 && p <= 65535) return `ws://localhost:${p}`
  } catch { /* fall through to default */ }
  return BRIDGE_URL
}
export const DEAD_MAN_MS = 2000

// Verbs sim.exec accepts (see src/sim/sim.ts run1 + help text). The bridge validates
// play_sequence scripts against this list because exec swallows bad verbs silently.
const SEQ_VERBS = ['help', 'expression', 'run', 'runmode', 'pose', 'joint', 'joints', 'walk', 'turn', 'kick', 'stop', 'stand', 'balance', 'damp', 'wait', 'key', 'play', 'pause', 'loop', 'timeline', 'reset', 'state']

type Msg = { id?: unknown; cmd?: string; action_name?: string; guard?: Record<string, unknown>; vx?: number; vy?: number; vyaw?: number; x?: number; y?: number; duration_ms?: number; duration_s?: number; name?: string; action?: string; mode?: string; joints?: Record<string, number>; script?: string; side?: string }
let stickTimer: ReturnType<typeof setTimeout> | undefined
let velTimer: ReturnType<typeof setTimeout> | undefined
// Dead-man bookkeeping at module level so fullState() can report the countdown.
let lastCmdAt = 0
let bridgeDriving = false

/** Drive state for bridge replies: the documented get_state shape (state-schema.json) plus the
 *  live control fields (running / paused / run / speedCap / commanded) the sim tools report.
 *  `commanded` is the velocity currently being asked for: the stick deflection while the
 *  stick is held, otherwise the control-bar speed/turn setting. */
function fullState() {
  const commanded = (stick.x !== 0 || stick.y !== 0)
    ? { vx: stick.y * activeCap(), vyaw: -stick.x * MAX_YAW }
    : { vx: ctl.speed, vyaw: ctl.turn }
  return { ...api.getState(), running: ctl.running, paused: ctl.paused, run: ctl.run, speedCap: activeCap(), commanded,
    dead_man: { active: bridgeDriving, window_ms: DEAD_MAN_MS, remaining_ms: bridgeDriving ? Math.max(0, DEAD_MAN_MS - (performance.now() - lastCmdAt)) : null } }
}

export function bridgeRequested() {
  try {
    const q = new URLSearchParams(location.search)
    return q.get('bridge') === '1' || /bridge=1/.test(location.hash)
  } catch { return false }
}

export function installBridge(onStatus?: (s: 'connecting' | 'connected' | 'disconnected') => void) {
  if (!bridgeRequested()) return
  let ws: WebSocket | null = null
  lastCmdAt = performance.now()
  bridgeDriving = false

  setInterval(() => {
    if (bridgeDriving && performance.now() - lastCmdAt > DEAD_MAN_MS) { bridgeDriving = false; clearTimeout(stickTimer); clearTimeout(velTimer); releaseStick(); stop() }
  }, 100)

  const handle = (m: Msg): { note?: string; result?: unknown } => {
    // preflight/status/get_state send no motion and must not reset the dead-man.
    if (!['status', 'get_state', 'preflight'].includes(m.cmd ?? '')) lastCmdAt = performance.now()
    let note: string | undefined
    switch (m.cmd) {
      case 'start': assertGuard(sim); start(); bridgeDriving = true; break
      case 'pause': pause(); bridgeDriving = false; clearTimeout(velTimer); break
      case 'stop': stop(); bridgeDriving = false; clearTimeout(velTimer); break
      case 'reset': reset(); bridgeDriving = false; clearTimeout(velTimer); break
      case 'set_mode': api.setMode(String(m.mode ?? '').toLowerCase() as 'damp' | 'stand' | 'balance'); break
      case 'set_joints': api.setJoints(m.joints ?? {}, Number(m.duration_s ?? 0.8)); break
      case 'set_pose': api.setPose(String(m.name ?? '')); break
      case 'play_sequence': {
        // sim.exec swallows a bad verb per part (logs it to the console only), so a
        // script with an unknown command would otherwise report ok:true. Validate the
        // verbs here — the same list sim.exec accepts — so the caller gets the error.
        for (const part of String(m.script ?? '').split(';')) {
          const verb = part.trim().split(/\s+/)[0]?.toLowerCase()
          if (verb && !SEQ_VERBS.includes(verb)) throw new Error(`unknown command "${verb}" (try \`help\`)`)
        }
        api.playSequence(String(m.script ?? ''))
        break
      }
      case 'kick': api.kick(m.side === 'left' ? 'left' : 'right'); break
      case 'reset_ball': api.resetBall(); break
      case 'set_velocity': {
        assertGuard(sim)
        if (m.vx !== undefined) {
          const vx = Number(m.vx)
          if (!Number.isFinite(vx)) throw new Error('vx must be a number')
          if (vx < 0) throw new Error(`vx is forward only (0 to ${RUN_MAX_VX} m/s in run mode, 0.4 m/s otherwise)`)
          setSpeed(vx)
        }
        if (m.vy !== undefined && Number(m.vy) !== 0) note = 'vy ignored: the gait is forward/turn only'
        const vyaw = Number(m.vyaw ?? 0)
        if (!Number.isFinite(vyaw)) throw new Error('vyaw must be a number')
        setTurn(vyaw)
        start(); bridgeDriving = true
        clearTimeout(velTimer)
        const durMs = Number(m.duration_ms)
        if (Number.isFinite(durMs) && durMs > 0) velTimer = setTimeout(() => { bridgeDriving = false; stop() }, Math.min(durMs, 10000))
        break
      }
      case 'stick': {
        if (Number(m.x ?? 0) !== 0 || Number(m.y ?? 0) !== 0) assertGuard(sim)
        clearTimeout(stickTimer)
        setStick(Number(m.x ?? 0), Number(m.y ?? 0))
        bridgeDriving = stick.x !== 0 || stick.y !== 0
        const dur = Number(m.duration_ms)
        if (bridgeDriving && Number.isFinite(dur) && dur > 0) stickTimer = setTimeout(() => { releaseStick(); bridgeDriving = false }, Math.min(dur, 10000))
        break
      }
      case 'action': {
        // 'runmode on/off' must go through the control layer (setRun), not just sim.exec:
        // sim.exec only flips the sim's own run flag, while the speed cap lives in the
        // controls (ctl.run). Without this, sim_set_run reports ok but the cap stays 0.4.
        const n = String(m.name ?? m.action ?? '').trim().toLowerCase()
        if (!['stand', 'damp', 'reset ball', 'runmode off'].includes(n) && !n.startsWith('expression')) assertGuard(sim)
        if (n === 'runmode on') setRun(true)
        else if (n === 'runmode off') setRun(false)
        else action(String(m.name ?? m.action ?? ''))
        break
      }
      case 'preflight': return { result: api.preflight((m.action_name as never) ?? 'any', m.guard as never) }
      case 'set_guard': return { result: api.setGuard((m.guard ?? {}) as never) }
      case 'status': case 'get_state': break
      default: throw new Error(`unknown cmd "${m.cmd}"`)
    }
    return { note }
  }

  const connect = () => {
    onStatus?.('connecting')
    try { ws = new WebSocket(bridgeUrl()) } catch { setTimeout(connect, 2000); return }
    ws.onopen = () => { onStatus?.('connected'); ws?.send(JSON.stringify({ type: 'hello', role: 'drive', state: fullState() })) }
    ws.onmessage = (ev) => {
      let m: Msg
      try { m = JSON.parse(String(ev.data)) } catch { ws?.send(JSON.stringify({ ok: false, error: 'invalid JSON' })); return }
      let error: string | undefined
      let note: string | undefined
      let result: unknown
      try { const r = handle(m); note = r.note; result = r.result } catch (e) { error = (e as Error).message }
      ws?.send(JSON.stringify({ id: m.id, ok: !error, error, ...(note ? { note } : {}), ...(result !== undefined ? { result } : {}), cmd: m.cmd, state: fullState() }))
    }
    ws.onclose = () => { onStatus?.('disconnected'); if (bridgeDriving) { bridgeDriving = false; clearTimeout(stickTimer); clearTimeout(velTimer); releaseStick(); stop() } setTimeout(connect, 2000) }
    ws.onerror = () => { try { ws?.close() } catch { /* ignore */ } }
  }
  connect()
}
