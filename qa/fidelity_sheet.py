#!/usr/bin/env python3
"""Character-fidelity side-by-side. For every character of a project: real rendered frames of the current cast (front, bust, side) next to the user's own sheet.
Usage: python3 qa/fidelity_sheet.py --project P --reference SHEET.jpg [SHEET2.jpg ...]
Writes P/artifacts/fidelity_side_by_side.png (gitignored: it contains the user's art, which stays out of the repo) and prints the sheet hashes for `vf.py org review --sheet-sha`.
A person looks at it. Nothing here judges the likeness."""
import argparse, json, os, sys, hashlib, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import audit_wardrobe as AW
from core import writers
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--reference", nargs="+", required=True); a = ap.parse_args()
    s = json.load(open(f"{a.project}/script.json", encoding="utf-8")); look = os.environ.get("VF_LOOK") or writers.compile_story(s).get("look") or "flat"; os.environ["VF_LOOK"] = look
    refs = [Image.open(r).convert("RGB") for r in a.reference]; shas = [hashlib.sha256(open(r, "rb").read()).hexdigest()[:16] for r in a.reference]
    rows = []; tmp = tempfile.mkdtemp()
    seen = set()
    for cid, c in s["characters"].items():
        ref = c.get("cast_ref")
        if ref in seen: continue
        seen.add(ref)
        if not ref: print(f"skip {cid}: inline cast, no library id to render"); continue
        out = os.path.join(tmp, cid + ".png"); AW.run(ref, out, ["medium", "bust", "side"]); rows.append((cid, ref, Image.open(out)))
    H = 600; rimgs = [r.resize((int(r.width * H / r.height), H)) for r in refs]; W = sum(r.width for r in rimgs) + 20
    sheet_w = max(W, max(r[2].width for r in rows)); S = Image.new("RGB", (sheet_w, 40 + H + sum(r[2].height + 30 for r in rows)), "white"); d = ImageDraw.Draw(S)
    d.text((8, 8), "TOP: the user's sheet (reference, not stored in the repo).  BELOW: the repo's characters as rendered now (look=%s)." % look, fill="black")
    x = 0
    for r in rimgs: S.paste(r, (x, 40)); x += r.width + 10
    y = 40 + H + 10
    for cid, ref, im in rows: d.text((8, y), f"project character '{cid}' = library '{ref}'", fill="black"); S.paste(im, (0, y + 20)); y += im.height + 30
    os.makedirs(f"{a.project}/artifacts", exist_ok=True); out = f"{a.project}/artifacts/fidelity_side_by_side.png"; S.save(out)
    print(out); print("sheet sha:", " ".join(shas))
if __name__ == "__main__": main()
