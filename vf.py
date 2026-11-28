#!/usr/bin/env python3
"""Video Factory CLI.
  python3 vf.py doctor
  python3 vf.py render --story stories/mira.json --style documentary --voice my.wav --out build/mira_doc
  python3 vf.py render --story stories/demo_transit.json --style infographic --placeholder-voice --out build/demo
Options: --fps 24  --frames A:B (partial render for previews)  --jobs 2 (parallel Chrome processes)
"""
import argparse, json, os, shutil, subprocess, sys, glob, time, copy
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from audio import timing, placeholder, mix
from qa import qa as QA
from core import validate as VAL, lint as LINT, autostage as AUTO, visual_audit as VISUAL_AUDIT
from core.director import resolve_style, resolve_scene_styles
STYLES = ["documentary", "infographic", "news", "stick", "spatial3d", "stickman3d"]
STYLE_CHOICES = STYLES + ["auto"]
# export presets: final size, video crf/bitrate cap, loudness target (LUFS). Rendering is always 720x1280; larger sizes are upscaled with lanczos (honest: no extra detail).
PLATFORMS = {"generic": dict(size=None, crf=24, maxrate="4M", lufs=-16), "tiktok": dict(size="1080x1920", crf=20, maxrate="9M", lufs=-14), "reels": dict(size="1080x1920", crf=20, maxrate="9M", lufs=-14), "shorts": dict(size="1080x1920", crf=20, maxrate="9M", lufs=-14)}

def sh(cmd, **k): return subprocess.run(cmd, check=True, **k)

def doctor():
    ok = True
    for name, cmd in [("node", ["node", "-v"]), ("ffmpeg", ["ffmpeg", "-version"]), ("chrome", [os.environ.get("CHROME_BIN", "google-chrome"), "--version"])]:
        try: print(name, subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()[0])
        except Exception as e: print(name, "MISSING", e); ok = False
    try:
        import numpy, scipy; print("numpy", numpy.__version__, "scipy", scipy.__version__)
    except Exception as e: print("python deps MISSING (pip install -r requirements.txt)"); ok = False
    return 0 if ok else 1

def resolve_render_plan(story, requested):
    default_style, plan = resolve_scene_styles(story, requested)
    for scene, selected in zip(story.get("scenes") or [], plan):
        scene["visual_language"] = selected
    styles = list(dict.fromkeys(plan))
    output_style = styles[0] if len(styles) == 1 else "hybrid"
    return default_style, styles, output_style


def page_html(work, story, styles, default_style):
    fonts = os.path.join(ROOT, "fonts")
    ff = ""
    for fam, w, f in [("Noto Kufi Arabic", 900, "NotoKufiArabic-Black.ttf"), ("Noto Kufi Arabic", 700, "NotoKufiArabic-Bold.ttf"), ("Noto Kufi Arabic", 400, "NotoKufiArabic-Regular.ttf"), ("Noto Naskh Arabic", 700, "NotoNaskhArabic-Bold.ttf"), ("Noto Naskh Arabic", 400, "NotoNaskhArabic-Regular.ttf")]:
        ff += f'@font-face{{font-family:"{fam}";font-weight:{w};src:url("file://{fonts}/{f}")}}\\n'
    s = lambda p: f'<script src="file://{p}"></script>'
    need_gl = "documentary" in styles
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{ff}html,body{{margin:0;background:#000}}canvas{{display:block}}#c_doc{{position:absolute;left:-10000px;top:0}}</style></head><body><canvas id="c" width="720" height="1280"></canvas>'
    if need_gl:
        html += '<canvas id="c_doc" width="720" height="1280"></canvas>'
    html += s(f"{work}/story.js") + s(f"{work}/timing.js") + s(f"{ROOT}/core/common.js")
    if need_gl:
        html += s(f"{ROOT}/core/gl3d.js")
    html += s(f"{ROOT}/core/engine.js")
    html += '<script>window.VF_DEFAULT_STYLE=' + json.dumps(default_style) + ';window.VF_RENDERERS={};</script>'
    for name in styles:
        for lib in sorted(glob.glob(f"{ROOT}/styles/{name}/lib*.js")) + [f"{ROOT}/styles/{name}/rig.js", f"{ROOT}/styles/{name}/props.js", f"{ROOT}/styles/{name}/worlds.js"]:
            if os.path.exists(lib): html += s(lib)
        html += s(f"{ROOT}/styles/{name}/style.js")
    names_json = json.dumps(styles)
    html += '<script>window.STYLE={async init(){const names=' + names_json + ';for(const name of names){const r=window.VF_RENDERERS[name];if(!r)throw new Error("renderer not loaded: "+name);await r.init()}},render(t){const sc=SC[shotIdx(t)],name=visualLanguageOf(sc),r=window.VF_RENDERERS[name];if(!r)throw new Error("renderer not loaded for scene: "+name);r.render(t);if(name==="documentary"){const out=document.getElementById("c").getContext("2d");out.clearRect(0,0,W,H);out.drawImage(document.getElementById("c_doc"),0,0,W,H)}}};window.ready=(async()=>{await loadFonts();await STYLE.init();return true})();function render(t){STYLE.render(t);const sc=SC[shotIdx(t)];if(STORY.progress_bar&&!["stick","stickman3d"].includes(visualLanguageOf(sc))){const g=document.getElementById("c").getContext("2d");if(g){g.fillStyle="rgba(255,255,255,.18)";g.fillRect(40,14,W-80,5);g.fillStyle="#e8303c";g.fillRect(40,14,(W-80)*clamp(t/DUR),5)}}}</script></body></html>'
    open(f"{work}/page.html", "w").write(html)

def render_frames(work, frames, fps, dur, jobs, rng):
    total = int(round(dur * fps)); a, b = rng if rng else (0, total)
    b = min(b, total); chunks = []; n = b - a
    for j in range(jobs):
        s = a + n * j // jobs; e = a + n * (j + 1) // jobs
        if e > s: chunks.append((s, e))
    procs = [subprocess.Popen(["node", f"{ROOT}/core/cdp.mjs", f"{work}/page.html", frames, str(fps), str(dur), str(s), str(e), "1"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for s, e in chunks]
    for p in procs:
        out = p.communicate()[0]
        if p.returncode: print(out); raise SystemExit("render failed")
    return b - a

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("doctor")
    va = sub.add_parser("visual-audit", help="audit visual-direction structure; does not judge emotional meaning"); va.add_argument("--story", required=True)
    lt = sub.add_parser("lint"); lt.add_argument("--story", required=True); lt.add_argument("--style", choices=STYLE_CHOICES, required=True); lt.add_argument("--platform", choices=list(PLATFORMS), default="tiktok")
    dr = sub.add_parser("draft", help="draft a stick story JSON from plain text lines (rule based starting point)"); dr.add_argument("--text", required=True); dr.add_argument("--out", required=True); dr.add_argument("--template", choices=["dialogue", "listicle", "before_after"], default="dialogue"); dr.add_argument("--cta", help="red second line on the end card"); dr.add_argument("--name", default="draft_story")
    vv = sub.add_parser("validate"); vv.add_argument("--story", required=True); vv.add_argument("--style", choices=STYLE_CHOICES, required=True)
    r = sub.add_parser("render"); r.add_argument("--story", required=True); r.add_argument("--style", choices=STYLE_CHOICES, required=True)
    r.add_argument("--voice"); r.add_argument("--placeholder-voice", action="store_true"); r.add_argument("--out", required=True)
    r.add_argument("--fps", type=int, default=24); r.add_argument("--frames"); r.add_argument("--jobs", type=int, default=2)
    r.add_argument("--platform", choices=list(PLATFORMS), default="generic", help="export preset (size, quality, loudness)"); r.add_argument("--music", help="optional music WAV/MP3, looped and ducked under the voice (you must have the rights)")
    r.add_argument("--crf", type=int, default=None); r.add_argument("--resume", action="store_true", help="keep existing frames and render only missing ones (use after an interrupted run)")
    a = ap.parse_args()
    if a.cmd == "doctor": return doctor()
    if a.cmd == "visual-audit":
        report = VISUAL_AUDIT.inspect(json.load(open(a.story, encoding="utf-8")))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if report["issues"] else 0
    if a.cmd == "validate":
        story = json.load(open(a.story, encoding="utf-8"))
        try: default_style, render_styles, selected_style = resolve_render_plan(story, a.style)
        except ValueError as ex: raise SystemExit(str(ex))
        errs = VAL.check(story, selected_style)
        print("visual languages:", ", ".join(render_styles))
        print("OK" if not errs else "\n".join("ERROR: " + e for e in errs)); return 1 if errs else 0
    if a.cmd == "draft":
        st = AUTO.draft(open(a.text, encoding="utf-8").read(), a.template, a.cta, a.name); json.dump(st, open(a.out, "w"), ensure_ascii=False, indent=1)
        errs = VAL.check(st, "stick"); print("wrote", a.out, "| validate:", "OK" if not errs else errs); return 1 if errs else 0
    if a.cmd == "lint":
        story = json.load(open(a.story, encoding="utf-8"))
        try: default_style, render_styles, selected_style = resolve_render_plan(story, a.style)
        except ValueError as ex: raise SystemExit(str(ex))
        ws = LINT.check(story, selected_style, a.platform)
        print("visual languages:", ", ".join(render_styles))
        print("\n".join("WARN: " + x for x in ws) or "lint clean"); return 0
    if a.cmd != "render": ap.print_help(); return 1
    out = os.path.abspath(a.out); work = out + "/work"; frames = work + "/frames"
    if not a.resume: shutil.rmtree(work, ignore_errors=True)
    os.makedirs(frames, exist_ok=True)
    if a.resume: os.environ["VF_RESUME"] = "1"
    story = json.load(open(a.story, encoding="utf-8")); name = story.get("name", "video")
    try: default_style, render_styles, selected_style = resolve_render_plan(story, a.style)
    except ValueError as ex: raise SystemExit(str(ex))
    errs = VAL.check(story, selected_style)
    if errs: raise SystemExit("story invalid:\n" + "\n".join("  " + e for e in errs))
    PF = PLATFORMS[a.platform]; lint_w = LINT.check(story, selected_style, a.platform)
    print("visual languages:", ", ".join(render_styles))
    for x in lint_w: print("WARN:", x)
    # resolve asset paths to absolute file URLs
    for k, v in (story.get("assets") or {}).items():
        p = v if os.path.isabs(v) else os.path.join(ROOT, v) if os.path.exists(os.path.join(ROOT, v)) else os.path.join(os.path.dirname(os.path.abspath(a.story)), v)
        if not os.path.exists(p): raise SystemExit(f"asset not found: {v}")
        story["assets"][k] = "file://" + p
    # voice
    voice = os.path.join(work, "voice_in.wav")
    if a.voice: sh(["ffmpeg", "-y", "-loglevel", "error", "-i", a.voice, "-ac", "1", "-ar", "48000", voice])
    elif a.placeholder_voice:
        cast = story.get("cast") or {}; sp = [(b or {}).get("speaker") for b in (story.get("beats") or [])] or [None] * len(story["phrases"])
        placeholder.make(story["phrases"], voice, pitches=[(cast.get(s) or {}).get("voice_hz") or (260 if (cast.get(s) or {}).get("kind") == "child" else 120) if s else None for s in sp])
    else: raise SystemExit("give --voice file.wav or --placeholder-voice")
    vnorm = os.path.join(work, "voice_norm.wav"); mix.loudnorm_voice(voice, vnorm)
    t = timing.analyze(vnorm, story["phrases"], a.fps)
    if story.get("phrase_starts") and len(story["phrase_starts"]) == len(story["phrases"]): t["pt"] = story["phrase_starts"]; t["method"] = "manual (story.phrase_starts)"
    t["wt"] = timing.word_times(t, story["phrases"])
    if story.get("word_starts") and len(story["word_starts"]) == len(story["phrases"]): t["wt"] = story["word_starts"]
    json.dump(t, open(f"{work}/timing.json", "w"))
    timing.write_js(t, f"{work}/timing.js")
    open(f"{work}/story.js", "w").write("window.STORY=" + json.dumps(story, ensure_ascii=False) + ";")
    print(f"voice {t['dur']}s, phrase timing: {t['method']}")
    page_html(work, story, render_styles, default_style)
    rng = tuple(int(x) for x in a.frames.split(":")) if a.frames else None
    t0 = time.time(); n = render_frames(work, frames, a.fps, t["dur"], a.jobs, rng); print(f"rendered {n} frames in {time.time()-t0:.0f}s")
    # scene times for the audio cues
    st = copy.deepcopy(story)
    for i, sc in enumerate(st["scenes"]): sc["t0"] = 0 if i == 0 else t["pt"][sc["from"]]
    for i, sc in enumerate(st["scenes"]): sc["t1"] = st["scenes"][i + 1]["t0"] if i + 1 < len(st["scenes"]) else t["dur"]; sc["d"] = sc["t1"] - sc["t0"]
    final = f"{work}/audio_final.wav"; mix.build(st, t, vnorm, selected_style, final, work, music=a.music, lufs=PF['lufs'])
    mp4 = f"{out}/{name}_{selected_style}.mp4"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", f"{frames}/%05d.jpg", "-i", final] + (["-vf", "scale=" + PF["size"].replace("x", ":") + ":flags=lanczos"] if PF["size"] else []) + ["-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-crf", str(a.crf or PF["crf"]), "-maxrate", PF["maxrate"], "-bufsize", str(int(PF["maxrate"][:-1]) * 2) + "M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", mp4])
    if rng:
        print("partial render (preview), skipping QA:", mp4); return 0
    rep = QA.run(mp4, vnorm, frames, a.fps, f"{out}/{name}_{selected_style}_qa.json", selected_style, story["phrases"], t["pt"], t["dur"], PF["lufs"], a.platform, lint_w, render_styles=render_styles)
    QA.contact_sheet(mp4, f"{out}/{name}_{selected_style}_contact.png", t["dur"])
    print(json.dumps({k: rep[k] for k in ("loudness_LUFS", "true_peak_dBFS", "voice_lag_ms", "freeze_segments", "black_segments", "max_chars_per_sec", "automated_pass")}))
    print("wrote", mp4)
    return 0

if __name__ == "__main__": sys.exit(main())
