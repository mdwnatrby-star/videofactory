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

def _shipped_clean(story_path):
    """True when the story file is a tracked, unmodified file of this repo (shipped demos and CI renders). A new or edited story is not."""
    try:
        p = os.path.relpath(os.path.abspath(story_path), ROOT)
        if p.startswith(".."): return False
        if subprocess.run(["git", "ls-files", "--error-unmatch", p], cwd=ROOT, capture_output=True).returncode: return False
        return subprocess.run(["git", "diff", "--quiet", "HEAD", "--", p], cwd=ROOT).returncode == 0
    except Exception: return False

def doctor():
    ok = True
    for name, cmd in [("node", ["node", "-v"]), ("ffmpeg", ["ffmpeg", "-version"]), ("chrome", [os.environ.get("CHROME_BIN", "google-chrome"), "--version"])]:
        try: print(name, subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()[0])
        except Exception as e: print(name, "MISSING", e); ok = False
    try:
        import numpy, scipy; print("numpy", numpy.__version__, "scipy", scipy.__version__)
    except Exception as e: print("python deps MISSING (pip install -r requirements.txt)"); ok = False
    print("next: python3 vf.py org next --project <folder>  (the enforced production chain)")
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
    ci = sub.add_parser("cinema", help="run the cinema crew (set, continuity, director, camera) on a story and write the directed story + shot list"); ci.add_argument("--story", required=True); ci.add_argument("--out", required=True); ci.add_argument("--report")
    wr = sub.add_parser("write", help="writers' room: check a script (vf-script/1), compile it to a story, or list the voice lines to record. Output is JSON."); wr.add_argument("action", choices=["check", "compile", "voices"]); wr.add_argument("--script", required=True); wr.add_argument("--out")
    sr = sub.add_parser("showrun", help="run one round of the crew loop (writers, voices, cinema, notes back, producer length check); JSON report"); sr.add_argument("--script", required=True); sr.add_argument("--wavs", nargs="*", help="recorded line WAVs in order (real timing)"); sr.add_argument("--target", nargs=2, type=float, default=[60, 90]); sr.add_argument("--out-dir", required=True); sr.add_argument("--round", type=int, default=1)
    pr = sub.add_parser("produce", help="script -> check -> compile -> cinema crew -> render -> QA. Placeholder voice unless --wavs (one WAV per line, in order) is given"); pr.add_argument("--script", required=True); pr.add_argument("--out-dir", required=True); pr.add_argument("--wavs", nargs="*"); pr.add_argument("--frames", help="render only a frame range, for tests")
    sub.add_parser("selfcheck", help="one command: doctor, unit tests, example script check, and a 6-frame test render. Prints PASS or FAIL per step")
    og = sub.add_parser("org", help="production org chart: roles, gates, director sign-off (docs/ORG_CHART.md)"); og.add_argument("action", choices=["roles", "init", "run", "gate", "status", "check", "next", "review", "cast", "style"]); og.add_argument("--upto", default="all", choices=["lock", "production", "approval", "all"]); og.add_argument("--by", default=""); og.add_argument("--accept", nargs="*", default=[]); og.add_argument("--reject", nargs="*", default=[]); og.add_argument("--sheet-sha", nargs="*", default=[], help="sha256 prefixes of the user sheet files compared (printed by qa/fidelity_sheet.py)"); og.add_argument("--waiver-quote", default=""); og.add_argument("--quote", default="", help="the user's own words (cast lock)"); og.add_argument("--ids", nargs="*", default=[]); og.add_argument("--project"); og.add_argument("--script"); og.add_argument("--role"); og.add_argument("--gate", choices=["lock", "production", "approval"]); og.add_argument("--sign-by", help="name of the person or agent signing as director"); og.add_argument("--kind", default="agent", choices=["agent", "human"]); og.add_argument("--note", default=""); og.add_argument("--from-project", default="", help="init: start from the next_idea.json the analyst wrote in an earlier project (the loop)")
    cr = sub.add_parser("crew", help="machine-readable list of the departments (writers, set, continuity, director, camera): inputs, outputs, commands")
    vv = sub.add_parser("validate"); vv.add_argument("--story", required=True); vv.add_argument("--style", choices=STYLE_CHOICES, required=True)
    r = sub.add_parser("render"); r.add_argument("--project", help="org project folder (required for a full render of your own story)"); r.add_argument("--story", required=True); r.add_argument("--style", choices=STYLE_CHOICES, required=True)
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
    if a.cmd == "cinema":
        from core import cinema as CIN
        st, rep = CIN.direct(json.load(open(a.story, encoding="utf-8"))); st.pop("cinema_applied", None)
        json.dump(st, open(a.out, "w"), ensure_ascii=False, indent=1)
        if a.report: open(a.report, "w", encoding="utf-8").write(CIN.shot_list_md(st, rep))
        print("wrote", a.out, "| min separation", rep.get("min_separation_m"), "m | warnings:", rep["warnings"] or "none"); return 0
    if a.cmd == "showrun":
        from core import showrunner as SR, voices_assemble as VA
        sc = json.load(open(a.script, encoding="utf-8")); os.makedirs(a.out_dir, exist_ok=True); durs = None
        if a.wavs:
            import wave; durs = [wave.open(w).getnframes() / wave.open(w).getframerate() for w in a.wavs]
        res = SR.run(sc, durs, tuple(a.target), None, a.round); story = res.pop("story", None)
        if story is not None:
            json.dump(story, open(f"{a.out_dir}/story.directed.json", "w"), ensure_ascii=False, indent=1)
            if a.wavs: res["voice_track"] = VA.assemble(a.wavs, f"{a.out_dir}/voice.wav", res["pauses"]["gap"], res["pauses"]["lead"], res["pauses"]["tail"])
        json.dump(res, open(f"{a.out_dir}/round{a.round}.json", "w"), ensure_ascii=False, indent=1)
        print(json.dumps({k: res[k] for k in res if k not in ("notes",)}, ensure_ascii=False)); [print(f"[{n['level']}] {n['from']} -> {n['to']} {n['code']}: {n['msg']} | {n['suggest']}") for n in res["notes"]]
        return 0 if res["status"] == "ready" else 2
    if a.cmd == "selfcheck":
        steps = [("doctor", [sys.executable, "vf.py", "doctor"]), ("unit tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests"]),
                 ("example script check", [sys.executable, "vf.py", "write", "check", "--script", "stories/scripts/firaq_bisabab_alab.script.json"]),
                 ("test render (6 frames)", [sys.executable, "vf.py", "produce", "--script", "stories/scripts/firaq_bisabab_alab.script.json", "--out-dir", "build/selfcheck", "--frames", "0:6"])]
        bad = 0
        for name, cmd in steps:
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT); ok = r.returncode == 0; bad += not ok
            print(("PASS " if ok else "FAIL ") + name)
            if not ok: print((r.stdout + r.stderr)[-1500:])
        print("SELFCHECK " + ("PASS: ready to produce" if not bad else "FAIL: fix the step above, then rerun")); return 1 if bad else 0
    if a.cmd == "produce":
        from core import writers as WR, showrunner as SR, voices_assemble as VA
        if not a.frames:                      # a full render needs the chain up to the lock gate (partial --frames previews are never deliverable)
            from core.org import chain as CH
            ok, msg = CH.require(a.out_dir, "lock")
            if not ok: print(msg); return 3
        from core.org import style as _ST
        if _ST.declared(a.out_dir) and not a.frames and not a.wavs:      # Modern Stickman project: the story renderer, voices from <project>/voice/NN.wav
            os.makedirs(a.out_dir + "/render", exist_ok=True); nm = json.load(open(a.script, encoding="utf-8")).get("name", "video")
            return subprocess.call([sys.executable, "modern_stickman/story.py", "--project", a.out_dir, "--out", f"{a.out_dir}/render/{nm}.mp4"])
        sc = json.load(open(a.script, encoding="utf-8")); issues = WR.check.validate(sc)
        if WR.check.errors(issues): print(json.dumps({"ok": False, "issues": issues}, ensure_ascii=False, indent=1)); return 1
        if os.path.basename(a.script).startswith(("firaq_", "template")): print("NOTE reference example: this ships with the repo. It is NOT your own work; do not deliver it as a sample.")
        os.makedirs(a.out_dir, exist_ok=True); story_path = f"{a.out_dir}/story.json"
        for i in issues: print(f"WARN {i['code']} {i['path']}: {i['msg']}")
        if a.wavs:
            import wave; durs = []
            for w in a.wavs:
                with wave.open(w) as f: durs.append(f.getnframes() / f.getframerate())
            res = SR.run(sc, durs, (60, 90)); story = res.pop("story"); voice = f"{a.out_dir}/voice.wav"; VA.assemble(a.wavs, voice, res["pauses"]["gap"], res["pauses"]["lead"], res["pauses"]["tail"]); story["cinema_applied"] = True
            json.dump(res, open(f"{a.out_dir}/round1.json", "w"), ensure_ascii=False, indent=1); [print(f"NOTE [{n['level']}] {n['from']}->{n['to']} {n['code']}: {n['msg']}") for n in res["notes"]]
            voice_args = ["--voice", voice]
        else:
            story = WR.compile_story(sc); voice_args = ["--placeholder-voice"]; print("NOTE placeholder voice (tone, not speech): record the lines with `vf.py write voices`, then pass --wavs")
        json.dump(story, open(story_path, "w"), ensure_ascii=False, indent=1)
        cmd = [sys.executable, "vf.py", "render", "--story", story_path, "--style", "stickman3d", "--out", a.out_dir + "/render", "--project", a.out_dir] + voice_args + (["--frames", a.frames] if a.frames else [])
        return subprocess.run(cmd, cwd=ROOT).returncode
    if a.cmd == "org":
        from core import org
        if a.action == "roles":
            print(json.dumps({"phases": org.PHASES, "gates": org.GATES, "roles": {k: {"title": t, "phase": ph, "owner": o, "status": st} for k, (t, ph, o, st) in org.ROLES.items()}}, ensure_ascii=False, indent=1)); return 0
        if a.action == "style":
            from core.org import style as ST
            if a.quote: print(json.dumps(ST.approve(a.quote, a.by), ensure_ascii=False, indent=1)); return 0
            if a.project: iss = ST.check(a.project); [print(f"{l.upper()} {c}: {m}") for l, c, m in iss]; print("style gate:", "OK" if not iss else "BLOCKED"); return 0 if not iss else 1
            print(json.dumps(ST.record(), ensure_ascii=False, indent=1)); return 0
        if a.action == "cast":
            from core.org import fidelity as FI
            if a.quote: d = FI.lock_default(a.ids or FI.default_cast()["default"], a.quote, "set with vf.py org cast"); print(json.dumps(d, ensure_ascii=False, indent=1)); return 0
            print(json.dumps(FI.default_cast(), ensure_ascii=False, indent=1)); return 0
        if not a.project: print("--project is required"); return 1
        if a.action in ("check", "next"):
            from core.org import chain as CH
            r = CH.check(a.project, a.upto)
            if a.action == "next":
                print("chain complete" if r["passed"] else f"NEXT STEP: {r['next']}  ->  {CH.AR.get(r['next'], '')}  ->  {r['next_hint']}")
                print("  " + CH.AR["director"])
                for s in r["steps"]: print(f"  [{'OK ' if s['state'] == 'ok' else 'NO '}] {s['kind']:4} {s['step']:18} {CH.AR.get(s['step'], ''):34} {s['state']} {s['why']}")
                import os as _o; nx = _o.path.exists(a.project + "/next_idea.json")
                if r["passed"] or r["steps"][-1]["step"] == "analyst": print(f"  [{'OK ' if nx else 'NO '}] loop {'next_idea.json':18} {CH.AR['loop']}  " + ("next_idea.json written: start the next project with `vf.py org init --project NEW --from-project " + a.project + "`" if nx else "write verdict.json (analyst role) and it is produced"))
                print("  " + CH.proof())
                return 0 if r["passed"] else 2
            print(json.dumps(r, ensure_ascii=False, indent=1)); return 0 if r["passed"] else 2
        if a.action == "review":
            from core.org import fidelity as FI
            if not a.by: print("--by NAME is required: the person or agent who really looked at the side-by-side image"); return 1
            try: r = FI.review(a.project, a.by, a.kind, {**{i: "accept" for i in a.accept}, **{i: "reject" for i in a.reject}}, a.sheet_sha, a.note, a.waiver_quote)
            except ValueError as ex: print(str(ex)); return 1
            print(json.dumps(r, ensure_ascii=False, indent=1)); return 0
        if a.action == "init":
            os.makedirs(a.project, exist_ok=True); shutil.copy(a.script or "stories/scripts/template_modern.script.json", a.project + "/script.json")
            if a.from_project and os.path.exists(a.from_project + "/next_idea.json") and not os.path.exists(a.project + "/idea.json"): shutil.copy(a.from_project + "/next_idea.json", a.project + "/idea.json")
            if not os.path.exists(a.project + "/idea.json"): shutil.copy("stories/scripts/template.idea.json", a.project + "/idea.json")
            print("CAST STEP: choose NEW characters and places for this story (docs/START_HERE.md, step 3). The template ids CHANGE_ME_* and the old ink look are rejected by the lock gate.")
            print(f"project ready: {a.project} (edit idea.json and script.json, then `vf.py org gate --project {a.project} --gate lock`)"); return 0
        if a.action == "run": print(json.dumps(org.run_role(a.project, a.role), ensure_ascii=False, indent=1)); return 0
        if a.action == "status": print(json.dumps(org.status(a.project), indent=1)); return 0
        r = org.gate(a.project, a.gate, a.sign_by, a.kind, a.note); print(json.dumps(r, ensure_ascii=False, indent=1)); return 0 if r["passed"] and (not a.sign_by or r["signed"]) else 2
    if a.cmd == "crew":
        from core import crew as CREW
        print(json.dumps(CREW.CREW, ensure_ascii=False, indent=1)); return 0
    if a.cmd == "write":
        from core import writers as WR
        sc = json.load(open(a.script, encoding="utf-8")); issues = WR.check.validate(sc); bad = WR.check.errors(issues)
        if a.action == "check":
            print(json.dumps({"ok": not bad, "errors": len(bad), "warnings": len(issues) - len(bad), "issues": issues}, ensure_ascii=False, indent=1)); return 1 if bad else 0
        if bad:
            print(json.dumps({"ok": False, "issues": issues}, ensure_ascii=False, indent=1)); return 1
        res = WR.compile_story(sc) if a.action == "compile" else WR.voice_sheet(sc)
        txt = json.dumps(res, ensure_ascii=False, indent=1)
        if a.out: open(a.out, "w", encoding="utf-8").write(txt); print(json.dumps({"ok": True, "wrote": a.out}))
        else: print(txt)
        return 0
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
    if not a.frames and not a.project and not _shipped_clean(a.story):
        print("BLOCKED: a full render of your own story must run inside an org project whose chain is complete up to the lock gate.\nUse `python3 vf.py produce --script <project>/script.json --out-dir <project>` (see `python3 vf.py org next --project <project>`), or pass --project. Previews: add --frames A:B."); return 3
    if not a.frames and a.project:
        from core.org import chain as CH
        ok, msg = CH.require(a.project, "lock")
        if not ok: print(msg); return 3
    out = os.path.abspath(a.out); work = out + "/work"; frames = work + "/frames"
    if not a.resume: shutil.rmtree(work, ignore_errors=True)
    os.makedirs(frames, exist_ok=True)
    if a.resume: os.environ["VF_RESUME"] = "1"
    story = json.load(open(a.story, encoding="utf-8")); name = story.get("name", "video")
    if story.get("cinema") and not story.get("cinema_applied"):
        from core import cinema as CIN
        story, _rep = CIN.direct(story); story["cinema_applied"] = True; print("cinema crew applied:", "; ".join(_rep["warnings"]) or "no warnings")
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
