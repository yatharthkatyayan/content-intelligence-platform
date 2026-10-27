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
        source=Image.new("RGB",scene.REF_SIZE,(150,188,210))
        backs=tuple(Image.new("RGBA",scene.REF_SIZE,(195,160,90,255))
                   for _ in range(5))
        exclusion=np.zeros((941,1672),dtype=np.uint8)
        exclusion[660:830,320:540]=255
        out=scene._source_registered_backplate(source,backs,exclusion)
        self.assertEqual(out.getpixel((100,100)),(150,188,210))
        self.assertEqual(out.getpixel((650,250)),(150,188,210))
        self.assertEqual(out.getpixel((420,760)),(195,160,90))
        # Smooth concealed-subject transition, no hard rectangular colour jump.
        blended=out.getpixel((327,760))
        self.assertTrue(150 < blended[0] < 195)

    def test_occluded_upper_sky_removes_foreground_ink(self):
        original=Image.new("RGB",scene.REF_SIZE,(150,188,210))
        old_sky=Image.new("RGBA",scene.REF_SIZE,(150,188,210,255))
        # Reproduce old generated source art's unwanted dark line, then
        # verify no stray branch survives in the occluded sky of the V3 plate.
        arr=np.asarray(old_sky).copy()
        arr[80:160,210:235,:3]=(25,36,28)
        backing=Image.fromarray(arr,"RGBA")
        excluded=np.zeros((941,1672),dtype=np.uint8)
        excluded[0:320,120:400]=255
        transparent=Image.new("RGBA",scene.REF_SIZE,(0,0,0,0))
        out=scene._source_registered_backplate(
            original,(backing,transparent,transparent,transparent,transparent),excluded)
        self.assertEqual(out.getpixel((220,105)),(150,188,210))
        self.assertEqual(out.getpixel((800,105)),(150,188,210))

    def test_hidden_mountain_has_real_alpha_ridge_not_blurred_horizon(self):
        original=Image.new("RGB",scene.REF_SIZE,(150,188,210))
        sky=Image.new("RGBA",scene.REF_SIZE,(35,45,30,255))
        slope=np.zeros((941,1672,4),dtype=np.uint8)
        slope[420:,:,:3]=[65,120,105]
        slope[420:,:,3]=255
        mountain=Image.fromarray(slope,"RGBA")
        transparent=Image.new("RGBA",scene.REF_SIZE,(0,0,0,0))
        mask=np.zeros((941,1672),dtype=np.uint8)
        mask[40:680,400:900]=255
        image=scene._source_registered_backplate(
            original,(sky,mountain,transparent,transparent,transparent),mask)
        # Original-derived blue in concealed sky, mountain green where the
        # transparent mountain artwork begins. No dark fog/haze gradient.
        self.assertEqual(image.getpixel((600,340)),(150,188,210))
        # The hand-traced ridgeline at x600 is about native y500,
        # so the old opaque mountain fill at y420 must be eliminated.
        self.assertEqual(image.getpixel((600,450)),(150,188,210))
        self.assertEqual(image.getpixel((600,419)),(150,188,210))
        self.assertEqual(image.getpixel((600,650)),(65,120,105))
        self.assertEqual(image.getpixel((300,450)),(150,188,210))

    def test_hand_traced_scenic_contour_prevents_horizon_rectangles(self):
        original=Image.new("RGB",scene.REF_SIZE,(150,188,210))
        # Mimic the old erroneous full-width opaque green rectangle.
        opaque=Image.new("RGBA",scene.REF_SIZE,(70,88,95,255))
        mask=np.zeros((941,1672),dtype=np.uint8)
        mask[0:760,0:1672]=255
        out=scene._source_registered_backplate(
            original,(opaque,opaque,opaque,opaque,opaque),mask)
        # Upper sky stays clean in the entire masked picture, even though
        # the generated scenic cutouts themselves had opaque backings.
        self.assertEqual(out.getpixel((600,250)),(150,188,210))
        self.assertEqual(out.getpixel((1100,200)),(150,188,210))
        # The hand-traced crest rises over the central mountain: y~315
        # there; the scene below it remains filled with existing art.
        self.assertEqual(out.getpixel((1100,540)),(70,88,95))
        # Native x300 and x1100 have very different skyline heights;
        # a new hard horizontal strip is therefore impossible.
        self.assertEqual(out.getpixel((300,300)),(150,188,210))
        self.assertEqual(out.getpixel((300,650)),(70,88,95))

    def test_upper_sky_sampler_does_not_use_teal_mountain_as_sky(self):
        pixels=np.empty((941,1672,3),dtype=np.uint8)
        pixels[:]=[150,188,210]  # exact-style upper sky
        # Original lower mountain is also blue, so an unconstrained sky
        # classifier falsely reuses these dark mountain rows as sky.
        pixels[320:]=[120,160,180]
        reference=Image.fromarray(pixels,"RGB")
        clean=Image.new("RGBA",scene.REF_SIZE,(0,0,0,0))
        mask=np.zeros((941,1672),dtype=np.uint8)
        mask[40:650,390:910]=255
        out=scene._source_registered_backplate(
            reference,(clean,clean,clean,clean,clean),mask)
        # Deep inside a masked upper-sky hole, the blue sky must retain
        # its genuine upper-source colour even when adjacent mountain hues
        # would otherwise contaminate an unconstrained row sample.
        self.assertEqual(out.getpixel((600,450)),(150,188,210))
        # All source pixels outside foreground exclusion stay exact.
        self.assertEqual(out.getpixel((1000,450)),(120,160,180))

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
