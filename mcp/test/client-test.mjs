// Copyright 2026 Super Intelligent Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// End-to-end test: spawns the stdio MCP server, lists tools, calls every data tool
// and checks the results against the JSON data files.

import { Client } from '@modelcontextprotocol/sdk/client/index.js'
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js'
import { readFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const MCP = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const data = (f) => JSON.parse(readFileSync(join(MCP, 'data', f), 'utf8'))
const PRICE = /"(price|cost|usd|amount)[^"]*"\s*:/i
let failures = 0
const check = (name, ok, detail) => { console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  ' + detail : ''}`); if (!ok) failures++ }
const parse = (r) => JSON.parse(r.content[0].text)
const sample = (o, n = 700) => { const s = JSON.stringify(o, null, 1); return s.length > n ? s.slice(0, n) + '\n...' : s }

console.log(`SI-01 MCP stdio client test  ${new Date().toISOString()}`)
const transport = new StdioClientTransport({ command: process.execPath, args: [join(MCP, 'dist', 'server.js')], stderr: 'pipe' })
const client = new Client({ name: 'si01-test-client', version: '0.1.0' })
await client.connect(transport)
const sv = client.getServerVersion()
console.log(`connected: server=${sv?.name} version=${sv?.version} protocol negotiated`)

const { tools } = await client.listTools()
const names = tools.map((t) => t.name).sort()
console.log(`tools (${names.length}): ${names.join(', ')}`)
for (const t of ['get_parts', 'get_joints', 'get_decisions', 'get_gait']) check(`tool listed: ${t}`, names.includes(t))

// get_parts
const partsFile = data('parts.json')
const parts = parse(await client.callTool({ name: 'get_parts', arguments: {} }))
check('get_parts non-empty', parts.parts?.length > 0, `${parts.parts?.length} parts`)
check('get_parts matches parts.json', JSON.stringify(parts.parts) === JSON.stringify(partsFile.parts), `file has ${partsFile.parts.length}`)
check('get_parts has no prices', !PRICE.test(JSON.stringify(parts)))
console.log('sample get_parts:\n' + sample({ count: parts.count, first: parts.parts[0], second: parts.parts[1] }))

const hip = parse(await client.callTool({ name: 'get_parts', arguments: { subsystem: 'hip' } }))
const hipExp = partsFile.parts.filter((p) => `${p.subsystem} ${p.part}`.toLowerCase().includes('hip'))
check('get_parts filter subsystem=hip', hip.parts.length === hipExp.length && hip.parts.length > 0, `${hip.parts.length} of ${partsFile.parts.length}`)
const sourced = parse(await client.callTool({ name: 'get_parts', arguments: { status: 'sourced' } }))
const srcExp = partsFile.parts.filter((p) => String(p.status ?? '').toLowerCase().includes('sourced'))
check('get_parts filter status=sourced', sourced.parts.length === srcExp.length, `${sourced.parts.length} of ${partsFile.parts.length}`)

for (const [tool, file, key] of [['get_joints', 'joints.json', 'groups'], ['get_decisions', 'decisions.json', 'decisions'], ['get_gait', 'gait.json', 'cadence']]) {
  const r = parse(await client.callTool({ name: tool, arguments: {} }))
  const f = data(file)
  const n = Array.isArray(r[key]) ? r[key].length : Object.keys(r[key] ?? {}).length
  check(`${tool} non-empty`, n > 0, `${key}: ${n}`)
  check(`${tool} matches ${file}`, JSON.stringify(r) === JSON.stringify(f))
  check(`${tool} has no prices`, !PRICE.test(JSON.stringify(r)))
  console.log(`sample ${tool}:\n` + sample(tool === 'get_gait' ? { velocity_limits: r.velocity_limits, cadence: r.cadence, stride: r.stride, phase_timing: r.phase_timing, foot: r.foot } : r))
}

await client.close()
console.log(`\nRESULT: ${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)
process.exit(failures ? 1 : 0)
