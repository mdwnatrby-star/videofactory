import unittest
from core.validate import check

def sample_story():
    return {"name":"spatial_test","phrases":["الشبكة تتحرك."],"scenes":[
        {"type":"spatial3d","from":0,"world":"space",
         "camera":{"position":[0,3,10],"target":[0,1,0],"fov":42,"motion":"orbit"},
         "objects":[{"id":"node","shape":"sphere","position":[0,1,0],"scale":[1,1,1],"color":"#62d6cb","motion":"pulse"}]}]}

class SpatialValidationTests(unittest.TestCase):
    def test_valid_spatial_scene(self): self.assertEqual(check(sample_story(),"spatial3d"),[])
    def test_unknown_world(self):
        story=sample_story();story["scenes"][0]["world"]="mars_base"
        self.assertTrue(any("unknown world" in e for e in check(story,"spatial3d")))
    def test_unknown_shape(self):
        story=sample_story();story["scenes"][0]["objects"][0]["shape"]="dragon"
        self.assertTrue(any("unknown shape" in e for e in check(story,"spatial3d")))
    def test_invalid_vector(self):
        story=sample_story();story["scenes"][0]["objects"][0]["position"]=[0,1]
        self.assertTrue(any("must contain 3 numbers" in e for e in check(story,"spatial3d")))
    def test_object_limit(self):
        story=sample_story();story["scenes"][0]["objects"]*=121
        self.assertTrue(any("120 objects" in e for e in check(story,"spatial3d")))

if __name__=="__main__":
    unittest.main()
