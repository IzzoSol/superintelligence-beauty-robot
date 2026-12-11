import { useEffect, useRef, useState } from 'react'
import { releaseStick, setStick } from './api/stick'
import { action } from './api/simControl'
import './virtualStick.css'

const R = 52 // px radius of travel

/** Circular virtual analog stick, shown on touch devices / narrow screens in place of the arrow pad. */
export function VirtualStick() {
  const base = useRef<HTMLDivElement>(null)
  const [knob, setKnob] = useState({ x: 0, y: 0, active: false })
  const id = useRef<number | null>(null)

  const move = (e: React.PointerEvent) => {
    const r = base.current!.getBoundingClientRect()
    let dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2)
    const d = Math.hypot(dx, dy)
    if (d > R) { dx *= R / d; dy *= R / d }
    setKnob({ x: dx, y: dy, active: true })
    setStick(dx / R, -dy / R)
  }
  const end = (e: React.PointerEvent) => {
    if (id.current !== e.pointerId) return
    id.current = null
    setKnob({ x: 0, y: 0, active: false })
    releaseStick()
  }
  useEffect(() => () => releaseStick(), [])

  return (
    <>
      <div ref={base} className="vstick" aria-label="Virtual stick: drag to walk and turn"
        onPointerDown={(e) => { id.current = e.pointerId; (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId); move(e) }}
        onPointerMove={(e) => { if (id.current === e.pointerId) move(e) }}
        onPointerUp={end} onPointerCancel={end}>
        <div className={'vknob' + (knob.active ? '' : ' spring')} style={{ transform: `translate(${knob.x}px, ${knob.y}px)` }} />
      </div>
      <button className="vkick" onClick={() => action('kick')} aria-label="Kick">Kick</button>
    </>
  )
}
