"""Actual cutout silhouette registration and immutable world snapshot QA."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image

from app import forest_v2_reference_alignment as alignment


class ForestReferenceAlignmentTests(unittest.TestCase):
    def test_reference_sha_and_dimensions_are_pinned(self):
        self.assertEqual(alignment.REF_SIZE,(1672,941))
        self.assertEqual(len(alignment.REF_PIXEL_SHA),64)
        self.assertEqual(alignment.SCHEMA,"FOREST_REFERENCE_SILHOUETTE_CALIBRATION_V1")

    def test_missing_exact_reference_must_not_fake_approval(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            (base/"images").mkdir()
            with patch.object(alignment,"DOWNLOADS",base/"missing"):
                status,path=alignment.locate_reference(base)
            self.assertEqual(status["status"],"MISSING_EXACT_REFERENCE")
            self.assertIsNone(path)
            self.assertFalse(status["referenceLocated"])

    def test_foreground_silhouette_is_not_opaque_bounding_box(self):
        mask=np.zeros((36,36),dtype=bool)
        mask[9:27,10:25]=True
        mask[15:20,15:19]=False
        edge=alignment._boundary(mask)
        self.assertTrue(edge[9,15])
        self.assertTrue(edge[14,15])
        self.assertFalse(edge[11,12])
        self.assertFalse(edge[0,0])
        self.assertTrue(int(edge.sum()) < int(mask.sum()))

    def test_position_shift_has_measured_confidence_and_never_autowrites(self):
        a=np.zeros((120,130),dtype=bool)
        a[40:79,31]=True
        a[40:79,61]=True
        a[40,31:62]=True
        a[78,31:62]=True
        b=np.zeros_like(a)
        b[44:83,36]=True
        b[44:83,66]=True
        b[44,36:67]=True
        b[82,36:67]=True
        best=alignment._best_offset(a,b)
        self.assertEqual(best["suggestedShiftPx"],[5,4])
        self.assertGreater(best["candidateOutlineAgreement"],0.97)
        self.assertFalse(best["automaticallyApplied"])

    def test_object_crop_rejects_unregistered_instance(self):
        with tempfile.TemporaryDirectory() as d:
            from unittest.mock import patch
            fake={"objects":[{"id":"walking_boy","targetReferenceBoxPx":[10,10,20,30],
                              "actualProjectedSilhouetteBoxPx":[10,10,30,40]}]}
            # Never read arbitrary names or paths from a caller.
            with patch.object(alignment.json,"loads",return_value=fake):
                with patch.object(Path,"read_text",return_value="{}"):
                    with self.assertRaises(ValueError):
                        alignment.object_reference_review(Path(d),"../fake")

    def test_raw_reference_image_not_synthetic_substitute(self):
        wrong=Image.new("RGBA",alignment.REF_SIZE,(24,55,110,255))
        self.assertNotEqual(alignment.pixel_sha(wrong),alignment.REF_PIXEL_SHA)

    def test_immutable_scene_snapshot_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"snapshot.json"
            self.assertEqual(alignment._immutable(p,b'{"one":1}'),"CREATED")
            self.assertEqual(alignment._immutable(p,b'{"one":1}'),"REUSED_IDENTICAL")
            with self.assertRaises(FileExistsError):
                alignment._immutable(p,b'{"one":2}')
            self.assertEqual(p.read_bytes(),b'{"one":1}')


if __name__=="__main__":
    unittest.main()
