"""Tests for the ONLY future-facing generic multiplane cutout scene runner."""
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from app import multiplane_scene_config as scene


class GenericSceneTest(unittest.TestCase):
    def setUp(self):
        self.ctx = tempfile.TemporaryDirectory()
        self.addCleanup(self.ctx.cleanup)
        self.root = Path(self.ctx.name)
        (self.root / "images").mkdir()
        self._write_png("blue.png", (20, 25, 100, 255))
        self._write_png("props/tree.png", (10, 220, 30, 170), size=(80, 100))
        self.svg = (b'<svg xmlns="http://www.w3.org/2000/svg" '
                    b'viewBox="0 0 100 100" width="100" height="100">'
                    b'<circle cx="50" cy="50" r="40" fill="red"/></svg>')
        (self.root/"images"/"round.svg").write_bytes(self.svg)

    def _write_png(self, name, color, size=(200, 100)):
        p=self.root/"images"/name
        p.parent.mkdir(parents=True,exist_ok=True)
        Image.new("RGBA",size,color).save(p)

    def _asset(self, name):
        p=self.root/"images"/name
        return {"asset":name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}

    def _scene(self, name="scene-test-one"):
        return {
            "revision":name, "canvas":[200,100], "background":self._asset("blue.png"),
            "layers":[{
                "id":"tree", **self._asset("props/tree.png"), "z":4.0,
                "pose":{"screenX":80,"screenY":0,"scaleX":0.5,"scaleY":0.7}
            }],
        }

    def test_png_complete_cutout_screen_projection_and_replay(self):
        payload=self._scene()
        first=scene.render(self.root,payload)
        self.assertEqual(first["status"],"GENERIC_MULTIPLANE_READY_FOR_ART_REVIEW")
        self.assertEqual(first["layers"],1)
        self.assertEqual(first["worldLayers"][0]["z"],4.0)
        self.assertEqual(first["worldLayers"][0]["sourcePixels"],[80,100])
        self.assertTrue(scene.inspect(self.root,"scene-test-one")["sampleBase64"])
        self.assertEqual(scene.verify(self.root,"scene-test-one")["outputSHA256"], first["outputSHA256"])
        self.assertEqual(scene.render(self.root,payload)["outputSHA256"],first["outputSHA256"])
        with Image.open(self.root/scene.SCENES/"scene-test-one"/"opening.png") as im:
            self.assertEqual(im.size,(200,100))
            self.assertNotEqual(im.getpixel((85,20)),im.getpixel((10,10)))

    def test_world_xyz_positioning_and_draw_order(self):
        payload=self._scene("scene-world-test")
        payload["layers"][0]["pose"]={"x":0,"y":0,"width":1.5,"height":0.8}
        payload["layers"].append({
            "id":"grass",**self._asset("props/tree.png"),"z":3,
            "pose":{"screenX":10,"screenY":20,"scaleX":.2,"scaleY":.2}
        })
        result=scene.render(self.root,payload)
        self.assertEqual([x["id"] for x in result["worldLayers"]],["tree","grass"])
        self.assertEqual(result["worldLayers"][0]["worldWidthHeight"],[1.5,.8])

    def test_svg_vector_cutout_and_png_combined(self):
        payload=self._scene("scene-svg-and-png")
        payload["layers"].append({
            "id":"sun", **self._asset("round.svg"), "rasterSize":[100,100], "z":5,
            "pose":{"screenX":10,"screenY":0,"scaleX":0.3,"scaleY":0.3},
        })
        result=scene.render(self.root,payload)
        self.assertEqual([x["id"] for x in result["worldLayers"]],["sun","tree"])
        self.assertEqual(result["worldLayers"][0]["kind"],"SVG")
        self.assertEqual(scene.verify(self.root,"scene-svg-and-png")["status"],"GENERIC_MULTIPLANE_REPLAY_VERIFIED")

    def test_svg_rejects_external_and_script_resources(self):
        for bad in (
            b'<svg xmlns="http://www.w3.org/2000/svg"><script>bad()</script></svg>',
            b'<svg xmlns="http://www.w3.org/2000/svg"><image href="file:///etc/passwd"/></svg>',
            b'<!DOCTYPE svg><svg xmlns="http://www.w3.org/2000/svg"/>',
            b'<svg xmlns="http://www.w3.org/2000/svg"><rect style="fill:url(http://site)"/></svg>',
        ):
            with self.assertRaises(ValueError):
                scene._svg_safe(bad)

    def test_rejects_arbitrary_paths_invalid_sha_and_missing_sources(self):
        payload=self._scene()
        for bad in ("../evil.png","C:/evil.png","/tmp/evil.png","props/../../bad.png","http://site/x.svg"):
            payload["layers"][0]["asset"]=bad
            with self.assertRaises(ValueError):
                scene.render(self.root,payload)
        payload=self._scene()
        payload["layers"][0]["sha256"]="0"*64
        with self.assertRaises(ValueError):
            scene.render(self.root,payload)
        payload=self._scene()
        payload["layers"][0]["id"]="BOY!"
        with self.assertRaises(ValueError):
            scene.render(self.root,payload)

    def test_hard_limits_and_duplicate_layer_ids(self):
        p=self._scene()
        p["layers"].append(dict(p["layers"][0]))
        with self.assertRaises(ValueError):
            scene.render(self.root,p)
        p=self._scene()
        p["layers"][0]["pose"]["scaleX"]=float("nan")
        with self.assertRaises(ValueError):
            scene.render(self.root,p)
        with self.assertRaises(ValueError):
            scene.inspect(self.root,"../unsafe")

    def test_source_mutation_replay_fails(self):
        p=self._scene()
        scene.render(self.root,p)
        self._write_png("props/tree.png",(9,9,9,255),size=(80,100))
        with self.assertRaises(ValueError):
            scene.verify(self.root,"scene-test-one")


if __name__ == "__main__":
    unittest.main()
