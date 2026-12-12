import { DOF_BY_NAME, DOFS, resolveDof } from '../sim/joints'
import { PRESET_NAMES } from '../sim/poses'
import type { Sim } from '../sim/sim'

const D2R = Math.PI / 180
const R2D = 180 / Math.PI
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v))

/**
 * Programmatic command API for the simulation. It is exposed as `window.si01` and is the surface
 * the local bridge uses, so a future hardware bridge can implement the same verbs.
 * Angles in this API are radians; the console and sliders use degrees.
 */
export function createDriveApi(sim: Sim) {
  const api = {
    getState() {
      const joints: Record<string, { pos: number; target: number; min: number; max: number }> = {}
      for (const d of DOFS) joints[d.name] = { pos: sim.out[d.name] * D2R, target: sim.target[d.name] * D2R, min: d.min * D2R, max: d.max * D2R }
      return {
        mode: sim.mode, action: sim.describeAction(),
        base: { x: sim.base.x, z: sim.base.z, heading: sim.base.heading },
        velocity: { vx: sim.vx, vyaw: sim.vyaw },
        expression: sim.expression,
        joints, units: { angle: 'rad', distance: 'm' }, simulation: true,
        timeline: { keys: sim.timeline.keys.length, playing: sim.timeline.playing },
      }
    },
    setMode(mode: 'damp' | 'stand' | 'balance') {
      if (mode === 'damp') sim.damp(); else if (mode === 'stand') sim.stand(); else if (mode === 'balance') sim.balance(); else throw new Error('mode must be damp, stand or balance')
      return { mode: sim.mode }
    },
    /** Holds a velocity for `duration` seconds (default 0.5), then zero. vx forward m/s, vyaw rad/s. vy is not supported by the gait (ignored).
     *  The vx cap is the active cap: 1.6 m/s in run mode, 0.4 m/s otherwise. The dead-man (holdUntil) still applies. */
    setVelocity(vx: number, vy: number, vyaw: number, duration = 0.5) {
      const cap = sim.run ? 1.6 : 0.4
      const cvx = clamp(vx, -cap, cap), cyaw = clamp(vyaw, -0.8, 0.8)
      if (sim.mode === 'DAMP') throw new Error('robot is in DAMP: set_mode stand first')
      if (sim.mode === 'STAND') sim.mode = 'MOVE'
      sim.queue = []; sim.kick = null; sim.timeline.playing = false
      sim.cmd = { vx: cvx, vyaw: cyaw }
      sim.holdUntil = performance.now() + clamp(duration, 0, 10) * 1000
      return { vx: cvx, vy: 0, vyaw: cyaw, duration: clamp(duration, 0, 10), clamped: cvx !== vx || cyaw !== vyaw, note: vy ? 'vy ignored: the gait is forward/turn only' : undefined }
    },
    /** joint -> radians; validated against the joint limits (rejects, never clamps). */
    setJoints(map: Record<string, number>, duration = 0.8) {
      const deg: Record<string, number> = {}
      for (const k in map) {
        const d = resolveDof(k) ?? DOF_BY_NAME[k]
        if (!d) throw new Error(`unknown joint "${k}"`)
        const v = map[k] * R2D
        if (!Number.isFinite(v) || v < d.min - 1e-6 || v > d.max + 1e-6) throw new Error(`${d.name} = ${map[k]} rad is outside its limits [${(d.min * D2R).toFixed(3)}, ${(d.max * D2R).toFixed(3)}] rad`)
        deg[d.name] = v
      }
      if (sim.mode === 'DAMP') throw new Error('robot is in DAMP: set_mode stand first')
      sim.setJoints(deg, clamp(duration, 0.1, 10))
      return { set: Object.keys(deg) }
    },
    setPose(name: string) {
      if (!PRESET_NAMES.includes(name.toLowerCase())) throw new Error(`unknown pose "${name}" (${PRESET_NAMES.join(', ')})`)
      sim.pose(name)
      return { pose: name.toLowerCase() }
    },
    /** Commands as a console script, e.g. "walk 1; turn left 90; kick". */
    playSequence(script: string) { sim.exec(script); return { queued: script } },
    kick(side: 'left' | 'right' = 'right') { sim.doKick(side === 'left' ? 'L' : 'R'); return { kick: side } },
    /** Face expression: neutral | singing | smirk | shout. Returns the recorded expression;
     *  the visible face morph applies once the view wires sim.hooks.setExpression. */
    setExpression(name: string) { sim.setExpression(name); return { expression: sim.expression } },
    resetBall() { sim.hooks.resetBall?.(); return { ok: true } },
    stop() { sim.holdUntil = 0; sim.stop(); return { ok: true } },
    exec(line: string) { sim.exec(line) },
  }
  return api
}
export type DriveApi = ReturnType<typeof createDriveApi>

export function installDriveApi(sim: Sim) {
  const api = createDriveApi(sim)
  ;(window as unknown as { si01: DriveApi }).si01 = api
  return api
}
