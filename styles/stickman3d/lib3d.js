// stickman3d / lib3d.js: a tiny software 3D layer on Canvas2D (no WebGL, no GPU).
// World units are metres: x right, y up, z toward the camera. Everything drawn in a frame is queued as an "item"
// with a camera depth, then sorted far to near (painter's algorithm). Good enough for readable, shaded stickmen.
(() => {
const TAU = Math.PI * 2;
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.hypot(a[0], a[1], a[2]);
const norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l] };
const mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const rgbCache = {};
function rgb(hex) {
  if (Array.isArray(hex)) return hex;
  if (rgbCache[hex]) return rgbCache[hex];
  const s = String(hex || '#cccccc').replace('#', '');
  return rgbCache[hex] = [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
}
const S3 = {
  items: [], decals: [], cam: null, alpha: 1,
  light: { dir: norm([-.45, .8, .55]), amb: .42, col: [1, 1, 1] },
  fog: { col: [16, 8, 24], start: 7, end: 38, max: .75 },
  add, sub, mul, dot, cross, len, norm, mix, rgb
};
// ---------- camera ----------
S3.setCamera = function (P, T, fov, cy) {
  const forward = norm(sub(T, P)), right = norm(cross(forward, [0, 1, 0])), up = cross(right, forward);
  S3.cam = { P, T, fov, forward, right, up, f: (H * .5) / Math.tan(fov * Math.PI / 360), cx: W * .5, cy: cy == null ? H * .44 : cy };
  S3.items = []; S3.decals = [];
};
S3.toCam = p => { const r = sub(p, S3.cam.P); return [dot(r, S3.cam.right), dot(r, S3.cam.up), dot(r, S3.cam.forward)] };
S3.proj = function (p) {
  const c = S3.toCam(p); if (c[2] < .15) return null; const k = S3.cam.f / c[2];
  return [S3.cam.cx + c[0] * k, S3.cam.cy - c[1] * k, c[2], k];
};
// ---------- ink sketch look (story.look = "ink"): flat paper fills, dark outlines, hatch shading ----------
S3.ink = false; S3.pen = false; S3.INK = '#2b2118'; S3.paperK = 1; S3.fl = false;
S3.inkFill = function (col, k, strong) { if (S3.fl) { const c = rgb(col); return [Math.min(255, c[0] * 1.04), Math.min(255, c[1] * 1.04), Math.min(255, c[2] * 1.04)] }  const c = mix([228, 209, 172], rgb(col), strong ? (S3.pen ? .88 : .7) : .26), kk = Math.min(1.04, .56 + .5 * (k == null ? 1 : k)) * S3.paperK; return [Math.min(255, c[0] * kk), Math.min(255, c[1] * kk), Math.min(255, c[2] * kk)] };
function hatchBox(g, x0, y0, x1, y1, sp, lw, a) { g.strokeStyle = 'rgba(43,33,24,' + a + ')'; g.lineWidth = lw; g.beginPath(); for (let c = x0 + y0; c < x1 + y1; c += sp) { g.moveTo(x0, c - x0); g.lineTo(x1, c - x1) } g.stroke() }
S3.boil = 0; S3.wobAmp = 0; S3.hash = n => { const v = Math.sin(n * 12.9898 + 78.233) * 43758.5453; return v - Math.floor(v) };
// hand-drawn wobble: circles and limb outlines drift a little, re-rolled ~8 times a second (line boil)
S3.wobCircle = function (g, cx, cy, R, seed) { const b = S3.boil, p1 = S3.hash(seed + b * 1.7) * 6.28, p2 = S3.hash(seed * 2.3 + b * 2.9) * 6.28, p3 = S3.hash(seed * 3.1 + b * .7) * 6.28, n = Math.max(18, Math.min(48, R | 0)); g.beginPath(); for (let i = 0; i <= n; i++) { const a = i / n * TAU, k = 1 + S3.wobAmp * (.016 * Math.sin(a * 2 + p1) + .013 * Math.sin(a * 3 + p2) + .008 * Math.sin(a * 5 + p3)), x = cx + Math.cos(a) * R * k, y = cy + Math.sin(a) * R * k; i ? g.lineTo(x, y) : g.moveTo(x, y) } g.closePath() };
S3.wobPath = function (g, ps, amp, seed) { const b = S3.boil; g.beginPath(); g.moveTo(ps[0][0], ps[0][1]); for (let i = 1; i < ps.length; i++) { const p0 = ps[i - 1], p1 = ps[i], dx = p1[0] - p0[0], dy = p1[1] - p0[1], l = Math.hypot(dx, dy) || 1, n = Math.max(1, Math.round(l / 34)), nx = -dy / l, ny = dx / l; for (let k = 1; k <= n; k++) { const u = k / n, o = k < n ? (S3.hash(seed + i * 5.1 + k * 1.3 + b * 3.7) - .5) * 2 * amp * S3.wobAmp : 0; g.lineTo(p0[0] + dx * u + nx * o, p0[1] + dy * u + ny * o) } } };
S3.depth = p => dot(sub(p, S3.cam.P), S3.cam.forward);
// ---------- colour / light ----------
function fogK(z) { const f = S3.fog; return Math.min(f.max, Math.max(0, (z - f.start) / (f.end - f.start)) * f.max) }
S3.shade = function (col, k, z) {
  const c = rgb(col), L = S3.light.col; let o = [c[0] * k * L[0], c[1] * k * L[1], c[2] * k * L[2]];
  o = mix(o, S3.fog.col, fogK(z)); return o;
};
const css = (c, a) => a == null || a >= 1 ? `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})` : `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
S3.css = css;
function push(z, draw) { S3.items.push({ z, a: S3.alpha, draw }) }
S3.push = push;
// ---------- primitives ----------
// capsule between two world points (limbs, torso, thin parts). Cylinder-style shading across the stroke.
S3.cap = function (a, b, r, col) {
  const pa = S3.proj(a), pb = S3.proj(b); if (!pa || !pb) return;
  const z = (pa[2] + pb[2]) / 2, w = Math.max(1.5, r * (pa[3] + pb[3]));
  const dx = pb[0] - pa[0], dy = pb[1] - pa[1], l = Math.hypot(dx, dy);
  push(z, g => {
    g.lineCap = 'round';
    if (l < .5) { if (S3.ink) { g.fillStyle = css(S3.inkFill(col, 1)); g.strokeStyle = S3.INK; g.lineWidth = 2.5; g.beginPath(); g.arc(pa[0], pa[1], w / 2, 0, TAU); g.fill(); g.stroke(); return } g.fillStyle = css(S3.shade(col, .9, z)); g.beginPath(); g.arc(pa[0], pa[1], w / 2, 0, TAU); g.fill(); return }
    let nx = -dy / l, ny = dx / l; if (nx * -.55 + ny * -.83 < 0) { nx = -nx; ny = -ny }  // normal points to the lit side (upper left)
    const mx = (pa[0] + pb[0]) / 2, my = (pa[1] + pb[1]) / 2, h = w / 2;
    if (S3.ink) {
      const ow = S3.pen ? Math.max(1.5, w * .1) : S3.fl ? Math.max(5, w * .24) : Math.max(3, w * .3); g.strokeStyle = S3.INK; g.lineWidth = w + ow; g.beginPath(); g.moveTo(pa[0], pa[1]); g.lineTo(pb[0], pb[1]); g.stroke();
      g.strokeStyle = css(S3.inkFill(col, 1)); g.lineWidth = w; g.stroke();
      if (S3.fl) return; g.strokeStyle = 'rgba(43,33,24,.32)'; g.lineWidth = Math.max(1.5, w * .22); g.beginPath(); g.moveTo(pa[0] - nx * h * .55, pa[1] - ny * h * .55); g.lineTo(pb[0] - nx * h * .55, pb[1] - ny * h * .55); g.stroke(); return;
    }
    const gr = g.createLinearGradient(mx + nx * h, my + ny * h, mx - nx * h, my - ny * h);
    gr.addColorStop(0, css(S3.shade(col, .86, z))); gr.addColorStop(.3, css(S3.shade(col, 1.08, z)));
    gr.addColorStop(.7, css(S3.shade(col, .68, z))); gr.addColorStop(1, css(S3.shade(col, .38, z)));
    g.strokeStyle = gr; g.lineWidth = w; g.beginPath(); g.moveTo(pa[0], pa[1]); g.lineTo(pb[0], pb[1]); g.stroke();
  });
};
S3.ball = function (c, r, col, opt) {
  const p = S3.proj(c); if (!p) return; const R = Math.max(1, r * p[3]);
  push(p[2], g => {
    if (S3.ink) {
      g.fillStyle = css(S3.inkFill(col, 1, opt && opt.strong)); g.beginPath(); g.arc(p[0], p[1], R, 0, TAU); g.fill();
      if (R > 5 && !S3.fl && !(opt && opt.glow)) { g.save(); g.beginPath(); g.arc(p[0], p[1], R, 0, TAU); g.clip(); g.strokeStyle = S3.pen ? 'rgba(43,33,24,.17)' : 'rgba(43,33,24,.5)'; g.lineWidth = S3.pen ? Math.max(.8, R * .012) : Math.max(1, R * .045); g.beginPath(); const sp = Math.max(3, R * (S3.pen ? .06 : .15)); for (let c = p[0] + p[1] + R * .6; c < p[0] + p[1] + R * 1.6; c += sp) { g.moveTo(p[0] - R, c - p[0] + R); g.lineTo(p[0] + R, c - p[0] - R) } g.stroke(); if (S3.pen) { g.strokeStyle = 'rgba(43,33,24,.1)'; g.lineWidth = Math.max(.7, R * .01); g.beginPath(); for (let c = p[0] - p[1] - R * 1.6; c < p[0] - p[1] - R * .5; c += sp * 1.3) { g.moveTo(p[0] - R, p[0] - R - c); g.lineTo(p[0] + R, p[0] + R - c) } g.stroke() } g.restore() }
      g.strokeStyle = opt && opt.glow ? 'rgba(43,33,24,.3)' : S3.INK; g.lineWidth = opt && opt.glow ? 1.5 : S3.pen ? Math.max(1.3, R * .026) : S3.fl ? Math.max(4, R * .055) : Math.max(2, R * .07); S3.wobCircle(g, p[0], p[1], R, p[0] * .37 + p[1] * .91); g.stroke(); return;
    }
    const gr = g.createRadialGradient(p[0] - R * .34, p[1] - R * .38, R * .08, p[0], p[1], R);
    gr.addColorStop(0, css(S3.shade(col, 1.22, p[2]))); gr.addColorStop(.55, css(S3.shade(col, .85, p[2]))); gr.addColorStop(1, css(S3.shade(col, .36, p[2])));
    g.fillStyle = gr; g.beginPath(); g.arc(p[0], p[1], R, 0, TAU); g.fill();
    if (opt && opt.glow && !S3.ink) { g.globalCompositeOperation = 'lighter'; const gg = g.createRadialGradient(p[0], p[1], R * .5, p[0], p[1], R * 3.2); gg.addColorStop(0, css(rgb(opt.glow), .45)); gg.addColorStop(1, css(rgb(opt.glow), 0)); g.fillStyle = gg; g.beginPath(); g.arc(p[0], p[1], R * 3.2, 0, TAU); g.fill(); g.globalCompositeOperation = 'source-over' }
  });
};
// faces: array of polygons (arrays of world points) of ONE convex object; centre is used to orient normals outward.
S3.faces = function (polys, center, col, opt) {
  opt = opt || {}; const P = S3.cam.P, L = S3.light, out = [];
  for (const poly of polys) {
    let n = norm(cross(sub(poly[1], poly[0]), sub(poly[2], poly[0])));
    let fc = [0, 0, 0]; for (const q of poly) fc = add(fc, q); fc = mul(fc, 1 / poly.length);
    if (dot(n, sub(fc, center)) < 0) n = mul(n, -1);
    if (!opt.two && dot(n, sub(P, fc)) <= 0) continue;
    const sp = []; let ok = true; for (const q of poly) { const s = S3.proj(q); if (!s) { ok = false; break } sp.push(s) }
    if (!ok) continue;
    const k = (opt.flat ? 1 : L.amb + (1 - L.amb) * Math.max(0, dot(n, L.dir)) + .12 * Math.max(0, n[1]));
    out.push({ sp, z: S3.depth(fc), k });
  }
  if (!out.length) return;
  out.sort((a, b) => b.z - a.z);
  const z = out.reduce((s, f) => s + f.z, 0) / out.length;
  push(z, g => {
    if (S3.ink) {
      for (const f of out) {
        g.beginPath(); f.sp.forEach((s, i) => i ? g.lineTo(s[0], s[1]) : g.moveTo(s[0], s[1])); g.closePath();
        const fc = S3.fl && !opt.strong && !opt.emit && !opt.flat ? (() => { const q = rgb(col), m = mix(q, [238, 196, 150], .62); return [Math.min(255, m[0] * (.9 + .12 * f.k)), Math.min(255, m[1] * (.9 + .12 * f.k)), Math.min(255, m[2] * (.9 + .12 * f.k))] })() : null;
        g.fillStyle = fc ? css(fc, opt.alpha) : css(opt.soft ? mix(S3.inkFill(col, .9), [228, 209, 172].map(v => v * S3.paperK), .45) : S3.inkFill(col, opt.emit ? 1.3 : f.k, opt.strong), opt.alpha); g.fill();
        if (opt.soft) { g.strokeStyle = g.fillStyle; g.lineWidth = 1; g.stroke(); continue }
        if (S3.pen && !opt.emit && !opt.noEdge && f.k < .97) { const xs = f.sp.map(s => s[0]), ys = f.sp.map(s => s[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), x1 = Math.max(...xs), y1 = Math.max(...ys); g.save(); g.clip(); hatchBox(g, x0, y0, x1, y1, f.k < .6 ? 5 : 8, .8, .16 + (1 - f.k) * .45); if (f.k < .8) { g.strokeStyle = 'rgba(43,33,24,' + (.12 + (1 - f.k) * .4) + ')'; g.lineWidth = .8; g.beginPath(); for (let c = x0 - y1; c < x1 - y0; c += 9) { g.moveTo(x0, x0 - c); g.lineTo(x1, x1 - c) } g.stroke() } g.restore() } else if (!S3.fl && !opt.emit && !opt.noEdge && f.k < .8 && (Math.max(...f.sp.map(q => q[0])) - Math.min(...f.sp.map(q => q[0]))) * (Math.max(...f.sp.map(q => q[1])) - Math.min(...f.sp.map(q => q[1]))) < 30000) { const xs = f.sp.map(s => s[0]), ys = f.sp.map(s => s[1]); g.save(); g.clip(); hatchBox(g, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), f.k < .6 ? 5 : 8, 1.1, f.k < .6 ? .5 : .32); g.restore() }
        g.strokeStyle = opt.noEdge ? 'rgba(43,33,24,.4)' : S3.INK; g.lineWidth = opt.noEdge ? 1.1 : S3.pen ? 1.25 : S3.fl ? 3.6 : 2.2; g.lineJoin = 'round'; g.stroke();
      } return;
    }
    for (const f of out) {
      g.beginPath(); f.sp.forEach((s, i) => i ? g.lineTo(s[0], s[1]) : g.moveTo(s[0], s[1])); g.closePath();
      g.fillStyle = css(S3.shade(opt.emit ? col : col, opt.emit ? 1 : f.k, f.z), opt.alpha); g.fill();
      if (!opt.noEdge) { g.strokeStyle = 'rgba(0,0,0,.22)'; g.lineWidth = 1; g.stroke() }
    }
  });
};
function rot(p, yaw, pitch) {
  let [x, y, z] = p; if (pitch) { const c = Math.cos(pitch), s = Math.sin(pitch); [y, z] = [y * c - z * s, y * s + z * c] }
  if (yaw) { const c = Math.cos(yaw), s = Math.sin(yaw); [x, z] = [x * c + z * s, -x * s + z * c] }
  return [x, y, z];
}
S3.rot = rot;
S3.box = function (c, size, col, opt) {
  opt = opt || {}; const h = [size[0] / 2, size[1] / 2, size[2] / 2], v = [];
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) v.push(add(rot([sx * h[0], sy * h[1], sz * h[2]], opt.yaw, opt.pitch), c));
  // v index = sx*4+sy*2+sz with (-1,+1) -> (0,1)
  const f = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]];
  S3.faces(f.map(q => q.map(i => v[i])), c, col, opt);
};
S3.prism = function (c, r, h, col, opt) { // vertical cylinder (pitch/yaw allowed) with n sides; rt = top radius for cones
  opt = opt || {}; const n = opt.n || 14, rt = opt.rt == null ? r : opt.rt, polys = [], bot = [], top = [];
  const pt = (a, rr, y) => add(rot([Math.cos(a) * rr, y, Math.sin(a) * rr], opt.yaw, opt.pitch), c);
  for (let i = 0; i < n; i++) {
    const a = TAU * i / n, b = TAU * (i + 1) / n;
    polys.push([pt(a, r, -h / 2), pt(b, r, -h / 2), pt(b, rt, h / 2), pt(a, rt, h / 2)]); bot.push(pt(a, r, -h / 2)); top.push(pt(a, rt, h / 2));
  }
  polys.push(bot); if (rt > 1e-4) polys.push(top);
  S3.faces(polys, c, col, Object.assign({ noEdge: true }, opt));
};
S3.ellipsoid = function (c, r, col, opt) {
  opt = opt || {}; const la = 10, lo = 16, v = [], polys = [];
  for (let a = 0; a <= la; a++) { const p = -Math.PI / 2 + Math.PI * a / la; for (let b = 0; b <= lo; b++) { const q = TAU * b / lo; v.push(add(rot([Math.cos(p) * Math.cos(q) * r[0], Math.sin(p) * r[1], Math.cos(p) * Math.sin(q) * r[2]], opt.yaw, opt.pitch), c)) } }
  for (let a = 0; a < la; a++) for (let b = 0; b < lo; b++) { const i = a * (lo + 1) + b, j = i + lo + 1; polys.push([v[i], v[j], v[j + 1], v[i + 1]]) }
  S3.faces(polys, c, col, Object.assign({ noEdge: true }, opt));
};
// flat polygon (double sided) given in world points
S3.flat = (pts, col, opt) => { let c = [0, 0, 0]; for (const q of pts) c = add(c, q); c = mul(c, 1 / pts.length); S3.faces([pts], c, col, Object.assign({ two: true }, opt || {})) };
// ink limb: one continuous outlined stroke through several joints (no visible joint seams)
S3.chain = function (pts, r, col, strong, kk) {
  const ps = pts.map(q => S3.proj(q)); if (ps.some(q => !q)) return; const z = ps.reduce((q, c) => q + c[2], 0) / ps.length, w = Math.max(2, r * ps.reduce((q, c) => q + c[3], 0) / ps.length * 2);
  push(z, g => {
    g.lineCap = g.lineJoin = 'round'; const path = () => { g.beginPath(); ps.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])) }, ow = S3.pen ? Math.max(1.5, w * .1) : S3.fl ? Math.max(5, w * .24) : Math.max(3, w * .3), seed = ps[0][0] * .37 + ps[0][1] * .91;
    S3.wobPath(g, ps, Math.max(.8, w * .07), seed); g.strokeStyle = S3.INK; g.lineWidth = w + ow * (1 + S3.wobAmp * .3 * (S3.hash(seed + S3.boil) - .5)); g.stroke(); path(); g.strokeStyle = css(S3.inkFill(col, kk || 1, strong)); g.lineWidth = w; g.stroke();
    const o = w * .27; if (!S3.fl) ps.forEach((q, i) => { if (!i) return; const p0 = ps[i - 1], dx = q[0] - p0[0], dy = q[1] - p0[1], l = Math.hypot(dx, dy) || 1; let nx = -dy / l, ny = dx / l; if (nx * -.55 + ny * -.83 < 0) { nx = -nx; ny = -ny } g.strokeStyle = 'rgba(43,33,24,.3)'; g.lineWidth = Math.max(1.5, w * .2); g.beginPath(); g.moveTo(p0[0] - nx * o, p0[1] - ny * o); g.lineTo(q[0] - nx * o, q[1] - ny * o); g.stroke() });
  });
};
// ink hand: palm, four fingers and a thumb drawn in screen space, pointing along the forearm
S3.hand = function (from, to, r, col, mirror, shape) {
  const pa = S3.proj(from), pb = S3.proj(to); if (!pa || !pb) return; const R = Math.max(3, r * pb[3]), ang = Math.atan2(pb[1] - pa[1], pb[0] - pa[0]), m = mirror ? -1 : 1; shape = shape || 'relax';
  push(pb[2] - .03, g => {
    g.save(); g.translate(pb[0], pb[1]); g.rotate(ang); g.lineCap = g.lineJoin = 'round';
    const fill = css(S3.inkFill(col, 1)), ow = S3.pen ? Math.max(1.4, R * .1) : Math.max(2.5, R * .2), fw = R * .46;
    const curl = { open: [.08, .08, .08, .08], relax: [.75, .85, .95, 1.05], fist: [2.2, 2.3, 2.3, 2.2], point: [.02, 2.3, 2.3, 2.2] }[shape] || [.5, .5, .5, .5], lenK = { open: 1, relax: .92, fist: .62, point: 1 }[shape];
    const fingers = []; for (let i = 0; i < 4; i++) {
      const y = (i - 1.5) * R * .42 * m, a = (i - 1.5) * (shape === 'open' ? .2 : .08) * m, L = R * (1.7 - Math.abs(i - 1.5) * .22) * (shape === 'point' && i === 0 ? 1.25 : lenK), c = curl[i], x0 = R * .7;
      const p1 = [x0 + Math.cos(a) * L * .55, y + Math.sin(a) * L * .55], a2 = a - m * c; fingers.push([[x0, y], p1, [p1[0] + Math.cos(a2) * L * .45, p1[1] + Math.sin(a2) * L * .45]]) }
    const ta = shape === 'fist' ? .55 : shape === 'point' ? -.2 : -.95, tl = R * (shape === 'fist' ? 1.0 : 1.1), t0 = [R * .45, -R * .7 * m], tc = shape === 'fist' ? [t0[0] + Math.cos(ta * m) * tl * .6, t0[1] + Math.sin(ta * m) * tl * .6] : null;
    const th = shape === 'fist' ? [t0, tc, [tc[0] + R * .2, tc[1] + R * .35 * m]] : [t0, [t0[0] + Math.cos(ta * m) * tl * .6, t0[1] + Math.sin(ta * m) * tl * .6], [t0[0] + Math.cos((ta - .3 * (shape === 'open' ? 1 : -1)) * m) * tl, t0[1] + Math.sin((ta - .3 * (shape === 'open' ? 1 : -1)) * m) * tl]];
    const draw = () => { for (const f of fingers.concat([th])) { g.beginPath(); g.moveTo(f[0][0], f[0][1]); g.lineTo(f[1][0], f[1][1]); g.lineTo(f[2][0], f[2][1]); g.stroke() } };
    g.strokeStyle = S3.INK; g.lineWidth = fw + ow; draw();
    g.fillStyle = fill; g.lineWidth = ow; g.beginPath(); g.ellipse(R * .55, 0, R * (shape === 'fist' ? 1.05 : 1.0), R * .85, 0, 0, TAU); g.fill(); g.stroke();
    g.strokeStyle = fill; g.lineWidth = fw; draw();
    if (shape === 'fist') { g.strokeStyle = 'rgba(43,33,24,.55)'; g.lineWidth = Math.max(1.2, R * .08); for (let i = 0; i < 4; i++) { const f = fingers[i]; g.beginPath(); g.moveTo(f[1][0], f[1][1]); g.lineTo(f[2][0], f[2][1]); g.stroke() } }
    g.restore();
  });
};
// ink rock: hand-drawn boulder as a billboard (jittered outline, light hatch on the shadow side). pos = centre, w/h in metres
S3.rock = function (pos, w, h, seed, col) {
  if (!S3.ink) { S3.ellipsoid(pos, [w / 2, h / 2, w / 3], col || '#8d887a', {}); return }
  S3.billboard(pos, (g, s) => {
    const W = w * 188 / 2, H = h * 188 / 2, n = 11, pts = []; for (let i = 0; i < n; i++) { const a = i / n * TAU, k = .86 + .2 * S3.hash(seed * 7.3 + i * 1.9 + S3.wobAmp * Math.floor(S3.boil / 3) * .01); pts.push([Math.cos(a) * W * k, Math.sin(a) * H * k * (a > 3.14 ? 1 : 1.05)]) }
    const blob = () => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath() };
    const base = col || '#8d887a'; g.lineJoin = g.lineCap = 'round';
    blob(); g.fillStyle = css(S3.inkFill(base, 1, true)); g.fill();
    g.save(); blob(); g.clip(); g.strokeStyle = 'rgba(43,33,24,.42)'; g.lineWidth = 1.3 / s; g.beginPath(); const sp = 7 / s; for (let c = -W - H; c < W + H; c += sp) { g.moveTo(c - H, H); g.lineTo(c + H, -H) } g.stroke();
    g.fillStyle = css(S3.inkFill(base, 1, true)); g.beginPath(); g.ellipse(-W * .22, -H * .2, W * .78, H * .72, 0, 0, TAU); g.fill(); g.restore();
    blob(); g.strokeStyle = S3.INK; g.lineWidth = 2.6 / s; g.stroke();
    g.lineWidth = 1.6 / s; g.beginPath(); g.moveTo(-W * .45, H * .1); g.quadraticCurveTo(-W * .2, H * .32, W * .05, H * .22); g.stroke();
  });
};
// billboard: draw with 2D canvas calls at a world point; fn works in "stick pixels" (188 px = 1 m)
S3.billboard = function (pos, fn, unit) {
  const p = S3.proj(pos); if (!p) return; const s = p[3] / (unit || 188);
  push(p[2], g => { g.save(); g.translate(p[0], p[1]); g.scale(s, s); fn(g, s, p); g.restore() });
};
// ground decals (drawn after the floor, before items)
S3.disc = function (c, rx, rz, fill, n) {
  const pts = []; n = n || 22; for (let i = 0; i < n; i++) { const a = TAU * i / n, s = S3.proj([c[0] + Math.cos(a) * rx, 0.003, c[2] + Math.sin(a) * rz]); if (!s) return; pts.push(s) }
  const a0 = S3.alpha; S3.decals.push(g => { g.globalAlpha = a0; g.fillStyle = fill; g.beginPath(); pts.forEach((s, i) => i ? g.lineTo(s[0], s[1]) : g.moveTo(s[0], s[1])); g.closePath(); g.fill() });
};
S3.ring = function (c, r, stroke, w) {
  const pts = []; for (let i = 0; i <= 20; i++) { const a = TAU * i / 20, s = S3.proj([c[0] + Math.cos(a) * r, 0.003, c[2] + Math.sin(a) * r]); if (!s) return; pts.push(s) }
  S3.decals.push(g => { g.strokeStyle = stroke; g.lineWidth = w || 1.5; g.beginPath(); pts.forEach((s, i) => i ? g.lineTo(s[0], s[1]) : g.moveTo(s[0], s[1])); g.stroke() });
};
// ---------- ground plane with perspective grid ----------
function clipNear(poly) {
  const out = [], near = .2;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length], ina = a[2] >= near, inb = b[2] >= near;
    if (ina) out.push(a);
    if (ina !== inb) { const t = (near - a[2]) / (b[2] - a[2]); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, near]) }
  }
  return out;
}
S3.ground = function (g, nearCol, farCol, gridCol, gridA, opt) {
  opt = opt || {}; const R = 80, cam = S3.cam;
  const poly = clipNear([[-R, 0, -R], [R, 0, -R], [R, 0, R], [-R, 0, R]].map(p => S3.toCam(p)));
  if (poly.length < 3) return;
  const sp = poly.map(c => { const k = cam.f / c[2]; return [cam.cx + c[0] * k, cam.cy - c[1] * k] });
  const ys = sp.map(p => p[1]), top = Math.min(...ys), bot = Math.max(H, ...ys);
  const gr = g.createLinearGradient(0, top, 0, Math.min(bot, top + 900)); gr.addColorStop(0, css(farCol)); gr.addColorStop(1, css(nearCol));
  g.fillStyle = gr; g.beginPath(); sp.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fill();
  if (!gridA) return;
  g.lineWidth = 1.2; const seg = (a, b) => {
    let ca = S3.toCam(a), cb = S3.toCam(b), near = .2; if (ca[2] < near && cb[2] < near) return;
    if (ca[2] < near) { const t = (near - ca[2]) / (cb[2] - ca[2]); ca = [ca[0] + (cb[0] - ca[0]) * t, ca[1] + (cb[1] - ca[1]) * t, near] }
    else if (cb[2] < near) { const t = (near - cb[2]) / (ca[2] - cb[2]); cb = [cb[0] + (ca[0] - cb[0]) * t, cb[1] + (ca[1] - cb[1]) * t, near] }
    const k1 = cam.f / ca[2], k2 = cam.f / cb[2], zm = (ca[2] + cb[2]) / 2;
    g.strokeStyle = css(gridCol, gridA * (1 - Math.min(1, Math.max(0, (zm - 3) / 11)))); g.beginPath();
    g.moveTo(cam.cx + ca[0] * k1, cam.cy - ca[1] * k1); g.lineTo(cam.cx + cb[0] * k2, cam.cy - cb[1] * k2); g.stroke();
  };
  const step = opt.step || 1;
  for (let x = -16; x <= 16; x += step) seg([x, 0, -40], [x, 0, 14]);
  for (let z = -40; z <= 14; z += step) seg([-16, 0, z], [16, 0, z]);
};
S3.flush = function (g) {
  for (const d of S3.decals) d(g);
  S3.items.sort((a, b) => b.z - a.z);
  for (const it of S3.items) { g.save(); g.globalAlpha = it.a; it.draw(g); g.restore() }
};
window.S3 = S3;
})();
