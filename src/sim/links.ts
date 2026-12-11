// Pivots in metres (scene axes: +X left, +Y up, +Z forward), taken from the joint parts of the
// rigged model (shoulder/elbow/wrist balls, knee hinge, ankle ring, belt, collar). They sit within a
// few centimetres of the CAD sheet pivots (shoulder 1.39, elbow 1.14, wrist 0.885, hip 0.765, knee 0.52,
// ankle 0.143 m) and keep the visible joints and the skeleton aligned.
export interface LinkDef { id: string; parent: string | null; pivot: [number, number, number]; group: string | null }
const P = (x: number, y: number, z: number): [number, number, number] => [x, y, z]
export const LINKS: LinkDef[] = [
  { id: 'pelvis_link', parent: null, pivot: P(0, 0.895, 0), group: null },
  { id: 'waist_link', parent: 'pelvis_link', pivot: P(0, 1.005, 0), group: 'Waist' },
  { id: 'torso_link', parent: 'waist_link', pivot: P(0, 1.005, 0), group: null },
  { id: 'neck_link', parent: 'waist_link', pivot: P(0, 1.43, 0), group: 'Neck' },
  { id: 'left_upper_arm_link', parent: 'waist_link', pivot: P(0.208, 1.345, 0), group: 'L_Shoulder' },
  { id: 'left_forearm_link', parent: 'left_upper_arm_link', pivot: P(0.275, 1.095, 0.004), group: 'L_Elbow' },
  { id: 'left_hand_link', parent: 'left_forearm_link', pivot: P(0.303, 0.862, 0.042), group: 'L_Wrist' },
  { id: 'right_upper_arm_link', parent: 'waist_link', pivot: P(-0.208, 1.345, 0), group: 'R_Shoulder' },
  { id: 'right_forearm_link', parent: 'right_upper_arm_link', pivot: P(-0.275, 1.095, 0.004), group: 'R_Elbow' },
  { id: 'right_hand_link', parent: 'right_forearm_link', pivot: P(-0.303, 0.862, 0.042), group: 'R_Wrist' },
  { id: 'left_thigh_link', parent: 'pelvis_link', pivot: P(0.098, 0.84, 0), group: 'L_Hip' },
  { id: 'left_shin_link', parent: 'left_thigh_link', pivot: P(0.098, 0.485, 0.002), group: 'L_Knee' },
  { id: 'left_foot_link', parent: 'left_shin_link', pivot: P(0.098, 0.178, 0.002), group: 'L_Ankle' },
  { id: 'right_thigh_link', parent: 'pelvis_link', pivot: P(-0.098, 0.84, 0), group: 'R_Hip' },
  { id: 'right_shin_link', parent: 'right_thigh_link', pivot: P(-0.098, 0.485, 0.002), group: 'R_Knee' },
  { id: 'right_foot_link', parent: 'right_shin_link', pivot: P(-0.098, 0.178, 0.002), group: 'R_Ankle' },
]
export const LINK_BY_ID = Object.fromEntries(LINKS.map((l) => [l.id, l]))

/** Nearest joint group at or above a link (clicking a fixed part selects its parent joint). */
export function groupOfLink(id: string | null): string | null {
  while (id) { const l = LINK_BY_ID[id]; if (!l) return null; if (l.group) return l.group; id = l.parent }
  return null
}

// Leg geometry for the gait IK (metres), from the pivots above.
export const HIP_Z = 0.84
export const THIGH_LEN = 0.84 - 0.485
export const SHIN_LEN = 0.485 - 0.178
export const ANKLE_Z = 0.178
export const HIP_X = 0.098
