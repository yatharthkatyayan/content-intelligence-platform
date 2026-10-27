"""Data-only rock pose controls reuse approved V8 R3; no arbitrary paths."""
import unittest
import app

class RockPoseControlTest(unittest.TestCase):
    def test_accept_two_rocks_data_and_inspect(self):
        action = "media.forest-v8.rock-poses.render"
        self.assertIn(action, app.MUTATING_ACTIONS)
        payload = {"revision": "r4-rocks-a1", "rocks": [
            {"id":"rocks_left","screenX":70,"screenY":520,"scale":0.42,"z":2.6},
            {"id":"rocks_right","screenX":1170,"screenY":565,"scale":0.33,"z":2.7},
        ]}
        call = app.command_to_call(action, payload)
        self.assertEqual(call.method, "POST")
        self.assertEqual(call.body, payload)
        self.assertTrue(call.url.endswith("/v8-rock-poses/render"))
        for name in ("inspect", "verify"):
            operation="media.forest-v8.rock-poses."+name
            self.assertNotIn(operation, app.MUTATING_ACTIONS)
            out=app.command_to_call(operation, {"revision":"r4-rocks-a1"})
            self.assertEqual(out.method, "GET")
            self.assertTrue(out.url.endswith("/v8-rock-poses/"+name+"/r4-rocks-a1"))

    def test_bad_control_arguments_rejected(self):
        for args in ({}, {"path":"C:/private"}, {"revision":"r4-a","rocks":{}},
                     {"revision":"r4-a","rocks":[],"source":"unverified"}):
            with self.assertRaises(ValueError):
                app.command_to_call("media.forest-v8.rock-poses.render", args)
        for rev in ("../", "foo", "r4-%2f", "", "r4-../../escape"):
            with self.assertRaises(ValueError):
                app.command_to_call("media.forest-v8.rock-poses.inspect", {"revision":rev})

if __name__ == "__main__":
    unittest.main()
