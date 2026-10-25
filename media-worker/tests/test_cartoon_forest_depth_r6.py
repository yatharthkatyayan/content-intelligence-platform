"""Regression: approved word camera moves, all forest plane artwork is still."""
import dataclasses
import hashlib
import math
import unittest

from PIL import Image, ImageDraw

from app import cartoon_forest_depth_r6 as d
from app import cartoon_forest_multilevel as original


class WordCameraForestR6Tests(unittest.TestCase):
    def test_world_baked_once_and_camera_alone_moves(self):
        self.assertEqual(original.sha(original.BUNDLED), original.ATLAS_SHA)
        planes = d.compile_fixed_world(original.load_assets(original.BUNDLED))
        self.assertEqual(len(planes), 8)
        validation = d.validate_world(planes)
        before = [hashlib.sha256(p.rgba.tobytes()).hexdigest() for p in planes]
        self.assertEqual(before, validation["planeSHA256"])
        self.assertTrue(all(p.rgba.mode == "RGBA" for p in planes))
        # Frozen stage prop positions are stable and have no animation properties.
        for o in d.stage():
            self.assertFalse(hasattr(o, "bob"))
            self.assertFalse(hasattr(o, "drift"))
        # No reconstruction or resizing any individual prop at frame time.
        background = d._background()
        for t in (.0, 2.1, 4.6, 7.2, 9.7):
            frame = d.draw_frame(t, planes, background)
            self.assertEqual(frame.size, (d.W, d.H))
            self.assertEqual(before,
                             [hashlib.sha256(p.rgba.tobytes()).hexdigest()
                              for p in planes])

    def test_exact_word_r5_continuous_camera_shape_no_y_bob(self):
        points = [d.camera(d.SECONDS*i/800) for i in range(801)]
        self.assertTrue(all(a.z < b.z for a,b in zip(points, points[1:])))
        self.assertTrue(all(abs(p.y)<1e-8 for p in points))
        self.assertAlmostEqual(points[0].z, 0)
        self.assertAlmostEqual(points[-1].z, d.END_Z)
        self.assertLess(points[0].z, d.GATE_Z)
        self.assertGreater(points[-1].z, d.GATE_Z)
        # Bounded C1 position changes, no per-plane re-centers.
        self.assertTrue(all(abs(b.x-a.x) < 3 for a,b in zip(points,points[1:])))

    def test_static_pixel_landmark_obeys_single_affine_transform(self):
        source = Image.new("RGBA", d.PLANE_SIZE, (0,0,0,0))
        p = (round(d.SOURCE_CENTER[0]+100),round(d.SOURCE_CENTER[1]-60))
        ImageDraw.Draw(source).ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),
                                       fill=(255,255,255,255))
        digest = hashlib.sha256(source.tobytes()).hexdigest()
        for t in (0., 2., 4.):
            cam=d.camera(t)
            z=17.75
            scale=d.FOCAL_Z/(z-cam.z)
            expected_x=d.FRAME_CENTER[0]+scale*(p[0]-d.SOURCE_CENTER[0]-cam.x)
            expected_y=d.FRAME_CENTER[1]+scale*(p[1]-d.SOURCE_CENTER[1]-cam.y)
            projected=d.warp_fixed_plane(source,cam,z)
            self.assertIsNotNone(projected)
            region=projected.getchannel("A")
            x,y=round(expected_x),round(expected_y)
            self.assertGreater(region.crop((x-3,y-3,x+4,y+4)).getextrema()[1],30)
            self.assertEqual(hashlib.sha256(source.tobytes()).hexdigest(),digest)

    def test_gate_is_real_alpha_clearance_no_object_repositioning(self):
        planes = d.compile_fixed_world(original.load_assets(original.BUNDLED))
        info=d.validate_world(planes)
        self.assertTrue(all(item["clearanceMaxAlpha"]<=100
                            for item in info["clearance"]))
        self.assertEqual(d.camera(d.SECONDS).y, 0.)
        self.assertIn("scene2", {p.scene for p in planes})
        self.assertTrue(any("woodland-left-ridge" in p.source_ids
                            for p in planes))


if __name__ == "__main__":
    unittest.main()
