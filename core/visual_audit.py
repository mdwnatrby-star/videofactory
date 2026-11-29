"""Structural audit for authored visual direction; this does not judge emotion or meaning."""
SHOTS = {"wide", "medium", "close", "bust", "face", "detail", "low", "over_shoulder"}
MOVES = {"hold", "push", "pull"}

def inspect(story):
    beats = story.get("beats") or []
    cast = story.get("cast") or {}
    enabled = bool(story.get("visual_director"))
    issues, prop_ids = [], set()
    directed = attached = hidden = 0
    for i, beat in enumerate(beats):
        if not isinstance(beat, dict):
            if enabled: issues.append(f"beat {i}: no beat object; use an explicit visual hold or directed beat")
            continue
        for prop in beat.get("props") or []:
            if prop.get("id"): prop_ids.add(prop["id"])
            attachment = prop.get("attach")
            if attachment:
                attached += 1
                if attachment.get("actor") not in cast: issues.append(f"beat {i}: attached prop references unknown actor '{attachment.get('actor')}'")
                if attachment.get("hand", "F") not in ("F", "B"): issues.append(f"beat {i}: attachment hand must be F or B")
        visual = beat.get("visual")
        if not visual:
            if enabled: issues.append(f"beat {i}: missing visual intent/subtext/action")
            continue
        missing = [k for k in ("intent", "subtext", "action") if not isinstance(visual.get(k), str) or not visual[k].strip()]
        if missing: issues.append(f"beat {i}: incomplete visual direction ({', '.join(missing)})")
        else: directed += 1
        hidden += int(bool(visual.get("hide_subtitle")))
        camera = visual.get("camera") or {}
        if camera.get("shot") and camera["shot"] not in SHOTS: issues.append(f"beat {i}: unsupported camera shot '{camera['shot']}'")
        if camera.get("move") and camera["move"] not in MOVES: issues.append(f"beat {i}: unsupported camera move '{camera['move']}'")
        focus = camera.get("focus")
        if focus and focus not in cast and focus not in prop_ids: issues.append(f"beat {i}: camera focus '{focus}' is neither a cast id nor a declared prop id")
    total = len(beats)
    return {
        "enabled": enabled, "beats_total": total, "beats_with_complete_direction": directed,
        "direction_coverage_percent": round(100 * directed / total, 1) if total else 0.0,
        "hand_attached_prop_events": attached, "subtitle_hidden_beats": hidden,
        "issues": issues, "semantic_review_required": True,
        "scope": "Structural completeness and references only; no automatic judgment of emotional or visual meaning."
    }

def warnings(story):
    if not story.get("visual_director"): return []
    return ["visual direction: " + issue for issue in inspect(story)["issues"]]
