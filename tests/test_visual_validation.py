import unittest
from core.validate import check

class VisualStoryValidationTests(unittest.TestCase):
    def setUp(self):
        self.story = {
            "name": "visual_test", "visual_director": True,
            "phrases": ["لم ينظر إليها."],
            "scenes": [{"type": "stick", "from": 0}],
            "cast": {"mother": {"kind": "adult"}},
            "beats": [{
                "actors": [{"id": "mother", "pose": "withdraw", "mood": "worried",
                            "gaze": "away", "x": 0.4, "dir": 1}],
                "props": [{"id": "bread", "type": "bread",
                           "attach": {"actor": "mother", "hand": "F", "dy": -12}}],
                "visual": {"intent": "withhold",
                           "subtext": "She protects the bread instead of herself.",
                           "action": "She draws her coat over the bread.",
                           "camera": {"shot": "close", "focus": "mother", "move": "push"}}
            }]
        }

    def test_new_visual_fields_validate(self):
        self.assertEqual(check(self.story, "stick"), [])

    def test_unknown_mood_is_rejected(self):
        self.story["beats"][0]["actors"][0]["mood"] = "heartbroken"
        self.assertTrue(any("unknown mood" in e for e in check(self.story, "stick")))

    def test_unknown_attached_actor_is_rejected(self):
        self.story["beats"][0]["props"][0]["attach"]["actor"] = "missing"
        self.assertTrue(any("unknown actor" in e for e in check(self.story, "stick")))


class WeatherBubbleTests(unittest.TestCase):
    def test_weather_and_bubbles(self):
        st = {"name": "w", "phrases": ["a"], "scenes": [{"type": "stick", "from": 0}], "cast": {"h": {"kind": "child"}},
              "beats": [{"weather": "rain", "props": [{"type": "bubbles", "items": [{"text": "hi"}]}]}]}
        self.assertEqual(check(st, "stick"), [])
        st["beats"][0]["weather"] = "snow"
        self.assertTrue(any("weather" in e for e in check(st, "stick")))

if __name__ == "__main__":
    unittest.main()
