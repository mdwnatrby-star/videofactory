// stickman3d / worlds.js: environments built in 3D (sky, ground, set pieces). Selected by scene or beat `world`.
(() => {
const rg = (seed) => { let s = seed; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296 } };
function windowsFor(cx, cy, cz, w, h, cols, rows, seed, lit) {
  const r = rg(seed), gx = w / (cols + 1), gy = h / (rows + 1);
  for (let i = 1; i <= cols; i++) for (let j = 1; j <= rows; j++) {
    const x = cx - w / 2 + i * gx, y = cy - h / 2 + j * gy, on = r() < lit, ww = gx * .5, wh = gy * .5;
    S3.flat([[x - ww / 2, y - wh / 2, cz + .02], [x + ww / 2, y - wh / 2, cz + .02], [x + ww / 2, y + wh / 2, cz + .02], [x - ww / 2, y + wh / 2, cz + .02]], on ? '#ffd58a' : '#1a1530', { flat: true, noEdge: true, emit: on });
  }
}
const WORLDS = {
  studio: { sky: ['#0d0716', '#24193a'], ground: ['#1b1428', '#2a1f3d'], grid: ['#7d6aa8', .16], fog: [36, 26, 58],
    build() { S3.ball([0, 5, -9], .01, '#fff'); } },
  void: { sky: ['#05040a', '#14101f'], ground: ['#0c0914', '#14101f'], grid: ['#6a5c90', .10], fog: [20, 16, 31], build() { } },
  street: { sky: ['#141b38', '#7a566a'], ground: ['#242130', '#3a3345'], grid: ['#8a7aa0', .05], fog: [96, 72, 100],
    build() {
      const cols = ['#2c2a45', '#3a3050', '#262744', '#35304e', '#2f2b48'], xs = [-6.5, -3.4, -.2, 3.0, 6.2];
      xs.forEach((x, i) => { const w = 3, h = 5 + (i * 3 % 4), z = -6.2 - (i % 2) * .8; S3.box([x, h / 2, z], [w, h, 2], cols[i]); windowsFor(x, h / 2, z + 1, w, h, 3, Math.round(h * .9), 31 + i, .38) });
      S3.box([0, .08, -2.9], [16, .16, 2.3], '#4a4357', { noEdge: true });   // pavement
      S3.box([0, .09, -1.7], [16, .18, .12], '#6a6275', { noEdge: true });   // kerb
      S3.cap([-2.4, 0, -2.7], [-2.4, 3.1, -2.7], .045, '#4b4560'); S3.cap([-2.4, 3.1, -2.7], [-2.1, 3.15, -2.7], .03, '#4b4560'); S3.ball([-2.1, 3.1, -2.7], .12, '#ffd58a', { glow: '#ffb860' });
      S3.disc([-2.1, 0, -2.4], 1.3, .8, 'rgba(255,200,120,.10)');
    } },
  room: { sky: ['#2a2236', '#3d3148'], ground: ['#5e4637', '#6e5444'], grid: ['#2a1c14', .10], fog: [61, 49, 72], step: .5,
    build() {
      S3.box([0, 1.7, -3.1], [14, 3.4, .12], '#4d4060'); S3.box([-3.6, 1.7, -.6], [.12, 3.4, 6], '#463a58');
      S3.box([0, .09, -3.0], [14, .18, .08], '#2a2236');
      S3.box([1.7, 1.9, -3.0], [1.4, 1.2, .06], '#ffd9a0', { flat: true, emit: true, noEdge: true }); S3.box([1.7, 1.9, -2.97], [.04, 1.2, .04], '#3a2d4a'); S3.box([1.7, 1.9, -2.97], [1.4, .04, .04], '#3a2d4a');
      S3.disc([1.0, 0, -1.0], 1.8, 1.0, 'rgba(255,217,160,.10)');
    } },
  cliff: { sky: ['#2a3158', '#e09a6a'], ground: ['#3a3a30', '#4b4a3c'], grid: ['#6a6a50', .04], fog: [224, 154, 106],
    build() {  // rock wall, rope ladder, a hand winch with a rope and a heavy stone: the ink-sketch "worker at the cliff" set
      const r = rg(11), WOOD = '#8a6a4a', WOOD2 = '#6d5238', ROPE = '#b99b6a', ROCK = '#8d887a';
      S3.box([0, 2.6, -6.2], [18, 5.2, 2.2], '#a39c8c', { noEdge: true }); S3.box([-1.5, 5.4, -6.2], [9, 1, 2.0], '#a39c8c', { noEdge: true });
      for (let i = 0; i < 34; i++) { const x = -8.5 + (i % 12) * 1.45 + r() * .6, y = .45 + Math.floor(i / 12) * 1.5 + r() * .9; S3.rock([x, y, -5.06], .8 + r() * .9, .4 + r() * .4, 3 + i) }
      for (let i = 0; i < 5; i++) { const x = -7 + i * 3.4 + r(), z = -3.6 - r() * 1.2, hh = .35 + r() * .3; S3.rock([x, hh / 2, z], .6 + r() * .6, hh, 40 + i) }
      const lx = 2.6, lz = -4.95; for (const sx of [-.24, .24]) S3.cap([lx + sx, 5.0, lz], [lx + sx, .05, lz], .014, ROPE);
      for (let y = .3; y < 4.9; y += .34) S3.cap([lx - .24, y, lz], [lx + .24, y, lz], .016, ROPE);
      const wx = -2.1, wz = -2.9;  // winch
      for (const sx of [-.55, .55]) { S3.cap([wx + sx, 0, wz], [wx + sx, 1.25, wz], .045, WOOD2); S3.cap([wx + sx, 0, wz - .25], [wx + sx, 1.1, wz], .03, WOOD2) }
      S3.prism([wx, 1.15, wz], .17, 1.1, WOOD, { pitch: Math.PI / 2, yaw: Math.PI / 2, n: 12 });
      S3.cap([wx + .6, 1.15, wz], [wx + .66, .8, wz + .08], .025, WOOD2); S3.cap([wx + .66, .8, wz + .08], [wx + .92, .8, wz + .08], .035, WOOD);
      S3.cap([wx - .05, 1.15, wz + .13], [wx - .05, .42, wz + .13], .012, ROPE); S3.rock([wx - .05, .26, wz + .13], .5, .4, 90);
      S3.ball([2.2, 1.9, -18], 1.1, '#ffd7a0', { glow: '#ff9a5a' });
    } },
  field: { sky: ['#2a3158', '#e09a6a'], ground: ['#26372b', '#3b4a35'], grid: ['#5a7a58', .04], fog: [224, 154, 106],
    build() {
      const r = rg(7); for (let i = 0; i < 9; i++) { const x = -9 + i * 2.3 + r(), z = -8 - r() * 5; S3.prism([x, .9, z], .11, 1.8, '#4b3a30', { n: 6 }); S3.prism([x, 2.5, z], 1.0, 2.6, '#25402f', { rt: .05, n: 8 }) }
      S3.ellipsoid([-4, -.6, -14], [8, 2.6, 3], '#1f2c3d', { noEdge: true, soft: true }); S3.ellipsoid([5, -.8, -16], [10, 3, 3], '#26364a', { noEdge: true, soft: true });
      S3.ball([2.2, 1.9, -18], 1.1, '#ffd7a0', { glow: '#ff9a5a' });
    } }
};
window.WORLDS3 = WORLDS;
})();
