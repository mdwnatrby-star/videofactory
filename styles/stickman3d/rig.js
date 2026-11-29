// stickman3d / rig.js: the 3D stickman. Joints, capsule limbs, sphere head, face (eyes, brows, mouth, blink), pose library.
// A pose is [lean, tilt, armNear1, armNear2, armFar1, armFar2, legNear1, legNear2, legFar1, legFar2, spreadNear, spreadFar]
// angles in degrees measured from "hanging straight down", + = forward. The last two spread the arms sideways (depth).
(() => {
const rad = d => d * Math.PI / 180;
const P = (a, sn = 6, sf = 6) => a.concat([sn, sf]);
const POSES = {
  stand: P([0, 0, 6, 4, -6, 3, 3, 0, -3, 0]),
  walk: P([3, 0, 10, 8, -10, 8, 3, 0, -3, 0]),
  sit: P([4, 0, 62, 38, 58, 40, 90, -90, 90, -90]),
  wave: P([0, 0, 150, -14, -6, 3, 3, 0, -3, 0], 22),
  point: P([2, 0, 88, 2, -6, 3, 3, 0, -3, 0], 4),
  hold: P([0, 0, 78, 14, 72, 14, 3, 0, -3, 0], -14, -14),
  offer: P([2, 2, 84, 6, 80, 6, 3, 0, -3, 0], -6, -6),
  slump: P([12, 16, -4, 2, -8, 2, 4, 0, -2, 0]),
  kneel: P([4, 0, 40, 30, 36, 30, 88, -90, 8, -80]),
  hands_up: P([0, 0, 160, -8, 150, -8, 3, 0, -3, 0], 24, 24),
  hug: P([8, 6, 55, 70, 50, 70, 3, 0, -3, 0], -26, -26),
  reach: P([4, 0, 100, 5, -8, 3, 8, 0, -8, 0], 6),
  shrug: P([0, 6, 28, 70, 24, 70, 3, 0, -3, 0], 30, 30),
  hold_hand: P([2, 0, 24, 6, -6, 3, 3, 0, -3, 0]),
  hand_up: P([0, 0, 150, -6, -4, 3, 3, 0, -3, 0], 14),
  think: P([2, 8, 55, 125, -6, 3, 3, 0, -3, 0], -20),
  facepalm: P([8, 14, 60, 120, -6, 3, 3, 0, -3, 0], -22),
  cross_arms: P([0, 0, 38, 105, 34, 105, 3, 0, -3, 0], -30, -30),
  run: P([14, 0, 55, -70, -55, -70, 38, -50, -34, 10]),
  cheer: P([-2, -6, 165, -10, 150, -10, 3, 0, -3, 0], 26, 26),
  withdraw: P([11, -12, 2, 18, -8, 8, 5, 0, -4, 0], -8, -8),
  hesitate: P([-2, 9, 38, 24, -12, 8, 3, 0, -3, 0], -10),
  protect: P([7, -5, 72, 28, 66, 24, 4, 0, -3, 0], -24, -24),
  open_hands: P([0, 0, 102, 38, 98, 35, 3, 0, -3, 0], 18, 18),
  lean_in: P([-9, 8, 22, 12, -8, 6, 3, 0, -3, 0]),
  listen: P([1, 11, 8, 18, -8, 8, 3, 0, -3, 0]),
  turn_away: P([5, 0, 4, 6, -4, 6, 3, 0, -3, 0], 4, 4),
  reach_back: P([3, -8, 112, 12, -35, 22, 3, 0, -3, 0]),
  fall: P([84, -12, 84, 6, 92, 4, -84, 0, -90, 4], 16, 16)
};
// hand shapes per pose: [near hand, far hand]; anything else uses a relaxed hand
const HANDS = { point: ['point', 'relax'], hands_up: ['fist', 'fist'], cheer: ['open', 'open'], open_hands: ['open', 'open'], wave: ['open', 'relax'], hand_up: ['open', 'relax'], cross_arms: ['fist', 'fist'], facepalm: ['open', 'relax'], protect: ['open', 'open'], reach: ['open', 'relax'], offer: ['open', 'open'], shrug: ['open', 'open'], reach_back: ['open', 'relax'], think: ['fist', 'relax'], hold_hand: ['open', 'relax'], fall: ['open', 'open'], run: ['fist', 'fist'] };
const YAW = { turn_away: -.6, fall: .35, run: .15, walk: .18, listen: .5, lean_in: .5 };
const MOUTH = { laugh: 1, cry: -1, surprised: 6, neutral: 0, sad: -1, happy: 1, worried: -2, angry: -3, relieved: 2, shy: -4, tired: -5 };
const SKIN = '#e9e7f0', DIM = '#bfbccb', RED = '#e8303c';
function fk(p, h, child, hk) {
  const L = { t: .30 * h, u: .15 * h, f: .14 * h, th: .225 * h, sh: .225 * h, hr: (child ? .115 : .1) * h * (S3.ink ? 1.25 : 1) * (hk || 1) };
  const seg = (o, a, len) => [o[0] + Math.sin(rad(a)) * len, o[1] + Math.cos(rad(a)) * len]; // [forward, down]
  const [lean, tilt, aN1, aN2, aF1, aF2, lN1, lN2, lF1, lF2] = p;
  const hip = [0, 0], sh = [Math.sin(rad(lean)) * L.t, -Math.cos(rad(lean)) * L.t];
  const nk = L.hr * 1.2 + .02 * h, th = lean + tilt;
  const hd = [sh[0] + Math.sin(rad(th)) * nk, sh[1] - Math.cos(rad(th)) * nk];
  const elN = seg(sh, aN1, L.u), haN = seg(elN, aN1 + aN2, L.f), elF = seg(sh, aF1, L.u), haF = seg(elF, aF1 + aF2, L.f);
  const kN = seg(hip, lN1, L.th), ftN = seg(kN, lN1 + lN2, L.sh), kF = seg(hip, lF1, L.th), ftF = seg(kF, lF1 + lF2, L.sh);
  const ext = Math.max(ftN[1], ftF[1], kN[1] * .98, kF[1] * .98, 0);
  return { hip, sh, hd, elN, haN, elF, haF, kN, ftN, kF, ftF, ext, L, th: rad(th) };
}
// draw one figure. a = {x,z,h,child,dir,curPose,mood,gaze,alpha,lift,poseName,color,accent,yaw}
function drawFigure(a, t, speaking, env, ph0) {
  const pose = a.curPose.slice(), h = a.h;
  pose[0] += Math.sin(t * 2.1 + ph0) * .9; pose[1] += Math.sin(t * 1.3 + ph0) * .8 + (speaking ? env * 3 : 0);
  pose[2] += Math.sin(t * 1.7 + ph0) * 1.6 + (speaking ? env * 9 : 0); pose[4] += Math.sin(t * 1.5 + ph0 + 1) * 1.4;
  const j = fk(pose, h, a.child, a.headK), d = a.dir, yaw = (a.yawAbs != null ? a.yawAbs : .5 + (a.yawOff || 0)) + Math.sin(t * .6 + ph0) * .04;
  const fwd = [d * Math.cos(yaw), 0, Math.sin(yaw)], side = [-d * Math.sin(yaw), 0, Math.cos(yaw)], Y = [0, 1, 0];
  const base = [a.x, (a.lift || 0) + j.ext + .03 * h, a.z];
  const at = (q, s) => S3.add(S3.add(base, S3.mul(fwd, q[0])), S3.add(S3.mul(Y, -q[1]), S3.mul(side, s || 0)));
  const sw = .115 * h, hw = .05 * h, sprN = Math.sin(rad(pose[10])), sprF = Math.sin(rad(pose[11]));
  const armSide = (spr, k, sgn) => sgn * (sw + spr * k * h);
  const ink = S3.ink, col = a.color || SKIN, dim = a.dimColor || (ink ? col : DIM), rl = (ink ? .021 : .017) * h, rt = (ink ? .036 : .026) * h;  // slim stick build: thin limbs and spine, no fleshy torso
  const hipN = at(j.hip, hw), hipF = at(j.hip, -hw), shN = at(j.sh, sw), shF = at(j.sh, -sw);
  const elN = at(j.elN, armSide(sprN, .15, 1)), haN = at(j.haN, armSide(sprN, .29, 1)), elF = at(j.elF, armSide(sprF, .15, -1)), haF = at(j.haF, armSide(sprF, .29, -1));
  const kN = at(j.kN, hw * 1.1), ftN = at(j.ftN, hw * 1.2), kF = at(j.kF, -hw * 1.1), ftF = at(j.ftF, -hw * 1.2);
  const head = at(j.hd, 0), r = j.L.hr, hip = at(j.hip, 0), sh = at(j.sh, 0);
  const a0 = S3.alpha; S3.alpha = a0 * a.alpha;
  // contact shadow
  S3.disc([a.x, 0, a.z], h * .24, h * .12, 'rgba(0,0,0,' + (.34 * a.alpha).toFixed(3) + ')');
  // torso, hips, shoulders
  if (ink) {
    const toeF = S3.add(ftF, S3.mul(fwd, .06 * h)), toeN = S3.add(ftN, S3.mul(fwd, .07 * h)), HS = HANDS[a.poseName] || ['relax', 'relax'];
    const top = a.top || ['#6f8a96', '#b0644d', '#6d8a5a', '#8a7aa0'][(ph0 | 0) % 4], legc = a.outfit === 'dress' || a.outfit === 'gown' || a.outfit === 'abaya' ? col : (a.legs || '#5a4a40'), shoe = (a.feat && a.feat.shoe) || '#3a2f28', su0 = a.outfit === 'suit', robe = a.outfit === 'robe' || a.outfit === 'dress', RK = { robe: 1.05, coat: .8, dress: .95 }[a.outfit] || 1, RW = { robe: 2.1, coat: 1.9, dress: 2.4 }[a.outfit] || 2;
    S3.chain([hipF, kF, ftF], rl * 1.8, legc, true, .8); S3.chain([ftF, toeF], rl * (a.feat && a.feat.shoe ? 1.5 : 1.15), shoe, true, .8);
    S3.chain([elF, haF], rl, dim, false, .85); if (a.outfit === 'abaya') S3.chain([elF, S3.add(elF, S3.mul(S3.sub(haF, elF), .74))], rl * 1.3, top, true, .8); S3.chain([shF, elF], rl * (a.feat && a.feat.puff ? 1.9 : 1.45), top, true, .8); if (a.feat && a.feat.puff) S3.ball(elF, rl * 1.5, top, { noEdge: true }); S3.hand(elF, haF, .034 * h, dim, true, HS[1]);
    if (a.outfit === 'gown') { }
    else S3.chain([hip, sh], rt * 1.75 * (a.build || 1) * (a.outfit === 'abaya' ? .95 : a.outfit === 'coat' || su0 ? .01 : 1), top, true); S3.chain([sh, head], rl * 1.1, col);
    if (robe) { const kk = S3.mul(S3.add(kN, kF), .5), end = S3.add(S3.add(hip, S3.mul(S3.sub(kk, hip), RK)), [0, -.04 * h, 0]); S3.chain([hip, end], rt * RW * (RK < 1 ? 1.45 : 1), top, true, .95) }
    S3.chain([hipN, kN, ftN], rl * 1.8, legc, true); S3.chain([ftN, toeN], rl * (a.feat && a.feat.shoe ? 1.5 : 1.15), shoe, true);
    if (a.outfit === 'gown' || a.outfit === 'abaya' || a.outfit === 'coat' || a.outfit === 'suit') { const su = a.outfit === 'suit', co = a.outfit === 'coat' || su, ank = su ? S3.add(hip, S3.mul(S3.sub(S3.mul(S3.add(kN, kF), .5), hip), .2)) : co ? (m => { const fe = S3.mul(S3.add(ftN, ftF), .5), Lc = (a.feat && a.feat.coatLen) || 0, mm = Lc ? S3.add(hip, S3.mul(S3.sub(fe, hip), Lc)) : m; return [mm[0], Math.min(mm[1], hip[1] - (Lc ? .2 : .12) * h), mm[2]] })(S3.mul(S3.add(kN, kF), .5)) : (m => (a.feat && a.feat.hem && a.feat.hem < 1) ? S3.add(hip, S3.mul(S3.sub(m, hip), a.feat.hem)) : m)(S3.mul(S3.add(ftN, ftF), .5)), gw = a.outfit === 'gown', ab = a.outfit === 'abaya', LP = (p, q, t) => S3.add(p, S3.mul(S3.sub(q, p), t));
      const prof = co ? [[1, 1.9, 'sh'], [.9, 2.7, 'sh'], [.6, 2.5, 'sh'], [.3, 2.15, 'sh'], [0, 2.3, 'sh'], [.12, 2.55, 'sk'], [.5, 2.8, 'sk'], [1, 3.0, 'sk']] : ab ? [[1, 1.7, 'sh'], [.7, 2.0, 'sh'], [0, 2.4, 'sh'], [.3, 2.8, 'sk'], [.65, 3.6, 'sk'], [.95, 4.6, 'sk']] : [[1, 1.9, 'sh'], [.82, 2.1, 'sh'], [.66, 2.25, 'sh'], [.5, 1.75, 'sh'], [.38, 1.4, 'sh'], [.2, 2.0, 'sh'], [0, 3.0, 'sh'], [.14, 3.5, 'sk'], [.4, 3.9, 'sk'], [.68, 4.5, 'sk'], [.95, 5.1, 'sk']];
      const L = [], R = [], zz = co ? S3.depth(hip) + .05 : Math.min(S3.depth(ftN), S3.depth(ftF), S3.depth(hip)) - .02;
      for (const [t, w, kind] of prof) { const c = kind === 'sh' ? LP(hip, sh, t) : LP(hip, ank, t), wr = rt * w * (a.build || 1) * (ab ? 1.15 : 1); const bw = wr * (.8 + .2 * Math.abs(Math.sin(yaw))); L.push(S3.add(c, S3.mul(S3.cam.right, -bw))); R.push(S3.add(c, S3.mul(S3.cam.right, bw))) }
      const cols = S3.inkFill(top, .85, true), sashT = [LP(hip, sh, .45), LP(hip, sh, .31)], sc = a.sash || '#8a5a3c';
      if (co) S3.push(Math.min(S3.depth(ftN), S3.depth(ftF), S3.depth(hip)) - .02, g => { const i0 = 4, pl = L.slice(i0).map(q => S3.proj(q)), pr = R.slice(i0).map(q => S3.proj(q)); if (pl.some(q => !q) || pr.some(q => !q)) return; const ring = pl.concat(pr.slice().reverse());
        g.beginPath(); ring.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = S3.css(cols); g.fill(); g.strokeStyle = S3.INK; g.lineWidth = 4; g.lineJoin = 'round'; g.stroke();
        g.fillStyle = S3.css(cols); g.fillRect(Math.min(pl[0][0], pr[0][0]) + 3, pl[0][1] - 5, Math.abs(pr[0][0] - pl[0][0]) - 6, 8);
        const t0 = [(pl[0][0] + pr[0][0]) / 2, pl[0][1] - 4], bt = [(pl[pl.length - 1][0] + pr[pr.length - 1][0]) / 2, (pl[pl.length - 1][1] + pr[pr.length - 1][1]) / 2]; g.strokeStyle = S3.INK; g.lineWidth = 3; g.beginPath(); g.moveTo(t0[0], t0[1]); g.lineTo(bt[0], bt[1]); g.stroke() });
      S3.push(zz, g => { const pl = L.map(q => S3.proj(q)), pr = R.map(q => S3.proj(q)); if (pl.some(q => !q) || pr.some(q => !q)) return; const ring = pl.concat(pr.slice().reverse());
        g.beginPath(); ring.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = S3.css(cols); g.fill(); g.strokeStyle = S3.INK; g.lineWidth = 4; g.lineJoin = 'round'; g.stroke();
        if (gw) { const i0 = prof.findIndex(q => q[0] === .38), i1 = prof.findIndex(q => q[0] === .5); g.beginPath(); g.moveTo(pl[i0][0], pl[i0][1]); g.lineTo(pl[i1][0], pl[i1][1]); g.lineTo(pr[i1][0], pr[i1][1]); g.lineTo(pr[i0][0], pr[i0][1]); g.closePath(); g.fillStyle = S3.css(S3.inkFill(sc, .85, true)); g.fill(); g.stroke() }
        if (su) { const nx = (pl[0][0] + pr[0][0]) / 2, ny = pl[0][1] + 3, hx = (pl[4][0] + pr[4][0]) / 2, hy = (pl[4][1] + pr[4][1]) / 2, w = (pr[0][0] - pl[0][0]) * .2, ex = hx - nx, ey = hy - ny; g.fillStyle = '#fbf6e9'; g.strokeStyle = S3.INK; g.lineWidth = 3; g.beginPath(); g.moveTo(nx - w, ny - 3); g.lineTo(nx + w, ny - 3); g.lineTo(nx + ex * .06, ny + ey * .62); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = a.tie || '#a8322f'; g.beginPath(); g.moveTo(nx - w * .28, ny + ey * .05); g.lineTo(nx + w * .28, ny + ey * .05); g.lineTo(nx + w * .22, ny + ey * .17); g.lineTo(nx + w * .42, ny + ey * .78); g.lineTo(nx + ex * .05, ny + ey * .88); g.lineTo(nx - w * .42, ny + ey * .78); g.lineTo(nx - w * .22, ny + ey * .17); g.closePath(); g.fill(); g.stroke() }
        if (co && a.feat && a.feat.vest) { const mix = (i, f) => [pl[i][0] * (1 - f) + pr[i][0] * f, pl[i][1] * (1 - f) + pr[i][1] * f], n = Math.min(4, pl.length - 1), A = [], B = []; for (let i = 0; i <= n; i++) { A.push(mix(i, .3)); B.push(mix(i, .7)) }
          g.fillStyle = a.feat.vest; g.strokeStyle = S3.INK; g.lineWidth = 2.5; g.beginPath(); A.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); B.slice().reverse().forEach(q => g.lineTo(q[0], q[1])); g.closePath(); g.fill(); g.stroke();
          g.strokeStyle = 'rgba(43,33,24,.55)'; g.lineWidth = 3; g.beginPath(); const l0 = mix(0, .12), l1 = mix(1, .3), r0 = mix(0, .88), r1 = mix(1, .7); g.moveTo(l0[0], l0[1]); g.lineTo(l1[0], l1[1]); g.moveTo(r0[0], r0[1]); g.lineTo(r1[0], r1[1]); g.stroke();
          g.fillStyle = S3.INK; for (let k = 1; k < 4; k++) { const q = mix(Math.min(n, k), .5); g.beginPath(); g.arc(q[0], q[1] + 6, 2.6, 0, 7); g.fill() } }
        if (gw && a.feat && a.feat.buttons) { const mid = i => [(pl[i][0] + pr[i][0]) / 2, (pl[i][1] + pr[i][1]) / 2], iw = prof.findIndex(q => q[0] === .5); g.strokeStyle = 'rgba(43,33,24,.5)'; g.lineWidth = 2; g.beginPath(); const m0 = mid(0), m1 = mid(prof.length - 1); g.moveTo(m0[0], m0[1] + 4); g.lineTo(m1[0], m1[1]); g.stroke(); g.fillStyle = S3.INK; for (let k = 0; k < 4; k++) { const f = k / 4, q = [m0[0] + (mid(iw)[0] - m0[0]) * f, m0[1] + (mid(iw)[1] - m0[1]) * f]; g.beginPath(); g.arc(q[0], q[1] + 12, 2.6, 0, 7); g.fill() }
          const v0 = [m0[0] - (pr[0][0] - pl[0][0]) * .16, m0[1] - 2], v1 = [m0[0] + (pr[0][0] - pl[0][0]) * .16, m0[1] - 2], vb = [m0[0], m0[1] + (mid(1)[1] - m0[1]) * .8]; g.fillStyle = S3.css(S3.inkFill(a.color || '#e8c09a', 1, true)); g.strokeStyle = S3.INK; g.lineWidth = 2.5; g.beginPath(); g.moveTo(v0[0], v0[1]); g.lineTo(v1[0], v1[1]); g.lineTo(vb[0], vb[1]); g.closePath(); g.fill(); g.stroke() }
        if (co) { const top0 = [(pl[0][0] + pr[0][0]) / 2, (pl[0][1] + pr[0][1]) / 2], bot = [(pl[pl.length - 1][0] + pr[pr.length - 1][0]) / 2, (pl[pl.length - 1][1] + pr[pr.length - 1][1]) / 2]; g.strokeStyle = S3.INK; g.lineWidth = 3; g.beginPath(); g.moveTo(top0[0], top0[1] + 6); g.lineTo(bot[0], bot[1]); g.stroke(); g.fillStyle = S3.INK; for (let k = 1; k < 4; k++) { g.beginPath(); g.arc(top0[0] + (bot[0] - top0[0]) * k * .16, top0[1] + (bot[1] - top0[1]) * k * .16 + 10, 4, 0, 7); g.fill() } }
        g.strokeStyle = 'rgba(43,33,24,.32)'; g.lineWidth = 2; g.beginPath(); const n = prof.length - 1; for (let k = 1; k < 4; k++) { const f = k / 4, i = n; const x0 = pl[i - 3][0] * (1 - f) + pr[i - 3][0] * f, y0 = pl[i - 3][1] * (1 - f) + pr[i - 3][1] * f, x1 = pl[i][0] * (1 - f) + pr[i][0] * f, y1 = pl[i][1] * (1 - f) + pr[i][1] * f; g.moveTo(x0, y0); g.lineTo(x1, y1) } g.stroke() }) }
    S3.chain([elN, haN], rl, col); if (a.outfit === 'abaya') S3.chain([elN, S3.add(elN, S3.mul(S3.sub(haN, elN), .74))], rl * 1.3, top, true); S3.chain([shN, elN], rl * (a.feat && a.feat.puff ? 1.9 : 1.45), top, true); if (a.feat && a.feat.puff) S3.ball(elN, rl * 1.5, top, { noEdge: true }); S3.hand(elN, haN, .034 * h, col, false, HS[0]);
  } else {
  S3.cap(hipF, kF, rl * 1.15, dim); S3.cap(kF, ftF, rl, dim); S3.cap(ftF, S3.add(ftF, S3.mul(fwd, .06 * h)), rl * .95, dim);
  S3.cap(shF, elF, rl, dim); S3.cap(elF, haF, rl * .92, dim); if (ink) S3.hand(elF, haF, .034 * h, dim, true); 
  S3.cap(hipN, kN, rl * 1.15, col); S3.cap(kN, ftN, rl, col); S3.cap(ftN, S3.add(ftN, S3.mul(fwd, .07 * h)), rl * 1.0, col);
  S3.cap(shN, elN, rl, col); S3.cap(elN, haN, rl * .92, col); if (ink) S3.hand(elN, haN, .034 * h, col, false); 
  S3.cap(sh, head, rl * 1.2, col);       // neck
  }
  S3.ball(head, r, col);
  // head frame
  // the face turns toward the camera (60%) so eyes sit centred on the head and read as a clean two-dot face
  const cd = S3.sub(S3.cam.P, head), cl = Math.hypot(cd[0], cd[2]) || 1, cH = [cd[0] / cl, 0, cd[2] / cl];
  let fb = S3.add(S3.mul(fwd, .4), S3.mul(cH, .6)); const fl = Math.hypot(fb[0], fb[2]) || 1; fb = [fb[0] / fl, 0, fb[2] / fl];
  const sideF = [-fb[2], 0, fb[0]], sgn = (sideF[0] * side[0] + sideF[2] * side[2]) >= 0 ? 1 : -1, sideH = S3.mul(sideF, sgn);
  const th = j.th, fH = S3.add(S3.mul(fb, Math.cos(th)), S3.mul(Y, -Math.sin(th))), uH = S3.add(S3.mul(fb, Math.sin(th)), S3.mul(Y, Math.cos(th)));
  const sp = S3.proj(head);
  if (sp) {
    const surf = (u, v, lift) => { const dz = Math.sqrt(Math.max(0, 1 - u * u - v * v)); return S3.add(head, S3.add(S3.add(S3.mul(fH, r * (dz + (lift || 0))), S3.mul(sideH, r * u)), S3.mul(uH, r * v))) };
    const vis = q => { const n = S3.norm(S3.sub(q, head)); return S3.dot(n, S3.norm(S3.sub(S3.cam.P, q))) > .12 };
    const blink = ((t + ph0 * .9) % 3.4) < .12 ? .15 : 1, gx = a.gaze === 'away' ? -.1 : a.gaze === 'toward' ? .1 : 0, gy = a.gaze === 'down' ? -.09 : a.gaze === 'up' ? .08 : 0;
    const eyes = [[.34 + gx, .12 + gy], [-.34 + gx, .12 + gy]].map(e => ({ q: surf(e[0], e[1]), u: e[0], v: e[1] }));
    const mo = a.mood, brows = [];
    if (['sad', 'worried', 'angry', 'shy', 'tired'].includes(mo)) for (const [k, inward] of [[.34, 1], [-.34, -1]]) {
      const tl = mo === 'angry' ? -inward * .16 : mo === 'worried' ? -inward * -.1 : mo === 'tired' ? .02 : inward * .09;
      brows.push([surf(k - .17, .36 - tl * .9), surf(k + .17, .36 + tl * .9)]);
    }
    let mouth = [], open = 0; const my = -.38, mx = 0;
    const curve = (k, w) => { const m = []; for (let i = 0; i <= 8; i++) { const u = -1 + i / 4; m.push([mx + u * w, my + k * (1 - u * u)]) } return m };  // k<0 smile, k>0 frown
    if (speaking) open = (mo === 'laugh' ? .06 : .03) + .07 * Math.min(1, env * 1.3);
    else if (mo === 'surprised') open = .075;
    else if (mo === 'angry') mouth = [[mx - .22, my - .04], [mx + .22, my + .05]];
    else if (mo === 'tired') mouth = [[mx - .18, my], [mx + .18, my]];
    else if (mo === 'worried' || mo === 'shy') mouth = [[mx - .1, my + .02], [mx, my - .02], [mx + .1, my + .02]];
    else if (mo === 'sad') mouth = curve(.07, .16);
    else if (mo === 'happy') mouth = curve(-.1, .2);
    else if (mo === 'relieved') mouth = curve(-.06, .16);
    else mouth = [[mx - .14, my], [mx + .14, my]];
    const zf = sp[2] - r * .55;
    S3.push(zf, g => {
      const R = r * sp[3], er = Math.max(2.5, R * .115);
      if (S3.ink) {
        const INK = S3.INK, ew = R * .15, eh = R * .2 * blink; g.lineCap = g.lineJoin = 'round';
        const F = a.feat || {};
        if (F.beard && !(S3.pen && F.beard === 'long')) { const outer = F.beard === 'goatee' ? [[-.3, -.58], [-.3, -.9], [0, -1.04], [.3, -.9], [.3, -.58], [0, -.5]] : [[-.7, -.16], [-.66, -.5], [-.44, -.8], [-.18, -.96], [.18, -.96], [.44, -.8], [.66, -.5], [.7, -.16], [.5, -.3], [.32, -.52], [0, -.6], [-.32, -.52], [-.5, -.3]], sp2 = outer.map(m => surf(m[0], m[1], .03)).filter(vis).map(q => S3.proj(q));
          if (sp2.length > 3) { g.beginPath(); sp2.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = F.beardColor || '#4a3a2e'; g.fill(); g.strokeStyle = INK; g.lineWidth = Math.max(2, R * .06); g.stroke(); g.strokeStyle = 'rgba(43,33,24,.18)'; g.lineWidth = Math.max(1, R * .02); g.beginPath(); for (let i = 0; i < 9; i++) { const q0 = sp2[(i * 2) % sp2.length], q1 = sp2[(i * 2 + 1) % sp2.length]; g.moveTo(q0[0] * .7 + q1[0] * .3, q0[1] * .7 + q1[1] * .3 - R * .05); g.lineTo(q0[0] * .5 + q1[0] * .5, q0[1] * .5 + q1[1] * .5 + R * .12) } g.stroke() } }
        if (F.stache) { const m = [[-.3, -.2], [-.12, -.3], [0, -.24], [.12, -.3], [.3, -.2]].map(q => surf(q[0], q[1], .03)); if (m.every(vis)) { g.strokeStyle = F.beardColor || INK; g.lineWidth = Math.max(3, R * .1); g.beginPath(); m.forEach((q, i) => { const p = S3.proj(q); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]) }); g.stroke() } }
        if (S3.pen) { S3.penFace({ g, R, r, head, fH, uH, sideH, surf, vis, P: (u, v) => { const q = surf(u, v); return vis(q) ? S3.proj(q) : null }, F, mo, open, blink, gx, gy }); return }
        if (S3.face2 !== false) { // richer cartoon face: big eyes with lids and bags, strong brows, distinct mouths, sweat
          const SK = S3.css(S3.inkFill(a.color || col, 1, true)), LW = Math.max(2.2, R * .06), P = (u, v) => { const q = surf(u, v); return vis(q) ? S3.proj(q) : null };
          const lidK = { laugh: .02, cry: .34, neutral: .14, tired: .52, sad: .34, happy: .02, angry: .3, worried: .12, shy: .22, relieved: .34, surprised: 0 }[mo] ?? .14, slant = { cry: .45, angry: -.5, sad: .45, worried: .35, shy: .2, tired: .1 }[mo] || 0;
          const ewx = R * .235, ehy = R * .3 * (mo === 'surprised' ? 1.12 : 1) * blink;
          g.lineWidth = LW;
          for (const [side0, sg] of [[.38, 1], [-.38, -1]]) { const c = P(side0 + gx * .5, .13 + gy * .3); if (!c) continue;
            g.save(); g.beginPath(); g.ellipse(c[0], c[1], ewx, Math.max(1.5, ehy), 0, 0, 7); g.fillStyle = '#fbf6e9'; g.fill(); g.clip();
            const px = c[0] + gx * R * .7, py = c[1] - gy * R * 1.2, pr = Math.min(ewx, ehy) * (mo === 'surprised' ? .55 : .72);
            if (blink > .5) { g.fillStyle = INK; g.beginPath(); g.arc(px, py, pr, 0, 7); g.fill(); g.fillStyle = '#fbf6e9'; g.beginPath(); g.arc(px - pr * .32, py - pr * .34, pr * .26, 0, 7); g.fill() }
            if (lidK > 0 && blink > .5) { const top = c[1] - ehy, bot = top + 2 * ehy * lidK, sl = slant * sg * ehy * .9; g.fillStyle = SK; g.beginPath(); g.moveTo(c[0] - ewx - 2, top - 4); g.lineTo(c[0] + ewx + 2, top - 4); g.lineTo(c[0] + ewx + 2, bot - sl); g.lineTo(c[0] - ewx - 2, bot + sl); g.closePath(); g.fill(); g.strokeStyle = INK; g.lineWidth = LW * 1.1; g.beginPath(); g.moveTo(c[0] - ewx - 2, bot + sl); g.lineTo(c[0] + ewx + 2, bot - sl); g.stroke() }
            g.restore(); g.strokeStyle = INK; g.lineWidth = LW; g.beginPath(); g.ellipse(c[0], c[1], ewx, Math.max(1.5, ehy), 0, 0, 7); g.stroke();
            if (mo === 'tired' || mo === 'sad' || mo === 'worried' || mo === 'cry') { g.lineWidth = LW * .7; g.beginPath(); g.arc(c[0], c[1] + ehy * .9, ewx * .85, .15 * Math.PI, .85 * Math.PI); g.stroke(); if (mo === 'tired') { g.beginPath(); g.arc(c[0], c[1] + ehy * 1.25, ewx * .7, .2 * Math.PI, .8 * Math.PI); g.stroke() } }
            else if (mo === 'happy' || mo === 'laugh') { g.lineWidth = LW * .7; g.beginPath(); g.arc(c[0], c[1] + ehy * .95, ewx * .8, .2 * Math.PI, .8 * Math.PI); g.stroke() } }
          // brows: thick, arched, mood angled
          g.lineCap = 'round'; for (const [k, inward] of [[.38, 1], [-.38, -1]]) {
            const tl = mo === 'angry' ? -inward * .2 : mo === 'worried' ? -inward * .18 : mo === 'sad' || mo === 'cry' ? -inward * .16 : mo === 'shy' ? -inward * .1 : mo === 'tired' ? -inward * .04 : 0, up = mo === 'happy' || mo === 'relieved' || mo === 'laugh' ? .05 : mo === 'surprised' ? .17 : mo === 'angry' ? -.03 : 0;
            const p0 = P(k - .2, .48 + up - tl), pm = P(k, .54 + up + (mo === 'angry' ? -.02 : .03)), p1 = P(k + .2, .48 + up + tl); if (!p0 || !p1 || !pm) continue;
            g.strokeStyle = (a.feat && a.feat.hairColor) || INK; g.lineWidth = Math.max(3, R * .095); g.beginPath(); g.moveTo(p0[0], p0[1]); g.quadraticCurveTo(pm[0], pm[1] - R * .02, p1[0], p1[1]); g.stroke() }
          g.strokeStyle = INK; g.lineWidth = Math.max(2.4, R * .065);
          // mouth shapes
          const cx0 = P(0, -.4); if (cx0) { const mw = R * (mo === 'happy' || mo === 'laugh' ? .3 : mo === 'angry' ? .22 : .2);
            const M = (dx, dy) => [cx0[0] + dx * mw, cx0[1] + dy * R];
            if (open || mo === 'surprised') { const oh = Math.max(R * .05, (open || .07) * R * 1.5), ow = mo === 'surprised' ? R * .12 : mw * (.55 + (open || 0) * 3); g.fillStyle = '#4a1f1f'; g.beginPath(); g.ellipse(cx0[0], cx0[1], ow, oh, 0, 0, 7); g.fill(); g.stroke(); if (oh > R * .09) { g.fillStyle = '#d0786e'; g.beginPath(); g.ellipse(cx0[0], cx0[1] + oh * .45, ow * .6, oh * .4, 0, 0, Math.PI); g.fill() } }
            else if (mo === 'laugh') { g.fillStyle = '#4a1f1f'; g.beginPath(); g.moveTo(...M(-1.1, -.04)); g.quadraticCurveTo(...M(0, -.12), ...M(1.1, -.04)); g.quadraticCurveTo(...M(0, .66), ...M(-1.1, -.04)); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#d0786e'; g.beginPath(); g.ellipse(cx0[0], cx0[1] + R * .2, mw * .5, R * .09, 0, 0, 7); g.fill() }
            else { g.beginPath(); if (mo === 'happy') { g.moveTo(...M(-1, .02)); g.quadraticCurveTo(...M(0, -.2), ...M(1, .02)) } else if (mo === 'relieved') { g.moveTo(...M(-1, 0)); g.quadraticCurveTo(...M(.2, -.1), ...M(1, .07)) } else if (mo === 'sad' || mo === 'cry') { g.moveTo(...M(-1, -.06)); g.quadraticCurveTo(...M(0, .14), ...M(1, -.06)) } else if (mo === 'worried') { g.moveTo(...M(-1, -.03)); g.quadraticCurveTo(...M(-.3, .05), ...M(.2, -.05)); g.quadraticCurveTo(...M(.6, -.1), ...M(1, -.02)) } else if (mo === 'angry') { g.moveTo(...M(-1, .05)); g.quadraticCurveTo(...M(0, -.08), ...M(1, .05)) } else if (mo === 'shy') { g.moveTo(...M(-.9, -.02)); g.quadraticCurveTo(...M(0, .06), ...M(.9, -.04)) } else if (mo === 'tired') { g.moveTo(...M(-.9, .0)); g.lineTo(...M(.9, .02)) } else { g.moveTo(...M(-.9, 0)); g.quadraticCurveTo(...M(0, -.04), ...M(.9, 0)) } g.stroke() } }
          if (mo === 'cry') { g.strokeStyle = '#8fc6e6'; g.lineWidth = LW * 1.1; g.lineCap = 'round'; for (const sd of [.38, -.38]) { const a0 = P(sd * 1.05, .02), a1 = P(sd * 1.12, -.32); if (a0 && a1) { g.beginPath(); g.moveTo(a0[0], a0[1] + R * .1); g.lineTo(a1[0], a1[1]); g.stroke(); g.fillStyle = '#bfe3f5'; g.beginPath(); g.arc(a1[0], a1[1] + R * .03, R * .06, 0, 7); g.fill() } } g.strokeStyle = INK }
          // sweat drop for worried, tired, shy
          if (['worried', 'tired', 'shy'].includes(mo)) { const d0 = P(.82 * (sgn > 0 ? 1 : 1), .55); if (d0) { const dx = d0[0], dy = d0[1] + Math.sin(t * 2) * 1.5; g.fillStyle = '#8fc6e6'; g.strokeStyle = INK; g.lineWidth = LW * .8; g.beginPath(); g.moveTo(dx, dy - R * .16); g.quadraticCurveTo(dx + R * .17, dy + R * .06, dx, dy + R * .12); g.quadraticCurveTo(dx - R * .17, dy + R * .06, dx, dy - R * .16); g.fill(); g.stroke() } }
          if (F.glasses) { g.strokeStyle = INK; g.lineWidth = Math.max(2.4, R * .055); for (const sd of [.38, -.38]) { const c = P(sd, .13); if (!c) continue; g.beginPath(); g.arc(c[0], c[1], R * .34, 0, 7); g.stroke() } const c0 = P(.38, .13), c1 = P(-.38, .13); if (c0 && c1) { g.beginPath(); g.moveTo(c0[0] - R * .34, c0[1]); g.lineTo(c1[0] + R * .34, c1[1]); g.stroke() } }
          return;
        }
        for (const e of eyes) { if (!vis(e.q)) continue; const s = S3.proj(e.q); g.fillStyle = '#fbf6e9'; g.strokeStyle = INK; g.lineWidth = Math.max(2, R * .05); g.beginPath(); g.ellipse(s[0], s[1], ew, Math.max(1.5, eh), 0, 0, 7); g.fill(); g.stroke();
          if (blink > .5) { g.fillStyle = INK; g.beginPath(); g.ellipse(s[0] + gx * R * 1.1, s[1] - gy * R * 1.1, ew * .5, eh * .62, 0, 0, 7); g.fill() } }
        g.lineWidth = Math.max(2.2, R * .06);
        for (const [k, inward] of [[.34, 1], [-.34, -1]]) {
          const tl = mo === 'angry' ? -inward * .16 : mo === 'worried' || mo === 'sad' || mo === 'shy' ? inward * .12 : mo === 'tired' ? -inward * .03 : 0, up = mo === 'happy' || mo === 'relieved' ? .02 : mo === 'surprised' ? .14 : 0;
          const p0 = surf(k - .17, .4 + up - tl), p1 = surf(k + .17, .4 + up + tl); if (!vis(p0) || !vis(p1)) continue; const s0 = S3.proj(p0), s1 = S3.proj(p1); g.beginPath(); g.moveTo(s0[0], s0[1]); g.lineTo(s1[0], s1[1]); g.stroke() }
        if (F.glasses) { g.strokeStyle = INK; g.lineWidth = Math.max(2.4, R * .055); for (const e of eyes) { if (!vis(e.q)) continue; const s = S3.proj(e.q); g.fillStyle = 'rgba(251,246,233,.18)'; g.beginPath(); g.arc(s[0], s[1], R * .29, 0, 7); g.fill(); g.stroke() } if (eyes.every(e => vis(e.q))) { const s0 = S3.proj(eyes[0].q), s1 = S3.proj(eyes[1].q), dx = s1[0] - s0[0], dy = s1[1] - s0[1], l = Math.hypot(dx, dy) || 1; g.beginPath(); g.moveTo(s0[0] + dx / l * R * .29, s0[1] + dy / l * R * .29); g.lineTo(s1[0] - dx / l * R * .29, s1[1] - dy / l * R * .29); g.stroke() } }
        g.lineWidth = Math.max(2.2, R * .06);
        if (open) { const c = surf(mx, my); if (vis(c)) { const s = S3.proj(c); g.fillStyle = INK; g.beginPath(); g.ellipse(s[0], s[1], R * .1, Math.max(R * .04, open * R * .8), 0, 0, 7); g.fill() } }
        else if (mouth.length) { g.beginPath(); let st = false; for (const m of mouth) { const q = surf(m[0], m[1]); if (!vis(q)) { st = false; continue } const s = S3.proj(q); if (!st) { g.moveTo(s[0], s[1]); st = true } else g.lineTo(s[0], s[1]) } g.stroke() }
        return;
      }
      g.fillStyle = '#16101f'; g.strokeStyle = '#16101f'; g.lineCap = 'round'; g.lineJoin = 'round';
      for (const e of eyes) { if (!vis(e.q)) continue; const s = S3.proj(e.q); g.beginPath(); g.ellipse(s[0], s[1], er, er * 1.25 * blink, 0, 0, 7); g.fill() }
      g.lineWidth = Math.max(2, R * .07);
      for (const b of brows) { const p0 = b[0], p1 = b[1]; if (!vis(p0) || !vis(p1)) continue; const s0 = S3.proj(p0), s1 = S3.proj(p1); g.beginPath(); g.moveTo(s0[0], s0[1]); g.lineTo(s1[0], s1[1]); g.stroke() }
      g.lineWidth = Math.max(2, R * .075);
      if (open) { const c = surf(mx, my + .02); if (vis(c)) { const s = S3.proj(c); g.fillStyle = '#1c1624'; g.beginPath(); g.ellipse(s[0], s[1], R * .09, R * Math.max(.025, open * .6), 0, 0, 7); g.fill() } }
      else if (mouth.length) { g.beginPath(); let started = false; for (const m of mouth) { const q = surf(m[0], m[1]); if (!vis(q)) { started = false; continue } const s = S3.proj(q); if (!started) { g.moveTo(s[0], s[1]); started = true } else g.lineTo(s[0], s[1]) } g.stroke() }
    });
    const ac = a.accent || '';
    if (ac.includes('flatcap')) { const CC = (a.feat && a.feat.capColor) || '#5e6064', dome = S3.add(head, S3.mul(uH, r * .8)); S3.ellipsoid(S3.add(dome, S3.mul(fH, -r * .05)), [r * 1.2, r * .46, r * 1.2], CC, { strong: true }); S3.ellipsoid(S3.add(S3.add(head, S3.mul(uH, r * .62)), S3.mul(fH, r * 1.02)), [r * .7, r * .07, r * .42], '#45474b', { strong: true }); S3.ball(S3.add(dome, S3.mul(uH, r * .43)), r * .1, '#45474b', {}) }
    else if (ac.includes('cap')) { const top = S3.add(head, S3.mul(uH, r * .7)); S3.ellipsoid(top, [r * 1.12, r * .1, r * 1.12], '#6e4630', { noEdge: true, strong: true }); S3.ball(S3.add(top, S3.mul(uH, r * .02)), r * .52, '#8a5a3c', { strong: true }) }
    if (ac.includes('scarf')) (ink ? S3.chain([S3.add(sh, S3.mul(Y, .045 * h)), S3.add(sh, S3.mul(Y, .0 * h))], rl * 1.55, '#c4473f') : S3.cap(S3.add(sh, S3.mul(Y, .012 * h)), S3.add(sh, S3.mul(fwd, .004 * h)), rl * 1.7, '#c4473f'));
    if (ink) {
      const F = a.feat || {}, HC = F.hairColor || '#2b2118', back = S3.mul(fb, -1);
      if (F.hair === 'short') S3.ball(S3.add(S3.add(head, S3.mul(uH, r * .12)), S3.mul(fH, -r * .1)), r * 1.05, HC, { strong: true });
      if (F.hair === 'tuft') S3.push(sp[2] - r * .9, g => { const R = r * sp[3]; g.strokeStyle = HC; g.lineCap = 'round'; g.lineWidth = Math.max(2.5, R * .1); for (let i = 0; i < 5; i++) { const o = i - 2, b0 = S3.proj(S3.add(S3.add(head, S3.mul(uH, r * .97)), S3.mul(sideH, r * o * .2))), tp = S3.proj(S3.add(S3.add(head, S3.mul(uH, r * (1.38 + .1 * (i % 2)))), S3.mul(sideH, r * o * .34))); if (!b0 || !tp) continue; g.beginPath(); g.moveTo(b0[0], b0[1]); g.quadraticCurveTo(b0[0] + (tp[0] - b0[0]) * .2 + o * R * .05, (b0[1] + tp[1]) / 2, tp[0], tp[1]); g.stroke() } });
      if (F.hair === 'bun') S3.ball(S3.add(S3.add(head, S3.mul(uH, r * 1.0)), S3.mul(fH, -r * .3)), r * .38, HC, { strong: true });
      if (F.hair === 'wavy') { const W = (u, f, sd) => S3.add(S3.add(S3.add(head, S3.mul(uH, r * u)), S3.mul(fH, r * f)), S3.mul(sideH, r * sd));
        S3.chain([W(.5, -.7, 0), W(-1.0, -1.0, .25), W(-2.2, -.8, -.25), W(-3.1, -.6, .2)], r * .5, HC, true);
        if (!S3.pen) for (const sd of [1, -1]) { S3.chain([W(.55, .0, sd * .98), W(-.5, .06, sd * 1.2), W(-1.2, .02, sd * .95), W(-1.9, .0, sd * 1.22), W(-2.5, .0, sd * 1.0)], r * .3, HC, true); for (const [u, o] of [[-.2, 1.42], [-.9, 1.3], [-1.6, 1.44], [-2.3, 1.32], [-2.9, 1.4]]) S3.ball(W(u, .0, sd * (o - .1)), r * .17, HC, { strong: true }) }
        S3.ball(S3.add(S3.add(head, S3.mul(uH, r * .12)), S3.mul(fH, -r * .1)), r * 1.06, HC, { strong: true }) }
      if (F.hair === 'long') { S3.chain([S3.add(S3.add(head, S3.mul(uH, r * .6)), S3.mul(fH, -r * .75)), S3.add(S3.add(head, S3.mul(uH, -r * .6)), S3.mul(fH, -r * .95)), S3.add(S3.add(head, S3.mul(uH, -r * 1.7)), S3.mul(fH, -r * .75))], r * .55, HC, true); S3.ball(S3.add(S3.add(head, S3.mul(uH, r * .1)), S3.mul(fH, -r * .12)), r * 1.04, HC, { strong: true }) }
      if (F.hijab) { S3.ball(S3.add(S3.add(head, S3.mul(uH, r * .06)), S3.mul(fH, -r * .28)), r * 1.2, F.hijabColor || '#7a3b4a', { strong: true }); S3.chain([S3.add(head, S3.mul(uH, -r * 1.1)), S3.add(sh, [0, -.07 * h, 0])], r * .8, F.hijabColor || '#7a3b4a', true) }
      if (F.shawl) { const SC = F.shawlColor || '#c9a24a'; S3.chain([S3.add(shF, S3.mul(Y, .012 * h)), S3.add(shN, S3.mul(Y, .012 * h))], rl * 1.7, SC, true); S3.chain([S3.add(sh, S3.mul(fwd, .02 * h)), S3.add(S3.add(sh, S3.mul(S3.sub(hip, sh), .75)), S3.mul(fwd, .03 * h))], rl * 1.25, SC, true) }
      if (F.beard === 'long' && !S3.pen) { const BC = F.beardColor || '#f1ede4'; S3.chain([S3.add(S3.add(head, S3.mul(uH, -r * .92)), S3.mul(fH, r * .36)), S3.add(S3.add(head, S3.mul(uH, -r * 1.55)), S3.mul(fH, r * .4))], r * .5, BC, true); S3.chain([S3.add(S3.add(head, S3.mul(uH, -r * 1.4)), S3.mul(fH, r * .4)), S3.add(S3.add(head, S3.mul(uH, -r * 2.05)), S3.mul(fH, r * .42))], r * .26, BC, true) }
      if (F.hood) S3.ball(S3.add(S3.add(head, S3.mul(uH, r * .08)), S3.mul(fH, -r * .3)), r * 1.22, F.hoodColor || '#3b3a46', { strong: true });
      if (F.prop === 'backpack') S3.chain([S3.add(S3.add(sh, S3.mul(fwd, -.085 * h)), S3.mul(Y, -.02 * h)), S3.add(S3.add(hip, S3.mul(fwd, -.085 * h)), S3.mul(Y, .1 * h))], rt * 1.7, F.propColor || '#8a5a3c', true);
      if (F.prop === 'cane' && haN[1] < sh[1] - .12 * h) S3.chain([haN, [haN[0], .02, haN[2]]], rl * .75, '#6d5238', true);   // lowered hand only: a raised hand drops the cane (it used to cut through the head)
      if (F.prop === 'satchel') { S3.chain([S3.add(shN, S3.mul(Y, -.01 * h)), S3.add(hipF, S3.mul(Y, .04 * h))], rl * .5, '#5a4636', true); S3.chain([S3.add(hip, S3.mul(side, .1 * h)), S3.add(hip, S3.mul(side, .13 * h))], rt * 1.1, '#8a5a3c', true) }
      if (ac.includes('hat')) { const top = S3.add(head, S3.mul(uH, r * .62)); S3.ellipsoid(top, [r * 1.7, r * .09, r * 1.7], '#5a4636', { noEdge: false, strong: true }); S3.ball(S3.add(top, S3.mul(uH, r * .1)), r * .62, '#6e5440', { strong: true }) }
      if (ac.includes('turban')) { S3.ball(S3.add(head, S3.mul(uH, r * .3)), r * 1.1, F.turbanColor || '#d9d2c0', { strong: true }) }
    }
    if (a.accent === 'clip') S3.ball(surf(-.2, .72, -.2), r * .2, RED);
  }
  // seat under a sitting figure
  if (a.poseName === 'sit' && S3.fl) { const sy = hip[1] - .03 * h, cx = a.x - d * .03 * h; S3.box([cx, sy - .02, a.z], [.4, .04, .4], '#8a6a4a'); for (const sx of [-.16, .16]) for (const sz of [-.16, .16]) S3.box([cx + sx, (sy - .04) / 2, a.z + sz], [.04, sy - .04, .04], '#6d5238'); S3.box([cx - d * .18, sy + .22, a.z], [.04, .44, .38], '#6d5238') }
  else if (a.poseName === 'sit') { const sy = hip[1] - .03 * h; if (ink) S3.rock([a.x - d * .03 * h, sy / 2, a.z - .2], .26 * h, sy + .04, 77, '#8d887a'); else S3.box([a.x - d * .03 * h, sy / 2 - .02, a.z - side[2] * 0], [.42 * h * .45, sy, .42 * h * .45], '#5d4a6e', { yaw: 0 }) }
  S3.alpha = a0;
  return { hands: { F: haN, B: haF }, head, top: head[1] + r, headR: r, base, feetN: ftN, feetF: ftF, fwd, side };
}
window.SM3 = { POSES, YAW, drawFigure, fk, MOUTH };
})();
