"""General XY alpha-gap routing and r5 real seven-plane render regression."""
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from PIL import Image, ImageDraw
from app import word_multiplane as m


class FullXYDroneTests(unittest.TestCase):
    @staticmethod
    def _assets(root):
        folder=root/"images"
        folder.mkdir(parents=True)
        for i, (_, filename, _) in enumerate(m.WORDS):
            image=Image.new("RGBA",(941,1672),(0,0,0,0))
            draw=ImageDraw.Draw(image)
            draw.rectangle((45,620,896,1060),fill=(239,234,224,255))
            if i<6:
                x,y=m.NEGATIVE_SPACE_TARGETS[i]
                draw.ellipse((x-85,y-85,x+85,y+85),fill=(0,0,0,0))
            image.save(folder/filename)

    @staticmethod
    def _spread():
        # Large upward and downward camera passages; left, right, corners.
        return ((205/941,837/1672),(.8,.27),(.76,.71),
                (.2,.29),(.69,.73),(.61,.28))

    def test_any_xy_really_means_top_bottom_corners_and_full_plane(self):
        with tempfile.TemporaryDirectory() as temp:
            self._assets(Path(temp))
            with mock.patch.object(m,"SIZE",(270,480)):
                layers,_=m._load_words(Path(temp),verify_hash=False)
                targets=((.04,.06),(.96,.94),(.05,.92),(.95,.08),
                         (.25,.25),(.80,.80))
                result=m.resolve_xy_gap_targets(layers,targets,max_nudge_px=0)
                self.assertEqual(len(result),6)
                self.assertLess(result[0]["normalizedXY"][1],.1)
                self.assertGreater(result[1]["normalizedXY"][1],.9)
                self.assertEqual([p["nudgedPx"] for p in result],[0]*6)
                self.assertTrue(all(p["maximumAlpha"]<=80 for p in result))
                for p,target in zip(result,targets):
                    self.assertAlmostEqual(p["normalizedXY"][0],target[0],delta=.01)
                    self.assertAlmostEqual(p["normalizedXY"][1],target[1],delta=.01)

    def test_strict_opaque_rejected_and_nearest_gap_within_bounds(self):
        with tempfile.TemporaryDirectory() as temp:
            self._assets(Path(temp))
            with mock.patch.object(m,"SIZE",(270,480)):
                layers,_=m._load_words(Path(temp),verify_hash=False)
                desired=list(self._spread())
                desired[0]=(.5,.5)  # opaque main word, not O hole
                with self.assertRaisesRegex(ValueError,"No sufficiently transparent"):
                    m.resolve_xy_gap_targets(layers,tuple(desired),max_nudge_px=0)
                desired[0]=(.09,.43)
                results=m.resolve_xy_gap_targets(layers,tuple(desired),max_nudge_px=70)
                self.assertEqual(len(results),6)
                self.assertTrue(all(p["maximumAlpha"]<=80 for p in results))
                self.assertLessEqual(results[0]["nudgedPx"],70)
                for invalid in (((float("nan"),.3),)*6,
                                ((.5,-.1),)*6,((.5,1.1),)*6):
                    with self.assertRaises(ValueError):
                        m.resolve_xy_gap_targets(layers,invalid)

    def test_r5_global_xy_camera_changes_significant_y_and_no_z_pause(self):
        with tempfile.TemporaryDirectory() as temp:
            self._assets(Path(temp))
            with mock.patch.object(m,"SIZE",(270,480)):
                layers,_=m._load_words(Path(temp),verify_hash=False)
                holes=m.resolve_xy_gap_targets(layers,self._spread(),max_nudge_px=60)
                ys=[p["renderPixel"][1] for p in holes]
                self.assertGreater(max(ys)-min(ys),.35*m.SIZE[1])
                path=m._r4_waypoints(holes)
                self.assertEqual(len(path),7)
                for crossing in range(1,7):
                    x,y=m._r4_hermite_camera_xy(float(crossing),path)
                    self.assertAlmostEqual(x,path[crossing][0])
                    self.assertAlmostEqual(y,path[crossing][1])
                    time=m.SECONDS*(1-(1-crossing/m.R4_Z_END)**(1/m.R4_GLOBAL_EASE_EXPONENT))
                    left,_=m._r4_path(time-.006,holes)
                    right,_=m._r4_path(time+.006,holes)
                    self.assertGreater(left,crossing-.02)
                    self.assertGreater(right,crossing)
                frames=[m.frame_at_continuous_drone(t,layers,m._background(),holes)
                        for t in (0,1.5,3,5,7.8)]
                self.assertEqual(len({f.tobytes() for f in frames}),5)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg/ffprobe required")
    def test_actual_mp4_r5_immutable_and_route_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            self._assets(root)
            with mock.patch.object(m,"SIZE",(120,216)), \
                 mock.patch.object(m,"FPS",12), \
                 mock.patch.object(m,"SECONDS",1.0), \
                 mock.patch.object(m,"OUTPUT_NAME_R5","word-xy-test-r5.mp4"):
                receipt=m.render_words(root,verify_hash=False,revision="r5")
                self.assertEqual(receipt["revision"],"r5")
                self.assertEqual(receipt["frameCount"],12)
                self.assertEqual(receipt["camera"]["gapPlanning"],"ANY_XY_TRUE_ALPHA")
                self.assertFalse(receipt["camera"]["perLayerStops"])
                self.assertFalse(receipt["camera"]["perLayerRecentering"])
                self.assertEqual(len(receipt["realAlphaHoles"]),6)
                file=root/receipt["relativePath"]
                self.assertTrue(file.exists())
                self.assertEqual(json.loads(file.with_suffix(".json").read_text())["sha256"],
                                 receipt["sha256"])
                with self.assertRaises(FileExistsError):
                    m.render_words(root,verify_hash=False,revision="r5")
