"""Continuity supervisor: blocking fixes and an overlap audit over the whole timeline."""
import math
from . import XW, ZW
from .set_dept import scene_index

MIN_SEP = 1.15      # metres between two visible bodies' centres
WALK = 1.15         # matches the renderer (m/s per metre of body height)

def _vis(a): return a.get("show", True) is not False

def fix(story, rep):
    beats, cast, idx = story["beats"], story["cast"], scene_index(story)
    state = {}   # id -> last full key
    for i, b in enumerate(beats):
        sc = idx[i]; first = i == sc["from"]
        if first:
            state = {}
            for a in b.get('actors', []):
                if a.get('show', True) is not False: a['jump'] = True   # a cut to a new place: nobody walks across the cut
        acts = {a["id"]: a for a in b.get("actors", [])}
        # nobody vanishes mid-scene: a hidden actor either stays (comes back later in the scene) or walks out
        for pid, prev in list(state.items()):
            a = acts.get(pid)
            if not prev.get("show", True): continue
            if a is None or a.get("show") is False:
                later = any(any(q["id"] == pid and q.get("show", True) is not False for q in beats[j].get("actors", [])) for j in range(i + 1, sc["to"] + 1))
                if later:
                    keep = {k: prev[k] for k in ("x", "z", "pose", "mood", "gaze", "dir") if prev.get(k) is not None}
                    keep["id"] = pid; keep["pose"] = "stand" if keep.get("pose") in ("walk", "run") else keep.get("pose", "stand")
                    if a: a.clear(); a.update(keep)
                    else: b.setdefault("actors", []).append(keep)
                    rep.setdefault("events", []).append({"kind": "stay", "beat": i, "id": pid}); rep["notes"].append(f"beat {i+1}: {pid} stays in the scene (they return later) instead of vanishing")
                else:
                    stay = [q.get("x", .5) for k2, q in state.items() if k2 != pid and q.get("show", True) and (acts.get(k2) is None or acts[k2].get("show") is not False)]
                    mean = sum(stay) / len(stay) if stay else .5
                    side = -.18 if mean > prev.get("x", .5) else 1.18     # leave on the side away from everyone who stays
                    ex = {"id": pid, "x": side, "z": -.65 - .25 * (len(rep.get("_exits", [])) % 2), "pose": "walk", "mood": prev.get("mood", "neutral"), "gaze": "away", "dir": 1 if side > .5 else -1}
                    if a: a.clear(); a.update(ex)
                    else: b.setdefault("actors", []).append(ex)
                    rep.setdefault("_exits", []).append(pid); rep.setdefault("events", []).append({"kind": "exit", "beat": i, "id": pid}); rep["notes"].append(f"beat {i+1}: {pid} walks out of frame (exit) instead of fading away")
                    state[pid] = {"show": False}; b["_exit_" + pid] = True
        if first:   # everyone not in the new scene is cut away with the old scene
            for pid in cast:
                if pid not in acts: b.setdefault("actors", []).append({"id": pid, "show": False, "jump": True})
                elif acts[pid].get("show") is False: acts[pid]["jump"] = True
        # drop explicit hides for actors already gone and hidden actors that carry stale x
        for a in b.get("actors", []):
            if _vis(a): state[a["id"]] = {**state.get(a["id"], {}), **{k: v for k, v in a.items()}, "show": True}
            else: state[a["id"]] = {"show": False}
        # exited actors from the previous beat are removed here
        for k in [k for k in list(beats[i - 1] if i else {}) if k.startswith("_exit_")]:
            pid = k[6:]
            if not any(q["id"] == pid for q in b.get("actors", [])): b.setdefault("actors", []).append({"id": pid, "show": False})
            state[pid] = {"show": False}
    for b in beats:
        for k in [k for k in b if k.startswith("_exit_")]: del b[k]
    # spacing + facing, beat by beat
    for i, b in enumerate(beats):
        vis = [a for a in b.get("actors", []) if _vis(a) and a.get("x") is not None and 0 <= a["x"] <= 1]
        vis.sort(key=lambda a: a["x"]); orig = [a["x"] for a in vis]
        for n in range(1, len(vis)):
            A, B2 = vis[n - 1], vis[n]; dz = ((A.get("z") or 0) - (B2.get("z") or 0)) * ZW
            need = math.sqrt(max(0, MIN_SEP ** 2 - dz ** 2)) / XW
            if B2["x"] - A["x"] < need: B2["x"] = round(A["x"] + need, 3)
        if vis and vis[-1]["x"] > .92:
            sh = vis[-1]["x"] - .92
            for a in vis: a["x"] = round(max(.08, a["x"] - sh), 3)
        for a, o in zip(vis, orig):
            if abs(a["x"] - o) > .004: rep.setdefault("events", []).append({"kind": "spaced", "beat": i, "id": a["id"]}); rep["notes"].append(f"beat {i+1}: spaced {a['id']} out ({o:.2f} to {a['x']:.2f}) so bodies keep {MIN_SEP} m apart")
        if len(vis) >= 2:
            sp, to = b.get("speaker"), b.get("to"); byid = {a["id"]: a for a in vis}
            for a in vis:
                if a.get("gaze", "toward") != "toward" or a.get("pose") in ("walk", "run", "turn_away"): continue
                if a["id"] == sp: tgt = byid.get(to) or min((o for o in vis if o is not a), key=lambda o: abs(o["x"] - a["x"]))
                else: tgt = byid.get(sp) or min((o for o in vis if o is not a), key=lambda o: abs(o["x"] - a["x"]))   # everyone faces whoever is speaking
                d = 1 if tgt["x"] > a["x"] else -1
                if a.get("dir") != d: a["dir"] = d; rep["notes"].append(f"beat {i+1}: {a['id']} now faces {tgt['id']}")
        # props clear of the acting area
        for p in b.get("props", []):
            if p.get("attach") or p.get("x") is None: continue
            for a in vis:
                if abs((p["x"] - a["x"]) * XW) < .6 and abs(((p.get("z") or -.3) - (a.get("z") or 0)) * ZW) < .6 and (p.get("y") or 0) < 60:
                    p["z"] = -.75; rep["notes"].append(f"beat {i+1}: prop {p['type']} pushed to the back so it does not clip {a['id']}")

def audit(story, lt, rep, hz=10):
    """Sample the whole timeline with the renderer's walk model; report the smallest gap between any two visible bodies."""
    beats, cast = story["beats"], story["cast"]; keys = {}
    for i, b in enumerate(beats):
        for a in b.get("actors", []):
            ks = keys.setdefault(a["id"], []); prev = ks[-1] if ks else {"x": .5, "z": 0, "show": False}
            show = a.get("show", True) is not False
            k = {"t": lt[i][0], "x": a.get("x", prev["x"]), "z": a.get("z", prev.get("z", 0)) or 0, "show": show}
            k["px"], k["pz"] = (prev["x"], prev.get("z", 0)) if prev["show"] and not a.get("jump") else (k["x"], k["z"]); ks.append(k)
    T = lt[-1][0] + lt[-1][1]; worst = (9, 0, "", ""); t = 0.0
    while t < T:
        pos = {}
        for pid, ks in keys.items():
            k = None
            for q in ks:
                if q["t"] <= t: k = q
            if not k or not k["show"]: continue
            h = 1.75 * cast[pid].get("scale", 1); dist = math.hypot((k["x"] - k["px"]) * XW, (k["z"] - k["pz"]) * ZW)
            dur = 0 if dist < .01 else max(.5, dist / (h * WALK)); u = 1 if not dur else min(1, (t - k["t"]) / dur); e = u * u * (3 - 2 * u)
            x = k["px"] + (k["x"] - k["px"]) * e; z = k["pz"] + (k["z"] - k["pz"]) * e
            if -.02 <= x <= 1.02: pos[pid] = (x * XW, z * ZW)
        ids = list(pos)
        for p in range(len(ids)):
            for q in range(p + 1, len(ids)):
                d = math.hypot(pos[ids[p]][0] - pos[ids[q]][0], pos[ids[p]][1] - pos[ids[q]][1])
                if d < worst[0]: worst = (d, t, ids[p], ids[q])
        t += 1 / hz
    rep["min_separation_m"] = round(worst[0], 2); rep["min_separation_at"] = [round(worst[1], 1), worst[2], worst[3]]
    if worst[0] < .85: rep["warnings"].append(f"bodies come within {worst[0]:.2f} m at {worst[1]:.1f}s ({worst[2]} / {worst[3]}): check for overlap")
