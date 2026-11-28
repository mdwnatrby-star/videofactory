import copy, glob, json, os, shutil, subprocess, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core import validate as VAL
from core.director import resolve_style

def story():
    return json.load(open(os.path.join(ROOT, "stories", "demo_stickman3d_poses.json"), encoding="utf-8"))

class Stickman3dValidation(unittest.TestCase):
    def test_demo_is_valid(self):
        self.assertEqual(VAL.check(story(), "stickman3d"), [])
    def test_khubz_3d_story_is_valid(self):
        s = json.load(open(os.path.join(ROOT, "stories", "emotional", "khubz_ummi_3d.json"), encoding="utf-8"))
        self.assertEqual(VAL.check(s, "stickman3d"), [])
    def test_legacy_stick_story_runs_in_3d(self):
        s = json.load(open(os.path.join(ROOT, "stories", "emotional", "khubz_ummi_visual.json"), encoding="utf-8"))
        self.assertEqual(VAL.check(s, "stickman3d"), [])
    def test_bad_values_are_reported(self):
        s = story(); s["beats"][0]["world"] = "moon"; s["beats"][1]["light"] = "neon"; s["beats"][2]["actors"][0]["z"] = 5
        s["beats"][3]["visual"]["camera"]["from"] = "ghost"; s["beats"][4]["visual"]["camera"]["angle"] = "left"
        errs = " | ".join(VAL.check(s, "stickman3d"))
        for needle in ("world must be", "light must be", "z must be", "camera.from", "camera.angle"): self.assertIn(needle, errs)
    def test_fall_pose_and_new_shots_exist(self):
        self.assertIn("fall", VAL.POSES); self.assertIn("over_shoulder", VAL.SHOTS)
    def test_auto_routes_stickman_story(self):
        self.assertEqual(resolve_style({"director": {"content_mode": "stickman_story"}}, "auto"), "stickman3d")
        self.assertEqual(resolve_style({"director": {"content_mode": "legacy_stick_2d"}}, "auto"), "stick")

@unittest.skipUnless(shutil.which(os.environ.get("CHROME_BIN", "google-chrome")) and shutil.which("ffmpeg") and shutil.which("node"), "needs chrome, ffmpeg, node")
class Stickman3dRenderSmoke(unittest.TestCase):
    def test_renders_frames_with_content(self):
        out = tempfile.mkdtemp()
        try:
            r = subprocess.run([sys.executable, os.path.join(ROOT, "vf.py"), "render", "--story", os.path.join(ROOT, "stories", "demo_stickman3d_poses.json"), "--style", "stickman3d", "--placeholder-voice", "--fps", "6", "--frames", "0:30", "--jobs", "1", "--out", out], capture_output=True, text=True, timeout=240)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            frames = sorted(glob.glob(out + "/work/frames/*.jpg")); self.assertGreaterEqual(len(frames), 20)
            sizes = {os.path.getsize(f) for f in frames}; self.assertGreater(min(sizes), 15000, "frames look blank")
        finally: shutil.rmtree(out, ignore_errors=True)

if __name__ == "__main__": unittest.main()
