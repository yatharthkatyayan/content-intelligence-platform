"""Source fidelity, safe reusable props and true illustrated multilevel scenes."""
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from app import cartoon_forest_multilevel as m


class CartoonForestMultilevelTests(unittest.TestCase):
    def test_exact_original_art_atlas_and_true_alpha(self):
        sprites=m.load_assets(m.BUNDLED)
        self.assertEqual(len(sprites),8)
        self.assertEqual(set(sprites),set(m.RECTS))
        self.assertEqual(m.sha(m.BUNDLED),m.ATLAS_SHA)
        for image in sprites.values():
            self.assertEqual(image.mode,'RGBA')
            self.assertEqual(image.getchannel('A').getextrema(),(0,255))
            corners=(image.getpixel((0,0))[3],image.getpixel((image.width-1,0))[3])
            self.assertEqual(corners,(0,0))

    def test_independent_sub_layers_and_continuous_camera(self):
        objs=m.stage()
        self.assertGreaterEqual(len(objs),20)
        self.assertEqual(len({i.id for i in objs}),len(objs))
        self.assertGreaterEqual(len({i.group for i in objs}),6)
        self.assertGreater(max(x.z for x in objs)-min(x.z for x in objs),15)
        self.assertEqual(len([x for x in objs if x.id=='character']),1)
        xs=[m.camera(i*m.SECONDS/200)[0] for i in range(201)]
        zs=[m.camera(i*m.SECONDS/200)[2] for i in range(201)]
        self.assertTrue(all(a<=b for a,b in zip(xs,xs[1:])))
        self.assertTrue(all(a<b for a,b in zip(zs,zs[1:])))
        self.assertGreater(xs[-1]-xs[0],150)

    def test_opacity_and_actual_rendered_composition(self):
        images=m.load_assets(m.BUNDLED)
        objs=m.stage()
        before=m.backdrop(3.0)
        after,ids=m.draw_frame(3.0,images,objs)
        self.assertEqual(before.size,(1280,720))
        self.assertEqual(after.size,(1280,720))
        self.assertIn('character',ids)
        self.assertNotEqual(before.tobytes(),after.tobytes())
        far,_=m.draw_frame(9.0,images,objs)
        self.assertNotEqual(after.tobytes(),far.tobytes())

    def test_catalog_protects_byte_identity(self):
        images=m.load_assets(m.BUNDLED)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            first=m.register_assets(root,images)
            second=m.register_assets(root,images)
            self.assertEqual(first,second)
            self.assertEqual(len(first['assets']),8)
            self.assertTrue((root/'images/_library/cartoon-forest-walk-v1.json').exists())
            bad=root/first['assets'][0]['path']
            Image.new('RGBA',images['pine_tree'].size,(255,0,0,255)).save(bad)
            with self.assertRaises(FileExistsError):
                m.register_assets(root,images)


if __name__=='__main__':
    unittest.main()
