"""Director: decides the coverage of each line (what the audience should look at, and why), from facts in the story:
who is on screen, who speaks, the line length, the beat intent and mood. Output: one plan item per beat."""
from .set_dept import scene_index

HEAVY = {"turn", "pause", "release", "climax", "reveal"}
SAD = {"sad", "worried", "tired"}

def _present(b):
    return [a for a in b.get("actors", []) if a.get("show", True) is not False and a.get("x") is not None and -.05 <= a["x"] <= 1.05 and not (a.get("pose") == "walk" and (a["x"] > 1.0 or a["x"] < 0))]

def plan(story, lt, rep):
    beats, idx, out = story["beats"], scene_index(story), []
    last = len(beats) - 1
    for i, b in enumerate(beats):
        sc = idx[i]; first = i == sc["from"]; v = b.get("visual") or {}; intent = v.get("intent", "")
        pres = _present(b); ids = [a["id"] for a in pres]; sp = b.get("speaker") if b.get("speaker") in ids else (v.get("camera") or {}).get("focus")
        if sp not in ids and ids: sp = ids[0]
        others = [x for x in ids if x != sp]
        to = b.get("to")
        listener = to if to in others else min(others, key=lambda o: abs(next(a["x"] for a in pres if a["id"] == o) - next(a["x"] for a in pres if a["id"] == sp))) if others else None
        dur = lt[i][1]; mood = next((a.get("mood") for a in pres if a["id"] == sp), "neutral")
        if i == last and len(ids) >= 2: cov = "finale_two_shot"
        elif first and len(ids) >= 2: cov = "establish_master"
        elif first: cov = "establish_single"
        elif listener and intent in HEAVY: cov = "ots_then_reaction"
        elif listener: cov = "ots_dialogue" if i % 2 else "single_with_reaction"
        else: cov = "solo_push" if dur >= 5.5 else "solo_hold"
        hint = b.get("coverage")      # writers' room hint: master | ots | reaction | single | push | two_shot
        HM = {"master": "establish_master", "ots": "ots_dialogue", "reaction": "ots_then_reaction", "single": "single_with_reaction", "push": "solo_push", "two_shot": "finale_two_shot"}
        used = None
        if hint in HM:
            want = HM[hint]
            if (want.startswith("ots") or want in ("single_with_reaction", "establish_master", "finale_two_shot")) and not listener: rep.setdefault("hints_ignored", []).append({"beat": i, "hint": hint, "why": "needs a second character on screen"})
            else: cov, used = want, hint
        out.append({"beat": i, "hint": used, "scene": sc["id"], "coverage": cov, "speaker": sp, "listener": listener, "present": ids, "dur": round(dur, 2), "mood": mood, "intent": intent, "first": first})
    return out
