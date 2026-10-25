"""Guarded zero-argument original premium arrow render route."""
import unittest
import app


class PremiumArrowControlTests(unittest.TestCase):
    def test_fixed_action_with_no_caller_paths(self):
        name="media.multiplane-depth-travel.lanka-premium-arrow-volley-r1.render"
        self.assertIn(name,app.MUTATING_ACTIONS)
        call=app.command_to_call(name,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/multiplane-depth-travel/lanka-premium-arrow-volley-r1/render"))
        for unexpected in ({"file":"other.png"},{"sourcePath":"../other.png"},
                           {"output":"collision.mp4"},{"count":50000}):
            with self.assertRaises(ValueError):
                app.command_to_call(name,unexpected)


if __name__=="__main__":
    unittest.main()
