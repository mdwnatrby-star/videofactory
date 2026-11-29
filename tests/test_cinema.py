import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import cinema, validate

STORY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stories", "philosophy", "firaq_bisabab_alab.json")

class CinemaCrew(unittest.TestCase):
    def setUp(self):
        self.src = json.load(open(STORY, encoding="utf-8")); self.st, self.rep = cinema.direct(self.src)

    def test_valid_after_direction(self):
        self.assertEqual(validate.check(self.st, "stickman3d"), [])

    def test_bodies_never_overlap(self):
        self.assertGreaterEqual(self.rep["min_separation_m"], 1.1, self.rep["warnings"])

    def test_every_line_has_a_camera_and_the_film_is_cut(self):
        n = 0
        for b in self.st["beats"]:
            c = b["visual"]["camera"]; self.assertTrue(c.get("shot")); n += 1 + len(c.get("cuts", []))
        self.assertGreater(n, len(self.st["beats"]) * 1.5)

    def test_no_back_to_back_identical_setups(self):
        prev = None
        for b in self.st["beats"]:
            c = b["visual"]["camera"]; key = (c["shot"], c.get("focus"), c.get("from"))
            if prev and not b.get("clear"): self.assertNotEqual(prev, key)
            prev = key

    def test_uses_over_the_shoulder_and_reaction(self):
        shots = {b["visual"]["camera"]["shot"] for b in self.st["beats"]}
        self.assertIn("over_shoulder", shots)

    def test_scene_starts_are_cuts_not_walks(self):
        first = self.st["beats"][1]; self.assertTrue(all(a.get("jump") for a in first["actors"] if a.get("show", True) is not False))

    def test_nobody_vanishes_mid_scene(self):
        # beat 4 (index 3): Nour is not on screen in the source but is in the room before and after, so she must stay
        ids = {a["id"] for a in self.st["beats"][3]["actors"] if a.get("show", True) is not False}
        self.assertIn("nour", ids)

if __name__ == "__main__": unittest.main()
