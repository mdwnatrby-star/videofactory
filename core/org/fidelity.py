"""Character-fidelity role. Two mechanical promises, no more:
1. DEFAULT CAST: stories/cast/default_cast.json names the characters every project uses unless the user sets another. It stores a hash of each default
   character's library entry, so editing hakim or layla in cast.json (or overriding them inline in a script) is caught. Any other character needs
   <project>/cast_override.json with a quote of the user's own words.
2. SIDE-BY-SIDE REVIEW: a review record is valid only for the exact cast and the exact side-by-side image it was made from. Change a character and the review is stale.
It can NOT judge whether the drawing looks right. A person (or an agent that really inspected the image) says so in the review; the check only proves the step happened,
in order, on the current cast."""
import json, os, hashlib, datetime
from .. import writers
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_FILE = os.path.join(ROOT, "stories", "cast", "default_cast.json")
def _h(o): return hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
def _fsha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
def default_cast(): return json.load(open(DEFAULT_FILE, encoding="utf-8"))
def lib_hash(cid): return _h(writers.compile.cast_library().get(cid))

def lock_default(ids, by_user_quote, source):
    """Writes default_cast.json. Only call this when the user has set the default cast in their own words (pass that quote)."""
    if not by_user_quote.strip(): raise ValueError("a quote of the user's words is required to change the default cast")
    d = {"format": "vf-default-cast/1", "default": list(ids), "locked": {i: lib_hash(i) for i in ids}, "set_by_user_quote": by_user_quote, "source": source,
         "rule": "Projects use these characters. Anything else needs <project>/cast_override.json carrying the user's own words. Editing a default character in cast.json changes its hash and fails the fidelity check until the user approves a new lock."}
    json.dump(d, open(DEFAULT_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return d

def used(proj):
    s = json.load(open(f"{proj}/script.json", encoding="utf-8")); out = {}
    st = writers.compile_story(s)
    for cid, c in s["characters"].items(): out[cid] = {"cast_ref": c.get("cast_ref"), "inline": bool(c.get("cast")), "compiled": st["cast"][cid]}
    return out
def cast_sha(proj): return _h({k: v["compiled"] for k, v in sorted(used(proj).items())})
def audit_path(proj): return f"{proj}/artifacts/fidelity_side_by_side.png"
def review_path(proj): return f"{proj}/artifacts/fidelity_review.json"

def review(proj, by, kind, verdicts, reference_sha, note="", waiver_quote=""):
    """Record that `by` compared the CURRENT side-by-side image with the user's sheets. verdicts: {character_id: 'accept'|'reject'}.
    reference_sha: sha256 prefixes of the sheet files compared (the sheets are never copied into the repo). waiver_quote: the user's words if no sheet exists."""
    if not os.path.exists(audit_path(proj)): raise ValueError("no side-by-side image yet: run qa/fidelity_sheet.py first")
    r = {"format": "vf-fidelity-review/1", "reviewer": by, "kind": kind, "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "audit_sha": _fsha(audit_path(proj)),
         "cast_sha": cast_sha(proj), "verdicts": verdicts, "reference": {"provided": bool(reference_sha), "sheet_sha": reference_sha, "waiver_quote": waiver_quote}, "note": note}
    json.dump(r, open(review_path(proj), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return r

def check(proj):
    """Returns a list of (level, code, msg) issues."""
    I = []; err = lambda c, m: I.append(("error", c, m))
    try: dc = default_cast()
    except Exception as e: return [("error", "no_default_cast", f"stories/cast/default_cast.json missing or unreadable: {e}")]
    lib = writers.compile.cast_library()
    for cid in dc["default"]:
        if cid not in lib: err("default_missing", f"default character '{cid}' is gone from stories/cast/cast.json")
        elif lib_hash(cid) != dc["locked"].get(cid): err("default_changed", f"default character '{cid}' was edited in cast.json after the user locked it. Do not swap or redraw characters on your own: ask the user, then `vf.py org cast lock --quote \"<user words>\"`")
    ov = f"{proj}/cast_override.json"; allowed = set(); ovd = None
    if os.path.exists(ov):
        ovd = json.load(open(ov, encoding="utf-8"))
        if ovd.get("approved_by_user") is True and str(ovd.get("user_quote", "")).strip() and ovd.get("characters"): allowed = set(ovd["characters"])
        else: err("override_invalid", "cast_override.json needs approved_by_user:true, user_quote (the user's own words) and characters:[ids]")
    try: u = used(proj)
    except Exception as e: return I + [("error", "script", f"cannot read the project cast: {e}")]
    for cid, x in u.items():
        if cid in allowed: continue
        if x["cast_ref"] not in dc["default"]: err("not_default_cast", f"character '{cid}' uses {x['cast_ref'] or 'an inline cast'}, not the default cast {dc['default']}. Use the default cast, or ask the user and record cast_override.json")
        elif x["inline"]: err("inline_override", f"character '{cid}' overrides the default cast with an inline 'cast' object. Remove it, or ask the user and record cast_override.json")
    ap, rp = audit_path(proj), review_path(proj)
    if not os.path.exists(ap): err("no_side_by_side", "no side-by-side image: run `python3 qa/fidelity_sheet.py --project P --reference <the user's sheet image>`"); return I
    if not os.path.exists(rp): err("no_review", "no review: look at artifacts/fidelity_side_by_side.png next to the user's sheet, then `vf.py org review --project P --by NAME --accept ids`"); return I
    r = json.load(open(rp, encoding="utf-8"))
    if r.get("audit_sha") != _fsha(ap): err("review_stale_image", "the side-by-side image changed after the review; review it again")
    if r.get("cast_sha") != cast_sha(proj): err("review_stale_cast", "a character changed after the review; make a new side-by-side image and review it again")
    for cid in u:
        if (r.get("verdicts") or {}).get(cid) != "accept": err("not_accepted", f"character '{cid}' has no 'accept' in the review")
    ref = r.get("reference") or {}
    if not ref.get("provided") and not str(ref.get("waiver_quote", "")).strip(): err("no_reference", "the review names no reference sheet. Compare with the user's sheet, or record the user's words saying none exists")
    if not str(r.get("reviewer", "")).strip(): err("no_reviewer", "review has no reviewer name")
    return I
