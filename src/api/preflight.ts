// Preflight + guard for the simulation (SIM only — no hardware is connected).
//
// Pattern: check before motion, send nothing. `preflight(action)` reports mode,
// armed-equivalent, faults/alerts, hottest-joint and battery-equivalent sim
// values, and whether the named action may proceed. It never moves the robot.
// The guard is a user-owned rule, OFF by default: when enabled, motion verbs
// are refused (and velocity zeroed) if a threshold is crossed.
//
// Health values here are simulated proxies, not sensor readings: there is no
// hardware, so faults/alerts are empty, temperature is a load proxy derived
// from gait weight and speed, and battery is a fixed 100% (no drain model).
// A future hardware bridge can fill the same fields with real readings.

export interface GuardConfig {
  enabled: boolean
  /** Refuse motion above this hottest-joint temperature (deg C, sim proxy). */
  maxJointTempC: number | null
  /** Refuse motion below this battery percentage (sim value). */
  minBatteryPct: number | null
  /** Refuse motion while any fault is present. */
  stopOnFault: boolean
}

export const DEFAULT_GUARD: GuardConfig = {
  enabled: false,
  maxJointTempC: null,
  minBatteryPct: null,
  stopOnFault: true,
}

export interface SimHealth {
  simulation: true
  source: string
  faults: string[]
  alerts: string[]
  hottest_joint_temp_c: number
  battery_pct: number
}

export function simHealth(sim: { gaitW: number; vx: number }): SimHealth {
  return {
    simulation: true,
    source: 'simulated proxy, not a sensor reading',
    faults: [],
    alerts: [],
    // Load proxy: 25 C idle, rising with gait weight and forward speed.
    hottest_joint_temp_c: Math.round(25 + 25 * sim.gaitW + 10 * Math.min(1, Math.abs(sim.vx) / 1.6)),
    battery_pct: 100,
  }
}

export type PreflightAction = 'stand' | 'balance' | 'damp' | 'set_velocity' | 'set_joints' | 'set_pose' | 'kick' | 'play_sequence' | 'any'

/** Reasons the guard would refuse motion right now (empty = guard passes or is off). */
export function guardTrips(health: SimHealth, guard: GuardConfig): string[] {
  if (!guard.enabled) return []
  const trips: string[] = []
  if (guard.stopOnFault && health.faults.length) trips.push(`fault present: ${health.faults.join(', ')}`)
  if (guard.maxJointTempC !== null && health.hottest_joint_temp_c > guard.maxJointTempC)
    trips.push(`hottest joint ${health.hottest_joint_temp_c} C (sim) above guard limit ${guard.maxJointTempC} C`)
  if (guard.minBatteryPct !== null && health.battery_pct < guard.minBatteryPct)
    trips.push(`battery ${health.battery_pct}% (sim) below guard minimum ${guard.minBatteryPct}%`)
  return trips
}

export interface PreflightInput {
  action: PreflightAction
  mode: string
  health: SimHealth
  guard: GuardConfig
}

/** Evaluate whether `action` may proceed. Pure: reads state, sends no motion. */
export function evaluatePreflight({ action, mode, health, guard }: PreflightInput) {
  const reasons: string[] = []
  const warnings: string[] = []
  const armed = mode !== 'DAMP'
  // damp and stand are always allowed: damp is the safe stop, stand is how you leave DAMP.
  const motion = !['damp', 'stand'].includes(action)
  if (motion && !armed) reasons.push('robot is in DAMP: set_mode stand first')
  if (motion) reasons.push(...guardTrips(health, guard))
  if (!guard.enabled) warnings.push('guard is off (default): thresholds are reported, not enforced')
  if (health.alerts.length) warnings.push(`alerts: ${health.alerts.join(', ')}`)
  return {
    ready: reasons.length === 0,
    action,
    mode,
    armed,
    reasons,
    warnings,
    health,
    guard,
    sent_motion: false,
    simulation: true as const,
  }
}

export function validateGuard(patch: Partial<GuardConfig>, base: GuardConfig): GuardConfig {
  const next = { ...base, ...patch }
  if (next.maxJointTempC !== null && (!Number.isFinite(next.maxJointTempC) || next.maxJointTempC < -50 || next.maxJointTempC > 300))
    throw new Error('maxJointTempC must be a number in -50..300 or null')
  if (next.minBatteryPct !== null && (!Number.isFinite(next.minBatteryPct) || next.minBatteryPct < 0 || next.minBatteryPct > 100))
    throw new Error('minBatteryPct must be a number in 0..100 or null')
  next.enabled = !!next.enabled
  next.stopOnFault = !!next.stopOnFault
  return next
}
