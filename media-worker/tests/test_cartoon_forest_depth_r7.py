"""Owner acceptance gates for r7 stationary reference-composed forest Layer 1."""
import hashlib
import unittest

from app import cartoon_forest_depth_r7 as r7
from app import cartoon_forest_multilevel as sources


class ForestR7ReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images=sources.load_assets(sources.BUNDLED)
        cls.flight=r7.prepare_world(cls.images)

    def test_no_invented_prop_classes_and_boy_in_reference_location(self):
        self.assertEqual(sources.sha(sources.BUNDLED),sources.ATLAS_SHA)
        props=r7.props()
        self.assertEqual(len({o.id for o in props}),len(props))
        self.assertTrue(all(o.asset in sources.RECTS for o in props))
        self.assertTrue(all(o.z in r7.DEPTHS for o in props))
        boy=next(o for o in props if o.asset=="walk_boy")
        self.assertTrue(480<boy.screen_x<530)
        self.assertTrue(395<boy.screen_height<450)
        self.assertIn("hills",{o.asset for o in props})
        self.assertEqual(r7.background().getpixel((50,50)),
                         r7.background().getpixel((100,650)))

    def test_actual_legs_and_second_pass_are_alpha_clear(self):
        report=r7.validate(self.flight)
        self.assertTrue(report["legAperturePassValidated"])
        self.assertEqual(len(self.flight.close_clearances),3)
        leg=self.flight.close_clearances[0]
        assert leg["name"]=="walk_boy_actual_between_legs"
        evidence=leg["evidence"]
        self.assertLess(evidence["leftLegRun"][1],evidence["rightLegRun"][0])
        self.assertGreater(evidence["nativeGapWidth"],5)
        self.assertLessEqual(leg["maxAlpha"],90)
        self.assertLessEqual(self.flight.close_clearances[1]["maxAlpha"],90)
        self.assertLessEqual(self.flight.close_clearances[2]["maxAlpha"],90)
        self.assertLess(self.flight.summit_source_xy[1],-270)

    def test_one_camera_and_immutable_planes(self):
        p=self.flight
        before=[hashlib.sha256(x.rgba.tobytes()).hexdigest() for x in p.planes]
        self.assertEqual(before,r7.validate(p)["planeSHA256"])
        times=[r7.SECONDS*j/600 for j in range(601)]
        poses=[r7.camera(t,p) for t in times]
        self.assertTrue(all(a.z<b.z for a,b in zip(poses,poses[1:])))
        self.assertLess(poses[0].z,r7.BOY_Z)
        self.assertGreater(poses[-1].z,r7.MOUNTAIN_Z)
        self.assertGreater(poses[1].z,poses[0].z)
        for t in (0,2.2,4.1,5.8,8.4,10.9):
            image=r7.frame_at(t,p,r7.background())
            self.assertEqual(image.size,(r7.W,r7.H))
        self.assertEqual(before,[hashlib.sha256(x.rgba.tobytes()).hexdigest()
                                 for x in p.planes])

    def test_actual_camera_pose_at_each_gate(self):
        for z,target in ((r7.BOY_Z,self.flight.leg_source_xy),
                         (r7.TIGHT_Z,self.flight.second_source_xy),
                         (r7.MOUNTAIN_Z,self.flight.summit_source_xy)):
            # Inverse of global Z easing yields real temporal crossing.
            u=1-(1-z/r7.Z_END)**(1/1.6)
            c=r7.camera(u*r7.SECONDS,self.flight)
            self.assertAlmostEqual(c.z,z,places=5)
            self.assertAlmostEqual(c.x,target[0],places=4)
            self.assertAlmostEqual(c.y,target[1],places=4)


if __name__=="__main__":
    unittest.main()
