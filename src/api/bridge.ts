// Local bridge: only active with ?bridge=1. The page connects as a WebSocket client to the
// MCP server on ws://localhost:8765, accepts JSON commands and replies with state.
// Dead-man: if no command arrives for 2 s while the bridge is driving, velocity goes to 0.
import { action, getState, pause, reset, setSpeed, setTurn, start, stop } from './simControl'
import { releaseStick, setStick, stick } from './stick'

export const BRIDGE_URL = 'ws://localhost:8765'
export const DEAD_MAN_MS = 2000

type Msg = { id?: unknown; cmd?: string; vx?: number; vyaw?: number; x?: number; y?: number; duration_ms?: number; name?: string; action?: string }
let stickTimer: ReturnType<typeof setTimeout> | undefined

export function bridgeRequested() {
  try {
    const q = new URLSearchParams(location.search)
    return q.get('bridge') === '1' || /bridge=1/.test(location.hash)
  } catch { return false }
}

export function installBridge(onStatus?: (s: 'connecting' | 'connected' | 'disconnected') => void) {
  if (!bridgeRequested()) return
  let ws: WebSocket | null = null
  let lastCmd = performance.now()
  let driving = false

  setInterval(() => {
    if (driving && performance.now() - lastCmd > DEAD_MAN_MS) { driving = false; clearTimeout(stickTimer); releaseStick(); stop() }
  }, 100)

  const handle = (m: Msg) => {
    if (m.cmd !== 'status' && m.cmd !== 'get_state') lastCmd = performance.now()
    switch (m.cmd) {
      case 'start': start(); driving = true; break
      case 'pause': pause(); driving = false; break
      case 'stop': stop(); driving = false; break
      case 'reset': reset(); driving = false; break
      case 'set_velocity': {
        if (m.vx !== undefined) {
          const vx = Number(m.vx)
          if (!Number.isFinite(vx)) throw new Error('vx must be a number')
          if (vx < 0) throw new Error('vx is forward only (0 to 0.4 m/s)')
          setSpeed(vx)
        }
        const vyaw = Number(m.vyaw ?? 0)
        if (!Number.isFinite(vyaw)) throw new Error('vyaw must be a number')
        setTurn(vyaw)
        start(); driving = true
        break
      }
      case 'stick': {
        clearTimeout(stickTimer)
        setStick(Number(m.x ?? 0), Number(m.y ?? 0))
        driving = stick.x !== 0 || stick.y !== 0
        const dur = Number(m.duration_ms)
        if (driving && Number.isFinite(dur) && dur > 0) stickTimer = setTimeout(() => { releaseStick(); driving = false }, Math.min(dur, 10000))
        break
      }
      case 'action': action(String(m.name ?? m.action ?? '')); break
      case 'status': case 'get_state': break
      default: throw new Error(`unknown cmd "${m.cmd}"`)
    }
  }

  const connect = () => {
    onStatus?.('connecting')
    try { ws = new WebSocket(BRIDGE_URL) } catch { setTimeout(connect, 2000); return }
    ws.onopen = () => { onStatus?.('connected'); ws?.send(JSON.stringify({ type: 'hello', role: 'drive', state: getState() })) }
    ws.onmessage = (ev) => {
      let m: Msg
      try { m = JSON.parse(String(ev.data)) } catch { ws?.send(JSON.stringify({ ok: false, error: 'invalid JSON' })); return }
      let error: string | undefined
      try { handle(m) } catch (e) { error = (e as Error).message }
      ws?.send(JSON.stringify({ id: m.id, ok: !error, error, cmd: m.cmd, state: getState() }))
    }
    ws.onclose = () => { onStatus?.('disconnected'); if (driving) { driving = false; clearTimeout(stickTimer); releaseStick(); stop() } setTimeout(connect, 2000) }
    ws.onerror = () => { try { ws?.close() } catch { /* ignore */ } }
  }
  connect()
}
