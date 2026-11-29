import unittest, os, sys, json, shutil, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "modern_stickman"))
from core.org import style as ST
import stick
def proj(stamp=True):
    d = tempfile.mkdtemp(); json.dump({"style": "modern_stickman", "characters": ["samir", "lina"]}, open(d + "/script.json", "w"))
    if stamp:
        os.makedirs(d + "/artifacts"); r = ST.record(); json.dump({"rig_spec": r["rig_spec"], "chars": r["chars"]}, open(d + "/artifacts/style_stamp.json", "w"))
    return d
class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.o = (ST.REC, ST.IDENT)
        shutil.copy(ST.REC, self.tmp + "/rec.json"); shutil.copy(ST.IDENT, self.tmp + "/id.txt"); ST.REC = self.tmp + "/rec.json"; r = json.load(open(ST.REC)); r.update(approved_by_user=False, user_quote=""); json.dump(r, open(ST.REC, "w"));  ST.IDENT = self.tmp + "/id.txt"
        self.spec = json.dumps(stick.SPEC)
    def tearDown(self):
        ST.REC, ST.IDENT = self.o; stick.SPEC.clear(); stick.SPEC.update(json.loads(self.spec))
    def codes(self, d): return [c for l, c, m in ST.check(d)]
    def approve(self): ST.approve("test words, not the user", "test")
    def test_unapproved_sheet_blocks(self): self.assertEqual(self.codes(proj()), ["sheet_not_approved"])
    def test_approved_passes(self): self.approve(); self.assertEqual(self.codes(proj()), [])
    def test_approval_needs_words(self):
        with self.assertRaises(ValueError): ST.approve("", "x")
    def test_cast_edit_after_approval(self):
        self.approve(); stick.SPEC["samir"]["top"] = "#00ff00"; c = self.codes(proj()); self.assertIn("cast_changed", c); self.assertIn("render_drift", c)
    def test_identity_text_edit(self):
        self.approve(); open(ST.IDENT, "a", encoding="utf-8").write("x"); self.assertIn("identity_changed", self.codes(proj()))
    def test_stale_stamp(self):
        self.approve(); d = proj(); json.dump({"rig_spec": "old", "chars": {}}, open(d + "/artifacts/style_stamp.json", "w")); self.assertIn("stamp_mismatch", self.codes(d))
    def test_no_stamp(self): self.approve(); self.assertIn("no_stamp", self.codes(proj(False)))
    def test_unknown_character(self):
        self.approve(); d = proj(); json.dump({"style": "modern_stickman", "characters": ["samir", "hakim"]}, open(d + "/script.json", "w")); self.assertIn("not_style_cast", self.codes(d))
if __name__ == "__main__": unittest.main()
