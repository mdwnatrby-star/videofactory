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
  turn_away: P([7, -18, -10, 12, -18, 12, 3, 0, -3, 0]),
  reach_back: P([3, -8, 112, 12, -35, 22, 3, 0, -3, 0]),
  fall: P([84, -12, 84, 6, 92, 4, -84, 0, -90, 4], 16, 16)
};
// hand shapes per pose: [near hand, far hand]; anything else uses a relaxed hand
const HANDS = { point: ['point', 'relax'], hands_up: ['fist', 'fist'], cheer: ['open', 'open'], open_hands: ['open', 'open'], wave: ['open', 'relax'], hand_up: ['open', 'relax'], cross_arms: ['fist', 'fist'], facepalm: ['open', 'relax'], protect: ['open', 'open'], reach: ['open', 'relax'], offer: ['open', 'open'], shrug: ['open', 'open'], reach_back: ['open', 'relax'], think: ['fist', 'relax'], hold_hand: ['open', 'relax'], fall: ['open', 'open'], run: ['fist', 'fist'] };
const YAW = { turn_away: -.95, fall: .35, run: .15, walk: .18, listen: .5, lean_in: .5 };
const MOUTH = { neutral: 0, sad: -1, happy: 1, worried: -2, angry: -3, relieved: 2, shy: -4, tired: -5 };
const SKIN = '#e9e7f0', DIM = '#bfbccb', RED = '#e8303c';
function fk(p, h, child) {
  const L = { t: .30 * h, u: .15 * h, f: .14 * h, th: .225 * h, sh: .225 * h, hr: (child ? .115 : .1) * h * (S3.ink ? 1.25 : 1) };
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
  const j = fk(pose, h, a.child), d = a.dir, yaw = .5 + (a.yawOff || 0) + Math.sin(t * .6 + ph0) * .04;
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
    const top = a.top || ['#6f8a96', '#b0644d', '#6d8a5a', '#8a7aa0'][(ph0 | 0) % 4], legc = a.legs || '#5a4a40', shoe = '#3a2f28', robe = a.outfit === 'robe';
    S3.chain([hipF, kF, ftF], rl * 1.8, legc, true, .8); S3.chain([ftF, toeF], rl * 1.15, shoe, true, .8);
    S3.chain([elF, haF], rl, dim, false, .85); S3.chain([shF, elF], rl * 1.45, top, true, .8); S3.hand(elF, haF, .034 * h, dim, true, HS[1]);
    S3.chain([hip, sh], rt * 1.75, top, true); S3.chain([sh, head], rl * 1.1, col);
    if (robe) { const kk = S3.mul(S3.add(kN, kF), .5), end = S3.add(S3.add(hip, S3.mul(S3.sub(kk, hip), 1.05)), [0, -.04 * h, 0]); S3.chain([hip, end], rt * 2.1, top, true, .95) }
    S3.chain([hipN, kN, ftN], rl * 1.8, legc, true); S3.chain([ftN, toeN], rl * 1.15, shoe, true);
    S3.chain([elN, haN], rl, col); S3.chain([shN, elN], rl * 1.45, top, true); S3.hand(elN, haN, .034 * h, col, false, HS[0]);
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
    if (speaking) open = .03 + .07 * Math.min(1, env * 1.3);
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
        for (const e of eyes) { if (!vis(e.q)) continue; const s = S3.proj(e.q); g.fillStyle = '#fbf6e9'; g.strokeStyle = INK; g.lineWidth = Math.max(2, R * .05); g.beginPath(); g.ellipse(s[0], s[1], ew, Math.max(1.5, eh), 0, 0, 7); g.fill(); g.stroke();
          if (blink > .5) { g.fillStyle = INK; g.beginPath(); g.ellipse(s[0] + gx * R * 1.1, s[1] - gy * R * 1.1, ew * .5, eh * .62, 0, 0, 7); g.fill() } }
        g.lineWidth = Math.max(2.2, R * .06);
        for (const [k, inward] of [[.34, 1], [-.34, -1]]) {
          const tl = mo === 'angry' ? -inward * .16 : mo === 'worried' || mo === 'sad' || mo === 'shy' ? inward * .12 : mo === 'tired' ? -inward * .03 : 0, up = mo === 'happy' || mo === 'relieved' ? .02 : 0;
          const p0 = surf(k - .17, .4 + up - tl), p1 = surf(k + .17, .4 + up + tl); if (!vis(p0) || !vis(p1)) continue; const s0 = S3.proj(p0), s1 = S3.proj(p1); g.beginPath(); g.moveTo(s0[0], s0[1]); g.lineTo(s1[0], s1[1]); g.stroke() }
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
    if (ac.includes('cap')) { const top = S3.add(head, S3.mul(uH, r * .7)); S3.ellipsoid(top, [r * 1.12, r * .1, r * 1.12], '#6e4630', { noEdge: true, strong: true }); S3.ball(S3.add(top, S3.mul(uH, r * .02)), r * .52, '#8a5a3c', { strong: true }) }
    if (ac.includes('scarf')) (ink ? S3.chain([S3.add(sh, S3.mul(Y, .012 * h)), S3.add(sh, S3.mul(fwd, .004 * h))], rl * 1.5, '#c4473f') : S3.cap(S3.add(sh, S3.mul(Y, .012 * h)), S3.add(sh, S3.mul(fwd, .004 * h)), rl * 1.7, '#c4473f'));
    if (a.accent === 'clip') S3.ball(surf(-.2, .72, -.2), r * .2, RED);
  }
  // seat under a sitting figure
  if (a.poseName === 'sit') { const sy = hip[1] - .03 * h; if (ink) S3.rock([a.x - d * .03 * h, sy / 2, a.z - .2], .26 * h, sy + .04, 77, '#8d887a'); else S3.box([a.x - d * .03 * h, sy / 2 - .02, a.z - side[2] * 0], [.42 * h * .45, sy, .42 * h * .45], '#5d4a6e', { yaw: 0 }) }
  S3.alpha = a0;
  return { hands: { F: haN, B: haF }, head, top: head[1] + r, headR: r, base, feetN: ftN, feetF: ftF, fwd, side };
}
window.SM3 = { POSES, YAW, drawFigure, fk, MOUTH };
})();
