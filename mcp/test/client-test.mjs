// Copyright 2026 Super Intelligence Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// End-to-end test: spawns the stdio MCP server, lists tools, calls every data tool
// and checks the results against the JSON data files. The sim tools are also called
// with no drive page connected: they must fail cleanly with a bridge error, never crash.
// To test the sim tools live, open the drive page with ?bridge=1 and call them from an
// MCP client while the page is connected.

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
for (const t of ['get_state', 'set_mode', 'set_velocity', 'set_joints', 'set_pose', 'play_sequence', 'kick', 'reset_ball', 'stop', 'sim_status', 'sim_start', 'sim_pause', 'sim_stop', 'sim_reset', 'sim_set_velocity', 'sim_set_run', 'sim_action', 'sim_stick', 'preflight', 'set_guard', 'get_module_checklist']) check(`tool listed: ${t}`, names.includes(t))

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

// run-mode gait values published in gait.json
const gait = data('gait.json')
check('gait.json run cap 1.6 m/s', gait.velocity_limits?.run_vx_max_m_s === 1.6, `run_vx_max_m_s=${gait.velocity_limits?.run_vx_max_m_s}`)
check('gait.json run cadence 2.45 Hz', gait.cadence?.run_at_max_speed_hz === 2.45, `run_at_max_speed_hz=${gait.cadence?.run_at_max_speed_hz}`)
check('gait.json run lift 0.12 m', gait.foot?.run_lift_height_m === 0.12, `run_lift_height_m=${gait.foot?.run_lift_height_m}`)
check('gait.json run lean 10 deg', gait.upper_body?.run_waist_pitch_lean_deg === 10, `run_waist_pitch_lean_deg=${gait.upper_body?.run_waist_pitch_lean_deg}`)

// sim tools with NO drive page connected: clean bridge error, never a crash
for (const [tool, args] of [
  ['sim_status', {}], ['get_state', {}],
  ['sim_set_velocity', { vx: 0.3 }], ['set_velocity', { vx: 0.3 }],
  ['sim_set_run', { on: true }], ['set_mode', { mode: 'stand' }],
  ['set_joints', { joints: { L_Knee: 0.5 } }], ['set_pose', { name: 'wave' }],
  ['play_sequence', { script: 'stand' }], ['kick', {}], ['reset_ball', {}],
  ['sim_action', { name: 'wave' }], ['sim_stick', { x: 0, y: 0.5 }],
  ['sim_start', {}], ['sim_pause', {}], ['sim_stop', {}], ['stop', {}], ['sim_reset', {}],
]) {
  const r = await client.callTool({ name: tool, arguments: args })
  check(`${tool} without a page errors cleanly`, r.isError === true && /bridge|no drive page/i.test(r.content[0].text), r.content[0].text.slice(0, 120))
}

// module checklist: counts computed from parts.json, every entry accounted for
const checklist = parse(await client.callTool({ name: 'get_module_checklist', arguments: {} }))
check('get_module_checklist accounts for every part', checklist.accounted === partsFile.parts.length && checklist.total_entries === partsFile.parts.length, `accounted=${checklist.accounted}/${checklist.total_entries}`)
check('get_module_checklist modules sum to total', checklist.modules.reduce((n, m) => n + m.entries, 0) === partsFile.parts.length)
check('get_module_checklist mirror warning on arms+legs', checklist.modules.filter((m) => m.mirror_warning).map((m) => m.id).join(',') === 'arms,legs')
check('parts list has no microphone (mic is out)', !/microphone|INMP441|retro chrome mic/i.test(JSON.stringify(partsFile.parts)))
const teardown = readFileSync(join(MCP, '..', 'public', 'teardown', 'index.html'), 'utf8')
check('teardown has no mic model/parts (mic is out)', !/INMP441|buildMic|id:'mic'|Retro chrome mic|addPart\('mic'|addDetail\('mic'/.test(teardown))
check('teardown credits Tetsuo + AgenC, 234 modeled', teardown.includes('@tetsuoai') && teardown.includes('@a_g_e_n_c') && teardown.includes('234 PARTS MODELED'))
check('get_module_checklist has no prices', !PRICE.test(JSON.stringify(checklist)))

// preflight without a page: structured refusal, no motion sent, never a crash
const pf = parse(await client.callTool({ name: 'preflight', arguments: { action: 'set_velocity' } }))
check('preflight without a page refuses cleanly', pf.ready === false && pf.sent_motion === false && /no live state/.test(pf.reasons.join(' ')), pf.reasons.join('; '))
const sg = await client.callTool({ name: 'set_guard', arguments: { enabled: true, max_joint_temp_c: 60 } })
check('set_guard without a page errors cleanly', sg.isError === true && /bridge|no drive page/i.test(sg.content[0].text))

await client.close()
console.log(`\nRESULT: ${failures === 0 ? 'ALL PASS' : failures + ' FAILED'}`)
process.exit(failures ? 1 : 0)
