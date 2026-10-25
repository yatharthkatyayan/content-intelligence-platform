"""Windows fixed no-args forest r4 route: no user paths or publication side effects."""
import unittest
import app


class CartoonForestForwardZR4ControlTests(unittest.TestCase):
    def test_approved_command(self):
        name="media.multiplane-depth-travel.cartoon-forest-forward-z-r4.render"
        self.assertIn(name,app.MUTATING_ACTIONS)
        call=app.command_to_call(name,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith(
            "/api/v1/media/multiplane-depth-travel/cartoon-forest-forward-z-r4/render"))
        for args in ({"output":"../rewrite.mp4"},{"sourceUrl":"https://x"},
                     {"fps":60},{"publish":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(name,args)


if __name__=="__main__":
    unittest.main()
