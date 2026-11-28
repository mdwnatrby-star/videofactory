"""Retention lint: craft checks for short vertical videos. Returns warnings (not errors). Estimates only; the render's QA report has measured numbers."""
from core import visual_audit as VISUAL_AUDIT

CPS = 13.0  # rough spoken Arabic characters per second, used only before audio exists

def check(story, style, platform=None):
    w = []; ph = story.get("phrases") or []
    if not ph: return w
    est = sum(len(p) for p in ph) / CPS + .35 * len(ph)
    if platform and platform != "generic" and not 55 <= est <= 100:
        w.append(f"estimated length {est:.0f}s; target for {platform} is 60 to 90 s (the measured length after the voice is what counts)")
    first = ph[0]
    if len(first) > 55: w.append("hook: first line is longer than 55 characters; open with a short, specific line (a question, a number, a contradiction)")
    visual_mode = bool(story.get("visual_director"))
    if style in ("stick", "stickman3d") or any(s.get("visual_language") in ("stick", "stickman3d") for s in (story.get("scenes") or [])):
        b = story.get("beats") or []
        emotional_mode = story.get("genre") == "emotional"
        if b:
            if not (emotional_mode or visual_mode):
                used = sum(1 for x in b if x)
                if used / len(b) < .7: w.append(f"only {used}/{len(b)} beats have a visual change; review whether any stretch feels inert (do not add arbitrary motion)")
                run = 0
                for i, x in enumerate(b):
                    run = 0 if x else run + 1
                    if run >= 3: w.append(f"beats {i-2}..{i}: three lines without a new beat; verify that the held image is intentional"); break
            if not any(x and x.get("big") for x in b): w.append("no end card (`big`) in the last beat")
            elif not (b[-1] or {}).get("big"): w.append("the end card should be the last beat")
            highlights = sum(1 for x in b if x and x.get("hl"))
            if emotional_mode and highlights > 3:
                w.append("emotional story: too many red highlights; reserve the accent for one or two meaning-bearing moments")
            elif not (emotional_mode or visual_mode) and highlights < max(3, len(b) // 8):
                w.append("few red highlight words (`hl`); use them only for key ideas")
            if not (emotional_mode or visual_mode) and not any(x and x.get("punch") for x in b):
                w.append("no `punch` beats (zoom hits); use them only where the visual turn deserves emphasis")
        if visual_mode:
            w.extend(VISUAL_AUDIT.warnings(story))
    if story.get("genre") == "emotional": w += emotional(story)
    return w


# ---- emotional story lint (genre: "emotional") ----
# Word lists are crude substring checks. They flag likely problems for a human to judge; they cannot judge feeling.
GENERIC = ["حزين", "الحزن", "حزن", "ألم كبير", "معاناة", "الحياة صعبة", "قلب مكسور", "دموع", "بكيت", "بكى", "وجع", "ظلام", "الدنيا قاسية"]
GRAPHIC = ["دم ", "دماء", "انتحار", "اغتصاب", "قتل", "جثة", "ذبح", "تعذيب", "ضرب", "عنف", "مخدرات", "جريمة"]
REALCLAIM = ["قصة حقيقية", "قصة واقعية", "حدثت فعلا", "حدثت فعلاً", "قصة حقيقية", "حقيقي", "من الواقع", "بالفعل حدث"]
CONCRETE = ["دراهم", "درهم", "يونيو", "نوفمبر", "ديسمبر", "يناير", "فبراير", "مارس", "أبريل", "ماي", "يوليوز", "غشت", "شتنبر", "أكتوبر", "ساعة", "الصف", "الفصل", "أسبوع", "سنة", "سنتين", "أشهر", "شهر", "ثلاث", "خمس", "عشرين", "مئة", "الجمعة", "المقعد", "المطر", "معطف", "حقيبة", "هاتف", "شطيرة", "الفرن", "الدقيق"]
ABSTRACT_CLOSERS = ["الحياة", "الإنسان", "الدنيا", "القدر", "دائماً", "أبداً", "كل شيء"]

def emotional(story):
    w = []; ph = story.get("phrases") or []; n = len(ph)
    if not n: return w
    meta = story.get("meta") or {}
    if not meta.get("fiction"): w.append("emotional: set meta.fiction=true and label the video as fiction ('قصة من وحي الخيال' on the end card). Never present it as a true story or a real person")
    arc = story.get("arc") or {}
    for k in ("pain", "turn", "hope"):
        if not isinstance(arc.get(k), int) or not 0 <= arc[k] < n: w.append(f"emotional: arc.{k} must be a line index (0-based) inside the script"); return w
    pain, turn, hope = arc["pain"], arc["turn"], arc["hope"]
    if not pain < turn < hope: w.append("emotional: order must be pain < turn < hope")
    if pain > 1: w.append("hook: the pain moment must be in the first two lines, not after a setup")
    if not .35 <= turn / n <= .7: w.append(f"turning point is at {turn/n:.0%} of the script; keep it between 35% and 70% so the hope has room to be earned")
    if n - hope < 5: w.append("hope arrives too late: give it at least 5 lines (an action, a result, an echo of the opening)")
    if hope - turn < 2: w.append("hope follows the turn too fast; show one small concrete step between them (earned, not announced)")
    text = " ".join(ph)
    gen = [g for g in GENERIC if g in text]
    feel = sum(1 for p in ph if any(g in p for g in GENERIC))
    if feel > max(2, n // 8): w.append(f"{feel} lines name a feeling (e.g. {', '.join(gen[:3])}); show it through an object, an action or a detail instead")
    conc = sum(1 for p in ph if any(c in p for c in CONCRETE) or any(ch.isdigit() for ch in p))
    if conc < max(5, n // 4): w.append(f"only {conc} lines carry concrete details (numbers, objects, places, months); aim for at least a quarter of the lines")
    bad = [g.strip() for g in GRAPHIC if g in text + " "]
    if bad: w.append("graphic or trauma-exploiting vocabulary found (" + ", ".join(bad[:4]) + "): keep pain emotional and dignified, never graphic")
    rc = [r for r in REALCLAIM if r in text]
    if rc: w.append("script claims to be real/true; keep it clearly fictional")
    ex = sum(p.count("!") + p.count("؟!") for p in ph)
    if ex > 2: w.append("many exclamation marks; a quiet voice hurts more than a loud one (also the Arabic font lacks the '!' glyph)")
    for i in range(n - 2):
        if all(any(g in ph[j] for g in GENERIC) for j in (i, i + 1)): w.append(f"lines {i+1}-{i+2}: two feeling-words in a row (melodrama stacking); cut one or replace with a detail"); break
    longl = [i + 1 for i, p in enumerate(ph) if len(p) > 75]
    if longl: w.append(f"lines {longl[:4]} are longer than 75 characters; spoken lines should breathe (short sentences)")
    if not any("؟" in p for p in ph[-2:]): w.append("end with a question to the viewer (comments drive reach), after the hope lands")
    if sum(1 for p in ph[hope:] if any(a in p for a in ABSTRACT_CLOSERS)) > 2: w.append("the ending leans on abstractions (life, destiny, always); echo a concrete image from the opening instead")
    first_words = [p.split()[0] for p in ph if p.split()]
    from collections import Counter
    c = Counter(first_words).most_common(1)[0]
    if c[1] > max(5, n // 3): w.append(f"{c[1]} lines start with the same word ('{c[0]}'); vary the rhythm")
    return w
