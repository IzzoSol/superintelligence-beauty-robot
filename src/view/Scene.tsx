import { useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { RobotModel } from './RobotModel'
import { registry } from './registry'
import { setExpression } from './si01Parts'
import { sim } from '../sim/sim'
import { PhysicsWorld, BALL_R } from '../sim/physics'

export const viewOpts = { follow: true, com: true }
const CAPTURE = new URLSearchParams(location.search).has('capture')
const NO_BALL = new URLSearchParams(location.search).has('noball')

function ballTexture() {
  const c = document.createElement('canvas')
  c.width = 256; c.height = 128
  const g = c.getContext('2d')!
  g.fillStyle = '#f5f5f2'; g.fillRect(0, 0, 256, 128)
  g.fillStyle = '#17181c'
  const pts: [number, number][] = [[32, 30], [96, 90], [160, 36], [224, 92], [64, 118], [192, 10], [128, 62]]
  for (const [x, y] of pts) {
    g.beginPath()
    for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2 - Math.PI / 2; g.lineTo(x + Math.cos(a) * 17, y + Math.sin(a) * 17) }
    g.closePath(); g.fill()
  }
  const t = new THREE.CanvasTexture(c)
  t.colorSpace = THREE.SRGBColorSpace
  return t
}

function World() {
  const { gl, scene, camera, controls, advance } = useThree((s) => ({ gl: s.gl, scene: s.scene, camera: s.camera, controls: s.controls as unknown as { target: THREE.Vector3; update: () => void } | null, advance: s.advance }))
  const phys = useRef<PhysicsWorld | null>(null)
  const ballMesh = useRef<THREE.Mesh>(null)
  const last = useRef(new THREE.Vector3())
  const tex = useMemo(ballTexture, [])
  const capDt = useRef(1 / 30)

  useEffect(() => {
    const pm = new THREE.PMREMGenerator(gl)
    const env = pm.fromScene(new RoomEnvironment(), 0.04)
    scene.environment = env.texture
    scene.environmentIntensity = 1.0
    // the ported materials carry their own envMapIntensity, which only applies to a per-material envMap
    registry.rig?.traverse((o) => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (m && 'envMap' in m) { m.envMap = env.texture; m.needsUpdate = true } })
    return () => { env.dispose(); pm.dispose() }
  }, [gl, scene])

  useEffect(() => {
    let alive = true
    // Face expressions: the sim's `expression` command morphs the face through this hook.
    sim.hooks.setExpression = setExpression
    PhysicsWorld.create().then((p) => {
      if (!alive) return
      phys.current = p
      p.resetBall()
      sim.hooks.resetBall = () => p.resetBall()
      sim.hooks.resetRobot = () => {}
      sim.say('info', 'physics ready: ball and kinematic colliders on the feet and shins')
    })
    return () => { alive = false }
  }, [])

  useEffect(() => {
    // deterministic stepping for recording: ?capture=1 disables the render loop
    ;(window as unknown as Record<string, unknown>).__si01Frame = (dt: number) => { capDt.current = dt; advance(performance.now()) }
    ;(window as unknown as Record<string, unknown>).__si01Debug = () => { const o = registry.proxies['foot_R']; const v = new THREE.Vector3(); o?.getWorldPosition(v); const bp = phys.current?.ball.translation(); return { foot: [v.x, v.y, v.z], ball: bp ? [bp.x, bp.y, bp.z] : null } }
    ;(window as unknown as Record<string, unknown>).__si01Cam = (p: number[], t: number[]) => {
      camera.position.set(p[0], p[1], p[2])
      if (controls) { controls.target.set(t[0], t[1], t[2]); controls.update() } else camera.lookAt(t[0], t[1], t[2])
      last.current.set(registry.rig?.position.x ?? 0, 0, registry.rig?.position.z ?? 0)
    }
  }, [advance, camera, controls])

  useFrame((_, delta) => {
    const dt = CAPTURE ? capDt.current : delta
    sim.update(dt)
    registry.apply()
    if (registry.comMarker) registry.comMarker.visible = viewOpts.com
    const p = phys.current
    if (p) {
      p.step(dt)
      const b = p.ballPose()
      const m = ballMesh.current
      if (m) { m.position.set(b.t.x, b.t.y, b.t.z); m.quaternion.set(b.r.x, b.r.y, b.r.z, b.r.w) }
    }
    // follow the robot with the orbit camera
    const rig = registry.rig
    if (rig && controls) {
      const cur = new THREE.Vector3(rig.position.x, 0, rig.position.z)
      if (viewOpts.follow) {
        const d = cur.clone().sub(last.current)
        camera.position.add(d); controls.target.add(d)
      }
      last.current.copy(cur)
    }
  })
  return (
    <mesh ref={ballMesh} castShadow visible={!NO_BALL}>
      <sphereGeometry args={[BALL_R, 32, 20]} />
      <meshStandardMaterial map={tex} roughness={0.55} metalness={0.0} />
    </mesh>
  )
}

function Floor() {
  return (
    <group>
      <mesh rotation-x={-Math.PI / 2} receiveShadow>
        <planeGeometry args={[120, 120]} />
        <meshStandardMaterial color="#0d1219" roughness={0.9} metalness={0.1} />
      </mesh>
      <gridHelper args={[60, 60, '#2e5f8f', '#1a2b3d']} position={[0, 0.002, 0]} />
      <gridHelper args={[60, 12, '#3d7fc0', '#3d7fc0']} position={[0, 0.003, 0]} />
    </group>
  )
}

export function Viewport({ light }: { light: boolean }) {
  const [ready] = useState(true)
  return (
    <Canvas
      shadows="soft"
      frameloop={CAPTURE ? 'never' : 'always'}
      camera={{ position: [2.5, 1.5, 3.2], fov: 38, near: 0.05, far: 200 }}
      gl={{ antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.04 }}
      dpr={[1, 2]}
      onPointerMissed={() => { sim.selected = null; sim.notify() }}
    >
      <color attach="background" args={[light ? '#dfe6ee' : '#070b11']} />
      <fog attach="fog" args={[light ? '#dfe6ee' : '#070b11', 12, 45]} />
      <hemisphereLight args={['#bcd4ff', '#1a1f28', 0.35]} />
      {/* key light with soft shadows, cool rim light from behind */}
      <directionalLight position={[3, 5.5, 4]} intensity={2.2} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} shadow-bias={-0.0003} shadow-radius={4} />
      <directionalLight position={[-4, 3.2, -4]} intensity={1.6} color="#8db8ff" />
      <directionalLight position={[-3, 1.5, 3]} intensity={0.35} color="#ffe2c0" />
      <Floor />
      {ready && <RobotModel />}
      <World />
      <OrbitControls makeDefault target={[0, 0.9, 0.25]} maxPolarAngle={Math.PI * 0.495} minDistance={0.8} maxDistance={14} enableDamping={false} />
    </Canvas>
  )
}
