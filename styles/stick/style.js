// STYLE: stick (minimalist stick-figure dialogue story). Dark plain background, white rounded-stroke figures
// with dot eyes, one red accent colour, props that drop in, small outlined labels, plain subtitles with one red word.
// Data driven by story.beats[i] (one beat per phrase). See archive/docs/STICK_FORMAT.md.
// This reproduces a STYLE (visual language), not any particular video's content.
(() => {
const c = document.getElementById('c'), x = c.getContext('2d');
const K = '"Noto Kufi Arabic"';
const BG = '#100818', FG = '#f2f2f4', RED = '#e8303c', DIM = '#8f8f99';
const GROUND = 900, ADULT = 330, CHILD = 190;
const B = STORY.beats || [], CAST = STORY.cast || {};
const rad = d => d * Math.PI / 180;
const bounce = u => { u = clamp(u); const n = 7.5625, d = 2.75; if (u < 1 / d) return n * u * u; if (u < 2 / d) return n * (u -= 1.5 / d) * u + .75; if (u < 2.5 / d) return n * (u -= 2.25 / d) * u + .9375; return n * (u -= 2.625 / d) * u + .984375 };
// pose = [lean, tilt, armF1, armF2, armB1, armB2, legF1, legF2, legB1, legB2]  (degrees, 0 = hanging down, + = forward)
const POSES = {
  stand: [0, 0, 6, 4, -6, 3, 3, 0, -3, 0],
  walk: [3, 0, 10, 8, -10, 8, 3, 0, -3, 0],
  sit: [4, 0, 62, 38, 58, 40, 90, -90, 90, -90],
  wave: [0, 0, 150, -14, -6, 3, 3, 0, -3, 0],
  point: [2, 0, 88, 2, -6, 3, 3, 0, -3, 0],
  hold: [0, 0, 78, 14, 72, 14, 3, 0, -3, 0],
  offer: [2, 2, 84, 6, 80, 6, 3, 0, -3, 0],
  slump: [12, 16, -4, 2, -8, 2, 4, 0, -2, 0],
  kneel: [4, 0, 40, 30, 36, 30, 88, -90, 8, -80],
  hands_up: [0, 0, 160, -8, 150, -8, 3, 0, -3, 0],
  hug: [8, 6, 55, 70, 50, 70, 3, 0, -3, 0],
  reach: [4, 0, 100, 5, -8, 3, 8, 0, -8, 0],
  shrug: [0, 6, 28, 70, 24, 70, 3, 0, -3, 0],
  hold_hand: [2, 0, 24, 6, -6, 3, 3, 0, -3, 0],
  hand_up: [0, 0, 150, -6, -4, 3, 3, 0, -3, 0],
  think: [2, 8, 55, 125, -6, 3, 3, 0, -3, 0],
  facepalm: [8, 14, 60, 120, -6, 3, 3, 0, -3, 0],
  cross_arms: [0, 0, 38, 105, 34, 105, 3, 0, -3, 0],
  run: [14, 0, 55, -70, -55, -70, 38, -50, -34, 10],
  cheer: [-2, -6, 165, -10, 150, -10, 3, 0, -3, 0],
  withdraw: [11, -12, 2, 18, -8, 8, 5, 0, -4, 0],
  hesitate: [-2, 9, 38, 24, -12, 8, 3, 0, -3, 0],
  protect: [7, -5, 72, 28, 66, 24, 4, 0, -3, 0],
  open_hands: [0, 0, 102, 38, 98, 35, 3, 0, -3, 0],
  lean_in: [-9, 8, 22, 12, -8, 6, 3, 0, -3, 0],
  listen: [1, 11, 8, 18, -8, 8, 3, 0, -3, 0],
  turn_away: [7, -18, -10, 12, -18, 12, 3, 0, -3, 0],
  reach_back: [3, -8, 112, 12, -35, 22, 3, 0, -3, 0]
};
const MOUTH = { laugh: 1, cry: -1, neutral: 0, sad: -1, happy: 1, worried: -2, angry: -3, relieved: 2, shy: -4, tired: -5 };
function fk(p, h, dir) {
  const [lean, tilt, aF1, aF2, aB1, aB2, lF1, lF2, lB1, lB2] = p; const L = { t: .30 * h, u: .15 * h, f: .15 * h, th: .22 * h, sh: .22 * h, hr: .1 * h };
  const seg = (o, a, len) => [o[0] + Math.sin(rad(a)) * len, o[1] + Math.cos(rad(a)) * len];
  const hip = [0, 0], sh = [Math.sin(rad(lean)) * L.t, -Math.cos(rad(lean)) * L.t];
  const hd = [sh[0] + Math.sin(rad(lean + tilt)) * (L.hr * 1.25 + .03 * h), sh[1] - Math.cos(rad(lean + tilt)) * (L.hr * 1.25 + .03 * h)];
  const elF = seg(sh, aF1, L.u), haF = seg(elF, aF1 + aF2, L.f), elB = seg(sh, aB1, L.u), haB = seg(elB, aB1 + aB2, L.f);
  const kF = seg(hip, lF1, L.th), ftF = seg(kF, lF1 + lF2, L.sh), kB = seg(hip, lB1, L.th), ftB = seg(kB, lB1 + lB2, L.sh);
  const ext = Math.max(ftF[1], ftB[1], kF[1] * .98, kB[1] * .98);
  return { hip, sh, hd, elF, haF, elB, haB, kF, ftF, kB, ftB, ext, hr: L.hr, L };
}
function drawFigure(a, t, speaking, env) {
  const ph0 = [...(a.id || 'x')].reduce((q, ch) => q + ch.charCodeAt(0), 0) % 7;
  const pose = a.curPose.slice(), h = a.h, d = a.dir;
  // idle life: breathing, small sway, speech nod and gesture (all small; poses stay readable)
  pose[0] += Math.sin(t * 2.1 + ph0) * .9; pose[1] += Math.sin(t * 1.3 + ph0) * .8 + (speaking ? env * 3 : 0);
  pose[2] += Math.sin(t * 1.7 + ph0) * 1.6 + (speaking ? env * 9 : 0); pose[4] += Math.sin(t * 1.5 + ph0 + 1) * 1.4;
  const j = fk(pose, h, d);
  const ox = a.cx, oy = GROUND - j.ext - (a.lift || 0);
  const P = q => [ox + q[0] * d, oy + q[1]];
  x.save(); x.globalAlpha = a.alpha * .35; x.fillStyle = '#000'; x.beginPath(); x.ellipse(ox, GROUND + 5, h * .2, 9, 0, 0, 7); x.fill(); x.restore();
  x.save(); x.globalAlpha = a.alpha; x.lineCap = 'round'; x.lineJoin = 'round'; x.lineWidth = Math.max(4, h * .022);
  const line = (pts, col) => { x.strokeStyle = col; x.beginPath(); pts.forEach((q, i) => { const s = P(q); i ? x.lineTo(s[0], s[1]) : x.moveTo(s[0], s[1]) }); x.stroke() };
  line([j.sh, j.elB, j.haB], DIM); line([j.hip, j.kB, j.ftB], DIM);
  line([j.hip, j.sh], FG); { const dx = j.sh[0] - j.hd[0], dy = j.sh[1] - j.hd[1], dl = Math.hypot(dx, dy) || 1; line([j.sh, [j.hd[0] + dx / dl * j.hr, j.hd[1] + dy / dl * j.hr]], FG) } line([j.hip, j.kF, j.ftF], FG); line([j.sh, j.elF, j.haF], FG);
  // head
  const hc = P(j.hd); x.strokeStyle = FG; x.lineWidth = Math.max(4, h * .024); x.beginPath(); x.arc(hc[0], hc[1], j.hr, 0, 7); x.stroke();
  // face: two eyes (blink every few seconds), eyebrows follow the mood
  x.fillStyle = FG; const r = j.hr; const er = Math.max(2.2, r * .1), eyY = hc[1] - r * .14;
  const blink = ((t + ph0 * .9) % 3.4) < .12 ? .15 : 1;
  const gazeX = a.gaze === 'away' ? -d * r * .09 : a.gaze === 'toward' ? d * r * .09 : 0;
  const gazeY = a.gaze === 'down' ? r * .09 : a.gaze === 'up' ? -r * .07 : 0;
  for (const k of [.1, .52]) { x.beginPath(); x.ellipse(hc[0] + d * r * k + gazeX, eyY + gazeY, er, er * blink, 0, 0, 7); x.fill() }
  x.lineWidth = Math.max(2, r * .07); x.strokeStyle = FG; const mo = a.mood;
  if (['sad', 'worried', 'angry', 'shy', 'tired'].includes(mo)) for (const k of [.1, .52]) {
    const bx = hc[0] + d * r * k, by = eyY - r * .26, inward = k < .3 ? 1 : -1;
    const tilt = mo === 'angry' ? inward * d * r * .16 : mo === 'worried' ? inward * d * r * .08 : mo === 'tired' ? r * .05 : -inward * d * r * .08;
    x.beginPath(); x.moveTo(bx - r * .17, by + tilt); x.lineTo(bx + r * .17, by - tilt); x.stroke();
  }
  const mx = hc[0] + d * r * .25, my = hc[1] + r * .42; x.lineWidth = Math.max(2, r * .09); x.strokeStyle = FG;
  if (speaking) { x.beginPath(); x.ellipse(mx, my, r * .2, r * (.04 + .2 * Math.min(1, env * 1.3)), 0, 0, 7); x.stroke() }
  else {
    const m = MOUTH[a.mood] || 0; x.beginPath();
    if (a.mood === 'angry') { x.moveTo(mx - r * .23, my + r * .12); x.lineTo(mx + r * .23, my - r * .02) }
    else if (a.mood === 'tired') { x.moveTo(mx - r * .18, my + r * .04); x.lineTo(mx + r * .18, my + r * .04) }
    else if (a.mood === 'worried' || a.mood === 'shy') { x.ellipse(mx, my + r * .03, r * .13, r * .16, 0, 0, 7) }
    else if (m == 0) { x.moveTo(mx - r * .25, my); x.lineTo(mx + r * .25, my) }
    else { x.arc(mx, my + m * r * .18, r * (a.mood === 'relieved' ? .22 : .28), m > 0 ? .15 * Math.PI : 1.15 * Math.PI, m > 0 ? .85 * Math.PI : 1.85 * Math.PI) }
    x.stroke();
  }
  if (a.accent === 'clip') { x.fillStyle = RED; x.beginPath(); x.arc(hc[0] - d * r * .85, hc[1] - r * .55, r * .2, 0, 7); x.fill() }
  x.restore();
  a.hands = { F: P(j.haF), B: P(j.haB), head: hc, top: hc[1] - r };
}
// ---------- props ----------
const PR = {
  desk(p) { const w = 190, hgt = 128; x.beginPath(); x.moveTo(-w / 2, -hgt); x.lineTo(w / 2, -hgt); x.moveTo(-w / 2 + 12, -hgt); x.lineTo(-w / 2 + 12, 0); x.moveTo(w / 2 - 12, -hgt); x.lineTo(w / 2 - 12, 0); x.stroke();
    x.beginPath(); x.moveTo(-30, -hgt); x.lineTo(-18, -hgt - 6); x.lineTo(30, -hgt - 6); x.moveTo(-20, -hgt - 6); x.lineTo(-34, -hgt - 52); x.lineTo(8, -hgt - 52); x.lineTo(20, -hgt - 6); x.stroke() },
  calendar(p) { const w = 70; x.beginPath(); x.rect(-w / 2, -w, w, w); x.moveTo(-w / 2, -w * .78); x.lineTo(w / 2, -w * .78); x.moveTo(-w * .25, -w - 8); x.lineTo(-w * .25, -w + 8); x.moveTo(w * .25, -w - 8); x.lineTo(w * .25, -w + 8); x.stroke(); txt(p.text || 'غدا', 0, -w * .36, 30, RED) },
  clock(p) { const r = 38; x.beginPath(); x.arc(0, -r, r, 0, 7); x.stroke(); const f = p.frac == null ? .25 : p.frac; x.fillStyle = RED; x.beginPath(); x.moveTo(0, -r); x.arc(0, -r, r - 4, -Math.PI / 2, -Math.PI / 2 + f * 6.283); x.closePath(); x.fill(); x.beginPath(); x.moveTo(0, -r); x.lineTo(0, -r * 1.7); x.stroke() },
  stack(p) { const n = p.n || 6, w = 90, hh = 24; for (let i = 0; i < n; i++) { x.beginPath(); x.rect(-w / 2 + (i % 2 ? 8 : -8), -hh * (i + 1), w, hh); x.stroke() } },
  heart(p) { const s = p.size || 36; x.fillStyle = RED; x.beginPath(); x.moveTo(0, -s * .3); x.bezierCurveTo(-s, -s * 1.1, -s * 1.3, -s * .1, 0, s * .7); x.bezierCurveTo(s * 1.3, -s * .1, s, -s * 1.1, 0, -s * .3); x.fill() },
  frame(p) { const w = 120, hh = 150; x.beginPath(); x.rect(-w / 2, -hh, w, hh); x.stroke(); x.save(); x.translate(0, -hh / 2); if (p.content === 'heart') PR.heart({ size: 24 }); else if (p.content === 'sun') { x.translate(0, 20); PR.sun({ r: 16 }) } x.restore() },
  jar(p) { x.beginPath(); x.roundRect(-30, -64, 60, 64, 12); x.moveTo(-22, -64); x.lineTo(-22, -76); x.lineTo(22, -76); x.lineTo(22, -64); x.stroke(); x.beginPath(); x.roundRect(-18, -34, 36, 22, 6); x.stroke() },
  sun(p) { const r = p.r || 26; x.strokeStyle = RED; x.fillStyle = RED; x.beginPath(); x.arc(0, -r - 30, r, 0, 7); x.fill(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; x.beginPath(); x.moveTo(Math.cos(a) * (r + 10), -r - 30 + Math.sin(a) * (r + 10)); x.lineTo(Math.cos(a) * (r + 22), -r - 30 + Math.sin(a) * (r + 22)); x.stroke() } },
  scale(p) { const tilt = p.tilt == null ? -.1 : p.tilt, w = 240, hh = 300; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, -hh); x.moveTo(-60, 0); x.lineTo(60, 0); x.stroke(); x.save(); x.translate(0, -hh); x.rotate(tilt); x.beginPath(); x.moveTo(-w / 2, 0); x.lineTo(w / 2, 0); x.stroke();
    x.save(); x.translate(-w / 2, 0); x.rotate(-tilt); x.beginPath(); x.moveTo(-30, 0); x.lineTo(0, 30); x.lineTo(30, 0); x.stroke(); x.translate(0, 8); x.scale(.6, .6); PR.laptop(); x.restore();
    x.save(); x.translate(w / 2, 0); x.rotate(-tilt); x.beginPath(); x.moveTo(-30, 0); x.lineTo(0, 30); x.lineTo(30, 0); x.stroke(); x.translate(0, 20); PR.heart({ size: 22 }); x.restore(); x.restore() },
  laptop(p) { x.beginPath(); x.moveTo(-34, 0); x.lineTo(34, 0); x.moveTo(-26, 0); x.lineTo(-34, -52); x.lineTo(14, -52); x.lineTo(24, 0); x.stroke() },
  spotlight(p) { x.save(); x.globalAlpha *= .22; x.fillStyle = RED; x.beginPath(); x.moveTo(-20, -900); x.lineTo(20, -900); x.lineTo(130, 0); x.lineTo(-130, 0); x.fill(); x.restore() },
  door(p) { x.beginPath(); x.rect(-45, -230, 90, 230); x.moveTo(-45, -230); x.lineTo(-70, -215); x.lineTo(-70, 10); x.lineTo(-45, 0); x.stroke() },
  board(p) { const w = p.w || 470, hh = p.h || 110; x.beginPath(); x.rect(-w / 2, -hh, w, hh); x.stroke(); txt(p.text || '', 0, -hh / 2, 44, FG) },
  chairs(p) { const n = p.n || 4; for (let i = 0; i < n; i++) { const cx = (i - (n - 1) / 2) * 90; x.beginPath(); x.moveTo(cx - 20, 0); x.lineTo(cx - 20, -60); x.lineTo(cx + 20, -60); x.lineTo(cx + 20, 0); x.moveTo(cx - 20, -60); x.lineTo(cx - 22, -120); x.stroke() } },
  phone(p) { x.beginPath(); x.roundRect(-18, -64, 36, 64, 7); x.stroke(); x.beginPath(); x.moveTo(-6, -8); x.lineTo(6, -8); x.stroke() },
  bulb(p) { x.fillStyle = RED; x.beginPath(); x.arc(0, -56, 26, 0, 7); x.stroke(); x.globalAlpha *= .35; x.fill(); x.globalAlpha /= .35; x.beginPath(); x.moveTo(-12, -28); x.lineTo(-12, -14); x.lineTo(12, -14); x.lineTo(12, -28); x.stroke(); for (let i = 0; i < 6; i++) { const a = -Math.PI + i * Math.PI / 5; x.beginPath(); x.moveTo(Math.cos(a) * 38, -56 + Math.sin(a) * 38); x.lineTo(Math.cos(a) * 52, -56 + Math.sin(a) * 52); x.stroke() } },
  arrow(p) { const L = p.len || 120, d = p.dir === 'down' ? -1 : 1; x.strokeStyle = RED; x.lineWidth = 8; x.beginPath(); x.moveTo(0, 0); x.lineTo(0, d * -L); x.moveTo(-22, d * -L + d * 26); x.lineTo(0, d * -L); x.lineTo(22, d * -L + d * 26); x.stroke() },
  coin(p) { const r = p.r || 30; x.fillStyle = RED; x.beginPath(); x.arc(0, -r, r, 0, 7); x.stroke(); x.globalAlpha *= .3; x.fill(); x.globalAlpha /= .3; x.beginPath(); x.arc(0, -r, r * .62, 0, 7); x.stroke() },
  warning(p) { x.strokeStyle = RED; x.beginPath(); x.moveTo(0, -90); x.lineTo(46, -10); x.lineTo(-46, -10); x.closePath(); x.stroke(); x.fillStyle = RED; x.beginPath(); x.rect(-3, -66, 6, 30); x.fill(); x.beginPath(); x.arc(0, -24, 4, 0, 7); x.fill() },
  cross(p) { const r = p.r || 34; x.strokeStyle = RED; x.lineWidth = 12; x.beginPath(); x.moveTo(-r, -2 * r); x.lineTo(r, 0); x.moveTo(r, -2 * r); x.lineTo(-r, 0); x.stroke() },
  tick(p) { const r = p.r || 34; x.strokeStyle = FG; x.lineWidth = 12; x.beginPath(); x.moveTo(-r, -r); x.lineTo(-r * .25, -r * .2); x.lineTo(r, -r * 2); x.stroke() },
  trophy(p) { x.beginPath(); x.moveTo(-34, -110); x.lineTo(34, -110); x.lineTo(24, -62); x.quadraticCurveTo(0, -44, -24, -62); x.closePath(); x.moveTo(0, -50); x.lineTo(0, -22); x.moveTo(-22, -22); x.lineTo(22, -22); x.lineTo(22, 0); x.lineTo(-22, 0); x.closePath(); x.stroke() },
  bread(p) { x.beginPath(); x.ellipse(0, -20, 48, 25, 0, 0, 7); x.stroke(); x.beginPath(); x.moveTo(-22, -31); x.quadraticCurveTo(-10, -20, -22, -8); x.moveTo(0, -42); x.quadraticCurveTo(12, -20, 0, 2); x.moveTo(22, -31); x.quadraticCurveTo(10, -20, 22, -8); x.stroke() },
  envelope(p) { x.beginPath(); x.rect(-48, -62, 96, 62); x.moveTo(-48, -62); x.lineTo(0, -22); x.lineTo(48, -62); x.stroke() },
  tie(p) { x.beginPath(); x.moveTo(-14, -75); x.lineTo(14, -75); x.lineTo(10, -48); x.lineTo(23, -8); x.lineTo(0, 0); x.lineTo(-23, -8); x.lineTo(-10, -48); x.closePath(); x.stroke() },
  bag(p) { x.beginPath(); x.roundRect(-42, -62, 84, 62, 10); x.moveTo(-22, -62); x.quadraticCurveTo(-22, -98, 0, -98); x.quadraticCurveTo(22, -98, 22, -62); x.stroke() },
  bubbles(p) { const items = p.items || []; const bw = 330; let yy = -(items.length * 78); items.forEach((it, i) => { const age = (p._age || 0) - (it.delay != null ? it.delay : i * .7); if (age < 0) { yy += 78; return } const a = clamp(age / .25), out = it.side !== 'in'; x.save(); x.globalAlpha *= a; const bx = out ? -bw / 2 + 25 : -bw / 2 - 25;
      x.fillStyle = out ? '#2b2b35' : '#1c1c24'; x.strokeStyle = out ? FG : 'rgba(242,242,244,.5)'; x.lineWidth = 3; x.beginPath(); x.roundRect(bx, yy, bw, 60, 20); x.fill(); x.stroke(); txt(it.text || '', bx + bw / 2, yy + 30, 30, it.red ? RED : FG); x.restore(); yy += 78 }) },
  text(p) { txt(p.text || '', 0, 0, p.size || 40, p.color === 'red' ? RED : FG) }
};
function txt(s, px, py, size, col) { x.save(); x.font = `700 ${size}px ${K}`; x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(s, px, py); x.restore() }
function labelBox(s, px, py, col, a, sc) {
  x.save(); x.globalAlpha = a; x.translate(px, py); x.scale(sc, sc); x.font = `700 22px ${K}`; const w = x.measureText(s).width + 26; x.strokeStyle = col === 'red' ? RED : FG; x.lineWidth = 2; x.fillStyle = BG; x.beginPath(); x.rect(-w / 2, -17, w, 34); x.fill(); x.stroke(); txt(s, 0, 1, 22, col === 'red' ? RED : FG); x.restore() }
// ---------- state timeline ----------
let ACT = {}, PROPS = [], LABELS = [], FADES = [];
function build() {
  const bt = i => PT[i];
  const actors = {};
  for (const id in CAST) { const c = CAST[id]; actors[id] = { id, h: (c.kind === 'child' ? CHILD : ADULT) * (c.scale || 1), accent: c.accent, keys: [], show: false } }
  PROPS = []; LABELS = []; FADES = [];
  B.forEach((b, i) => {
    if (!b) return; const t0 = bt(i);
    if (b.fade) FADES.push(t0);
    if (b.clear) { PROPS.forEach(p => { if (p.died == null) p.died = t0 }); }
    (b.remove || []).forEach(id => PROPS.forEach(p => { if (p.id === id && p.died == null) p.died = t0 }));
    for (const ad of (b.actors || [])) {
      const a = actors[ad.id]; if (!a) throw new Error('unknown actor ' + ad.id);
      const prev = a.keys.length ? a.keys[a.keys.length - 1] : { x: .5, dir: 1, pose: 'stand', mood: 'neutral', show: false };
      const k = { t: t0 + (ad.delay || 0), x: ad.x == null ? prev.x : ad.x, px: prev.x, dir: ad.dir || prev.dir, pose: ad.pose || (ad.x != null && ad.x !== prev.x && !ad.pose ? 'stand' : prev.pose), mood: ad.mood || prev.mood, gaze: ad.gaze || prev.gaze || 'forward', show: ad.show == null ? true : ad.show, speed: ad.speed, lift: ad.lift || 0 };
      if (prev.show === false && ad.show !== false) { k.px = k.x; k.fadein = true }
      a.keys.push(k);
    }
    (b.props || []).forEach((p, n) => {
      if (p.id) PROPS.forEach(old => { if (old.id === p.id && old.died == null) old.died = t0; });
      PROPS.push(Object.assign({ born: t0 + (p.delay != null ? p.delay : n * .18), died: null, enter: p.attach ? 'none' : 'drop', s: 1, y: 0 }, p));
    });
    if (b.label) LABELS.push(Object.assign({ t0, t1: null }, b.label)); 
    if (LABELS.length) { for (const l of LABELS) if (l.t1 == null && l.t0 < t0) l.t1 = t0 }
  });
  ACT = actors;
}
function actorState(a, t) {
  const ks = a.keys; let k = null; for (const q of ks) if (q.t <= t) k = q; if (!k) return null; const idx = ks.indexOf(k);
  const prevK = idx > 0 ? ks[idx - 1] : null;
  const dx = Math.abs(k.x - k.px) * W, dur = k.x === k.px ? 0 : Math.max(.5, dx / (a.h * (k.speed || 1.4)));
  const u = dur ? clamp((t - k.t) / dur) : 1; const walking = dur > 0 && u > 0 && u < 1;
  const cx = lerp(k.px, k.x, E.inOut(u)) * W;
  const tw = .45, v = clamp((t - k.t) / tw); const from = prevK ? (POSES[prevK.pose] || POSES.stand) : (POSES[k.pose] || POSES.stand); const to = POSES[k.pose] || POSES.stand;
  let pose = from.map((f, i) => lerp(f, to[i], E.inOut(v)));
  if (walking) { const ph = (u * dx) / (a.h * .55) * Math.PI; const s = Math.sin(ph) * 26; pose = pose.slice(); pose[6] = s; pose[7] = Math.max(0, -s) * .6; pose[8] = -s; pose[9] = Math.max(0, s) * .6; pose[2] = -s * .6 + 10; pose[4] = s * .6 - 6; }
  if (k.pose === 'sit' && !walking) { pose = pose.slice(); const ty = Math.sin(t * 9) * 3; pose[3] += ty; pose[5] -= ty }
  const alpha = k.show ? (k.fadein ? clamp((t - k.t) / .35) : 1) : (1 - clamp((t - k.t) / .3));
  const dir = (dx > 2 && u < 1) ? (k.x > k.px ? 1 : -1) : k.dir;
  if (alpha <= 0) return null;
  if (k.pose === 'hesitate') pose[0] += Math.sin(t * 31 + a.h) * 1.7;
  return { cx, curPose: pose, poseName: k.pose, h: a.h, dir, mood: k.mood, gaze: k.gaze || 'forward', accent: a.accent, alpha, lift: k.lift };
}
function drawProp(p, t) {
  const attachment = p.attach, owner = attachment && ACT[attachment.actor];
  const hand = owner && owner.hands && owner.hands[attachment.hand || 'F'];
  if (attachment && !hand) return;
  const age = t - p.born; if (age < 0) return; if (p.died != null && t > p.died + .25) return;
  let a = 1, dy = 0, sc = p.s;
  if (p.died != null) a = 1 - clamp((t - p.died) / .25);
  if (!attachment && p.enter === 'drop') { const u = clamp(age / .55); dy = -(1 - bounce(u)) * 700; a *= clamp(age / .1) }
  else if (p.enter === 'pop') { sc *= E.back(age / .4) }
  else if (p.enter === 'fade') { a *= clamp(age / .5) }
  else if (p.enter === 'slide' && !attachment) { dy = 0; a *= clamp(age / .3) }
  const px = attachment ? hand[0] + (attachment.dx || 0) : (p.x == null ? .5 : p.x) * W + (p.enter === 'slide' ? (1 - E.out3(age / .6)) * 300 : 0);
  const py = attachment ? hand[1] + (attachment.dy == null ? -12 : attachment.dy) : GROUND - (p.y || 0) + dy;
  x.save(); x.translate(px, py);
  if (attachment && attachment.rotation) x.rotate(attachment.rotation * Math.PI / 180);
  x.scale(sc, sc); x.globalAlpha = a; x.strokeStyle = FG; x.lineWidth = 5; x.lineCap = 'round'; x.lineJoin = 'round'; x.fillStyle = FG;
  p._age = age; if (!PR[p.type]) throw new Error('unknown prop ' + p.type); PR[p.type](p); x.restore(); p._px = px; p._top = py - 100 * sc;
  if (!attachment && p.enter === 'drop' && p.y === 0) { const d = age - .5; if (d > 0 && d < .4) { const u = d / .4; x.save(); x.globalAlpha = (1 - u) * .5; x.strokeStyle = FG; x.lineWidth = 2; for (const sg of [-1, 1]) { x.beginPath(); x.arc(px + sg * (30 + u * 50), GROUND - 4 - u * 8, 4 + u * 6, 0, 7); x.stroke() } x.restore() } }
}
function speechEnd(p) { const a = Math.floor(PT[p] * FPS), e = p + 1 < PT.length ? Math.floor(PT[p + 1] * FPS) : ENV.length; let last = a; for (let i = a; i < Math.min(e, ENV.length); i++) if (ENV[i] > .08) last = i; return Math.max(PT[p] + .4, (last + 1) / FPS) }
// karaoke captions: each word lights up as it is spoken. Word times are ESTIMATED from the phrase's speech span and word length (no phoneme alignment).
const clamp2 = (v, a, b) => Math.max(a, Math.min(b, v));
function karaoke(t, p, s, y0, lh) {
  const words = STORY.phrases[p].split(' '), t0 = PT[p], t1 = speechEnd(p); const tot = words.reduce((q, w) => q + w.length + 1, 0); let cum = 0; const ws = words.map(w => { const a = t0 + (t1 - t0) * cum / tot; cum += w.length + 1; return a });
  if (typeof WT !== 'undefined' && WT[p] && WT[p].length === words.length + 1) { for (let q = 0; q < words.length; q++) ws[q] = WT[p][q]; }
  const b = B[p] || {}; let wi = 0; x.textAlign = 'right'; x.textBaseline = 'middle';
  s.lines.forEach((l, i) => {
    const lw = l.split(' '), full = x.measureText(l).width, sp = x.measureText(' ').width; let right = 360 + full / 2; const y = y0 + i * lh;
    lw.forEach(w => {
      const a = ws[wi], on = t >= a, cur = on && (wi + 1 >= ws.length ? t < t1 + .25 : t < ws[wi + 1]); const hot = b.hl && b.hl.split(' ').includes(w);
      const sc = cur ? .1 * E.back((t - a) / .18) : 0;
      x.save(); x.translate(right - x.measureText(w).width / 2, y); x.scale(1 + sc, 1 + sc); x.textAlign = 'center'; x.fillStyle = hot ? RED : cur ? '#ffffff' : on ? FG : 'rgba(242,242,244,.38)'; x.fillText(w, 0, 0); x.restore();
      right -= x.measureText(w).width + sp; wi++;
    });
  });
}
// weather: beat field `weather: "rain"` turns rain on, `"none"` turns it off; it stays until changed
function weatherAt(t) { let w = 'none', since = 0; B.forEach((b, i) => { if (b && b.weather && PT[i] <= t) { w = b.weather; since = PT[i] } }); return { w, since } }
function rain(t) {
  const { w, since } = weatherAt(t); if (w !== 'rain') return; const a = clamp((t - since) / .8);
  x.save(); x.strokeStyle = `rgba(170,190,225,${(.38 * a).toFixed(3)})`; x.lineWidth = 2; x.lineCap = 'round';
  for (let i = 0; i < 110; i++) { const sx = (i * 137.3) % (W + 160) - 80, sp = 900 + (i * 53) % 500, len = 28 + (i * 17) % 34, y = ((t * sp + i * 211) % (H + 120)) - 60; x.beginPath(); x.moveTo(sx, y); x.lineTo(sx - len * .28, y + len); x.stroke() }
  x.fillStyle = `rgba(20,30,60,${(.16 * a).toFixed(3)})`; x.fillRect(0, 0, W, H); x.restore();
}
function subtitle(t) {
  const p = phraseIdx(t), b = B[p] || {}, lt = t - PT[p]; if (b.big || (b.visual && b.visual.hide_subtitle)) return;
  x.font = `700 38px ${K}`; x.direction = 'rtl'; const s = subLines(x, t, 600, 38, K); const al = E.lin(s.lt / .18); const lh = 54, y0 = 1075 - (s.lines.length - 1) * lh / 2;
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.globalAlpha = al;
  if (STORY.captions === 'karaoke') { karaoke(t, p, s, y0, lh); x.globalAlpha = 1; return }
  s.lines.forEach((l, i) => {
    const y = y0 + i * lh; const hl = b.hl && l.includes(b.hl) ? b.hl : null;
    if (!hl) { x.fillStyle = FG; x.fillText(l, 360, y); return }
    const w = x.measureText(l).width, ix = l.indexOf(hl); const first = l.slice(0, ix), last = l.slice(ix + hl.length); let right = 360 + w / 2; x.textAlign = 'right';
    for (const [part, col] of [[first, FG], [hl, RED], [last, FG]]) { if (!part) continue; x.fillStyle = col; x.fillText(part, right, y); right -= x.measureText(part).width }
    x.textAlign = 'center';
  });
  x.globalAlpha = 1;
}
function bigText(t) {
  const p = phraseIdx(t), b = B[p]; if (!b || !b.big) return; const a = E.out3((t - PT[p]) / .5);
  x.globalAlpha = a; b.big.forEach((l, i) => { txt(l.text, 360, 560 + i * 90 - (b.big.length - 1) * 45, l.size || 58, l.color === 'red' ? RED : FG) }); x.globalAlpha = 1;
}
let _snap = null;
window.VF_RENDERERS = window.VF_RENDERERS || {}; window.VF_RENDERERS.stick = {
  async init() { build() },
  render(t) {
    if (STORY.loop && t > DUR - .7) {  // loop-friendly ending: cross-fade the last 0.7 s into the first frame
      if (!_snap) _snap = mk(W, H);
      const u = clamp((t - (DUR - .7)) / .7); this.draw(.35); _snap.getContext('2d').clearRect(0, 0, W, H); _snap.getContext('2d').drawImage(c, 0, 0);
      this.draw(t); x.globalAlpha = E.inOut(u); x.drawImage(_snap, 0, 0); x.globalAlpha = 1; return;
    }
    this.draw(t);
  },
  draw(t) {
    x.fillStyle = BG; x.fillRect(0, 0, W, H);
    // camera: slow push-in over the whole video, small shake when a prop lands
    let shake = 0; for (const q of PROPS) if (q.enter === 'drop' && q.died == null) { const d = t - (q.born + .5); if (d > 0 && d < .25) shake += 5 * (1 - d / .25) }
    let punch = 0; B.forEach((b, i) => { if (b && (b.punch || b.hl && b.punch !== false)) { const d = t - PT[i]; if (d > 0 && d < .6) punch += .045 * Math.min(1, d / .06) * Math.exp(-d * 7) } });
    const p = phraseIdx(t), b = B[p] || {}, camera = (b.visual && b.visual.camera) || {};
    const shotZoom = ({ wide: .95, medium: 1.12, close: 1.65, detail: 2.2 })[camera.shot || 'medium'] || 1;
    const duration = Math.max(.25, camera.duration || .9), progress = clamp((t - PT[p]) / duration);
    const directedZoom = camera.move === 'push' ? lerp(1, shotZoom, progress) : camera.move === 'pull' ? lerp(shotZoom, 1, progress) : shotZoom;
    const zoom = (1 + .045 * clamp(t / DUR) + punch) * directedZoom;
    let focusX = typeof camera.x === 'number' ? camera.x * W : 360, focusY = typeof camera.y === 'number' ? camera.y * H : 700;
    if (camera.focus && ACT[camera.focus]) {
      const state = actorState(ACT[camera.focus], t);
      if (state) { focusX = state.cx; focusY = GROUND - state.h * .78 - (state.lift || 0); }
    } else if (camera.focus) {
      const prop = [...PROPS].reverse().find(q => q.id === camera.focus && q.born <= t && (q.died == null || t <= q.died + .25));
      if (prop && prop.attach && ACT[prop.attach.actor]) {
        const state = actorState(ACT[prop.attach.actor], t);
        if (state) { focusX = state.cx; focusY = GROUND - state.h * .78 - (state.lift || 0); }
      } else if (prop) { focusX = prop.x == null ? 360 : prop.x * W; focusY = GROUND - (prop.y || 0) - 90 * (prop.s || 1); }
    }
    // keep the view inside the world horizontally so figures are never cut by the frame edge
    { const half = 360 / zoom; focusX = half * 2 >= W ? 360 : clamp2(focusX, half, W - half); }
    const camY = 700 - Math.max(0, zoom - 1.1) * 190; // raise the picture when zoomed so feet stay above the subtitle
    x.save(); x.translate(360 + Math.sin(t * 90) * shake, camY + Math.cos(t * 77) * shake); x.scale(zoom, zoom); x.translate(-focusX, -focusY);
    x.strokeStyle = 'rgba(200,200,215,.45)'; x.lineWidth = 2; x.beginPath(); x.moveTo(-1500, GROUND); x.lineTo(W + 1500, GROUND); x.stroke();
    const speaker = b.speaker, env = envAt(t);
    for (const pr of PROPS) if (!pr.attach) drawProp(pr, t);
    for (const id in ACT) { const st = actorState(ACT[id], t); if (!st) continue; Object.assign(ACT[id], st); drawFigure(ACT[id], t, speaker === id, env) }
    for (const pr of PROPS) if (pr.attach) drawProp(pr, t);
    for (const l of LABELS) { if (t < l.t0 || (l.t1 != null && t > l.t1)) continue; let tx = (l.x == null ? .5 : l.x) * W, ty = 300;
      if (l.at && ACT[l.at] && ACT[l.at].hands) { tx = ACT[l.at].hands.head[0]; ty = ACT[l.at].hands.top - 40 } else if (l.at) { const pr = PROPS.find(q => q.id === l.at); if (pr && pr._px != null) { tx = pr._px; ty = pr._top - 24 } }
      labelBox(l.text, tx, ty, l.color, E.lin((t - l.t0) / .2), E.back((t - l.t0) / .3)) }
    x.restore();
    rain(t);
    const vg = x.createRadialGradient(360, 640, 120, 360, 640, 960); for (let k = 0; k <= 8; k++) { const u = k / 8; vg.addColorStop(u, `rgba(0,0,0,${(.4 * u * u * (3 - 2 * u)).toFixed(4)})`) } x.fillStyle = vg; x.fillRect(0, 0, W, H);
    if (STORY.progress_bar) { x.fillStyle = 'rgba(255,255,255,.18)'; x.fillRect(40, 14, W - 80, 5); x.fillStyle = RED; x.fillRect(40, 14, (W - 80) * clamp(t / DUR), 5) }
    subtitle(t); bigText(t);
    for (const f of FADES) { const d = Math.abs(t - f); if (d < .2) { x.fillStyle = `rgba(16,8,24,${1 - d / .2})`; x.fillRect(0, 0, W, H) } }
  }
};
})();
