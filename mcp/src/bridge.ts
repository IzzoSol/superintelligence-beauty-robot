// Copyright 2026 Super Intelligence Beauty (SI-01) contributors
// SPDX-License-Identifier: Apache-2.0
//
// Hosts the local WebSocket bridge on ws://localhost:8765. The drive page connects
// to it when opened with ?bridge=1. Commands are forwarded to the page, which
// replies with its state.

import { WebSocketServer, WebSocket } from 'ws'

export const BRIDGE_PORT = Number(process.env.SI01_BRIDGE_PORT ?? 8765)
const HOST = '127.0.0.1'

let page: WebSocket | null = null
let nextId = 1
let listenError: string | null = null
const pending = new Map<number, { resolve: (v: BridgeReply) => void; timer: NodeJS.Timeout }>()

export interface BridgeReply { ok: boolean; error?: string; note?: string; result?: unknown; state?: Record<string, unknown> }

// Browser-origin allowlist: only the project's own drive page and local
// development pages may connect from a browser. Any other website the
// operator happens to have open is rejected at upgrade time. A missing
// Origin header means a non-browser local client (tests, local tools):
// localhost binding is not authentication, so that path is a sim
// convenience only and must never be wired to powered hardware as-is.
const ALLOWED_BROWSER_ORIGINS = new Set(['https://izzosol.github.io'])
export function originAllowed(origin: string | undefined): boolean {
  if (!origin) return true
  if (ALLOWED_BROWSER_ORIGINS.has(origin)) return true
  try {
    const u = new URL(origin)
    return u.protocol === 'http:' && (u.hostname === 'localhost' || u.hostname === '127.0.0.1')
  } catch { return false }
}

export function startBridgeServer() {
  const wss = new WebSocketServer({
    host: HOST,
    port: BRIDGE_PORT,
    verifyClient: ({ origin }: { origin?: string }, done: (ok: boolean, code?: number, msg?: string) => void) => {
      if (originAllowed(origin)) done(true)
      else done(false, 403, 'origin not allowlisted')
    },
  })
  wss.on('error', (e: NodeJS.ErrnoException) => {
    listenError = e.code === 'EADDRINUSE' ? `port ${BRIDGE_PORT} is already in use (another MCP server running?)` : e.message
    console.error(`[si01-mcp] bridge not started: ${listenError}`)
  })
  wss.on('listening', () => console.error(`[si01-mcp] bridge listening on ws://${HOST}:${BRIDGE_PORT}`))
  wss.on('connection', (ws) => {
    if (page && page.readyState === WebSocket.OPEN) page.close()
    page = ws
    ws.on('message', (raw) => {
      let m: { id?: number } & BridgeReply
      try { m = JSON.parse(String(raw)) } catch { return }
      if (typeof m.id === 'number' && pending.has(m.id)) {
        const p = pending.get(m.id)!
        clearTimeout(p.timer); pending.delete(m.id)
        p.resolve(m)
      }
    })
    const drop = () => { if (page === ws) page = null }
    ws.on('close', drop)
    ws.on('error', drop)
  })
}

export const bridgeConnected = () => !!page && page.readyState === WebSocket.OPEN
export const bridgeInfo = () => ({ url: `ws://${HOST}:${BRIDGE_PORT}`, listening: !listenError, error: listenError, browser_connected: bridgeConnected() })

export function sendCommand(cmd: string, extra: Record<string, unknown> = {}, timeoutMs = 3000): Promise<BridgeReply> {
  return new Promise((resolve) => {
    if (!bridgeConnected()) {
      resolve({ ok: false, error: `no drive page connected to the bridge on ws://localhost:${BRIDGE_PORT}${listenError ? ` (${listenError})` : ''}. Open the drive page with ?bridge=1, e.g. https://izzosol.github.io/superintelligence-beauty-robot/drive/?bridge=1` })
      return
    }
    const id = nextId++
    const timer = setTimeout(() => { pending.delete(id); resolve({ ok: false, error: `drive page did not reply within ${timeoutMs} ms` }) }, timeoutMs)
    pending.set(id, { resolve, timer })
    page!.send(JSON.stringify({ id, cmd, ...extra }))
  })
}
