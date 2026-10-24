"""r4 regression: one drone camera through fixed-position true alpha holes."""
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from PIL import Image, ImageDraw
from app import word_multiplane as m


class ContinuousWordDroneTest(unittest.TestCase):
    @staticmethod
    def _stage(root):
        folder=root/"images"
        folder.mkdir(parents=True, exist_ok=True)
        for i, (_, filename, _) in enumerate(m.WORDS):
            im=Image.new("RGBA",(941,1672),(0,0,0,0))
            d=ImageDraw.Draw(im)
            d.rectangle((45,620,896,1060),fill=(220,220,235,255))
            if i<6:
                hx,hy=m.NEGATIVE_SPACE_TARGETS[i]
                d.ellipse((hx-75,hy-75,hx+75,hy+75),fill=(0,0,0,0))
            im.save(folder/filename)

    @staticmethod
    def _holes():
        w,h=m.SIZE
        return [{"renderPixel":[round(x*w/941),round(y*h/1672)]}
                for x,y in m.NEGATIVE_SPACE_TARGETS]

    def test_forward_z_never_stops_at_a_word(self):
        holes=self._holes()
        previous=-1.0
        for i in range(0,201):
            t=m.SECONDS*i/200
            z,_=m._r4_path(t,holes)
            self.assertGreater(z,previous)
            previous=z
        self.assertAlmostEqual(previous,m.R4_Z_END)
        for k in range(1,7):
            # Each layer crossing occurs at strictly positive forward speed.
            t=m.SECONDS*(1-(1-k/m.R4_Z_END)**(1/m.R4_GLOBAL_EASE_EXPONENT))
            z1,_=m._r4_path(t-.002,holes)
            z2,_=m._r4_path(t+.002,holes)
            self.assertLess(z1,k)
            self.assertGreater(z2,k)
            self.assertGreater((z2-z1)/.004,.1)

    def test_hole_waypoints_with_no_recenter_and_c1_camera_velocity(self):
        holes=self._holes()
        points=m._r4_waypoints(holes)
        self.assertEqual(points[0],(0.0,0.0))
        self.assertEqual(len(points),7)
        self.assertGreater(abs(points[1][0]),30)  # crossing ONE is off-center
        for k in range(1,7):
            at=m._r4_hermite_camera_xy(float(k),points)
            self.assertAlmostEqual(at[0],points[k][0],places=5)
            self.assertAlmostEqual(at[1],points[k][1],places=5)
        # At an internal crossing the drone's lateral tangent is carried
        # through, instead of resetting camera XY velocity to zero.
        eps=.0001
        for k in range(1,6):
            l=m._r4_hermite_camera_xy(k-eps,points)
            mid=m._r4_hermite_camera_xy(float(k),points)
            r=m._r4_hermite_camera_xy(k+eps,points)
            for axis in (0,1):
                vl=(mid[axis]-l[axis])/eps
                vr=(r[axis]-mid[axis])/eps
                self.assertAlmostEqual(vl,vr,delta=.3)
            self.assertGreater(
                math.dist(l,r),.01)  # camera doesn't pause

    def test_letter_holes_are_real_and_video_view_does_not_recenter(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            self._stage(root)
            with mock.patch.object(m,"SIZE",(270,480)):
                images,_=m._load_words(root,verify_hash=False)
                holes=m._verify_negative_space_targets(images)
                bg=m._background()
                samples=[m.frame_at_continuous_drone(t,images,bg,holes)
                         for t in (.1,.8,1.65,3.0,4.0,6.2,7.9)]
                self.assertEqual(len({s.tobytes() for s in samples}),len(samples))
                waypoints=m._r4_waypoints(holes)
                for i in range(6):
                    # At the instant of crossing foreground alpha hole, the
                    # next physical plane is still fixed at world (0,0).
                    self.assertNotEqual(waypoints[i+1],(0.,0.))
                    z=i+.99999
                    at=m._r4_hermite_camera_xy(z,waypoints)
                    warped=m._r3_warp(images[i],(0.,0.),at,m.R4_FOCAL/(i+1-z))
                    self.assertLess(warped.getpixel((135,240))[3],80)
                a=m.frame_at_continuous_drone(7.75,images,bg,holes)
                b=m.frame_at_continuous_drone(7.95,images,bg,holes)
                # Even the last fraction has motion (no static final hold).
                self.assertNotEqual(a.tobytes(),b.tobytes())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg/ffprobe not on PATH")
    def test_r4_h264_manifest_and_immutable_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            self._stage(root)
            with mock.patch.object(m,"SIZE",(120,216)), \
                 mock.patch.object(m,"FPS",12), \
                 mock.patch.object(m,"SECONDS",1.0), \
                 mock.patch.object(m,"OUTPUT_NAME_R4","multiplane-words-drone-smoke-r4.mp4"):
                result=m.render_words(root,verify_hash=False,revision="r4")
                self.assertEqual(result["revision"],"r4")
                self.assertEqual(result["frameCount"],12)
                self.assertEqual(len(result["realAlphaHoles"]),6)
                self.assertEqual(result["camera"]["mode"],"CONTINUOUS_DRONE_FIXED_WORLD_PLANES")
                self.assertFalse(result["camera"]["perLayerRecentering"])
                self.assertFalse(result["camera"]["perLayerStops"])
                self.assertEqual(result["camera"]["finalHoldSeconds"],0)
                dest=root/result["relativePath"]
                self.assertTrue(dest.is_file())
                self.assertEqual(json.loads(dest.with_suffix(".json").read_text())["sha256"],result["sha256"])
                with self.assertRaises(FileExistsError):
                    m.render_words(root,verify_hash=False,revision="r4")
