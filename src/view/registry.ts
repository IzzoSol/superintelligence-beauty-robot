import type * as THREE from 'three'

/** Shared handles between the robot model, the physics layer and the camera. */
export const registry = {
  rig: null as THREE.Group | null, // world placement (position + heading)
  links: {} as Record<string, THREE.Group>,
  proxies: {} as Record<string, THREE.Object3D>, // collider proxies: feet and shins
  comMarker: null as THREE.Object3D | null,
  apply: (() => {}) as () => void,
}
