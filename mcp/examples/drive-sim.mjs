// Copyright 2026 Super Intelligence Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// Example (SIM only -- drives the browser simulation, never hardware):
// preflight, stand, drive forward briefly, stop. Character created by
// Tetsuo (@tetsuoai); AgenC: @a_g_e_n_c. Mic is out: no microphone
// anywhere in this project. Likeness is #1.
//
// Before running: open the Drive page with ?bridge=1 so it connects to
// the bridge (ws://127.0.0.1:8765, see docs/protocol.md), build the MCP
// server (`cd mcp && npm install && npm run build`), then pass the
// explicit flag so this file can never move the sim by accident:
//   node mcp/examples/drive-sim.mjs --i-opened-drive-bridge
// The 2 s dead-man stops the sim if commands stop arriving; this example
// also sends an explicit stop at the end.

import { Client } from '@modelcontextprotocol/sdk/client/index.js'
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

if (!process.argv.includes('--i-opened-drive-bridge')) {
  console.error('Refusing: open Drive with ?bridge=1 first, then re-run with --i-opened-drive-bridge')
  process.exit(2)
}

const MCP = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const transport = new StdioClientTransport({
  command: process.execPath,
  args: [join(MCP, 'dist', 'server.js')],
  stderr: 'inherit',
})
const client = new Client({ name: 'si01-example-drive', version: '0.1.0' })
await client.connect(transport)
const parse = (r) => JSON.parse(r.content[0].text)

try {
  const preflight = parse(await client.callTool({
    name: 'preflight', arguments: { action: 'set_velocity' },
  }))
  console.log(`preflight ready=${preflight.ready} sent_motion=${preflight.sent_motion}`)
  if (!preflight.ready) {
    for (const reason of preflight.reasons ?? []) console.log(`  - ${reason}`)
    process.exitCode = 1
  } else {
    console.log('stand:', JSON.stringify(parse(await client.callTool({
      name: 'set_mode', arguments: { mode: 'stand' },
    })).ok))
    const drive = parse(await client.callTool({
      name: 'set_velocity', arguments: { vx: 0.2, vyaw: 0, duration_ms: 1500 },
    }))
    console.log(`drive ok=${drive.ok} (walk cap 0.4 m/s; stops itself after 1.5 s)`)
    await new Promise((r) => setTimeout(r, 1700))
  }
} finally {
  const stop = await client.callTool({ name: 'stop', arguments: {} })
  console.log(`stop sent (isError=${stop.isError === true})`)
  await client.close()
}
