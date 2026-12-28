import RAPIER from '@dimforge/rapier3d-compat'
import * as THREE from 'three'
import { registry } from '../view/registry'

export const BALL_R = 0.11
// Where the ball is placed in the robot's frame (x left, z forward) by "reset ball".
export const BALL_LOCAL = new THREE.Vector3(-0.09, BALL_R, 0.5)

interface Kin { body: RAPIER.RigidBody; obj: string }

export class PhysicsWorld {
  world: RAPIER.World
  ball: RAPIER.RigidBody
  kin: Kin[] = []
  private acc = 0
  private tmpS = new THREE.Vector3()

  static async create() { await RAPIER.init(); return new PhysicsWorld() }

  constructor() {
    const w = new RAPIER.World({ x: 0, y: -9.81, z: 0 })
    w.timestep = 1 / 120
    this.world = w
    const ground = w.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(0, -0.5, 0))
    w.createCollider(RAPIER.ColliderDesc.cuboid(60, 0.5, 60).setFriction(0.8).setRestitution(0.35), ground)
    this.ball = w.createRigidBody(
      RAPIER.RigidBodyDesc.dynamic().setTranslation(0, BALL_R, 0.6).setCcdEnabled(true).setLinearDamping(0.18).setAngularDamping(0.25),
    )
    w.createCollider(RAPIER.ColliderDesc.ball(BALL_R).setDensity(77).setRestitution(0.6).setFriction(0.6), this.ball)
    const mk = (name: string, hx: number, hy: number, hz: number) => {
      const b = w.createRigidBody(RAPIER.RigidBodyDesc.kinematicPositionBased())
      w.createCollider(RAPIER.ColliderDesc.cuboid(hx, hy, hz).setFriction(0.6).setRestitution(0.3), b)
      this.kin.push({ body: b, obj: name })
    }
    mk('foot_L', 0.045, 0.05, 0.14); mk('foot_R', 0.045, 0.05, 0.14)
    mk('shin_L', 0.05, 0.15, 0.05); mk('shin_R', 0.05, 0.15, 0.05)
  }

  resetBall() {
    const rig = registry.rig
    const p = BALL_LOCAL.clone()
    if (rig) { rig.updateMatrixWorld(true); p.applyMatrix4(rig.matrixWorld) }
    // A non-finite rig pose must not strand the ball at NaN: the escape
    // check below can never trip on NaN comparisons.
    if (!Number.isFinite(p.x) || !Number.isFinite(p.z)) p.copy(BALL_LOCAL)
    p.y = BALL_R
    this.ball.setTranslation({ x: p.x, y: p.y, z: p.z }, true)
    this.ball.setLinvel({ x: 0, y: 0, z: 0 }, true)
    this.ball.setAngvel({ x: 0, y: 0, z: 0 }, true)
    this.ball.setRotation({ x: 0, y: 0, z: 0, w: 1 }, true)
  }

  private prev = new Map<string, { p: THREE.Vector3; q: THREE.Quaternion }>()
  private qa = new THREE.Quaternion()
  private pa = new THREE.Vector3()

  step(dt: number) {
    // Reject non-finite/non-positive dt (the capture hook takes a caller
    // dt): one NaN would poison the accumulator and freeze physics for
    // the rest of the session; a negative dt would bank frozen time.
    if (!Number.isFinite(dt) || dt <= 0) return
    if (!Number.isFinite(this.acc) || this.acc < 0) this.acc = 0
    registry.rig?.updateMatrixWorld(true)
    this.acc += Math.min(dt, 0.05)
    const h = this.world.timestep
    const n = Math.min(8, Math.floor(this.acc / h))
    this.acc -= n * h
    // current poses of the animated feet/shins
    const cur: { k: Kin; p: THREE.Vector3; q: THREE.Quaternion }[] = []
    for (const k of this.kin) {
      const o = registry.proxies[k.obj]
      if (!o) continue
      o.updateWorldMatrix(true, false)
      const p = new THREE.Vector3(), q = new THREE.Quaternion()
      o.matrixWorld.decompose(p, q, this.tmpS)
      // Never feed a non-finite pose into Rapier: it would poison the
      // kinematic body (and contacts) with no way back.
      if (![p.x, p.y, p.z, q.x, q.y, q.z, q.w].every(Number.isFinite)) continue
      cur.push({ k, p, q })
      if (!this.prev.has(k.obj)) {
        this.prev.set(k.obj, { p: p.clone(), q: q.clone() })
        k.body.setTranslation(p, true); k.body.setRotation(q, true)
      }
    }
    // spread the frame's motion over the sub-steps so contact velocities are right
    for (let i = 1; i <= n; i++) {
      for (const c of cur) {
        const pv = this.prev.get(c.k.obj)!
        this.pa.copy(pv.p).lerp(c.p, i / n)
        this.qa.copy(pv.q).slerp(c.q, i / n)
        c.k.body.setNextKinematicTranslation(this.pa)
        c.k.body.setNextKinematicRotation(this.qa)
      }
      this.world.step()
    }
    if (n > 0) for (const c of cur) this.prev.set(c.k.obj, { p: c.p, q: c.q })
    const p = this.ball.translation()
    if (!Number.isFinite(p.x) || !Number.isFinite(p.y) || !Number.isFinite(p.z) || Math.abs(p.x) > 55 || Math.abs(p.z) > 55 || p.y < -2) this.resetBall()
  }

  ballPose() { const t = this.ball.translation(), r = this.ball.rotation(); return { t, r } }
}
