"""Script validation. Every issue is {"level": "error"|"warn", "code": str, "path": str, "msg": str}; scripts with errors are not compiled."""
import re
from core import validate as V

CPS = 13.0                     # spoken Arabic characters per second (estimate before real audio; real voices measured slower, ~9)
ROLES = ("hook", "setup", "conflict", "turn", "resolution", "closing")
VOICE_AGE = ("child", "young", "adult", "elder")
VOICE_GENDER = ("male", "female")
PACE = ("slow", "normal", "fast")
MAX_LINE = 90                   # characters, matches the renderer limit
HOOK_MAX = 55

def _i(level, code, path, msg): return {"level": level, "code": code, "path": path, "msg": msg}

def line_seconds(text, pace="normal"):
    k = {"slow": .75, "normal": 1.0, "fast": 1.2}.get(pace, 1.0)
    return len(text) / (CPS * k) + .35

def validate(script):
    out = []; add = lambda *a: out.append(_i(*a))
    if script.get("format") != "vf-script/1": add("error", "format", "format", 'must be "vf-script/1"')
    for k in ("title", "logline", "theme", "lang"):
        if not isinstance(script.get(k), str) or not script[k].strip(): add("error", "missing", k, f"{k} must be a non-empty string")
    chars = script.get("characters") or {}
    if not chars: add("error", "characters", "characters", "at least one character is required")
    for cid, c in chars.items():
        p = f"characters.{cid}"; v = c.get("voice") or {}
        for k in ("role", "want", "flaw"):
            if not isinstance(c.get(k), str) or not c[k].strip(): add("error", "character", f"{p}.{k}", f"{k} must be a non-empty string")
        if v.get("gender") not in VOICE_GENDER: add("error", "voice", f"{p}.voice.gender", f"one of {VOICE_GENDER}")
        if v.get("age") not in VOICE_AGE: add("error", "voice", f"{p}.voice.age", f"one of {VOICE_AGE}")
        if v.get("pace", "normal") not in PACE: add("error", "voice", f"{p}.voice.pace", f"one of {PACE}")
        if not isinstance(v.get("style"), str) or not v["style"].strip(): add("error", "voice", f"{p}.voice.style", "describe how this person speaks (register, warmth, rhythm) so every line sounds like the same person")
        if c.get("cast_ref") is not None:
            from .compile import cast_library
            if c["cast_ref"] not in cast_library(): add("error", "cast_ref", f"{p}.cast_ref", f"unknown hero id; use one of {sorted(cast_library())} (stories/cast/cast.json) or give a cast object")
        if c.get("cast") is not None and not isinstance(c["cast"], dict): add("error", "character", f"{p}.cast", "cast must be an object (renderer look: color, top, outfit, feat ...)")
    scenes = script.get("scenes") or []
    if not scenes: add("error", "scenes", "scenes", "at least one scene is required")
    seen, roles, n_line, total = set(), [], 0, 0.0
    for si, s in enumerate(scenes):
        p = f"scenes[{si}]"
        if not s.get("id") or s["id"] in seen: add("error", "scene_id", f"{p}.id", "scene id must be unique and non-empty")
        seen.add(s.get("id"))
        if s.get("world") not in V.WORLDS3: add("error", "world", f"{p}.world", f"one of {sorted(V.WORLDS3)}")
        if s.get("light") not in V.LIGHTS3: add("error", "light", f"{p}.light", f"one of {sorted(V.LIGHTS3)}")
        if s.get("role") not in ROLES: add("error", "role", f"{p}.role", f"one of {ROLES}")
        roles.append(s.get("role"))
        for k in ("place", "purpose", "conflict_or_change"):
            if not isinstance(s.get(k), str) or not s[k].strip(): add("error", "scene", f"{p}.{k}", f"{k} must say what this scene is and what changes in it")
        sc = s.get("characters") or []
        if not sc or any(c not in chars for c in sc): add("error", "scene_chars", f"{p}.characters", "non-empty list of ids from characters")
        stg = s.get("staging") or {}
        for c in sc:
            if c not in stg or not isinstance(stg[c].get("x"), (int, float)) or not 0 <= stg[c]["x"] <= 1: add("error", "staging", f"{p}.staging.{c}.x", "x between 0 (left) and 1 (right) is required for every character in the scene")
        lines = s.get("lines") or []
        if not lines: add("error", "lines", f"{p}.lines", "a scene needs at least one line")
        for li, l in enumerate(lines):
            lp = f"{p}.lines[{li}]"; n_line += 1
            sp = l.get("speaker")
            if sp not in chars: add("error", "speaker", f"{lp}.speaker", "speaker must be a character id")
            elif sp not in sc: add("error", "speaker_scene", f"{lp}.speaker", "speaker is not in this scene's characters")
            t = l.get("text")
            if not isinstance(t, str) or not t.strip(): add("error", "text", f"{lp}.text", "empty line"); continue
            if len(t) > MAX_LINE: add("error", "length", f"{lp}.text", f"{len(t)} characters; maximum {MAX_LINE} (split the line)")
            elif len(t) > 70: add("warn", "length", f"{lp}.text", f"{len(t)} characters; long for one breath")
            if l.get("to") is not None and (l["to"] not in sc or l["to"] == sp): add("error", "to", f"{lp}.to", "to must be another character in the scene")
            if l.get("mood") not in V.MOODS: add("error", "mood", f"{lp}.mood", f"one of {V.MOODS}")
            if l.get("coverage") not in (None, "master", "ots", "reaction", "single", "push", "two_shot"): add("error", "coverage", f"{lp}.coverage", "one of master, ots, reaction, single, push, two_shot (a hint for the director)")
            if l.get("pose") is not None and l["pose"] not in V.POSES: add("error", "pose", f"{lp}.pose", f"one of {V.POSES}")
            if not isinstance(l.get("intent"), str) or not l["intent"].strip(): add("error", "intent", f"{lp}.intent", "what the line does in the story (establish, build, turn, pause, release, question)")
            if not isinstance(l.get("subtext"), str) or not l["subtext"].strip(): add("error", "subtext", f"{lp}.subtext", "what the character means or hides, not what the words say")
            if not isinstance(l.get("action"), str) or not l["action"].strip(): add("error", "action", f"{lp}.action", "what the audience sees during the line")
            for c, st in (l.get("others") or {}).items():
                if c not in sc: add("error", "others", f"{lp}.others.{c}", "character is not in this scene")
                elif st.get("mood") not in (None, *V.MOODS) or st.get("pose") not in (None, *V.POSES): add("error", "others", f"{lp}.others.{c}", "unknown mood or pose")
            if l.get("present") is not None and (not isinstance(l["present"], list) or any(c not in sc for c in l["present"]) or sp not in l["present"]): add("error", "present", f"{lp}.present", "present must list characters of the scene and include the speaker")
            if isinstance(t, str): total += line_seconds(t, ((chars.get(sp) or {}).get("voice") or {}).get("pace", "normal"))
    if scenes:
        if roles and roles[0] != "hook": add("error", "structure", "scenes[0].role", "the first scene must be the hook")
        for need in ("turn", "resolution"):
            if need not in roles: add("error", "structure", "scenes", f"a scene with role {need} is required")
        first = (scenes[0].get("lines") or [{}])[0].get("text", "")
        if len(first) > HOOK_MAX: add("warn", "hook", "scenes[0].lines[0].text", f"hook is {len(first)} characters; open with a short specific line (<= {HOOK_MAX})")
    ec = script.get("end_card")
    if not isinstance(ec, list) or not ec or any(not isinstance(x.get("text"), str) or not x["text"].strip() for x in ec): add("error", "end_card", "end_card", "end_card must be a non-empty list of {text, color?}; the last line of the script is shown with it")
    tgt = script.get("target_seconds") or [45, 90]
    if not (isinstance(tgt, list) and len(tgt) == 2): add("error", "target", "target_seconds", "[min, max] seconds")
    elif not tgt[0] <= total <= tgt[1] * 1.0: add("warn", "duration", "scenes", f"estimated {total:.0f}s (placeholder voice); target {tgt[0]}-{tgt[1]}s. Real voices are slower: expect about +40%")
    # spoken-quality heuristics (warnings): advice for the writing agent, see docs/START_HERE.md
    flat = [(si, li, l) for si, sc_ in enumerate(scenes) for li, l in enumerate(sc_.get("lines") or []) if isinstance(l.get("text"), str)]
    for si, li, l in flat:
        w = len(l["text"].split())
        if w > 16: add("warn", "spoken_long", f"scenes[{si}].lines[{li}].text", f"{w} words; spoken lines work at 4 to 14 words. Cut or split")
    for a, b in zip(flat, flat[1:]):
        if a[2]["text"].split()[:1] == b[2]["text"].split()[:1] and a[2]["text"].split(): add("warn", "same_opening", f"scenes[{b[0]}].lines[{b[1]}].text", "starts with the same word as the previous line; vary the rhythm")
    moods = [l.get("mood") for _, _, l in flat]
    for i in range(len(moods) - 4):
        if len(set(moods[i:i + 5])) == 1: add("warn", "flat_emotion", "scenes", f"five lines in a row with mood {moods[i]}; the story needs a change of feeling"); break
    if flat and not any(x in flat[0][2]["text"] for x in ("؟", "?")) and not re.search(r"لا |لم |ما |لماذا|كيف|أخطأ|سر", flat[0][2]["text"]): add("warn", "weak_hook", "scenes[0].lines[0].text", "the first line should raise a question, a contradiction or a loss; check it does")
    styles = [(cid, (c.get("voice") or {}).get("style")) for cid, c in chars.items()]
    if len({st for _, st in styles}) < len(styles): add("warn", "same_voice", "characters", "two characters share the same voice style; give each a different way of speaking")
    if n_line < 3: add("warn", "lines", "scenes", "fewer than 3 lines")
    return out

def errors(issues): return [i for i in issues if i["level"] == "error"]
