"""Retention lint: craft checks for short vertical videos. Returns warnings (not errors). Estimates only; the render's QA report has measured numbers."""
CPS = 13.0  # rough spoken Arabic characters per second, used only before audio exists

def check(story, style, platform=None):
    w = []; ph = story.get("phrases") or []
    if not ph: return w
    est = sum(len(p) for p in ph) / CPS + .35 * len(ph)
    if platform and platform != "generic" and not 55 <= est <= 100:
        w.append(f"estimated length {est:.0f}s; target for {platform} is 60 to 90 s (the measured length after the voice is what counts)")
    first = ph[0]
    if len(first) > 55: w.append("hook: first line is longer than 55 characters; open with a short, specific line (a question, a number, a contradiction)")
    if style == "stick":
        b = story.get("beats") or []
        if b:
            used = sum(1 for x in b if x)
            if used / len(b) < .7: w.append(f"only {used}/{len(b)} beats have a visual change; aim for a change every 1 to 2 lines to keep retention")
            run = 0
            for i, x in enumerate(b):
                run = 0 if x else run + 1
                if run >= 3: w.append(f"beats {i-2}..{i}: three lines in a row with no visual change"); break
            if not any(x and x.get("big") for x in b): w.append("no end card (`big`) in the last beat: end with a question or call to action")
            elif not (b[-1] or {}).get("big"): w.append("the end card should be the last beat")
            if sum(1 for x in b if x and x.get("hl")) < max(3, len(b) // 8): w.append("few red highlight words (`hl`); highlight the key word of the main lines")
            if not any(x and x.get("punch") for x in b): w.append("no `punch` beats (zoom hits); add 3 to 6 on the key lines")
    return w
