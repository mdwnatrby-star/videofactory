"""Voice analysis: per-frame loudness envelope and phrase start times.
Phrase starts are ESTIMATED from silence gaps (the N-1 longest gaps), not word-level alignment.
If too few gaps are found, phrases are spread proportionally to their character counts."""
import subprocess, json
import numpy as np

def load_mono(path, sr=24000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32), sr

def analyze(voice_path, phrases, fps=24, tail=0.5):
    x, sr = load_mono(voice_path)
    dur = len(x) / sr + tail
    nfr = int(round(dur * fps))
    hop = sr / fps
    env = np.zeros(nfr)
    for i in range(nfr):
        a = int(i * hop); b = int((i + 1) * hop); seg = x[a:b]
        env[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
    env = env / (env.max() + 1e-9) * 1.2
    thr = 0.06
    quiet = env < thr
    # speech region
    loud = np.where(~quiet)[0]
    n = len(phrases)
    starts = [0.0]
    if n > 1 and len(loud):
        first, last = loud[0], loud[-1]
        runs = []; i = first
        while i < last:
            if quiet[i]:
                j = i
                while j < last and quiet[j]: j += 1
                runs.append((j - i, j)); i = j
            else: i += 1
        runs = [r for r in runs if r[0] >= 3]
        if len(runs) >= n - 1:
            pick = sorted(sorted(runs, reverse=True)[: n - 1], key=lambda r: r[1])
            starts += [max(0, r[1] - 1) / fps for r in pick]
        else:
            starts = None
    else:
        starts = None if n > 1 else [0.0]
    if starts is None:
        w = np.array([max(1, len(p)) for p in phrases], float); c = np.concatenate([[0], np.cumsum(w)]) / w.sum()
        s0 = (loud[0] / fps) if len(loud) else 0
        starts = [0.0] + [s0 + (dur - tail - s0) * c[i] for i in range(1, n)]
        method = "proportional"
    else:
        method = "silence-gaps"
    return {"dur": round(dur, 3), "fps": fps, "pt": [round(s, 3) for s in starts], "env": [round(float(v), 3) for v in env], "method": method}

def word_times(t, phrases, snap=0.12):
    """Per-phrase word start times. Start from length-proportional guesses over the phrase's speech span,
    then snap each inner boundary to the quietest envelope frame within +-snap seconds (syllable/word dips).
    Still an ESTIMATE, usually tighter than pure proportion; use story.word_starts to override."""
    env, fps, pt = t["env"], t["fps"], t["pt"]
    out = []
    for p, ph in enumerate(phrases):
        words = ph.split(" ")
        a = int(pt[p] * fps); e = int(pt[p + 1] * fps) if p + 1 < len(pt) else len(env)
        last = a
        for i in range(a, min(e, len(env))):
            if env[i] > .08: last = i
        t0 = pt[p]; t1 = max(t0 + .4, (last + 1) / fps)
        tot = sum(len(w) + 1 for w in words); cum = 0; ws = []
        for w in words:
            ws.append(t0 + (t1 - t0) * cum / tot); cum += len(w) + 1
        k = int(snap * fps)
        for i in range(1, len(ws)):
            c = int(round(ws[i] * fps)); lo = max(a, c - k); hi = min(len(env) - 1, c + k)
            if hi > lo:
                m = min(range(lo, hi + 1), key=lambda j: (env[j], abs(j - c)))
                ws[i] = max(ws[i - 1] + .08, (m + 1) / fps)
        out.append([round(v, 3) for v in ws] + [round(t1, 3)])
    return out

def write_js(t, path):
    wt = t.get("wt") or []
    open(path, "w").write(f"const FPS={t['fps']};const DUR={t['dur']};const PT={json.dumps(t['pt'])};const ENV={json.dumps(t['env'])};const WT={json.dumps(wt)};\n")
