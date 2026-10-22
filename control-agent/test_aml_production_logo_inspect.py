"""Regression tests for original Neon Brush PNG host preflight.

Run from control-agent: python -m unittest test_aml_production_logo_inspect
"""
import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

import app


def make_png(width: int, height: int) -> bytes:
    """Construct a well-formed tiny grayscale PNG from standard-library parts."""
    signature = b"\x89PNG\r\n\x1a\n"

    def chunk(kind: bytes, payload: bytes) -> bytes:
        body = kind + payload
        return struct.pack(">I", len(payload)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    rows = b"".join(b"\x00" + bytes([90]) * width for _ in range(height))
    return signature + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


class AnimeMomentLabLogoInspectTests(unittest.TestCase):
    def test_real_png_magic_reaches_sha_check_instead_of_false_signature_error(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            logo = root / "images" / "branding" / "anime_moment_lab_neon_brush_original.png"
            logo.parent.mkdir(parents=True)
            logo.write_bytes(make_png(1, 1))
            with patch.object(app, "Path", side_effect=lambda value: root):
                result = app.inspect_aml_production_source({})
            self.assertEqual(result["status"], "WRONG_OR_DEGRADED_LOGO_REJECTED")
            self.assertFalse(result["canRenderOwnerSelectedLogo"])
            self.assertEqual(result["dimensions"], [1, 1])

    def test_invalid_png_magic_is_rejected_before_sha_check(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            logo = root / "images" / "branding" / "anime_moment_lab_neon_brush_original.png"
            logo.parent.mkdir(parents=True)
            logo.write_text("This is not PNG data", encoding="utf-8")
            with patch.object(app, "Path", side_effect=lambda value: root):
                with self.assertRaisesRegex(ValueError, "does not contain PNG"):
                    app.inspect_aml_production_source({})


if __name__ == "__main__":
    unittest.main()
