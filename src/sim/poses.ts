export type Joints = Record<string, number>
export interface Pose { joints: Joints; rootY?: number; rootZ?: number }
export interface SeqKey { t: number; joints: Joints; rootY?: number; rootZ?: number }

export const POSES: Record<string, Pose> = {
  stand: { joints: {} },
  // Seated on an imaginary stool: thighs level, shins vertical, pelvis lowered and moved back.
  sit: {
    joints: {
      L_Hip_Pitch: 90, R_Hip_Pitch: 90, L_Knee: 90, R_Knee: 90,
      L_Shoulder_Pitch: 25, R_Shoulder_Pitch: 25, L_Elbow: 75, R_Elbow: 75, Neck_Pitch: 5,
    },
    rootY: -0.355, rootZ: -0.355,
  },
  bow: {
    joints: {
      Waist_Pitch: 32, Neck_Pitch: -12, L_Shoulder_Pitch: 12, R_Shoulder_Pitch: 12,
      L_Hip_Pitch: 8, R_Hip_Pitch: 8,
    },
  },
}

const wave = (roll: number): Joints => ({
  R_Shoulder_Pitch: 60, R_Shoulder_Roll: roll, R_Elbow: 100, Neck_Yaw: -12, Neck_Roll: -5,
})
// Animated presets: sequences of keyframes that end back at stand.
export const SEQUENCES: Record<string, SeqKey[]> = {
  wave: [
    { t: 0, joints: {} }, { t: 0.8, joints: wave(35) }, { t: 1.15, joints: wave(62) },
    { t: 1.5, joints: wave(25) }, { t: 1.85, joints: wave(62) }, { t: 2.2, joints: wave(25) },
    { t: 2.55, joints: wave(62) }, { t: 2.9, joints: wave(35) }, { t: 3.7, joints: {} },
  ],
}
export const PRESET_NAMES = ['stand', 'wave', 'sit', 'bow']
