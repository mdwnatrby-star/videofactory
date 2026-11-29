"""Three gates. A gate passes only when its checks pass; the director's sign-off is then recorded in <project>/signoff.json with the hash of every file
it covered. If a covered file changes afterwards, the sign-off is stale and later gates refuse. Signing never edits a file other than signoff.json."""
import json, os, glob, datetime
from . import roles as R
PRE = ["idea", "writers", "character_design", "character_fidelity", "voice_lead", "storyboard", "planner"]; PROD = ["animator", "camera", "lighting", "sound"]; POST = ["editor", "effects_color", "music"]; RELEASE = ["publisher", "analyst"]

GATES = {"lock": {"after": "pre-production", "needs": ["idea", "writers", "character_design", "character_fidelity", "voice_lead", "storyboard", "planner"], "sign_kind": ("agent", "human")},
         "production": {"after": "production", "needs": ["lock signed", "animator", "camera", "lighting", "sound", "render", "qa", "crew_round"], "sign_kind": ("agent", "human")},
         "approval": {"after": "post-production", "needs": ["production signed", "editor", "effects_color", "music", "final video"], "sign_kind": ("human",)}}
def _p(proj): return f"{proj}/signoff.json"
def _read(proj): return json.load(open(_p(proj))) if os.path.exists(_p(proj)) else {"format": "vf-signoff/1", "gates": {}}
def _files(proj, names):
    out = {}
    for n in names:
        for f in glob.glob(f"{proj}/{n}"): out[os.path.relpath(f, proj)] = R.sha(f)
    return out
def _stale(proj, g):
    return [f for f, h in (g.get("files") or {}).items() if not os.path.exists(f"{proj}/{f}") or R.sha(f"{proj}/{f}") != h]
def _signed(proj, name):
    g = _read(proj)["gates"].get(name); return bool(g and g.get("signed_by") and not _stale(proj, g))

def _checks(proj, name):
    C = []
    def add(ok, what, why=""): C.append({"check": what, "ok": bool(ok), "why": why})
    art = lambda r: json.load(open(f"{proj}/artifacts/{r}.json")) if os.path.exists(f"{proj}/artifacts/{r}.json") else None
    def artifact(r, fresh=True):
        if fresh: R.run_role(proj, r)
        a = art(r); add(a and a["ok"], f"{r} ok", "; ".join(i["msg"] for i in (a or {}).get("issues", []) if i["level"] == "error") or ("not run" if not a else "")); return a
    files = []
    if name == "lock":
        from .. import writers
        s = json.load(open(f"{proj}/script.json")) if os.path.exists(f"{proj}/script.json") else None
        add(s, "script.json present")
        if s:
            raw = json.dumps(s, ensure_ascii=False); ph = [m for m in ("_guide", "my_story", "One sentence: who wants what", "The one idea the viewer carries away", "Replace every value") if m in raw]
            add(not ph, "script has no template placeholder text", f"still contains template text: {ph}")
            ship = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(os.path.dirname(__file__), "..", "..", "stories", "scripts", "*.script.json")) if not f.endswith("template.script.json")]
            mine = {l["text"] for sc in s.get("scenes", []) for l in sc.get("lines", [])}
            copy = [x.get("name") for x in ship if (lambda t: t and len(mine & t) / len(t) > .4)({l["text"] for sc in x.get("scenes", []) for l in sc.get("lines", [])})]
            add(not copy, "script is not a copy of a shipped example", f"over 40% of the lines match shipped script {copy}: write your own")
            iss = writers.check.validate(s); add(not writers.check.errors(iss), "script check has no errors", "; ".join(i["msg"] for i in writers.check.errors(iss)))
            for r in PRE: artifact(r)
        files = ["idea.json", "script.json"] + [f"artifacts/{r}.json" for r in PRE]
    elif name == "production":
        add(_signed(proj, "lock"), "lock gate signed and not stale", "run the lock gate again if the script changed")
        for r in ("animator", "camera", "lighting"): artifact(r)
        from . import style as _s0
        if _s0.declared(proj):       # the render stamp must match the approved rig and the cast the script uses now (read-only: does not touch the lock-signed artifact)
            se = [m for l, c, m in _s0.check(proj) if l == "error"]; add(not se, "style stamp matches the rig and cast", "; ".join(se))
        mp4 = glob.glob(f"{proj}/render/*.mp4"); add(mp4, "rendered mp4 exists", "run: vf.py produce --script <project>/script.json --out-dir <project>")
        q = glob.glob(f"{proj}/render/*_qa.json"); qa = json.load(open(q[0])) if q else {}; add(qa.get("automated_pass"), "automated QA passed", "QA json missing or failed")
        try:
            import subprocess; tgt = json.load(open(f"{proj}/script.json")).get("target_seconds") or [60, 90]
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4[0]], capture_output=True, text=True).stdout.strip()) if mp4 else None
        except Exception: tgt, dur = [60, 90], None
        rj = f"{proj}/round1.json"; rd = json.load(open(rj)) if os.path.exists(rj) else None
        from . import style as _st; own = _st.declared(proj)
        eff = None if dur is None else (dur if (rd or own) else dur * 1.5)     # placeholder-tone timing runs short; real voices are about 1.5x slower (measured on the shipped example)
        add(eff is not None and tgt[0] * .9 <= eff <= tgt[1] * 1.05, f"video length {dur and round(dur)}s ({'real voices' if rd else 'modern stickman render' if own else 'placeholder tone, estimated x1.5 = ' + str(eff and round(eff)) + 's'}) vs target {tgt[0]}-{tgt[1]}s", "extend or cut the script (and re-record), then render again")
        add(rd is None or rd.get("status") == "ready", "crew round has no blockers", "needs_revision in round1.json" if rd else "")
        artifact("sound")
        files = ["script.json"] + [os.path.relpath(f, proj) for f in mp4 + q] + (["round1.json"] if rd else []) + [f"artifacts/{r}.json" for r in PROD]
    elif name == "approval":
        add(_signed(proj, "production"), "production gate signed and not stale")
        for r in POST: artifact(r)
        mp4 = glob.glob(f"{proj}/render/*.mp4"); add(mp4, "final video exists")
        files = [os.path.relpath(f, proj) for f in mp4] + [f"artifacts/{r}.json" for r in POST]
    return C, files

def gate(proj, name, sign_by=None, kind="agent", note=""):
    if name not in GATES: raise KeyError(f"gate must be one of {list(GATES)}")
    C, files = _checks(proj, name); ok = all(c["ok"] for c in C); so = _read(proj); res = {"gate": name, "passed": ok, "checks": C, "signed": False}
    if sign_by:
        if kind not in GATES[name]["sign_kind"]: res["sign_error"] = f"the {name} gate needs a sign-off of kind {GATES[name]['sign_kind']}; got '{kind}'"
        elif not ok: res["sign_error"] = "checks failed; nothing was signed"
        else:
            so["gates"][name] = {"signed_by": sign_by, "kind": kind, "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="microseconds"), "note": note, "files": _files(proj, files)}
            json.dump(so, open(_p(proj), "w"), indent=1, ensure_ascii=False); res["signed"] = True
    return res

def status(proj):
    so = _read(proj); out = {}
    for n in GATES:
        g = so["gates"].get(n); out[n] = {"state": "unsigned" if not g else ("stale" if _stale(proj, g) else "signed"), "signed_by": (g or {}).get("signed_by"), "kind": (g or {}).get("kind"), "stale_files": _stale(proj, g) if g else []}
    return out
