#!/usr/bin/env python3
"""Wardrobe and character audit: one real rendered frame per panel for a cast member (flat look): 5 shot sizes, 8 poses, side and back views.
Usage: python3 qa/audit_wardrobe.py <cast_id> OUT.png [panel,panel,...]     (run from the repo root; ~30 s per character). Inspect the PNG by eye: no automatic verdict."""
import json, os, sys, tempfile, shutil
os.environ.setdefault("VF_LOOK", "flat")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_cast_sheet as M
from PIL import Image, ImageDraw
ROOT = M.ROOT
PANELS = [(s, s, "stand", "neutral", 1.0) for s in ("wide", "medium", "close", "bust", "face")] + [("side", "medium", "stand", "neutral", 0.0), ("back", "medium", "stand", "neutral", 3.14)] + \
         [(p, "medium", p, "neutral", .8) for p in ("sit", "point", "cross_arms", "hands_up", "kneel", "facepalm", "turn_away", "run")]
def run(cid, out, only=None):
    global PANELS
    if only: PANELS = [q for q in PANELS if q[0] in only]
    cast = json.load(open(os.path.join(ROOT, "stories/cast/cast.json"))); c = M.find(cast, cid); tmp = tempfile.mkdtemp(); fr = M.render_frames(cid, c, PANELS, tmp)
    ims = [Image.open(f) for f in fr]; W, H = ims[0].size; cw, ch = 300, 480; cols = 5; rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (cw * cols, 40 + ch * rows), "#ddd"); d = ImageDraw.Draw(S); d.text((8, 10), f"{cid}: {c['role'][:90]}", fill="black", font=M.font(18))
    for i, im in enumerate(ims):
        box = (0, 150, W, 1050) if PANELS[i][1] in ("wide", "medium") else (40, 200, W - 40, 900)
        t = im.crop(box).resize((cw - 6, ch - 26)); S.paste(t, ((i % cols) * cw + 3, 40 + (i // cols) * ch)); d.text(((i % cols) * cw + 6, 40 + (i // cols) * ch + ch - 24), PANELS[i][0], fill="black", font=M.font(16))
    S.save(out); shutil.rmtree(tmp, ignore_errors=True); return out
if __name__ == "__main__": print(run(sys.argv[1], sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None))
