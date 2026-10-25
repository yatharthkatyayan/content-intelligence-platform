"""R8 regression: no blank last frame, no unverified camera plane crossings."""
import hashlib
import math
import unittest

from PIL import ImageChops
from app import cartoon_forest_depth_r8 as w
from app import cartoon_forest_multilevel as art


class ForestR8Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images=art.load_assets(art.BUNDLED)
        cls.flight=w.prepare_world(cls.images)

    def test_original_assets_no_extra_sky_and_depth_staging(self):
        self.assertEqual(art.sha(art.BUNDLED),art.ATLAS_SHA)
        self.assertEqual(set(o.asset for o in w.props())-set(art.RECTS),set())
        self.assertEqual(len(self.flight.planes),len(w.DEPTHS))
        self.assertEqual(w.background().getpixel((20,20)),
                         w.background().getpixel((1200,690)))
        self.assertTrue(any(o.asset=="walk_boy" for o in w.props()))
        self.assertTrue(any(o.asset=="hills" and o.z==75 for o in w.props()))

    def test_genuine_leg_and_all_crossed_planes_alpha_clear(self):
        result=w.validate(self.flight)
        self.assertTrue(result["legAperturePassValidated"])
        self.assertEqual(len(self.flight.close_clearances),len(w.DEPTHS)-1)
        self.assertTrue(all(e["maxAlpha"]<=90 for e in self.flight.close_clearances))
        self.assertEqual(self.flight.close_clearances[0]["name"],
                         "walk_boy_actual_between_legs")
        self.assertGreater(self.flight.close_clearances[0]["evidence"]["nativeGapWidth"],5)
        self.assertLess(self.flight.summit_source_xy[1],-270)

    def test_stable_art_all_depths_and_camera_only_lens(self):
        before=[hashlib.sha256(p.rgba.tobytes()).hexdigest() for p in self.flight.planes]
        poses=[w.camera(w.SECONDS*i/200,self.flight) for i in range(201)]
        self.assertTrue(all(a.z < b.z for a,b in zip(poses,poses[1:])))
        self.assertEqual(w.lens_look_down(0.),0.)
        self.assertGreater(w.lens_look_down(w.Z_END),850)
        for t in (0.,.2,2.,3.3,4.25,5.8,8.5,10.7):
            shot=w.frame_at(t,self.flight,w.background())
            self.assertEqual(shot.size,(w.W,w.H))
        self.assertEqual(before,[hashlib.sha256(p.rgba.tobytes()).hexdigest()
                                 for p in self.flight.planes])

    def test_last_frame_is_not_empty_lens_must_show_real_asset(self):
        bg=w.background().convert("RGB")
        last=w.frame_at(10.70,self.flight,w.background())
        diff=ImageChops.difference(bg,last)
        self.assertIsNotNone(diff.getbbox(),"R8 must never end on empty matte")
        # Actual far mountain contributes at least a meaningful central region.
        center=diff.crop((w.W//4,w.H//6,3*w.W//4,5*w.H//6))
        self.assertIsNotNone(center.getbbox(),"No center landscape after overflight")

    def test_camera_hits_each_approved_fixed_plane_gap(self):
        for z in w.Z_KNOTS[1:-1]:
            u=1-(1-z/w.Z_END)**(1/1.6)
            cam=w.camera(u*w.SECONDS,self.flight)
            self.assertAlmostEqual(cam.z,z,places=4)
            layer=next(p for p in self.flight.planes if p.z==z)
            a=w._clear_square(layer.rgba,w.SOURCE_CENTER[0]+cam.x,
                              w.SOURCE_CENTER[1]+cam.y,3)
            self.assertLessEqual(a,90)


if __name__=="__main__":
    unittest.main()
