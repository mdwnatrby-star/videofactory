import unittest, os, sys, json, shutil, tempfile
try:
    import cairo, PIL  # modern_stickman needs pycairo + Pillow (optional, see modern_stickman/requirements.txt); skip these tests where they are not installed
except ImportError:
    raise unittest.SkipTest("pycairo/Pillow not installed")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "modern_stickman"))
from core.org import style as ST
import stick
def proj(stamp=True):
    d = tempfile.mkdtemp(); json.dump({"style": "modern_stickman", "characters": ["samir", "lina"], "reuse_cast_reason": "test"}, open(d + "/script.json", "w"))
    if stamp:
        os.makedirs(d + "/artifacts"); r = ST.record(); json.dump({"rig_spec": r["rig_spec"], "chars": r["chars"]}, open(d + "/artifacts/style_stamp.json", "w"))
    return d
def proj2(chars, **kw):
    d = proj(); sc = {"style": "modern_stickman", "characters": chars, "scenes": [{"id": "s", "ms_place": {"place": "cafe"}}]}; sc.update(kw)
    json.dump(sc, open(d + "/script.json", "w")); return d
class T(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.o = (ST.REC, ST.IDENT)
        shutil.copy(ST.REC, self.tmp + "/rec.json"); shutil.copy(ST.IDENT, self.tmp + "/id.txt"); ST.REC = self.tmp + "/rec.json"; r = json.load(open(ST.REC)); r.update(approved_by_user=False, user_quote=""); json.dump(r, open(ST.REC, "w"));  ST.IDENT = self.tmp + "/id.txt"
        self.spec = json.dumps(stick.SPEC); self.reg = set(stick.REG)
    def tearDown(self):
        ST.REC, ST.IDENT = self.o; stick.SPEC.clear(); stick.SPEC.update(json.loads(self.spec))
        for k in list(stick.REG):
            if k not in self.reg: del stick.REG[k]
        for k in ("samir", "lina"): stick.REG[k] = stick.SPEC[k]
    def codes(self, d): return [c for l, c, m in ST.check(d)]
    def approve(self): ST.approve("test words, not the user", "test")
    def test_unapproved_sheet_blocks(self): self.assertEqual(self.codes(proj()), ["sheet_not_approved"])
    def test_approved_passes(self): self.approve(); self.assertEqual(self.codes(proj()), [])
    def test_approval_needs_words(self):
        with self.assertRaises(ValueError): ST.approve("", "x")
    def test_cast_edit_after_approval(self):
        self.approve(); stick.REG["samir"]["top"] = "#00ff00"; c = self.codes(proj()); self.assertIn("cast_changed", c); self.assertIn("render_drift", c)
    def test_identity_text_edit(self):
        self.approve(); open(ST.IDENT, "a", encoding="utf-8").write("x"); self.assertIn("identity_changed", self.codes(proj()))
    def test_stale_stamp(self):
        self.approve(); d = proj(); json.dump({"rig_spec": "old", "chars": {}}, open(d + "/artifacts/style_stamp.json", "w")); self.assertIn("stamp_mismatch", self.codes(d))
    def test_no_stamp(self):
        self.approve(); d = proj(False); self.assertIn("not_rendered_yet", self.codes(d))      # before the first render only a warning
        os.makedirs(d + "/render", exist_ok=True); open(d + "/render/x.mp4", "wb").close()      # a render without a stamp is an error
        self.assertIn("no_stamp", self.codes(d))
    def test_unknown_character(self):
        self.approve(); d = proj(); json.dump({"style": "modern_stickman", "characters": ["samir", "hakim"]}, open(d + "/script.json", "w")); self.assertIn("unknown_character", self.codes(d))
    def test_generated_character_needs_no_approval(self):
        self.approve(); d = proj(); sc = {"style": "modern_stickman", "characters": ["samir", "zed"], "cast": {"zed": stick.seeded(5, "baker")}}
        json.dump(sc, open(d + "/script.json", "w")); json.dump({"rig_spec": ST.record()["rig_spec"], "chars": {"samir": stick.char_hash("samir"), "zed": stick.char_hash("zed", sc["cast"]["zed"])}}, open(d + "/artifacts/style_stamp.json", "w"))
        self.assertEqual(self.codes(d), [])
    def test_generated_character_edited_after_render(self):
        self.approve(); d = proj(); sc = {"style": "modern_stickman", "characters": ["zed"], "cast": {"zed": stick.seeded(5)}}
        json.dump({"rig_spec": ST.record()["rig_spec"], "chars": {"zed": stick.char_hash("zed", sc["cast"]["zed"])}}, open(d + "/artifacts/style_stamp.json", "w")); sc["cast"]["zed"]["top"] = "#123456"
        json.dump(sc, open(d + "/script.json", "w")); self.assertIn("stamp_mismatch", self.codes(d))
    def test_bad_spec_and_redefining_approved(self):
        self.approve(); d = proj(); json.dump({"style": "modern_stickman", "characters": ["zed"], "cast": {"zed": {"skin": "red", "hair_style": "spiky"}, "samir": stick.seeded(1)}}, open(d + "/script.json", "w"))
        c = self.codes(d); self.assertIn("bad_character_spec", c); self.assertIn("cast_changed", c)
    def test_bad_place(self):
        self.approve(); d = proj(); json.dump({"style": "modern_stickman", "characters": ["samir"], "places": [{"place": "moon"}]}, open(d + "/script.json", "w")); self.assertIn("bad_place", self.codes(d))

    def test_new_cast_rules(self):
        self.approve()
        self.assertIn("reused_cast", self.codes(proj2(["samir", "lina"])))
        self.assertNotIn("reused_cast", self.codes(proj2(["samir", "lina"], reuse_cast_reason="needs the model pair")))
        self.assertIn("template_character", self.codes(proj2({"CHANGE_ME_1": {}})))
        self.assertIn("old_look_character", self.codes(proj2({"yusuf": {"cast_ref": "hakim"}})))

if __name__ == "__main__": unittest.main()
