// Shared analog-stick input path for the mobile virtual stick and the MCP sim_stick tool.
import { sim } from '../sim/sim'
import { stop } from './simControl'

const clamp1 = (v: number) => Math.min(1, Math.max(-1, Number.isFinite(v) ? v : 0))
export const stick = { x: 0, y: 0 }

/**
 * x, y in [-1, 1]. y > 0 = forward, y < 0 = back (vx within the active cap: ±0.4 m/s walking,
 * ±1.6 m/s in run mode); x > 0 = stick right = turn right (vyaw within ±0.8 rad/s, + = left).
 * Uses the same held-drive path as the arrow pad and keyboard.
 */
export function setStick(x: number, y: number) {
  stick.x = clamp1(x); stick.y = clamp1(y)
  if (stick.x === 0 && stick.y === 0) { if (sim.drive) sim.setDrive(0, 0); return }
  if (sim.mode === 'DAMP') return
  sim.setDrive(stick.y, -stick.x)
}

export function releaseStick() { setStick(0, 0) }
export { stop }
