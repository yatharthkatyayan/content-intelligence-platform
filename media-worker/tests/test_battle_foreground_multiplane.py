"""Isolated 16:9 Lanka first-major-layer smoke and alpha safety tests."""
from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from app import battle_foreground_multiplane as scene


class ForegroundChaosTests(unittest.TestCase):
    def test_always_landscape_and_actual_alpha_cutouts(self):
        self.assertEqual(scene.SIZE,(1920,1080))
        self.assertEqual(scene.SIZE[0]/scene.SIZE[1],16/9)
        props=scene.build_props()
        self.assertEqual(len(props),25)
        self.assertEqual(len(set(x.name for x in props)),25)
        self.assertGreater(len(set(x.kind for x in props)),7)
        self.assertGreater(max(x.scale for x in props),1.4)
        self.assertLess(min(x.scale for x in props),.6)
        self.assertGreater(max(x.z for x in props)-min(x.z for x in props),6)
        self.assertTrue(scene.safe_clearance(props))
        dense=scene.build_props(revision="r2")
        self.assertEqual(len(dense),95)
        self.assertTrue(scene.safe_clearance(dense))
        self.assertEqual([x.name for x in dense[:25]],[x.name for x in props])
        self.assertEqual([x.image.tobytes() for x in dense[:25]],
                         [x.image.tobytes() for x in props])
        for p in props:
            self.assertEqual(p.image.mode,"RGBA")
            lo,hi=p.image.getchannel("A").getextrema()
            self.assertEqual(lo,0)
            self.assertGreater(hi,40)

    def test_continuous_camera_no_per_layer_stop_or_recenter(self):
        previous=None
        for i in range(1,299):
            z,cx,cy=scene.camera_state(scene.SECONDS*i/300)
            if previous is not None:
                self.assertGreater(z,previous[0])
                self.assertLess(abs(cx-previous[1]),40)
                self.assertLess(abs(cy-previous[2]),40)
            previous=(z,cx,cy)
        self.assertGreater(scene.camera_state(7)[0],scene.camera_state(3)[0])
        self.assertNotEqual(scene.camera_xy(2.3),scene.camera_xy(6.9))

    def test_preview_changes_and_immutable_reusable_alpha_assets(self):
        props=scene.build_props()
        bg=scene._background((320,180))
        a=scene.frame_at(0.1,props,bg,(320,180))
        b=scene.frame_at(5.0,props,bg,(320,180))
        self.assertEqual(a.size,(320,180))
        self.assertNotEqual(a.tobytes(),b.tobytes())
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            first=scene._save_reusable_props(root,props)
            second=scene._save_reusable_props(root,props)
            self.assertEqual(first,second)
            self.assertTrue(all((root/p["path"]).exists() for p in first))
            dense=scene.build_props(revision="r2")
            expanded=scene._save_reusable_props(root,dense)
            self.assertEqual(len(expanded),95)
            self.assertEqual(first,expanded[:25])
            # Never overwrite an older reused filename when its artwork differs.
            dest=root/first[0]["path"]
            Image.new("RGBA",(600,360),(244,9,10,255)).save(dest)
            with self.assertRaises(FileExistsError):
                scene._save_reusable_props(root,props)

    def test_dense_r2_maintains_visible_scene_and_is_a_new_immutable_name(self):
        self.assertNotEqual(scene.OUTPUT_NAME,scene.OUTPUT_NAME_R2)
        self.assertIn("dense-r2",scene.OUTPUT_NAME_R2)
        bg=scene._background_r2((320,180))
        self.assertEqual(bg.size,(320,180))
        props=scene.build_props(revision="r2")
        self.assertNotEqual(scene.frame_at(1.5,props,bg,(320,180)).tobytes(),
                            scene.frame_at(8.3,props,bg,(320,180)).tobytes())

    def test_actual_ffmpeg_short_landscape_h264_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            result=scene.render_foreground(root,size=(320,180),fps=12,
                 seconds=1.0,name="test-lanka-foreground-landscape-smoke.mp4")
            self.assertEqual((result["width"],result["height"]),(320,180))
            self.assertEqual(result["frames"],12)
            self.assertEqual(len(result["props"]),25)
            self.assertTrue(result["camera"]["passesPhysicalXYClearance"])
            video=root/result["relativePath"]
            self.assertTrue(video.exists())
            self.assertTrue(video.with_suffix(".json").exists())
            self.assertGreater(video.stat().st_size,1000)
            with self.assertRaises(FileExistsError):
                scene.render_foreground(root,size=(320,180),fps=12,
                     seconds=1.0,name="test-lanka-foreground-landscape-smoke.mp4")


if __name__=="__main__":
    unittest.main()
