"""Forest PNG catalog source-hash ingestion must be safe and deterministic."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from app import forest_png_scene_assets as kit

class ForestPngSourcesTests(unittest.TestCase):
    def test_manifest_contains_nine_exact_source_assets(self):
        a=kit.manifest_items()
        self.assertEqual(len(a),9)
        self.assertEqual({x["name"] for x in a if x["role"] in ("sky-environment","ground-source")},
                         {"sky_sun_clouds.png","ground_meadow.png"})
        self.assertTrue(all(len(x["sha256"])==64 for x in a))
        self.assertTrue(all(x["bytes"]>150000 for x in a))

    def test_discover_missing_sources_fails_without_writing_anything(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(kit,"DOWNLOADS",Path(d)/"downloads"):
                data=kit.scan_downloads()
                self.assertEqual(data["status"],"INCOMPLETE")
                self.assertEqual(data["matchedCount"],0)
                with self.assertRaises(ValueError):
                    kit.install(Path(d))
                self.assertFalse((Path(d)/"images").exists())

    def test_collision_never_overwrites_existing_png(self):
        with tempfile.TemporaryDirectory() as d:
            original=Path(d)/"original.png"
            Image.new("RGBA",(10,10),(1,2,3,4)).save(original)
            out=Path(d)/"target.png"
            out.write_bytes(b"ORIGINAL_FILE_PRESERVED")
            item={"name":"original.png","sha256":kit.digest_file(original),
                  "bytes":original.stat().st_size,"width":10,"height":10,"mode":"RGBA"}
            with self.assertRaises(FileExistsError):
                kit._write_immutable(out,original,item)
            self.assertEqual(out.read_bytes(),b"ORIGINAL_FILE_PRESERVED")
            kit._verify_source(original,item)

if __name__=="__main__":unittest.main()
