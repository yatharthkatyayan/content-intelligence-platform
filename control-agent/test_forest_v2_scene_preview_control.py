"""Enforce no user paths or unknown options for V2 scene still previews."""
import unittest
import app


class V2ScenePreviewControlTests(unittest.TestCase):
    def test_preview_no_args(self):
        action="media.forest-v2-scene.preview"
        self.assertIn(action, app.MUTATING_ACTIONS)
        call=app.command_to_call(action,{})
        self.assertEqual(call.method,"POST")
        self.assertTrue(call.url.endswith("/api/v1/media/forest-approach-b-v2/scenic-preview-render"))
        for args in ({"path":"../x"},{"overwrite":True},{"camera":{"z":100}}):
            with self.assertRaises(ValueError):
                app.command_to_call(action,args)

    def test_read_only_inspection_labels(self):
        for label in ("opening","near","middle","late"):
            call=app.command_to_call("media.forest-v2-scene.inspect-"+label,{})
            self.assertEqual(call.method,"GET")
            self.assertTrue(call.url.endswith("/scenic-preview-inspect/"+label))


if __name__=="__main__":
    unittest.main()
