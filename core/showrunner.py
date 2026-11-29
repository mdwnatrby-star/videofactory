"""Showrunner (producer): runs the crew loop and decides whether the cut is ready.
One round = writers compile the script -> voices set the timing -> cinema crew films it -> every department returns notes to the writers
-> the producer checks the length against the target. The producer may only change what is not creative (pauses between lines, lead-in, tail).
Anything that needs new words comes back as a note: the writing agent (or the user) edits the script and runs the next round.
Status: "ready" | "needs_revision". Contract: docs/CREW_LOOP.md."""
import copy
from . import writers, cinema

DEFAULT_PAUSES = {"lead": .6, "gap": .55, "tail": 2.0}
TIGHT = {"lead": .3, "gap": .32, "tail": 1.0}     # the producer's allowed range: it never goes tighter than this

def timing(durs, pauses):
    t, starts = pauses["lead"], []
    for i, d in enumerate(durs):
        starts.append(round(t, 3)); t += d + (pauses["gap"] if i < len(durs) - 1 else 0)
    starts[0] = 0; return starts, round(t + pauses["tail"], 2)

def run(script, durations=None, target=(60, 90), pauses=None, round_no=1):
    pauses = dict(pauses or DEFAULT_PAUSES); res = {"round": round_no, "target_seconds": list(target), "notes": [], "applied": [], "status": None}
    issues = writers.check.validate(script); bad = writers.check.errors(issues)
    if bad:
        res.update(status="needs_revision", notes=[{"from": "writers", "to": "writers", "level": "error", "code": i["code"], "path": i["path"], "msg": i["msg"], "suggest": "fix and rerun"} for i in bad]); return res
    story = writers.compile_story(script); n = len(story["phrases"])
    if durations is None:     # no recorded voices yet: estimate from the voice profile (placeholder pace)
        durations = [writers.check.line_seconds(l["text"], script["characters"][l["speaker"]]["voice"].get("pace", "normal")) - .35 for s in script["scenes"] for l in s["lines"]]; res["timing_source"] = "estimate (no recorded voices)"
    else:
        if len(durations) != n: raise ValueError(f"{len(durations)} durations for {n} lines")
        res["timing_source"] = "recorded voices"
    starts, total = timing(durations, pauses); res["length_before"] = total
    if total > target[1] and pauses != TIGHT:
        p2 = {k: min(pauses[k], TIGHT[k]) for k in pauses}; s2, t2 = timing(durations, p2)
        res["applied"].append({"by": "producer", "action": "tighten_pauses", "from": pauses, "to": p2, "length": [total, t2], "words_changed": False}); pauses, starts, total = p2, s2, t2
    story["phrase_starts"] = starts
    directed, rep = cinema.direct(story)
    res["notes"] = list(rep["crew_notes"]); res["pauses"] = pauses; res["length"] = total; res["min_separation_m"] = rep.get("min_separation_m"); res["setups"] = sum(1 + len(b["visual"]["camera"].get("cuts", [])) for b in directed["beats"])
    if total > target[1]:
        ranked = sorted(range(n), key=lambda i: -durations[i] / max(1, len(story["phrases"][i])))[:3]
        res["notes"].append({"from": "producer", "to": "writers", "level": "blocker", "code": "too_long", "beat": None, "msg": f"{total:.0f}s after tightening pauses; target {target[0]}-{target[1]}s", "suggest": f"cut about {total - target[1]:.0f}s of speech: shorten or merge lines; slowest per character: lines {[i + 1 for i in ranked]} (or re-record them faster)"})
    elif total < target[0]: res["notes"].append({"from": "producer", "to": "writers", "level": "blocker", "code": "too_short", "beat": None, "msg": f"{total:.0f}s; target {target[0]}-{target[1]}s", "suggest": f"add about {target[0] - total:.0f}s: a reaction beat or an extra scene"})
    res["status"] = "needs_revision" if any(x["level"] in ("blocker", "error") for x in res["notes"]) else "ready"
    res["story"] = directed; return res
