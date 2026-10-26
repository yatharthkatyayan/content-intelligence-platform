"""Forest PNG catalog source-hash ingestion must be safe and deterministic."""
import json
import os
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
            with patch.dict(os.environ, {"MEDIA_ROOT":d}):
                with patch.object(kit,"DOWNLOADS",Path(d)/"downloads"):
                    data=kit.scan_downloads()
                    self.assertEqual(data["status"],"INCOMPLETE")
                    self.assertEqual(data["matchedCount"],0)
                    with self.assertRaises(ValueError):
                        kit.install(Path(d))
                    self.assertFalse((Path(d)/"images").exists())

    def test_source_searches_existing_mounted_generated_images_first(self):
        with tempfile.TemporaryDirectory() as d:
            generated=Path(d)/"images"
            generated.mkdir()
            image=Image.new("RGBA",(11,9),(15,22,150,255))
            src=generated/"ChatGPT Image renamed.png"
            image.save(src,compress_level=3)
            expected={
                "name":"source_test.png","bytes":src.stat().st_size,
                "sha256":kit.digest_file(src),
                "width":11,"height":9,"mode":"RGBA",
                "pixelSha256":kit.pixel_sha(src,"RGBA",(11,9))
            }
            with patch.dict(os.environ,{"MEDIA_ROOT":d}):
                with patch.object(kit,"DOWNLOADS",Path(d)/"not-downloads"):
                    with patch.object(kit,"manifest_items",return_value=[expected]):
                        result=kit.scan_downloads()
                        self.assertEqual(result["status"],"READY")
                        self.assertTrue(result["generatedImagesMountPresent"])
                        self.assertEqual(result["matchedCount"],1)
                        self.assertEqual(result["matchedAssets"][0]["sourceLocation"],"generated/images")
                        self.assertEqual(result["matchedAssets"][0]["detectedBy"],"EXACT_BYTES")

    def test_lossless_png_reencoding_uses_pixel_identity(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/"a.png"
            b=Path(d)/"b.png"
            image=Image.new("RGBA",(8,7),(14,40,90,200))
            image.save(a,compress_level=1)
            image.save(b,compress_level=9)
            self.assertNotEqual(kit.digest_file(a),kit.digest_file(b))
            self.assertEqual(kit.pixel_sha(a,"RGBA",(8,7)),
                             kit.pixel_sha(b,"RGBA",(8,7)))

    def test_collision_never_overwrites_existing_png(self):
        with tempfile.TemporaryDirectory() as d:
            original=Path(d)/"original.png"
            Image.new("RGBA",(10,10),(1,2,3,4)).save(original)
            out=Path(d)/"target.png"
            out.write_bytes(b"ORIGINAL_FILE_PRESERVED")
            item={"name":"original.png","sha256":kit.digest_file(original),
                  "pixelSha256":kit.pixel_sha(original,"RGBA",(10,10)),
                  "bytes":original.stat().st_size,"width":10,"height":10,"mode":"RGBA"}
            with self.assertRaises(FileExistsError):
                kit._write_immutable(out,original,item['sha256'])
            self.assertEqual(out.read_bytes(),b"ORIGINAL_FILE_PRESERVED")
            self.assertEqual(kit._verify_source(original,item),item["sha256"])

if __name__=="__main__":unittest.main()
