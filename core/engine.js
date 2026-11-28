// Engine: turns STORY (story json) + timing (timing.js: FPS, DUR, PT[], ENV[]) into a scene timeline.
// A style (styles/<name>/style.js) sets window.STYLE = { init(), render(t) } and uses the globals below.
const STORY = window.STORY;
const PHRT = STORY.phrases;
const SC = STORY.scenes.map((s, i) => Object.assign({}, s, { i }));
SC.forEach((s, i) => { s.t0 = i === 0 ? 0 : PT[s.from]; });
SC.forEach((s, i) => {
  s.t1 = i + 1 < SC.length ? SC[i + 1].t0 : DUR;
  s.d = s.t1 - s.t0;
  // cue(f): time inside the scene at fraction f (0..1) of its usable span
  s.cue = f => s.t0 + 0.3 + Math.max(0.2, s.d - 0.8) * f;
});
const CUTS = SC.map(s => s.t0).concat([DUR]);
const NS = SC.length;
function phraseIdx(t) { let k = 0; for (let i = 0; i < PT.length; i++) if (t >= PT[i]) k = i; return k }
function shotIdx(t) { let k = 0; for (let i = 0; i < NS; i++) if (t >= CUTS[i]) k = i; return k }
function visualLanguageOf(sc) {
  const value = sc && sc.visual_language || window.VF_DEFAULT_STYLE;
  if (!value) throw new Error("scene has no resolved visual_language");
  return value;
}
const TRS = ['flare', 'whip', 'dissolve', 'dip', 'flash', 'dissolve'];
const trOf = i => TRS[(i - 1) % 6];
const ar = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
window.QA = [];
function qaCheck(ctx, lines, maxw, t, what) { for (const l of lines) { const w = ctx.measureText(l).width; if (w > maxw) window.QA.push({ t: +t.toFixed(2), what, width: Math.round(w), max: maxw }) } }
async function loadFonts() {
  for (const f of ['900 60px "Noto Kufi Arabic"', '700 40px "Noto Kufi Arabic"', '400 40px "Noto Kufi Arabic"', '700 40px "Noto Naskh Arabic"', '400 40px "Noto Naskh Arabic"']) await document.fonts.load(f, 'ابجد');
}
// subtitle lines for time t
function subLines(ctx, t, maxw, size, font) {
  const p = phraseIdx(t); ctx.font = `700 ${size}px ${font}`; ctx.direction = 'rtl';
  const lines = wrapAr(ctx, PHRT[p], maxw); qaCheck(ctx, lines, maxw + 20, t, 'subtitle'); return { p, lt: t - PT[p], lines };
}
