"""Regression: import exact GitHub true-vector SVGs to Windows-mounted image library."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from app import forest_svg_scene_pack as kit


class ForestSvgSceneKitTests(unittest.TestCase):
    def test_bundled_manifest_and_true_vector_geometry(self):
        files,meta,layout=kit._loaded_pack()
        self.assertEqual(len(kit.SVG_FILES),7)
        self.assertEqual(len(files),11)
        self.assertEqual(layout["worldPropCount"],10)
        self.assertTrue(layout["propsImmutable"])
        for r,b,hashpin in files:
            self.assertEqual(hashlib.sha256(b).hexdigest(),hashpin)
            if r.endswith(".svg"):
                self.assertLess(len(b),kit.MAX_SVG_BYTES)
                self.assertNotIn(b"<image",b.lower())
                self.assertNotIn(b"data:image",b.lower())
                self.assertEqual(ET.fromstring(b).tag, kit.SVG_NS+"svg")

    def test_install_idempotent_and_reject_replacement(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            receipt=kit.install(root)
            self.assertEqual(receipt["status"],"READY")
            self.assertEqual(receipt["svgCount"],7)
            self.assertEqual(receipt["worldPropCount"],10)
            self.assertEqual(sum(e["status"]=="INSTALLED" for e in receipt["files"]),11)
            catalog=root/"images/_library/scene-pack-pastoral-forest-approach-b-v1.json"
            self.assertTrue(catalog.exists())
            data=json.loads(catalog.read_text())
            self.assertEqual(len(data["assets"]),7)
            self.assertTrue(all(x["path"].endswith(".svg") for x in data["assets"]))
            self.assertEqual(kit.status(root)["status"],"READY")
            receipt2=kit.install(root)
            self.assertTrue(all(x["status"]=="REUSED_IDENTICAL" for x in receipt2["files"]))
            target=root/"images/scene-packs/pastoral-forest/approach-b-v1/svg/tree_pine_hero.svg"
            target.write_text("<svg/>")
            self.assertEqual(kit.status(root)["status"],"NOT_READY")
            with self.assertRaises(FileExistsError):
                kit.install(root)
            self.assertEqual(target.read_text(),"<svg/>")

    def test_windows_crlf_checkout_preserves_original_svg_hash(self):
        with tempfile.TemporaryDirectory() as d:
            b=kit.BUNDLED.joinpath("svg/character_white_hair_walking.svg")
            original=kit._canonical_text_bytes(b)
            simulated=Path(d)/"windows-checkout.svg"
            simulated.write_bytes(original.replace(b"\n", b"\r\n"))
            recovered=kit._canonical_text_bytes(simulated)
            self.assertEqual(recovered, original)
            import json
            manifest=json.loads(kit._canonical_text_bytes(
                kit.BUNDLED/"metadata/asset-manifest.json"))
            sha=next(x["svgSha256"] for x in manifest["assets"]
                     if x["svg"]=="svg/character_white_hair_walking.svg")
            self.assertEqual(hashlib.sha256(recovered).hexdigest(), sha)

    def test_svg_security_checks_reject_raster_and_scripts(self):
        for bad in (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 3"><image href="data:image/png;base64,a"/></svg>',
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 3"><script>1</script></svg>',
            b'<!DOCTYPE svg><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><path d="M0 0Z"/></svg>',
        ):
            with self.assertRaises(ValueError):
                kit._verify_svg(bad,"attack")


if __name__=="__main__":
    unittest.main()
