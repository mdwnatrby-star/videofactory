"""The enforced chain. One function, `check(project)`, walks the user's org chart in order:
 pre-production roles -> LOCK gate -> production roles -> PRODUCTION gate -> post roles -> APPROVAL gate (human) -> publisher -> analyst (verdict feeds the next idea).
A step fails when its artifact is missing, not ok, built from an out-of-date upstream artifact (hand-off broken), or made before the gate that must precede it
(out of order); a gate fails when unsigned, stale, or signed before the earlier gate. `require(project, gate)` is what produce/render call before a full render.
It proves the steps happened, in order, on the current files. It can not prove the video looks or sounds good, and signoff.json is declared, not authenticated."""
import json, os, datetime
from . import roles as R, gates as G
CHAIN = [("role", r) for r in G.PRE] + [("gate", "lock")] + [("role", r) for r in G.PROD] + [("gate", "production")] + [("role", r) for r in G.POST] + [("gate", "approval")] + [("role", r) for r in G.RELEASE]
# THE USER'S ORG CHART IMAGE, top to bottom (Arabic labels copied from it). Kept here so `org next` can prove the chain still matches it.
CHART = [("director", "المخرج يوقع على كل بوابة"), ("phase", "ما قبل الإنتاج"), ("idea", "صاحب الفكرة والباحث"), ("writers", "كاتب السيناريو"), ("character_design", "مصمم الشخصيات"),
         ("voice_lead", "مسؤول صوت ما قبل الإنتاج"), ("storyboard", "رسام الستوري بورد"), ("planner", "المخطط ومدير الإنتاج"), ("lock", "بوابة القفل"),
         ("phase", "الإنتاج"), ("animator", "المحرك والأنيميتر"), ("camera", "مدير الكاميرا والحركة"), ("lighting", "مسؤول الإضاءة"), ("sound", "مسؤول الصوت"), ("production", "بوابة الإنتاج"),
         ("phase", "ما بعد الإنتاج والنشر والتحليل"), ("editor", "المونتير"), ("effects_color", "مسؤول المؤثرات والتلوين"), ("music", "مسؤول الصوت والموسيقى"), ("approval", "بوابة الإجازة"),
         ("publisher", "الناشر"), ("analyst", "المحلل"), ("loop", "ورقة الحكم تعود إلى الفكرة التالية")]
EXTRA = {"character_fidelity": "فحص الهوية والنمط (ضمن مصمم الشخصيات)"}   # the one step the repo adds: the style / identity check, run right after the character designer
AR = {k: v for k, v in CHART}; AR.update(EXTRA)
def proof():
    """one line: does the enforced chain equal the org chart image? (same roles, same order, 3 gates, director signs every gate, verdict loops to the next idea)"""
    want = [k for k, _ in CHART if k not in ("director", "phase", "loop")]; have = [n for _, n in CHAIN if n not in EXTRA]
    ok = want == have and list(G.GATES) == ["lock", "production", "approval"] and all(g in G.GATES for g in ("lock", "production", "approval")) and G.GATES["approval"]["sign_kind"] == ("human",)
    return f"{'MATCH' if ok else 'MISMATCH'}: chain vs org chart image: {len(want)-3} roles and 3 gates in the image order, director signs every gate, verdict loops to the next idea; 1 extra sub-check: {', '.join(EXTRA)} (inside the character designer)" + ("" if ok else f"  want={want} have={have}")
HINT = {"idea": "write <project>/idea.json, then `vf.py org run --project P --role idea`", "character_fidelity": "python3 qa/fidelity_sheet.py --project P --reference <the user's sheet>; look at it; `vf.py org review --project P --by NAME --accept ids`",
        "lock": "vf.py org gate --project P --gate lock --sign-by NAME --kind agent", "production": "render with `vf.py produce --script P/script.json --out-dir P`, then `vf.py org gate --project P --gate production --sign-by NAME`",
        "approval": "ask the user; the approval gate needs the human's sign-off (`--kind human`, only when the user said so)", "publisher": "vf.py org run --project P --role publisher", "analyst": "write P/verdict.json, then `vf.py org run --project P --role analyst`"}
def _t(s): return datetime.datetime.fromisoformat(s) if s else None
def _art(proj, r):
    p = f"{proj}/artifacts/{r}.json"; return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
def _gate_at(proj, g):
    x = G._read(proj)["gates"].get(g); return _t(x["at"]) if x and G._signed(proj, g) else None

def check(proj, upto="all"):
    """Returns {"passed": bool, "steps": [{step, kind, state, why}], "next": step name or None}. Never writes anything."""
    if not os.path.isdir(proj): return {"passed": False, "steps": [], "next": "idea", "error": f"{proj} is not a project folder (vf.py org init --project {proj})"}
    steps = []; gat = {g: _gate_at(proj, g) for g in G.GATES}; stop = {"lock": "lock", "production": "production", "approval": "approval", "all": None}[upto]; done_stop = False
    phase_gate = {**{r: ("lock", None) for r in G.PRE}, **{r: ("production", "lock") for r in G.PROD}, **{r: ("approval", "production") for r in G.POST}, **{r: (None, "approval") for r in G.RELEASE}}
    for kind, name in CHAIN:
        if done_stop: break
        s = {"step": name, "kind": kind, "state": "ok", "why": ""}
        if kind == "role":
            a = _art(proj, name)
            if a is None: s.update(state="missing", why="no artifact: this step was skipped")
            elif not a.get("ok"): s.update(state="failed", why="; ".join(i["msg"] for i in a.get("issues", []) if i["level"] == "error")[:300] or "artifact not ok")
            else:
                bad = [u for u in R.NEEDS.get(name, []) if (a.get("upstream") or {}).get(u) != R.art_hash(proj, u)]
                if bad: s.update(state="broken_handoff", why=f"built from an older or missing '{', '.join(bad)}' artifact: run those steps again, in order")
                else:
                    before, after = phase_gate[name]; at = _t(a.get("at"))
                    if after and (gat[after] is None or (at and at < gat[after])): s.update(state="out_of_order", why=f"made before the {after} gate was signed")
                    elif before and gat[before] is not None and at and at > gat[before]: s.update(state="stale_after_sign", why=f"changed after the {before} gate was signed; sign that gate again")
        else:
            g = G._read(proj)["gates"].get(name)
            if not g: s.update(state="unsigned", why="no director sign-off")
            elif G._stale(proj, g): s.update(state="stale", why="a covered file changed after signing: " + ", ".join(G._stale(proj, g)))
            else:
                prev = {"production": "lock", "approval": "production"}.get(name)
                if prev and (gat[prev] is None or gat[prev] > _t(g["at"])): s.update(state="out_of_order", why=f"signed before the {prev} gate")
                if name == "approval" and g.get("kind") != "human": s.update(state="not_human", why="the approval gate needs the human's sign-off")
        steps.append(s)
        if name == stop and kind == "gate": done_stop = True
    bad = [s for s in steps if s["state"] != "ok"]
    return {"passed": not bad, "steps": steps, "next": bad[0]["step"] if bad else None, "next_hint": HINT.get(bad[0]["step"], f"vf.py org run --project P --role {bad[0]['step']}") if bad else None}

def require(proj, gate):
    """For produce/render. Returns (ok, message)."""
    r = check(proj, gate)
    if r["passed"]: return True, ""
    lines = [f"  {s['step']}: {s['state']}. {s['why']}" for s in r["steps"] if s["state"] != "ok"]
    return False, f"BLOCKED: the production chain is incomplete up to the {gate} gate for project '{proj}'.\n" + "\n".join(lines[:8]) + f"\nNext step: {r['next']}  ->  {r['next_hint']}\nRun `python3 vf.py org next --project {proj}` for the same list. Skipping a step is not allowed."
