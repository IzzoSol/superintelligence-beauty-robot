// Shared sim controls used by the drive UI control bar and the local bridge (?bridge=1).
import { sim } from '../sim/sim'
import { PRESET_NAMES } from '../sim/poses'

export const MAX_VX = 0.4
export const MAX_YAW = 0.8
export const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v))

export interface ControlState {
  running: boolean
  paused: boolean
  speed: number // commanded vx, m/s
  turn: number // commanded vyaw, rad/s
}

/** Commanded speed/turn kept by the controls, applied while running. */
export const ctl: ControlState = { running: false, paused: false, speed: 0.3, turn: 0 }
const listeners = new Set<() => void>()
let version = 0
export const ctlSubscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f) } }
export const ctlVersion = () => version
const changed = () => { version++; listeners.forEach((f) => f()) }

/** Drive in fractions of the caps (-1..1), the same path the on-screen pad uses. */
function apply() {
  if (ctl.running && !ctl.paused) sim.setDrive(ctl.speed / MAX_VX, ctl.turn / MAX_YAW)
  else if (sim.drive) sim.setDrive(0, 0)
}

export function setSpeed(vx: number) { ctl.speed = clamp(Number(vx) || 0, 0, MAX_VX); apply(); changed() }
export function setTurn(vyaw: number) { ctl.turn = clamp(Number(vyaw) || 0, -MAX_YAW, MAX_YAW); apply(); changed() }

export function start() {
  if (sim.mode === 'DAMP') sim.stand()
  ctl.running = true; ctl.paused = false
  if (sim.timeline.keys.length >= 2 && !sim.timeline.playing && ctl.speed === 0 && ctl.turn === 0) sim.playTimeline()
  apply(); sim.notify(); changed()
}

export function pause() {
  ctl.paused = true
  sim.timeline.playing = false
  apply(); sim.stop(false); sim.notify(); changed()
}

export function stop() {
  ctl.running = false; ctl.paused = false
  sim.holdUntil = 0
  sim.stop(false)
  sim.notify(); changed()
}

export function reset() {
  stop()
  ctl.speed = 0.3; ctl.turn = 0
  sim.exec('reset all')
  changed()
}

export const ACTIONS = ['wave', 'kick', 'kick left', 'kick right', 'sit', 'bow', 'stand', 'balance', 'damp', 'reset ball', ...PRESET_NAMES.filter((p) => !['stand', 'wave', 'sit', 'bow'].includes(p))]

export function action(name: string) {
  const n = String(name ?? '').trim().toLowerCase()
  if (!ACTIONS.includes(n)) throw new Error(`unknown action "${name}" (${ACTIONS.join(', ')})`)
  if (sim.mode === 'DAMP' && n !== 'stand' && n !== 'reset ball') sim.stand()
  sim.exec(n.startsWith('kick') || n === 'reset ball' || ['stand', 'balance', 'damp'].includes(n) ? n : `pose ${n}`)
  sim.notify()
}

export function getState() {
  const b = sim.base
  const r = (v: number) => Math.round(v * 1000) / 1000
  return {
    mode: sim.mode,
    action: sim.describeAction(),
    running: ctl.running,
    paused: ctl.paused,
    commanded: { vx: r(ctl.speed), vyaw: r(ctl.turn) },
    velocity: { vx: r(sim.vx), vyaw: r(sim.vyaw) },
    base: { x: r(b.x), z: r(b.z), heading: r(b.heading) },
    simulation: true,
  }
}
