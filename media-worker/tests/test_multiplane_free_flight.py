"""Any-direction drone + generic registered PNG/SVG world; no special word/mountain."""
import hashlib
import json
import math
import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

from app import multiplane_scene_config as scene
from app import multiplane_free_flight as drone
from app import forest_approach_b_camera_v1 as projector


class GenericDroneTest(unittest.TestCase):
    @staticmethod
    def _raw_keys():
        return [
            {"timeSeconds":0,"cameraXYZ":[0,0,0]},
            {"timeSeconds":.5,"cameraXYZ":[.55,.32,.6],
             "yawDegrees":7,"pitchDownDegrees":-5,"rollDegrees":4},
            {"timeSeconds":1.2,"cameraXYZ":[-.35,-.24,1.1],
             "yawDegrees":-8,"pitchDownDegrees":6,"rollDegrees":-3},
            {"timeSeconds":2.0,"cameraXYZ":[.45,.10,.2],
             "yawDegrees":3,"pitchDownDegrees":-2,"rollDegrees":2},
        ]

    def _stage_scene(self, root):
        p=root/"images"
        p.mkdir(parents=True,exist_ok=True)
        im=Image.new("RGBA",(120,120),(0,0,0,0))
        d=ImageDraw.Draw(im)
        d.ellipse((12,10,115,108),fill=(235,95,35,255))
        d.ellipse((45,43,80,80),fill=(0,0,0,0))
        im.save(p/"center-prop.png")
        sha=hashlib.sha256((p/"center-prop.png").read_bytes()).hexdigest()
        return {"revision":"scene-generic-any-direction-a1",
                "canvas":[320,180],
                "layers":[
                    {"id":"maple-cluster","asset":"center-prop.png","sha256":sha,
                     "z":4,"pose":{"screenX":95,"screenY":30,
                                   "scaleX":.9,"scaleY":.9}},
                    {"id":"far-cluster","asset":"center-prop.png","sha256":sha,
                     "z":12,"pose":{"screenX":196,"screenY":54,
                                   "scaleX":.45,"scaleY":.45}},
                ]}

    def test_direction_freedom_and_exact_keyframes(self):
        keys=drone.validate_drone_keyframes(self._raw_keys(),2.)
        self.assertEqual(len(keys),4)
        for k in keys:
            p=drone.drone_pose_at(keys,k.time)
            self.assertEqual((p.x,p.y,p.z,p.yaw,p.pitch_down,p.roll),k.values)
        self.assertGreater(keys[1].values[0],keys[0].values[0])  # right
        self.assertLess(keys[2].values[0],keys[1].values[0])  # reverse left
        self.assertLess(keys[3].values[2],keys[2].values[2])  # reverse Z
        self.assertLess(keys[2].values[1],keys[1].values[1])  # descend
        self.assertEqual(drone.camera_path_manifest(keys)["perKeyframeStop"],False)

    def test_shared_tangent_at_internal_waypoints(self):
        keys=drone.validate_drone_keyframes(self._raw_keys(),2.)
        dt=.00001
        for knot in keys[1:-1]:
            left=drone.drone_pose_at(keys,knot.time-dt)
            mid=drone.drone_pose_at(keys,knot.time)
            right=drone.drone_pose_at(keys,knot.time+dt)
            for axis in ("x","y","z","yaw","pitch_down","roll"):
                vl=(getattr(mid,axis)-getattr(left,axis))/dt
                vr=(getattr(right,axis)-getattr(mid,axis))/dt
                self.assertAlmostEqual(vl,vr,delta=.05)
        self.assertNotAlmostEqual(drone.drone_pose_at(keys,.6).x,keys[1].values[0])

    def test_invalid_drone_routes_fail_closed(self):
        base=self._raw_keys()
        bad_cases=[
            [],
            [base[0]],
            [base[0],base[0]],
            [{**base[0],"timeSeconds":.3},*base[1:]],
            [base[0],{**base[1],"timeSeconds":0},*base[2:]],
            [*base[:-1],{**base[-1],"timeSeconds":1.9}],
            [*base[:-1],{**base[-1],"cameraXYZ":[0,float("nan"),0]}],
            [*base[:-1],{**base[-1],"yawDegrees":180}],
            [*base[:-1],{**base[-1],"cameraXYZ":[0,0]}],
            [*base[:-1],{**base[-1],"unrecognized":"test"}],
        ]
        for bad in bad_cases:
            with self.subTest(data=repr(bad)[:150]):
                with self.assertRaises(ValueError):
                    drone.validate_drone_keyframes(bad,2.)

    def test_real_orientation_changes_global_projection_and_defaults_preserved(self):
        target=(.6,.5,5.)
        size=(320,180)
        front=projector._project(target,projector.Camera(0,0,0),size)
        self.assertEqual(front,projector._project(
            target,projector.Camera(0,0,0,roll=0),size))
        yaw=projector._project(target,projector.Camera(0,0,0,yaw=12),size)
        pitch=projector._project(target,projector.Camera(0,0,0,pitch_down=12),size)
        roll=projector._project(target,projector.Camera(0,0,0,roll=20),size)
        self.assertNotEqual(front,yaw)
        self.assertNotEqual(front,pitch)
        self.assertNotEqual(front,roll)

    def test_generic_scene_accepts_without_mountains_or_source_specific_paths(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            scene_data=self._stage_scene(root)
            settings={"durationSeconds":2,"fps":8,
                      "outputSize":[320,180],"keyframes":self._raw_keys()}
            request={"flightId":"flight-generic-any-axis-unit",
                     "scene":scene_data,"flight":settings}
            parsed=scene._flight_request(request)
            self.assertEqual(parsed[5],[0.,0.,0.])
            self.assertEqual(parsed[6],[.45,.1,.2])
            prepared=scene._spec(root,scene_data)
            keys=drone.validate_drone_keyframes(settings["keyframes"],2)
            poses=[drone.drone_pose_at(keys,i/8) for i in range(17)]
            self.assertTrue(any(poses[i+1].x<poses[i].x for i in range(16)))
            first=scene._flight_frame(prepared,projector.Camera(0,0,0),(320,180))
            later=poses[11]
            nextimg=scene._flight_frame(prepared,
                  projector.Camera(later.x,later.y,later.z,
                                   later.yaw,later.pitch_down,later.roll),
                  (320,180))
            self.assertNotEqual(first.tobytes(),nextimg.tobytes())

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg and ffprobe required")
    def test_actual_generic_h264_render_source_sha_verify_and_immutability(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            scene_data=self._stage_scene(root)
            request={
                "flightId":"flight-generic-any-axis-smoke",
                "scene":scene_data,
                "flight":{"durationSeconds":2,"fps":8,
                          "outputSize":[320,180],"keyframes":self._raw_keys()}
            }
            result=scene.render_camera_flight(root,request)
            self.assertEqual(result["status"],"WINDOWS_CAMERA_FLIGHT_READY_FOR_REVIEW")
            self.assertIsNone(result["mountainZ"])
            self.assertEqual(result["cameraPath"]["mode"],
                             "GENERIC_XYZ_YAW_PITCH_ROLL_C1_HERMITE_V2")
            self.assertEqual(len(result["sampledFrames"]),6)
            self.assertEqual(len(result["sampledFrames"][0]["cameraRotationDegrees"]),3)
            verified=scene.verify_camera_flight(root,request["flightId"])
            self.assertEqual(verified["status"],"WINDOWS_CAMERA_FLIGHT_VERIFIED")
            self.assertEqual(verified["videoSHA256"],result["videoSHA256"])
            with self.assertRaises(FileExistsError):
                scene.render_camera_flight(root,request)


if __name__=="__main__":
    unittest.main()
