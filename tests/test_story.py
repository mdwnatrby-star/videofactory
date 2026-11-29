import json, os, shutil, subprocess, sys, tempfile, unittest
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
try:
    import cairo, PIL.features
    OK = PIL.features.check("raqm") and shutil.which("ffmpeg")
except Exception:
    OK = False

@unittest.skipUnless(OK, "needs pycairo, Pillow raqm and ffmpeg")
class StoryRender(unittest.TestCase):
    def test_render_placeholder(self):
        d = tempfile.mkdtemp()
        sc = {"schema": "vf-script/1", "title": "t", "characters": {"a": {"name": "A"}},
              "scenes": [{"id": "s1", "world": "indoor", "lines": [{"speaker": "a", "text": "مرحبا بكم في القصة"}]}]}
        with open(os.path.join(d, "script.json"), "w", encoding="utf-8") as f: json.dump(sc, f, ensure_ascii=False)
        out = os.path.join(d, "o.mp4")
        r = subprocess.run([sys.executable, os.path.join(R, "modern_stickman", "story.py"), "--project", d, "--out", out, "--seconds", "2"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        self.assertTrue(os.path.getsize(out) > 1000)
if __name__ == "__main__": unittest.main()

@unittest.skipUnless(OK, "needs pycairo, Pillow raqm and ffmpeg")
class StoryGates(unittest.TestCase):
    def test_style_check_accepts_generated_cast(self):
        sys.path.insert(0, R)
        from core.org import style
        d = tempfile.mkdtemp()
        sc = {"schema": "vf-script/1", "style": "modern_stickman", "characters": {"zed": {"name": "Z"}}, "scenes": [{"id": "s1", "world": "room", "lines": [{"speaker": "zed", "text": "مرحبا"}]}]}
        with open(os.path.join(d, "script.json"), "w", encoding="utf-8") as f: json.dump(sc, f, ensure_ascii=False)
        errs = [m for l, c, m in style.check(d) if l == "error" and c in ("unknown_character", "bad_character_spec")]
        self.assertEqual(errs, [])
