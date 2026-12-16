import { useSyncExternalStore, useState } from 'react'
import { action, ctl, ctlSubscribe, ctlVersion, pause, reset, setRun, setSpeed, setTurn, start, stop, MAX_VX, MAX_YAW, RUN_MAX_VX } from './api/simControl'
import { bridgeRequested, installBridge } from './api/bridge'

let bridgeStatus = ''
const statusListeners = new Set<() => void>()
if (bridgeRequested()) {
  installBridge((s) => { bridgeStatus = s; statusListeners.forEach((f) => f()) })
}

export function SimControls() {
  useSyncExternalStore(ctlSubscribe, ctlVersion)
  const bridge = useSyncExternalStore((f) => { statusListeners.add(f); return () => { statusListeners.delete(f) } }, () => bridgeStatus)
  const [collapsed, setCollapsed] = useState(false)
  const active = ctl.running && !ctl.paused
  return (
    <div className={'overlay simctl' + (collapsed ? ' collapsed' : '')} role="toolbar" aria-label="Simulation controls">
      <button className="toggle" onClick={() => setCollapsed(!collapsed)} aria-expanded={!collapsed} aria-label={collapsed ? 'Show controls' : 'Hide controls'}>{collapsed ? '⌃ Controls' : '⌄'}</button>
      {!collapsed && active && <span className="mini">{ctl.speed.toFixed(2)} m/s</span>}
      <button className={'primary' + (active ? ' on' : '')} onClick={start} aria-label="Start or play">▶ Start</button>
      <button onClick={pause} disabled={!ctl.running} aria-label="Pause">❚❚ Pause</button>
      <button onClick={stop} aria-label="Stop">■ Stop</button>
      <button onClick={reset} aria-label="Reset pose and position">↺ Reset</button>
      <label className="ctl">
        <span>Speed <b>{ctl.speed.toFixed(2)}</b> m/s{ctl.run ? ' · run' : ''}</span>
        <input type="range" min={0} max={ctl.run ? RUN_MAX_VX : MAX_VX} step={0.01} value={ctl.speed} onChange={(e) => setSpeed(+e.target.value)} aria-label="Forward speed" />
      </label>
      <label className="ctl">
        <span>Turn <b>{ctl.turn.toFixed(2)}</b> rad/s</span>
        <input type="range" min={-MAX_YAW} max={MAX_YAW} step={0.05} value={ctl.turn} onChange={(e) => setTurn(+e.target.value)} onDoubleClick={() => setTurn(0)} aria-label="Turn rate" />
      </label>
      <button onClick={() => action('wave')}>Wave</button>
      <button className="kick-btn" onClick={() => action('kick')}>Kick</button>
      <button className={ctl.run ? 'on' : ''} onClick={() => setRun(!ctl.run)} aria-pressed={ctl.run} title={ctl.run ? 'Run mode on: speed cap 1.6 m/s, running gait' : 'Run mode off: speed cap 0.4 m/s, walking gait'}>Run</button>
      {bridge === 'connected' && <span className={'bridge ' + bridge} title="Local MCP bridge (ws://localhost:8765)">bridge: {bridge}</span>}
    </div>
  )
}
