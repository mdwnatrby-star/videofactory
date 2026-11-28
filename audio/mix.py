"""Audio engineering: loudnorm voice, synthesized bed + SFX per style profile, envelope ducking, soft limit, final loudnorm."""
import numpy as np, subprocess
from scipy.io import wavfile
from scipy import signal
SR = 48000

def _rd(p):
    sr, x = wavfile.read(p); return x.astype(np.float32) / 32768

def loudnorm_voice(src, dst, I=-16, TP=-1.5):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"loudnorm=I={I}:TP={TP}:LRA=7", "-ar", str(SR), "-ac", "1", dst], check=True)

def cue_times(sc, nitems):
    d = sc["t1"] - sc["t0"]
    return [sc["t0"] + .3 + max(.2, d - .8) * f for f in nitems]

def build(story, timing, voice_norm, style, out_wav, tmp, music=None, lufs=-16):
    v = _rd(voice_norm); N = int(timing["dur"] * SR); v = np.pad(v, (0, max(0, N - len(v))))[:N]
    rng = np.random.default_rng(5); tt = np.arange(N) / SR
    def noise(n): return rng.standard_normal(n).astype(np.float32)
    def filt(x, kind, f, order=2):
        b, a = signal.butter(order, np.array(f) / (SR / 2), kind); return signal.lfilter(b, a, x).astype(np.float32)
    def place(buf, s, t0, g=1):
        i = int(t0 * SR)
        if i < 0: s = s[-i:]; i = 0
        j = min(N, i + len(s))
        if j > i: buf[i:j] += s[: j - i] * g
    def whoosh(d=.7, up=True):
        n = int(d * SR); x = noise(n); out = np.zeros(n, np.float32); k = 24
        for s in range(k):
            a = s * n // k; b = (s + 1) * n // k; u = s / k; fc = (300 + 3500 * u) if up else (3800 - 3300 * u); out[a:b] = filt(x[a:b], 'band', [fc * .7, fc * 1.4])
        return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 * 3
    def boom(d=1.4, f=48):
        n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * np.exp(-t * 1.5) + 28) / SR; return (np.sin(ph) * np.exp(-t * 3)).astype(np.float32) * 1.2
    def tick(f=1800, d=.08):
        n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 60)).astype(np.float32) * .5
    def pop(f=420, d=.18):
        n = int(d * SR); t = np.arange(n) / SR; fr = f * (1 + 1.2 * np.exp(-t * 30)); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 22)).astype(np.float32) * .7
    def riser(d=1.5):
        n = int(d * SR); return filt(noise(n), 'high', [1500]) * np.linspace(0, 1, n) ** 2 * .6
    def chime(f, d=1.2):
        n = int(d * SR); t = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 3)).astype(np.float32) * .25
    # voice envelope for ducking
    a = np.abs(v); b, aa = signal.butter(2, 8 / (SR / 2)); e = signal.filtfilt(b, aa, a); e = np.clip(e / (e.max() + 1e-9) * 2.2, 0, 1)
    duck = 1 - .65 * e
    cuts = [s["t0"] for s in story["scenes"]]
    bed = np.zeros(N, np.float32)
    if style == "documentary":
        pad = np.zeros(N, np.float32)
        for f, g in [(55, .5), (82.4, .35), (110, .3), (164.8, .18), (220, .12), (261.6, .1)]:
            pad += np.sin(2 * np.pi * f * tt + 3 * np.sin(2 * np.pi * .1 * tt)) * g * (1 + .25 * np.sin(2 * np.pi * (.07 + f / 2000) * tt + f))
        bed = pad * .45 + filt(noise(N), 'band', [200, 900]) * (.5 + .5 * np.sin(2 * np.pi * .11 * tt + 1)) * .35 + filt(noise(N), 'band', [1200, 2800]) * (.4 + .4 * np.sin(2 * np.pi * .17 * tt)) * .08
        place(bed, boom(2.0, 55), 0, .9)
        for i, c in enumerate(cuts[1:], 1):
            place(bed, whoosh(.9, True), c - .4, .5)
            if i % 2: place(bed, boom(1.4, 55), c, .6)
        for sc in story["scenes"]:
            if sc["type"] == "steps":
                for k in range(len(sc["steps"])): place(bed, chime([523, 659, 784, 1046, 1175][k % 5]), sc["cue"][k] if "cue" in sc else sc["t0"] + sc["d"] * (.12 + .8 * (k + .6) / len(sc["steps"])), .9)
            if sc["type"] == "timeline": place(bed, boom(2.2, 45), sc["t1"] - 1.4, .8)
        gain = .55
    elif style == "infographic":
        for i in range(int(timing["dur"] / .5)):
            place(bed, tick(1400 if i % 2 else 900, .06), i * .5, .22)
            if i % 4 == 0: place(bed, boom(.35, 90), i * .5, .18)
        bed += sum(np.sin(2 * np.pi * f * tt) * g * (.6 + .4 * np.sin(2 * np.pi * .25 * tt)) for f, g in [(110, .4), (165, .25), (220, .2)]).astype(np.float32) * .18
        place(bed, boom(1.0, 70), 0, 1.0)
        for c in cuts[1:]: place(bed, whoosh(.55, True), c - .3, .55)
        for sc in story["scenes"]:
            items = sc.get("chips") or sc.get("steps") or sc.get("items") or sc.get("labels") or []
            for k in range(len(items)): place(bed, pop(380 + 60 * k), cue_times(sc, [k / max(1, len(items)) * .85])[0], .6)
            place(bed, pop(300), sc["t0"] + .1, .8)
        gain = .7
    elif style == "spatial3d":
        pad = (np.sin(2 * np.pi * 55 * tt) * .18 + np.sin(2 * np.pi * 82.4 * tt) * .12) * (.65 + .35 * np.sin(2 * np.pi * .07 * tt))
        bed = pad + filt(noise(N), 'band', [180, 700]) * .035
        for i, c in enumerate(cuts):
            if i: place(bed, whoosh(.8, True), c - .35, .28)
        for sc in story["scenes"]:
            for i, obj in enumerate(sc.get("objects") or []):
                if obj.get("motion") in ("pulse", "orbit", "spin"):
                    place(bed, chime([392, 494, 587, 659][i % 4], .7), sc["t0"] + .25 + i * .12, .13)
        gain = .42
    elif style == "hybrid":
        # One continuous bed; restrained accents follow each scene's selected renderer.
        bed = (np.sin(2 * np.pi * 55 * tt) * .12 + np.sin(2 * np.pi * 82.4 * tt) * .08) * (.7 + .3 * np.sin(2 * np.pi * .08 * tt))
        bed += filt(noise(N), 'band', [180, 900]) * .025
        for i, sc in enumerate(story["scenes"]):
            profile, t0 = sc.get("visual_language", "infographic"), sc["t0"]
            if profile == "documentary":
                place(bed, boom(1.0, 52), t0, .35)
                if i: place(bed, whoosh(.7, True), t0 - .3, .24)
            elif profile == "infographic":
                place(bed, pop(420), t0 + .08, .28)
                items = sc.get("chips") or sc.get("steps") or sc.get("items") or sc.get("labels") or []
                for k in range(min(6, len(items))): place(bed, tick(1100 + k * 120, .055), t0 + .35 + k * .18, .14)
            elif profile == "news":
                place(bed, pop(270), t0 + .06, .3)
                place(bed, tick(1900, .045), t0 + .28, .16)
            elif profile == "spatial3d":
                place(bed, chime(392 + (i % 4) * 65, .9), t0 + .18, .22)
                if i: place(bed, whoosh(.8, True), t0 - .3, .2)
            elif profile in ("stick", "stickman3d"):
                place(bed, tick(340, .08), t0 + .1, .12)
        gain = .48
    elif style in ("stick", "stickman3d"):
        bed = filt(noise(N), 'band', [60, 400]) * .05
        place(bed, boom(.5, 60), 0, .0)
        for i, b in enumerate(story.get("beats") or []):
            if not b: continue
            t0 = timing["pt"][i]
            if b.get("fade"): place(bed, whoosh(.5, False), t0 - .25, .35)
            if b.get("label"): place(bed, tick(1500, .06), t0 + .05, .5)
            for n, pr in enumerate(b.get("props") or []):
                tb = t0 + (pr["delay"] if pr.get("delay") is not None else n * .18)
                if pr.get("enter", "drop") == "drop": place(bed, boom(.25, 120), tb + .42, .55)
                elif pr.get("enter") == "pop": place(bed, pop(500), tb, .5)
            for ad in b.get("actors") or []:
                if ad.get("x") is not None: place(bed, tick(300, .1), t0 + (ad.get("delay") or 0), .15)
        if style == "stickman3d":
            # generated ambience and foley (no samples): world tone, rain, footsteps, thuds. Deterministic.
            def step(heavy=False):
                n = int(.14 * SR); t = np.arange(n) / SR
                th = (np.sin(2 * np.pi * (95 if heavy else 130) * t) * np.exp(-t * 38)).astype(np.float32)
                return th * .9 + filt(noise(n), 'low', [900]) * np.exp(-t * 55) * .5
            def coin():
                n = int(.5 * SR); t = np.arange(n) / SR
                return ((np.sin(2 * np.pi * 2637 * t) + .6 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 9)).astype(np.float32) * .18
            beats = story.get("beats") or []; pt = timing["pt"]; dur = timing["dur"]
            ends = [pt[i + 1] if i + 1 < len(pt) else dur for i in range(len(pt))]
            world = (story["scenes"][0].get("world") if story.get("scenes") else None) or "studio"
            env_w = np.zeros(N, np.float32); wmap = {}
            rain_on = np.zeros(N, np.float32); weather = "none"
            amb = {"street": (filt(noise(N), 'band', [70, 260]) * .9, .09), "room": (filt(noise(N), 'band', [90, 400]) * .5, .03),
                   "field": (filt(noise(N), 'band', [250, 1400]) * (.5 + .5 * np.sin(2 * np.pi * .13 * tt)), .06),
                   "studio": (filt(noise(N), 'band', [80, 300]) * .4, .02), "void": (np.sin(2 * np.pi * 61 * tt).astype(np.float32) * .5, .03)}
            amb["cliff"] = amb["field"]
            for i, b in enumerate(beats):
                a0, a1 = int(pt[i] * SR), min(N, int(ends[i] * SR))
                if b and b.get("world"): world = b["world"]
                if b and b.get("weather"): weather = b["weather"]
                if a1 <= a0: continue
                src, g = amb.get(world, amb["studio"]); bed[a0:a1] += src[a0:a1] * g
                if weather == "rain": rain_on[a0:a1] = 1
                if not b: continue
                t0, t1 = pt[i], ends[i]
                for ad in b.get("actors") or []:
                    if ad.get("show") is False: continue
                    pose = ad.get("pose")
                    if pose in ("walk", "run"):
                        gap = .55 if pose == "walk" else .3; k = 0; tt0 = t0 + (ad.get("delay") or 0) + .1
                        while tt0 < min(t1, t0 + 3.2): place(bed, step(pose == "run"), tt0, .35 if k % 2 else .28); tt0 += gap; k += 1
                    if pose == "fall": place(bed, boom(.6, 70), t0 + .35, .9); place(bed, filt(noise(int(.3 * SR)), 'low', [600]), t0 + .35, .5)
                    if pose == "hug": place(bed, filt(noise(int(.5 * SR)), 'band', [800, 3000]) * np.hanning(int(.5 * SR)).astype(np.float32), t0 + .15, .12)
                for pr in b.get("props") or []:
                    if pr.get("type") == "coin": place(bed, coin(), t0 + .45, .8)
                    if pr.get("type") == "door": place(bed, boom(.4, 85), t0 + .3, .6)
            if rain_on.any():
                r = rain_on.copy(); k = int(.8 * SR); r = np.convolve(r, np.ones(k, np.float32) / k, 'same')
                rn = filt(noise(N), 'band', [1800, 7500]) * .075 + filt(noise(N), 'band', [300, 900]) * .05
                rn = rn * (.85 + .15 * np.sin(2 * np.pi * .21 * tt)); bed += rn * r
        gain = .8
    else:  # news
        bed = filt(noise(N), 'band', [80, 300]) * .12 + np.sin(2 * np.pi * 73.4 * tt) * .08
        for i in range(int(timing["dur"] / 1.0)): place(bed, tick(2200, .04), i * 1.0, .12)
        for c in cuts: place(bed, whoosh(.4, True), c - .25, .6); place(bed, pop(260), c, .5)
        gain = .7
    bed = bed * duck * gain
    if music:  # optional music bed: looped to length, about -20 dB under the voice, ducked while speaking, faded in and out
        mp = f"{tmp}/music_in.wav"; subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", music, "-ac", "1", "-ar", str(SR), "-af", "loudnorm=I=-26:TP=-3", mp], check=True)
        mu = _rd(mp); mu = np.tile(mu, int(np.ceil(N / max(1, len(mu)))))[:N]
        fade = np.minimum(1, np.minimum(tt / 1.0, (timing["dur"] - tt) / 2.0)).astype(np.float32)
        bed = bed + mu * (1 - .5 * e) * fade * 1.0
    mix = np.tanh((v + bed) * 1.1) / np.tanh(1.1)
    raw = f"{tmp}/mix_raw.wav"; wavfile.write(raw, SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    wavfile.write(f"{tmp}/bed_only.wav", SR, (np.clip(bed, -1, 1) * 32767).astype(np.int16))
    # two-pass loudnorm so the integrated loudness lands on the target (one pass often misses by 1 to 2 LU)
    import json as _j, re as _re
    tgt = f"I={lufs}:TP=-1.5:LRA=8"; pre = "acompressor=threshold=-24dB:ratio=4:attack=3:release=80:makeup=4,volume=4dB,alimiter=limit=0.84:level=false,"
    r1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", pre + f"loudnorm={tgt}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    try:
        ms = _j.loads(r1[r1.rindex("{"):r1.rindex("}") + 1])
        af = pre + f"loudnorm={tgt}:measured_I={ms['input_i']}:measured_TP={ms['input_tp']}:measured_LRA={ms['input_lra']}:measured_thresh={ms['input_thresh']}:offset={ms['target_offset']}:linear=true"
    except Exception: af = pre + f"loudnorm={tgt}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ar", str(SR), "-ac", "1", out_wav], check=True)
