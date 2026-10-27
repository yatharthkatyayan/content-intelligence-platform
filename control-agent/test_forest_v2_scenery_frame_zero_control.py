"""GitHub controls can only render/inspect five scenery planes at camera zero."""
import unittest
import app


class SceneryControlTests(unittest.TestCase):
    def test_pinned_source_render(self):
        action="media.forest-v2-reference.scenery-only-render"
        self.assertIn(action,app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/scenery-only-frame-zero-render"))
        for args in ({"boy":True},{"path":"C:/bad"},{"camera":"move"},{"approved":True}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,args)

    def test_fixed_preview_views(self):
        action="media.forest-v2-reference.scenery-only-inspect"
        self.assertNotIn(action,app.MUTATING_ACTIONS)
        for view in ("opening","comparison","source-mask"):
            call=app.command_to_call(action,{"view":view})
            self.assertEqual(call.method,"GET")
            self.assertTrue(call.url.endswith("/scenery-only-frame-zero-inspect/"+view))
        for args in ({},{"view":"../outside"},{"view":"opening","path":"x"},{"view":42}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,args)

    def test_read_only_replay(self):
        action="media.forest-v2-reference.scenery-only-verify"
        self.assertNotIn(action,app.MUTATING_ACTIONS)
        self.assertEqual(app.command_to_call(action,{}).method,"GET")
        with self.assertRaises(ValueError):
            app.command_to_call(action,{"force":True})


if __name__=="__main__":
    unittest.main()
