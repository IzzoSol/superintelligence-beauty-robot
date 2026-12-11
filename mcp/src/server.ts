#!/usr/bin/env node
// Copyright 2026 Super Intelligent Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// SI-01 stdio MCP server: read-only tools over the public data feeds
// (parts, joints, build decisions, gait). Never returns prices.

import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js'
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js'
import { readFileSync, existsSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { z } from 'zod'
import { bridgeInfo, sendCommand, startBridgeServer } from './bridge.js'

const HERE = dirname(fileURLToPath(import.meta.url))
// Works from mcp/dist (built) or when run from the repo root.
const DATA_DIRS = [resolve(HERE, '..', 'data'), resolve(HERE, '..', '..', 'data'), resolve(process.cwd(), 'mcp', 'data')]

type Json = Record<string, unknown>

/** Drop any price-like field defensively, whatever the data files contain. */
const PRICE_KEY = /price|cost|usd|\$|amount/i
function stripPrices(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(stripPrices)
  if (v && typeof v === 'object') {
    const out: Json = {}
    for (const [k, val] of Object.entries(v as Json)) if (!PRICE_KEY.test(k)) out[k] = stripPrices(val)
    return out
  }
  return v
}

function load(name: string): Json {
  for (const d of DATA_DIRS) {
    const p = join(d, name)
    if (existsSync(p)) return stripPrices(JSON.parse(readFileSync(p, 'utf8'))) as Json
  }
  throw new Error(`data file not found: ${name}`)
}

const text = (data: unknown) => ({ content: [{ type: 'text' as const, text: JSON.stringify(data, null, 2) }] })
const fail = (msg: string) => ({ isError: true, content: [{ type: 'text' as const, text: msg }] })

const server = new McpServer({ name: 'si01-data', version: '0.1.0' })

server.registerTool(
  'get_parts',
  {
    title: 'Get SI-01 parts',
    description: 'Recommended build parts for Super Intelligent Beauty (SI-01), with subsystem, supplier, supplier URL, material, quantity and status. Optional filters by subsystem and status (case-insensitive substring). No prices.',
    inputSchema: {
      subsystem: z.string().optional().describe('Filter: substring of the subsystem, e.g. "hip", "knee", "battery"'),
      status: z.string().optional().describe('Filter: substring of the status, e.g. "sourced"'),
    },
  },
  async ({ subsystem, status }) => {
    try {
      const data = load('parts.json')
      const all = (data.parts as Json[]) ?? []
      const has = (v: unknown, q?: string) => !q || String(v ?? '').toLowerCase().includes(q.toLowerCase())
      const parts = all.filter((p) => has(p.subsystem, subsystem) || has(p.part, subsystem)).filter((p) => has(p.status, status))
      return text({ ...data, count: parts.length, total: all.length, filters: { subsystem: subsystem ?? null, status: status ?? null }, parts })
    } catch (e) {
      return fail((e as Error).message)
    }
  },
)

const simple = (tool: string, file: string, title: string, description: string) =>
  server.registerTool(tool, { title, description, inputSchema: {} }, async () => {
    try { return text(load(file)) } catch (e) { return fail((e as Error).message) }
  })

simple('get_joints', 'joints.json', 'Get SI-01 joints', 'Joint groups, degrees of freedom, axes, limits and units for SI-01 (32 DOF).')
simple('get_decisions', 'decisions.json', 'Get SI-01 build decisions', 'Open build decisions for SI-01 and what the design sheet does or does not specify.')
simple('get_gait', 'gait.json', 'Get SI-01 gait specs', 'Gait parameters used by the SI-01 drive simulation: cadence, step length, stance/swing timing, foot lift, pelvis motion, velocity limits and kick keyframes.')

type Reply = { ok: boolean; error?: string; state?: Record<string, unknown> }
const simResult = (r: Reply, extra: Record<string, unknown> = {}) =>
  r.ok
    ? text({ ok: true, ...extra, state: r.state })
    : { isError: true, content: [{ type: 'text' as const, text: JSON.stringify({ ok: false, error: r.error, bridge: bridgeInfo() }, null, 2) }] }

const simTool = (name: string, description: string, cmd: string) =>
  server.registerTool(name, { title: name, description, inputSchema: {} }, async () => {
    const r = await sendCommand(cmd)
    return name === 'sim_status' ? simResult(r, { bridge: bridgeInfo() }) : simResult(r)
  })

simTool('sim_status', 'Live state of the drive simulation (mode, action, running/paused, velocity, position) and whether a drive page is connected to the bridge.', 'status')
simTool('sim_start', 'Start/play the simulation: walk with the current speed and turn settings. Needs the drive page open with ?bridge=1.', 'start')
simTool('sim_pause', 'Pause the simulation: velocity goes to 0, speed/turn settings are kept. Needs the drive page open with ?bridge=1.', 'pause')
simTool('sim_stop', 'Stop the simulation: zeroes velocity and clears queued actions. Needs the drive page open with ?bridge=1.', 'stop')
simTool('sim_reset', 'Reset the robot to the standing pose at the start position and reset the ball. Needs the drive page open with ?bridge=1.', 'reset')

server.registerTool(
  'sim_set_velocity',
  {
    title: 'sim_set_velocity',
    description: 'Drive the simulated robot: vx forward 0 to 0.4 m/s, vyaw turn -0.8 to 0.8 rad/s (+ = left). Values are clamped to the gait limits. The page stops 2 s after the last motion command (dead-man), so call it again to keep moving. Needs the drive page open with ?bridge=1.',
    inputSchema: {
      vx: z.number().optional().describe('forward speed in m/s, clamped to 0..0.4 (default: keep current)'),
      vyaw: z.number().optional().describe('turn rate in rad/s, clamped to -0.8..0.8 (default 0)'),
    },
  },
  async ({ vx, vyaw }) => {
    const cvx = vx === undefined ? undefined : Math.min(0.4, Math.max(0, vx))
    const cyaw = vyaw === undefined ? 0 : Math.min(0.8, Math.max(-0.8, vyaw))
    const extra: Record<string, unknown> = { vyaw: cyaw }
    if (cvx !== undefined) extra.vx = cvx
    const r = await sendCommand('set_velocity', extra)
    return simResult(r, { sent: extra, clamped: (vx !== undefined && cvx !== vx) || (vyaw !== undefined && cyaw !== vyaw) })
  },
)

server.registerTool(
  'sim_action',
  {
    title: 'sim_action',
    description: 'Run a simulated action: wave, kick, kick left, kick right, sit, bow, stand, balance, damp, reset ball. Needs the drive page open with ?bridge=1.',
    inputSchema: { name: z.string().describe('action name, e.g. "wave" or "kick"') },
  },
  async ({ name }) => simResult(await sendCommand('action', { name }), { action: name }),
)

server.registerTool(
  'sim_stick',
  {
    title: 'sim_stick',
    description: 'Drive the simulated robot with the virtual analog stick: x, y in [-1, 1]. y > 0 forward, y < 0 back (vx up to 0.4 m/s); x > 0 right, x < 0 left (vyaw up to 0.8 rad/s). Same path as the mobile thumb stick. Optional duration_ms releases the stick after that time; otherwise the 2 s dead-man stops it. Needs the drive page open with ?bridge=1.',
    inputSchema: {
      x: z.number().describe('left/right deflection, -1..1 (+ = right)'),
      y: z.number().describe('forward/back deflection, -1..1 (+ = forward)'),
      duration_ms: z.number().optional().describe('release the stick after this many ms (max 10000)'),
    },
  },
  async ({ x, y, duration_ms }) => {
    const cx = Math.min(1, Math.max(-1, x)), cy = Math.min(1, Math.max(-1, y))
    const extra: Record<string, unknown> = { x: cx, y: cy }
    if (duration_ms !== undefined) extra.duration_ms = duration_ms
    return simResult(await sendCommand('stick', extra), { sent: extra })
  },
)

startBridgeServer()
await server.connect(new StdioServerTransport())
