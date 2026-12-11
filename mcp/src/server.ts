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

await server.connect(new StdioServerTransport())
