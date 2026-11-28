"""Automated QA. These are measurements, not a substitute for watching/listening to the video."""
import subprocess, json, re, glob, os
import numpy as np
from scipy import signal

def run(mp4, voice_norm, frames_dir, fps, report_path, style=None):
    r = {}
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", mp4], capture_output=True, text=True).stdout)
    v = [s for s in p["streams"] if s["codec_type"] == "video"][0]; a = [s for s in p["streams"] if s["codec_type"] == "audio"][0]
    r["video"] = {"codec": v["codec_name"], "size": f'{v["width"]}x{v["height"]}', "fps": v["r_frame_rate"], "frames": v.get("nb_frames"), "duration": v.get("duration")}
    r["audio"] = {"codec": a["codec_name"], "duration": a.get("duration")}
    r["frames_rendered"] = len(glob.glob(os.path.join(frames_dir, "*.jpg")))
    e = subprocess.run(["ffmpeg", "-nostats", "-i", mp4, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary"):]
    m = re.search(r"I:\s+(-?[\d.]+) LUFS", s); r["loudness_LUFS"] = float(m.group(1)) if m else None
    m = re.search(r"Peak:\s+(-?[\d.]+) dBFS", s); r["true_peak_dBFS"] = float(m.group(1)) if m else None
    # voice sync (cross-correlation of the file's audio against the normalized voice)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", "6000", "-f", "f32le", "-"], capture_output=True).stdout
    ref = subprocess.run(["ffmpeg", "-v", "error", "-i", voice_norm, "-ac", "1", "-ar", "6000", "-f", "f32le", "-"], capture_output=True).stdout
    m_ = np.frombuffer(raw, np.float32); v_ = np.frombuffer(ref, np.float32); L = min(len(m_), len(v_))
    c = signal.correlate(m_[:L], v_[:L], mode="full", method="fft"); r["voice_lag_ms"] = round((np.argmax(c) - (L - 1)) / 6000 * 1000, 1)
    # frozen / black segments
    f = subprocess.run(["ffmpeg", "-nostats", "-i", mp4, "-vf", f"freezedetect=n=0.001:d={4.0 if style == 'stick' else 1.0},blackdetect=d=0.2:pix_th=0.05", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    r["freeze_segments"] = len(re.findall("freeze_start", f)); r["black_segments"] = len(re.findall("black_start", f))
    # text overflow flags from the renderer
    ov = []
    for q in glob.glob(os.path.join(frames_dir, "_qa_*.json")): ov += json.load(open(q))
    r["text_overflow_flags"] = ov
    ok = (abs(r["voice_lag_ms"]) < 25 and r["freeze_segments"] == 0 and r["black_segments"] == 0 and not ov and r["loudness_LUFS"] is not None and abs(r["loudness_LUFS"] + 16) < 1.5)
    r["automated_pass"] = bool(ok)
    r["note"] = "Automated measurements only. Playback and listening review are NOT included."
    json.dump(r, open(report_path, "w"), ensure_ascii=False, indent=1)
    return r

def contact_sheet(mp4, out_png, dur, cols=8, per_sec=1):
    rows = int(np.ceil(dur * per_sec / cols))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", f"fps={per_sec},scale=180:320,tile={cols}x{rows}", "-frames:v", "1", out_png], check=True)
