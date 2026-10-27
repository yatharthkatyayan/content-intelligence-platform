"""Only the five original-reference scenic cutouts are placed at the initial pose."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from PIL import Image
from app import forest_v2_scenery_frame_zero as scene


class SceneryFrameZeroTests(unittest.TestCase):
    def test_only_five_back_to_front_xy_layers(self):
        self.assertEqual([s[0] for s in scene.STAGES],
            ["sky","mountains","treeline","ground-underlay","meadow-path"])
        self.assertEqual([s[1] for s in scene.STAGES],[1000,38,17,14,13.99])

    def test_subject_regions_not_mislabeled_as_scenery(self):
        mask=scene._foreground_mask()
        self.assertEqual(mask.shape,(941,1672))
        self.assertEqual(mask[450,650],255) # character region
        self.assertEqual(mask[100,50],255) # near left foreground olive
        self.assertEqual(mask[130,1580],255) # right foreground pine
        self.assertEqual(mask[160,1050],0) # clear upper-center sky
        self.assertEqual(mask[870,900],0) # exposed meadow

    def test_reference_copy_only_where_visible_and_in_band(self):
        ref=Image.new("RGB",scene.REF_SIZE,(100,155,203))
        excluded=np.zeros((scene.REF_SIZE[1],scene.REF_SIZE[0]),dtype=np.uint8)
        excluded[400:500,200:300]=255
        patch,count=scene._reference_overlay(ref,350,535,excluded)
        self.assertEqual(patch.getpixel((1000,425)),(100,155,203,255))
        self.assertEqual(patch.getpixel((250,450))[3],0)
        self.assertEqual(patch.getpixel((900,100))[3],0)
        self.assertGreater(count,0)

    def test_native_semantic_planes_cover_once_without_rectangular_art_seams(self):
        masks=scene._semantic_layer_masks()
        self.assertEqual(len(masks),5)
        coverage=np.zeros((941,1672),dtype=np.uint8)
        for mask in masks:
            self.assertEqual(mask.shape,(941,1672))
            self.assertTrue(np.all((mask==0)|(mask==255)))
            coverage+=(mask>0).astype(np.uint8)
        self.assertTrue(np.all(coverage==1))
        # Every plate samples the SAME source pixels. Combining the five
        # planes must exactly reconstruct the source at pixel boundaries.
        small_source=np.zeros((941,1672,3),dtype=np.uint8)
        small_source[:,:,0]=np.arange(1672,dtype=np.uint16)[None,:]%256
        small_source[:,:,1]=np.arange(941,dtype=np.uint16)[:,None]%256
        painting=Image.new("RGBA",scene.REF_SIZE,(0,0,0,0))
        for mask in masks:
            painting.alpha_composite(Image.fromarray(
                np.dstack((small_source,mask)),"RGBA"))
        self.assertTrue(np.array_equal(
            np.asarray(painting.convert("RGB")),small_source))

    def test_unmasked_original_scenery_is_never_repainted(self):
        source=Image.new("RGB",scene.REF_SIZE,(70,155,190))
        backs=tuple(Image.new("RGBA",scene.REF_SIZE,(195,160,90,255))
                   for _ in range(5))
        exclusion=np.zeros((941,1672),dtype=np.uint8)
        exclusion[180:360,320:540]=255
        out=scene._source_registered_backplate(source,backs,exclusion)
        self.assertEqual(out.getpixel((100,100)),(70,155,190))
        self.assertEqual(out.getpixel((650,250)),(70,155,190))
        self.assertEqual(out.getpixel((420,260)),(195,160,90))
        # Smooth concealed-subject transition, no hard rectangular colour jump.
        blended=out.getpixel((327,260))
        self.assertTrue(70 < blended[0] < 195)

    def test_unavailable_original_fails_before_any_visual_approval(self):
        with TemporaryDirectory() as d:
            with self.assertRaises((ValueError,OSError,KeyError)):
                scene.render(Path(d))
            with self.assertRaises((ValueError,OSError,KeyError)):
                scene.verify(Path(d))

    def test_invalid_inspection_does_not_open_paths(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                scene.inspect(Path(d),"../../")
            with self.assertRaises(ValueError):
                scene.inspect(Path(d),"boy")


if __name__=="__main__":
    unittest.main()
