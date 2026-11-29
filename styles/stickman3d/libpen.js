// stickman3d / libpen.js: "pen" look face, beard and hair. Pencil-thin lines, small natural eyes, wrinkles, strands.
// Used when story.look = "pen". Called from rig.js (head layer). All shapes follow the head frame, so they turn with the head.
S3.penFace = function (c) {
  const { g, R, r, head, fH, uH, sideH, surf, vis, P, F, mo, open, blink, gx, gy } = c, INK = S3.INK;
  const pt = (u, v, f) => S3.proj(S3.add(head, S3.add(S3.add(S3.mul(sideH, r * u), S3.mul(uH, r * v)), S3.mul(fH, r * (f == null ? 0 : f)))));
  const old = !!F.wrinkles, girl = F.hair === 'wavy' || !!F.lashes, EK = girl ? 1.6 : 1.3;
  const LW = Math.max(1, R * .02), sm = (ps, close) => { if (ps.length < 3) return; g.moveTo((ps[0][0] + ps[1][0]) / 2, (ps[0][1] + ps[1][1]) / 2); for (let i = 1; i < ps.length - 1; i++) g.quadraticCurveTo(ps[i][0], ps[i][1], (ps[i][0] + ps[i + 1][0]) / 2, (ps[i][1] + ps[i + 1][1]) / 2); if (close) { g.quadraticCurveTo(ps[ps.length - 1][0], ps[ps.length - 1][1], (ps[ps.length - 1][0] + ps[0][0]) / 2, (ps[ps.length - 1][1] + ps[0][1]) / 2); g.quadraticCurveTo(ps[0][0], ps[0][1], (ps[0][0] + ps[1][0]) / 2, (ps[0][1] + ps[1][1]) / 2) } };
  const wob = (k) => 1 + S3.wobAmp * .25 * (S3.hash(k + S3.boil * 1.3) - .5);
  g.lineCap = g.lineJoin = 'round';
  // ---------- hair (girl): centre-part crown, wavy side masses with strands ----------
  if (F.hair === 'wavy') {
    const HC = F.hairColor || '#1c1715', ph = [0, 1.7];
    [1, -1].forEach((sd, si) => {
      const outer = [], inner = [], n = 26;
      for (let i = 0; i <= n; i++) { const t = i / n, v = .8 - t * 3.3, wv = Math.sin(t * 8 + ph[si]) * .3 * (.3 + t), spread = 1.08 + Math.min(1, t * 2.2) * .5 + wv; outer.push(pt(sd * spread, v, .12 + .3 * Math.min(1, t * 3))); const fw = v > -.95 ? Math.sqrt(Math.max(.02, 1 - v * v)) * .96 : .5 - Math.min(.1, (-v - .95) * .08); inner.push(pt(sd * (fw + wv * .3), v, .08 + .3 * Math.min(1, t * 3))) }
      if (outer.some(q => !q) || inner.some(q => !q)) return;
      const shape = outer.concat(inner.slice().reverse());
      g.beginPath(); sm(shape, true); g.fillStyle = HC; g.fill(); g.strokeStyle = INK; g.lineWidth = LW * 1.1; g.stroke();
      g.lineWidth = Math.max(.8, R * .012);
      for (let k = 1; k < 13; k++) { const q = k / 13, str = []; for (let i = 0; i <= n; i += 1) { const a = outer[i], b = inner[i]; if (i < 2 && k % 2) continue; str.push([b[0] + (a[0] - b[0]) * q + Math.sin(i * .6 + k * 1.7) * R * .025, b[1] + (a[1] - b[1]) * q]) } if (str.length < 4) continue; g.strokeStyle = k % 3 ? 'rgba(120,104,94,.55)' : 'rgba(10,8,7,.8)'; g.beginPath(); sm(str, false); g.stroke() }
      g.strokeStyle = INK; for (let k = 0; k < 5; k++) { const i = 6 + k * 4, a = outer[i], b = outer[i + 1]; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(a[0] + sd * R * .12, (a[1] + b[1]) / 2, b[0] + sd * R * .05, b[1] + R * .1); g.stroke() }
    });
    const up = [[-.96, .22], [-.95, .55], [-.7, .84], [-.3, .98], [0, 1.0], [.3, .98], [.7, .84], [.95, .55], [.96, .22]];
    const lp = [[-.93, .2], [-.78, .44], [-.5, .6], [-.22, .66], [0, .66], [.22, .66], [.5, .6], [.78, .44], [.93, .2]];
    const pp = []; for (const q of up.concat(lp.slice().reverse())) pp.push(S3.proj(surf(q[0], q[1], .03)));
    if (pp.every(q => q)) { g.beginPath(); pp.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = HC; g.fill(); g.strokeStyle = INK; g.lineWidth = LW; g.stroke();
      g.strokeStyle = 'rgba(120,104,94,.6)'; g.lineWidth = Math.max(.8, R * .012); const part = P(0, .66);
      if (part) for (let k = -5; k <= 5; k++) { const e = P(k * .17, .9 - Math.abs(k) * .03); if (!e) continue; g.beginPath(); g.moveTo(part[0], part[1]); g.quadraticCurveTo((part[0] + e[0]) / 2 + k * R * .03, (part[1] + e[1]) / 2, e[0], e[1]); g.stroke() }
    }
  }
  // ---------- long flowing beard (old man) ----------
  if (F.beard === 'long') {
    const BC = F.beardColor || '#f1ede4', left = [], right = [], n = 22;
    for (let i = 0; i <= n; i++) { const t = i / n, v = -.05 - t * 2.55, wd = (.92 - .5 * Math.pow(t, .7)) * (1 + .05 * Math.sin(t * 9)), f = .25 + .45 * Math.min(1, t * 2), w2 = Math.max(.02, wd * (t > .7 ? 1 - (t - .7) / .3 * .95 : 1)); left.push(pt(-w2, v, f)); right.push(pt(w2, v, f)) }
    const topR = [[.9, .12], [.74, -.08], [.52, -.2], [.3, -.24], [.12, -.2], [0, -.22]].map(q => pt(q[0], q[1], .12 + .3 * (1 - q[0])));
    const topL = [[-.9, .12], [-.74, -.08], [-.52, -.2], [-.3, -.24], [-.12, -.2]].map(q => pt(q[0], q[1], .12 + .3 * (1 + q[0])));
    const all = [topL[0], ...left, ...right.slice().reverse(), ...topR, ...topL.slice(1).reverse()].filter(q => q);
    if (all.length > 10) {
      g.beginPath(); sm(all, true); g.fillStyle = BC; g.fill(); g.strokeStyle = INK; g.lineWidth = LW * 1.15; g.stroke();
      g.save(); g.clip();
      g.strokeStyle = 'rgba(70,62,52,.5)'; g.lineWidth = Math.max(.8, R * .011);
      for (let k = 0; k < 15; k++) { const q = (k + .5) / 15, st = [], u0 = -.82 + q * 1.64; for (let i = 0; i <= 12; i++) { const t = i / 12, v = -.12 - t * 2.35, uu = u0 * (1 - t * (.35 + .6 * Math.abs(u0) * .3)) * (t > .75 ? 1 - (t - .75) * 3 : 1) + Math.sin(t * 6 + k * 1.3) * .07 * (.3 + t); const p = pt(uu, v, .3 + .4 * Math.min(1, t * 2)); if (p) st.push(p) } if (st.length > 4) { g.beginPath(); sm(st, false); g.stroke() } }
      g.fillStyle = 'rgba(120,112,100,.18)'; for (const sd of [-1, 1]) { const a = pt(sd * .9, -.1, .3), b = pt(sd * .45, -1.2, .6), c2 = pt(sd * .78, -.8, .5); if (a && b && c2) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(c2[0], c2[1]); g.lineTo(b[0], b[1]); g.lineTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); g.fill() } }
      g.restore();
    }
    const m1 = [[-.34, -.26], [-.16, -.3], [0, -.26], [.16, -.3], [.34, -.26]].map(q => pt(q[0], q[1], .5));
    g.strokeStyle = 'rgba(70,62,52,.7)'; g.lineWidth = LW; if (m1.every(q => q)) { g.beginPath(); sm(m1, false); g.stroke() }
  }
  // ---------- side tufts of white hair under a cap ----------
  if (F.sideHair) { g.strokeStyle = 'rgba(70,62,52,.6)'; g.lineWidth = Math.max(.8, R * .012); g.fillStyle = F.sideHair; for (const sd of [-1, 1]) { const a = pt(sd * .97, .22, .1), b = pt(sd * 1.1, -.3, .05); if (!a || !b) continue; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(a[0] + sd * R * .2, (a[1] + b[1]) / 2, b[0], b[1]); g.quadraticCurveTo(a[0] + sd * R * .02, (a[1] + b[1]) / 2, a[0], a[1]); g.fill(); g.stroke() } }
  // ---------- skin shading: soft hatch on shadow side, blush ----------
  g.strokeStyle = 'rgba(60,40,28,.22)'; g.lineWidth = Math.max(.7, R * .01);
  for (let k = 0; k < 6; k++) { const a = P(-.78 + k * .02, .2 - k * .09), b = P(-.55 + k * .02, .05 - k * .09); if (a && b) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke() } }
  if (girl) { g.strokeStyle = 'rgba(190,80,70,.28)'; for (const sd of [-1, 1]) for (let k = 0; k < 5; k++) { const a = P(sd * (.42 + k * .04), -.12 - k * .025), b = P(sd * (.62 + k * .04), -.02 - k * .025); if (a && b) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke() } } }
  // ---------- eyes ----------
  const lid = { laugh: 0, happy: .1, cry: .35, neutral: .22, tired: .6, sad: .38, angry: .35, worried: .15, shy: .3, relieved: .4, surprised: -.2 }[mo] ?? .22, slant = { cry: .7, sad: .65, worried: .5, tired: .3, angry: -.5, shy: .25 }[mo] || 0;
  const iris = F.iris || (girl ? '#3a2a20' : '#4a3a2c'), ex = R * .14 * EK, eh = R * .09 * EK;
  for (const [u0, sg] of [[.36, 1], [-.36, -1]]) {
    const cc = P(u0 + gx * .12, .1 + gy * .15), c0 = P(0, .1); if (!cc || !c0) continue; const cx = cc[0], cy = cc[1];
    const outer = cx > c0[0] ? 1 : -1, ox = cx + outer * ex, ix = cx - outer * ex, oy = cy + slant * ex * .55, iy = cy;
    g.strokeStyle = INK; g.lineWidth = Math.max(1.1, R * .022) * wob(sg);
    if (mo === 'laugh' || mo === 'happy' || blink < .5) {
      const k = mo === 'laugh' ? 2.2 : mo === 'happy' ? 1.2 : -.3; g.beginPath(); g.moveTo(ix, cy + eh * .3); g.quadraticCurveTo(cx, cy - eh * k, ox, cy + eh * .3); g.stroke();
    } else {
      const hh = Math.max(eh * .25, eh * (1 - lid) * (mo === 'surprised' ? 1.5 : 1)), top = cy - hh * 2.0, bot = cy + hh * 1.5;
      g.beginPath(); g.moveTo(ix, iy); g.quadraticCurveTo(cx, top, ox, oy); g.quadraticCurveTo(cx, bot, ix, iy); g.closePath(); g.fillStyle = '#f7f0df'; g.fill();
      g.save(); g.clip(); const ir = Math.min(R * .065 * EK, hh * 1.6), gxs = cx + gx * R * .35 * outer * 0 + gx * R * .3, gys = cy - gy * R * .6 + (mo === 'tired' ? hh * .4 : 0);
      g.fillStyle = iris; g.beginPath(); g.arc(gxs, gys, ir, 0, 7); g.fill(); g.fillStyle = '#17110d'; g.beginPath(); g.arc(gxs, gys, ir * .52, 0, 7); g.fill(); g.fillStyle = '#fff8ea'; g.beginPath(); g.arc(gxs - ir * .35, gys - ir * .35, ir * .24, 0, 7); g.fill();
      if (lid > .3) { g.fillStyle = 'rgba(120,80,60,.25)'; g.fillRect(cx - ex * 1.2, top - 2, ex * 2.4, (cy - top) * (lid + .1)) }
      g.restore();
      g.lineWidth = Math.max(1.2, R * (girl ? .03 : .022)) * wob(sg + 3); g.beginPath(); g.moveTo(ix, iy); g.quadraticCurveTo(cx, top, ox, oy); g.stroke();
      g.lineWidth = Math.max(.8, R * .012); g.globalAlpha = .55; g.beginPath(); g.moveTo(ix, iy); g.quadraticCurveTo(cx, bot, ox, oy); g.stroke(); g.globalAlpha = 1;
      if (girl) { g.lineWidth = Math.max(1, R * .018); for (let k = 0; k < 2; k++) { g.beginPath(); g.moveTo(ox - outer * ex * (.1 + k * .2), cy - hh * (1.5 - k * .2)); g.lineTo(ox + outer * ex * (.25 - k * .05), cy - hh * (1.9 - k * .3) - R * .025); g.stroke() } }
    }
    if (old || mo === 'tired' || mo === 'cry') { g.strokeStyle = 'rgba(60,40,28,' + (old ? (mo === 'tired' || mo === 'sad' ? .6 : .42) : .3) + ')'; g.lineWidth = Math.max(.8, R * .012); g.beginPath(); g.moveTo(ix + outer * ex * .1, cy + eh * 2.1); g.quadraticCurveTo(cx, cy + eh * 3.1, ox, cy + eh * 2.1); g.stroke(); if (old) { g.beginPath(); g.moveTo(ix + outer * ex * .3, cy + eh * 3.3); g.quadraticCurveTo(cx, cy + eh * 4.2, ox, cy + eh * 3.4); g.stroke(); for (let k = -1; k <= 1; k++) { g.beginPath(); g.moveTo(ox + outer * ex * .3, cy + k * eh * .9 - eh * .2); g.lineTo(ox + outer * ex * (1.0 + (mo === 'laugh' ? .7 : 0)), cy + k * eh * 1.6); g.stroke() } } }
    const br = P(u0, .1 + .19 + (mo === 'surprised' ? .06 : 0) + (mo === 'tired' ? -.03 : 0)); if (!br) continue;
    const inner = { sad: .17, cry: .2, worried: .16, angry: -.12, tired: .06, shy: .08 }[mo] * 1 || 0, bw = ex * 1.15, bx0 = br[0] - outer * bw, bx1 = br[0] + outer * bw;
    g.strokeStyle = F.browColor || (girl ? '#1f1814' : '#8e887d'); g.lineWidth = Math.max(1.3, R * (girl ? .028 : .05));
    const reps = old ? 3 : 1; for (let k = 0; k < reps; k++) { const dy = old ? (k - 1) * R * .018 : 0, dx = k * R * .01; g.beginPath(); g.moveTo(bx0 + dx, br[1] - inner * R + dy); g.quadraticCurveTo(br[0], br[1] - R * (.05 + (girl ? .02 : 0)) - inner * R * .4 + dy, bx1, br[1] + R * .01 + dy + (mo === 'sad' || mo === 'cry' ? R * .03 : 0)); g.stroke() }
    if (old) { g.strokeStyle = 'rgba(60,40,28,.4)'; g.lineWidth = Math.max(.8, R * .012); g.beginPath(); g.moveTo(br[0] - outer * ex * .2, br[1] - R * .08); g.lineTo(br[0] + outer * ex * .1, br[1] - R * .1); g.stroke() }
    if (mo === 'cry') { g.strokeStyle = '#8fc6e6'; g.lineWidth = Math.max(1.5, R * .03); g.beginPath(); g.moveTo(cx + outer * ex * .1, cy + eh * 2); g.lineTo(cx + outer * ex * .2, cy + eh * 7); g.stroke(); g.fillStyle = '#bfe3f5'; g.beginPath(); g.arc(cx + outer * ex * .2, cy + eh * 7.4, R * .035, 0, 7); g.fill() }
  }
  if (F.glasses) { g.strokeStyle = INK; g.lineWidth = Math.max(1.4, R * .03); for (const sd of [.36, -.36]) { const cc = P(sd, .1); if (!cc) continue; g.beginPath(); g.arc(cc[0], cc[1], R * .2, 0, 7); g.stroke() } const a = P(.16, .1), b = P(-.16, .1); if (a && b) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke() } }
  // ---------- nose ----------
  g.strokeStyle = 'rgba(60,40,28,.75)'; g.lineWidth = Math.max(1, R * .016);
  const n0 = P(.04, .06), n1 = P(.1, -.14), n2 = P(.0, -.2), n3 = P(.2, -.17), n4 = P(-.16, -.17);
  if (n0 && n1 && n2 && n3 && n4) {
    if (old) { g.beginPath(); g.moveTo(n0[0], n0[1]); g.quadraticCurveTo(n1[0] + R * .02, (n0[1] + n1[1]) / 2, n1[0] * .8 + n2[0] * .2, n1[1] + R * .02); g.stroke(); g.beginPath(); g.moveTo(n4[0] * .5 + n2[0] * .5, n4[1] + R * .02); g.quadraticCurveTo(n2[0], n2[1] + R * .03, n3[0] * .5 + n2[0] * .5, n3[1] + R * .02); g.stroke() }
    else { g.beginPath(); g.moveTo(n4[0] * .55 + n2[0] * .45, n4[1] + R * .01); g.quadraticCurveTo(n2[0], n2[1] + R * .035, n3[0] * .55 + n2[0] * .45, n3[1] + R * .01); g.stroke() }
  }
  if (old) { g.strokeStyle = 'rgba(60,40,28,.4)'; for (const sd of [-1, 1]) { const a = P(sd * .24, -.14), b = P(sd * .42, -.34); if (a && b) { g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo((a[0] + b[0]) / 2 + sd * R * .03, (a[1] + b[1]) / 2, b[0], b[1]); g.stroke() } } }
  // ---------- mouth ----------
  const my = F.beard === 'long' ? -.5 : -.4, mw = R * (girl ? .15 : .17) * (mo === 'laugh' ? 1.5 : 1), mc = P(0, my);
  if (mc) {
    const mx = mc[0], mY = mc[1];
    if (mo === 'laugh' || open > .02 || mo === 'surprised') {
      const oh = mo === 'laugh' ? R * (.1 + open * .8) : Math.max(R * .025, R * (.02 + open * 1.1)) * (mo === 'surprised' ? 1.8 : 1), ow = mo === 'surprised' ? mw * .5 : mw * (.7 + Math.min(.4, open * 3));
      g.beginPath(); g.moveTo(mx - ow, mY - oh * .1); g.quadraticCurveTo(mx, mY - oh * (mo === 'laugh' ? .35 : .5), mx + ow, mY - oh * .1); g.quadraticCurveTo(mx, mY + oh * (mo === 'laugh' ? 1.5 : 1.3), mx - ow, mY - oh * .1); g.closePath(); g.fillStyle = '#3d1c1a'; g.fill();
      g.save(); g.clip(); if (mo === 'laugh') { g.fillStyle = '#fbf6ea'; g.fillRect(mx - ow, mY - oh * .4, ow * 2, oh * .42) } g.fillStyle = '#b8574f'; g.beginPath(); g.ellipse(mx, mY + oh * .75, ow * .55, oh * .38, 0, 0, 7); g.fill(); g.restore();
      g.strokeStyle = INK; g.lineWidth = Math.max(1.1, R * .02); g.stroke();
    } else {
      const k = { happy: -.08, relieved: -.05, sad: .07, cry: .09, worried: .03, tired: .02, shy: .02 }[mo] || 0; g.strokeStyle = INK; g.lineWidth = Math.max(1.2, R * .025) * wob(9);
      g.beginPath(); g.moveTo(mx - mw, mY + (mo === 'relieved' ? R * .01 : 0)); g.quadraticCurveTo(mx, mY + k * R * 3.6, mx + mw, mY - (mo === 'relieved' ? R * .02 : 0)); g.stroke();
      if (girl) { g.lineWidth = Math.max(.8, R * .014); g.beginPath(); g.moveTo(mx - mw * .5, mY + R * .035); g.quadraticCurveTo(mx, mY + R * .06 + k * R, mx + mw * .5, mY + R * .035); g.stroke() }
    }
  }
};
