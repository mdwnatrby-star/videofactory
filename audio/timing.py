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

def write_js(t, path):
    open(path, "w").write(f"const FPS={t['fps']};const DUR={t['dur']};const PT={json.dumps(t['pt'])};const ENV={json.dumps(t['env'])};\n")
