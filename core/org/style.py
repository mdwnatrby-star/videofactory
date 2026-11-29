"""Style gate for the Modern Stickman identity. Replaces 'match the user's old drawing sheet' for projects that declare "style": "modern_stickman".
The reference is the REPO'S OWN model sheet (stories/cast/modern_stickman_model_sheet.png + modern_stickman_sheet.json). Mechanical promises only:
1. the user's identity text (stories/cast/modern_stickman_identity_ar.txt) is unchanged (sha recorded in the sheet json);
2. the model sheet file is the one that was recorded, and the USER approved it (approved_by_user + his words). Only the user can approve: agents never set it;
3. the rig now draws the cast the way the sheet did: the approved characters' spec hashes match, and the front view re-rendered today matches the sheet pixels (drift check);
4. any other character (library, inline script 'cast', or generated) has a valid spec; NO per-character approval is needed: the user's style approval covers every character and place built inside the style;
5. the project's render stamp (artifacts/style_stamp.json, written by modern_stickman/scene.py) was made by that same rig and cast.
It can NOT judge whether a scene looks good. A person looks at the frames."""
import glob, json, os, hashlib, datetime, io
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAST = os.path.join(ROOT, "stories", "cast")
IDENT = os.path.join(CAST, "modern_stickman_identity_ar.txt"); SHEET = os.path.join(CAST, "modern_stickman_model_sheet.png"); REC = os.path.join(CAST, "modern_stickman_sheet.json")
def _sha(p, n=16): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:n]
def record(): return json.load(open(REC, encoding="utf-8"))
def declared(proj):
    try: return json.load(open(f"{proj}/script.json", encoding="utf-8")).get("style") == "modern_stickman"
    except Exception: return False
def approve(quote, by):
    """Records the USER's approval of the current sheet. quote must be the user's own words."""
    if not quote.strip() or not by.strip(): raise ValueError("the user's own words (--quote) and who records it (--by) are required")
    r = record(); r.update(approved_by_user=True, user_quote=quote, approved_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), recorded_by=by, approved_sheet_sha=_sha(SHEET))
    json.dump(r, open(REC, "w", encoding="utf-8"), ensure_ascii=False, indent=1); return r
def _drift(cid, r):
    """mean absolute pixel difference between today's front view and the same cell cut from the approved sheet"""
    import sys; sys.path.insert(0, os.path.join(ROOT, "modern_stickman"))
    from PIL import Image, ImageChops, ImageStat
    import sheet as S
    x, y, w, h = r["cells"][cid]["front"]
    ref = Image.open(SHEET).convert("RGB").crop((x, y, x + w, y + h)); now = S.cell(cid, S.base(f=0.0)).convert("RGB")
    return sum(ImageStat.Stat(ImageChops.difference(ref, now)).mean) / 3
def check(proj):
    I = []; err = lambda c, m: I.append(("error", c, m))
    if not declared(proj): return [("error", "style_not_declared", 'script.json must say "style": "modern_stickman" to use this gate')]
    try: r = record()
    except Exception as e: return [("error", "no_style_sheet", f"stories/cast/modern_stickman_sheet.json unreadable: {e}")]
    if not os.path.exists(IDENT) or _sha(IDENT) != _sha_rec_ident(r): err("identity_changed", "the user's identity text is missing or edited. It must stay byte-identical to his message")
    if not os.path.exists(SHEET): return I + [("error", "no_sheet", "stories/cast/modern_stickman_model_sheet.png is missing")]
    if _sha(SHEET) != r.get("sheet_sha"): err("sheet_changed", "the model sheet image differs from the recorded one; regenerate the record and ask the user to approve it")
    if not (r.get("approved_by_user") is True and str(r.get("user_quote", "")).strip() and r.get("approved_sheet_sha") == r.get("sheet_sha")):
        err("sheet_not_approved", "the model sheet is not approved by the user (or it changed after approval). Show it to him; only his yes approves it: vf.py org style --quote \"<his words>\" --by NAME")
    used = {}
    try:
        import sys; sys.path.insert(0, os.path.join(ROOT, "modern_stickman")); import stick, places
        sc = json.load(open(f"{proj}/script.json", encoding="utf-8"))
        cast = list(sc.get("characters") or []); inline = sc.get("cast") or {}
        for cid in r["chars"]:
            if stick.char_hash(cid) != r["chars"][cid]: err("cast_changed", f"character '{cid}' was edited in the rig after the sheet was made. Make a new sheet and get the user's approval")
            d = _drift(cid, r)
            if d > 2.0: err("render_drift", f"today's front view of '{cid}' differs from the approved sheet (mean pixel diff {d:.2f} > 2.0)")
        for cid, sp in inline.items():
            if cid in r["chars"]: err("cast_changed", f"script.json 'cast' redefines approved character '{cid}'. Use a new id"); continue
            bad = stick.validate_spec(sp)
            if bad: err("bad_character_spec", f"character '{cid}': " + "; ".join(bad))
            else: stick.REG[cid] = sp
        if isinstance(sc.get("characters"), dict):       # vf-script/1 story: every character is a library, inline or generated one (generated needs no approval)
            import story as _story
            try:
                for cid, rid in _story.resolve_cast(sc).items():
                    bad = stick.validate_spec(stick.REG[rid])
                    if bad: err("bad_character_spec", f"character '{cid}': " + "; ".join(bad))
                    else: used[rid] = stick.char_hash(rid)
            except SystemExit as e: err("unknown_character", str(e))
            cast = []
        for cid in cast:
            if cid in stick.REG and not stick.validate_spec(stick.REG[cid]): used[cid] = stick.char_hash(cid)
            elif cid not in inline: err("unknown_character", f"character '{cid}' is not in the library (stories/cast/modern_stickman_cast.json), not in script.json 'cast', and not an approved character. Define it with a short spec")
        for k, pl in enumerate(sc.get("places") or []):
            bad = places.validate(pl if isinstance(pl, dict) else {})
            if bad: err("bad_place", f"places[{k}]: " + "; ".join(bad))
    except Exception as e: err("style_check_failed", f"cannot run the rig checks (needs pycairo + Pillow): {e}")
    try:
        ids = list(sc.get("characters") or [])
        for cid in ids:
            if cid in ("hero", "other") or cid.startswith("CHANGE_ME"): err("template_character", f"character id '{cid}' is a template id: choose your own characters for this story (START_HERE step 3)")
            if isinstance(sc["characters"], dict) and (sc["characters"][cid] or {}).get("cast_ref"): err("old_look_character", f"character '{cid}' uses cast_ref (the old ink look). Modern Stickman characters use \"ms\", \"cast\" or a generated id")
        if ids and all(c in ("samir", "lina") for c in ids) and not str(sc.get("reuse_cast_reason", "")).strip():
            err("reused_cast", "every character is samir or lina (the model-sheet demo pair). Choose new characters for this story, or set \"reuse_cast_reason\" in script.json if the story really needs them")
        if isinstance(sc.get("scenes"), list) and not any(x.get("ms_place") for x in sc["scenes"]) and not sc.get("places"):
            I.append(("warn", "default_places", "no scene sets ms_place: places are guessed from world/light. Choose a place per scene (docs/MODERN_STICKMAN.md, Place)"))
    except NameError: pass
    sp = f"{proj}/artifacts/style_stamp.json"
    if not os.path.exists(sp):
        if not glob.glob(f"{proj}/render/*.mp4"): I.append(("warn", "not_rendered_yet", "no render yet: the stamp is checked again at the production gate"))
        else: err("no_stamp", "no artifacts/style_stamp.json: render the scene with `python3 modern_stickman/scene.py video OUT --project P`")
    else:
        s = json.load(open(sp))
        if s.get("rig_spec") != r.get("rig_spec"): err("stamp_mismatch", "the project was rendered with a different rig than the approved one; render again")
        elif used and s.get("chars") != used: err("stamp_mismatch", "the characters stamped at render time differ from the characters the script uses now (or one was edited); render again")
    return I
def _sha_rec_ident(r): return r.get("identity_sha")
