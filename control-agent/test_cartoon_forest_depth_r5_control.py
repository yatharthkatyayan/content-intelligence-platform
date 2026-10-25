"""Allowlisted Windows-only no-argument render action for coherent world r5."""
import unittest
import app


class CoherentWorldR5ControlTests(unittest.TestCase):
    def test_fixed_action_is_allowlisted_and_has_exact_worker_route(self):
        action="media.multiplane-depth-travel.cartoon-forest-coherent-world-r5.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/multiplane-depth-travel/cartoon-forest-coherent-world-r5/render"))
        for kwargs in ({"fps":60},{"sourceUrl":"https://bad"},
                       {"outputName":"../overwrite.mp4"},{"publish":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,kwargs)


if __name__=="__main__":
    unittest.main()
