"""Placeholder voice: speech-like tone bursts (syllable-rate amplitude modulation on a buzzy carrier),
one burst per phrase, length proportional to character count. NOT speech. Use a real WAV for real videos."""
import numpy as np
from scipy.io import wavfile
from scipy import signal

def make(phrases, out, sr=48000, cps=14.0, gap=0.45, lead=0.3, pitches=None):
    rng = np.random.default_rng(1)
    parts = [np.zeros(int(lead * sr), np.float32)]
    for pi, p in enumerate(phrases):
        d = max(0.6, len(p) / cps)
        t = np.arange(int(d * sr)) / sr
        base = (pitches[pi] if pitches and pitches[pi] else 120)
        f0 = base + 25 * np.sin(2 * np.pi * 0.7 * t) + 10 * rng.standard_normal()
        ph = 2 * np.pi * np.cumsum(f0) / sr
        car = signal.sawtooth(ph) * 0.5
        syl = 0.55 + 0.45 * np.abs(np.sin(np.pi * 4.2 * t + rng.random() * 3))
        b, a = signal.butter(2, [300 / (sr / 2), 2800 / (sr / 2)], "band")
        v = signal.lfilter(b, a, car) * syl
        env = np.minimum(1, np.minimum(t / 0.05, (d - t) / 0.08))
        parts.append((v * env * 0.6).astype(np.float32)); parts.append(np.zeros(int(gap * sr), np.float32))
    y = np.concatenate(parts); y = y / (np.abs(y).max() + 1e-9) * 0.7
    wavfile.write(out, sr, (y * 32767).astype(np.int16))
