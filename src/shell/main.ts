import './shell.css'
import { startIntro, INTRO_END, type Intro } from './intro'

const $ = <T extends HTMLElement>(s: string) => document.querySelector(s) as T
const home = $('#home')
const params = new URLSearchParams(location.search)
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
let intro: Intro | null = null
let introOver = false

function finishIntro() {
  if (introOver) return
  introOver = true
  home.classList.add('landed')
  home.classList.remove('playing')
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
    sec.appendChild(f)
  }
}
function render() {
  const r = routeOf()
  document.querySelectorAll<HTMLElement>('.view').forEach((v) => v.classList.toggle('on', v.id === (r || 'home')))
  document.querySelectorAll<HTMLAnchorElement>('.tabs a').forEach((a) => a.classList.toggle('active', a.dataset.route === r))
  if (r === 'drive' || r === 'teardown') frameFor(r)
  if (r !== '') finishIntro()
  if (!intro && r === '') bootIntro()
  intro?.setActive(r === '')
  window.scrollTo(0, 0)
}

function bootIntro() {
  const canvas = $<HTMLCanvasElement>('#stage')
  try {
    if (!reduce && !introOver) home.classList.add('playing')
    intro = startIntro(canvas, {
      onTime: (t) => {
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
window.addEventListener('keydown', (e) => { if (!introOver && ['Escape', 'Enter', ' '].includes(e.key)) { intro?.skip(); finishIntro() } })
window.addEventListener('hashchange', render)
if (routeOf() !== '') introOver = true
render()
