// Shared sim controls used by the drive UI control bar and the local bridge (?bridge=1).
import { sim } from '../sim/sim'
import { PRESET_NAMES } from '../sim/poses'
import { RUN_MAX_VX } from '../sim/gait'
import { EXPRESSION_NAMES } from '../sim/sim'

export const MAX_VX = 0.4 // walk cap; run cap is RUN_MAX_VX (1.6 m/s) while run mode is on
export { RUN_MAX_VX }
export const MAX_YAW = 0.8
export const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v))

export interface ControlState {
  running: boolean
  paused: boolean
  speed: number // commanded vx, m/s
  turn: number // commanded vyaw, rad/s
  run: boolean // run mode: raises the speed cap to RUN_MAX_VX and blends in the running gait
}

/** Commanded speed/turn kept by the controls, applied while running. */
export const ctl: ControlState = { running: false, paused: false, speed: 0.3, turn: 0, run: false }
const listeners = new Set<() => void>()
let version = 0
export const ctlSubscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f) } }
export const ctlVersion = () => version
const changed = () => { version++; listeners.forEach((f) => f()) }

/** The active forward cap: RUN_MAX_VX in run mode, MAX_VX otherwise. */
export const activeCap = () => (ctl.run ? RUN_MAX_VX : MAX_VX)

/** Drive in fractions of the caps (-1..1), the same path the on-screen pad uses. */
function apply() {
  if (ctl.running && !ctl.paused) sim.setDrive(ctl.speed / activeCap(), ctl.turn / MAX_YAW)
  else if (sim.drive) sim.setDrive(0, 0)
}

export function setSpeed(vx: number) { ctl.speed = clamp(Number(vx) || 0, 0, activeCap()); apply(); changed() }
export function setTurn(vyaw: number) { ctl.turn = clamp(Number(vyaw) || 0, -MAX_YAW, MAX_YAW); apply(); changed() }

/** Run mode on/off: raises the cap to RUN_MAX_VX and blends in the running gait (sim.setRun). */
export function setRun(on: boolean) {
  ctl.run = !!on
  sim.setRun(ctl.run)
  ctl.speed = clamp(ctl.speed, 0, activeCap())
  apply(); sim.notify(); changed()
}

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

export const ACTIONS = ['wave', 'kick', 'kick left', 'kick right', 'sit', 'bow', 'stand', 'balance', 'damp', 'reset ball', 'runmode on', 'runmode off', ...EXPRESSION_NAMES.map((e) => `expression ${e}`), ...PRESET_NAMES.filter((p) => !['stand', 'wave', 'sit', 'bow'].includes(p))]

export function action(name: string) {
  const n = String(name ?? '').trim().toLowerCase()
  if (!ACTIONS.includes(n)) throw new Error(`unknown action "${name}" (${ACTIONS.join(', ')})`)
  if (sim.mode === 'DAMP' && n !== 'stand' && n !== 'reset ball') sim.stand()
  sim.exec(n.startsWith('kick') || n === 'reset ball' || n.startsWith('runmode') || n.startsWith('expression') || ['stand', 'balance', 'damp'].includes(n) ? n : `pose ${n}`)
  sim.notify()
}

/** Face expression (neutral | singing | smirk | shout). Drives the view face through the
 *  sim hook when the view has wired it; records state + logs either way. */
export function setExpression(name: string) {
  const ok = sim.setExpression(name)
  changed()
  return ok
}

export function getState() {
  const b = sim.base
  const r = (v: number) => Math.round(v * 1000) / 1000
  return {
    mode: sim.mode,
    action: sim.describeAction(),
    running: ctl.running,
    paused: ctl.paused,
    run: ctl.run,
    expression: sim.expression,
    speedCap: activeCap(),
    commanded: { vx: r(ctl.speed), vyaw: r(ctl.turn) },
    velocity: { vx: r(sim.vx), vyaw: r(sim.vyaw) },
    base: { x: r(b.x), z: r(b.z), heading: r(b.heading) },
    simulation: true,
  }
}
