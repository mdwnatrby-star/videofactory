import json
import pathlib
import unittest

from core.director import resolve_style
from core.validate import check

ROOT = pathlib.Path(__file__).resolve().parents[1]

class SpatialDemoFixtureTests(unittest.TestCase):
    def setUp(self):
        self.story = json.loads((ROOT / "stories/demos/network_paths_3d.json").read_text(encoding="utf-8"))

    def test_fixture_routes_and_validates(self):
        style = resolve_style(self.story, "auto")
        self.assertEqual(style, "spatial3d")
        self.assertEqual(check(self.story, style), [])

    def test_demo_changes_environment(self):
        self.assertEqual({s["world"] for s in self.story["scenes"]}, {"abstract","space","city","gallery"})

    def test_demo_uses_multiple_meshes(self):
        shapes = {o["shape"] for s in self.story["scenes"] for o in s.get("objects", [])}
        self.assertGreaterEqual(len(shapes), 4)

if __name__ == "__main__":
    unittest.main()
