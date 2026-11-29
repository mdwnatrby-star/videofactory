"""Voice sheet: the numbered list a voice agent or a person records. One row per line, in order, with the voice profile of the speaker."""
from .check import validate, errors

def voice_sheet(script):
    errs = errors(validate(script))
    if errs: raise ValueError("script has errors; fix them before recording voices")
    rows, n = [], 0
    for s in script["scenes"]:
        for l in s["lines"]:
            n += 1; v = script["characters"][l["speaker"]]["voice"]
            rows.append({"n": n, "file": f"{n:02d}.wav", "scene": s["id"], "speaker": l["speaker"], "to": l.get("to"), "voice": {"gender": v["gender"], "age": v["age"], "pace": v.get("pace", "normal"), "style": v["style"]},
                         "delivery": {"mood": l["mood"], "intent": l["intent"], "subtext": l["subtext"]}, "text": l["text"]})
    return rows
