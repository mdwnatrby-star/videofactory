// STYLE: stickman3d. The primary style of this repo: a rigged 3D stickman acting in 3D sets, lit and filmed by a camera rig.
// Uses the same story format as the legacy 2D `stick` style (phrases, cast, beats, scenes [{type:"stick"}]) plus 3D fields:
// scene/beat `world`, beat `light`, actor `z`, camera `angle` `orbit` `from` shots (see docs/STICKMAN3D.md).
// Loaded after lib3d.js, rig.js, props.js, worlds.js. Honest limits: procedural capsule/sphere meshes, no skinning, no imported models.
(() => {
const c = document.getElementById('c'), x = c.getContext('2d');
const K = '"Noto Kufi Arabic"', FG = '#f2f2f4', RED = '#e8303c', BG = '#100818';
const B = STORY.beats || [], CAST = STORY.cast || {}, SCL = STORY.scenes || [];
const ADULT = 1.75, CHILD = 1.15, XW = 4.2, ZW = 1.4, PXM = 1 / 188;
const lerp3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const bounce = u => { u = clamp(u); const n = 7.5625, d = 2.75; if (u < 1 / d) return n * u * u; if (u < 2 / d) return n * (u -= 1.5 / d) * u + .75; if (u < 2.5 / d) return n * (u -= 2.25 / d) * u + .9375; return n * (u -= 2.625 / d) * u + .984375 };
const POSES = SM3.POSES;
let ACT = {}, PROPS = [], LABELS = [], FADES = [], CAMS = [], WORLDAT = [], LIGHTAT = [], WEATHERAT = [];
// ---------- timeline ----------
function build() {
  const actors = {}; PROPS = []; LABELS = []; FADES = [];
  for (const id in CAST) { const cc = CAST[id], child = cc.kind === 'child'; actors[id] = { id, child, h: (child ? CHILD : ADULT) * (cc.scale || 1), accent: cc.accent, color: cc.color, top: cc.top, legs: cc.legs, outfit: cc.outfit, sash: cc.sash, tie: cc.tie, feat: cc.feat, headK: cc.head, build: cc.build, keys: [], ph0: [...id].reduce((q, ch) => q + ch.charCodeAt(0), 0) % 7 } }
  let cam = { shot: 'wide', move: 'hold' }, camStart = 0, world = (SCL[0] && SCL[0].world) || 'studio', light = 'day', weather = 'none';
  CAMS = []; WORLDAT = []; LIGHTAT = []; WEATHERAT = [];
  B.forEach((b, i) => {
    const t0 = PT[i];
    if (b && b.visual && b.visual.camera) { cam = b.visual.camera; camStart = t0 }
    else if (b && b.camera) { cam = b.camera; camStart = t0 }
    CAMS.push({ spec: cam, start: camStart, own: !!(b && ((b.visual && b.visual.camera) || b.camera)) });
    if (b && b.world) world = b.world; WORLDAT.push(world);
    if (b && b.light) LIGHTAT.push({ t: t0, v: b.light }); if (b && b.weather) WEATHERAT.push({ t: t0, v: b.weather });
    if (!b) return;
    if (b.fade) FADES.push(t0);
    if (b.clear) PROPS.forEach(p => { if (p.died == null) p.died = t0 });
    (b.remove || []).forEach(id => PROPS.forEach(p => { if (p.id === id && p.died == null) p.died = t0 }));
    for (const ad of (b.actors || [])) {
      const a = actors[ad.id]; if (!a) throw new Error('unknown actor ' + ad.id);
      const prev = a.keys.length ? a.keys[a.keys.length - 1] : { x: .5, z: 0, dir: 1, pose: 'stand', mood: 'neutral', show: false };
      const k = { t: t0 + (ad.delay || 0), x: ad.x == null ? prev.x : ad.x, z: ad.z == null ? prev.z : ad.z, px: prev.x, pz: prev.z, dir: ad.dir || prev.dir, pose: ad.pose || (ad.x != null && ad.x !== prev.x ? 'stand' : prev.pose), mood: ad.mood || prev.mood, gaze: ad.gaze || prev.gaze || 'forward', show: ad.show == null ? true : ad.show, jump: !!ad.jump, speed: ad.speed, lift: (ad.lift || 0) * PXM, yaw: ad.yaw };
      if ((prev.show === false || ad.jump) && ad.show !== false) { k.px = k.x; k.pz = k.z; k.fadein = !ad.jump }
      a.keys.push(k);
    }
    (b.props || []).forEach((p, n) => {
      if (p.id) PROPS.forEach(old => { if (old.id === p.id && old.died == null) old.died = t0 });
      PROPS.push(Object.assign({ born: t0 + (p.delay != null ? p.delay : n * .18), died: null, enter: p.attach ? 'none' : 'drop' }, p));
    });
    if (b.label) LABELS.push(Object.assign({ t0, t1: null }, b.label));
    for (const l of LABELS) if (l.t1 == null && l.t0 < t0) l.t1 = t0;
  });
  ACT = actors;
}
const wx = v => (v - .5) * XW, wz = v => (v || 0) * ZW;
function actorState(a, t) {
  const ks = a.keys; let k = null; for (const q of ks) if (q.t <= t) k = q; if (!k) return null; const idx = ks.indexOf(k), prevK = idx > 0 ? ks[idx - 1] : null;
  const dist = Math.hypot((k.x - k.px) * XW, (k.z - k.pz) * ZW), spd = a.h * (k.speed || (k.pose === 'run' ? 2.4 : 1.15)), dur = dist < .01 ? 0 : Math.max(.5, dist / spd);
  const u = dur ? clamp((t - k.t) / dur) : 1, walking = dur > 0 && u > 0 && u < 1, e = E.inOut(u);
  const px = lerp(k.px, k.x, e), pz = lerp(k.pz, k.z, e);
  const v = clamp((t - k.t) / .45), from = prevK ? (POSES[prevK.pose] || POSES.stand) : (POSES[k.pose] || POSES.stand), to = POSES[k.pose] || POSES.stand;
  let pose = from.map((f, i) => lerp(f, to[i], E.inOut(v)));
  let bob = 0;
  if (walking) { const run = k.pose === 'run', ph = (u * dist) / (a.h * (run ? .8 : .55)) * Math.PI, amp = run ? 38 : 26, s = Math.sin(ph) * amp; pose = pose.slice(); pose[6] = s; pose[7] = Math.max(0, -s) * (run ? 1.1 : .6); pose[8] = -s; pose[9] = Math.max(0, s) * (run ? 1.1 : .6); pose[2] = -s * .6 + 10; pose[4] = s * .6 - 6; bob = Math.abs(Math.sin(ph)) * .025 * a.h; if (run) { pose[0] = 12; pose[3] = -60; pose[5] = -60 } }
  if (k.pose === 'sit' && !walking && !(S3.ink && !STORY.tremor)) { pose = pose.slice(); const ty = Math.sin(t * 9) * 3; pose[3] += ty; pose[5] -= ty }
  if (k.pose === 'hesitate' && !(S3.ink && !STORY.tremor)) { pose = pose.slice(); pose[0] += Math.sin(t * 31 + a.h) * 1.7 }
  const alpha = k.show ? (k.fadein ? clamp((t - k.t) / .35) : 1) : (k.jump ? 0 : 1 - clamp((t - k.t) / .3)); if (alpha <= 0) return null;
  const dir = (dist > .02 && u < 1) ? (k.x > k.px ? 1 : k.x < k.px ? -1 : k.dir) : k.dir;
  const sinceFall = k.pose === 'fall' ? clamp((t - k.t) / .5) : 1, yawOff = (SM3.YAW[k.pose] || 0) * (k.pose === 'fall' ? sinceFall : v);
  return { x: wx(px), z: wz(pz), curPose: pose, poseName: k.pose, h: a.h, child: a.child, dir, mood: k.mood, gaze: k.gaze, accent: a.accent, color: a.color, top: a.top, legs: a.legs, outfit: a.outfit, sash: a.sash, tie: a.tie, feat: a.feat, headK: a.headK, build: a.build, yawAbs: k.yaw, alpha, lift: k.lift + bob, yawOff, ph0: a.ph0 };
}
// ---------- lighting ----------
const LIGHTS = { day: { amb: .46, col: [1, 1, 1], tint: [0, 0, 0, 0] }, warm: { amb: .44, col: [1.12, .94, .76], tint: [255, 150, 60, .09] }, cold: { amb: .42, col: [.78, .9, 1.12], tint: [60, 110, 210, .12] }, dusk: { amb: .38, col: [1.08, .82, .78], tint: [200, 80, 110, .10] }, night: { amb: .3, col: [.72, .78, 1.05], tint: [8, 14, 52, .26] }, dim: { amb: .3, col: [.86, .86, .92], tint: [0, 0, 0, .22] } };
function lightAt(t) {
  let cur = 'day', prev = 'day', since = -9; for (const l of LIGHTAT) if (l.t <= t) { prev = cur; cur = l.v; since = l.t }
  const A = LIGHTS[prev] || LIGHTS.day, Bb = LIGHTS[cur] || LIGHTS.day, u = E.inOut((t - since) / 1.2);
  const sf = c => c.map(v => 1 + (v - 1) * .4);  // keep figures near their own colour: strong coloured light made skin look pink or blue
  return { amb: lerp(A.amb, Bb.amb, u), col: lerp3(sf(A.col), sf(Bb.col), u), tint: [0, 1, 2, 3].map(i => lerp(A.tint[i], Bb.tint[i], u) * (i === 3 ? .6 : 1)) };
}
function weatherAt(t) { let w = 'none', since = 0; for (const q of WEATHERAT) if (q.t <= t) { w = q.v; since = q.t } return { w, since } }
// ---------- camera rig ----------
const SHOTS = { wide: { d: 9.5, tyAbs: 1.65, pit: 5, fov: 38, yaw: 0 }, medium: { d: 5.4, tyf: .55, pit: 3, fov: 38, yaw: -5 }, close: { d: 3.1, tyf: .86, pit: 1.5, fov: 38, yaw: 8 }, bust: { d: 2.0, tyf: .88, pit: 1, fov: 38, yaw: 6 }, face: { d: 1.25, tyf: .93, pit: 0, fov: 38, yaw: 8 }, detail: { d: 1.7, tyf: .62, pit: 0, fov: 38, yaw: 12 }, low: { d: 5.4, tyf: .5, pit: -9, fov: 40, yaw: 0 }, over_shoulder: { d: 3, tyf: .8, pit: 2, fov: 36, yaw: 0 } };
function focusPoint(spec, t, sh) {
  const f = spec.focus;
  if (f && ACT[f]) { const s = actorState(ACT[f], t); if (s) return { p: [s.x, sh.tyAbs != null ? sh.tyAbs : sh.tyf * s.h + (s.lift || 0), s.z], s } }
  if (f) { const pr = [...PROPS].reverse().find(q => q.id === f && q.born <= t + 1 && (q.died == null || t <= q.died + .3));
    if (pr) { if (pr.attach && ACT[pr.attach.actor]) { const s = actorState(ACT[pr.attach.actor], t); if (s) return { p: [s.x + s.dir * .22, sh.tyAbs != null ? sh.tyAbs : (.58 * s.h), s.z], s } } else return { p: [wx(pr.x == null ? .5 : pr.x), (pr.y || 0) * PXM + (sh.tyAbs != null ? sh.tyAbs : .3), wz(pr.z == null ? -.3 : pr.z)] } } }
  return { p: [typeof spec.x === 'number' ? wx(spec.x) : 0, sh.tyAbs != null ? sh.tyAbs : 1.0, 0] };
}
// a beat's camera may carry `cuts`: [{at: 0..1 of the line, shot, focus, from, angle, move, ...}]; each cut is a HARD cut to a new setup (camera department output, see core/cinema)
function segAt(ci, t, bi) {
  const c = CAMS[ci], spec = c.spec; if (!c.own || !spec.cuts || !spec.cuts.length) return { spec, start: c.start };
  const span = Math.max(1.2, ((PT[bi + 1] != null ? PT[bi + 1] : DUR) - c.start)); let eff = spec, st = c.start;
  for (const q of spec.cuts) { const tq = c.start + q.at * span; if (t >= tq) { eff = Object.assign({}, spec, { from: null, with: null, pitch: null, dist: null }, q, { cuts: null }); st = tq } }
  return { spec: eff, start: st };
}
function camPose(ci, t, bi) {
  const seg = segAt(ci, t, bi), spec = seg.spec, start = seg.start, sh = SHOTS[spec.shot || 'medium'] || SHOTS.medium, fp = focusPoint(spec, t, sh);
  const span = Math.max(1.2, ((PT[bi + 1] != null ? PT[bi + 1] : DUR) - start)), pr = clamp((t - start) / (spec.duration || span));
  const factor = spec.move === 'push' ? lerp(1.3, 1, E.inOut(pr)) : spec.move === 'pull' ? lerp(1, 1.3, E.inOut(pr)) : 1;
  let T = fp.p.slice(), d = sh.d * factor * (spec.dist || 1);
  if (spec.with && ACT[spec.with] && fp.s) { const o = actorState(ACT[spec.with], t); if (o) { const lo = Math.min(o.x, fp.s.x), hi = Math.max(o.x, fp.s.x), need = (hi - lo) / 2 + .8, dn = need / (Math.tan(rad_(spec.fov || sh.fov) / 2) * (W / H)); T[0] = (lo + hi) / 2; d = Math.max(d, dn) } }
  if (fp.s && (spec.shot === 'wide' || spec.shot === 'medium' || !spec.shot) && !spec.tight) {   // keep close companions in frame: widen to the group
    const xs = [fp.s.x]; for (const id in ACT) { const o = actorState(ACT[id], t); if (o && o !== fp.s && Math.abs(o.x - fp.s.x) < 2.6) xs.push(o.x) }
    if (xs.length > 1) { const lo = Math.min(...xs), hi = Math.max(...xs), need = (hi - lo) / 2 + .75, dn = need / (Math.tan(rad_(spec.fov || sh.fov) / 2) * (W / H)); if (dn > d) d = Math.min(11, dn); T[0] = (lo + hi) / 2 }
  }
  const yaw = rad_(((spec.angle != null ? spec.angle : sh.yaw)) + (spec.orbit || 0) * pr + Math.sin(t * .31) * 2.2), pit = rad_(spec.pitch != null ? spec.pitch : sh.pit), fov = spec.fov || sh.fov;
  if (spec.shot === 'over_shoulder' && spec.from && ACT[spec.from]) {
    const A = actorState(ACT[spec.from], t), Bt = fp.s; if (A && Bt) { const A3 = [A.x, 0, A.z], B3 = [Bt.x, 0, Bt.z]; let dv = S3.norm(S3.sub(A3, B3)); if (S3.len(S3.sub(A3, B3)) < .05) dv = [0, 0, 1];
      const perp = [-dv[2], 0, dv[0]], P = S3.add(S3.add(A3, S3.mul(dv, 2.9)), S3.add(S3.mul(perp, .8), [0, A.h * 1.02, 0])), ty = Bt.poseName === 'fall' ? .25 : Bt.poseName === 'sit' ? Bt.h * .55 : Bt.h * .72; return { P, T: [Bt.x, ty, Bt.z], fov } }
  }
  const half = d * Math.tan(rad_(fov) / 2) * (W / H), LIM = 3.4; T[0] = half >= LIM ? 0 : clamp(T[0], -LIM + half, LIM - half);
  const P = [T[0] + Math.sin(yaw) * Math.cos(pit) * d, T[1] + Math.sin(pit) * d, T[2] + Math.cos(yaw) * Math.cos(pit) * d];
  return { P, T, fov };
}
const rad_ = d => d * Math.PI / 180;
function cameraAt(t) {
  const bi = phraseIdx(t), ci = bi, cur = CAMS[ci]; let pose = camPose(ci, t, bi);
  const u = clamp((t - cur.start) / .7);
  if (u < 1) { const pc = CAMS[Math.max(0, bi - 1)];
    if (pc && pc.spec !== cur.spec && !(cur.own && cur.spec.cut) && cur.spec.shot !== 'over_shoulder' && pc.spec.shot !== 'over_shoulder') {  // over-shoulder cuts are hard cuts: a blend would fly the camera through the bodies
      const pp = camPose(Math.max(0, bi - 1), t, Math.max(0, bi - 1)), e = E.inOut(u); pose = { P: lerp3(pp.P, pose.P, e), T: lerp3(pp.T, pose.T, e), fov: lerp(pp.fov, pose.fov, e) } } }
  return pose;
}
// ---------- text overlays (shared look with the 2D style) ----------
function txt(s, px, py, size, col) { x.save(); x.font = `700 ${size}px ${K}`; x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = col; x.fillText(s, px, py); x.restore() }
function labelBox(s, px, py, col, a, sc) { x.save(); x.globalAlpha = a; x.translate(px, py); x.scale(sc, sc); x.font = `700 22px ${K}`; const w = x.measureText(s).width + 26; x.strokeStyle = col === 'red' ? RED : FG; x.lineWidth = 2; x.fillStyle = 'rgba(16,8,24,.8)'; x.beginPath(); x.rect(-w / 2, -17, w, 34); x.fill(); x.stroke(); txt(s, 0, 1, 22, col === 'red' ? RED : FG); x.restore() }
function speechEnd(p) { const a = Math.floor(PT[p] * FPS), e = p + 1 < PT.length ? Math.floor(PT[p + 1] * FPS) : ENV.length; let last = a; for (let i = a; i < Math.min(e, ENV.length); i++) if (ENV[i] > .08) last = i; return Math.max(PT[p] + .4, (last + 1) / FPS) }
function karaoke(t, p, s, y0, lh) {
  const words = STORY.phrases[p].split(' '), t0 = PT[p], t1 = speechEnd(p), tot = words.reduce((q, w) => q + w.length + 1, 0); let cum = 0; const ws = words.map(w => { const a = t0 + (t1 - t0) * cum / tot; cum += w.length + 1; return a });
  if (typeof WT !== 'undefined' && WT[p] && WT[p].length === words.length + 1) for (let q = 0; q < words.length; q++) ws[q] = WT[p][q];
  const b = B[p] || {}; let wi = 0; x.textAlign = 'right'; x.textBaseline = 'middle';
  s.lines.forEach((l, i) => { const lw = l.split(' '), full = x.measureText(l).width, sp = x.measureText(' ').width; let right = 360 + full / 2; const y = y0 + i * lh;
    lw.forEach(w => { const a = ws[wi], on = t >= a, cur = on && (wi + 1 >= ws.length ? t < t1 + .25 : t < ws[wi + 1]), hot = b.hl && b.hl.split(' ').includes(w), sc = cur ? .1 * E.back((t - a) / .18) : 0;
      x.save(); x.translate(right - x.measureText(w).width / 2, y); x.scale(1 + sc, 1 + sc); x.textAlign = 'center'; x.fillStyle = hot ? RED : cur ? '#ffffff' : on ? FG : 'rgba(242,242,244,.38)'; x.fillText(w, 0, 0); x.restore(); right -= x.measureText(w).width + sp; wi++ }) });
}
function subtitle(t) {
  if (STORY.no_subtitles) return;
  const p = phraseIdx(t), b = B[p] || {}; if (b.big || (b.visual && b.visual.hide_subtitle)) return;
  x.font = `700 38px ${K}`; x.direction = 'rtl'; const s = subLines(x, t, 600, 38, K), al = E.lin(s.lt / .18), lh = 54, y0 = 1075 - (s.lines.length - 1) * lh / 2;
  x.save(); x.fillStyle = 'rgba(8,4,14,.45)'; x.fillRect(0, 1075 - (s.lines.length) * lh / 2 - 14, W, s.lines.length * lh + 28); x.restore();
  x.textAlign = 'center'; x.textBaseline = 'middle'; x.globalAlpha = al;
  if (STORY.captions === 'karaoke') { karaoke(t, p, s, y0, lh); x.globalAlpha = 1; return }
  s.lines.forEach((l, i) => { const y = y0 + i * lh, hl = b.hl && l.includes(b.hl) ? b.hl : null; if (!hl) { x.fillStyle = FG; x.fillText(l, 360, y); return }
    const w = x.measureText(l).width, ix = l.indexOf(hl), first = l.slice(0, ix), last = l.slice(ix + hl.length); let right = 360 + w / 2; x.textAlign = 'right';
    for (const [part, col] of [[first, FG], [hl, RED], [last, FG]]) { if (!part) continue; x.fillStyle = col; x.fillText(part, right, y); right -= x.measureText(part).width } x.textAlign = 'center' });
  x.globalAlpha = 1;
}
function bigText(t) { const p = phraseIdx(t), b = B[p]; if (!b || !b.big) return; x.fillStyle = 'rgba(16,8,24,' + (.85 * E.out3((t - PT[p]) / .4)) + ')'; x.fillRect(0, 0, W, H); x.globalAlpha = E.out3((t - PT[p]) / .5); b.big.forEach((l, i) => txt(l.text, 360, 560 + i * 90 - (b.big.length - 1) * 45, l.size || 58, l.color === 'red' ? RED : FG)); x.globalAlpha = 1 }
// ---------- frame ----------
let _qaT = -9;
let _paper = null;
function paperCanvas() {
  if (_paper) return _paper; const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); let sd = 12345; const R = () => (sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296;
  const gr = g.createRadialGradient(W / 2, H * .45, 120, W / 2, H * .5, H * .78); gr.addColorStop(0, S3.pen ? '#f1e6cc' : '#e6d3ad'); gr.addColorStop(1, S3.pen ? '#dcc9a3' : '#c9ae82'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 26; i++) { const x0 = R() * W, y0 = R() * H, r = 80 + R() * 220, bg = g.createRadialGradient(x0, y0, 0, x0, y0, r); bg.addColorStop(0, 'rgba(120,85,45,' + (.05 + R() * .05).toFixed(3) + ')'); bg.addColorStop(1, 'rgba(120,85,45,0)'); g.fillStyle = bg; g.fillRect(x0 - r, y0 - r, r * 2, r * 2) }
  for (let i = 0; i < 9000; i++) { g.fillStyle = 'rgba(' + (R() < .5 ? '90,62,34' : '255,244,215') + ',' + (.04 + R() * .08).toFixed(3) + ')'; g.fillRect(R() * W, R() * H, 1 + R() * 2, 1 + R() * 2) }
  g.strokeStyle = 'rgba(90,62,34,.07)'; g.lineWidth = 1; for (let i = 0; i < 260; i++) { const x0 = R() * W, y0 = R() * H, a = R() * 6.28, l = 6 + R() * 22; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + Math.cos(a) * l, y0 + Math.sin(a) * l); g.stroke() }
  return _paper = c;
}
function inkGround(t) {  // sketchy horizontal strokes on the ground plane, stable per frame
  const h0 = S3.proj([0, 0, -40]), y0 = h0 ? Math.max(0, h0[1]) : H * .5; let sd = 99; const R = () => (sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296;
  x.lineCap = 'round'; for (let i = 0; i < 150; i++) { const u = Math.pow(R(), 1.6), y = y0 + 4 + u * (H - y0), len = 20 + u * 120 + R() * 60, x0 = R() * W - 20; x.strokeStyle = 'rgba(43,33,24,' + (.1 + u * .18).toFixed(3) + ')'; x.lineWidth = 1 + u * 1.5; x.beginPath(); x.moveTo(x0, y); x.lineTo(x0 + len, y + (R() - .5) * 3); x.stroke() }
}
function sky(wd) {
  if (S3.fl) { const g = x.createLinearGradient(0, 0, 0, H * .6); g.addColorStop(0, '#8fc0de'); g.addColorStop(1, '#f6cfa3'); x.fillStyle = g; x.fillRect(0, 0, W, H); return } if (S3.ink) { x.drawImage(paperCanvas(), 0, 0); return } const g = x.createLinearGradient(0, 0, 0, H * .75); g.addColorStop(0, wd.sky[0]); g.addColorStop(1, wd.sky[1]); x.fillStyle = g; x.fillRect(0, 0, W, H) }
function rain(t, cam) {
  const { w, since } = weatherAt(t); if (w !== 'rain') return; const a = clamp((t - since) / .8), T = cam.T;
  for (let i = 0; i < 40; i++) { const rx = T[0] + (((i * 37.7) % 6) - 3) * 1.2, rz = T[2] + (((i * 53.3) % 5) - 2.5) * 1.2, ph = (t * 1.4 + i * .37) % 1; S3.alpha = a * (1 - ph) * .6; S3.ring([rx, 0, rz], .05 + ph * .3, 'rgba(190,205,235,.7)', 1.3) }
  S3.alpha = a;
  for (let i = 0; i < 240; i++) { const px = T[0] + (((i * 37.7) % 14) - 7), pz = T[2] + (((i * 53.3) % 16) - 10), top = 7, y = top - ((t * 9 + i * 1.37) % top); const p0 = [px, y, pz], p1 = [px - .05, y - .55, pz], a0 = S3.proj(p0), a1 = S3.proj(p1); if (!a0 || !a1) continue;
    S3.push(a0[2], g => { g.strokeStyle = S3.ink ? 'rgba(43,33,24,.5)' : 'rgba(180,200,235,.55)'; g.lineWidth = Math.max(1, 2.2 * a0[3] / 190); g.lineCap = 'round'; g.beginPath(); g.moveTo(a0[0], a0[1]); g.lineTo(a1[0], a1[1]); g.stroke() }) }
  S3.alpha = 1;
}
function dust(t) { for (const q of PROPS) if (q.enter === 'drop' && !q.attach && q.died == null) { const d = t - (q.born + .45); if (d > 0 && d < .45) { const u = d / .45; S3.alpha = (1 - u) * .5; for (const sg of [-1, 1]) S3.ring([wx(q.x == null ? .5 : q.x) + sg * (.18 + u * .35), 0, wz(q.z == null ? -.3 : q.z)], .04 + u * .08, 'rgba(240,240,250,.8)', 2); S3.alpha = 1 } } }
function drawFrame(t) {
  const bi = phraseIdx(t), b = B[bi] || {}, wname = WORLDAT[bi] || 'studio', wd = WORLDS3[wname]; if (!wd) throw new Error('unknown stickman3d world ' + wname);
  const lt = lightAt(t); S3.light.amb = lt.amb; S3.light.col = lt.col; S3.fog.col = wd.fog;
  // camera + punch/shake
  let punch = 0; B.forEach((bb, i) => { if (bb && (bb.punch || bb.hl && bb.punch !== false)) { const d = t - PT[i]; if (d > 0 && d < .6) punch += .04 * Math.min(1, d / .06) * Math.exp(-d * 7) } });
  let shake = 0; for (const q of PROPS) if (q.enter === 'drop' && !q.attach && q.died == null) { const d = t - (q.born + .45); if (d > 0 && d < .25) shake += .012 * (1 - d / .25) }
  const cam = cameraAt(t); let P = cam.P; if (punch) P = S3.add(cam.T, S3.mul(S3.sub(cam.P, cam.T), 1 - punch * 1.5)); if (shake) P = S3.add(P, [Math.sin(t * 90) * shake, Math.cos(t * 77) * shake, 0]);
  S3.setCamera(P, cam.T, cam.fov, H * .44);
  S3.fl = STORY.look === 'flat'; S3.pen = STORY.look === 'pen'; S3.INK = S3.pen ? '#3a2e25' : '#2b2118'; S3.ink = STORY.look === 'ink' || S3.fl || S3.pen; S3.boil = Math.floor(t * 8); S3.wobAmp = STORY.wobble == null ? (S3.pen ? .7 : 0) : +STORY.wobble; S3.paperK = .8 + .4 * lt.amb;
  sky(wd);
  const gcol = wd.ground.map(h => S3.shade(h, S3.light.amb * 1.6, 0));
  if (S3.fl) { const hz = S3.proj([0, 0, -40]), y0 = hz ? Math.max(0, hz[1]) : H * .5; x.fillStyle = '#e6d3ad'; x.fillRect(0, y0, W, H - y0); x.strokeStyle = S3.INK; x.lineWidth = 4; x.beginPath(); x.moveTo(0, y0); x.lineTo(W, y0); x.stroke() }
  else if (S3.ink) { const pk = S3.paperK; (S3.pen ? S3.ground(x, [222 * pk, 205 * pk, 170 * pk], [233 * pk, 218 * pk, 186 * pk], [0, 0, 0], 0, {}) : S3.ground(x, [196 * pk, 170 * pk, 128 * pk], [214 * pk, 191 * pk, 150 * pk], [0, 0, 0], 0, {})); inkGround(t) }
  else S3.ground(x, gcol[0], gcol[1], S3.rgb(wd.grid[0]), wd.grid[1], { step: wd.step || 1 });
  wd.build();
  dust(t);
  let env = envAt(t); if (S3.ink) { let e = 0; for (let i = 0; i < 8; i++) e += envAt(Math.max(0, t - i * .04)); env = e / 8 * .6 }  // ink: smoothed, gentler speech motion (no per-frame arm jitter)
  const speaker = b.speaker;
  for (const id in ACT) { const st = actorState(ACT[id], t); if (!st) { ACT[id].rig = null; continue } ACT[id].st = st; ACT[id].rig = SM3.drawFigure(st, t, speaker === id, env, st.ph0) }
  for (const p of PROPS) {
    const age = t - p.born; if (age < 0 || (p.died != null && t > p.died + .25)) continue; const f = PR3[p.type]; if (!f) throw new Error('unknown prop ' + p.type);
    let a = 1, dy = 0, dxs = 0; if (p.died != null) a = 1 - clamp((t - p.died) / .25);
    const att = p.attach, owner = att && ACT[att.actor] && ACT[att.actor].rig;
    if (att && !owner) continue;
    if (!att && p.enter === 'drop') { dy = (1 - bounce(age / .55)) * 3.4; a *= clamp(age / .1) } else if (p.enter === 'pop') { a *= clamp(age / .25); dy = (1 - E.back(age / .4)) * .25 } else if (p.enter === 'fade') a *= clamp(age / .5); else if (p.enter === 'slide' && !att) { dxs = (1 - E.out3(age / .6)) * 1.5; a *= clamp(age / .3) }
    let at, yaw = p.yaw != null ? p.yaw : -.28;
    if (att) { const hd = owner.hands[att.hand || 'F'], dir = ACT[att.actor].st ? ACT[att.actor].st.dir : 1; at = S3.add(S3.add(hd, S3.mul(owner.fwd, (att.dx || 0) * PXM)), [0, -((att.dy == null ? -12 : att.dy) * PXM) - .1, 0]); yaw = -Math.atan2(owner.fwd[2], owner.fwd[0]) }
    else at = [wx(p.x == null ? .5 : p.x) + dxs, (p.y || 0) * PXM + dy, wz(p.z == null ? -.3 : p.z)];
    S3.alpha = a; p._at = at; f(p, { at, yaw, age }); S3.alpha = 1;
    if (!att && ['desk', 'door', 'board', 'chairs', 'stack', 'frame', 'jar', 'trophy', 'bag', 'laptop', 'bread'].includes(p.type)) S3.disc([at[0], 0, at[2]], .45, .22, 'rgba(0,0,0,' + (.25 * a).toFixed(3) + ')');
  }
  rain(t, cam);
  S3.flush(x);
  // overlays: light tint, vignette
  const tn = lt.tint; if (!S3.ink && tn[3] > .002) { x.fillStyle = `rgba(${tn[0] | 0},${tn[1] | 0},${tn[2] | 0},${tn[3].toFixed(3)})`; x.fillRect(0, 0, W, H) }
  const { w, since } = weatherAt(t); if (w === 'rain' && !S3.ink) { x.fillStyle = `rgba(20,30,60,${(.18 * clamp((t - since) / .8)).toFixed(3)})`; x.fillRect(0, 0, W, H) }
  const vg = x.createRadialGradient(360, 620, 140, 360, 620, 960); for (let k = 0; k <= 8; k++) { const u = k / 8; vg.addColorStop(u, S3.ink ? `rgba(70,45,20,${(.38 * u * u * (3 - 2 * u)).toFixed(4)})` : `rgba(0,0,0,${(.45 * u * u * (3 - 2 * u)).toFixed(4)})`) } x.fillStyle = vg; x.fillRect(0, 0, W, H);
  for (const l of LABELS) { if (t < l.t0 || (l.t1 != null && t > l.t1)) continue; let tx = (l.x == null ? .5 : l.x) * W, ty = 300;
    if (l.at && ACT[l.at] && ACT[l.at].rig) { const hp = S3.proj([ACT[l.at].rig.head[0], ACT[l.at].rig.top + .12, ACT[l.at].rig.head[2]]); if (hp) { tx = hp[0]; ty = hp[1] - 20 } }
    else if (l.at) { const pr = PROPS.find(q => q.id === l.at && q._at); if (pr) { const pp = S3.proj([pr._at[0], pr._at[1] + .6, pr._at[2]]); if (pp) { tx = pp[0]; ty = pp[1] } } }
    tx = clamp(tx, 90, W - 90); ty = clamp(ty, 70, 980); labelBox(l.text, tx, ty, l.color, E.lin((t - l.t0) / .2), E.back((t - l.t0) / .3)) }
  if (STORY.progress_bar) { x.fillStyle = 'rgba(255,255,255,.18)'; x.fillRect(40, 14, W - 80, 5); x.fillStyle = RED; x.fillRect(40, 14, (W - 80) * clamp(t / DUR), 5) }
  subtitle(t); bigText(t);
  for (const f of FADES) { const d = Math.abs(t - f); if (d < .2) { x.fillStyle = `rgba(16,8,24,${1 - d / .2})`; x.fillRect(0, 0, W, H) } }
  // framing QA: the focus actor's head must stay inside the frame once the camera has settled
  const sg = segAt(bi, t, bi), spec = sg.spec, fa = spec.focus && ACT[spec.focus] && ACT[spec.focus].rig;
  if (fa && t - sg.start > 1 && t - _qaT > .5 && !(b.visual && b.visual.hide_subtitle && false)) { const hp = S3.proj(fa.head); if (hp && (hp[0] < 30 || hp[0] > W - 30 || hp[1] < 24 || hp[1] > 1000)) { window.QA.push({ t: +t.toFixed(2), what: 'framing: focus head outside safe frame', x: Math.round(hp[0]), y: Math.round(hp[1]) }); _qaT = t } }
}
window.VF_RENDERERS = window.VF_RENDERERS || {}; window.VF_RENDERERS.stickman3d = {
  async init() { build() },
  render(t) { drawFrame(t) }
};
})();
