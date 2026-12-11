// Canvas recording: tap to start, tap to stop, then share or download the clip.
type MR = typeof MediaRecorder
export function canRecord() { return typeof window !== 'undefined' && typeof (window as unknown as { MediaRecorder?: MR }).MediaRecorder !== 'undefined' && typeof HTMLCanvasElement.prototype.captureStream === 'function' }

export function attachRecorder(btn: HTMLButtonElement, getCanvas: () => HTMLCanvasElement | null) {
  if (!canRecord()) { btn.hidden = true; return }
  let rec: MediaRecorder | null = null
  let chunks: Blob[] = []
  let t0 = 0
  let timer = 0
  const idle = () => { btn.innerHTML = '<i class="rec-dot"></i>'; btn.setAttribute('aria-label', 'Record video'); btn.classList.remove('recording') }
  idle()
  const stamp = () => { const d = new Date(); const p = (n: number) => String(n).padStart(2, '0'); return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}` }
  const deliver = async (blob: Blob, ext: string) => {
    const name = `si01-${stamp()}.${ext}`
    const file = new File([blob], name, { type: blob.type })
    const nav = navigator as Navigator & { canShare?: (d: ShareData) => boolean }
    if (nav.share && nav.canShare && nav.canShare({ files: [file] })) {
      try { await nav.share({ files: [file], title: name }); return } catch (e) { if ((e as Error).name === 'AbortError') return }
    }
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob); a.download = name
    document.body.appendChild(a); a.click(); a.remove()
    setTimeout(() => URL.revokeObjectURL(a.href), 10000)
  }
  btn.addEventListener('click', () => {
    if (rec && rec.state === 'recording') { rec.stop(); return }
    const canvas = getCanvas()
    if (!canvas) return
    const types = ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm']
    const mime = types.find((t) => MediaRecorder.isTypeSupported(t)) || ''
    const stream = canvas.captureStream(30)
    chunks = []
    try { rec = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined) } catch { return }
    const r = rec
    r.ondataavailable = (e) => { if (e.data && e.data.size) chunks.push(e.data) }
    r.onstop = () => {
      clearInterval(timer); idle()
      stream.getTracks().forEach((t) => t.stop())
      const type = r.mimeType || mime || 'video/webm'
      void deliver(new Blob(chunks, { type }), type.includes('mp4') ? 'mp4' : 'webm')
    }
    r.start(250)
    t0 = Date.now()
    btn.classList.add('recording')
    const tick = () => { const s = Math.floor((Date.now() - t0) / 1000); btn.innerHTML = `<i class="rec-dot"></i><span>${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}</span>` }
    tick(); timer = window.setInterval(tick, 500)
    btn.setAttribute('aria-label', 'Stop recording')
  })
}
