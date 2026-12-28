// Joint layout of Super Intelligence Beauty (SI-01): 32 DOF across the named major joints.
// Joint set and pivots come from the CAD parts sheet (parts_v2). Ranges: the ankle limits come
// from the sheet (dorsiflexion 20, plantarflexion 45, inversion/eversion +/-20); every other limit
// is a PLACEHOLDER and has not been validated on hardware.

export type Axis = 'x' | 'y' | 'z'

export interface Dof {
  name: string // e.g. L_Hip_Pitch
  group: string // e.g. L_Hip
  label: string
  axis: Axis
  sign: number // joint value (deg) -> rotation about axis = sign * value
  min: number
  max: number
  source: 'cad-sheet' | 'placeholder'
}

export interface JointGroup {
  id: string
  label: string
  link: string
  side: 'L' | 'R' | 'C'
  dofs: Dof[]
}

type Spec = [suffix: string, label: string, axis: Axis, sign: number, min: number, max: number, mirror: boolean]

const SPECS: Record<string, { label: string; link: [string, string, string]; dofs: Spec[]; src?: 'cad-sheet' }> = {
  Hip: { label: 'Hip', link: ['left_thigh_link', 'right_thigh_link', ''], dofs: [
    ['Pitch', 'flex (+ forward)', 'x', -1, -20, 120, false],
    ['Roll', 'abduct (+ outward)', 'z', 1, -25, 45, true],
    ['Yaw', 'rotate', 'y', 1, -40, 40, true] ] },
  Knee: { label: 'Knee', link: ['left_shin_link', 'right_shin_link', ''], dofs: [['', 'flex', 'x', 1, 0, 140, false]] },
  Ankle: { label: 'Ankle', src: 'cad-sheet', link: ['left_foot_link', 'right_foot_link', ''], dofs: [
    ['Pitch', 'dorsi (+) / plantar (-)', 'x', -1, -45, 20, false],
    ['Roll', 'inversion / eversion', 'z', 1, -20, 20, true] ] },
  Shoulder: { label: 'Shoulder', link: ['left_upper_arm_link', 'right_upper_arm_link', ''], dofs: [
    ['Pitch', 'flex (+ forward)', 'x', -1, -50, 170, false],
    ['Roll', 'abduct (+ outward)', 'z', 1, -20, 150, true],
    ['Yaw', 'rotate', 'y', 1, -80, 80, true] ] },
  Elbow: { label: 'Elbow', link: ['left_forearm_link', 'right_forearm_link', ''], dofs: [['', 'flex', 'x', -1, 0, 145, false]] },
  Wrist: { label: 'Wrist', link: ['left_hand_link', 'right_hand_link', ''], dofs: [
    ['Pitch', 'flex', 'x', -1, -70, 70, false],
    ['Roll', 'deviation', 'z', 1, -25, 25, true],
    ['Yaw', 'forearm roll', 'y', 1, -80, 80, true] ] },
  Waist: { label: 'Waist', link: ['', '', 'waist_link'], dofs: [
    ['Yaw', 'turn (+ left)', 'y', 1, -45, 45, false],
    ['Pitch', 'bow (+ forward)', 'x', 1, -25, 35, false],
    ['Roll', 'lean (+ left)', 'z', -1, -25, 25, false] ] },
  Neck: { label: 'Neck', link: ['', '', 'neck_link'], dofs: [
    ['Yaw', 'turn (+ left)', 'y', 1, -70, 70, false],
    ['Pitch', 'nod (+ up)', 'x', -1, -40, 45, false],
    ['Roll', 'tilt (+ left)', 'z', -1, -30, 30, false] ] },
}

export const GROUPS: JointGroup[] = []
export const DOFS: Dof[] = []
export const DOF_BY_NAME: Record<string, Dof> = {}
export const GROUP_BY_ID: Record<string, JointGroup> = {}

const ORDER = ['Neck', 'Waist', 'Shoulder', 'Elbow', 'Wrist', 'Hip', 'Knee', 'Ankle']
for (const key of ORDER) {
  const spec = SPECS[key]
  const sides: Array<'L' | 'R' | 'C'> = key === 'Waist' || key === 'Neck' ? ['C'] : ['L', 'R']
  for (const side of sides) {
    const id = side === 'C' ? key : `${side}_${key}`
    const link = side === 'L' ? spec.link[0] : side === 'R' ? spec.link[1] : spec.link[2]
    const mir = side === 'R' ? -1 : 1
    const dofs: Dof[] = spec.dofs.map(([suffix, label, axis, sign, min, max, mirror]) => {
      const base = suffix ? `${id}_${suffix}` : id
      const m = mirror ? mir : 1
      const d: Dof = {
        name: base, group: id, label: suffix ? `${suffix} · ${label}` : label, axis,
        sign: sign * m, min, max, source: spec.src ?? 'placeholder',
      }
      return d
    })
    const g: JointGroup = { id, label: side === 'C' ? spec.label : `${side === 'L' ? 'Left' : 'Right'} ${spec.label.toLowerCase()}`, link, side, dofs }
    GROUPS.push(g)
    GROUP_BY_ID[id] = g
    for (const d of dofs) { DOFS.push(d); DOF_BY_NAME[d.name] = d }
  }
}

export const clampDof = (name: string, v: number) => {
  const d = DOF_BY_NAME[name]
  if (!d) return v
  // NaN would slip through Math.min/max and poison the pose; fail closed to
  // the clamped zero pose. Infinity still clamps to the nearer limit.
  return Number.isNaN(v) ? Math.min(d.max, Math.max(d.min, 0)) : Math.min(d.max, Math.max(d.min, v))
}

/** Resolve a user-typed joint name: knee_l, L_Knee, hip_pitch_r, left_elbow, neck_yaw ... */
export function resolveDof(input: string): Dof | undefined {
  const raw = input.trim().toLowerCase().replace(/[\s-]+/g, '_')
  for (const d of DOFS) if (d.name.toLowerCase() === raw) return d
  let side = ''
  let rest = raw
  const m1 = rest.match(/^(l|r|left|right)_(.+)$/)
  const m2 = rest.match(/^(.+)_(l|r|left|right)$/)
  if (m1) { side = m1[1][0].toUpperCase(); rest = m1[2] } else if (m2) { side = m2[2][0].toUpperCase(); rest = m2[1] }
  const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)
  const parts = rest.split('_')
  const base = cap(parts[0])
  const axis = parts[1] ? cap(parts[1]) : ''
  const sd = SPECS[base] ? (base === 'Waist' || base === 'Neck' ? '' : side) : side
  if (!SPECS[base]) return undefined
  const grp = sd ? `${sd}_${base}` : base
  const g = GROUP_BY_ID[grp]
  if (!g) return undefined
  if (axis) return g.dofs.find((d) => d.name.endsWith('_' + axis))
  // bare group name: primary DOF (pitch for multi-DOF groups, yaw for waist/neck)
  return g.dofs.find((d) => /_(Pitch)$/.test(d.name)) ?? g.dofs.find((d) => /_Yaw$/.test(d.name)) ?? g.dofs[0]
}
