import * as THREE from 'three'
import { buildSi01Parts } from './si01Parts'
import { LINKS, LINK_BY_ID } from '../sim/links'
import { registry } from './registry'

const V3 = (p: number[]) => new THREE.Vector3(p[0], p[1], p[2])

/** Which rigid link a ported part belongs to. */
function linkFor(asm: string, name: string): string {
  const n = name.toLowerCase()
  if (asm === 'head') return 'neck_link'
  if (asm === 'pelvis') return 'pelvis_link'
  if (asm === 'torso') return n.includes('belt') ? 'waist_link' : n.includes('skirt flare') ? 'pelvis_link' : 'torso_link'
  const side = asm.startsWith('left') ? 'left' : 'right'
  if (asm.endsWith('Arm')) {
    if (/shoulder|upper arm/.test(n)) return `${side}_upper_arm_link`
    if (/elbow|forearm/.test(n)) return `${side}_forearm_link`
    return `${side}_hand_link`
  }
  if (/thigh/.test(n)) return `${side}_thigh_link`
  if (/knee|shin/.test(n)) return `${side}_shin_link`
  return `${side}_foot_link`
}

export function buildRobot() {
  const rig = new THREE.Group()
  rig.name = 'si01-rig'
  const links: Record<string, THREE.Group> = {}
  for (const l of LINKS) {
    const g = new THREE.Group()
    g.name = l.id
    g.rotation.order = 'YXZ'
    if (l.parent) { g.position.copy(V3(l.pivot)).sub(V3(LINK_BY_ID[l.parent].pivot)); links[l.parent].add(g) } else { g.position.copy(V3(l.pivot)); rig.add(g) }
    links[l.id] = g
  }
  for (const p of buildSi01Parts()) {
    const linkId = linkFor(p.asm, p.name)
    const link = LINK_BY_ID[linkId]
    p.group.position.copy(p.base).sub(V3(link.pivot))
    p.group.traverse((o: THREE.Object3D) => { o.userData.link = linkId })
    links[linkId].add(p.group)
  }
  // collider proxies (feet and shins), placed relative to their links
  const proxy = (name: string, linkId: string, world: number[]) => {
    const o = new THREE.Object3D()
    o.name = name
    o.position.copy(V3(world)).sub(V3(LINK_BY_ID[linkId].pivot))
    links[linkId].add(o)
    registry.proxies[name] = o
  }
  proxy('foot_L', 'left_foot_link', [0.098, 0.05, 0.05])
  proxy('foot_R', 'right_foot_link', [-0.098, 0.05, 0.05])
  proxy('shin_L', 'left_shin_link', [0.098, 0.33, 0])
  proxy('shin_R', 'right_shin_link', [-0.098, 0.33, 0])
  return { rig, links }
}

