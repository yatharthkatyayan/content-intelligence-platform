"""The generic art-pack action must remain controlled and reusable."""
import unittest
import app

class ReferenceDecomposeControlTest(unittest.TestCase):
    def test_art_pack_endpoint(self):
        action = "media.multiplane-scene.prepare-from-reference"
        self.assertIn(action, app.MUTATING_ACTIONS)
        payload = {
            "packId": "pack-demo-scene-a1",
            "source": {"asset": "original.png", "sha256": "a" * 64},
            "layers": [
                {"id": "sky", "z": 90, "mask": {"full": True}},
                {"id": "foreground", "z": 10, "mask": {
                    "polygons": [[[10, 10], [90, 10], [90, 90]]]}}
            ],
        }
        route = app.command_to_call(action, payload)
        self.assertEqual(route.method, "POST")
        self.assertEqual(route.body, payload)
        self.assertTrue(route.url.endswith(
            "/api/v1/media/multiplane-scene/prepare-from-reference"))

if __name__ == "__main__":
    unittest.main()
