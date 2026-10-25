"""Guard forward-Z two-world forest montage before a Windows media encode."""
import unittest

from app import cartoon_forest_depth_r4 as d
from app import cartoon_forest_multilevel as original


class CartoonForwardDepthR4Tests(unittest.TestCase):
    def test_exact_owner_art_and_scene_volumes(self):
        self.assertEqual(original.sha(original.BUNDLED),original.ATLAS_SHA)
        images=original.load_assets(original.BUNDLED)
        self.assertEqual(len(images),8)
        sprites=d.assets_with_gate(images)
        self.assertEqual(sprites["gate_left"].mode,"RGBA")
        self.assertEqual(sprites["gate_right"].mode,"RGBA")
        self.assertEqual(len(d.stage()),28)
        self.assertEqual(len({v.id for v in d.stage()}),len(d.stage()))
        self.assertTrue({"scene1","scene2"} <= {v.scene for v in d.stage()})
        self.assertTrue(all(v.z>0 for v in d.stage()))

    def test_camera_crosses_gate_while_momentum_remains_positive(self):
        points=[d.camera(i*d.SECONDS/1000) for i in range(1001)]
        self.assertTrue(all(a[2] < b[2] for a,b in zip(points,points[1:995])))
        self.assertLess(points[0][2],d.GATE_Z)
        self.assertGreater(d.camera(7.0)[2],d.GATE_Z)
        self.assertEqual(d.camera(d.SECONDS)[2],d.END_Z)
        # XY travel is framing only; not side scrolling over a whole scene.
        self.assertLess(max(p[0] for p in points)-min(p[0] for p in points),.8)

    def test_deeper_scene_continues_being_visible_at_end(self):
        for t in (7.0,8.5,9.6):
            self.assertGreaterEqual(d.projected_visible_scene2(t),7)
        self.assertEqual(d.FPS,24)
        self.assertEqual(d.SECONDS,10.0)
        self.assertIn("windows-r4.mp4",d.NAME)

    def test_scene_2_is_really_composited_and_cutouts_remain_solid(self):
        images=d.assets_with_gate(original.load_assets(original.BUNDLED))
        frame,visible=d.draw_frame(8.4,images,d.stage())
        self.assertEqual(frame.size,(1280,720))
        self.assertGreaterEqual(sum(x.startswith("s2-") for x in visible),6)
        # Actual source interiors are preserved; renderer has no alpha fade.
        example=images["olive_tree"].getchannel("A")
        self.assertEqual(example.getextrema(),(0,255))


if __name__=="__main__":
    unittest.main()
