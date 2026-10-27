"""Reusable reference -> independently SHA-verified alpha cards."""
import hashlib
import io
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from app import multiplane_source_decompose as decompose
from app import multiplane_scene_config as scene


class SourceDecomposeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "images").mkdir()
        arr = np.zeros((120, 200, 3), dtype=np.uint8)
        arr[:] = (127, 197, 233)
        arr[55:, :] = (192, 161, 114)
        arr[20:96, 110:178] = (184, 73, 53)
        self.original = arr
        self.input = self.root / "images" / "reference.png"
        Image.fromarray(arr, "RGB").save(self.input)
        self.source = {"asset": "reference.png",
                       "sha256": hashlib.sha256(self.input.read_bytes()).hexdigest()}

    def payload(self):
        return {
            "packId": "pack-example-001",
            "source": self.source,
            "layers": [
                {"id": "sky", "z": 80, "mask": {"full": True}},
                {"id": "floor", "z": 22, "mask": {"polygons": [
                    [[0, 54], [199, 54], [199, 119], [0, 119]]
                ]}},
                {"id": "actor", "z": 13, "mask": {"polygons": [
                    [[110, 20], [177, 20], [177, 95], [110, 95]]
                ]}}
            ]
        }

    def test_pack_generates_three_cards_and_scene(self):
        p = self.payload()
        result = decompose.prepare(self.root, p)
        self.assertEqual(result["status"], "REFERENCE_ART_PACK_RENDERED_FOR_VISUAL_QA")
        self.assertEqual(len(result["layers"]), 3)
        self.assertEqual(result["sceneRevision"], "scene-example-001")
        self.assertTrue((self.root/"images"/"scene-packs"/"reference-derived"/"pack-example-001"/"actor.png").is_file())
        self.assertEqual(scene.verify(self.root, "scene-example-001")["status"],
                         "GENERIC_MULTIPLANE_REPLAY_VERIFIED")
        self.assertEqual(decompose.prepare(self.root, p)["outputSHA256"],
                         result["outputSHA256"])

    def test_rejects_nonexistent_or_changed_source_and_unsafe_masks(self):
        p = self.payload()
        p["source"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            decompose.prepare(self.root, p)
        p = self.payload()
        p["layers"][2]["mask"]["polygons"] = [[[110, 20], [999, 20], [177, 95]]]
        with self.assertRaises(ValueError):
            decompose.prepare(self.root, p)
        p = self.payload()
        p["layers"][2]["mask"] = {"script": "whoops"}
        with self.assertRaises(ValueError):
            decompose.prepare(self.root, p)


if __name__ == "__main__":
    unittest.main()
