"""First Disney multiplane forest video uses a fixed no-input Windows worker route."""
import unittest
import app

class ForestApproachBCameraV1ControlTests(unittest.TestCase):
    def test_render_action_is_exact_allowlisted_mutation(self):
        action="media.multiplane-depth-travel.forest-approach-b-camera-v1.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/api/v1/media/multiplane-depth-travel/forest-approach-b-camera-v1/render"))
        for inputs in ({"path":"../x"},{"camera":{"z":99}},{"overwrite":True},{"upload":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,inputs)

if __name__=="__main__":unittest.main()
