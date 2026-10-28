"""Control agent has exactly one bounded, reusable scene pose interface."""
import unittest
import app


class GenericMultiplaneControlTest(unittest.TestCase):
    def test_ancient_runes_page_routes_get_and_rejects_invalid_page(self):
        call=app.command_to_call("media.ancient-runes.assets.page",{"page":0})
        self.assertEqual(call.method,"GET")
        self.assertTrue(call.url.endswith("/api/v1/media/ancient-runes/assets/page/0"))
        self.assertNotIn("media.ancient-runes.assets.page",app.MUTATING_ACTIONS)
        for args in ({},{"page":"0"},{"page":-1},{"page":20}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.ancient-runes.assets.page",args)

    def test_verified_multiplane_world_transition_controls(self):
        payload = {
            "filmId": "film-ruins-to-forest-a1",
            "clips": [
                {"flightId": "flight-ruins-a1", "startFrame": 0, "frameCount": 119},
                {"flightId": "flight-forest-a1", "startFrame": 0, "frameCount": 90},
            ],
            "fadeFrames": 6,
        }
        action = "media.multiplane.world-transition.render"
        self.assertIn(action, app.MUTATING_ACTIONS)
        cmd = app.command_to_call(action, payload)
        self.assertEqual(cmd.method, "POST")
        self.assertEqual(cmd.body, payload)
        self.assertTrue(cmd.url.endswith("/api/v1/media/multiplane-world-transition/render"))
        for endpoint in ("inspect", "verify"):
            name = "media.multiplane.world-transition." + endpoint
            self.assertNotIn(name, app.MUTATING_ACTIONS)
            args = {"filmId": "film-ruins-to-forest-a1"}
            if endpoint == "inspect":
                args["which"] = 0
            inspect = app.command_to_call(name, args)
            self.assertEqual(inspect.method, "GET")
            self.assertIn("/multiplane-world-transition/" + endpoint + "/", inspect.url)
        for bad in (
            {"filmId": "film-../escape", "clips": payload["clips"], "fadeFrames": 6},
            {**payload, "fadeFrames": True},
            {**payload, "clips": [{"flightId": "../escape", "startFrame": 0, "frameCount": 30}]},
            {**payload, "clips": [{**payload["clips"][0], "path": "C:/outside"}] + payload["clips"][1:]},
        ):
            with self.assertRaises(ValueError):
                app.command_to_call(action, bad)

    def test_any_pinned_png_svg_scene_is_one_action(self):
        payload={
            "revision":"scene-example-a1","canvas":[1672,941],
            "layers":[
                {"id":"actor","asset":"characters/boy.png","sha256":"0"*64,"z":5,
                 "pose":{"screenX":475,"screenY":260,"scaleX":.3,"scaleY":.385}},
                {"id":"tree","asset":"props/tree.svg","sha256":"1"*64,
                 "rasterSize":[500,800],"z":3,
                 "pose":{"x":1.0,"y":-0.5,"width":1.2,"height":2.0}},
            ],
        }
        self.assertIn("media.multiplane-scene.render",app.MUTATING_ACTIONS)
        c=app.command_to_call("media.multiplane-scene.render",payload)
        self.assertEqual(c.method,"POST")
        self.assertEqual(c.body,payload)
        self.assertTrue(c.url.endswith("/api/v1/media/multiplane-scene/render"))
        for suffix in ("inspect","verify"):
            action="media.multiplane-scene."+suffix
            self.assertNotIn(action,app.MUTATING_ACTIONS)
            result=app.command_to_call(action,{"revision":"scene-example-a1"})
            self.assertEqual(result.method,"GET")
            self.assertTrue(result.url.endswith("/api/v1/media/multiplane-scene/"+suffix+"/scene-example-a1"))

    def test_wrong_payload_or_scene_id_fails(self):
        for data in ({"revision":"scene-x","canvas":[300,200]},
                     {"revision":"scene-x","canvas":[300,200],"layers":[]},
                     {"revision":"scene-x","canvas":[300,200],"layers":[{}],"path":"/tmp"},
                     {}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.multiplane-scene.render",data)
        for rev in ("../bad","r4-rocks-a1","scene-X","scene-../../evil",None):
            with self.assertRaises(ValueError):
                app.command_to_call("media.multiplane-scene.inspect",{"revision":rev})


    def test_generic_flight_video_actions_reuse_scene_json(self):
        payload={"flightId":"flight-past-mountain-a1",
            "scene":{"revision":"scene-forest-current-a2","canvas":[1672,941],"layers":[
                {"id":"mountains","asset":"mountains.png","sha256":"0"*64,"z":38,
                 "pose":{"screenX":0,"screenY":0,"scaleX":1,"scaleY":1}}
            ]},
            "flight":{"durationSeconds":8,"fps":15,"outputSize":[960,540],
                      "startCameraXYZ":[0,0,0],"endCameraXYZ":[0,0,40.5]}}
        c=app.command_to_call("media.multiplane-scene.camera-flight.render",payload)
        self.assertIn("media.multiplane-scene.camera-flight.render",app.MUTATING_ACTIONS)
        self.assertEqual(c.method,"POST")
        self.assertEqual(c.body,payload)
        self.assertTrue(c.url.endswith("/api/v1/media/multiplane-scene/camera-flight/render"))
        for name in ("inspect","verify"):
            action="media.multiplane-scene.camera-flight."+name
            self.assertNotIn(action,app.MUTATING_ACTIONS)
            args={"flightId":"flight-past-mountain-a1"}
            if name=="inspect": args["which"]=2
            check=app.command_to_call(action,args)
            self.assertEqual(check.method,"GET")
            self.assertIn("/camera-flight/"+name+"/flight-past-mountain-a1",check.url)
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-scene.camera-flight.inspect",
                                {"flightId":"flight-../escape","which":0})
        with self.assertRaises(ValueError):
            app.command_to_call("media.multiplane-scene.camera-flight.render",
                                {"path":"C:\\sneaky","flightId":"flight-a"})



if __name__=="__main__":
    unittest.main()
