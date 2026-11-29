import json, os, shutil, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from core import org
from core.org import fidelity as FI
def project(default_cast=True, reviewed=True):
    """A project made from the shipped example, with the user's words changed so it is not a copy. default_cast=True maps characters to the default cast."""
    d = tempfile.mkdtemp(); shutil.copy(os.path.join(ROOT, "stories/scripts/firaq_bisabab_alab.script.json"), d + "/script.json")
    s = json.load(open(d + "/script.json", encoding="utf-8"))
    for sc in s["scenes"]:
        for l in sc["lines"]: l["text"] += " يا صاحبي"
    if default_cast:
        for cid, ref in zip(s["characters"], ["hakim", "layla", "hakim"]): s["characters"][cid]["cast_ref"] = ref; s["characters"][cid].pop("cast", None)
    json.dump(s, open(d + "/script.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"topic": "t", "audience": "a", "premise": "p", "claims": [{"text": "x", "invented": True}], "red_lines": ["r"]}, open(d + "/idea.json", "w"))
    if not default_cast: json.dump({"approved_by_user": True, "user_quote": "test fixture words", "characters": list(s["characters"])}, open(d + "/cast_override.json", "w"))
    if reviewed: review(d, s)
    return d
def review(d, s=None):
    s = s or json.load(open(d + "/script.json", encoding="utf-8")); os.makedirs(d + "/artifacts", exist_ok=True)
    open(d + "/artifacts/fidelity_side_by_side.png", "wb").write(b"\x89PNG fake image for tests " + os.urandom(8))
    FI.review(d, "tester", "agent", {c: "accept" for c in s["characters"]}, ["0123456789abcdef"])
def run_pre(d):
    for r in ("idea", "writers", "character_design", "character_fidelity", "voice_lead", "storyboard", "planner"): org.run_role(d, r)
