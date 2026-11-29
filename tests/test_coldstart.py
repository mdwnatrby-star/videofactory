import json, os, subprocess, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from core.writers import check, compile as comp
def load(p): return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
class T(unittest.TestCase):
    def test_template_passes(self):
        self.assertEqual(check.errors(check.validate(load("stories/scripts/template.script.json"))), [])
    def test_cast_ref_resolves(self):
        st = comp.compile_story(load("stories/scripts/template.script.json"))
        self.assertTrue(json.dumps(st))
    def test_bad_cast_ref_is_error(self):
        s = load("stories/scripts/template.script.json"); s["characters"]["hero"]["cast_ref"] = "nobody"
        self.assertTrue(check.errors(check.validate(s)))
    def test_long_line_warns(self):
        s = load("stories/scripts/template.script.json"); s["scenes"][0]["lines"][0]["text"] = " ".join(["كلمة"] * 25)
        self.assertIn("spoken_long", [i["code"] for i in check.validate(s)])
    def test_docs_exist(self):
        for f in ("docs/START_HERE.md", "docs/WORKED_EXAMPLE.md", "setup.sh"): self.assertTrue(os.path.exists(os.path.join(ROOT, f)))
if __name__ == "__main__": unittest.main()
