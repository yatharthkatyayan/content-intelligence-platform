"""V2 art/backing regression tests: original silhouette unchanged, bottom no holes."""
import unittest
import numpy as np
from PIL import Image
from app.forest_v2_scene_builder import scenic_underpaint
from app import forest_v2_scene_preview as preview


class V2ForestScenicTests(unittest.TestCase):
    def test_scenic_underpaint_preserves_original_and_completes_base(self):
        original = Image.new("RGBA", (1672,941), (0,0,0,0))
        a=np.asarray(original).copy()
        a[250:570,:,:3]=[75,113,154]
        a[250:570,:,3]=255
        generated=Image.new("RGBA",(1672,941),(112,144,92,252))
        built=scenic_underpaint(Image.fromarray(a,"RGBA"),generated)
        pixels=np.asarray(built)
        self.assertTrue(np.all(pixels[:250,:,3]==0))
        self.assertTrue(np.all(pixels[260:550,:,:]==a[260:550,:,:]))
        self.assertTrue(np.all(pixels[-1,:,3]==255))
        self.assertGreater(np.mean(pixels[-1,:,:3]),0)

    def test_preview_has_diagnostic_camera_poses_and_labels(self):
        self.assertEqual(len(preview.TIMES),4)
        self.assertEqual(len(preview.LABELS),4)
        self.assertEqual(preview.LABELS[0],"opening")
        self.assertGreater(preview.TIMES[-1],5.0)


if __name__=="__main__":
    unittest.main()
