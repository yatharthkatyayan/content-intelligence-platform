"""Original tree visual-cutout extraction is pinned to real source and guarded."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from PIL import Image
from app import forest_v2_reference_hero_tree as tree
from app import forest_v2_frame_zero_lock as lock


class OriginalTreeReferenceTests(unittest.TestCase):
    def test_source_crop_is_fixed_and_foreground(self):
        self.assertEqual(tree.ROI,(0,0,680,740))
        self.assertEqual(lock.STEPS[10],("olive_left_front","olive_left_frame"))

    def test_will_not_fabricate_tree_without_owner_reference(self):
        with TemporaryDirectory() as d:
            with self.assertRaises((ValueError,OSError)):
                tree.build(Path(d))
            with self.assertRaises((ValueError,OSError,KeyError)):
                tree.inspect(Path(d))

    def test_refuses_untrusted_full_reference_image(self):
        with self.assertRaises(ValueError):
            tree.extract_visible(Image.new("RGBA",tree.REF_SIZE,(90,70,100,255)))


if __name__=="__main__":
    unittest.main()
