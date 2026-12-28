import { ANKLE_Z, HIP_Z, SHIN_LEN, THIGH_LEN } from './links'

const DEG = 180 / Math.PI
// NaN fails closed to the low bound: Math.min/max pass NaN through, and a
// NaN frame would poison every joint it touches.
const clamp = (v: number, a: number, b: number) => Number.isNaN(v) ? a : Math.min(b, Math.max(a, v))
const finiteOr = (v: number, fallback: number) => Number.isFinite(v) ? v : fallback
export const smooth = (x: number) => { const t = clamp(x, 0, 1); return t * t * (3 - 2 * t) }

/** Everything a locomotion/kick controller produces for one frame. */
export interface Frame {
  dofs: Record<string, number> // absolute joint values (deg) that override the pose layer
  add: Record<string, number> // additive joint offsets (deg)
  sx: number // pelvis sideways shift (m, + = robot left): the weight shift over the stance foot
  dy: number // pelvis height change (m)
  yaw: number // pelvis yaw (rad, + = left)
  com: [number, number] // pelvis-frame COM marker position (x sideways, z forward), metres
}

/** Hip-to-ankle IK. fz: ankle forward of hip; hipH: hip height; ankleH: ankle height; lat: ankle outward of hip. */
export function legIK(fzIn: number, hipHIn: number, ankleHIn: number, latIn: number) {
  const fz = finiteOr(fzIn, 0), hipH = finiteOr(hipHIn, HIP_Z)
  const ankleH = finiteOr(ankleHIn, ANKLE_Z), lat = finiteOr(latIn, 0)
  const d = hipH - ankleH
  let dd = Math.hypot(d, lat)
  let f = fz
  const Dmax = THIGH_LEN + SHIN_LEN - 1e-4
  let D = Math.hypot(dd, f)
  if (D > Dmax) { const k = Dmax / D; dd *= k; f *= k; D = Dmax }
  const L1 = THIGH_LEN, L2 = SHIN_LEN
  const knee = Math.PI - Math.acos(clamp((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1))
  const alpha = Math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * Math.max(D, 1e-6)), -1, 1))
  const hip = Math.atan2(f, dd) + alpha
  const roll = Math.atan2(lat, d)
  return { hip: hip * DEG, knee: knee * DEG, ankle: -(hip - knee) * DEG, roll: roll * DEG }
}

function legDofs(side: 'L' | 'R', fz: number, lift: number, hipH: number, lat: number, extraDorsi = 0, out: Record<string, number>) {
  const ik = legIK(fz, hipH, ANKLE_Z + lift, lat)
  out[`${side}_Hip_Pitch`] = ik.hip
  out[`${side}_Hip_Roll`] = ik.roll
  out[`${side}_Knee`] = ik.knee
  out[`${side}_Ankle_Pitch`] = ik.ankle + extraDorsi
  out[`${side}_Ankle_Roll`] = -ik.roll
}

export const STEP_LIFT = 0.07
export const RUN_STEP_LIFT = 0.12
export const WALK_MAX_VX = 0.4
export const RUN_MAX_VX = 1.6
/** Run stance fraction of the cycle: below 0.5 both feet are airborne for part of each
 *  cycle (the flight phase that makes a run a run, not a fast walk). Blends 0.5 -> 0.42 by runW. */
export const WALK_STANCE_FRACTION = 0.5
export const RUN_STANCE_FRACTION = 0.42
/** Cadence (leg cycles / s). Walk: 1.0 Hz at rest rising to 1.45 Hz at 0.4 m/s. Run: 1.9 Hz rising to 2.45 Hz at 1.6 m/s. */
export const cadence = (speedIn: number, run = false) => {
  const speed = finiteOr(speedIn, 0)
  return run ? 1.9 + 0.55 * Math.min(1, Math.abs(speed) / RUN_MAX_VX)
      : 1.0 + 0.45 * Math.min(1, Math.abs(speed) / WALK_MAX_VX)
}

function foot(p: number, S: number, H: number, stanceFrac = 0.5) {
  p = p - Math.floor(p)
  // C1 foot trajectory: the stance sweep is a smoothstep (foot velocity eases to zero at
  // touchdown and liftoff instead of jumping) and the swing lift is sin^2 (zero lift rate at
  // liftoff/touchdown, peak mid-swing). The old linear stance + sin lift had a velocity jump
  // at the boundary that whipped the knee ~13 deg in a single frame at run speed.
  if (p < stanceFrac) {
    const t = p / stanceFrac
    return { fz: S / 2 - S * (3 * t * t - 2 * t * t * t), lift: 0, u: 0 }
  }
  const u = (p - stanceFrac) / (1 - stanceFrac)
  return { fz: -S / 2 + S * (0.5 - 0.5 * Math.cos(Math.PI * u)), lift: H * (0.5 - 0.5 * Math.cos(2 * Math.PI * u)), u }
}

/** Procedural walk. phase 0..1 is the left foot's phase; vx the forward speed (m/s); w the 0..1 gait weight.
 *  runW 0..1 blends in the run cycle (higher lift, flight bounce, forward lean, pumping arms); it ramps
 *  in the sim so stand -> walk -> run never snaps. */
export function gaitFrame(phaseIn: number, vxIn: number, wIn: number, turnRateIn: number, runWIn = 0): Frame {
  const phase = finiteOr(phaseIn, 0)
  const vx = clamp(finiteOr(vxIn, 0), -RUN_MAX_VX, RUN_MAX_VX)
  const w = clamp(wIn, 0, 1), turnRate = finiteOr(turnRateIn, 0), runW = clamp(runWIn, 0, 1)
  // blend walk/run cadence continuously by runW so the step rate never jumps mid-transition
  const f = cadence(vx, false) * (1 - runW) + cadence(vx, true) * runW
  const S = vx / (2 * f)
  const H = (STEP_LIFT + (RUN_STEP_LIFT - STEP_LIFT) * runW) * w
  const dofs: Record<string, number> = {}
  const add: Record<string, number> = {}
  const sx = 0.036 * w * Math.sin(2 * Math.PI * phase) // pelvis moves over the stance foot (left stance for phase 0..0.5)
  // Run crouch is deliberately deep: at run speeds the old 0.035 m crouch let the stance leg
  // reach full extension (hip-to-ankle distance at the IK limit), where the knee angle goes
  // singular and pops ~13 deg in a single frame. 0.06 m keeps the knee flexed >= ~20 deg even
  // at touchdown, when the pelvis is still high from the flight bounce and the foot is at full
  // forward reach. Walk crouch stays 0.02 m.
  const crouch = (0.02 + 0.04 * runW) * w
  // Walk bob fades out as the run takes over: in a run the pelvis motion is the flight bounce,
  // and the old walk bob (peaking mid-stance) cancelled the bounce almost exactly, flattening dy.
  const bob = -0.01 * w * Math.cos(4 * Math.PI * phase) * (1 - 0.8 * runW)
  // Flight-aligned bounce: peaks mid-flight (phase ~0.46 / ~0.96, the middle of the both-feet-
  // airborne windows) instead of mid-stance, so the pelvis rises while she is actually airborne.
  const bounce = 0.03 * runW * w * (0.5 + 0.5 * Math.cos(4 * Math.PI * (phase - 0.46)))
  const dy = -crouch + bob + bounce
  const hipH = HIP_Z + dy
  const stanceFrac = WALK_STANCE_FRACTION + (RUN_STANCE_FRACTION - WALK_STANCE_FRACTION) * runW
  const L = foot(phase, S, H, stanceFrac)
  const R = foot(phase + 0.5, S, H, stanceFrac)
  legDofs('L', L.fz, L.lift, hipH, -sx, 8 * Math.sin(Math.PI * L.u) * w, dofs)
  legDofs('R', R.fz, R.lift, hipH, sx, 8 * Math.sin(Math.PI * R.u) * w, dofs)
  const n = Math.cos(2 * Math.PI * phase) // +1 when the left foot is furthest forward
  const amp = w * (Math.min(1, Math.abs(vx) / 0.3) * 0.85 + 0.15 + Math.min(0.4, Math.abs(turnRate)))
  const swingAmp = 26 + 22 * runW // run pumps the arms harder
  const swingL = -swingAmp * amp * n
  const swingR = swingAmp * amp * n
  add.L_Shoulder_Pitch = swingL; add.R_Shoulder_Pitch = swingR
  add.L_Elbow = w * (14 + 42 * runW) + Math.max(0, swingL) * 0.7 // run carries the elbows bent
  add.R_Elbow = w * (14 + 42 * runW) + Math.max(0, swingR) * 0.7
  add.L_Shoulder_Roll = (4 + 4 * runW) * w; add.R_Shoulder_Roll = (4 + 4 * runW) * w
  add.Waist_Yaw = 5 * amp * n // torso counter-rotates against the pelvis
  add.Waist_Roll = -2.5 * w * Math.sin(2 * Math.PI * phase) // lean back over the stance leg
  add.Waist_Pitch = 10 * runW * w // run leans the torso forward (Waist_Pitch + = bow forward)
  add.Neck_Yaw = -add.Waist_Yaw * 0.8 // head stays roughly facing forward
  const yaw = -0.05 * amp * n
  return { dofs, add, sx, dy, yaw, com: [sx, 0] }
}

// ---- Kick -----------------------------------------------------------------
export const KICK_DURATION = 1.8
type K = [t: number, hip: number, knee: number, ankle: number]
// kick-leg keyframes (deg): lift, wind up, strike, follow through, recover
const KICK_KEYS: K[] = [
  [0, 0, 0, 0], [0.5, -4, 18, 0], [0.9, -20, 95, -15], [1.0, 4, 58, -8], [1.1, 24, 12, -10],
  [1.3, 62, 6, -30], [1.8, 0, 0, 0],
]
function sampleKick(t: number) {
  for (let i = 0; i < KICK_KEYS.length - 1; i++) {
    const a = KICK_KEYS[i], b = KICK_KEYS[i + 1]
    if (t <= b[0]) {
      const u = (t - a[0]) / (b[0] - a[0])
      const e = i === 2 || i === 3 ? u : i === 4 ? u * (2 - u) : smooth(u) // constant-speed strike, then ease out
      return [a[1] + (b[1] - a[1]) * e, a[2] + (b[2] - a[2]) * e, a[3] + (b[3] - a[3]) * e]
    }
  }
  return [0, 0, 0]
}

/** Kick with `side` leg: weight shifts onto the other (plant) leg first, then a wind-up and strike. */
export function kickFrame(tIn: number, side: 'L' | 'R'): Frame {
  const t = clamp(finiteOr(tIn, 0), 0, KICK_DURATION)
  const plant = side === 'L' ? 'R' : 'L'
  const s = smooth(t / 0.45) * (1 - smooth((t - 1.45) / 0.35)) // weight-shift envelope
  const dir = plant === 'L' ? 1 : -1 // + = robot left
  const sx = dir * 0.055 * s
  const dy = -0.015 * s
  const hipH = HIP_Z + dy
  const dofs: Record<string, number> = {}
  const add: Record<string, number> = {}
  legDofs(plant as 'L' | 'R', 0.01, 0, hipH, plant === 'L' ? -sx : sx, 0, dofs)
  const [h, k, a] = sampleKick(t)
  const hipRoll = (side === 'L' ? sx : -sx) / 0.62 * (180 / Math.PI) * -1 // keep the kicking foot near the body line
  dofs[`${side}_Hip_Pitch`] = h
  dofs[`${side}_Knee`] = k
  dofs[`${side}_Ankle_Pitch`] = a
  dofs[`${side}_Hip_Roll`] = hipRoll
  dofs[`${side}_Ankle_Roll`] = 0
  const strike = Math.sin(Math.PI * Math.min(1, Math.max(0, (t - 0.7) / 0.9)))
  const sd = side === 'L' ? 1 : -1
  // arms counter-swing and spread for balance
  add[`${plant}_Shoulder_Roll`] = 16 * s
  add[`${side}_Shoulder_Roll`] = 12 * s
  add[`${plant}_Shoulder_Pitch`] = -28 * strike
  add[`${side}_Shoulder_Pitch`] = 36 * strike
  add[`${plant}_Elbow`] = 25 * s; add[`${side}_Elbow`] = 25 * s
  add.Waist_Pitch = -6 * strike
  add.Waist_Roll = sd * 0 - dir * 4 * s * -1 // lean slightly over the plant leg
  add.Waist_Yaw = -sd * 10 * strike
  return { dofs, add, sx, dy, yaw: 0, com: [sx, 0] }
}
