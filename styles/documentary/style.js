// STYLE: documentary cinematic. WebGL 3D scene engine (core/gl3d.js): perspective layers, camera moves,
// depth-of-field, bloom, grain, dust, light leaks, letterbox HUD with Arabic subtitles.
// Scene types: hook, hub, input, steps, cards, timeline, cta  (see archive/docs/SCENE_TYPES.md)
(() => {
const TH = Math.tan(19 * Math.PI / 180);
const fillWH = (d, m = 1) => [W / H * 2 * TH * d * m, 2 * TH * d * m];
const yAt = (d, f) => (f - .5) * 2 * TH * d;
let gl, T = {}, hud, hctx, htex, G = 1;
const A = STORY.assets || {};
const K = '"Noto Kufi Arabic"';
function gradTex(stops, w = 8, h = 512, horiz = false) { const c = mk(w, h), x = c.getContext('2d'); const g = horiz ? x.createLinearGradient(0, 0, w, 0) : x.createLinearGradient(0, 0, 0, h); for (const [p, col] of stops) g.addColorStop(p, col); x.fillStyle = g; x.fillRect(0, 0, w, h); return c }
function radTex(s, stops) { const c = mk(s, s), x = c.getContext('2d'); const g = x.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2); for (const [p, col] of stops) g.addColorStop(p, col); x.fillStyle = g; x.fillRect(0, 0, s, s); return c }
function skylineCanvas(seed, hMin, hMax, col, winP, spire, warm) {
  const c = mk(1600, 800), x = c.getContext('2d'), r = rng(seed); let px = -20;
  while (px < 1620) { const w = 26 + r() * 72, h = hMin + r() * (hMax - hMin); x.fillStyle = col; x.fillRect(px, 800 - h, w, h);
    if (r() < .18) x.fillRect(px + w * .35, 800 - h - 20 - r() * 40, w * .3, 60);
    for (let wy = 800 - h + 12; wy < 790; wy += 13) for (let wx = px + 6; wx < px + w - 6; wx += 10) { if (r() < winP) { const a = .35 + r() * .65; x.fillStyle = warm ? `rgba(255,${190 + r() * 50 | 0},${90 + r() * 60 | 0},${a})` : `rgba(170,215,255,${a})`; x.fillRect(wx, wy, 4, 6) } }
    px += w + r() * 5 }
  if (spire) { const cx = 800; x.fillStyle = col; x.beginPath(); x.moveTo(cx - 46, 800); x.lineTo(cx - 34, 330); x.lineTo(cx - 14, 190); x.lineTo(cx - 4, 60); x.lineTo(cx, 10); x.lineTo(cx + 4, 60); x.lineTo(cx + 14, 190); x.lineTo(cx + 34, 330); x.lineTo(cx + 46, 800); x.closePath(); x.fill();
    x.fillStyle = 'rgba(255,210,150,.55)'; for (let y = 60; y < 780; y += 9) { const half = Math.max(3, 46 * ((y - 10) / 790)); x.fillRect(cx - half * .5, y, 2, 4); x.fillRect(cx + half * .5, y, 2, 4) } }
  return c }
function cloudsCanvas(seed, col) { const c = mk(1024, 512), x = c.getContext('2d'), r = rng(seed); x.filter = 'blur(14px)'; for (let i = 0; i < 34; i++) { x.fillStyle = `rgba(${col},${.05 + r() * .16})`; x.beginPath(); x.ellipse(r() * 1024, 120 + r() * 280, 60 + r() * 200, 6 + r() * 16, 0, 0, 7); x.fill() } return c }
function glassNode(label, icon, hue) { const c = mk(512, 640), x = c.getContext('2d');
  const g = x.createRadialGradient(256, 230, 20, 256, 230, 200); g.addColorStop(0, `hsla(${hue},90%,65%,.35)`); g.addColorStop(.7, `hsla(${hue},90%,55%,.12)`); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.beginPath(); x.arc(256, 230, 230, 0, 7); x.fill();
  x.lineWidth = 10; x.strokeStyle = `hsla(${hue},95%,72%,.95)`; x.beginPath(); x.arc(256, 230, 150, 0, 7); x.stroke(); x.lineWidth = 2; x.strokeStyle = 'rgba(255,255,255,.7)'; x.beginPath(); x.arc(256, 230, 164, 0, 7); x.stroke();
  drawIcon(x, icon, 196, 170, 120, `hsla(${hue},95%,80%,.95)`, '#0a1428', 5);
  fitText(x, label, 440, 46, 700, K); x.direction = 'rtl'; x.textAlign = 'center'; x.fillStyle = '#fff'; x.shadowColor = `hsla(${hue},100%,60%,.9)`; x.shadowBlur = 18; x.fillText(label, 256, 520); return c }
function fitText(x, s, maxw, size, weight, font) { while (size > 18) { x.font = `${weight} ${size}px ${font}`; if (x.measureText(s).width <= maxw) break; size -= 2 } return size }
function docCard(title, icon, hue, w = 480, h = 640) { const c = mk(w, h), x = c.getContext('2d');
  const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, '#f4f1ea'); g.addColorStop(1, '#d9d4c8'); x.fillStyle = g; rr(x, 6, 6, w - 12, h - 12, 26); x.fill(); x.lineWidth = 3; x.strokeStyle = 'rgba(0,0,0,.25)'; x.stroke();
  x.fillStyle = `hsl(${hue},55%,28%)`; rr(x, 30, 30, w - 60, 200, 18); x.fill();
  drawIcon(x, icon, w / 2 - 70, 50, 140, `hsl(${hue},70%,70%)`, '#fff', 5);
  x.fillStyle = 'rgba(20,30,50,.55)'; for (let i = 0; i < 5; i++) x.fillRect(48, 300 + i * 34, w - 96 - (i % 2) * 60, 8);
  fitText(x, title, w - 60, 52, 900, K); x.direction = 'rtl'; x.textAlign = 'center'; x.fillStyle = '#10192e'; x.fillText(title, w / 2, 268); return c }
function calPage(month, year, big) { const c = mk(560, 700), x = c.getContext('2d');
  x.fillStyle = '#f6f2ea'; rr(x, 0, 0, 560, 700, 28); x.fill(); x.fillStyle = '#b3262f'; rr(x, 0, 0, 560, 150, 28); x.fill(); x.fillRect(0, 100, 560, 50);
  x.fillStyle = 'rgba(0,0,0,.35)'; for (const px of [120, 280, 440]) { x.beginPath(); x.arc(px, 26, 12, 0, 7); x.fill() }
  const s1 = fitText(x, month, 480, 78, 900, K); x.direction = 'rtl'; x.textAlign = 'center'; x.fillStyle = '#fff'; x.fillText(month, 280, 112);
  x.fillStyle = '#1b1f33'; x.font = `900 ${big ? 230 : 190}px ${K}`; x.fillText(year, 280, big ? 440 : 420);
  x.fillStyle = 'rgba(30,30,50,.18)'; for (let r = 0; r < 3; r++) for (let k = 0; k < 7; k++) x.fillRect(50 + k * 70, 520 + r * 50, 50, 26);
  return c }
function textTex(txt, w, h, size, col, glow, font = 900) { const c = mk(w, h), x = c.getContext('2d'); x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle';
  let lines; for (;;) { x.font = `${font} ${size}px ${K}`; lines = wrapAr(x, txt, w - 60); if ((lines.length * size * 1.3 <= h && lines.every(l => x.measureText(l).width <= w - 60)) || size < 24) break; size -= 4 }
  x.shadowColor = glow; x.shadowBlur = glow ? 30 : 0; x.fillStyle = col; const lh = size * 1.3; lines.forEach((l, i) => x.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * lh)); return c }
const PARTS = (() => { const r = rng(7); return Array.from({ length: 90 }, () => ({ x: (r() - .5) * 3.2, y: (r() - .5) * 5, z: -.8 - r() * 3.4, s: .025 + r() * .06, p: r() * 6.28, v: .02 + r() * .06, a: .25 + r() * .5 })) })();
const BOKEH = (() => { const r = rng(21); return Array.from({ length: 38 }, () => ({ x: (r() - .5) * 5.5, y: (r() - .5) * 7, z: -2 - r() * 7, s: .18 + r() * .6, p: r() * 6.28, h: r() < .6 ? 0 : 1, a: .12 + r() * .2 })) })();
const STREAK = (() => { const r = rng(33); return Array.from({ length: 150 }, () => { const a = r() * 6.28, rad = .55 + r() * 1.6; return { x: Math.cos(a) * rad, y: Math.sin(a) * rad * 1.25, z: -.5 - r() * 22, rz: r() < .5 ? a + 1.57 : 0, l: .25 + r() * .9, h: r() < .7 ? 190 : 35 } }) })();
const L = (tex, o) => { if (o.alpha === undefined) o.alpha = 1; o.alpha *= G; gl.layer(tex, o) };
const ICONSET = ['doc', 'shield', 'check', 'lock', 'med'];
// ---------- scene prep (builds textures from scene params) ----------
const PREP = {
  hook(sc) {}, 
  hub(sc) {
    const c = mk(780, 440), x = c.getContext('2d'); x.fillStyle = '#f5f2ea'; rr(x, 0, 0, 780, 440, 14); x.fill();
    if (T.headlineImg) { x.drawImage(T.headlineImg, 20, 20, 740, Math.round(740 * T.headlineImg.height / T.headlineImg.width)); }
    else { x.fillStyle = '#1b1f33'; rr(x, 20, 20, 740, 300, 10); x.fill(); x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; let sz = 64; let lines; for (;;) { x.font = `900 ${sz}px ${K}`; lines = wrapAr(x, sc.headline || sc.title, 680); if (lines.length * sz * 1.3 <= 270 || sz < 28) break; sz -= 4 } lines.forEach((l, i) => x.fillText(l, 390, 170 + (i - (lines.length - 1) / 2) * sz * 1.3)); }
    x.font = '700 30px "Noto Naskh Arabic"'; x.direction = 'rtl'; x.textAlign = 'right'; x.textBaseline = 'alphabetic'; x.fillStyle = '#333'; x.fillText(sc.source_label || (STORY.meta && STORY.meta.source) || '', 760, 370); x.fillStyle = '#b3262f'; x.fillRect(20, 392, 740, 5);
    sc.card = gl.tex(c); sc.cardH = c.height / c.width;
    sc.title_t = gl.tex(textTex(sc.title, 900, 260, 170, '#fff', 'rgba(255,170,90,.95)'));
  },
  input(sc) { sc.chipT = (sc.chips || []).map(s => gl.tex(textTex(s, 420, 120, 60, '#fff', 'rgba(120,220,255,.9)', 700))); sc.rib = mk(1024, 256); sc.ribT = gl.tex(sc.rib); sc.pill = mk(700, 170); sc.pillT = gl.tex(sc.pill) },
  steps(sc) { const hues = [195, 160, 130, 35]; sc.nodes = sc.steps.map((s, i) => { const gate = !!s.gate; return { a: gl.tex(glassNode(s.label, s.icon || ICONSET[i % 5], gate ? 35 : hues[i % 3])), b: gate ? gl.tex(glassNode(s.label, 'check', 130)) : null, gate } }) },
  cards(sc) { sc.title_t = gl.tex(textTex(sc.title, 800, 200, 120, '#fff', 'rgba(255,200,120,.8)')); sc.cardT = sc.items.map((it, i) => gl.tex(docCard(it.label, it.icon || ICONSET[i % 5], [210, 150, 350, 40][i % 4]))) },
  timeline(sc) { sc.pages = sc.labels.map((m, i) => gl.tex(calPage(m.a, m.b, i == sc.labels.length - 1))); sc.badge_t = gl.tex(textTex(sc.badge || '', 700, 170, 100, '#fff', 'rgba(255,120,120,.9)')) },
  cta(sc) {
    sc.q = gl.tex(textTex(sc.question, 900, 260, 150, '#fff', 'rgba(255,200,120,.95)'));
    const c = mk(560, 170), x = c.getContext('2d'); x.fillStyle = 'rgba(255,255,255,.14)'; rr(x, 4, 4, 552, 162, 80); x.fill(); x.lineWidth = 4; x.strokeStyle = 'rgba(255,255,255,.8)'; x.stroke(); const sz = fitText(x, sc.button, 480, 84, 900, K); x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.shadowColor = 'rgba(255,170,80,.9)'; x.shadowBlur = 22; x.fillText(sc.button, 280, 92); sc.follow = gl.tex(c) }
};
// ---------- shots ----------
function parts(t, amt = 1, warm = true) { for (const p of PARTS) { const x = p.x + Math.sin(t * .4 + p.p) * .12, y = ((p.y + t * p.v * 3 + 2.5) % 5) - 2.5; const tw = .5 + .5 * Math.sin(t * 1.7 + p.p * 3); L(T.disc, { pos: [x, y, p.z], size: [p.s, p.s], add: 1, alpha: p.a * tw * amt * .7, tint: warm ? [1, .82, .6] : [.7, .9, 1] }) } }
function skyShot(t, night, lt, dolly) {
  const z = dolly > 0 ? -lt * 1.0 : -0.8 + lt * .38; gl.setCam({ x: Math.sin(lt * .5) * .18, y: 0, z, rx: -.02, ry: Math.sin(lt * .3) * .015, rz: 0, fov: 38 });
  const S = night ? 'N' : 'D'; const sz = fillWH(30, 1.5);
  L(night ? T.skyN : T.skyD, { pos: [0, 0, -30], size: sz });
  if (!night) L(T.sun, { pos: [.4, yAt(30, .43), -29], size: [12, 12], add: 1, alpha: .95 });
  L(night ? T.cloudN : T.cloudD, { pos: [Math.sin(lt * .1) * .6, yAt(30, .78), -28], size: [26, 13], alpha: .9 });
  L(T['far' + S], { pos: [0, yAt(24, .42) + 6, -24], size: [24, 12] });
  L(night ? T.hazeN : T.haze, { pos: [Math.sin(lt * .2) * .5, yAt(20, .42), -20], size: [34, 3.4], add: 1, alpha: .5 });
  L(T['mid' + S], { pos: [0, yAt(16, .34) + 4, -16], size: [16, 8] });
  L(night ? T.hazeN : T.haze, { pos: [-Math.sin(lt * .15) * .5, yAt(13, .34), -13], size: [26, 2.8], add: 1, alpha: .45 });
  L(T['near' + S], { pos: [.2, yAt(10, .24) + 2.5, -10], size: [10, 5] });
  L(T.ground, { pos: [0, yAt(9.5, .1), -9.5], size: [14, 3.2] });
  parts(t, .7, !night);
}
const SHOT = {
  hook(sc, t, lt) { skyShot(t, false, lt, 1) },
  hub(sc, t, lt) {
    const u = lt / sc.d; gl.setCam({ x: lerp(-.2, .2, E.inOut(u)), y: lerp(.05, -.02, u), z: lerp(0, -.7, E.inOut(u)), rx: 0, ry: lerp(.05, -.04, u), rz: 0, fov: 38 });
    L(T.hall, { pos: [0, 0, -4], size: fillWH(4, 1.38), lod: .3, tint: [1.04, .92, .97] });
    for (let i = 0; i < 3; i++) L(T.beam, { pos: [.5 + i * .35 - lt * .02, .55, -3.2], size: [.55, 6], rot: [0, 0, -.55 + i * .05], add: 1, alpha: .1 + .06 * Math.sin(lt * .7 + i * 2) });
    parts(t, 1.1);
    for (const b of BOKEH.slice(0, 8)) L(T.disc, { pos: [b.x * .35 + Math.sin(t * .2 + b.p) * .05, b.y * .18, -1.1], size: [b.s * .5, b.s * .5], add: 1, alpha: b.a * .7, tint: [1, .8, .55] });
    const ca = lt - .6; if (ca > 0) { const k = E.out3(ca / .9); const x = lerp(1.0, .0, k); const cw = .78;
      L(T.disc, { pos: [x + .03, -.5, -1.31], size: [1.0, .62], alpha: .5 * k, tint: [0, 0, 0], lod: 0 });
      L(T.card_(sc), { pos: [x, -.46, -1.3], size: [cw, cw * sc.cardH], rot: [0, -.28 + .04 * Math.sin(lt), .03], alpha: E.out3(ca / .4), lod: lerp(3.2, 0, E.out3(ca / 1.4)) }) }
    const ta = lt - Math.min(1.6, sc.d * .4); if (ta > 0) { const k = E.out3(ta / .55); L(sc.title_t, { pos: [0, .42, -.9], size: [1.2 * (.85 + .15 * k), 1.2 * .289 * (.85 + .15 * k)], alpha: k, lod: lerp(4, 0, k) }); L(sc.title_t, { pos: [0, .42, -.91], size: [1.5, .43], add: 1, alpha: .25 * k, lod: 3 }) }
  },
  input(sc, t, lt) {
    const u = lt / sc.d; gl.setCam({ x: lerp(-.35, .35, E.inOut(u)), y: 0, z: 0, rx: 0, ry: lerp(.04, -.04, u), rz: 0, fov: 38 });
    L(T.bgVoice, { pos: [0, 0, -12], size: fillWH(12, 1.3) });
    for (const b of BOKEH) { const x = b.x + Math.sin(t * .3 + b.p) * .18, y = b.y + Math.sin(t * .22 + b.p * 2) * .2; L(T.disc, { pos: [x, y, b.z], size: [b.s, b.s], add: 1, alpha: b.a, tint: b.h ? [1, .7, .35] : [.3, .85, .95] }) }
    { const x = sc.rib.getContext('2d'); x.clearRect(0, 0, 1024, 256); const Av = envAt(t); x.lineCap = 'round';
      for (let k = 0; k < 4; k++) { x.beginPath(); for (let i = 0; i <= 256; i++) { const xx = i * 4, u2 = i / 256; const amp = (14 + Av * 70) * Math.sin(u2 * Math.PI); const yy = 128 + Math.sin(u2 * 14 + t * 5 + k * 1.3) * amp * Math.sin(u2 * 3.1 + t * 1.2 + k); i ? x.lineTo(xx, yy) : x.moveTo(xx, yy) }
        x.strokeStyle = `rgba(${k % 2 ? '120,230,255' : '255,190,110'},${.9 - k * .15})`; x.lineWidth = 5 - k; x.shadowColor = 'rgba(120,230,255,.9)'; x.shadowBlur = 18; x.stroke() }
      gl.upd(sc.ribT, sc.rib) }
    for (let k = 0; k < 3; k++) L(sc.ribT, { pos: [0, .1 + k * .05, -1.8 - k * 1.6], size: [3.6 * (1 + k * .5), .9 * (1 + k * .5)], add: 1, alpha: .95 - k * .22, lod: k * 1.2 });
    { const x = sc.pill.getContext('2d'); x.clearRect(0, 0, 700, 170); const Av = envAt(t);
      x.fillStyle = 'rgba(255,255,255,.13)'; rr(x, 6, 6, 688, 158, 79); x.fill(); x.lineWidth = 3; x.strokeStyle = `rgba(140,230,255,${.55 + .4 * Av})`; x.shadowColor = 'rgba(120,230,255,.9)'; x.shadowBlur = 14 + Av * 20; x.stroke(); x.shadowBlur = 0;
      drawIcon(x, 'mic', 580, 40, 92, `rgba(140,230,255,${.6 + .4 * Av})`, '#fff', 5);
      const full = sc.query; const prog = E.lin((t - sc.cue(.05)) / (sc.d * .5)); const n = Math.floor(prog * full.length);
      x.font = `700 52px ${K}`; x.direction = 'rtl'; x.textAlign = 'right'; x.textBaseline = 'middle'; x.fillStyle = '#fff'; x.fillText(full.slice(0, n), 548, 88);
      if (Math.floor(t * 2) % 2 == 0) { const w = x.measureText(full.slice(0, n)).width; x.fillStyle = '#8fe6ff'; x.fillRect(548 - w - 16, 56, 4, 64) }
      gl.upd(sc.pillT, sc.pill) }
    L(sc.pillT, { pos: [0, -.95, -1.4], size: [1.35, .33], alpha: E.out3((t - sc.t0) / .5), rot: [-.08, 0, 0] });
    const c0 = t - sc.cue(.62); if (c0 > 0) { const out = E.inOut((t - sc.cue(.62) - 1.5) / 1.1); sc.chipT.forEach((tx, i) => { const dx = i ? .3 : -.28, dy = i ? -.05 : .35; const k = E.back(c0 / .5); L(tx, { pos: [dx + out * dx * 1.5, dy + out * .5, -1.3], size: [.7 * k, .2 * k], alpha: 1 - out, lod: out * 5, rot: [0, 0, dx * .2 * (1 + out * 2)] }) }) }
  },
  steps(sc, t, lt) {
    const n = sc.nodes.length, NZ = sc.nodes.map((_, i) => -3 - 3.3 * i), arr = sc.nodes.map((_, i) => sc.t0 + sc.d * (.12 + .8 * (i + .6) / n));
    const kf = [[sc.t0, 0]].concat(arr.map((a, i) => [a, NZ[i] + 1.7])).concat([[sc.t1 + .5, NZ[n - 1] + 1.3]]);
    let z = kf[kf.length - 1][1]; for (let i = 0; i < kf.length - 1; i++) { if (t <= kf[i + 1][0]) { const u = E.inOut((t - kf[i][0]) / (kf[i + 1][0] - kf[i][0])); z = lerp(kf[i][1], kf[i + 1][1], u); break } }
    gl.setCam({ x: Math.sin(lt * .6) * .06, y: Math.cos(lt * .5) * .04, z, rx: 0, ry: Math.sin(lt * .4) * .03, rz: Math.sin(lt * .3) * .02, fov: 42 });
    L(T.bgVoice, { pos: [0, 0, z - 14], size: fillWH(14, 1.6), tint: [.8, .9, 1.2] });
    for (let k = 0; k < 16; k++) L(T.ring, { pos: [0, 0, -k * 1.8 - .5], size: [3.6, 3.6], add: 1, alpha: .1, tint: [.4, .8, 1] });
    for (const s of STREAK) L(T.line, { pos: [s.x, s.y, s.z + Math.floor((-z) / 22) * -22 * 0 + z * 0], size: [.012, s.l], rot: [0, 0, s.rz], add: 1, alpha: .3, tint: s.h > 100 ? [.5, .85, 1] : [1, .7, .4] });
    sc.nodes.forEach((nd, i) => { const nz = NZ[i]; const d = z - nz; const near = E.out3(1 - Math.abs(d - 1.7) / 2.2); const done = nd.gate && t > arr[i] + .2;
      L(T.disc, { pos: [0, .12, nz - .05], size: [2.2 + near, 2.2 + near], add: 1, alpha: .05 + .16 * near, tint: nd.gate ? (done ? [.3, 1, .6] : [1, .6, .2]) : [.3, .7, 1] });
      L(done && nd.b ? nd.b : nd.a, { pos: [0, 0, nz], size: [1.2, 1.5], alpha: E.out3((nz - z + 8) / 2) });
      if (done) { const k = t - arr[i] - .2; L(T.ring, { pos: [0, .1, nz + .02], size: [1.4 + k * 3, 1.4 + k * 3], add: 1, alpha: Math.max(0, .6 - k / 2), tint: [.4, 1, .6] }) } });
  },
  cards(sc, t, lt) {
    const u = lt / sc.d; gl.setCam({ x: lerp(-.3, .25, E.inOut(u)), y: .02, z: lerp(.3, -.4, u), rx: 0, ry: lerp(.1, -.08, E.inOut(u)), rz: 0, fov: 38 });
    L(T.bgCards, { pos: [0, 0, -9], size: fillWH(9, 1.5) });
    for (let i = 0; i < 3; i++) L(T.beam, { pos: [-.8 + i * .8 + Math.sin(t * .4 + i) * .3, .4, -5], size: [.6, 8], rot: [0, 0, .25 * (i - 1)], add: 1, alpha: .07 + .05 * Math.sin(t * .9 + i), tint: [.8, .85, 1] });
    for (const b of BOKEH.slice(8, 26)) L(T.disc, { pos: [b.x * .6, b.y * .5, -3 - Math.abs(b.z) * .6], size: [b.s * .8, b.s * .8], add: 1, alpha: b.a * .8, tint: [1, .75, .4] });
    const spot = Math.sin(t * .9) * .7; const n = sc.cardT.length;
    const POS = n <= 2 ? [[-.4, 0], [.4, 0]] : [[-.4, .5], [.4, .5], [-.4, -.5], [.4, -.5]];
    L(T.disc, { pos: [0, 0, -3.9], size: [0, 0], alpha: 0 });
    L(sc.title_t, { pos: [0, 1.08, -3.6], size: [1.3, .325], alpha: E.out3((t - sc.t0 - .1) / .5) });
    sc.cardT.forEach((tx, i) => { const t0 = sc.cue(i / Math.max(1, n) * .85); const a = t - t0; if (a < 0) return; const k = E.out3(a / .8); const [x, y] = POS[i]; const lit = .68 + .45 * Math.exp(-Math.pow(x * 1.2 - spot, 2) / .25);
      L(T.disc, { pos: [x + .03, y - .04, -4.01], size: [.95, 1.15], alpha: .55 * k, tint: [0, 0, 0] });
      L(tx, { pos: [x, y, -4 + (1 - k) * 1.2], size: [.66, .88], rot: [(1 - k) * .5, (1 - k) * 1.6, (1 - k) * .3 + .015 * Math.sin(t + i)], alpha: E.out3(a / .3), lod: (1 - k) * 3, tint: [lit, lit, lit] }) })
  },
  timeline(sc, t, lt) {
    gl.setCam({ x: Math.sin(lt * .5) * .08, y: 0, z: lerp(.2, -.2, lt / Math.max(2, sc.d)), rx: 0, ry: Math.sin(lt * .4) * .04, rz: 0, fov: 38 });
    L(T.bgCal, { pos: [0, 0, -9], size: fillWH(9, 1.5) });
    for (const b of BOKEH.slice(26)) L(T.disc, { pos: [b.x * .6, b.y * .5, -2.5 - Math.abs(b.z) * .5], size: [b.s * .9, b.s * .9], add: 1, alpha: b.a, tint: [1, .5, .4] });
    const n = sc.pages.length, flips = n - 1, dt = Math.min(.5, Math.max(.2, (sc.d - 1.6) / flips)), t0 = sc.t0 + .3, cz = -3, W2 = 1.0, H2 = 1.25;
    const flip = i => E.inOut((t - (t0 + i * dt)) / (dt * .95));
    const idx = Math.min(flips, Math.max(0, Math.floor((t - t0) / dt + 1)));
    L(T.disc, { pos: [.04, -.04, cz - .02], size: [1.3, 1.6], alpha: .6, tint: [0, 0, 0] });
    L(sc.pages[idx], { pos: [0, 0, cz], size: [W2, H2], alpha: 1 });
    for (let i = 0; i < flips; i++) { const f = flip(i); if (f > 0 && f < 1) L(sc.pages[i], { pos: [0, H2 / 2, cz + .01], size: [W2, H2], pivot: [0, .5], rot: [-f * 1.5, 0, 0], alpha: 1 - f * .3, tint: [1 - f * .4, 1 - f * .4, 1 - f * .4] }) }
    if (t > t0 + flips * dt) { const k = t - (t0 + flips * dt); L(T.ring, { pos: [0, 0, cz + .02], size: [1.6 + k * 2.2, 1.6 + k * 2.2], add: 1, alpha: Math.max(0, .9 - k / 1.1), tint: [1, .5, .4] });
      for (let i = 0; i < 40; i++) { const a = i * 2.4, r = k * (.6 + (i % 5) * .3); L(T.disc, { pos: [Math.cos(a) * r, Math.sin(a) * r, cz + .05], size: [.06, .06], add: 1, alpha: Math.max(0, 1 - k / 1.0), tint: [1, .8, .5] }) } }
    if (sc.badge) { const ra = E.out3((t - (t0 + flips * dt)) / .5); if (ra > 0) L(sc.badge_t, { pos: [0, -1.0, -2.6], size: [1.1, .267], alpha: ra, lod: (1 - ra) * 4 }) }
  },
  cta(sc, t, lt) {
    skyShot(t, true, lt, -1);
    const qa = E.out3((t - sc.t0 - .1) / .5); if (qa > 0) L(sc.q, { pos: [0, .42, -1.2], size: [1.25 * (.9 + .1 * qa), 1.25 * .289 * (.9 + .1 * qa)], alpha: qa, lod: (1 - qa) * 4 });
    const tf = sc.cue(.55), fa = E.elastic((t - tf) / .8); if (t > tf) { const p = .5 + .5 * Math.sin((t - tf) * 5); L(T.ring, { pos: [0, -.28, -1.1], size: [1.2 + p * .2, .6 + p * .1], add: 1, alpha: .5 - p * .3 }); L(sc.follow, { pos: [0, -.28, -1.1], size: [.9 * fa, .274 * fa], alpha: Math.min(1, fa) }) }
  }
};
// ---------- HUD (letterbox bars, chapter marker, subtitles) ----------
function drawHUD(t, k) {
  const x = hctx; x.clearRect(0, 0, 720, 1280);
  x.fillStyle = '#000'; x.fillRect(0, 0, 720, 112); x.fillRect(0, 1280 - 210, 720, 210);
  x.fillStyle = 'rgba(255,200,120,.55)'; x.fillRect(0, 112, 720, 2); x.fillRect(0, 1280 - 211, 720, 2);
  const a = E.lin((t - CUTS[k]) / .4); x.globalAlpha = a; x.direction = 'rtl'; x.textBaseline = 'middle';
  x.textAlign = 'right'; x.font = '700 36px "Noto Naskh Arabic"'; x.fillStyle = '#f3e6cf'; x.fillText(SC[k].chapter || '', 684, 58);
  x.direction = 'ltr'; x.textAlign = 'left'; x.font = `700 28px ${K}`; x.fillStyle = 'rgba(243,230,207,.7)'; x.fillText(String(k + 1).padStart(2, '0') + ' / ' + String(NS).padStart(2, '0'), 36, 58); x.direction = 'rtl'; x.globalAlpha = 1;
  x.fillStyle = 'rgba(255,200,120,.9)'; x.fillRect(0, 110, 720 * t / DUR, 4);
  const s = subLines(x, t, 640, 46, '"Noto Naskh Arabic"'); const al = E.lin(s.lt / .15); const lh = 64; const y0 = 1280 - 105 - (s.lines.length - 1) * lh / 2;
  x.textAlign = 'center'; x.globalAlpha = al; x.fillStyle = '#fff'; x.shadowColor = 'rgba(0,0,0,.9)'; x.shadowBlur = 8; s.lines.forEach((l, i) => x.fillText(l, 360, y0 + i * lh + (1 - al) * 10)); x.shadowBlur = 0; x.globalAlpha = 1;
  if (k == NS - 1 && STORY.meta && STORY.meta.source_line) { x.font = '700 24px "Noto Naskh Arabic"'; x.fillStyle = 'rgba(255,255,255,.75)'; x.fillText(STORY.meta.source_line, 360, 1280 - 232) }
  gl.upd(htex, hud);
}
function drawShot(i, t, g) { G = g; const sc = SC[i]; SHOT[sc.type](sc, t, t - sc.t0) }
const clampDip = d => Math.abs(d) > .22 ? 1 : Math.pow(Math.abs(d) / .22, 1.5);
window.VF_RENDERERS = window.VF_RENDERERS || {}; window.VF_RENDERERS.documentary = {
  async init() {
    gl = new GL3D(document.getElementById('c_doc'));
    const hallSrc = A.backdrop || 'assets/backdrop_hall.jpg';
    T.hall = gl.tex(await loadImg(hallSrc)); if (A.headline) T.headlineImg = await loadImg(A.headline);
    T.skyD = gl.tex(gradTex([[0, '#0b0f33'], [.3, '#2c2162'], [.52, '#9a3f5a'], [.64, '#f0773e'], [.72, '#ffc16b'], [.8, '#5a2c4a'], [1, '#10122a']]));
    T.skyN = gl.tex(gradTex([[0, '#02040f'], [.45, '#0b1236'], [.66, '#1d2a5e'], [.74, '#3b4a86'], [1, '#080b1c']]));
    T.sun = gl.tex(radTex(512, [[0, 'rgba(255,230,170,1)'], [.12, 'rgba(255,190,110,.8)'], [.4, 'rgba(255,120,60,.25)'], [1, 'rgba(255,100,40,0)']]));
    T.cloudD = gl.tex(cloudsCanvas(5, '255,170,120')); T.cloudN = gl.tex(cloudsCanvas(9, '120,140,220'));
    T.farD = gl.tex(skylineCanvas(11, 60, 240, '#3a2a55', .1, false, true)); T.midD = gl.tex(skylineCanvas(12, 90, 360, '#1d1738', .2, true, true)); T.nearD = gl.tex(skylineCanvas(13, 120, 520, '#0b0a1c', .26, false, true));
    T.farN = gl.tex(skylineCanvas(11, 60, 240, '#141c3c', .12, false, false)); T.midN = gl.tex(skylineCanvas(12, 90, 360, '#0a1230', .3, true, false)); T.nearN = gl.tex(skylineCanvas(13, 120, 520, '#04060f', .34, false, true));
    T.haze = gl.tex(gradTex([[0, 'rgba(255,170,120,0)'], [.5, 'rgba(255,170,120,.55)'], [1, 'rgba(255,170,120,0)']], 8, 256));
    T.hazeN = gl.tex(gradTex([[0, 'rgba(90,110,200,0)'], [.5, 'rgba(90,110,200,.5)'], [1, 'rgba(90,110,200,0)']], 8, 256));
    T.ground = gl.tex(gradTex([[0, 'rgba(5,5,15,0)'], [.4, 'rgba(5,5,15,.95)'], [1, 'rgba(2,2,8,1)']]));
    T.disc = gl.tex(radTex(128, [[0, 'rgba(255,255,255,1)'], [.55, 'rgba(255,255,255,.5)'], [1, 'rgba(255,255,255,0)']]));
    T.ring = gl.tex(radTex(256, [[0, 'rgba(255,255,255,0)'], [.78, 'rgba(255,255,255,0)'], [.88, 'rgba(255,255,255,.9)'], [.95, 'rgba(255,255,255,.15)'], [1, 'rgba(255,255,255,0)']]));
    T.beam = gl.tex(gradTex([[0, 'rgba(255,200,140,0)'], [.5, 'rgba(255,200,140,.7)'], [1, 'rgba(255,200,140,0)']], 256, 8, true));
    T.line = gl.tex(gradTex([[0, 'rgba(255,255,255,0)'], [.5, 'rgba(255,255,255,1)'], [1, 'rgba(255,255,255,0)']], 8, 64));
    T.bgVoice = gl.tex(gradTex([[0, '#03161d'], [.5, '#06223a'], [1, '#0a0f2c']]));
    T.bgCards = gl.tex(gradTex([[0, '#17151f'], [.55, '#232033'], [1, '#0c0b14']]));
    T.bgCal = gl.tex(gradTex([[0, '#1b0f22'], [.6, '#3a1a2c'], [1, '#120a18']]));
    hud = mk(720, 1280); hctx = hud.getContext('2d'); htex = gl.tex(hud, false);
    T.card_ = sc => sc.card;
    for (const sc of SC) {
      if (visualLanguageOf(sc) !== 'documentary') continue;
      if (!PREP[sc.type]) throw new Error('unknown documentary scene type ' + sc.type);
      PREP[sc.type](sc);
    }
  },
  render(t) {
    const k = shotIdx(t); gl.begin(); let flash = 0, dip = 1, motion = [0, 0], leak = 0; const half = .22;
    const nxt = k + 1 < NS && visualLanguageOf(SC[k + 1]) === 'documentary' && (trOf(k + 1) == 'dissolve' || trOf(k + 1) == 'flare') && t > CUTS[k + 1] - half;
    const prev = k > 0 && visualLanguageOf(SC[k - 1]) === 'documentary' && (trOf(k) == 'dissolve' || trOf(k) == 'flare') && t < CUTS[k] + half;
    if (nxt) { drawShot(k, t, 1); drawShot(k + 1, t, E.inOut((t - (CUTS[k + 1] - half)) / (2 * half))); if (trOf(k + 1) == 'flare') leak = Math.sin(Math.PI * E.lin((t - (CUTS[k + 1] - half)) / (2 * half))) }
    else if (prev) { drawShot(k - 1, t, 1); drawShot(k, t, E.inOut((t - (CUTS[k] - half)) / (2 * half))); if (trOf(k) == 'flare') leak = Math.sin(Math.PI * E.lin((t - (CUTS[k] - half)) / (2 * half))) }
    else drawShot(k, t, 1);
    for (let c = 1; c < NS; c++) { const d = t - CUTS[c], tr = trOf(c);
      if (tr == 'dip') dip = Math.min(dip, clampDip(d));
      if (tr == 'flash') flash = Math.max(flash, Math.max(0, 1 - Math.abs(d) / .16) * .9);
      if (tr == 'whip') { const b = Math.max(0, 1 - Math.abs(d) / .25); motion = [.045 * b * (d < 0 ? 1 : -1), 0] } }
    gl.post(t, { flash, dip, motion, leak });
    drawHUD(t, shotIdx(t)); gl.overlay(htex);
  }
};
})();
