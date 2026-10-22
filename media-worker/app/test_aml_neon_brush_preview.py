"""Isolated AML branding preview validation: no anime input and no YouTube."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from app import aml_neon_brush_preview as aml


class AMLNeonBrushPreviewTests(unittest.TestCase):
    def test_approved_asset_is_bundled_and_checksum_pinned(self):
        self.assertTrue(aml.ASSET.is_file())
        self.assertEqual(aml.sha256(aml.ASSET), aml.LOGO_SHA256)
        with Image.open(aml.ASSET) as image:
            self.assertEqual(image.size, (280, 93))
            self.assertIn(image.mode, ("P", "RGBA"))
        self.assertEqual(len(aml.OUTPUTS), 4)
        self.assertEqual((aml.SHOW_AT, aml.HIDE_AT), (5.0, 9.0))
        self.assertEqual(aml.SECONDS, 10)

    def test_four_overlays_have_visible_middle_and_clear_start_end(self):
        root = Path(tempfile.mkdtemp(prefix="test-aml-preview-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        with Image.open(aml.ASSET) as original:
            logo = original.convert("RGBA").resize(
                (aml.LOGO_SIZE, round(aml.LOGO_SIZE / 3)), Image.Resampling.LANCZOS
            )
        for index in range(4):
            folder = root / str(index)
            aml.render_overlay_frames(folder, logo.copy(), index)
            frame_files = sorted(folder.glob("*.png"))
            self.assertEqual(len(frame_files), 96)
            with Image.open(frame_files[0]) as intro, Image.open(frame_files[12]) as middle, Image.open(frame_files[83]) as late:
                self.assertEqual(intro.getchannel("A").getbbox(), None)
                self.assertIsNotNone(middle.getchannel("A").getbbox())
                self.assertIsNotNone(late.getchannel("A").getbbox())

    def test_refuse_any_unmanifested_existing_preview_without_writing(self):
        root = Path(tempfile.mkdtemp(prefix="test-aml-existing-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        target = root / "videos" / aml.OUTPUT_SUBDIR
        target.mkdir(parents=True)
        marker = target / aml.OUTPUTS[0][0]
        marker.write_bytes(b"original")
        with self.assertRaisesRegex(ValueError, "refusing overwrite"):
            aml.render_aml_neon_brush_previews(root)
        self.assertEqual(marker.read_bytes(), b"original")

    def test_valid_manifest_is_reused_without_launching_ffmpeg(self):
        root = Path(tempfile.mkdtemp(prefix="test-aml-reuse-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        target = root / "videos" / aml.OUTPUT_SUBDIR
        target.mkdir(parents=True)
        rows = []
        for filename, effect in aml.OUTPUTS:
            file = target / filename
            file.write_bytes(effect.encode())
            rows.append({"fileName": filename, "effect": effect, "sha256": aml.sha256(file)})
        (target / aml.MANIFEST_NAME).write_text(json.dumps({
            "formatType": "AML_NEON_BRUSH_PREVIEW_V1",
            "assetSha256": aml.LOGO_SHA256,
            "files": rows,
            "status": "COMPLETED",
        }))
        with patch.object(aml.subprocess, "run") as run:
            answer = aml.render_aml_neon_brush_previews(root)
            run.assert_not_called()
        self.assertTrue(answer["reusedExisting"])


if __name__ == "__main__":
    unittest.main()
