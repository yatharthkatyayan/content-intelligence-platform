"""Control agent must only accept fixed, user-authorized Windows forest r7."""
import unittest
import app


class ForestR7ControlTests(unittest.TestCase):
    def test_r7_command_is_allowlisted_and_args_rejected(self):
        action="media.multiplane-depth-travel.cartoon-forest-reference-leg-gap-r7.render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/multiplane-depth-travel/cartoon-forest-reference-leg-gap-r7/render"))
        for invalid in ({"outputName":"../../overwritten.mp4"},{"fps":60},
                        {"sourceUrl":"https://example.com"},{"publish":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,invalid)


if __name__=="__main__":
    unittest.main()
