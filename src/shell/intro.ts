import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { buildRobot } from '../view/buildRobot'

type Key = [t: number, px: number, py: number, pz: number, tx: number, ty: number, tz: number]
// Timed scenes: light sweep over the chrome legs, crane up the body to the face, title card, pull back.
const SHOTS: Key[] = [
  [0.0, 0.62, 0.3, 0.78, 0, 0.36, 0],
  [2.8, -0.5, 0.42, 0.72, 0, 0.42, 0],
  [5.8, 0.25, 1.5, 1.05, 0, 1.5, 0.02],
  // face closeup — pulled back a touch so the cap crown never crops
  [7.8, 0.18, 1.58, 0.95, 0, 1.55, 0.02],
  [9.8, 1.7, 1.3, 3.3, 0, 0.98, 0],
]
export const INTRO_END = 9.8
const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2)

export interface Intro { time: () => number; skip: () => void; seek: (t: number) => void; setActive: (on: boolean) => void }

export function startIntro(canvas: HTMLCanvasElement, cb: { onTime: (t: number) => void; onDone: () => void }): Intro {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75))
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.05
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFShadowMap
  const scene = new THREE.Scene()
  scene.background = new THREE.Color('#05070b')
  scene.fog = new THREE.Fog('#05070b', 6, 16)
  const camera = new THREE.PerspectiveCamera(32, 1, 0.03, 60)
  const pm = new THREE.PMREMGenerator(renderer)
  const env = pm.fromScene(new RoomEnvironment(), 0.04).texture
  scene.environment = env
  scene.environmentIntensity = 0.85

  const { rig, links } = buildRobot()
  rig.traverse((o) => {
    const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined
    if (m && 'envMap' in m) { m.envMap = env; if ((m.metalness ?? 0) > 0.8) m.envMapIntensity = Math.min(m.envMapIntensity ?? 1, 1.0) }
  })
  scene.add(rig)

  // stage: dark glossy floor, glowing rings
  const floor = new THREE.Mesh(new THREE.CircleGeometry(12, 96), new THREE.MeshStandardMaterial({ color: '#080b11', metalness: 0.7, roughness: 0.32, envMap: env, envMapIntensity: 0.35 }))
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor)
  const ringMat = (c: string, o: number) => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, side: THREE.DoubleSide })
  const ring1 = new THREE.Mesh(new THREE.RingGeometry(0.62, 0.635, 128), ringMat('#d9b545', 0.75)); ring1.rotation.x = -Math.PI / 2; ring1.position.y = 0.002; scene.add(ring1)
  const ring2 = new THREE.Mesh(new THREE.RingGeometry(1.02, 1.03, 128), ringMat('#4aa3ff', 0.35)); ring2.rotation.x = -Math.PI / 2; ring2.position.y = 0.002; scene.add(ring2)

  // lights: low fill, key with soft shadow, gold and blue rims, face key, moving sweep light
  scene.add(new THREE.HemisphereLight('#9fb8e8', '#140f08', 0.25))
  const key = new THREE.DirectionalLight('#fff1dc', 1.6); key.position.set(2.2, 4.2, 3); key.castShadow = true
  key.shadow.mapSize.set(1024, 1024); key.shadow.radius = 4; key.shadow.bias = -0.0004
  Object.assign(key.shadow.camera, { left: -1.5, right: 1.5, top: 2.2, bottom: -0.3 }); scene.add(key)
  const rimB = new THREE.DirectionalLight('#7fb0ff', 2.2); rimB.position.set(-3, 2.5, -3); scene.add(rimB)
  const rimG = new THREE.DirectionalLight('#ffcf70', 1.3); rimG.position.set(3, 1.6, -2.5); scene.add(rimG)
  const face = new THREE.SpotLight('#ffe9d6', 6, 4, 0.32, 0.9, 1.2); face.position.set(0.45, 1.95, 1.2); face.target.position.set(0, 1.55, 0.05)
  scene.add(face, face.target)
  const sweep = new THREE.PointLight('#ffffff', 0, 1.6, 1.4); scene.add(sweep)

  const neck = links['neck_link']
  let t = 0, last = performance.now(), active = true, done = false, raf = 0
  const p = new THREE.Vector3(), tg = new THREE.Vector3()
  const shot = (tt: number) => {
    let i = 0
    while (i < SHOTS.length - 2 && tt > SHOTS[i + 1][0]) i++
    const a = SHOTS[i], b = SHOTS[i + 1]
    const u = ease(Math.min(1, Math.max(0, (tt - a[0]) / (b[0] - a[0]))))
    p.set(a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u)
    tg.set(a[4] + (b[4] - a[4]) * u, a[5] + (b[5] - a[5]) * u, a[6] + (b[6] - a[6]) * u)
  }
  const resize = () => {
    const w = canvas.clientWidth || window.innerWidth, h = canvas.clientHeight || window.innerHeight
    renderer.setSize(w, h, false); camera.aspect = w / h
    camera.fov = w < h ? 48 : 32 // portrait phones need a wider lens
    camera.updateProjectionMatrix()
  }
  window.addEventListener('resize', resize); resize()

  const frame = () => {
    raf = 0
    if (!active) return
    const now = performance.now()
    const dt = Math.min(0.05, (now - last) / 1000); last = now
    t += dt
    if (t < INTRO_END) {
      shot(t)
      // light sweep across the legs during the first scene
      const s = Math.min(1, Math.max(0, (t - 0.3) / 2.4))
      sweep.position.set(0.55 - 1.1 * s, 0.42, 0.42)
      sweep.intensity = 4 * Math.sin(Math.PI * s)
      neck.rotation.set(-0.04 * Math.min(1, Math.max(0, (t - 5) / 2)), 0.08 * Math.sin(t * 0.4), 0)
    } else {
      if (!done) { done = true; cb.onDone() }
      // idle: slow orbit on the landing page
      const a = (t - INTRO_END) * 0.12
      const portrait = camera.aspect < 1
      const r = portrait ? 4.6 : 4.0
      // aim a touch higher than before so the cap crown stays in frame, while the
      // robot still sits in the upper part of the frame, above the module buttons
      p.set(Math.sin(a + 0.48) * r, portrait ? 1.1 : 1.25, Math.cos(a + 0.48) * r); tg.set(0, portrait ? 0.45 : 0.72, 0)
      sweep.intensity = 0
      neck.rotation.set(0, 0.1 * Math.sin(t * 0.5), 0)
    }
    ring1.rotation.z = t * 0.15
    camera.position.copy(p); camera.lookAt(tg)
    renderer.render(scene, camera)
    cb.onTime(t)
    raf = requestAnimationFrame(frame)
  }
  raf = requestAnimationFrame(frame)
  return {
    time: () => t,
    skip: () => { if (t < INTRO_END) t = INTRO_END },
    seek: (tt: number) => { t = tt },
    setActive: (on) => { active = on; last = performance.now(); if (on && !raf) raf = requestAnimationFrame(frame) },
  }
}
