"""Control agent allows only exact forest SVG kit installation and status."""
import unittest
import app


class ForestSvgKitControlTests(unittest.TestCase):
    def test_install_allowlist_no_args(self):
        action="media.forest-svg-kit.install"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/install"))
        for bad in ({"source":"http://example.com"},{"outputName":"../legacy.svg"},{"overwrite":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,bad)
    def test_readonly_status(self):
        call=app.command_to_call("media.forest-svg-kit.status",{})
        self.assertEqual(call.method,"GET")
        self.assertTrue(call.url.endswith("/api/v1/media/scene-packs/pastoral-forest-approach-b-v1/status"))
        with self.assertRaises(ValueError):
            app.command_to_call("media.forest-svg-kit.status",{"path":".."})

if __name__=="__main__":
    unittest.main()
