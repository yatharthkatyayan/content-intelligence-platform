"""Physical projection, static world and source-only ground regression tests."""
import hashlib
import math
import unittest
from PIL import Image, ImageDraw
from app import forest_approach_b_camera_v1 as w


class ForestCameraWorldTests(unittest.TestCase):
    def _fixture(self):
        sky=Image.new("RGBA",(1672,941),(163,207,230,255))
        ground=Image.new("RGBA",(1672,941),(0,0,0,0))
        ImageDraw.Draw(ground).rectangle((0,520,1671,940),fill=(76,162,95,255))
        sprite=Image.new("RGBA",(70,90),(0,0,0,0))
        ImageDraw.Draw(sprite).rectangle((20,8,50,88),fill=(115,67,34,255))
        prop=w.Prop("test_tree","tree",5.0,0.0,0.0,1.0,1.5,sprite)
        return w.World((prop,),ground,sky,"layout",{},"fingerprint")

    def test_authoritative_camera_geometry_and_monotone_path(self):
        x=[w.camera_at(i*w.SECONDS/100) for i in range(101)]
        self.assertTrue(all(a.z<b.z for a,b in zip(x,x[1:])))
        self.assertAlmostEqual(x[0].z,0)
        self.assertAlmostEqual(x[-1].z,w.MAX_Z)
        self.assertLess(x[-1].x,.2)
        self.assertEqual((x[0].yaw,x[-1].pitch_down),(0.,0.))

    def test_one_world_camera_projection_and_valid_true_pitch(self):
        origin=w.Camera(0,0,0)
        actual=w._project((0,0,5),origin,(1672,941))
        self.assertAlmostEqual(actual[0],836)
        self.assertAlmostEqual(actual[1],470.5)
        moved=w._project((0,0,5),w.Camera(.2,0,1),(1672,941))
        self.assertLess(moved[0],actual[0])
        a=w._project((0,0,5),w.Camera(0,0,0,0,3),(1672,941))
        self.assertLess(a[1],actual[1],"Pitch must use real view rotation")

    def test_fixed_horizontal_ground_is_inverse_pinhole_mapped(self):
        for u,v in ((100,600),(836,700),(1500,900)):
            xyz=w._reference_floor(u,v)
            self.assertAlmostEqual(xyz[1],w.FLOOR_Y)
            projected=w._project(xyz,w.Camera(0,0,0),(1672,941))
            self.assertAlmostEqual(projected[0],u,places=5)
            self.assertAlmostEqual(projected[1],v,places=5)
        vertices,texture=w._floor_quad(Image.new("RGBA",(1672,941),(0,0,0,0)))
        self.assertEqual(len(vertices),4)
        self.assertTrue(all(v[1]==w.FLOOR_Y for v in vertices))
        self.assertLess(vertices[2][2],vertices[0][2])
        self.assertGreater(texture.height,300)

    def test_projective_inverse_is_mathematically_correct(self):
        q=[(10,20),(210,15),(225,150),(25,170)]
        uv=[(0,0),(300,0),(300,200),(0,200)]
        a,b,c,d,e,f,g,h=w._homography(q,uv)
        for (x,y),(u,v) in zip(q,uv):
            self.assertAlmostEqual((a*x+b*y+c)/(g*x+h*y+1),u,places=4)
            self.assertAlmostEqual((d*x+e*y+f)/(g*x+h*y+1),v,places=4)

    def test_frame_has_source_only_sky_and_world_ground_with_unchanged_objects(self):
        world=self._fixture()
        before=hashlib.sha256(world.props[0].rgba.tobytes()).hexdigest()
        start=w.frame(world,0,(320,180))
        mid=w.frame(world,w.SECONDS/2,(320,180))
        self.assertEqual(start.size,(320,180))
        self.assertEqual(start.getpixel((10,10)),(163,207,230))
        self.assertNotEqual(start.tobytes(),mid.tobytes())
        self.assertEqual(before,hashlib.sha256(world.props[0].rgba.tobytes()).hexdigest())

    def test_source_silhouette_has_real_alpha(self):
        img=Image.new("RGBA",(20,20),(0,0,0,0))
        ImageDraw.Draw(img).rectangle((4,3,14,17),fill=(230,40,40,255))
        self.assertEqual(w._bbox_alpha(img),(4,3,15,18))


if __name__=="__main__":unittest.main()
