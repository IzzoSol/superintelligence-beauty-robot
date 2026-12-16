// Copyright 2026 Super Intelligence Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// Example (SIM / data only, sends NO motion): connect to the SI-01 MCP
// server over stdio, read the published build data, and run preflight.
// Character created by Tetsuo (@tetsuoai); AgenC: @a_g_e_n_c.
// Mic is out: no microphone anywhere in this project. Likeness is #1.
//
// Run from the repo root, after `cd mcp && npm install && npm run build`:
//   node mcp/examples/data-and-preflight.mjs
// Preflight reports ready:false until the Drive page is open with
// ?bridge=1 -- that refusal is the expected, safe result with no page.

import { Client } from '@modelcontextprotocol/sdk/client/index.js'
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const MCP = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const transport = new StdioClientTransport({
  command: process.execPath,
  args: [join(MCP, 'dist', 'server.js')],
  stderr: 'inherit',
})
const client = new Client({ name: 'si01-example', version: '0.1.0' })
await client.connect(transport)

const parse = (r) => JSON.parse(r.content[0].text)
const { tools } = await client.listTools()
console.log(`tools (${tools.length}): ${tools.map((t) => t.name).sort().join(', ')}`)

const joints = parse(await client.callTool({ name: 'get_joints', arguments: {} }))
const dofs = joints.groups.flatMap((g) => g.dofs)
console.log(`joints: ${dofs.length} DOF (header says ${joints.dof})`)

const hip = parse(await client.callTool({
  name: 'get_parts', arguments: { subsystem: 'hip' },
}))
console.log(`hip parts: ${hip.count} of ${hip.total} (prices are never served)`)

const preflight = parse(await client.callTool({
  name: 'preflight', arguments: { action: 'set_velocity' },
}))
console.log(`preflight ready=${preflight.ready} sent_motion=${preflight.sent_motion}`)
for (const reason of preflight.reasons ?? []) console.log(`  - ${reason}`)

await client.close()
