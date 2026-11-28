import unittest

from core.visual_audit import inspect


class VisualAuditTests(unittest.TestCase):
    def test_complete_direction_and_attached_prop(self):
        story = {
            "visual_director": True,
            "cast": {"mother": {}},
            "beats": [{
                "visual": {
                    "intent": "reveal",
                    "subtext": "She protects the bread, not herself.",
                    "action": "She pulls her coat over the bread.",
                    "camera": {"shot": "close", "focus": "mother", "move": "hold"}
                },
                "props": [{
                    "id": "bread",
                    "type": "bread",
                    "attach": {"actor": "mother", "hand": "F"}
                }]
            }]
        }
        result = inspect(story)
        self.assertEqual(result["direction_coverage_percent"], 100.0)
        self.assertEqual(result["hand_attached_prop_events"], 1)
        self.assertEqual(result["issues"], [])

    def test_missing_direction_is_reported(self):
        result = inspect({"visual_director": True, "cast": {}, "beats": [{}]})
        self.assertTrue(any("missing visual intent" in issue for issue in result["issues"]))
        self.assertEqual(result["direction_coverage_percent"], 0.0)

    def test_unknown_attachment_actor_is_reported(self):
        story = {
            "visual_director": True, "cast": {"a": {}},
            "beats": [{
                "visual": {"intent": "x", "subtext": "y", "action": "z"},
                "props": [{"type": "bread", "attach": {"actor": "missing"}}]
            }]
        }
        self.assertTrue(any("unknown actor" in issue for issue in inspect(story)["issues"]))


if __name__ == "__main__":
    unittest.main()
