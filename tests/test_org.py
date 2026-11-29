import json, os, shutil, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from core import org
def mk(own=True):
    d = tempfile.mkdtemp(); shutil.copy(os.path.join(ROOT, "stories/scripts/firaq_bisabab_alab.script.json"), d + "/script.json")
    if own:
        s = json.load(open(d + "/script.json", encoding="utf-8"))
        for sc in s["scenes"]:
            for l in sc["lines"]: l["text"] += " يا صاحبي"
        json.dump(s, open(d + "/script.json", "w", encoding="utf-8"), ensure_ascii=False)
    json.dump({"topic": "t", "audience": "a", "premise": "p", "claims": [{"text": "x", "invented": True}], "red_lines": ["r"]}, open(d + "/idea.json", "w")); return d
class T(unittest.TestCase):
    def test_every_role_has_owner(self):
        for k, (t, ph, o, st) in org.ROLES.items(): self.assertTrue(t and o and st, k)
    def test_stubs_never_execute(self):
        d = mk(); a = org.run_role(d, "publisher"); self.assertFalse(a["executed"]); self.assertTrue(a["contract_only"])
    def test_lock_gate_signs_and_goes_stale(self):
        d = mk(); r = org.gate(d, "lock", "dir", "agent"); self.assertTrue(r["signed"])
        self.assertEqual(org.status(d)["lock"]["state"], "signed")
        s = json.load(open(d + "/script.json")); s["title"] = "changed"; json.dump(s, open(d + "/script.json", "w"), ensure_ascii=False)
        self.assertEqual(org.status(d)["lock"]["state"], "stale")
        self.assertFalse(org.gate(d, "production", "dir")["passed"])
    def test_failed_checks_never_sign(self):
        d = mk(); os.remove(d + "/idea.json"); r = org.gate(d, "lock", "dir"); self.assertFalse(r["signed"]); self.assertFalse(os.path.exists(d + "/signoff.json"))
    def test_approval_needs_human(self):
        d = mk(); self.assertIn("sign_error", org.gate(d, "approval", "agent-x", "agent"))
    def test_analyst_verdict_feeds_next_idea(self):
        d = mk(); json.dump({"video": "v", "verdict": "revise", "lessons": ["l"], "next_idea": {"topic": "n", "why": "w"}}, open(d + "/verdict.json", "w"))
        self.assertTrue(org.run_role(d, "analyst")["ok"]); self.assertEqual(json.load(open(d + "/next_idea.json"))["topic"], "n")
        json.dump({"verdict": "maybe"}, open(d + "/verdict.json", "w")); self.assertFalse(org.run_role(d, "analyst")["ok"])
    def test_template_fails_lock(self):
        d = tempfile.mkdtemp(); shutil.copy(os.path.join(ROOT, "stories/scripts/template.script.json"), d + "/script.json"); shutil.copy(os.path.join(ROOT, "stories/scripts/template.idea.json"), d + "/idea.json")
        r = org.gate(d, "lock", "dir"); self.assertFalse(r["passed"]); self.assertFalse(r["signed"])
    def test_copy_of_example_fails_lock(self):
        d = mk(own=False)
        r = org.gate(d, "lock", "dir"); self.assertFalse(r["passed"]); self.assertIn("copy", " ".join(c["check"] for c in r["checks"] if not c["ok"]))
if __name__ == "__main__": unittest.main()
