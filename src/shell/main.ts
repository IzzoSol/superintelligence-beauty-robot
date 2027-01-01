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
/* Manual banner inside the teardown (shell overlay, same pattern as the hide
   button — the teardown file itself stays untouched): the manual's cream page
   strip with her complete form, linking out to THE PUT-TOGETHER. */
function ensureTdBanner(doc: Document) {
  if (!doc.body || doc.getElementById('manualBanner')) return
  const bar = doc.createElement('div')
  bar.id = 'manualBanner'
  bar.setAttribute('style', 'display:flex;align-items:center;gap:12px;background:#f4f1e8;color:#17202e;border-bottom:2px solid #d9b545;padding:8px 14px;font:14px/1.4 ui-sans-serif,system-ui,sans-serif')
  bar.innerHTML = '<img src="data:image/jpeg;base64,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" alt="SI-01 — face and cap emblem close-up" style="height:46px;width:46px;object-fit:cover;border-radius:5px;border:1px solid #c9c2ab;display:block;flex:none">'
    + '<div style="min-width:0"><div style="font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:#8a6d1f;font-weight:700">The build manual</div>'
    + '<div style="font-size:13px;color:#3c4657">Build her stage by stage — <b style="color:#101725">THE PUT-TOGETHER</b>, every part the real part.</div></div>'
    + '<a href="../put-together.html" target="_top" style="margin-left:auto;flex:none;font-weight:700;font-size:12.5px;letter-spacing:.06em;color:#101725;text-decoration:none;border:1px solid #8a6d1f;border-radius:8px;padding:7px 12px">Open ›</a>'
  doc.body.insertBefore(bar, doc.body.firstChild)
}
function applyTdHide() {
  tdHide.textContent = tdHidden ? '▣ Show' : '⛶ Hide'
  tdHide.setAttribute('aria-pressed', String(tdHidden))
  const f = document.querySelector<HTMLIFrameElement>('#teardown iframe')
  const doc = f?.contentDocument
  if (!doc) return
  ensureTdBanner(doc)
  doc.body.classList.toggle('td-hide-controls', tdHidden)
  let st = doc.getElementById('td-hide-style')
  if (!st) {
    st = doc.createElement('style')
    st.id = 'td-hide-style'
    st.textContent = 'body.td-hide-controls header, body.td-hide-controls .panel, body.td-hide-controls #controls, body.td-hide-controls #tabBar, body.td-hide-controls #tdTools, body.td-hide-controls #counterBar, body.td-hide-controls #stageHud, body.td-hide-controls #manualBanner { display:none !important } body.td-hide-controls #stageWrap { position:fixed !important; inset:0 !important; width:100vw !important; height:100dvh !important; z-index:5 !important; margin:0 !important }'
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
