"""Roles. A project folder holds: idea.json (you write it), script.json (vf-script/1), artifacts/<role>.json (written here), render/ (vf.py produce --out-dir <project>)."""
import json, os, hashlib, glob, re
from .. import writers, showrunner

PHASES = {"pre": ["idea", "writers", "character_design", "character_fidelity", "voice_lead", "storyboard", "planner"], "prod": ["animator", "camera", "lighting", "sound"], "post": ["editor", "effects_color", "music"], "release": ["publisher", "analyst"]}
# hand-offs: a role's artifact records the content hash of each upstream artifact it was built from. Re-run an upstream role and every downstream artifact goes stale.
NEEDS = {"writers": ["idea"], "character_design": ["writers"], "character_fidelity": ["character_design"], "voice_lead": ["writers"], "storyboard": ["writers", "character_design"],
         "planner": ["storyboard", "voice_lead", "character_fidelity"], "animator": ["planner"], "camera": ["animator"], "lighting": ["camera"], "sound": ["animator"],
         "editor": ["sound", "lighting"], "effects_color": ["editor"], "music": ["editor"], "publisher": ["music", "effects_color"], "analyst": ["publisher"]}
ROLES = {  # key: (arabic title, phase, repo owner, status)
 "director": ("المخرج", "all", "core/org/gates.py (signs every gate into signoff.json); core/cinema/director.py (coverage)", "module"),
 "idea": ("صاحب الفكرة والباحث", "pre", "core/org/roles.py:idea  (reads idea.json)", "module"),
 "writers": ("كاتب السيناريو", "pre", "core/writers", "module"),
 "character_design": ("مصمم الشخصيات", "pre", "core/org/roles.py:character_design + stories/cast/cast.json", "module"),
 "character_fidelity": ("فحص الهوية والنمط (ضمن مصمم الشخصيات)", "pre", "core/org/fidelity.py (default cast lock + side-by-side review) + qa/fidelity_sheet.py", "module"),
 "voice_lead": ("مسؤول صوت ما قبل الإنتاج", "pre", "core/writers/voices.py (`vf.py write voices`) + voice profile check", "module"),
 "storyboard": ("رسام الستوري بورد", "pre", "core/org/roles.py:storyboard (shot per line from the director/camera)", "module"),
 "planner": ("المخطط ومدير الإنتاج", "pre", "core/showrunner.py (length, pauses, notes) + gates", "module"),
 "animator": ("المحرّك والأنيميتر", "prod", "styles/stickman3d (rig, poses, expressions)", "module"),
 "camera": ("مدير الكاميرا والحركة", "prod", "core/cinema/camera.py", "module"),
 "lighting": ("مسؤول الإضاءة", "prod", "core/cinema/set_dept.py + core/org/roles.py:lighting (light plan audit)", "module"),
 "sound": ("مسؤول الصوت", "prod", "audio/mix.py (mix, ducking, loudness)", "module"),
 "editor": ("المونتير", "post", "core/org/roles.py:editor (pace and cut report)", "module"),
 "effects_color": ("مسؤول المؤثرات والتلوين", "post", "core/org/roles.py:effects_color (palette and grade plan; look rules in docs/LOOK.md)", "module"),
 "music": ("مسؤول الصوت والموسيقى", "post", "core/org/roles.py:music (cue sheet; no audio generated)", "module"),
 "publisher": ("الناشر", "post", "core/org/roles.py:publisher (package manifest only)", "stub: never touches an account"),
 "analyst": ("المحلل", "post", "core/org/roles.py:analyst (verdict.json validated; metrics come from a person)", "stub: no platform analytics access"),
}
def _load(p): return json.load(open(p, encoding="utf-8"))
def _content(art): return json.dumps({k: v for k, v in art.items() if k != "at"}, sort_keys=True, ensure_ascii=False)
def art_hash(proj, role):
    p = f"{proj}/artifacts/{role}.json"
    return hashlib.sha256(_content(json.load(open(p, encoding="utf-8"))).encode()).hexdigest()[:16] if os.path.exists(p) else None
def _w(proj, role, art):
    import datetime
    os.makedirs(f"{proj}/artifacts", exist_ok=True); art = dict(art, role=role, upstream={u: art_hash(proj, u) for u in NEEDS.get(role, [])}); p = f"{proj}/artifacts/{role}.json"
    old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
    if old is not None and _content(old) == _content(art): return old        # unchanged re-run keeps the file (and its time) byte-identical
    art["at"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds"); json.dump(art, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return art
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def _script(proj): return _load(f"{proj}/script.json")
def _issue(level, code, msg): return {"level": level, "code": code, "msg": msg}
def _fin(issues, **kw): return dict(ok=not any(i["level"] == "error" for i in issues), issues=issues, **kw)

PLACEHOLDERS = ("What the video is about", "Who watches and why", "The one idea and the change", "A factual claim the video makes", "What could offend or mislead", "Ask the user; record the answer here", "URL or book;")
def idea(proj):
    """Contract idea.json: {topic, audience, premise, claims:[{text, source | invented:true}], risks:[str], red_lines:[str]}"""
    p = f"{proj}/idea.json"; I = []
    if not os.path.exists(p): return _w(proj, "idea", _fin([_issue("error", "missing", "idea.json not found (copy stories/scripts/template.idea.json)")]))
    d = _load(p)
    for k in ("topic", "audience", "premise"):
        if not str(d.get(k, "")).strip(): I.append(_issue("error", "field", f"{k} is required"))
    for k, v in d.items():
        if "_guide" in k or any(m in json.dumps(v, ensure_ascii=False) for m in PLACEHOLDERS): I.append(_issue("error", "placeholder", f"idea.json '{k}' still holds template text; write the real content"))
    fiction = (_script(proj).get("fiction") if os.path.exists(f"{proj}/script.json") else None)
    for i, c in enumerate(d.get("claims") or []):
        if not (c.get("source") or c.get("invented")): I.append(_issue("error" if fiction is False else "warn", "claim_source", f"claims[{i}] needs a source, or invented:true for fiction"))
    if not d.get("red_lines"): I.append(_issue("warn", "red_lines", "no red lines recorded; ask the user what is off limits"))
    return _w(proj, "idea", _fin(I))

def character_design(proj):
    s = _script(proj); st = writers.compile_story(s); I = []; sheet = {}; tops = {}
    for cid, c in s["characters"].items():
        cast = st["cast"].get(cid, {}); v = c.get("voice") or {}
        for k in ("gender", "age", "style"):
            if not v.get(k): I.append(_issue("error", "voice_profile", f"{cid}.voice.{k} missing (voice lead needs it to cast a voice)"))
        top = cast.get("top"); tops.setdefault(top, []).append(cid)
        sheet[cid] = {"role": c.get("role"), "want": c.get("want"), "flaw": c.get("flaw"), "colors": {k: cast.get(k) for k in ("color", "top", "legs", "tie") if cast.get(k)}, "outfit": cast.get("outfit"), "voice": v, "from_library": bool(c.get("cast_ref"))}
    for t, ids in tops.items():
        if t and len(ids) > 1: I.append(_issue("warn", "same_color", f"{ids} share the same top colour; silhouettes will blur on screen"))
    styles = [(c["voice"].get("style") or "").strip() for c in sheet.values()]
    if len(set(styles)) < len(styles): I.append(_issue("error", "same_voice", "two characters have the same voice style"))
    if len(sheet) > 3: I.append(_issue("warn", "cast_size", "more than 3 characters in 60-90 s is hard to follow"))
    return _w(proj, "character_design", _fin(I, characters=sheet))

def voice_lead(proj):
    s = _script(proj); rows = writers.voices.voice_sheet(s)
    return _w(proj, "voice_lead", _fin([], lines=len(rows) if hasattr(rows, "__len__") else None, note="one WAV per line, named by `vf.py write voices`"))

def _directed(proj, durations=None):
    res = showrunner.run(_script(proj), durations, (60, 90)); return res.pop("story", None), res

def storyboard(proj):
    s = _script(proj); story, res = _directed(proj); rows = []; i = 0
    for sc in s["scenes"]:
        for l in sc["lines"]:
            b = story["beats"][i]; cam = b["visual"]["camera"]
            rows.append({"line": i + 1, "scene": sc["id"], "place": sc.get("place"), "speaker": l["speaker"], "text": l["text"], "action": l.get("action"), "subtext": l.get("subtext"), "mood": l.get("mood"), "shot": cam.get("shot"), "cuts": [c.get("shot") for c in cam.get("cuts", [])]}); i += 1
    I = [_issue("warn" if n["level"] == "note" else "error", n["code"], n["msg"]) for n in res["notes"] if n["level"] in ("blocker", "error") and n["code"] not in ("too_long", "too_short")]
    return _w(proj, "storyboard", _fin(I, frames=rows))

def lighting(proj):
    s = _script(proj); sc = [{"scene": x["id"], "light": x.get("light"), "world": x.get("world"), "place": x.get("place")} for x in s["scenes"]]; I = []
    if len({x["light"] for x in sc}) == 1 and len(sc) > 3: I.append(_issue("warn", "flat_light", "every scene has the same light; vary it with the emotional arc"))
    for a, b in zip(sc, sc[1:]):
        if a["place"] == b["place"] and a["light"] != b["light"]: I.append(_issue("warn", "light_jump", f"{a['scene']}->{b['scene']}: same place, light changes"))
    return _w(proj, "lighting", _fin(I, plan=sc))

def editor(proj):
    story, res = _directed(proj); n = res.get("setups") or 0; L = res.get("length") or 0; avg = L / max(1, n); I = []
    if avg > 4.5: I.append(_issue("warn", "slow_cutting", f"average {avg:.1f}s per setup; add cut-ins or reaction shots"))
    if avg < 1.3: I.append(_issue("warn", "frantic_cutting", f"average {avg:.1f}s per setup; hold longer"))
    return _w(proj, "editor", _fin(I, setups=n, length_s=L, avg_setup_s=round(avg, 2), timing_source=res.get("timing_source")))

def effects_color(proj):
    s = _script(proj); st = writers.compile_story(s); pal = {c: {k: v for k, v in x.items() if k in ("color", "top", "legs", "tie") and isinstance(v, str)} for c, x in st["cast"].items()}
    arc = st.get("arc") or {}; return _w(proj, "effects_color", _fin([], look=st.get("look"), palette=pal, grade_plan={"pain": "cool, low saturation", "turn": "neutral", "hope": "warm"}, arc=arc, note="plan only; the renderer applies docs/LOOK.md. No post filters are added automatically."))

def music(proj):
    s = _script(proj); cues = []; i = 0
    for sc in s["scenes"]:
        ms = [l.get("mood") for l in sc["lines"]]; cues.append({"scene": sc["id"], "role": sc["role"], "from_line": i + 1, "to_line": i + len(ms), "moods": ms, "energy": {"hook": "low", "setup": "low", "conflict": "rising", "turn": "peak", "resolution": "falling", "closing": "low"}.get(sc["role"], "low"), "note": "duck under speech; no lyrics"}); i += len(ms)
    return _w(proj, "music", _fin([], cues=cues, note="cue sheet only; audio/mix.py builds the bed. Pick a track only from licensed or user-supplied files."))

def publisher(proj):
    from . import gates
    s = _script(proj); out = glob.glob(f"{proj}/render/*.mp4")
    if not gates._signed(proj, "approval"): return _w(proj, "publisher", _fin([_issue("error", "approval_missing", "the approval gate is not signed (or went stale): nothing is packaged for release until the human signs it")], executed=False, contract_only=True))
    return _w(proj, "publisher", _fin([], executed=False, contract_only=True, manifest={"title": s.get("title"), "logline": s.get("logline"), "files": out, "lang": s.get("lang"), "fiction": s.get("fiction")}, note="Package only. Never logs in, uploads or posts; a person publishes."))

VERDICTS = ("keep", "revise", "retire")
def analyst(proj):
    """Contract verdict.json: {video, verdict: keep|revise|retire, metrics:{...} (supplied by a person), lessons:[str], next_idea:{topic, why}}. The loop: next_idea becomes the next idea.json."""
    p = f"{proj}/verdict.json"; I = []
    if not os.path.exists(p): return _w(proj, "analyst", _fin([_issue("warn", "no_verdict", "verdict.json not written yet")], contract_only=True))
    d = _load(p)
    if d.get("verdict") not in VERDICTS: I.append(_issue("error", "verdict", f"verdict must be one of {VERDICTS}"))
    if not d.get("lessons"): I.append(_issue("error", "lessons", "at least one lesson"))
    ni = d.get("next_idea") or {}
    if not (ni.get("topic") and ni.get("why")): I.append(_issue("error", "next_idea", "next_idea needs topic and why: the verdict feeds the next idea"))
    if art_hash(proj, "publisher") is None: I.append(_issue("error", "no_publisher", "publisher step not done: the verdict follows the release hand-off"))
    art = _w(proj, "analyst", _fin(I, contract_only=True))
    if art["ok"]: json.dump({"topic": ni["topic"], "audience": d.get("audience", ""), "premise": ni["why"], "claims": [], "risks": [], "red_lines": d.get("red_lines", []), "from_verdict": d.get("video")}, open(f"{proj}/next_idea.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return art

def writers_role(proj):
    s = _script(proj); iss = writers.check.validate(s); I = [_issue("error" if i["level"] == "error" else "warn", i["code"], i["msg"]) for i in iss]
    return _w(proj, "writers", _fin(I, script_sha=sha(f"{proj}/script.json")))

def character_fidelity(proj):
    from . import fidelity, style
    if style.declared(proj):
        I = [_issue(l, c, m) for l, c, m in style.check(proj)]
        return _w(proj, "character_fidelity", _fin(I, style="modern_stickman", sheet_sha=style.record().get("sheet_sha")))
    I = [_issue(l, c, m) for l, c, m in fidelity.check(proj)]
    try: cs = fidelity.cast_sha(proj)
    except Exception: cs = None
    return _w(proj, "character_fidelity", _fin(I, cast_sha=cs, default_cast=fidelity.default_cast().get("default")))

def planner(proj):
    story, res = _directed(proj); I = [_issue("error", n["code"], n["msg"]) for n in res["notes"] if n["level"] in ("blocker", "error") and n["code"] not in ("too_long", "too_short")]
    return _w(proj, "planner", _fin(I, status=res.get("status"), length_s=res.get("length"), setups=res.get("setups")))

def animator(proj):
    from .. import validate as VAL
    story = writers.compile_story(_script(proj)); errs = VAL.check(story, "stickman3d"); I = [_issue("error", "story_invalid", e) for e in errs]
    return _w(proj, "animator", _fin(I, characters=sorted(story["cast"]), beats=len(story.get("beats") or []), look=story.get("look")))

def camera(proj):
    from .. import cinema
    story = writers.compile_story(_script(proj)); I = []
    try: st, rep = cinema.direct(story); w = rep.get("warnings") or []
    except Exception as e: return _w(proj, "camera", _fin([_issue("error", "cinema", f"cinema crew failed: {e}")]))
    I += [_issue("warn", "cinema_warning", str(x)) for x in w]
    return _w(proj, "camera", _fin(I, min_separation_m=rep.get("min_separation_m"), warnings=len(w)))

def sound(proj):
    q = glob.glob(f"{proj}/render/*_qa.json"); I = []
    if not q: return _w(proj, "sound", _fin([_issue("error", "no_render", "no QA file: render first (vf.py produce --script <project>/script.json --out-dir <project>)")]))
    d = _load(q[0])
    if not d.get("automated_pass"): I.append(_issue("error", "qa", "automated QA did not pass"))
    return _w(proj, "sound", _fin(I, loudness_lufs=d.get("loudness_LUFS"), true_peak_dbfs=d.get("true_peak_dBFS"), voice_lag_ms=d.get("voice_lag_ms"), qa_sha=sha(q[0])))

RUNNERS = {"idea": idea, "writers": writers_role, "character_fidelity": character_fidelity, "planner": planner, "animator": animator, "camera": camera, "sound": sound, "character_design": character_design, "voice_lead": voice_lead, "storyboard": storyboard, "lighting": lighting, "editor": editor, "effects_color": effects_color, "music": music, "publisher": publisher, "analyst": analyst}
def run_role(proj, role):
    if role not in RUNNERS: raise KeyError(f"no runnable artifact for {role}; runnable: {sorted(RUNNERS)}")
    return RUNNERS[role](proj)
