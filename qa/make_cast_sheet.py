#!/usr/bin/env python3
"""Render a character sheet for one cast member (stickman3d, ink look): 4 views, 6 emotions, 4 hand poses.
Usage: python3 qa/make_cast_sheet.py stories/cast/cast.json murad OUT.png [--lineup ids...]
Needs the repo's normal render dependencies. Each panel is one real rendered frame (not a mock-up)."""
import json, subprocess, sys, os, shutil, glob, tempfile
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24
VIEWS = [("front", 1.5708), ("three-quarter", .8), ("side", 0.0)]
EMOS = ["neutral", "happy", "sad", "angry", "worried", "surprised"]
HANDS = [("point", "point"), ("fist", "hands_up"), ("open", "open_hands"), ("wave", "wave")]

def find(cast, cid):
    for grp in ("heroes", "supporting"):
        if cid in cast.get(grp, {}): return cast[grp][cid]
    raise SystemExit("unknown id " + cid)

def story(cid, c, panels):
    beats = []
    for label, shot, pose, mood, yaw in panels:
        beats.append({"speaker": cid, "actors": [{"id": cid, "x": .5, "pose": pose, "mood": mood, "gaze": "toward", "dir": 1, "yaw": yaw}],
                      "visual": {"intent": "establish", "subtext": label, "action": label, "camera": {"shot": shot, "move": "hold", "focus": cid}}, "light": "warm", "weather": "none", "world": "studio"})
    cc = dict(c["cast"]); cc["voice_hz"] = 125
    return {"name": "sheet_" + cid, "lang": "ar", "genre": "philosophy", "visual_director": True, "captions": "karaoke", "progress_bar": False, "no_subtitles": True, "look": os.environ.get("VF_LOOK","ink"),
            "meta": {"title": "sheet", "fiction": True}, "arc": {"pain": 0, "turn": 1, "hope": 2},
            "cast": {cid: cc}, "phrases": ["كلمة قصيرة."] * len(beats), "scenes": [{"type": "stick", "from": 0, "world": "studio", "visual_language": "stickman3d"}], "beats": beats}

def render_frames(cid, c, panels, tmp):
    sp = os.path.join(tmp, "story.json"); json.dump(story(cid, c, panels), open(sp, "w"), ensure_ascii=False)
    out = os.path.join(tmp, "o")
    def run(fr):
        shutil.rmtree(out, ignore_errors=True)
        return subprocess.run([sys.executable, os.path.join(ROOT, "vf.py"), "render", "--story", sp, "--style", "stickman3d", "--placeholder-voice", "--frames", fr, "--out", out], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    r0 = run("0:1"); print(r0.stdout.decode()[-500:]) if not os.path.exists(os.path.join(out,"work","timing.json")) else 0; t = json.load(open(os.path.join(out, "work", "timing.json"))); pt = t["pt"]; ends = pt[1:] + [t["dur"]]
    frames = []
    for i, (a, b) in enumerate(zip(pt, ends)):
        f = max(0, int((b - .12) * FPS)); run("%d:%d" % (f, f + 1)); fs = glob.glob(os.path.join(out, "work", "frames", "*.jpg"))
        p = os.path.join(tmp, "p%02d.jpg" % i); shutil.copy(fs[0], p); frames.append(p)
    return frames

def font(sz):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()

def sheet(cid, c, out):
    panels = [(n, "medium", "stand", "neutral", y) for n, y in VIEWS] + [(e, "close", "stand", e, 1.15) for e in EMOS] + [(n, "medium", p, "neutral", 1.0) for n, p in HANDS]
    tmp = tempfile.mkdtemp(); fr = render_frames(cid, c, panels, tmp); labels = [p[0] for p in panels]
    ims = [Image.open(f) for f in fr]; W, H = ims[0].size
    cw, chh = 330, 520; M = Image.new("RGB", (cw * 6, 90 + chh * 3 + 150), "#e8dcc0"); d = ImageDraw.Draw(M)
    d.text((14, 8), "%s  (%s)  -  %s" % (c["name_en"], c["name_ar"] and "hero/support", c["role"][:110]), fill="#2b2118", font=font(22))
    d.text((14, 44), "Silhouette: %s   Signature: %s" % (c["silhouette"], c["signature"]), fill="#2b2118", font=font(17))
    def put(im, box, lab, x, y, crop):
        im = im.crop(crop).resize((cw - 10, chh - 30)); M.paste(im, (x + 5, y)); d.text((x + 8, y + chh - 28), lab, fill="#2b2118", font=font(17))
    full = (0, 180, W, 1000); head = (60, 250, W - 60, 760); hand = (0, 260, W, 860)
    for i in range(3): put(ims[i], None, labels[i], i * cw, 90, full)
    for i in range(6): put(ims[3 + i], None, labels[3 + i], i * cw, 90 + chh, head)
    for i in range(4): put(ims[9 + i], None, labels[9 + i], i * cw, 90 + chh * 2, full)
    M = M.crop((0, 0, cw * 6, 90 + chh * 3)); M.save(out); shutil.rmtree(tmp, ignore_errors=True); return out

if __name__ == "__main__":
    cast = json.load(open(sys.argv[1])); cid = sys.argv[2]; out = sys.argv[3]
    print(sheet(cid, find(cast, cid), out))
