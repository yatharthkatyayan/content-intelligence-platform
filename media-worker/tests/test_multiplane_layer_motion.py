"""Deterministic independently animated world cutouts + free camera tests."""
import hashlib
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from app import multiplane_layer_motion as motion
from app import multiplane_scene_config as scenes
from app import forest_approach_b_camera_v1 as projection


class GenericLayerAnimationTests(unittest.TestCase):
    @staticmethod
    def _track():
        return {
            "layerId":"pine","poseFps":8,"pivot":"BOTTOM_CENTER",
            "keyframes":[
                {"timeSeconds":0.0,"offsetXYZ":[0,0,0],"rotationDegrees":0,"scale":1},
                {"timeSeconds":0.5,"offsetXYZ":[.1,.02,0],"rotationDegrees":7,"scale":1},
                {"timeSeconds":1.0,"offsetXYZ":[-.1,0,0],"rotationDegrees":-5,"scale":1},
                {"timeSeconds":1.5,"offsetXYZ":[.05,.01,0],"rotationDegrees":4,"scale":1},
                {"timeSeconds":2.0,"offsetXYZ":[0,0,0],"rotationDegrees":0,"scale":1},
            ],
        }

    def _scene(self,root):
        images=root/"images"
        images.mkdir(parents=True,exist_ok=True)
        p=images/"pine.png"
        im=Image.new("RGBA",(110,180),(0,0,0,0))
        d=ImageDraw.Draw(im)
        d.polygon([(55,3),(6,155),(100,155)],fill=(30,124,55,255))
        d.rectangle((49,128,60,179),fill=(116,60,31,255))
        im.save(p)
        sha=hashlib.sha256(p.read_bytes()).hexdigest()
        return {"revision":"scene-pine-motion-smoke",
                "canvas":[320,180],
                "layers":[{"id":"pine","asset":"pine.png","sha256":sha,
                           "z":5,"pose":{"screenX":100,"screenY":15,
                                         "scaleX":.65,"scaleY":.80}}]}

    def test_world_animation_poses_are_independent_and_stepped(self):
        item=motion.validate_motion_tracks([self._track()],2.,["pine"])[0]
        self.assertEqual(item.pivot,"BOTTOM_CENTER")
        self.assertEqual(motion.motion_pose_at(item,0).rotation,0)
        self.assertEqual(motion.motion_pose_at(item,.5).rotation,7)
        self.assertEqual(motion.motion_pose_at(item,1.).rotation,-5)
        p=motion.motion_pose_at(item,.391)
        p2=motion.motion_pose_at(item,.44)
        self.assertEqual(p,p2)  # Both hold same 8-fps drawing pose
        p3=motion.motion_pose_at(item,.51)
        self.assertNotEqual(p2,p3)
        self.assertTrue(motion.motion_manifest((item,))[0]["keyframes"])

    def test_grounded_bottom_pivot_stays_fixed_when_swaying(self):
        a=[(-.5,1,5),(.5,1,5),(.5,-1,5),(-.5,-1,5)]
        p=motion.MotionPose(0,0,0,20,1)
        moved=motion.moved_quad(a,p,"BOTTOM_CENTER")
        # Bottom-centre is immutable in world space (no hovering stem).
        base=((moved[2][0]+moved[3][0])/2,
              (moved[2][1]+moved[3][1])/2)
        self.assertAlmostEqual(base[0],0,places=8)
        self.assertAlmostEqual(base[1],-1,places=8)
        self.assertEqual({x[2] for x in moved},{5})

    def test_invalid_animation_tracks_fail_closed(self):
        good=self._track()
        examples=[
            [],
            [good,good],
            [{**good,"layerId":"not-in-scene"}],
            [{**good,"pivot":"INVENTED"}],
            [{**good,"poseFps":0}],
            [{**good,"keyframes":[{**good["keyframes"][0],"offsetXYZ":[0,0,1]},*good["keyframes"][1:]]}],
            [{**good,"keyframes":[good["keyframes"][0],good["keyframes"][-1],good["keyframes"][1]]}],
            [{**good,"keyframes":[good["keyframes"][0],{**good["keyframes"][-1],"scale":float("nan")}]}],
            [{**good,"debug":"ignore"}],
        ]
        for ex in examples:
            with self.subTest(ex=repr(ex)[:100]),self.assertRaises(ValueError):
                motion.validate_motion_tracks(ex,2.,["pine"])

    def test_camera_zero_identical_and_world_motion_frame_differs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); data=self._scene(root)
            world=scenes._spec(root,data)
            track=motion.validate_motion_tracks([self._track()],2.,["pine"])[0]
            static=scenes._flight_frame(world,projection.Camera(0,0,0),(320,180))
            opening=scenes._flight_frame(world,projection.Camera(0,0,0),(320,180),{"pine":track},0)
            self.assertEqual(static.tobytes(),opening.tobytes())
            moving=scenes._flight_frame(world,projection.Camera(0,0,0),(320,180),{"pine":track},.5)
            self.assertNotEqual(static.tobytes(),moving.tobytes())
            moving_camera=scenes._flight_frame(world,projection.Camera(.05,0,.4),(320,180),{"pine":track},.5)
            self.assertNotEqual(moving.tobytes(),moving_camera.tobytes())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "actual FFmpeg/FFprobe runtime required")
    def test_actual_windows_compatible_mp4_and_immutable_source_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); world=self._scene(root)
            settings={
                "durationSeconds":2,"fps":8,"outputSize":[320,180],
                "keyframes":[
                    {"timeSeconds":0,"cameraXYZ":[0,0,0]},
                    {"timeSeconds":1,"cameraXYZ":[.05,.05,.5],"yawDegrees":2},
                    {"timeSeconds":2,"cameraXYZ":[-.1,0,1]},
                ],
                "layerAnimations":[self._track()],
            }
            request={"flightId":"flight-pine-motion-smoke","scene":world,"flight":settings}
            result=scenes.render_camera_flight(root,request)
            self.assertEqual(result["status"],"WINDOWS_ANIMATED_MULTIPLANE_READY_FOR_REVIEW")
            self.assertFalse(result["cameraOnly"])
            self.assertEqual(len(result["layerAnimations"]),1)
            manifest=json.loads((root/scenes.FLIGHTS/request["flightId"]/"flight-manifest.json").read_text())
            self.assertEqual(manifest["schema"],scenes.FLIGHT_SCHEMA_ANIMATED)
            self.assertFalse(manifest["allWorldPlanesFixed"])
            verified=scenes.verify_camera_flight(root,request["flightId"])
            self.assertEqual(verified["status"],"WINDOWS_CAMERA_FLIGHT_VERIFIED")
            self.assertFalse(verified["cameraOnly"])
            self.assertEqual(verified["videoSHA256"],result["videoSHA256"])
            with self.assertRaises(FileExistsError):
                scenes.render_camera_flight(root,request)


if __name__ == "__main__":
    unittest.main()
