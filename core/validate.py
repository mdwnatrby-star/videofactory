"""Story validation. Returns a list of human-readable errors (empty list = OK). Used by `vf.py validate` and before every render."""
import json
SCENE_FIELDS = {
 "hook": ["title"], "hub": ["title", "center"], "input": ["query"], "steps": ["steps"], "cards": ["title", "items"], "timeline": ["labels", "from_val", "to_val"], "cta": ["question", "button"]}
ICONS = {"passport", "id", "med", "contract", "mic", "check", "shield", "doc", "lock"}
PROPS = {"desk", "calendar", "clock", "stack", "heart", "frame", "jar", "sun", "scale", "laptop", "spotlight", "door", "board", "chairs", "phone", "bulb", "arrow", "coin", "warning", "cross", "tick", "trophy", "bubbles", "text", "bread", "envelope", "tie", "bag"}
POSES = ["stand","walk","sit","wave","point","hold","offer","slump","kneel","hands_up","hug","reach","shrug","hold_hand","hand_up","think","facepalm","cross_arms","run","cheer","withdraw","hesitate","protect","open_hands","lean_in","listen","turn_away","reach_back"]
MOODS = ["neutral","sad","happy","worried","angry","relieved","shy","tired"]
GAZES = {"forward", "away", "toward", "down", "up"}
SHOTS = {"wide", "medium", "close", "detail"}
CAMERA_MOVES = {"hold", "push", "pull"}
ENTER = {"drop", "pop", "fade", "slide", "none"}
def check(story, style):
    e = []
    ph = story.get("phrases")
    if not isinstance(ph, list) or not ph or not all(isinstance(p, str) and p.strip() for p in ph): return ["phrases must be a non-empty list of non-empty strings"]
    if len(ph) > 60: e.append("more than 60 phrases: keep videos short (under about 90 s)")
    if any(len(p) > 90 for p in ph): e.append("a phrase is longer than 90 characters; split it (subtitles must fit 2 lines)")
    sc = story.get("scenes")
    if not isinstance(sc, list) or not sc: return e + ["scenes must be a non-empty list"]
    if sc[0].get("from") != 0: e.append("scenes[0].from must be 0")
    last = -1
    for i, s in enumerate(sc):
        f = s.get("from")
        if not isinstance(f, int) or f < 0 or f >= len(ph): e.append(f"scenes[{i}].from must be an index of a phrase (0..{len(ph)-1})"); continue
        if f <= last: e.append(f"scenes[{i}].from must be greater than the previous scene's from")
        last = f
        if style == "stick":
            if s.get("type") != "stick": e.append(f"scenes[{i}].type must be 'stick' for the stick style")
            continue
        t = s.get("type")
        if t not in SCENE_FIELDS: e.append(f"scenes[{i}].type '{t}' unknown; use one of {sorted(SCENE_FIELDS)}"); continue
        for k in SCENE_FIELDS[t]:
            if not s.get(k): e.append(f"scenes[{i}] ({t}) missing '{k}'")
        for it in (s.get("items") or []) + (s.get("steps") or []):
            if it.get("icon") and it["icon"] not in ICONS: e.append(f"scenes[{i}] unknown icon '{it['icon']}'")
        if t == "steps" and not 2 <= len(s.get("steps", [])) <= 5: e.append(f"scenes[{i}].steps needs 2 to 5 items")
        if t == "cards" and not 1 <= len(s.get("items", [])) <= 4: e.append(f"scenes[{i}].items needs 1 to 4 items")
        if t == "timeline" and not 2 <= len(s.get("labels", [])) <= 6: e.append(f"scenes[{i}].labels needs 2 to 6 items")
    if style == "stick":
        b = story.get("beats"); cast = story.get("cast") or {}
        if not isinstance(b, list) or len(b) != len(ph): return e + ["beats must be a list with exactly one entry (object or null) per phrase"]
        if not cast: e.append("cast is required for the stick style")
        for i, bt in enumerate(b):
            if not bt: continue
            if bt.get("weather") not in (None, "rain", "none"): e.append(f"beats[{i}].weather must be 'rain' or 'none'")
            if bt.get("speaker") and bt["speaker"] not in cast: e.append(f"beats[{i}].speaker '{bt['speaker']}' not in cast")
            for a in bt.get("actors", []):
                if a.get("id") not in cast: e.append(f"beats[{i}].actors: unknown id '{a.get('id')}'")
                if a.get("pose") and a["pose"] not in POSES: e.append(f"beats[{i}] unknown pose '{a['pose']}'; use {sorted(POSES)}")
                if a.get("mood") and a["mood"] not in MOODS: e.append(f"beats[{i}] unknown mood '{a['mood']}'; use {sorted(MOODS)}")
                if a.get("gaze") and a["gaze"] not in GAZES: e.append(f"beats[{i}] unknown gaze '{a['gaze']}'; use {sorted(GAZES)}")
                if a.get("x") is not None and not 0 <= a["x"] <= 1: e.append(f"beats[{i}] actor x must be 0..1")
            for p in bt.get("props", []):
                if p.get("type") not in PROPS: e.append(f"beats[{i}] unknown prop type '{p.get('type')}'; use {sorted(PROPS)}")
                if p.get("enter") and p["enter"] not in ENTER: e.append(f"beats[{i}] unknown enter '{p['enter']}'")
                attach = p.get("attach")
                if attach:
                    if attach.get("actor") not in cast: e.append(f"beats[{i}] prop attachment references unknown actor '{attach.get('actor')}'")
                    if attach.get("hand", "F") not in ("F", "B"): e.append(f"beats[{i}] prop attachment hand must be F or B")
            visual = bt.get("visual")
            if visual is not None:
                if not isinstance(visual, dict): e.append(f"beats[{i}].visual must be an object")
                else:
                    for key in ("intent", "subtext", "action"):
                        if not isinstance(visual.get(key), str) or not visual[key].strip(): e.append(f"beats[{i}].visual.{key} must be a non-empty string")
                    if visual.get("hide_subtitle") not in (None, True, False): e.append(f"beats[{i}].visual.hide_subtitle must be boolean")
                    camera = visual.get("camera") or {}
                    if camera.get("shot") and camera["shot"] not in SHOTS: e.append(f"beats[{i}].visual.camera.shot must be one of {sorted(SHOTS)}")
                    if camera.get("move") and camera["move"] not in CAMERA_MOVES: e.append(f"beats[{i}].visual.camera.move must be one of {sorted(CAMERA_MOVES)}")
                    for axis in ("x", "y"):
                        if camera.get(axis) is not None and not 0 <= camera[axis] <= 1: e.append(f"beats[{i}].visual.camera.{axis} must be between 0 and 1")
            if bt.get("punch") not in (None, True, False): e.append(f"beats[{i}].punch must be true or false")
            if bt.get("hl") and bt["hl"] not in ph[i]: e.append(f"beats[{i}].hl '{bt['hl']}' is not a substring of phrase {i}")
    return e
