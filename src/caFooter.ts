export const CA = 'F5eymT86pT8TEV81WbNviTX9RgyNTJ4jausUgfnipump'
export const CA_CSS = `.ca-foot{display:flex;align-items:center;justify-content:center;gap:6px;padding:4px 10px;font-size:11px;color:#9fb0c4;background:#070b11;border-top:1px solid #1f2d40;min-width:0}
.ca-foot code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:10.5px;color:#d6e2f0;word-break:break-all;user-select:all}
.ca-foot button{font:600 10.5px system-ui;color:#d9b545;background:transparent;border:1px solid #d9b54566;border-radius:6px;padding:2px 7px;cursor:pointer;flex:none}`
export function caFooterHTML() {
  return `<div class="ca-foot"><span>CA:</span><code>${CA}</code><button type="button" class="ca-copy" aria-label="Copy contract address">Copy</button></div>`
}
export function wireCopy(root: ParentNode = document) {
  root.querySelectorAll<HTMLButtonElement>('.ca-copy').forEach((b) => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(CA) } catch {
      const ta = document.createElement('textarea'); ta.value = CA; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy') } catch { /* ignore */ } ta.remove()
    }
    b.textContent = 'Copied'; setTimeout(() => (b.textContent = 'Copy'), 1500)
  }))
}
