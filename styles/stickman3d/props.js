// stickman3d / props.js: props built from 3D primitives (boxes, prisms, ellipsoids, capsules). Sizes are metres.
// Each builder gets (p, o) where o = {at:[x,y,z] ground point, yaw, age} and calls S3 primitives.
(() => {
const RED = '#e8303c', WOOD = '#8a6a4a', WOOD2 = '#6d5238', WHITE = '#e9e7f0', DARK = '#3a3148', PAPER = '#efe6d2', GLASS = '#9ec8e0', BREAD = '#c98a4b';
const K = '"Noto Kufi Arabic"';
const add = S3.add;
function H(o) {
  const L = c => add(o.at, S3.rot(c, o.yaw, 0));
  return {
    L,
    box: (c, s, col, opt) => S3.box(L(c), s, col, Object.assign({}, opt, { yaw: o.yaw + ((opt && opt.yaw) || 0) })),
    cyl: (c, r, h, col, opt) => S3.prism(L(c), r, h, col, Object.assign({}, opt, { yaw: o.yaw })),
    ell: (c, r, col, opt) => S3.ellipsoid(L(c), r, col, Object.assign({}, opt, { yaw: o.yaw + ((opt && opt.yaw) || 0) })),
    cap: (a, b, r, col) => S3.cap(L(a), L(b), r, col),
    ball: (c, r, col, opt) => S3.ball(L(c), r, col, opt),
    flat: (pts, col, opt) => S3.flat(pts.map(L), col, opt),
    bill: (c, fn, unit) => S3.billboard(L(c), fn, unit)
  };
}
function txt(g, s, x, y, size, col) { g.save(); g.font = `700 ${size}px ${K}`; g.direction = 'rtl'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(s, x, y); g.restore() }
const heart = (g, size, col) => { g.fillStyle = col || RED; g.beginPath(); g.moveTo(0, -size * .3); g.bezierCurveTo(-size, -size * 1.1, -size * 1.3, -size * .1, 0, size * .7); g.bezierCurveTo(size * 1.3, -size * .1, size, -size * 1.1, 0, -size * .3); g.fill() };
const PR3 = {
  desk(p, o) { const h = H(o);
    h.box([0, .72, 0], [1.05, .05, .58], WOOD); for (const sx of [-.48, .48]) for (const sz of [-.24, .24]) h.box([sx, .35, sz], [.05, .7, .05], WOOD2);
    h.box([0, .5, -.25], [.95, .3, .04], WOOD2);
    h.box([-.85, .43, .05], [.44, .05, .44], WOOD2); h.box([-.85, .75, -.17], [.44, .6, .05], WOOD2); for (const sx of [-1.04, -.66]) for (const sz of [-.15, .25]) h.box([sx, .2, sz], [.04, .4, .04], DARK) },
  calendar(p, o) { const h = H(o); h.box([0, .45, 0], [.42, .42, .03], WHITE); h.box([0, .62, .02], [.42, .08, .03], RED);
    h.bill([0, .42, .05], g => txt(g, p.text || 'غدا', 0, 0, 26, '#3a3148')) },
  clock(p, o) { const h = H(o), f = p.frac == null ? .25 : p.frac;
    h.cyl([0, .24, 0], .22, .06, WHITE, { pitch: Math.PI / 2 });
    h.bill([0, .24, .05], g => { g.fillStyle = RED; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 34, -Math.PI / 2, -Math.PI / 2 + f * 6.283); g.closePath(); g.fill(); g.strokeStyle = DARK; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -32); g.stroke() }) },
  stack(p, o) { const h = H(o), n = p.n || 6; for (let i = 0; i < n; i++) h.box([(i % 2 ? .04 : -.04), .065 + i * .13, 0], [.48, .12, .34], i % 2 ? '#d8d2c2' : '#efe6d2') },
  heart(p, o) { const h = H(o), s = (p.size || 36); h.bill([0, .3, 0], g => { const gr = g.createRadialGradient(-8, -12, 4, 0, 0, s * 1.3); gr.addColorStop(0, '#ff7a82'); gr.addColorStop(1, RED); g.save(); g.scale(1.6, 1.6); g.shadowColor = 'rgba(232,48,60,.6)'; g.shadowBlur = 24; heart(g, s, gr); g.restore() }) },
  frame(p, o) { const h = H(o); h.box([0, .85, 0], [.62, .8, .04], WOOD2); h.box([0, .85, .03], [.5, .68, .02], '#241c33');
    h.cap([-.16, .45, -.05], [-.28, 0, -.25], .018, WOOD); h.cap([.16, .45, -.05], [.28, 0, -.25], .018, WOOD);
    h.bill([0, .85, .06], g => { if (p.content === 'sun') { g.fillStyle = RED; g.beginPath(); g.arc(0, 10, 18, 0, 7); g.fill() } else heart(g, 26) }) },
  jar(p, o) { const h = H(o); h.cyl([0, .16, 0], .12, .32, GLASS, { alpha: .5, n: 16 }); h.cyl([0, .34, 0], .1, .04, '#c9a15a'); h.cyl([0, .06, 0], .08, .04, '#d9b25a') },
  sun(p, o) { const h = H(o), r = p.r || 26; h.bill([0, 1.9, -.5], (g, s) => { g.globalCompositeOperation = 'lighter'; const gr = g.createRadialGradient(0, 0, 4, 0, 0, r * 3.2); gr.addColorStop(0, 'rgba(255,170,90,.9)'); gr.addColorStop(1, 'rgba(255,120,60,0)'); g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r * 3.2, 0, 7); g.fill(); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#ffd7a0'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill() }) },
  scale(p, o) { const h = H(o), tl = p.tilt == null ? -.1 : p.tilt, w = .6, dy = Math.sin(tl) * w / 2 * -1;
    h.cap([0, 0, 0], [0, 1.5, 0], .03, WOOD2); h.cyl([0, .02, 0], .22, .04, WOOD2); h.cap([-w / 2, 1.5 - dy, 0], [w / 2, 1.5 + dy, 0], .02, WOOD);
    for (const [sx, k] of [[-1, -1], [1, 1]]) { const yy = 1.5 + k * dy; h.cap([sx * w / 2, yy, 0], [sx * w / 2 - .1, yy - .22, 0], .008, DARK); h.cap([sx * w / 2, yy, 0], [sx * w / 2 + .1, yy - .22, 0], .008, DARK); h.cyl([sx * w / 2, yy - .23, 0], .12, .025, WOOD) }
    h.box([-w / 2, 1.5 + dy - .17, 0], [.14, .1, .1], '#6a7488'); h.bill([w / 2, 1.5 - dy - .08, 0], g => heart(g, 14)) },
  laptop(p, o) { const h = H(o); h.box([0, .02, 0], [.36, .025, .25], '#6a7488'); h.box([0, .15, -.12], [.36, .24, .015], '#2a2438', { pitch: -.18 }); h.box([0, .15, -.105], [.32, .2, .005], '#7ad0e0', { pitch: -.18, flat: true }) },
  spotlight(p, o) { const h = H(o); S3.disc([o.at[0], 0, o.at[2]], .85, .55, 'rgba(255,230,190,.16)');
    h.cyl([0, 1.75, 0], .8, 3.5, '#ffe7c0', { rt: .06, alpha: .07, flat: true, noEdge: true, two: true, n: 20 }); },
  door(p, o) { const h = H(o), W2 = .9, ang = -.95;
    h.box([-.5, 1.05, 0], [.1, 2.1, .14], WOOD2); h.box([.5, 1.05, 0], [.1, 2.1, .14], WOOD2); h.box([0, 2.1, 0], [1.1, .1, .14], WOOD2);
    h.box([0, 1.0, -.1], [.9, 2.0, .02], '#1d1628');
    const hx = -.45, cx = hx + Math.cos(ang) * W2 / 2, cz = Math.sin(ang) * W2 / 2 * -1;
    h.box([cx, 1.0, cz], [W2, 2.0, .05], '#a3794f', { yaw: -ang * -1 }); },
  board(p, o) { const h = H(o), w = (p.w || 470) / 188, hh = (p.h || 110) / 188; h.box([0, 1.3, 0], [w, hh, .05], '#2a2438'); h.box([0, 1.3, .03], [w - .06, hh - .06, .01], '#14101c');
    h.cap([-w / 2 + .1, 1.3 - hh / 2, 0], [-w / 2 + .1, 0, 0], .02, WOOD2); h.cap([w / 2 - .1, 1.3 - hh / 2, 0], [w / 2 - .1, 0, 0], .02, WOOD2);
    h.bill([0, 1.3, .06], g => txt(g, p.text || '', 0, 0, 44, '#f2f2f4')) },
  chairs(p, o) { const h = H(o), n = p.n || 4; for (let i = 0; i < n; i++) { const cx = (i - (n - 1) / 2) * .55; h.box([cx, .42, 0], [.4, .04, .4], WOOD); h.box([cx, .72, -.19], [.4, .6, .04], WOOD2); for (const sx of [-.17, .17]) for (const sz of [-.17, .17]) h.box([cx + sx, .2, sz], [.04, .4, .04], WOOD2) } },
  phone(p, o) { const h = H(o); h.box([0, .09, 0], [.08, .16, .012], '#15101e', { pitch: -.25 }); h.box([0, .09, .008], [.07, .14, .004], '#7ad0e0', { pitch: -.25, flat: true }) },
  bulb(p, o) { const h = H(o); h.ball([0, .6, 0], .13, '#ffd27a', { glow: '#ffb84a' }); h.cyl([0, .44, 0], .05, .08, '#8a8398'); h.cap([0, 0, 0], [0, .4, 0], .01, '#8a8398') },
  arrow(p, o) { const h = H(o), L = (p.len || 120) / 188, d = p.dir === 'down' ? -1 : 1, y0 = d > 0 ? 0 : L, y1 = d > 0 ? L : 0;
    h.cap([0, y0, 0], [0, y1 - d * .12, 0], .03, RED); h.cyl([0, y1 - d * .06, 0], .08, .12, RED, { rt: .0, pitch: d > 0 ? 0 : Math.PI, n: 10 }) },
  coin(p, o) { const h = H(o), r = (p.r || 30) / 188 * 1.2; h.cyl([0, r, 0], r, .03, '#e0a93c', { pitch: Math.PI / 2, n: 18 }); h.cyl([0, r, .005], r * .7, .035, '#f2c765', { pitch: Math.PI / 2, n: 18 }) },
  warning(p, o) { const h = H(o); h.flat([[-.3, .06, 0], [.3, .06, 0], [0, .6, 0]], RED, { flat: true }); h.bill([0, .24, .02], g => { g.fillStyle = '#fff'; g.fillRect(-3, -26, 6, 28); g.beginPath(); g.arc(0, 12, 4, 0, 7); g.fill() }) },
  cross(p, o) { const h = H(o), r = (p.r || 34) / 188; h.cap([-r, .1, 0], [r, .1 + r * 2, 0], .03, RED); h.cap([r, .1, 0], [-r, .1 + r * 2, 0], .03, RED) },
  tick(p, o) { const h = H(o), r = (p.r || 34) / 188; h.cap([-r, .1 + r, 0], [-r * .25, .1 + r * .2, 0], .03, '#f2f2f4'); h.cap([-r * .25, .1 + r * .2, 0], [r, .1 + r * 2, 0], .03, '#f2f2f4') },
  trophy(p, o) { const h = H(o); h.cyl([0, .03, 0], .13, .06, '#6d5238'); h.cyl([0, .12, 0], .03, .14, '#e0a93c'); h.cyl([0, .3, 0], .11, .22, '#f2c765', { rt: .2, n: 16 }); h.cap([-.17, .32, 0], [-.12, .2, 0], .012, '#e0a93c'); h.cap([.17, .32, 0], [.12, .2, 0], .012, '#e0a93c') },
  bread(p, o) { const h = H(o); // a loaf: long ellipsoid with scored cuts
    h.ell([0, .075, 0], [.2, .08, .09], BREAD, { yaw: .1 });
    for (const sx of [-.08, 0, .08]) h.box([sx, .13, .0], [.012, .012, .1], '#9a5f2b', { yaw: .6, flat: true }); },
  envelope(p, o) { const h = H(o); h.box([0, .03, 0], [.26, .015, .17], PAPER, { pitch: 0 }); h.flat([[-.13, .04, -.085], [.13, .04, -.085], [0, .04, .005]], '#e0d4b8', { flat: true }) },
  tie(p, o) { const h = H(o); h.flat([[-.04, .5, 0], [.04, .5, 0], [.03, .35, 0], [.07, .1, 0], [0, .02, 0], [-.07, .1, 0], [-.03, .35, 0]], '#6a2735', { flat: true }) },
  bag(p, o) { const h = H(o); h.box([0, .12, 0], [.3, .24, .12], '#4a6b6e'); h.cap([-.07, .24, 0], [-.07, .34, 0], .01, '#2f4648'); h.cap([.07, .24, 0], [.07, .34, 0], .01, '#2f4648'); h.cap([-.07, .34, 0], [.07, .34, 0], .01, '#2f4648') },
  bubbles(p, o) { const h = H(o), items = p.items || []; h.bill([0, .9, .05], g => { const bw = 330; let yy = -(items.length * 78) / 2;
    items.forEach((it, i) => { const age = o.age - (it.delay != null ? it.delay : i * .7); if (age < 0) { yy += 78; return } const a = Math.min(1, age / .25), out = it.side !== 'in'; g.save(); g.globalAlpha *= a; const bx = out ? -bw / 2 + 25 : -bw / 2 - 25;
      g.fillStyle = out ? '#2b2b35' : '#1c1c24'; g.strokeStyle = out ? '#f2f2f4' : 'rgba(242,242,244,.5)'; g.lineWidth = 3; g.beginPath(); g.roundRect(bx, yy, bw, 60, 20); g.fill(); g.stroke(); txt(g, it.text || '', bx + bw / 2, yy + 30, 30, it.red ? RED : '#f2f2f4'); g.restore(); yy += 78 }) }) },
  text(p, o) { const h = H(o); h.bill([0, p.y3 == null ? 1.2 : p.y3, 0], g => txt(g, p.text || '', 0, 0, p.size || 40, p.color === 'red' ? RED : '#f2f2f4')) }
};
window.PR3 = PR3;
})();
