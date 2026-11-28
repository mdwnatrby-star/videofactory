// STYLE: news (starter). Broadcast look: blue gradient, red BREAKING tag, headline panel with revealed bullet points,
// lower-third subtitles, ticker. One generic layout renders every scene type from its text fields.
// NOTE: this is a NEW simple style written for this package. The original news video's source was not recoverable.
(() => {
const x = document.getElementById('c').getContext('2d');
const K = '"Noto Kufi Arabic"', N = '"Noto Naskh Arabic"';
const O = E.out3, BK = E.back;
function fit(s, maxw, size, w = 900, f = K) { while (size > 16) { x.font = `${w} ${size}px ${f}`; if (x.measureText(s).width <= maxw) break; size -= 2 } return size }
function heading(sc) { return sc.title || sc.center || sc.question || sc.query || sc.chapter || '' }
function bullets(sc) {
  if (sc.chips) return sc.chips; if (sc.steps) return sc.steps.map(s => s.label); if (sc.items) return sc.items.map(s => s.label);
  if (sc.labels) return sc.labels.map(s => s.a + ' ' + s.b); if (sc.button) return [sc.button]; if (sc.query) return [sc.query]; return sc.ticker || [] }
function drawText(s, px, py, size, col, w = 900, maxw = 600, f = K) { size = fit(s, maxw, size, w, f); x.font = `${w} ${size}px ${f}`; x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(s, px, py) }
window.VF_RENDERERS = window.VF_RENDERERS || {}; window.VF_RENDERERS.news = {
  async init() {},
  render(t) {
    const k = shotIdx(t), sc = SC[k], lt = t - sc.t0;
    const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#0a1f4d'); g.addColorStop(1, '#16367a'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    // moving diagonal light bands + globe-like rings
    x.save(); x.globalAlpha = .08; x.fillStyle = '#fff'; for (let i = 0; i < 6; i++) { const o = ((t * 60 + i * 260) % 1700) - 300; x.beginPath(); x.moveTo(o, 0); x.lineTo(o + 80, 0); x.lineTo(o - 400 + 80, H); x.lineTo(o - 400, H); x.fill() } x.restore();
    x.strokeStyle = 'rgba(255,255,255,.08)'; x.lineWidth = 3; for (let i = 1; i < 6; i++) { x.beginPath(); x.arc(360, 560, i * 90 + (t * 12) % 90, 0, 7); x.stroke() }
    // top bar
    x.fillStyle = '#d7191c'; x.fillRect(0, 70, 220, 70); drawText(STORY.meta && STORY.meta.tag || 'عاجل', 110, 106, 44, '#fff', 900, 190);
    x.fillStyle = '#fff'; x.fillRect(220, 70, W - 220, 70); drawText(sc.chapter || '', 480, 106, 36, '#0a1f4d', 900, 400);
    // headline panel
    const a = O(lt / .5); x.save(); x.globalAlpha = a; x.translate(0, (1 - a) * 60);
    x.fillStyle = 'rgba(255,255,255,.96)'; x.fillRect(40, 220, W - 80, 230); x.fillStyle = '#d7191c'; x.fillRect(W - 52, 220, 12, 230);
    const h = heading(sc); x.font = `900 64px ${K}`; x.direction = 'rtl'; let size = 64, lines; for (;;) { x.font = `900 ${size}px ${K}`; lines = wrapAr(x, h, W - 160); if (lines.length * size * 1.25 <= 200 || size < 30) break; size -= 4 }
    x.fillStyle = '#0a1f4d'; x.textAlign = 'center'; x.textBaseline = 'middle'; lines.forEach((l, i) => x.fillText(l, 360, 335 + (i - (lines.length - 1) / 2) * size * 1.25)); x.restore();
    // bullet points
    const b = bullets(sc); b.slice(0, 5).forEach((s, i) => { const kk = BK((t - sc.cue(i / Math.max(1, b.length) * .85)) / .45); if (kk <= 0) return; const y = 520 + i * 110; x.save(); x.translate(360 + (1 - kk) * 300, y); x.fillStyle = 'rgba(255,255,255,.14)'; x.fillRect(-320, -40, 640, 80); x.fillStyle = '#ffd23f'; x.fillRect(300, -40, 8, 80); drawText(s, -10, 3, 40, '#fff', 700, 560); x.restore() });
    // lower third subtitles
    x.fillStyle = '#0a1f4d'; x.fillRect(0, 1030, W, 250); x.fillStyle = '#d7191c'; x.fillRect(0, 1030, W, 8);
    const s = subLines(x, t, 640, 46, N); const al = E.lin(s.lt / .15); x.textAlign = 'center'; x.textBaseline = 'middle'; x.globalAlpha = al; x.fillStyle = '#fff'; const lh = 66, y0 = 1130 - (s.lines.length - 1) * lh / 2; s.lines.forEach((l, i) => x.fillText(l, 360, y0 + i * lh)); x.globalAlpha = 1;
    // ticker
    x.fillStyle = '#d7191c'; x.fillRect(0, 1230, W, 50); const tk = ((STORY.meta && STORY.meta.ticker) || (sc.ticker || [STORY.meta && STORY.meta.title || ''])).join('   ◆   ') + '   ◆   '; x.font = `700 28px ${N}`; const sw = Math.max(300, x.measureText(tk).width); x.fillStyle = '#fff'; x.textAlign = 'right'; for (let i = 0; i < 4; i++) x.fillText(tk, ((t * 120) % sw) + i * sw, 1256);
    x.fillStyle = '#ffd23f'; x.fillRect(0, 1226, W * t / DUR, 5);
    // cut flash
    for (let c = 1; c < NS; c++) { const d = Math.abs(t - CUTS[c]); if (d < .12) { x.fillStyle = `rgba(255,255,255,${(1 - d / .12) * .8})`; x.fillRect(0, 0, W, H) } }
  }
};
})();
