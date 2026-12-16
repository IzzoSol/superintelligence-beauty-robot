import { DOFS, DOF_BY_NAME, clampDof, resolveDof } from './joints'
import { gaitFrame, kickFrame, KICK_DURATION, cadence, smooth, critDamp, RUN_MAX_VX, type Frame } from './gait'
import { POSES, SEQUENCES, PRESET_NAMES, type Joints, type SeqKey } from './poses'

export type Mode = 'DAMP' | 'STAND' | 'MOVE'
/** Face expressions the sim can trigger. The values live in the view (src/view/si01Parts.ts
 *  EXPRESSIONS); this list is only the names, kept in sync with it. The view wires the actual
 *  face morph via sim.hooks.setExpression — until then the command still records state + logs. */
export const EXPRESSION_NAMES = ['neutral', 'singing', 'smirk', 'shout']
export interface LogLine { id: number; kind: 'in' | 'out' | 'err' | 'info'; text: string }
export interface Keyframe { t: number; joints: Joints; rootY: number; rootZ: number }
export interface Timeline { keys: Keyframe[]; playing: boolean; loop: boolean; time: number }

interface Action {
  label: string
  start?: () => void
  /** returns done; may set sim.cmd */
  step: (dt: number) => boolean
}

const MAX_VX = 0.4
const MAX_YAW = 0.8
const zeroJoints = (): Joints => Object.fromEntries(DOFS.map((d) => [d.name, 0]))
const lerp = (a: number, b: number, t: number) => a + (b - a) * t

/** Kinematic simulation core. No rendering and no physics in here; the scene reads `out` and `base` every frame. */
export class Sim {
  mode: Mode = 'STAND'
  target: Joints = zeroJoints() // pose layer (sliders, presets, timeline)
  out: Joints = zeroJoints() // final joint angles (deg) after gait/kick layers
  targetRoot = { y: 0, z: 0 }
  root = { y: 0, z: 0, sx: 0, yaw: 0 } // final pelvis offsets
  base = { x: 0, z: 0, heading: 0 }
  vx = 0
  vyaw = 0
  cmd = { vx: 0, vyaw: 0 }
  drive: { vx: number; vyaw: number } | null = null // held keys / on-screen pad
  holdUntil = 0 // ms timestamp: a timed external velocity command (api/bridge) stays active until then
  gaitW = 0
  gaitWVel = 0 // critically damped gait-weight velocity (see critDamp in gait.ts)
  run = false // run mode: raises the speed cap to RUN_MAX_VX and blends in the run cycle
  runW = 0 // 0..1 blend weight for the run cycle; ramps so walk <-> run never snaps
  runWVel = 0
  accel = { x: 0, yaw: 0 } // jerk-limited acceleration state, so speed changes ease in/out
  phase = 0
  com: [number, number] = [0, 0]
  queue: Action[] = []
  kick: { t: number; side: 'L' | 'R' } | null = null
  tween: { from: Joints; to: Joints; fy: number; ty: number; fz: number; tz: number; t: number; dur: number } | null = null
  timeline: Timeline = { keys: [], playing: false, loop: false, time: 0 }
  log: LogLine[] = []
  selected: string | null = null
  odo = { dist: 0, yaw: 0 } // accumulated travel, for walk/turn commands
  expression = 'neutral' // face expression state (neutral | singing | smirk | shout)
  hooks: { resetBall?: () => void; resetRobot?: () => void; setExpression?: (name: string) => boolean } = {}
  private logId = 0
  private listeners = new Set<() => void>()
  private version = 0
  private lastNotify = 0

  // ---- subscription (UI) ----
  subscribe = (fn: () => void) => { this.listeners.add(fn); return () => this.listeners.delete(fn) }
  getVersion = () => this.version
  notify() { this.version++; this.listeners.forEach((f) => f()) }

  say(kind: LogLine['kind'], text: string) {
    this.log.push({ id: ++this.logId, kind, text })
    if (this.log.length > 200) this.log.shift()
    this.notify()
  }

  // ---- joint / pose control ----
  setJoint(name: string, deg: number) {
    const d = DOF_BY_NAME[name]
    if (!d) return false
    this.tween = null
    this.target[name] = clampDof(name, deg)
    return true
  }
  setRoot(y: number, z: number) { this.targetRoot = { y, z } }

  tweenTo(to: Joints, rootY = 0, rootZ = 0, dur = 0.9) {
    const full = zeroJoints()
    for (const k in to) full[k] = clampDof(k, to[k])
    this.tween = { from: { ...this.target }, to: full, fy: this.targetRoot.y, ty: rootY, fz: this.targetRoot.z, tz: rootZ, t: 0, dur }
  }

  private requireActive(): boolean {
    if (this.mode === 'DAMP') { this.say('err', 'robot is in DAMP: run `stand` first'); return false }
    if (this.mode === 'STAND') { this.mode = 'MOVE'; this.say('info', 'mode STAND -> MOVE') }
    return true
  }

  stand() { this.mode = 'STAND'; this.stop(false); this.tweenTo({}, 0, 0, 0.8); this.say('out', 'STAND: holding the standing pose') }
  balance() { if (this.mode === 'DAMP') { this.say('err', 'robot is in DAMP: run `stand` first'); return } this.stop(false); this.mode = 'MOVE'; this.holdUntil = 0; this.say('out', 'MOVE: balancing in place (simulated)') }
  damp() {
    this.stop(false); this.mode = 'DAMP'
    this.tweenTo({ Neck_Pitch: -25, Waist_Pitch: 12, L_Shoulder_Roll: 6, R_Shoulder_Roll: 6, L_Elbow: 12, R_Elbow: 12, L_Knee: 4, R_Knee: 4 }, 0, 0, 1.2)
    this.say('out', 'DAMP: joints released (simulated)')
  }

  stop(announce = true) {
    this.queue = []; this.kick = null; this.drive = null; this.cmd = { vx: 0, vyaw: 0 }; this.timeline.playing = false
    if (announce) this.say('out', 'stopped')
  }

  enqueue(a: Action) { this.queue.push(a); this.notify() }

  pose(name: string) {
    const key = name.toLowerCase()
    if (!PRESET_NAMES.includes(key)) { this.say('err', `unknown pose "${name}" (${PRESET_NAMES.join(', ')})`); return }
    if (this.mode === 'DAMP') { this.say('err', 'robot is in DAMP: run `stand` first'); return }
    this.timeline.playing = false
    const seq = SEQUENCES[key]
    if (seq) { this.enqueue(this.seqAction(key, seq)); return }
    const p = POSES[key]
    let t = 0
    this.enqueue({ label: `pose ${key}`, start: () => this.tweenTo(p.joints, p.rootY ?? 0, p.rootZ ?? 0, 0.9), step: (dt) => ((t += dt) >= 0.95) })
  }

  private seqAction(label: string, seq: SeqKey[]): Action {
    let t = 0
    const dur = seq[seq.length - 1].t
    return {
      label: `pose ${label}`,
      step: (dt) => {
        t += dt
        this.tween = null
        const i = Math.max(0, seq.findIndex((k) => k.t >= Math.min(t, dur)) - 1)
        const a = seq[i], b = seq[Math.min(i + 1, seq.length - 1)]
        const u = b.t > a.t ? smooth((Math.min(t, dur) - a.t) / (b.t - a.t)) : 1
        for (const d of DOFS) this.target[d.name] = lerp(a.joints[d.name] ?? 0, b.joints[d.name] ?? 0, u)
        return t >= dur
      },
    }
  }

  setJoints(map: Joints, duration = 0.8) {
    const to = { ...this.target }
    for (const k in map) { if (!DOF_BY_NAME[k]) { this.say('err', `unknown joint ${k}`); return } to[k] = map[k] }
    this.tweenTo(to, this.targetRoot.y, this.targetRoot.z, duration)
  }

  /** Run mode on/off. The speed cap rises to RUN_MAX_VX only while run is on; the run cycle
   *  itself blends in over ~0.25 s via runW, and velocity eases at the normal 1.2 m/s^2, so
   *  toggling run mid-stride never snaps. The dead-man and clamps still apply. */
  setRun(on: boolean) {
    if (this.run === on) return
    this.run = on
    if (!on) { // ease back under the walk cap instead of cutting speed
      if (this.drive) this.drive.vx = Math.max(-MAX_VX, Math.min(MAX_VX, this.drive.vx))
      this.cmd.vx = Math.max(-MAX_VX, Math.min(MAX_VX, this.cmd.vx))
    }
    this.say('out', on ? `RUN on: speed cap ${RUN_MAX_VX} m/s, running gait` : 'RUN off: speed cap 0.4 m/s, walking gait')
    this.notify()
  }

  /** Face expression: validates the name, records it, and drives the face through the view
   *  hook (the view assigns sim.hooks.setExpression = setExpression from si01Parts.ts; without
   *  the hook the state + log still work, so the command is safe to call headless). */
  setExpression(name: string): boolean {
    const n = String(name ?? '').toLowerCase()
    if (!EXPRESSION_NAMES.includes(n)) { this.say('err', `unknown expression "${name}" (${EXPRESSION_NAMES.join(', ')})`); return false }
    this.expression = n
    this.hooks.setExpression?.(n)
    this.say('out', `expression: ${n}`)
    this.notify()
    return true
  }

  walk(meters: number) {
    if (!this.requireActive()) return
    let start = 0
    this.enqueue({
      label: `walk ${meters.toFixed(2)} m`,
      start: () => { start = this.odo.dist },
      step: () => {
        const rem = Math.abs(meters) - Math.abs(this.odo.dist - start) * 1
        this.cmd.vx = Math.sign(meters) * MAX_VX * Math.min(1, rem / 0.22 + 0.12)
        this.cmd.vyaw = 0
        if (rem <= 0.012) { this.cmd.vx = 0; return true }
        return false
      },
    })
  }
  /** Run a distance at the run cap (requires run mode; use `walk` for walking).
   *  Named runDistance (not `run`): the `run` name is already the run-mode flag field. */
  runDistance(meters: number) {
    if (!this.requireActive()) return
    if (!this.run) { this.say('err', 'run mode is off: turn Run on first, then `run <m>`'); return }
    let start = 0
    this.enqueue({
      label: `run ${meters.toFixed(2)} m`,
      start: () => { start = this.odo.dist },
      step: () => {
        const rem = Math.abs(meters) - Math.abs(this.odo.dist - start) * 1
        // Approach ramp is 1.2 m, not 0.5 m: stopping from 1.6 m/s at the 1.2 m/s^2 accel
        // limit takes 1.07 m, so the old 0.5 m ramp blew through the target at ~1.2 m/s and
        // coasted 0.6 m past it. The ramp keeps commanded speed under sqrt(2*a*rem) throughout.
        this.cmd.vx = Math.sign(meters) * RUN_MAX_VX * Math.min(1, rem / 1.2 + 0.05)
        this.cmd.vyaw = 0
        if (rem <= 0.012) { this.cmd.vx = 0; return true }
        return false
      },
    })
  }
  turn(deg: number) {
    if (!this.requireActive()) return
    let start = 0
    const total = Math.abs(deg) * Math.PI / 180
    this.enqueue({
      label: `turn ${deg.toFixed(0)} deg`,
      start: () => { start = this.odo.yaw },
      step: () => {
        const rem = total - Math.abs(this.odo.yaw - start)
        this.cmd.vx = 0
        this.cmd.vyaw = Math.sign(deg) * MAX_YAW * Math.min(1, rem / 0.35 + 0.12)
        if (rem <= 0.01) { this.cmd.vyaw = 0; return true }
        return false
      },
    })
  }
  wait(sec: number) { let t = 0; this.enqueue({ label: `wait ${sec}s`, step: (dt) => ((t += dt) >= sec) }) }
  doKick(side: 'L' | 'R') {
    if (!this.requireActive()) return
    let started = false
    this.enqueue({
      label: `kick ${side === 'L' ? 'left' : 'right'}`,
      step: (dt) => {
        this.cmd.vx = 0; this.cmd.vyaw = 0
        if (!started) {
          // wait until any walk has settled, then start the kick
          if (Math.abs(this.vx) > 0.02 || Math.abs(this.vyaw) > 0.02 || this.gaitW > 0.05) return false
          started = true
          this.kick = { t: 0, side }
          this.say('info', 'kick: weight shift onto the plant leg')
          return false
        }
        if (!this.kick) return true
        this.kick.t += dt
        if (this.kick.t >= KICK_DURATION) { this.kick = null; return true }
        return false
      },
    })
  }

  /** Held-key / pad driving: -1..1 forward and turn. The forward cap is RUN_MAX_VX in run mode, 0.4 m/s otherwise. */
  setDrive(f: number, turn: number) {
    if (f === 0 && turn === 0) { if (this.drive) { this.drive = null } return }
    if (this.mode === 'DAMP') return
    if (this.mode === 'STAND') { this.mode = 'MOVE'; this.say('info', 'mode STAND -> MOVE') }
    if (!this.drive) { this.queue = []; this.kick = null; this.timeline.playing = false }
    this.drive = { vx: f * (this.run ? RUN_MAX_VX : MAX_VX), vyaw: turn * MAX_YAW }
  }

  // ---- timeline ----
  addKeyframe(time?: number) {
    const last = this.timeline.keys.length ? this.timeline.keys[this.timeline.keys.length - 1].t : -1
    const t = time ?? (last < 0 ? 0 : last + 1)
    this.timeline.keys.push({ t, joints: { ...this.target }, rootY: this.targetRoot.y, rootZ: this.targetRoot.z })
    this.timeline.keys.sort((a, b) => a.t - b.t)
    this.say('out', `keyframe added at ${t.toFixed(2)} s (${this.timeline.keys.length} total)`)
  }
  playTimeline() {
    if (this.timeline.keys.length < 2) { this.say('err', 'timeline needs at least 2 keyframes'); return }
    if (this.mode === 'DAMP') { this.say('err', 'robot is in DAMP: run `stand` first'); return }
    this.tween = null; this.timeline.time = 0; this.timeline.playing = true; this.say('out', 'timeline playing')
    this.notify()
  }
  exportTimeline() { return JSON.stringify({ format: 'si01-drive-timeline', version: 1, loop: this.timeline.loop, keys: this.timeline.keys }, null, 2) }
  importTimeline(text: string) {
    try {
      const j = JSON.parse(text)
      if (j.format !== 'si01-drive-timeline' || !Array.isArray(j.keys)) throw new Error('not a si01-drive-timeline file')
      this.timeline.keys = j.keys.map((k: Keyframe) => ({ t: +k.t, joints: k.joints ?? {}, rootY: k.rootY ?? 0, rootZ: k.rootZ ?? 0 })).sort((a: Keyframe, b: Keyframe) => a.t - b.t)
      this.timeline.loop = !!j.loop
      this.say('out', `timeline imported (${this.timeline.keys.length} keyframes)`)
    } catch (e) { this.say('err', `import failed: ${(e as Error).message}`) }
  }

  // ---- frame update ----
  update(dt: number) {
    dt = Math.min(dt, 0.05)
    // pose layer: timeline playback or tween
    const tl = this.timeline
    if (tl.playing && tl.keys.length > 1) {
      tl.time += dt
      const end = tl.keys[tl.keys.length - 1].t
      if (tl.time > end) { if (tl.loop && end > 0) tl.time %= end; else { tl.time = end; tl.playing = false; this.say('info', 'timeline finished') } }
      const k = tl.keys; let i = 0
      while (i < k.length - 2 && tl.time > k[i + 1].t) i++
      const a = k[i], b = k[i + 1]
      const u = b.t > a.t ? smooth((tl.time - a.t) / (b.t - a.t)) : 1
      for (const d of DOFS) this.target[d.name] = lerp(a.joints[d.name] ?? 0, b.joints[d.name] ?? 0, u)
      this.targetRoot = { y: lerp(a.rootY, b.rootY, u), z: lerp(a.rootZ, b.rootZ, u) }
    } else if (this.tween) {
      const tw = this.tween
      tw.t += dt
      const u = smooth(tw.t / tw.dur)
      for (const d of DOFS) this.target[d.name] = lerp(tw.from[d.name] ?? 0, tw.to[d.name] ?? 0, u)
      this.targetRoot = { y: lerp(tw.fy, tw.ty, u), z: lerp(tw.fz, tw.tz, u) }
      if (tw.t >= tw.dur) this.tween = null
    }

    // action queue
    const act = this.queue[0]
    if (act && !this.drive) {
      if (act.start) { act.start(); act.start = undefined }
      if (act.step(dt)) { this.queue.shift(); this.say('info', `done: ${act.label}`); if (!this.queue.length) { this.cmd = { vx: 0, vyaw: 0 } } }
    }
    if (this.holdUntil && performance.now() > this.holdUntil) { this.holdUntil = 0; this.cmd = { vx: 0, vyaw: 0 } }
    const want = this.drive ?? this.cmd
    // Jerk-limited velocity: acceleration itself ramps (8 m/s^3, 20 rad/s^3) instead of switching
    // on/off in one frame, so stride length S = vx / 2f and every joint driven by it ease through
    // start/stop and the run-cap cut instead of kinking. Peak accel is unchanged (1.2 / 3).
    const jerk = (cur: number, vel: number, target: number, aMax: number, jMax: number) => {
      const wantA = Math.max(-aMax, Math.min(aMax, (target - vel) / Math.max(dt, 1e-4)))
      return cur + Math.max(-jMax * dt, Math.min(jMax * dt, wantA - cur))
    }
    this.accel.x = jerk(this.accel.x, this.vx, want.vx, 1.2, 8)
    this.accel.yaw = jerk(this.accel.yaw, this.vyaw, want.vyaw, 3, 20)
    this.vx += this.accel.x * dt
    this.vyaw += this.accel.yaw * dt
    if (Math.abs(want.vx - this.vx) < 0.002) { this.vx = want.vx; this.accel.x = 0 }
    if (Math.abs(want.vyaw - this.vyaw) < 0.002) { this.vyaw = want.vyaw; this.accel.yaw = 0 }

    // base motion
    this.base.heading += this.vyaw * dt
    const dx = this.vx * dt
    this.base.x += Math.sin(this.base.heading) * dx
    this.base.z += Math.cos(this.base.heading) * dx
    this.odo.dist += dx
    this.odo.yaw += this.vyaw * dt

    // gait weight and phase (run weight ramps alongside, so walk <-> run blends instead of snapping)
    const g = Math.abs(this.vx) + 0.25 * Math.abs(this.vyaw)
    const moving = g > 0.015 && !this.kick
    ;[this.gaitW, this.gaitWVel] = critDamp(this.gaitW, this.gaitWVel, moving ? 1 : 0, moving ? 7 : 9, dt)
    this.gaitW = Math.min(1, Math.max(0, this.gaitW))
    // The run cycle engages only once she is actually moving fast: below ~0.45 m/s run mode
    // is still a walk (fast tiny steps at 1.9 Hz look wrong), and the gate ramps 0.45 -> 0.8 m/s
    // so walk <-> run blends instead of snapping. Velocity still eases at 1.2 m/s^2.
    const runTarget = this.run && moving ? smooth((Math.abs(this.vx) - 0.45) / 0.35) : 0
    ;[this.runW, this.runWVel] = critDamp(this.runW, this.runWVel, runTarget, 6, dt)
    this.runW = Math.min(1, Math.max(0, this.runW))
    // keep the last phase when the gait stops: restarting mid-cycle would snap the legs
    if (this.gaitW > 0) this.phase = (this.phase + (cadence(this.vx, false) * (1 - this.runW) + cadence(this.vx, true) * this.runW) * dt) % 1

    // compose output
    let frame: Frame | null = null
    let weight = 0
    if (this.kick) { frame = kickFrame(this.kick.t, this.kick.side); weight = 1 }
    else if (this.gaitW > 0) { frame = gaitFrame(this.phase, this.vx, this.gaitW, this.vyaw, this.runW); weight = this.gaitW }
    const out = this.out
    for (const d of DOFS) out[d.name] = this.target[d.name]
    let ry = this.targetRoot.y, rz = this.targetRoot.z, sx = 0, yaw = 0
    this.com = [0, 0]
    if (frame) {
      for (const k in frame.dofs) out[k] = lerp(out[k], frame.dofs[k], weight)
      for (const k in frame.add) out[k] += frame.add[k] * weight
      ry += frame.dy * weight; sx = frame.sx * weight; yaw = frame.yaw * weight
      this.com = [frame.com[0] * weight, frame.com[1]]
    }
    for (const d of DOFS) out[d.name] = Math.min(d.max, Math.max(d.min, out[d.name]))
    this.root = { y: ry, z: rz, sx, yaw }

    const now = performance.now()
    if (now - this.lastNotify > 120) { this.lastNotify = now; this.notify() }
  }

  // ---- console ----
  exec(line: string) {
    for (const part of line.split(';')) {
      const s = part.trim()
      if (!s) continue
      this.say('in', s)
      try { this.run1(s) } catch (e) { this.say('err', (e as Error).message) }
    }
  }

  private run1(s: string) {
    const [cmdRaw, ...args] = s.split(/\s+/)
    const cmd = cmdRaw.toLowerCase()
    const num = (v: string | undefined, name: string) => {
      const n = Number(v)
      if (v === undefined || !Number.isFinite(n)) throw new Error(`${name} must be a number`)
      return n
    }
    switch (cmd) {
      case 'help':
        this.say('out', 'pose <stand|wave|sit|bow> · joint <name> <deg> · joints · walk [forward|back] <m> · run <m> (run mode on) · turn <left|right> <deg> · kick [left|right] · expression <neutral|singing|smirk|shout> · stop · stand · balance · damp · runmode on|off · wait <s> · key [t] · play · pause · loop on|off · timeline clear · reset [ball|all] · state')
        return
      case 'expression': if (!args[0]) throw new Error('usage: expression <neutral|singing|smirk|shout>'); this.setExpression(args[0]); return
      case 'run': {
        let dir = 1
        let a = args
        if (/^(back|backward|backwards|reverse)$/i.test(a[0] ?? '')) { dir = -1; a = a.slice(1) } else if (/^(forward|forwards|fwd)$/i.test(a[0] ?? '')) a = a.slice(1)
        const m = num(a[0], 'distance (m)')
        if (Math.abs(m) > 20) throw new Error('distance limited to 20 m')
        this.runDistance(dir * m)
        return
      }
      case 'runmode': this.setRun((args[0] ?? 'on').toLowerCase() !== 'off'); return
      case 'pose': if (!args[0]) throw new Error('usage: pose <name>'); this.pose(args[0]); return
      case 'joint': {
        const d = resolveDof(args[0] ?? '')
        if (!d) throw new Error(`unknown joint "${args[0] ?? ''}" (try \`joints\`)`)
        if (this.mode === 'DAMP') throw new Error('robot is in DAMP: run `stand` first')
        const v = num(args[1], 'angle')
        const c = clampDof(d.name, v)
        this.setJoint(d.name, v)
        this.say('out', `${d.name} = ${c.toFixed(1)} deg${c !== v ? ` (clamped from ${v}; limit ${d.min}..${d.max})` : ''}`)
        return
      }
      case 'joints': this.say('out', DOFS.map((d) => `${d.name} [${d.min}..${d.max}]`).join('  ')); return
      case 'walk': {
        let dir = 1
        let a = args
        if (/^(back|backward|backwards|reverse)$/i.test(a[0] ?? '')) { dir = -1; a = a.slice(1) } else if (/^(forward|forwards|fwd)$/i.test(a[0] ?? '')) a = a.slice(1)
        const m = num(a[0], 'distance (m)')
        if (Math.abs(m) > 20) throw new Error('distance limited to 20 m')
        this.walk(dir * m)
        return
      }
      case 'turn': {
        const w = (args[0] ?? '').toLowerCase()
        if (w !== 'left' && w !== 'right') throw new Error('usage: turn <left|right> <deg>')
        const deg = num(args[1], 'angle')
        this.turn(w === 'left' ? deg : -deg)
        return
      }
      case 'kick': {
        const w = (args[0] ?? 'right').toLowerCase()
        if (w !== 'left' && w !== 'right') throw new Error('usage: kick [left|right]')
        this.doKick(w === 'left' ? 'L' : 'R')
        return
      }
      case 'stop': this.stop(); return
      case 'stand': this.stand(); return
      case 'balance': this.balance(); return
      case 'damp': this.damp(); return
      case 'wait': this.wait(num(args[0], 'seconds')); return
      case 'key': this.addKeyframe(args[0] !== undefined ? num(args[0], 'time') : undefined); return
      case 'play': this.playTimeline(); return
      case 'pause': this.timeline.playing = false; this.say('out', 'timeline paused'); return
      case 'loop': this.timeline.loop = (args[0] ?? 'on').toLowerCase() !== 'off'; this.say('out', `loop ${this.timeline.loop ? 'on' : 'off'}`); return
      case 'timeline': if (args[0] === 'clear') { this.timeline.keys = []; this.timeline.playing = false; this.say('out', 'timeline cleared') } else throw new Error('usage: timeline clear'); return
      case 'reset': {
        const what = (args[0] ?? '').toLowerCase()
        if (what === 'ball') { this.hooks.resetBall?.(); this.say('out', 'ball reset'); return }
        this.stop(false); this.kick = null
        this.mode = 'STAND'
        this.tweenTo({}, 0, 0, 0.6)
        if (what === 'all') { this.base = { x: 0, z: 0, heading: 0 }; this.vx = this.vyaw = 0; this.hooks.resetRobot?.(); this.hooks.resetBall?.() }
        this.say('out', what === 'all' ? 'reset: robot, pose and ball' : 'reset: standing pose')
        return
      }
      case 'state': {
        const b = this.base
        this.say('out', `mode ${this.mode} · expression ${this.expression} · x ${b.x.toFixed(2)} m, z ${b.z.toFixed(2)} m, heading ${(b.heading * 180 / Math.PI).toFixed(0)} deg · v ${this.vx.toFixed(2)} m/s`)
        return
      }
      default: throw new Error(`unknown command "${cmd}" (try \`help\`)`)
    }
  }

  describeAction() { return this.drive ? (this.run && Math.abs(this.vx) > 0.5 ? 'running' : 'driving') : this.kick ? `kick ${this.kick.side === 'L' ? 'left' : 'right'}` : this.queue[0]?.label ?? (this.timeline.playing ? 'timeline' : 'idle') }
}

export const sim = new Sim()
