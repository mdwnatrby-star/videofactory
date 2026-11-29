"""Set and decor department. Reads story["cinema"]["scenes"] = [{"from": beat, "world", "light", "place"}] and dresses each location.
Dressing uses the existing prop set, placed in depth (z<0 is behind the actors) and clear of the acting area."""
DRESS = {
    "room": [{"type": "frame", "x": .14, "z": -.9, "content": "heart"}, {"type": "chairs", "x": .9, "z": -.85, "n": 2}],
    "street": [{"type": "bag", "x": .96, "z": -.1}],
}

def scenes_of(story):
    n = len(story["beats"]); sc = (story.get("cinema") or {}).get("scenes")
    if not sc:
        sc, last = [], None
        for i, b in enumerate(story["beats"]):
            w = b.get("world") or last
            if i == 0 or (b.get("world") and b["world"] != last): sc.append({"from": i, "world": w})
            last = w or last
    out = []
    for k, s in enumerate(sc):
        out.append({**s, "to": (sc[k + 1]["from"] if k + 1 < len(sc) else n) - 1, "id": f"S{k+1}"})
    return out

def scene_index(story):
    idx = {}
    for s in scenes_of(story):
        for i in range(s["from"], s["to"] + 1): idx[i] = s
    return idx

def dress(story, rep):
    for s in scenes_of(story):
        b = story["beats"][s["from"]]
        if s.get("world"): b["world"] = s["world"]
        if s.get("light"): b["light"] = s["light"]
        for i in range(s["from"] + 1, s["to"] + 1):          # inner beats keep the scene's world, no accidental changes
            story["beats"][i].pop("world", None)
        if s["from"] > 0 or True: b["clear"] = True
        props = [dict(p, enter="none") for p in DRESS.get(s.get("world"), []) if not (story.get("cinema") or {}).get("no_dressing")]
        b["props"] = [p for p in b.get("props", [])] + props
        rep["notes"].append(f"{s['id']} {s.get('place') or s.get('world')}: world={s.get('world')} light={s.get('light','default')}, {len(props)} dressing props in depth")
