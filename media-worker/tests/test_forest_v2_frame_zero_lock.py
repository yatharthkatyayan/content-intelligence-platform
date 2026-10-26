"""Frame-zero cutout placement is isolated from camera travel and horizontal floor."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from PIL import Image
from app import forest_v2_frame_zero_lock as lock
from app import forest_approach_b_camera_v1 as v1


class FrameZeroLayerTests(unittest.TestCase):
    def test_explicit_back_to_front_cutout_order(self):
        self.assertEqual([x[0] for x in lock.STEPS],
                         ["sky","mountains","forest","ground_underlay_xy","meadow_path_xy",
                          "gold_tree_left","gold_tree_right","pine_left","boy","pine_right",
                          "olive_left_front","rocks_right","rocks_left"])
        self.assertEqual(len(lock.STEPS),13)

    def test_image_is_camera_facing_xy_plane(self):
        p=lock._plane("meadow",Image.new("RGBA",lock.REF_SIZE,(14,22,40,255)),14.0)
        self.assertEqual(p.z,14.0)
        quad=v1._vertical(p)
        self.assertTrue(all(z==14.0 for _,_,z in quad))
        projected=[v1._project(point,lock.CAMERA,lock.REF_SIZE) for point in quad]
        self.assertAlmostEqual(projected[0][0],0.0)
        self.assertAlmostEqual(projected[0][1],0.0)
        self.assertAlmostEqual(projected[2][0],lock.REF_SIZE[0])
        self.assertAlmostEqual(projected[2][1],lock.REF_SIZE[1])

    def test_mountain_shift_maintains_world_depth(self):
        p=v1.Prop("mountain_group","mountains",38.0,0.0,-1.0,30.0,10.0,
                  Image.new("RGBA",(12,12)))
        shifted=lock._shift_at_camera_zero(p,-85.0,15.0)
        self.assertEqual(shifted.z,p.z)
        self.assertEqual(shifted.rgba,p.rgba)
        self.assertAlmostEqual(shifted.x,-85.0*p.z/v1.FOCAL_REF)
        self.assertAlmostEqual(shifted.y,p.y-15.0*p.z/v1.FOCAL_REF)
        self.assertEqual(shifted.width,p.width)

    def test_underlay_is_transparent_above_field(self):
        field=lock._ground_underlay(Image.new("RGB",lock.REF_SIZE,(80,210,74)))
        self.assertEqual(field.getpixel((50,400))[3],0)
        self.assertEqual(field.getpixel((50,800))[3],255)

    def test_prohibit_arbitrary_inspection(self):
        with TemporaryDirectory() as d:
            for i,mode in ((-1,"full"),(99,"full"),(0,"other")):
                with self.assertRaises(ValueError):
                    lock.inspect(Path(d),i,mode)

    def test_requires_real_parent_scene_reference(self):
        with TemporaryDirectory() as d:
            with self.assertRaises((ValueError,OSError,KeyError)):
                lock.next_layer(Path(d))
            with self.assertRaises((ValueError,OSError,KeyError)):
                lock.verify(Path(d))


if __name__=="__main__":
    unittest.main()
