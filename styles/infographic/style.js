// STYLE: advanced infographic. Canvas2D with real 3D projection (wireframe orb), isometric extruded tiles,
// kinetic type, diagrams, audio-reactive radial bars, odometer, wipes. Light editorial palette.
// Scene types: hook, hub, input, steps, cards, timeline, cta
(() => {
const cv = document.getElementById('c'), x = cv.getContext('2d');
const INK = '#14213d', ORG = '#ff6b35', TEAL = '#0fa3a3', PAPER = '#f3ecdc', YEL = '#ffd23f', VIO = '#7b6cf6';
const KUFI = '"Noto Kufi Arabic"';
const O = E.out3, IO = E.inOut, BK = E.back, EL = E.elastic;
const ICONSET = ['doc', 'shield', 'check', 'lock', 'med'];
function fit(s, maxw, size, w = '900') { while (size > 16) { x.font = `${w} ${size}px ${KUFI}`; if (x.measureText(s).width <= maxw) break; size -= 2 } return size }
function txt(s, px, py, size, col, w = '900', al = 'center', rot = 0, sc = 1, maxw = 0) { if (maxw) size = fit(s, maxw, size, w); x.save(); x.translate(px, py); x.rotate(rot); x.scale(sc, sc); x.font = `${w} ${size}px ${KUFI}`; x.direction = 'rtl'; x.textAlign = al; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(s, 0, 0); x.restore() }
function tw(s, size, w = '900') { x.font = `${w} ${size}px ${KUFI}`; return x.measureText(s).width }
function bg(t) { x.fillStyle = PAPER; x.fillRect(0, 0, W, H);
  x.strokeStyle = 'rgba(20,33,61,.07)'; x.lineWidth = 2; const o = (t * 18) % 60; for (let i = -1; i < 14; i++) { x.beginPath(); x.moveTo(i * 60 - o, 0); x.lineTo(i * 60 - o, H); x.stroke() } for (let j = -1; j < 23; j++) { x.beginPath(); x.moveTo(0, j * 60 + o); x.lineTo(W, j * 60 + o); x.stroke() }
  x.fillStyle = 'rgba(255,107,53,.18)'; for (let i = 0; i < 9; i++) for (let j = 0; j < 9; j++) { const r = 5 - (i + j) * .28; if (r > 0) { x.beginPath(); x.arc(30 + i * 22, 150 + j * 22, r, 0, 7); x.fill() } } }
function card(px, py, w, h, col, sh = 10) { x.fillStyle = INK; rr(x, px + sh, py + sh, w, h, 22); x.fill(); x.fillStyle = col; rr(x, px, py, w, h, 22); x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke() }
function proj(p, rx, ry, cx, cy, f) { let [a, b, c] = p; const cy_ = Math.cos(ry), sy = Math.sin(ry);[a, c] = [a * cy_ + c * sy, -a * sy + c * cy_]; const cx_ = Math.cos(rx), sx = Math.sin(rx);[b, c] = [b * cx_ - c * sx, b * sx + c * cx_]; const k = f / (f + c + 3); return [cx + a * k * f * .35, cy + b * k * f * .35, k] }
const SCN = {
  hook(sc, t, lt) {
    const k = BK(lt / .5); x.save(); x.translate(360, 520); x.rotate(-.07);
    x.fillStyle = INK; rr(x, -290 * k + 14, -150 * k + 14, 580 * k, 300 * k, 26); x.fill(); x.fillStyle = ORG; rr(x, -290 * k, -150 * k, 580 * k, 300 * k, 26); x.fill(); x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); x.restore();
    txt(sc.title, 360, 520, 200 * k, '#fff', '900', 'center', -.07, 1, 500);
    for (let i = 0; i < 3; i++) { const r = ((lt * 1.2 + i * .33) % 1); x.strokeStyle = `rgba(255,107,53,${.7 * (1 - r)})`; x.lineWidth = 8 * (1 - r); x.beginPath(); x.arc(360, 520, 180 + r * 420, 0, 7); x.stroke() }
    x.fillStyle = INK; x.fillRect(0, 760, W, 70); const tick = (sc.ticker || []).join('  ◆  ') + '  ◆  '; x.font = `700 34px ${KUFI}`; const sw = Math.max(200, x.measureText(tick).width); x.save(); x.direction = 'rtl'; x.fillStyle = YEL; x.textBaseline = 'middle'; x.textAlign = 'right'; for (let i = 0; i < 4; i++) x.fillText(tick, ((lt * 160) % sw) + i * sw, 796); x.restore();
    txt(sc.date || '', 360, 900, 48, INK, '700', 'center', 0, O((lt - .5) / .5));
  },
  hub(sc, t, lt) {
    const a = O(lt / .6), cx = 360, cy = 560, rx = .35, ry = lt * .8; x.lineWidth = 3;
    for (let i = 0; i < 7; i++) { const lat = -1.2 + i * .4; x.strokeStyle = i % 2 ? TEAL : INK; x.beginPath(); for (let j = 0; j <= 40; j++) { const lo = j / 40 * 6.283; const q = proj([Math.cos(lat) * Math.cos(lo) * 1.3, Math.sin(lat) * 1.3, Math.cos(lat) * Math.sin(lo) * 1.3], rx, ry, cx, cy, 520 * a); j ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]) } x.stroke() }
    for (let i = 0; i < 6; i++) { x.strokeStyle = 'rgba(20,33,61,.55)'; x.beginPath(); for (let j = 0; j <= 40; j++) { const la = j / 40 * 6.283, lo = i * .52; const q = proj([Math.cos(la) * Math.cos(lo) * 1.3, Math.sin(la) * 1.3, Math.cos(la) * Math.sin(lo) * 1.3], rx, ry, cx, cy, 520 * a); j ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]) } x.stroke() }
    x.fillStyle = INK; x.beginPath(); x.arc(cx, cy, 92 * a, 0, 7); x.fill(); x.fillStyle = ORG; x.beginPath(); x.arc(cx, cy, 80 * a, 0, 7); x.fill(); txt(sc.center, cx, cy, 64 * a, '#fff', '900', 'center', 0, 1, 130 * a + 1);
    const chips = sc.chips || [];
    chips.forEach((s, i) => { const k = BK((t - sc.cue(i / Math.max(1, chips.length) * .8)) / .5); if (k <= 0) return; const ang = lt * .7 + i * 2.1, rad = 300; const px = cx + Math.cos(ang) * rad, py = cy + Math.sin(ang) * rad * .38 + (i - 1) * 150;
      x.strokeStyle = INK; x.lineWidth = 3; x.setLineDash([8, 8]); x.beginPath(); x.moveTo(cx, cy); x.lineTo(px, py); x.stroke(); x.setLineDash([]);
      const sz = fit(s, 330, 34, '700'); const w = tw(s, sz, '700') + 50; x.save(); x.translate(Math.min(Math.max(px, w / 2 + 10), W - w / 2 - 10), py); x.scale(k, k); card(-w / 2, -34, w, 68, i == 1 ? TEAL : YEL, 6); txt(s, 0, 2, sz, i == 1 ? '#fff' : INK, '700'); x.restore() });
    const ka = O((t - sc.cue(.75)) / .4); if (ka > 0 && sc.stamp) { card(110, 920, 500, 110, INK, 8); txt(sc.stamp, 360, 978, 76, '#fff', '900', 'center', 0, ka, 460) }
  },
  input(sc, t, lt) {
    const A = envAt(t), cx = 360, cy = 420;
    for (let i = 0; i < 48; i++) { const a = i / 48 * 6.283 - 1.57; const v = .25 + .75 * Math.abs(Math.sin(i * 1.7 + t * 6)) * Math.min(1, A * 1.2 + .2); const r0 = 130, r1 = r0 + 120 * v * O(lt / .5); x.strokeStyle = i % 3 ? INK : ORG; x.lineWidth = 9; x.lineCap = 'round'; x.beginPath(); x.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); x.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); x.stroke() }
    x.fillStyle = ORG; x.beginPath(); x.arc(cx, cy, 96 + A * 14, 0, 7); x.fill(); x.lineWidth = 6; x.strokeStyle = INK; x.stroke(); drawIcon(x, 'mic', cx - 45, cy - 45, 90, '#fff', INK, 5);
    card(80, 700, 560, 120, '#fff', 8); const full = sc.query; const p = E.lin((t - sc.cue(.05)) / (sc.d * .5)); const n = Math.floor(p * full.length); txt(full.slice(0, n), 600, 762, 48, INK, '700', 'right'); if (Math.floor(t * 2.5) % 2 == 0) txt('|', 600 - tw(full.slice(0, n), 48, '700') - 16, 762, 56, ORG, '400', 'center');
    const c0 = t - sc.cue(.62); (sc.chips || []).forEach((s, i) => { const yy = 900 + i * 120; const k = BK((c0 - i * .35) / .4); if (k <= 0) return; x.save(); x.translate(360, yy); x.scale(k, k); const sz = fit(s, 460, 46, '700'); const w = tw(s, sz, '700') + 60; card(-w / 2, -40, w, 80, YEL, 6); txt(s, 0, 3, sz, INK, '700'); const st = O((c0 - .9 - i * .35) / .35); x.strokeStyle = ORG; x.lineWidth = 9; x.beginPath(); x.moveTo(w / 2, -4); x.lineTo(w / 2 - w * st, -4); x.stroke(); x.restore() });
  },
  steps(sc, t, lt) {
    const st = sc.steps, n = st.length, gap = Math.min(210, 690 / Math.max(1, n - 1)), ys = st.map((_, i) => 200 + i * gap);
    st.forEach((s, i) => { const t0 = sc.cue(i / n * .9); const k = O((t - t0) / .5);
      if (i > 0) { const pk = E.lin((t - t0 + .4) / .4); x.strokeStyle = INK; x.lineWidth = 8; x.beginPath(); x.moveTo(360, ys[i - 1] + 70); x.lineTo(360, ys[i - 1] + 70 + (ys[i] - ys[i - 1] - 140) * pk); x.stroke(); if (pk >= 1) { x.fillStyle = INK; x.beginPath(); x.moveTo(340, ys[i] - 78); x.lineTo(380, ys[i] - 78); x.lineTo(360, ys[i] - 58); x.fill() } }
      if (k <= 0) return; x.save(); x.translate(360, ys[i]); x.scale(.7 + .3 * k, .7 + .3 * k); x.globalAlpha = k; const gate = !!s.gate; const unlocked = gate && t > t0 + .7;
      card(-250, -66, 500, 132, gate ? (unlocked ? TEAL : ORG) : '#fff', 8); x.fillStyle = gate ? 'rgba(255,255,255,.3)' : [ORG, TEAL, YEL][i % 3]; x.beginPath(); x.arc(170, 0, 46, 0, 7); x.fill(); x.lineWidth = 4; x.strokeStyle = INK; x.stroke(); drawIcon(x, unlocked ? 'check' : (s.icon || ICONSET[i % 5]), 140, -30, 60, INK, INK, 5);
      txt(s.label, -30, 2, 42, gate ? '#fff' : INK, '900', 'center', 0, 1, 330); x.restore() });
    if (sc.toggle) { const t0 = sc.cue(.75); const fa = O((t - t0) / .5); if (fa > 0) { const on = t > t0 + .7; x.save(); x.globalAlpha = fa; txt(sc.toggle, 470, 1010, 44, INK, '900', 'center', 0, 1, 260); card(120, 975, 180, 70, on ? TEAL : '#ccc', 6); const kx = on ? 260 : 160; x.fillStyle = '#fff'; x.beginPath(); x.arc(kx, 1010, 26, 0, 7); x.fill(); x.lineWidth = 4; x.strokeStyle = INK; x.stroke(); x.restore() } }
  },
  cards(sc, t, lt) {
    const items = sc.items, n = items.length; const cols = [TEAL, ORG, YEL, VIO]; const POS = n <= 2 ? [[240, 440], [480, 560]] : [[360, 400], [560, 520], [160, 520], [360, 650]];
    txt(sc.title, 360, 200, 80, INK, '900', 'center', 0, 1, 640);
    items.forEach((it, i) => { const t0 = sc.cue(i / n * .85); const k = BK((t - t0) / .6); if (k <= 0) return; const [cx, cy] = POS[i]; const h = 60 * k + 8 * Math.sin(t * 2 + i); const w = 110, d = 64;
      const top = [[cx, cy - h - d], [cx + w, cy - h], [cx, cy - h + d], [cx - w, cy - h]];
      x.fillStyle = 'rgba(20,33,61,.2)'; x.beginPath(); x.ellipse(cx + 20, cy + 30, w * 1.05, d * 1.05, 0, 0, 7); x.fill();
      x.fillStyle = INK; x.beginPath(); x.moveTo(top[3][0], top[3][1]); x.lineTo(top[2][0], top[2][1]); x.lineTo(top[2][0], top[2][1] + h); x.lineTo(top[3][0], top[3][1] + h); x.fill();
      x.fillStyle = '#0b1428'; x.beginPath(); x.moveTo(top[2][0], top[2][1]); x.lineTo(top[1][0], top[1][1]); x.lineTo(top[1][0], top[1][1] + h); x.lineTo(top[2][0], top[2][1] + h); x.fill();
      x.fillStyle = cols[i % 4]; x.beginPath(); top.forEach((p, q) => q ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.closePath(); x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke();
      drawIcon(x, it.icon || ICONSET[i % 5], cx - 40, cy - h - 60, 80, '#fff', INK, 5); txt(it.label, cx, cy + d + 34, 36, INK, '900', 'center', 0, 1, 230) });
  },
  timeline(sc, t, lt) {
    const labs = sc.labels, n = labs.length; const t0 = sc.t0 + .2, span = Math.max(1.2, sc.d - 1.4); const p = E.lin((t - t0) / span);
    const x0 = 100, x1 = 620, y = 520; x.strokeStyle = INK; x.lineWidth = 10; x.lineCap = 'round'; x.beginPath(); x.moveTo(x1, y); x.lineTo(x1 - (x1 - x0) * p, y); x.stroke();
    labs.forEach((m, i) => { const px = x1 - (x1 - x0) * i / (n - 1); const k = O((p * (n - 1) - i + .3) / .5); if (k <= 0) return; x.fillStyle = i == n - 1 ? ORG : YEL; x.beginPath(); x.arc(px, y, 24 * k, 0, 7); x.fill(); x.lineWidth = 5; x.strokeStyle = INK; x.stroke(); x.save(); x.translate(px, y + 70); x.rotate(.6); txt(m.a, 0, 0, 36 * k, INK, '700', 'right'); x.restore() });
    const yearK = IO((t - (t0 + span * .75)) / .9); card(120, 170, 480, 230, INK, 10); x.save(); x.beginPath(); x.rect(130, 180, 460, 210); x.clip();
    const off = yearK * 200; txt(sc.from_val, 360, 285 + off, 170, '#fff', '900', 'center', 0, 1, 440); txt(sc.to_val, 360, 285 + off - 200, 170, YEL, '900', 'center', 0, 1, 440); x.restore();
    const ra = O((t - (t0 + span * .8)) / .5); if (ra > 0 && sc.badge) { x.save(); x.globalAlpha = ra; card(90, 640, 540, 130, ORG, 8); txt(sc.badge, 360, 705, 72, '#fff', '900', 'center', 0, 1, 500); x.restore() }
    for (let i = 0; i < 5; i++) { const bh = 40 + i * 32; const k = O((t - (t0 + span * .3) - i * .12) / .5); x.fillStyle = i == 4 ? ORG : TEAL; x.fillRect(150 + i * 88, 1030 - bh * k, 60, bh * k); x.strokeStyle = INK; x.lineWidth = 4; x.strokeRect(150 + i * 88, 1030 - bh * k, 60, bh * k) }
  },
  cta(sc, t, lt) {
    const qa = BK((t - sc.t0 - .1) / .5), sh = Math.sin(t * 3) * .02;
    if (qa > 0) { x.save(); x.translate(360, 430); x.rotate(-.05 + sh); x.scale(qa, qa); card(-310, -110, 620, 220, '#fff', 12); txt(sc.question, 0, 5, 70, INK, '900', 'center', 0, 1, 560); x.restore() }
    const tf = sc.cue(.55), fa = EL((t - tf) / .8); if (t > tf) { x.save(); x.translate(360, 760); x.rotate(.04); const pu = 1 + .05 * Math.sin((t - tf) * 6); x.scale(Math.max(0, fa) * pu, Math.max(0, fa) * pu); card(-200, -70, 400, 140, ORG, 10); txt(sc.button, 0, 5, 80, '#fff', '900', 'center', 0, 1, 340); x.restore() }
    const r = rng(3); for (let i = 0; i < 30; i++) { const sx = r() * W, sp = 40 + r() * 80, ph = r() * 9; const yy = ((lt * sp + ph * 100) % 1100) + 60; x.fillStyle = [ORG, TEAL, YEL, INK][i % 4]; x.beginPath(); x.arc(sx + Math.sin(t + ph) * 20, yy, 5 + r() * 6, 0, 7); x.fill() }
  }
};
const WIPE = [ORG, TEAL, INK, YEL, ORG, TEAL];
const clampB = (v, a) => Math.max(a, Math.min(1, v));
window.VF_RENDERERS = window.VF_RENDERERS || {}; window.VF_RENDERERS.infographic = {
  async init() { for (const sc of SC) if (visualLanguageOf(sc) === 'infographic' && !SCN[sc.type]) throw new Error('unknown infographic scene type ' + sc.type) },
  render(t) {
    const k = shotIdx(t), sc = SC[k], lt = t - sc.t0; bg(t);
    x.save(); if (k == 0 && lt < .5) x.translate(Math.sin(t * 90) * 10 * (1 - lt / .5), Math.cos(t * 77) * 10 * (1 - lt / .5)); SCN[sc.type](sc, t, lt); x.restore();
    for (let c = 1; c < NS; c++) { const d = t - CUTS[c], hw = .28; if (Math.abs(d) >= hw) continue; const u = (d + hw) / (2 * hw); x.fillStyle = WIPE[(c - 1) % 6]; const a = u < .5 ? IO(u * 2) : 1 - IO((u - .5) * 2);
      if (c % 3 == 1) { x.fillRect(0, 0, W, H * a) } else if (c % 3 == 2) { x.beginPath(); x.arc(360, 640, a * 1100, 0, 7); x.fill() } else { const n = 8; for (let i = 0; i < n; i++) { const w = W / n, h = a * H; x.fillRect(i * w, i % 2 ? H - h : 0, w + 1, h) } } }
    x.fillStyle = INK; x.fillRect(0, 1060, W, 220);
    const s = subLines(x, t, 620, 46, '"Noto Naskh Arabic"'); const al = E.lin(s.lt / .15); x.textAlign = 'center'; x.textBaseline = 'middle'; const lh = 66, y0 = 1170 - (s.lines.length - 1) * lh / 2;
    s.lines.forEach((l, i) => { const w = x.measureText(l).width + 36; x.fillStyle = YEL; x.globalAlpha = al; rr(x, 360 - w / 2, y0 + i * lh - 30, w, 60, 12); x.fill(); x.fillStyle = INK; x.fillText(l, 360, y0 + i * lh + 2 + (1 - al) * 8); x.globalAlpha = 1 });
    for (let i = 0; i < NS; i++) { const a = E.lin((t - CUTS[i]) / (CUTS[i + 1] - CUTS[i])); const sw = (W - 40 - (NS - 1) * 8) / NS; x.fillStyle = 'rgba(255,255,255,.25)'; x.fillRect(20 + i * (sw + 8), 1070, sw, 8); x.fillStyle = ORG; x.fillRect(20 + i * (sw + 8), 1070, sw * a, 8) }
    if (k == NS - 1 && STORY.meta && STORY.meta.source_line) { x.font = '700 22px "Noto Naskh Arabic"'; x.fillStyle = 'rgba(20,33,61,.8)'; x.textAlign = 'center'; x.fillText(STORY.meta.source_line, 360, 1030) }
  }
};
})();
