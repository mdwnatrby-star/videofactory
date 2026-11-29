import unittest, os, sys, json, tempfile, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from core.org import chain as CH, gates as G
class T(unittest.TestCase):
    def test_chain_equals_the_org_chart_image(self): self.assertTrue(CH.proof().startswith("MATCH"), CH.proof())
    def test_order_roles_gates(self):
        want = [k for k, _ in CH.CHART if k not in ("director", "phase", "loop")]; self.assertEqual([n for _, n in CH.CHAIN if n not in CH.EXTRA], want)
        self.assertEqual(list(G.GATES), ["lock", "production", "approval"]); self.assertEqual(G.GATES["approval"]["sign_kind"], ("human",))
    def test_every_step_has_an_arabic_label(self):
        for _, n in CH.CHAIN: self.assertTrue(CH.AR.get(n), n)
    def test_init_from_previous_project_loop(self):
        a = tempfile.mkdtemp(); json.dump({"topic": "t", "premise": "p"}, open(a + "/next_idea.json", "w")); b = os.path.join(tempfile.mkdtemp(), "new")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "vf.py"), "org", "init", "--project", b, "--from-project", a], cwd=ROOT, capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.load(open(b + "/idea.json"))["topic"], "t")
if __name__ == "__main__": unittest.main()
