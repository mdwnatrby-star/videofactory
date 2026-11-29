"""Voices unit: join per-line WAVs (same format) in order with lead-in, gaps and tail. Returns phrase_starts (seconds) for the story."""
import wave

def assemble(paths, out, gap=.55, lead=.6, tail=2.0):
    ws = [wave.open(p) for p in paths]; pr = ws[0].getparams()
    for w in ws:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (pr.framerate, pr.nchannels, pr.sampwidth): raise ValueError("all line files must share one format")
    fs, bw = pr.framerate, pr.nchannels * pr.sampwidth; sil = lambda sec: b"\0" * (int(sec * fs) * bw)
    o = wave.open(out, "wb"); o.setparams(pr); o.writeframes(sil(lead)); starts, t = [], lead
    for i, w in enumerate(ws):
        starts.append(round(t, 3)); d = w.readframes(w.getnframes()); o.writeframes(d); t += w.getnframes() / fs
        if i < len(ws) - 1: o.writeframes(sil(gap)); t += gap
    o.writeframes(sil(tail)); o.close(); [w.close() for w in ws]
    starts[0] = 0
    return {"phrase_starts": starts, "total_seconds": round(t + tail, 2), "line_seconds": [round(w_, 2) for w_ in [wave.open(p).getnframes() / fs for p in paths]]}
