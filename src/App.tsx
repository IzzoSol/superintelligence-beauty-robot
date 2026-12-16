import { useEffect, useState, useSyncExternalStore, useRef } from 'react'
import { Viewport, viewOpts } from './view/Scene'
import { sim } from './sim/sim'
import { GROUPS } from './sim/joints'
import { PRESET_NAMES } from './sim/poses'
import { SimControls } from './SimControls'
import { ctl, ctlSubscribe, ctlVersion, pause, start } from './api/simControl'
import { VirtualStick } from './VirtualStick'
import { attachRecorder } from './recorder'
import { CA_CSS, caFooterHTML, wireCopy } from './caFooter'
import { getGuard } from './api/driveApi'

const useSim = () => { useSyncExternalStore(sim.subscribe, sim.getVersion) }

function JointPanel() {
  useSim()
  const acc = useAccordion()
  const [open, setOpen] = useState<Record<string, boolean>>({ L_Hip: true, L_Knee: true, L_Ankle: true })
  return (
    <div className={'side' + acc.cls} onClick={acc.onClick} onKeyDown={acc.onKeyDown}>
      <h3 tabIndex={0} role="button" aria-expanded={acc.open}>Joints · 32 DOF</h3>
      {GROUPS.map((g) => {
        const sel = sim.selected === g.id
        const isOpen = open[g.id] || sel
        return (
          <div key={g.id} className={'group' + (sel ? ' sel' : '')}>
            <div className="gh" onClick={() => { setOpen({ ...open, [g.id]: !isOpen }); sim.selected = g.id; sim.notify() }}>
              <span>{g.label}</span><span style={{ color: 'var(--dim)' }}>{g.dofs.length} DOF {isOpen ? '▾' : '▸'}</span>
            </div>
            {isOpen && g.dofs.map((d) => (
              <div className="dof" key={d.name}>
                <label>
                  <span>{d.label}{d.source === 'placeholder' && <span className="ph">placeholder limits</span>}</span>
                  <span>{sim.out[d.name].toFixed(1)}°</span>
                </label>
                <input type="range" min={d.min} max={d.max} step={0.5} value={sim.target[d.name]} disabled={sim.mode === 'DAMP'}
                  onChange={(e) => { sim.setJoint(d.name, +e.target.value); sim.notify() }} />
              </div>
            ))}
          </div>
        )
      })}
    </div>
  )
}

function PosePanel() {
  useSim()
  const acc = useAccordion()
  const tl = sim.timeline
  const file = useRef<HTMLInputElement>(null)
  const exp = () => {
    const a = document.createElement('a')
    a.href = URL.createObjectURL(new Blob([sim.exportTimeline()], { type: 'application/json' }))
    a.download = 'si01-timeline.json'; a.click()
  }
  return (
    <div className={'sec' + acc.cls} onClick={acc.onClick} onKeyDown={acc.onKeyDown}>
      <h3 tabIndex={0} role="button" aria-expanded={acc.open}>Pose presets</h3>
      <div className="row">{PRESET_NAMES.map((p) => <button key={p} onClick={() => sim.exec(`pose ${p}`)}>{p}</button>)}</div>
      <h3>Timeline · {tl.keys.length} keyframes</h3>
      <div className="row">
        <button onClick={() => { sim.addKeyframe(); sim.notify() }}>+ keyframe</button>
        <button className="primary" onClick={() => (tl.playing ? sim.exec('pause') : sim.exec('play'))}>{tl.playing ? 'Pause' : 'Play'}</button>
        <label style={{ display: 'flex', alignItems: 'center', gap: 4 }}><input type="checkbox" checked={tl.loop} onChange={(e) => { tl.loop = e.target.checked; sim.notify() }} />loop</label>
        <button onClick={() => { sim.exec('timeline clear') }}>clear</button>
        <button onClick={exp}>export</button>
        <button onClick={() => file.current?.click()}>import</button>
        <input ref={file} type="file" accept="application/json" hidden onChange={async (e) => { const f = e.target.files?.[0]; if (f) sim.importTimeline(await f.text()); e.target.value = '' }} />
      </div>
      <div className="tlk">{tl.keys.map((k) => k.t.toFixed(1) + 's').join(' · ') || 'Pose the robot with the sliders, then add keyframes.'}{tl.playing && ` · t=${tl.time.toFixed(2)}s`}</div>
    </div>
  )
}

function Console() {
  useSim()
  const acc = useAccordion()
  const [text, setText] = useState('')
  const hist = useRef<string[]>([]); const hi = useRef(-1)
  const logRef = useRef<HTMLDivElement>(null)
  useEffect(() => { logRef.current?.scrollTo(0, 1e9) })
  const submit = () => { if (!text.trim()) return; hist.current.unshift(text); hi.current = -1; sim.exec(text); setText('') }
  return (
    <div className={'console' + acc.cls} onClick={acc.onClick} onKeyDown={acc.onKeyDown}>
      <h3 tabIndex={0} role="button" aria-expanded={acc.open}>Command console</h3>
      <div className="log" ref={logRef}>
        {sim.log.length === 0 && <div className="info">Type `help`. Try: pose wave · walk forward 2 · turn left 90 · kick</div>}
        {sim.log.map((l) => <div key={l.id} className={l.kind}>{l.kind === 'in' ? '> ' : ''}{l.text}</div>)}
      </div>
      <input type="text" value={text} placeholder="walk forward 2; turn left 90; kick" spellCheck={false}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={(e) => {
          e.stopPropagation()
          if (e.key === 'Enter') submit()
          if (e.key === 'ArrowUp') { hi.current = Math.min(hi.current + 1, hist.current.length - 1); setText(hist.current[hi.current] ?? '') }
          if (e.key === 'ArrowDown') { hi.current = Math.max(hi.current - 1, -1); setText(hist.current[hi.current] ?? '') }
        }} />
    </div>
  )
}

const mq = () => typeof window !== 'undefined' && window.matchMedia('(max-width:768px)').matches

/** Mobile accordion: collapsed by default; tapping the panel heading toggles it. */
function useAccordion() {
  const [open, setOpen] = useState(false)
  const onClick = (e: React.MouseEvent) => {
    if (!mq()) return
    if ((e.target as HTMLElement).closest('h3')) setOpen((o) => !o)
  }
  const onKeyDown = (e: React.KeyboardEvent) => {
    if (!mq()) return
    if ((e.key === 'Enter' || e.key === ' ') && (e.target as HTMLElement).closest('h3')) { e.preventDefault(); setOpen((o) => !o) }
  }
  return { cls: open ? ' m-open' : '', onClick, onKeyDown, open }
}

function ViewTools() {
  // Menlo pattern: on a phone the robot is full-screen first — controls start
  // hidden unless the user already saved an explicit choice.
  const [hidden, setHidden] = useState(() => {
    try {
      const saved = localStorage.getItem('si01-hide-controls')
      if (saved !== null) return saved === '1'
    } catch { /* ignore */ }
    try { return window.matchMedia('(max-width:768px)').matches } catch { return false }
  })
  const rec = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    document.body.classList.toggle('hide-controls', hidden)
    const fire = () => window.dispatchEvent(new Event('resize'))
    fire(); const t = setTimeout(fire, 280)
    return () => clearTimeout(t)
  }, [hidden])
  useEffect(() => { if (rec.current) attachRecorder(rec.current, () => document.querySelector<HTMLCanvasElement>('.center canvas')) }, [])
  return (
    <div className="view-tools">
      <button ref={rec} className="vt rec" type="button" />
      <button className="vt hide" type="button" aria-pressed={hidden} aria-label={hidden ? 'Show controls' : 'Hide controls'} title={hidden ? 'Show controls' : 'Hide controls'} aria-expanded={!hidden} onClick={() => { const next = !hidden; setHidden(next); try { localStorage.setItem('si01-hide-controls', next ? '1' : '0') } catch { /* ignore */ } }}>{hidden ? '▣ Show' : '⛶ Hide'}</button>
    </div>
  )
}

/** Mobile full-screen HUD (Menlo pattern): only a Start/Pause button and one short
 * status line overlaid on the robot, shown while controls are hidden on a phone.
 * The stick (thumb zone, bottom-right) and Kick FAB (bottom-left) are the
 * VirtualStick pieces, un-hidden for this mode in styles.css; the big mode
 * buttons stay overlaid on the left edge via .modes. */
function MobileHud() {
  useSim()
  useSyncExternalStore(ctlSubscribe, ctlVersion)
  const running = ctl.running && !ctl.paused
  return (
    <>
      <div className="overlay mobile-hud-status">{sim.mode} · {sim.mode === 'DAMP' ? 'damped' : 'armed'} · {ctl.speed.toFixed(2)} m/s</div>
      <button type="button" className="mobile-hud-start primary" onClick={() => (running ? pause() : start())}>{running ? '❚❚ Pause' : '▶ Start'}</button>
    </>
  )
}

function DrivePad() {
  const hold = (f: number, t: number) => ({
    onPointerDown: (e: React.PointerEvent) => { (e.target as HTMLElement).setPointerCapture(e.pointerId); sim.setDrive(f, t) },
    onPointerUp: () => sim.setDrive(0, 0), onPointerCancel: () => sim.setDrive(0, 0),
  })
  return (
    <div className="overlay pad">
      <span /><button type="button" aria-label="Drive forward" title="Forward (W / ↑)" {...hold(1, 0)}>▲</button><span />
      <button type="button" aria-label="Turn left" title="Turn left (A / ←)" {...hold(0, 1)}>◀</button>
      <button type="button" aria-label="Drive back" title="Back (S / ↓)" {...hold(-1, 0)}>▼</button>
      <button type="button" aria-label="Turn right" title="Turn right (D / →)" {...hold(0, -1)}>▶</button>
    </div>
  )
}

function About({ onClose }: { onClose: () => void }) {
  return (
    <div className="modal" onClick={onClose}>
      <div className="box" onClick={(e) => e.stopPropagation()}>
        <h3>About</h3>
        <p><b>Super Intelligence Beauty (SI-01)</b> drive app. A browser kinematic simulation: the gait and kick are procedural animation, the ball is the only physics body. Nothing here controls hardware.</p>
        <p style={{ color: 'var(--dim)' }}>The model is built from the SI-01 CAD parts sheet (design values, not measurements). Joint limits other than the ankle are placeholders.</p>
        <p style={{ color: 'var(--dim)' }}>Character created by Tetsuo (<a href="https://x.com/tetsuoai" target="_blank" rel="noopener noreferrer">@tetsuoai</a>) · AgenC (<a href="https://x.com/a_g_e_n_c" target="_blank" rel="noopener noreferrer">@a_g_e_n_c</a>).</p>
        <button onClick={onClose}>Close</button>
      </div>
    </div>
  )
}

function CaFoot() {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => { if (ref.current) wireCopy(ref.current) }, [])
  return <div ref={ref} className="ca-slot" dangerouslySetInnerHTML={{ __html: `<style>${CA_CSS}</style>${caFooterHTML()}` }} />
}

export default function App() {
  useSim()
  const [light, setLight] = useState(document.documentElement.classList.contains('light'))
  const [about, setAbout] = useState(false)
  const [, force] = useState(0)

  useEffect(() => {
    const keys = new Set<string>()
    const update = () => {
      const f = (keys.has('w') || keys.has('arrowup') ? 1 : 0) - (keys.has('s') || keys.has('arrowdown') ? 1 : 0)
      const t = (keys.has('a') || keys.has('arrowleft') ? 1 : 0) - (keys.has('d') || keys.has('arrowright') ? 1 : 0)
      sim.setDrive(f, t)
    }
    const typing = (e: KeyboardEvent) => ['INPUT', 'TEXTAREA'].includes((e.target as HTMLElement)?.tagName) && (e.target as HTMLInputElement).type !== 'range'
    const dn = (e: KeyboardEvent) => {
      if (typing(e) || e.metaKey || e.ctrlKey) return
      const k = e.key.toLowerCase()
      if ('wasd'.includes(k) && k.length === 1 || k.startsWith('arrow')) { e.preventDefault(); keys.add(k); update() }
      else if (k === 'k' && !e.repeat) sim.exec('kick')
      else if (k === 'r' && !e.repeat) sim.exec('reset ball')
      else if (k === ' ') { e.preventDefault(); sim.exec('stop') }
    }
    const up = (e: KeyboardEvent) => { keys.delete(e.key.toLowerCase()); update() }
    window.addEventListener('keydown', dn); window.addEventListener('keyup', up)
    window.addEventListener('blur', () => { keys.clear(); update() })
    return () => { window.removeEventListener('keydown', dn); window.removeEventListener('keyup', up) }
  }, [])

  const toggleTheme = () => {
    const next = !light
    setLight(next)
    document.documentElement.classList.toggle('light', next)
    document.documentElement.classList.toggle('dark', !next)
    try { localStorage.setItem('si01-drive-theme', next ? 'light' : 'dark') } catch { /* ignore */ }
  }
  const b = sim.base
  return (
    <div className="app">
      <header>
        <span className="title">Super Intelligence Beauty (SI-01)<small>Drive</small></span>
        <span className={'badge ' + sim.mode}>{sim.mode}</span>
        <button className="mode-btn" onClick={() => sim.exec('stand')}>Stand</button>
        <button className="mode-btn" onClick={() => sim.exec('balance')}>Balance</button>
        <button className="mode-btn" onClick={() => sim.exec('damp')}>Damp</button>
        <span className="spacer" />
        <button aria-pressed={viewOpts.follow} onClick={() => { viewOpts.follow = !viewOpts.follow; force((n) => n + 1) }} aria-label={`Follow camera ${viewOpts.follow ? 'on' : 'off'}`}>Follow: {viewOpts.follow ? 'on' : 'off'}</button>
        <button aria-pressed={viewOpts.com} onClick={() => { viewOpts.com = !viewOpts.com; force((n) => n + 1) }} aria-label={`Centre-of-mass marker ${viewOpts.com ? 'on' : 'off'}`}>COM: {viewOpts.com ? 'on' : 'off'}</button>
        <button onClick={toggleTheme}>{light ? 'Dark' : 'Light'}</button>
        <button onClick={() => setAbout(true)}>About</button>
      </header>
      <JointPanel />
      <div className="center">
        <Viewport light={light} />
        <div className="overlay hint">WASD / arrows drive · K kick · R reset ball · Space stop · click the robot to select a joint</div>
        <DrivePad />
        <div className="overlay modes" role="toolbar" aria-label="Mode">
          <button onClick={() => sim.exec('stand')}>Stand</button>
          <button onClick={() => sim.exec('balance')}>Balance</button>
          <button onClick={() => sim.exec('damp')}>Damp</button>
          <button onClick={() => sim.exec('reset all')}>Reset</button>
        </div>
        <SimControls />
        <VirtualStick />
        <ViewTools />
        <MobileHud />
        <div className="overlay tools">
          <button onClick={() => sim.exec('reset ball')}>Reset ball (R)</button>
          <button onClick={() => sim.exec('stop')}>Stop</button>
          <button onClick={() => sim.exec('reset all')}>Reset all</button>
        </div>
      </div>
      <div className="right">
        <PosePanel />
        <Console />
      </div>
      <div className="status">
        <b>Simulation only, no hardware connected</b>
        <span>action: {sim.describeAction()}</span>
        <span className="st-pos">x {b.x.toFixed(2)} m · z {b.z.toFixed(2)} m · heading {((b.heading * 180) / Math.PI).toFixed(0)}°</span>
        <span>v {sim.vx.toFixed(2)} m/s</span>
        <span>{sim.mode === 'DAMP' ? 'damped' : 'armed'} · guard {getGuard().enabled ? 'on' : 'off'} · dead-man {sim.holdUntil > performance.now() ? `${((sim.holdUntil - performance.now()) / 1000).toFixed(1)}s` : '—'} · state live</span>
        <span className="spacer" />
        <span className="st-note">kinematic simulation · ball: rigid-body physics</span>
      </div>
      <CaFoot />
      {about && <About onClose={() => setAbout(false)} />}
    </div>
  )
}
