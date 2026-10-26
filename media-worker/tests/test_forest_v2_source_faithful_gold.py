"""Reference-pixel gold silhouette isolation and fixed-depth reconstruction guards."""
import unittest
import numpy as np
from PIL import Image
from app import forest_v2_source_faithful_gold as gold
from app import forest_approach_b_camera_v1 as v1


class GoldSourceTreesTests(unittest.TestCase):
    def test_two_distinct_objects_keep_existing_depths(self):
        ids=[x["id"] for x in gold.CONFIGS]
        self.assertEqual(ids,["olive_left_mid","olive_right_mid"])
        self.assertEqual([x["z"] for x in gold.CONFIGS],[11.0,10.5])
        for c in gold.CONFIGS:
            x0,y0,x1,y1=c["canopyROI"]
            sx,sy=c["canopySeed"]
            self.assertTrue(x0<=sx<x1 and y0<=sy<y1)
            x0,y0,x1,y1=c["trunkROI"]
            sx,sy=c["trunkSeed"]
            self.assertTrue(x0<=sx<x1 and y0<=sy<y1)

    def test_source_coordinates_reconstruct_same_camera_pixel_box(self):
        crop=[427,405,540,660]
        sprite=Image.new("RGBA",(crop[2]-crop[0],crop[3]-crop[1]),(255,0,0,255))
        p=gold._world_from_source_box("olive_left_mid",11,crop,sprite)
        quad=v1._vertical(p)
        projected=[v1._project(pos,v1.Camera(0,0,0),gold.REF_SIZE) for pos in quad]
        self.assertAlmostEqual(projected[0][0],crop[0],places=4)
        self.assertAlmostEqual(projected[0][1],crop[1],places=4)
        self.assertAlmostEqual(projected[2][0],crop[2],places=4)
        self.assertAlmostEqual(projected[2][1],crop[3],places=4)
        self.assertEqual(p.z,11)

    def test_candidate_replay_must_have_verified_persisted_manifest(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as d:
            with self.assertRaises((OSError,ValueError)):
                gold.replay_saved_world(Path(d))

    def test_pasting_segmentation_does_not_bleed_outside_source_roi(self):
        src=np.ones((4,5),dtype=np.uint8)
        result=gold._paste_component((12,16),[3,4,8,8],src)
        self.assertEqual(int(result.sum()),20)
        self.assertEqual(int(result[0,0]),0)
        self.assertEqual(int(result[4,3]),1)


if __name__=="__main__":
    unittest.main()
