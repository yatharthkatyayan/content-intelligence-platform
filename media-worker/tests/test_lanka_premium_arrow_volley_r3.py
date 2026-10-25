"""R3 ensures extended deep arrow geometry remains visible through exit."""
import unittest
from app import lanka_premium_arrow_volley_r3 as r3
from app import lanka_premium_arrow_volley_r2 as r2


class ArrowR3ExitTests(unittest.TestCase):
    def test_new_version_distinct_from_immutable_r2(self):
        self.assertNotEqual(r3.OUTPUT_NAME,r2.OUTPUT_NAME)
        self.assertTrue(r3.OUTPUT_NAME.endswith("-r3.mp4"))
        self.assertEqual(r3.SECONDS,r2.SECONDS)
        self.assertEqual(r3.FPS,r2.FPS)
        self.assertEqual(r3.COUNT,r2.COUNT+28)

    def test_scene_has_all_r2_stages_and_deeper_exit(self):
        props=r3.build_instances()
        self.assertEqual(len(props),r3.COUNT)
        self.assertTrue(r3.validate_clearance(props))
        self.assertEqual(len(set(x["id"] for x in props)),r3.COUNT)
        self.assertTrue(all(x["opacity"]==1.0 and x["material"]=="OPAQUE_SOLID"
                            for x in props))
        self.assertTrue(all(x["sourceAsset"]==r3.SOURCE_ID for x in props))
        self.assertTrue(any(x["worldZ"]>r3.Z_END+2 for x in props))
        exitprops=[x for x in props if x["sublayer"]=="exit-arrow-depth-bridge"]
        self.assertEqual(len(exitprops),28)

    def test_real_2d_frustum_contains_end_of_video_arrows(self):
        props=r3.build_instances()
        for t in (6.7,8.85):
            z,cx,cy=r3.camera(t)
            num=0
            for o in props:
                depth=o["worldZ"]-z
                if depth<=.1:continue
                size=r3.FOCAL*o["worldLength"]/depth
                if size<12 or size>4200:continue
                x=r3.WIDTH/2+(o["worldX"]-cx)*r3.FOCAL/depth
                y=r3.HEIGHT/2-(o["worldY"]-cy)*r3.FOCAL/depth
                if not (x-size>r3.WIDTH+130 or x+size< -130 or
                        y-size>r3.HEIGHT+130 or y+size< -130):
                    num+=1
            self.assertGreaterEqual(num,5, f"r3 still empty around t={t}")


if __name__=="__main__":
    unittest.main()
