"""Modern Stickman story renderer: vf-script/1 script.json -> vertical 720x1280 video with Arabic karaoke captions.
  python3 modern_stickman/story.py --project P --out OUT.mp4 [--list] [--seconds N]
VOICE HOOK (no speech is built into this repo): the operating agent makes the audio with whatever speech it has and drops one WAV per line in
  <project>/voice/NN.wav   (NN = the line's number in the whole script, 01, 02, ...; `--list` prints the numbers, speakers and Arabic text)
A line with a WAV gets its real length, mouth and brow sync from the WAV. A line without one gets the placeholder tone (NOT speech) so the pipeline always runs.
Characters: script characters[id]["ms"] = id from the library, or script "cast": {id: spec}, or else a character is generated from the id (same id, same look).
Places: scene["ms_place"] = a places.spec dict, or scene "world" + "light" are mapped (street, room, field->park; warm->dusk). Needs pycairo, Pillow with raqm, numpy, scipy, ffmpeg."""
import re, io, os, sys, json, math, hashlib, subprocess, argparse, tempfile, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont
import stick, sheet, places, voice
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, GY, FPS, K = 720, 1280, 880, 24, 1.15
FONT = os.path.join(ROOT, "fonts", "NotoKufiArabic-Bold.ttf")
WORLD = {"street": "street", "room": "room", "field": "park", "park": "park", "cafe": "cafe", "market": "market", "office": "office", "rooftop": "rooftop", "desert": "desert"}
LIGHT = {"warm": "dusk", "day": "day", "night": "night", "dawn": "dawn", "dusk": "dusk", "cold": "night"}
EYE = {"worried": "worried", "sad": "soft", "afraid": "wide", "angry": "narrow", "tense": "narrow", "surprised": "wide", "soft": "soft", "calm": "steady"}
POSE = {"worried": ("plead", "open"), "angry": ("fist", "fist"), "sad": ("rest", "relax"), "afraid": ("guard", "open"), "surprised": ("raise", "open"), "tense": ("guard", "fist"), "calm": ("rest", "relax")}
def lines(sc):
    out = []; n = 0
    for si, s in enumerate(sc["scenes"]):
        for l in s.get("lines", []): n += 1; out.append((n, si, l))
    return out
def resolve_cast(sc):
    ms = {}
    for cid, c in sc["characters"].items():
        inline = (sc.get("cast") or {}).get(cid)
        if inline: stick.register(f"in_{cid}", inline); ms[cid] = f"in_{cid}"
        elif c.get("ms"):
            if c["ms"] not in stick.REG: raise SystemExit(f"character {cid}: '{c['ms']}' is not in the library {sorted(stick.REG)}")
            ms[cid] = c["ms"]
        else:
            seed = int(hashlib.sha256(cid.encode()).hexdigest()[:8], 16); fem = (c.get("voice") or {}).get("gender") == "female"
            taken = {stick.REG[v]["top"] for v in ms.values()}
            for k in range(30):          # keep the people in one story visually distinct
                sp = stick.seeded(seed + k, c.get("role", ""), fem)
                if sp["top"] not in taken: break
            stick.register(f"gen_{cid}", sp); ms[cid] = f"gen_{cid}"
    return ms
def place_for(s):
    if s.get("ms_place"): return s["ms_place"]
    return places.spec(WORLD.get(s.get("world", "street"), "street"), time=LIGHT.get(s.get("light", "day"), "day"), seed=abs(hash(s.get("id", ""))) % 97 if False else int(hashlib.sha256(s.get("id", "x").encode()).hexdigest()[:4], 16) % 97)
def wav_path(proj, n): return os.path.join(proj, "voice", f"{n:02d}.wav")
def load_audio(proj, n, text):
    p = wav_path(proj, n)
    if os.path.exists(p):
        y, sr = voice.read_wav(p)
        if sr != voice.SR: y = np.interp(np.arange(int(len(y) * voice.SR / sr)) * sr / voice.SR, np.arange(len(y)), y)
        return y, True
    words = max(1, len(text.split())); dur = 0.6 + 0.5 * words; syl = max(2, sum(1 for ch in text if ch.isalpha()) // 3)
    return voice.synth_line(syl, dur, 120 if hash(text) % 2 else 220, len(text)), False
def plan(proj, sc, seconds=None):
    """timeline: list of dicts per line with start/end seconds and audio; scenes with start times"""
    T = 0.6; tl = []; starts = {}; li = lines(sc)
    for n, si, l in li:
        if si not in starts: starts[si] = T
        y, real = load_audio(proj, n, l["text"]); d = len(y) / voice.SR
        tl.append(dict(n=n, si=si, l=l, t0=T, t1=T + d, y=y, real=real)); T += d + 0.45
        if seconds and T > seconds: break
    return tl, starts, T + 0.5
def wrap_ar(draw, text, font, maxw):
    """right-to-left word wrap. returns lines as lists of word indexes"""
    words = text.split(); lines_, cur = [], []
    sp = draw.textlength(" ", font=font, direction="rtl", features=["-kern"], language="ar") if False else font.size * 0.28
    for i, w in enumerate(words):
        cand = cur + [i]; wid = sum(draw.textlength(words[j], font=font, direction="rtl", language="ar") for j in cand) + sp * (len(cand) - 1)
        if wid > maxw and cur: lines_.append(cur); cur = [i]
        else: cur = cand
    if cur: lines_.append(cur)
    return words, lines_, sp
def clean(text): return re.sub(r"[.!:;]", "", text).strip()
def caption(img, text, active, who_color):
    text = clean(text)
    d = ImageDraw.Draw(img, "RGBA"); f = ImageFont.truetype(FONT, 50, layout_engine=ImageFont.Layout.RAQM)
    words, ls, sp = wrap_ar(d, text, f, W - 100); lh = 74; y0 = H - 250 - lh * (len(ls) - 1) / 2
    d.rounded_rectangle((26, y0 - 22, W - 26, y0 + lh * len(ls) + 4), 26, fill=(10, 10, 20, 170))
    for r, idxs in enumerate(ls):
        ws = [d.textlength(words[j], font=f, direction="rtl", language="ar") for j in idxs]; tot = sum(ws) + sp * (len(idxs) - 1); x = (W + tot) / 2
        for j, wd in zip(idxs, ws):
            x -= wd; col = who_color if j == active else (255, 255, 255, 255)
            d.text((x, y0 + r * lh), words[j], font=f, fill=col, direction="rtl", language="ar", stroke_width=3, stroke_fill=(10, 10, 20, 255)); x -= sp
def arm_for(mood, t_in):
    p, h = POSE.get(mood, ("rest", "relax")); tx, ty, _ = stick.POSES[p]; curl, sp = stick.HANDS[h]; return tx, ty, list(curl), sp
def render(proj, out, seconds=None, list_only=False):
    sc = json.load(open(os.path.join(proj, "script.json"), encoding="utf-8")); li = lines(sc)
    if list_only:
        for n, si, l in li: print(f"{n:02d}  voice/{n:02d}.wav  {'FOUND' if os.path.exists(wav_path(proj, n)) else 'placeholder'}  [{l['speaker']}]  {l['text']}")
        return 0
    ms = resolve_cast(sc); tl, starts, total = plan(proj, sc, seconds); N = int(total * FPS)
    used = sorted({ms[c] for s in sc["scenes"] for c in s.get("characters", [])})
    bgs = {}; cols = [(255, 214, 90, 255), (120, 220, 255, 255), (255, 150, 170, 255)]; cidx = {c: i for i, c in enumerate(sc["characters"])}
    def scene_at(t):
        k = 0
        for si, t0 in sorted(starts.items()):
            if t >= t0 - 0.0: k = si
        return k
    # mouth tracks per line
    for e in tl: e["mo"], e["mw"] = voice.mouth_track(e["y"], voice.SR, FPS, int((e["t1"] - e["t0"]) * FPS) + 2)
    tmp = tempfile.mkdtemp(prefix="msstory"); p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", tmp + "/silent.mp4"], stdin=subprocess.PIPE)
    prev_arm = {}
    for i in range(N):
        t = i / FPS; si = scene_at(t); s = sc["scenes"][si]
        def bg(k): 
            if k not in bgs: bgs[k] = places.render(place_for(sc["scenes"][k]), 0, W, H, GY)
            return bgs[k]
        b = places.render(place_for(s), t, W, H, GY) if place_for(s).get("weather", "clear") != "clear" else bg(si)
        lead = t - starts.get(si, 0)
        if si > 0 and lead < 0.5: b = places.blend(bg(si - 1), b, lead / 0.5, "fade", W, H)
        sur = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(sur); c.set_source_surface(b, 0, 0); c.paint()
        cur = next((e for e in tl if e["t0"] <= t < e["t1"] + 0.1), None)
        if cur and cur["si"] != si: cur = None
        chars = s.get("characters", []); n = len(chars)
        for k, ch in enumerate(chars):
            X = (s.get("staging", {}).get(ch, {}).get("x") or (k + 1) / (n + 1)) * W
            face = 0.45 if X < W / 2 else -0.45
            if n == 1: face = 0.3
            speaking = cur and cur["l"]["speaker"] == ch; mood = (cur["l"].get("mood") if speaking else "calm") or "calm"
            st = sheet.base(f=face, eye=EYE.get(mood, "steady"), gaze=(0.5 if face > 0 else -0.5, 0)); st["X"] = X; st["t"] = t
            st["bob"] = 1.2 * math.sin(t * 1.9 + k * 2); st["htilt"] = 0.03 * math.sin(t * 1.7 + k); st["blink"] = max(0, math.sin(math.pi * ((t + k * 0.37) % 3.4) / 0.14)) if (t + k * 0.37) % 3.4 < 0.14 else 0
            if speaking:
                j = min(int((t - cur["t0"]) * FPS), len(cur["mo"]) - 1); m = float(cur["mo"][j]); st["mouth"] = m; st["mwide"] = float(cur["mw"][j]); st["emph"] = m * 0.7; st["hdy"] = -2.5 * m
                tx, ty, curl, sp_ = arm_for(mood, 0); a = st["arms"]["n"]; a.update(dx=tx, dy=ty + 6 * m, curl=curl, spread=sp_)
            c.save(); c.translate(X, GY + 6); c.scale(1, 0.1); c.arc(0, 0, 60 * K, 0, 6.2832); c.restore(); c.set_source_rgba(0, 0, 0, 0.3); c.fill()
            stick.draw_char(c, ms[ch], st, GY, K)
        buf = io.BytesIO() if False else None
        im = Image.frombuffer("RGBA", (W, H), bytes(sur.get_data()), "raw", "BGRA", 0, 1).copy()
        if cur:
            words = clean(cur["l"]["text"]).split(); act = min(len(words) - 1, int(max(0, (t - cur["t0"])) / max(0.01, cur["t1"] - cur["t0"]) * len(words)))
            caption(im, cur["l"]["text"], act, cols[cidx.get(cur["l"]["speaker"], 0) % 3])
        r, g, bch, a = im.split(); p.stdin.write(Image.merge("RGBA", (bch, g, r, a)).tobytes())
    p.stdin.close(); p.wait()
    mix = np.zeros(int(total * voice.SR) + voice.SR)
    for e in tl: a0 = int(e["t0"] * voice.SR); mix[a0:a0 + len(e["y"])] += e["y"]
    voice.write_wav(tmp + "/voice.wav", np.clip(mix, -1, 1) * 0.9)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp + "/silent.mp4", "-i", tmp + "/voice.wav", "-c:v", "copy", "-c:a", "aac", "-shortest", out], check=True)
    os.makedirs(proj + "/artifacts", exist_ok=True)
    json.dump({"format": "vf-style-stamp/1", "style": stick.SPEC["style"], "rig_spec": stick.spec_hash(), "chars": {c: stick.char_hash(c) for c in used}, "video": os.path.basename(out),
               "voice": {"real_wavs": sum(1 for e in tl if e["real"]), "placeholder_lines": sum(1 for e in tl if not e["real"])}}, open(proj + "/artifacts/style_stamp.json", "w"), indent=1)
    qa(proj, out, total, tl, seconds)
    print(f"wrote {out}: {total:.1f}s, {len(tl)} lines, {sum(1 for e in tl if e['real'])} real WAVs, {sum(1 for e in tl if not e['real'])} placeholder"); return 0
def qa(proj, out, total, tl, seconds):
    """automated checks written next to the video (render/<name>_modern_stickman_qa.json); the production gate reads automated_pass"""
    import re
    try: tgt = json.load(open(proj + "/script.json", encoding="utf-8")).get("target_seconds") or [60, 90]
    except Exception: tgt = [60, 90]
    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", out], capture_output=True, text=True).stdout
    eb = subprocess.run(["ffmpeg", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    li = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb); tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)
    issues = []
    if "audio" not in pr: issues.append("no audio track")
    if "video" not in pr: issues.append("no video track")
    if seconds is None and not (tgt[0] * 0.9 <= total <= tgt[1] * 1.05): issues.append(f"length {total:.0f}s outside target {tgt[0]}-{tgt[1]}s")
    if seconds is not None: issues.append(f"partial preview ({seconds}s), not deliverable")
    real = sum(1 for e in tl if e["real"]); ph = len(tl) - real
    d = {"format": "vf-modern-stickman-qa/1", "automated_pass": not issues, "issues": issues, "duration_s": round(total, 1), "target_s": tgt, "lines": len(tl),
         "real_voice_lines": real, "placeholder_voice_lines": ph, "final_voice": ph == 0, "loudness_LUFS": float(li[-1]) if li else None, "true_peak_dBFS": float(tp[-1]) if tp else None,
         "voice_lag_ms": 0, "note": "captions and mouth are built from the same WAV timing; placeholder lines are a tone, not speech" if ph else "all lines use supplied WAVs"}
    json.dump(d, open(os.path.splitext(out)[0] + "_modern_stickman_qa.json", "w"), indent=1)
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--project", required=True); ap.add_argument("--out"); ap.add_argument("--list", action="store_true"); ap.add_argument("--seconds", type=float)
    a = ap.parse_args(); sys.exit(render(a.project, a.out, a.seconds, a.list))
