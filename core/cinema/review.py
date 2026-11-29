"""Crew notes going BACK to the writers' room. Every note: {from, to, level, code, beat?, scene?, msg, suggest}.
Departments read the film they just built and say what the script makes hard or weak. Notes are advice: only the writing agent (or the user) changes the words."""
from .set_dept import scene_index

def _n(frm, code, msg, suggest, beat=None, level="note"): return {"from": frm, "to": "writers", "level": level, "code": code, "beat": beat, "msg": msg, "suggest": suggest}

def notes(story, plan, lt, rep):
    out, idx, beats = [], scene_index(story), story["beats"]
    for p in plan:
        i = p["beat"]; b = beats[i]
        if p["dur"] > 8.0 and len(p["present"]) < 2: out.append(_n("director", "long_solo_line", f"line {i+1} runs {p['dur']:.1f}s with nobody to cut to", "split it into two lines, add a listener, or give the speaker an action beat in the middle", i))
        elif p["dur"] > 9.5: out.append(_n("director", "long_line", f"line {i+1} runs {p['dur']:.1f}s", "consider splitting at the natural pause so the camera can cover each half", i))
    run = 0
    for p in plan:
        run = run + 1 if len(p["present"]) < 2 else 0
        if run == 3: out.append(_n("director", "monologue_streak", f"lines {p['beat']-1}..{p['beat']+1} are all one person alone: coverage is limited to push-ins", "bring a second person or a telling object into one of these scenes, or change location or time of day between them", p["beat"]))
    for i in range(2, len(beats)):
        if beats[i].get("speaker") == beats[i - 1].get("speaker") == beats[i - 2].get("speaker") and idx[i]["id"] == idx[i - 2]["id"]: out.append(_n("director", "same_speaker_run", f"lines {i-1}..{i+1} are by the same speaker in one scene", "let the other person react or interrupt", i))
    n = sum(1 + len(b["visual"]["camera"].get("cuts", [])) for b in beats); total = sum(d for _, d in lt); avg = total / max(1, n)
    if avg > 5.0: out.append(_n("director", "slow_cutting", f"average setup is {avg:.1f}s (target 5s or less)", "shorter lines or more speaker changes give the camera more cuts"))
    for h in rep.get("hints_ignored", []): out.append(_n("director", "hint_ignored", f"coverage hint '{h['hint']}' on line {h['beat']+1} ignored: {h['why']}", "remove the hint or add the second character", h["beat"]))
    for e in rep.get("events", []):
        if e["kind"] == "exit": out.append(_n("continuity", "exit_added", f"{e['id']} had to walk out of the room after line {e['beat']}", "write the exit into the previous line's action so the audience understands it", e["beat"]))
        if e["kind"] == "stay": out.append(_n("continuity", "kept_in_scene", f"{e['id']} was hidden in line {e['beat']+1} but returns in the same scene, so they stay on screen", "give them a line or a reaction in the action text, or list them in `present` only where they truly leave", e["beat"]))
    sc = [s for s in {id(x): x for x in idx.values()}.values()]
    for a, b2 in zip(sc, sc[1:]):
        if a.get("world") == b2.get("world") and a.get("light") == b2.get("light"): out.append(_n("set", "same_look", f"scenes {a['id']} and {b2['id']} look identical (same world and light)", "change the light (time of day) or the place so the audience feels the cut"))
    if story.get("look") == "flat" and any(s.get("light") in ("night", "dim", "cold") for s in sc): out.append(_n("set", "light_not_visible", "night/dim/cold light has no visible tint in the flat look", "do not rely on light to say 'night'; say it in the line or the action, or use the ink look", None))
    return out
