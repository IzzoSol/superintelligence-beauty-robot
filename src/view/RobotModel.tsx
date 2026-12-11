import { useEffect, useMemo } from 'react'
import * as THREE from 'three'
import type { ThreeEvent } from '@react-three/fiber'
import { buildRobot } from './buildRobot'
import { groupOfLink } from '../sim/links'
import { GROUPS, DOF_BY_NAME } from '../sim/joints'
import { sim } from '../sim/sim'
import { registry } from './registry'

const sel = new THREE.Mesh(
  new THREE.SphereGeometry(0.05, 20, 14),
  new THREE.MeshBasicMaterial({ color: '#ff9d2e', transparent: true, opacity: 0.6, depthTest: false }),
)
sel.renderOrder = 10
const com = new THREE.Mesh(
  new THREE.RingGeometry(0.05, 0.075, 32),
  new THREE.MeshBasicMaterial({ color: '#ff9d2e', side: THREE.DoubleSide, transparent: true, opacity: 0.9 }),
)
com.rotation.x = -Math.PI / 2
registry.comMarker = com

const D2R = Math.PI / 180
let appliedSel: string | null = null

export function RobotModel() {
  const { rig, links } = useMemo(() => buildRobot(), [])
  useEffect(() => {
    registry.rig = rig
    registry.links = links
    rig.add(com)
    const pelvis = links['pelvis_link']
    const pelvisBase = pelvis.position.clone()
    registry.apply = () => {
      const b = sim.base
      rig.position.set(b.x, 0, b.z)
      rig.rotation.set(0, b.heading, 0)
      pelvis.position.set(pelvisBase.x + sim.root.sx, pelvisBase.y + sim.root.y, pelvisBase.z + sim.root.z)
      pelvis.rotation.set(0, sim.root.yaw, 0)
      for (const g of GROUPS) {
        let rx = 0, ry = 0, rz = 0
        for (const d of g.dofs) {
          const v = sim.out[d.name] * d.sign * D2R
          if (d.axis === 'x') rx += v; else if (d.axis === 'y') ry += v; else rz += v
        }
        links[g.link].rotation.set(rx, ry, rz)
      }
      com.position.set(sim.com[0] + sim.root.sx * 0, 0.004, sim.root.z + sim.com[1])
      if (appliedSel !== sim.selected) {
        appliedSel = sim.selected
        sel.removeFromParent()
        if (sim.selected) { const g = GROUPS.find((x) => x.id === sim.selected); if (g) links[g.link].add(sel) }
      }
    }
    return () => { rig.remove(com) }
  }, [rig, links])
  const onClick = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation()
    const l = (e.object.userData.link as string) ?? null
    sim.selected = groupOfLink(l)
    sim.notify()
  }
  void DOF_BY_NAME
  return <primitive object={rig} onClick={onClick} />
}
