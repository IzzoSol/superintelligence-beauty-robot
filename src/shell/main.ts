import './shell.css'
import { startIntro, INTRO_END, type Intro } from './intro'

const $ = <T extends HTMLElement>(s: string) => document.querySelector(s) as T
const home = $('#home')
const params = new URLSearchParams(location.search)
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
let intro: Intro | null = null
let introSeen = false
try { introSeen = sessionStorage.getItem('si01-intro-seen') === '1' && !params.has('intro') } catch { /* ignore */ }
let introOver = introSeen

function finishIntro() {
  if (introOver && home.classList.contains('landed')) return
  const skipWasFocused = document.activeElement === document.querySelector('.skip')
  introOver = true
  try { sessionStorage.setItem('si01-intro-seen', '1') } catch { /* ignore */ }
  home.classList.add('landed')
  home.classList.remove('playing')
  // the skip button is about to become visibility:hidden; don't drop focus to <body>
  if (skipWasFocused) document.querySelector<HTMLElement>('.landing .module')?.focus({ preventScroll: true })
}

function routeOf() { return (location.hash.replace(/^#\/?/, '').split('?')[0] || '') as '' | 'drive' | 'teardown' | 'api' }
function frameFor(id: 'drive' | 'teardown') {
  const sec = $('#' + id)
  if (!sec.querySelector('iframe')) {
    const f = document.createElement('iframe')
    const bridge = params.has('bridge') || /bridge=1/.test(location.hash)
    f.src = id === 'drive' ? `drive/${bridge ? '?bridge=1' : ''}` : 'teardown/'
    f.title = id === 'drive' ? 'Drive' : 'Teardown'
    f.allow = 'fullscreen'
    f.addEventListener('load', () => { if (id === 'teardown') applyTdHide() })
    sec.appendChild(f)
  }
}

/* Teardown hide button (shell overlay — the 1.96 MB teardown file itself is untouched):
   one tap hides the teardown header/panels/controls/tabBar/record button inside the
   same-origin iframe and makes the stage fill the viewport; the button stays visible
   outside the iframe so the panels can come back. Persists across visits. */
const tdHide = document.createElement('button')
tdHide.className = 'td-hide'
tdHide.type = 'button'
tdHide.setAttribute('aria-label', 'Hide teardown panels')
document.body.appendChild(tdHide)
let tdHidden = false
try { tdHidden = localStorage.getItem('si01-td-hide') === '1' } catch { /* ignore */ }
function applyTdHide() {
  tdHide.textContent = tdHidden ? '▣ Show' : '⛶ Hide'
  tdHide.setAttribute('aria-pressed', String(tdHidden))
  const f = document.querySelector<HTMLIFrameElement>('#teardown iframe')
  const doc = f?.contentDocument
  if (!doc) return
  doc.body.classList.toggle('td-hide-controls', tdHidden)
  let st = doc.getElementById('td-hide-style')
  if (!st) {
    st = doc.createElement('style')
    st.id = 'td-hide-style'
    st.textContent = 'body.td-hide-controls header, body.td-hide-controls .panel, body.td-hide-controls #controls, body.td-hide-controls #tabBar, body.td-hide-controls #tdTools, body.td-hide-controls #counterBar, body.td-hide-controls #stageHud { display:none !important } body.td-hide-controls #stageWrap { position:fixed !important; inset:0 !important; width:100vw !important; height:100dvh !important; z-index:5 !important; margin:0 !important }'
    doc.head.appendChild(st)
  }
  try { f?.contentWindow?.dispatchEvent(new Event('resize')) } catch { /* ignore */ }
}
tdHide.addEventListener('click', () => {
  tdHidden = !tdHidden
  try { localStorage.setItem('si01-td-hide', tdHidden ? '1' : '0') } catch { /* ignore */ }
  applyTdHide()
})
function render() {
  const r = routeOf()
  document.body.classList.toggle('td-route', r === 'teardown')
  document.querySelectorAll<HTMLElement>('.view').forEach((v) => v.classList.toggle('on', v.id === (r || 'home')))
  document.querySelectorAll<HTMLAnchorElement>('.tabs a').forEach((a) => a.classList.toggle('active', a.dataset.route === r))
  if (r === 'drive' || r === 'teardown') frameFor(r)
  if (r === 'teardown') applyTdHide()
  if (r !== '') finishIntro()
  if (!intro && r === '') bootIntro()
  intro?.setActive(r === '')
  window.scrollTo(0, 0)
}

function bootIntro() {
  const canvas = $<HTMLCanvasElement>('#stage')
  try {
    if (!reduce && !introOver) home.classList.add('playing')
    // tap the stage while the intro plays to skip cleanly (alongside Skip + Escape/Enter/Space)
    canvas.addEventListener('click', () => { if (!introOver) { intro?.skip(); finishIntro() } })
    const pr = document.querySelector<HTMLElement>('.progress')
    intro = startIntro(canvas, {
      onTime: (t) => {
        if (pr) pr.style.width = Math.min(100, (t / INTRO_END) * 100) + '%'
        if (t >= 0.2) home.classList.add('s1')
        if (t >= 2.9) home.classList.add('s2')
        if (t >= 5.6) home.classList.add('s3')
        if (t >= 6.2) home.classList.add('title')
        if (t >= 8.6) home.classList.add('title-out')
        if (t >= INTRO_END - 0.6) finishIntro()
      },
      onDone: finishIntro,
    })
    ;(window as unknown as { __intro: Intro }).__intro = intro
    if (reduce || introOver) { intro.skip(); finishIntro() }
  } catch (e) {
    console.warn('3D intro unavailable', e)
    finishIntro()
  }
  // watchdog: if the intro clock has not started moving within 6 s, go straight to the landing page
  setTimeout(() => { if (!introOver && (!intro || intro.time() < 1)) { intro?.skip(); finishIntro() } }, 6000)
}

$('.skip').addEventListener('click', () => { intro?.skip(); finishIntro() })
window.addEventListener('keydown', (e) => {
  if (introOver || !['Escape', 'Enter', ' '].includes(e.key)) return
  if ((e.target as HTMLElement)?.closest?.('a,button,input,textarea,select,[contenteditable]')) return
  if (e.key === ' ') e.preventDefault()
  intro?.skip(); finishIntro()
})
window.addEventListener('hashchange', render)
if (routeOf() !== '') introOver = true
render()
