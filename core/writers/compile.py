"""Script (vf-script/1) -> story.json for the renderer. Pure function, deterministic, no guessing: every renderer value comes from the script
or from a documented default (see docs/WRITERS_ROOM.md)."""
import copy, json, os
CAST_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "stories", "cast", "cast.json")

def cast_library():
    with open(CAST_FILE, encoding="utf-8") as f: lib = json.load(f)
    out = {}
    for grp in ("heroes", "supporting"):
        for k, v in (lib.get(grp) or {}).items(): out[k] = v["cast"]
    return out
from .check import validate, errors

def _cast(script):
    cast = {}
    for cid, c in script["characters"].items():
        base = {"kind": "child" if c["voice"]["age"] == "child" else "adult"}; base.update(copy.deepcopy(cast_library().get(c.get("cast_ref"), {}))); base.update(copy.deepcopy(c.get("cast") or {}))
        base.setdefault("voice_hz", {"male": {"young": 125, "adult": 110, "elder": 100}, "female": {"young": 215, "adult": 205, "elder": 190}}.get(c["voice"]["gender"], {}).get(c["voice"]["age"], 140) if c["voice"]["age"] != "child" else 260)
        cast[cid] = base
    return cast

def compile_story(script):
    errs = errors(validate(script))
    if errs: raise ValueError("script has errors: " + "; ".join(f"{e['path']}: {e['msg']}" for e in errs))
    chars = script["characters"]; phrases, beats, scenes, roles = [], [], [], []
    for s in script["scenes"]:
        scenes.append({"from": len(beats), "world": s["world"], "light": s["light"], "place": s["place"]})
        for l in s["lines"]:
            pres = set(l.get("present") or s["characters"]); acts = []
            for cid in s["characters"]:
                a = {"id": cid, "x": s["staging"][cid]["x"]}
                if "z" in s["staging"][cid]: a["z"] = s["staging"][cid]["z"]
                if cid in pres:
                    o = (l.get("others") or {}).get(cid, {})
                    if cid == l["speaker"]: a.update(pose=l.get("pose", "stand"), mood=l["mood"], gaze=l.get("gaze", "toward"))
                    else: a.update(pose=o.get("pose", "stand"), mood=o.get("mood", "neutral"), gaze=o.get("gaze", "toward"))
                else: a["show"] = False
                acts.append(a)
            b = {"speaker": l["speaker"], "actors": acts, "visual": {"intent": l["intent"], "subtext": l["subtext"], "action": l["action"]}}
            if l.get("to"): b["to"] = l["to"]
            if l.get("hl"): b["hl"] = l["hl"]
            if l.get("coverage"): b["coverage"] = l["coverage"]
            phrases.append(l["text"]); beats.append(b); roles.append(s["role"])
    ec = script["end_card"]; beats[-1]["big"] = [dict(x) for x in ec]
    st = script.get("structure") or {}
    first = lambda r: next((i for i, x in enumerate(roles) if x == r), 0)
    story = {"name": script.get("name") or script["title"].replace(" ", "_"), "lang": script["lang"], "genre": script.get("genre", "philosophy"), "visual_director": True,
             "captions": "karaoke", "progress_bar": False, "look": script.get("look", "flat"), "meta": {"title": script["title"], "fiction": bool(script.get("fiction", True)), "logline": script["logline"], "theme": script["theme"]},
             "arc": {"pain": st.get("pain", first("conflict")), "turn": st.get("turn", first("turn")), "hope": st.get("hope", first("resolution"))},
             "cast": _cast(script), "phrases": phrases, "scenes": [{"type": "stick", "from": 0, "world": script["scenes"][0]["world"], "visual_language": "stickman3d"}],
             "beats": beats, "cinema": {"scenes": scenes}}
    return story
