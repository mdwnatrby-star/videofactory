"""Cinema crew: four departments that turn a beat list into a directed, shootable film.
  set_dept    scene design: locations, light, dressing props, depth
  continuity  blocking sanity: spacing, facing, entrances/exits, nobody vanishes mid-scene, prop clearance, overlap audit
  director    shot list: coverage plan per line (establish, over-shoulder, reaction, close, two-shot), pace
  camera      camera operator: turns the plan into renderer camera specs (size, angle, pitch, push/pull, hard cuts)
Run: `python3 vf.py cinema --story s.json --out directed.json --report shotlist.md`. Render applies it by itself when story["cinema"] is set.
Rule based, no AI: the story supplies facts (who is on screen, who speaks, intent, locations); the crew decides how to film it."""
XW, ZW = 4.2, 1.4
from . import set_dept, continuity, director, camera

def line_times(story):
    """Start and length of each line: from story.phrase_starts when known, else a character-count estimate."""
    ph = story["phrases"]; ps = story.get("phrase_starts")
    if ps and len(ps) == len(ph):
        ends = list(ps[1:]) + [ps[-1] + 4.0]
        return [(ps[i], max(1.2, ends[i] - ps[i])) for i in range(len(ph))]
    out, t = [], 0.0
    for p in ph:
        d = max(1.5, len(p) / 13.0 + .35); out.append((t, d)); t += d
    return out

def direct(story):
    import copy
    st = copy.deepcopy(story); rep = {"warnings": [], "notes": []}
    set_dept.dress(st, rep)
    continuity.fix(st, rep)
    plan = director.plan(st, line_times(st), rep)
    camera.operate(st, plan, line_times(st), rep)
    continuity.audit(st, line_times(st), rep)
    rep["plan"] = plan
    from . import review; rep["crew_notes"] = review.notes(st, plan, line_times(st), rep)
    return st, rep

def shot_list_md(story, rep):
    lt = line_times(story); L = ["# Shot list: " + story.get("meta", {}).get("title", story.get("name", "")), ""]
    for i, p in enumerate(rep["plan"]):
        cam = story["beats"][i]["visual"]["camera"]
        segs = [f"{cam.get('shot')}" + (f" from {cam['from']}" if cam.get("from") else "") + f" on {cam.get('focus')} ({cam.get('move','hold')})"]
        for c in cam.get("cuts") or []: segs.append(f"CUT @{c['at']:.2f}: {c.get('shot')}" + (f" from {c['from']}" if c.get("from") else "") + f" on {c.get('focus')}")
        L.append(f"{i+1}. [{lt[i][0]:.1f}s +{lt[i][1]:.1f}s] {p['scene']} | {p['coverage']} | " + " ; ".join(segs))
    L += ["", "## Notes"] + ["- " + n for n in rep["notes"]] + ["", "## Warnings"] + (["- " + w for w in rep["warnings"]] or ["- none"])
    return "\n".join(L) + "\n"
