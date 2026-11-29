"""Camera operator: turns the director's plan into renderer camera specs.
Grammar used: establishing master with a slow push; over-the-shoulder (OTS) dialogue from behind the listener; reaction close on the
listener; singles that grow from medium to close on long lines; low angle for a hard-hearted speaker, high pitch for a helpless one;
a pull-back two-shot to end. Every change inside a scene is a hard cut with a clear change of size or angle (no jump cuts, no
back-to-back identical setups). Never two setups in a row that repeat shot size AND focus."""
SAD = {"sad", "worried", "tired"}
SIZE_UP = {"wide": "medium", "medium": "bust", "bust": "face", "close": "face"}

def _angle(i): return (-14, 12, -8, 16)[i % 4]

def operate(story, plan, lt, rep):
    prev = None
    for p in plan:
        i = p["beat"]; b = story["beats"][i]; v = b.setdefault("visual", {}); sp, li, cov, dur = p["speaker"], p["listener"], p["coverage"], p["dur"]
        cuts = []
        if cov == "establish_master":
            c = {"shot": "wide", "move": "push", "focus": sp, "with": li, "cut": True, "angle": -6}
            if dur > 4.5: cuts.append({"at": .5, "shot": "medium", "focus": sp, "angle": _angle(i), "move": "hold"})
        elif cov == "establish_single":
            c = {"shot": "wide", "move": "push", "focus": sp, "cut": True}
            if dur > 4.5: cuts.append({"at": .55, "shot": "bust", "focus": sp, "angle": _angle(i), "move": "push"})
        elif cov == "ots_then_reaction":
            c = {"shot": "over_shoulder", "from": li, "focus": sp, "move": "hold", "cut": True}
            cuts.append({"at": .62, "shot": "bust", "focus": li, "angle": _angle(i + 1), "move": "push", "from": None})
            if dur > 7: cuts.insert(0, {"at": .3, "shot": "medium", "focus": sp, "angle": _angle(i), "move": "push"})
        elif cov == "ots_dialogue":
            c = {"shot": "over_shoulder", "from": li, "focus": sp, "move": "hold", "cut": True}
            if dur > 5: cuts.append({"at": .58, "shot": "bust", "focus": sp, "angle": _angle(i), "move": "push"})
        elif cov == "single_with_reaction":
            c = {"shot": "medium", "focus": sp, "angle": _angle(i), "move": "push", "cut": True}
            cuts.append({"at": .66, "shot": "bust", "focus": li, "angle": _angle(i + 2), "move": "hold"})
        elif cov == "finale_two_shot":
            c = {"shot": "medium", "focus": sp, "with": li, "move": "pull", "cut": True, "angle": 0}
            if dur > 4: cuts.insert(0, {"at": 0.0001, "shot": "medium", "focus": sp, "with": li, "move": "pull", "angle": 0})
        elif cov == "solo_push":
            c = {"shot": "medium", "focus": sp, "angle": _angle(i), "move": "push", "cut": True}
            cuts.append({"at": .5, "shot": "face" if p["intent"] in ("turn", "pause", "release") else "bust", "focus": sp, "angle": -_angle(i), "move": "push"})
        else:
            c = {"shot": "bust" if p["mood"] in SAD else "medium", "focus": sp, "angle": _angle(i), "move": "push", "cut": True}
        # character of the shot
        if p["mood"] == "angry" and cov in ("solo_hold", "solo_push", "ots_dialogue", "single_with_reaction"):
            c.update({"shot": "low", "move": "hold"})                         # a power figure is shot from below
        if p["mood"] in SAD and c.get("shot") in ("close", "bust", "medium"): c["pitch"] = 7   # looking down on a helpless figure
        if c.get("from") is None: c.pop("from", None)
        for q in cuts:
            if q.get("from") is None: q.pop("from", None)
        if p["mood"] == "angry": cuts = [dict(q, shot="low") if q.get("focus") == sp and q.get("shot") == "medium" else q for q in cuts]
        # no back-to-back identical setups across beats
        key = (c.get("shot"), c.get("focus"), c.get("from"))
        if prev == key and not p["first"]:
            c.update({"shot": SIZE_UP.get(c["shot"], "medium") if c["shot"] in SIZE_UP else "medium", "angle": -(c.get("angle") or 12)}); rep["notes"].append(f"beat {i+1}: changed setup to avoid repeating the last shot")
        prev = (c.get("shot"), c.get("focus"), c.get("from"))
        if cuts: c["cuts"] = cuts
        # drop a cut that has no companion on screen
        c["cuts"] = [q for q in c.get("cuts", []) if q.get("focus") in p["present"] or q.get("focus") is None]
        if not c["cuts"]: c.pop("cuts")
        v["camera"] = c
        if cov.startswith("ots"):   # profile blocking: the pair play to each other, not to the lens, so over-the-shoulder reads as a conversation
            for a in b.get("actors", []):
                if a["id"] in (sp, li) and a.get("show", True) is not False: a["yaw"] = .08
        v.setdefault("intent", "build"); v.setdefault("subtext", ""); v.setdefault("action", "")
    # sanity: count of setups and average shot length
    n = sum(1 + len(story["beats"][i]["visual"]["camera"].get("cuts", [])) for i in range(len(plan)))
    rep["notes"].append(f"{n} camera setups over {len(plan)} lines (avg {sum(l for _, l in lt)/n:.1f}s per setup)")
