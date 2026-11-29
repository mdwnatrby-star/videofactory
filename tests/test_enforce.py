import json, os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixtures_org as FX
ROOT = FX.ROOT
from core import org
from core.org import chain, fidelity
def states(d, upto="all"): return {s["step"]: s["state"] for s in chain.check(d, upto)["steps"]}
class T(unittest.TestCase):
    def test_empty_project_is_blocked_at_the_first_step(self):
        d = tempfile.mkdtemp(); r = chain.check(d); self.assertFalse(r["passed"]); self.assertEqual(r["next"], "idea")
    def test_full_pre_chain_then_lock_passes(self):
        d = FX.project(); FX.run_pre(d); self.assertTrue(org.gate(d, "lock", "dir", "agent")["signed"]); self.assertTrue(chain.check(d, "lock")["passed"], chain.check(d, "lock"))
    def test_skipped_role_blocks_the_lock_gate(self):
        d = FX.project(); os.remove(d + "/artifacts/character_fidelity.json") if os.path.exists(d + "/artifacts/character_fidelity.json") else None
        FX.run_pre(d); self.assertTrue(org.gate(d, "lock", "dir")["passed"]); os.remove(d + "/artifacts/storyboard.json")
        self.assertEqual(states(d, "lock")["storyboard"], "missing"); ok, msg = chain.require(d, "lock"); self.assertFalse(ok); self.assertIn("storyboard", msg)
    def test_no_review_blocks_lock(self):
        d = FX.project(reviewed=False); r = org.gate(d, "lock", "dir"); self.assertFalse(r["passed"]); self.assertFalse(r["signed"])
        self.assertIn("character_fidelity ok", " ".join(c["check"] for c in r["checks"] if not c["ok"]))
    def test_changed_upstream_breaks_the_handoff(self):
        d = FX.project(); FX.run_pre(d); org.gate(d, "lock", "dir")
        s = json.load(open(d + "/script.json", encoding="utf-8")); s["title"] = "new title"; json.dump(s, open(d + "/script.json", "w", encoding="utf-8"), ensure_ascii=False)
        r = states(d, "lock"); self.assertEqual(r["lock"], "stale")
    def test_out_of_order_production_artifact(self):
        d = FX.project(); FX.run_pre(d); org.roles._w(d, "animator", {"ok": True, "issues": []})       # made before the lock gate was signed
        org.gate(d, "lock", "dir"); self.assertEqual(states(d)["animator"], "out_of_order")
    def test_publisher_refuses_without_signed_approval(self):
        d = FX.project(); FX.run_pre(d); a = org.run_role(d, "publisher"); self.assertFalse(a["ok"]); self.assertIn("approval", json.dumps(a))
    def test_production_gate_refuses_without_lock(self):
        d = FX.project(); FX.run_pre(d); self.assertFalse(org.gate(d, "production", "dir")["passed"])
    def test_default_cast_edit_is_caught(self):
        d = FX.project(); lib = os.path.join(ROOT, "stories/cast/cast.json"); orig = open(lib, encoding="utf-8").read()
        try:
            c = json.loads(orig); c["heroes"]["hakim"]["cast"]["top"] = "#00ff00"; json.dump(c, open(lib, "w", encoding="utf-8"), ensure_ascii=False)
            self.assertIn("default_changed", [x[1] for x in fidelity.check(d)])
        finally: open(lib, "w", encoding="utf-8").write(orig)
    def test_other_characters_need_the_users_words(self):
        d = FX.project(default_cast=False); self.assertEqual([x for x in fidelity.check(d) if x[0] == "error"], [])
        os.remove(d + "/cast_override.json"); self.assertIn("not_default_cast", [x[1] for x in fidelity.check(d)])
        json.dump({"approved_by_user": True, "user_quote": "", "characters": ["murad"]}, open(d + "/cast_override.json", "w")); self.assertIn("override_invalid", [x[1] for x in fidelity.check(d)])
    def test_inline_override_of_default_character_is_caught(self):
        d = FX.project(); s = json.load(open(d + "/script.json", encoding="utf-8")); k = list(s["characters"])[0]; s["characters"][k]["cast"] = {"top": "#123456"}
        json.dump(s, open(d + "/script.json", "w", encoding="utf-8"), ensure_ascii=False); self.assertIn("inline_override", [x[1] for x in fidelity.check(d)])
    def test_review_goes_stale_when_a_character_changes(self):
        d = FX.project(); self.assertEqual([x for x in fidelity.check(d) if x[0] == "error"], [])
        s = json.load(open(d + "/script.json", encoding="utf-8")); k = list(s["characters"])[0]; s["characters"][k]["cast_ref"] = "murad"; s["characters"][k]["_x"] = 1
        json.dump(s, open(d + "/script.json", "w", encoding="utf-8"), ensure_ascii=False); codes = [x[1] for x in fidelity.check(d)]; self.assertIn("review_stale_cast", codes); self.assertIn("not_default_cast", codes)
    def test_produce_refuses_without_lock(self):
        d = FX.project(); r = subprocess.run([sys.executable, "vf.py", "produce", "--script", d + "/script.json", "--out-dir", d], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 3); self.assertIn("BLOCKED", r.stdout); self.assertFalse(os.path.exists(d + "/render"))
    def test_full_render_of_a_new_story_is_refused(self):
        d = tempfile.mkdtemp(); shutil.copy(os.path.join(ROOT, "stories/demo_transit.json"), d + "/mine.json")
        r = subprocess.run([sys.executable, "vf.py", "render", "--story", d + "/mine.json", "--style", "stick", "--placeholder-voice", "--out", d + "/o"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 3); self.assertIn("BLOCKED", r.stdout)
if __name__ == "__main__": unittest.main()
