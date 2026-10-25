"""Actual owner PNG and independent XY/Z-instance scene contract tests."""
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from app import lanka_premium_arrow_volley as v


class PremiumArrowVolleyTests(unittest.TestCase):
    def test_exact_binary_and_alpha(self):
        source=v.bundled_source()
        self.assertTrue(source.is_file())
        self.assertEqual(v.digest(source),v.SOURCE_SHA)
        with Image.open(source) as img:
            self.assertEqual(img.mode,"RGBA")
            self.assertEqual(img.size,(2172,724))
            self.assertEqual(img.getchannel("A").getextrema(),(0,255))

    def test_one_source_many_unique_world_instances(self):
        items=v.build_instances()
        self.assertEqual(len(items),100)
        self.assertEqual(len({x["id"] for x in items}),100)
        self.assertEqual(len({x["sourceAsset"] for x in items}),1)
        self.assertEqual(len({x["depthBand"] for x in items}),6)
        self.assertGreater(len({(x["worldX"],x["worldY"],x["worldZ"]) for x in items}),95)
        self.assertGreater(len({x["rotationDegrees"] for x in items}),60)
        self.assertGreater(len({x["worldLength"] for x in items}),70)
        self.assertNotEqual(v.camera(0),v.camera(4.5))
        self.assertGreater(v.camera(8.99)[0],v.camera(0)[0])
        self.assertTrue(all(0<x["worldZ"] for x in items))

    def test_non_destructive_asset_registration(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            first,meta=v.register_arrow(root)
            self.assertEqual(v.digest(first),v.SOURCE_SHA)
            self.assertEqual(meta["id"],v.build_instances()[0]["sourceAsset"])
            second,_=v.register_arrow(root)
            self.assertEqual(first,second)
            catalog=root/"images/_library/lanka-foreground-arrow-instances-v1.json"
            self.assertTrue(catalog.is_file())
            self.assertEqual(first.stat().st_size,v.bundled_source().stat().st_size)

    def test_actual_composite_contains_instanced_pixels(self):
        root=v.bundled_source()
        asset=v.prepared_source(root)
        bg=v.backdrop()
        frame=bg.copy()
        t=0.2
        z,x,y=v.camera(t)
        count=sum(bool(v.composite(frame,asset,e,t,z,x,y))
                  for e in reversed(v.build_instances()))
        self.assertGreater(count,20)
        self.assertNotEqual(frame.tobytes(),bg.tobytes())


if __name__=="__main__":
    unittest.main()
