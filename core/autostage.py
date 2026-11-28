"""Draft a stick-style story from plain text lines. Rule based (no AI): keyword to prop/mood, alternating poses, speaker prefixes.
Input lines: `text`, or `Name: text` to set the speaker (Name becomes a cast member). Blank lines and lines starting with # are ignored.
Templates: dialogue (default), listicle (lines like `1. text` get a number board), before_after (lines starting `قبل:` or `بعد:`).
The result is a starting point: always read it, run `vf.py lint`, and edit beats by hand."""
import re, json
PROP_KW = [("calendar", r"يوم|أيام|ايام|غدا|غداً|أسبوع|اسبوع|شهر|سنة"), ("clock", r"دقيقة|دقيقتين|دقائق|ساعة|الآن|سريع|وقت"), ("stack", r"رسالة|رسائل|مهام|مهمة|عمل|ديون|فواتير|تراكم"), ("heart", r"حب|قلب|أحب|احب|يفتقد|يشتاق|صديق"), ("sun", r"شمس|أمل|امل|نجح|نجاح|فرح|سعادة"), ("scale", r"مقابل|ميزان|قارن|بين"), ("door", r"باب|رحيل|خروج|يخرج|يغادر")]
SAD = r"قلق|تعب|حزن|حزين|ثقل|أثقل|خوف|خسر|ضغط|تأجيل|متعب"
HAPPY = r"سعيد|نجح|ربح|فرح|حب|ابتسم|رائع|انتصر"
POSES = ["stand", "point", "stand", "shrug", "hold", "stand"]

def _words(t): return [w for w in re.split(r"\s+", t) if w]

def draft(text, template="dialogue", cta=None, name="draft_story", cast_names=None):
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    ph, spk, tag = [], [], []
    for l in lines:
        m = re.match(r"^([^\s:：]{1,20})\s*[:：]\s*(.+)$", l); t = l; sp = None; tg = None
        if template == "before_after" and (l.startswith("قبل") or l.startswith("بعد")) and m: tg = "قبل" if l.startswith("قبل") else "بعد"; t = m.group(2)
        elif m and template != "before_after": sp, t = m.group(1), m.group(2)
        n = re.match(r"^(\d+|[٠-٩]+)\s*[\.\-\)]\s*(.+)$", t)
        if template == "listicle" and n: tg = n.group(1); t = n.group(2)
        ph.append(t[:90]); spk.append(sp); tag.append(tg)
    if not ph: raise SystemExit("no text lines")
    names = cast_names or []
    for s in spk:
        if s and s not in names: names.append(s)
    if not names: names = ["host"] if template == "listicle" else ["nour", "salem"]
    names = names[:3]; slots = {n: x for n, x in zip(names, [.3, .75, .52])}
    cast = {n: {"kind": "adult", "voice_hz": 120 + 55 * i, **({"accent": "clip"} if i == 1 else {})} for i, n in enumerate(names)}
    beats = []; last_prop = None; ci = 0
    for i, t in enumerate(ph):
        b = {}; sp = spk[i]
        if sp: b["speaker"] = sp
        actors = []
        if i == 0:
            for n in names: actors.append({"id": n, "x": slots[n], "dir": -1 if slots[n] > .5 else 1, "pose": "stand", "mood": "neutral"})
            b["punch"] = True
        who = sp or names[ci % len(names)]; ci += 1
        pose = POSES[i % len(POSES)]
        mood = "sad" if re.search(SAD, t) else "happy" if re.search(HAPPY, t) else None
        if template == "before_after" and tag[i]: mood = "sad" if tag[i] == "قبل" else "happy"; b["label"] = {"text": tag[i], "at": who, "color": "red" if tag[i] == "قبل" else "white"}
        if "؟" in t: pose = "shrug"
        a = {"id": who, "pose": pose}
        if mood: a["mood"] = mood
        actors.append(a); b["actors"] = actors
        prop = next((p for p, kw in PROP_KW if re.search(kw, t)), None)
        if template == "listicle" and tag[i]:
            b["clear"] = True; b["props"] = [{"type": "board", "x": .72, "text": tag[i], "w": 120, "h": 100, "enter": "pop"}]; b["punch"] = True; last_prop = "board"
        elif prop and prop != last_prop:
            b["clear"] = True; pr = {"type": prop, "x": .62, "enter": "drop" if prop in ("stack", "calendar") else "pop"}
            if prop == "stack": pr["n"] = 4
            if prop == "heart": pr["y"] = 300; pr["size"] = 40
            if prop == "clock": pr["frac"] = .1
            b["props"] = [pr]; last_prop = prop
        ws = [w for w in _words(t) if len(w) > 3]
        if ws and (prop or i % 3 == 0): b["hl"] = (re.sub(r"[،,؟?!.]", "", max(ws, key=len)) if i % 3 == 0 and not prop else re.sub(r"[،,؟?!.]", "", next((w for w in ws if re.search(dict(PROP_KW).get(prop, "$^"), w)), max(ws, key=len)))) ; 
        if b.get("hl") and b["hl"] not in t: b.pop("hl")
        if i and i % 6 == 0: b["punch"] = True
        if i == 5 and not b.get("label"): b["label"] = {"text": "", "at": who}; b.pop("label")
        beats.append(b)
    last = beats[-1]; lt = ph[-1]
    last.pop("props", None); last.pop("hl", None); last["clear"] = True
    last["big"] = [{"text": lt, "size": 44, "color": "white"}] + ([{"text": cta, "size": 54, "color": "red"}] if cta else [])
    last["actors"] = [{"id": n, "show": False} for n in names]; last.pop("speaker", None)
    return {"name": name, "lang": "ar", "captions": "karaoke", "loop": True, "progress_bar": True, "cast": cast, "phrases": ph, "scenes": [{"type": "stick", "from": 0}], "beats": beats}
