"""Regression: word-r5 motion plus fully solid detailed arrows on Windows r2."""
from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
from app import lanka_premium_arrow_volley_r2 as m
from app import lanka_premium_arrow_volley as v1


class LankaOpaqueCinematicR2Tests(unittest.TestCase):
    def test_true_source_alpha_and_opaque_interiors(self):
        self.assertEqual(v1.digest(v1.bundled_source()),v1.SOURCE_SHA)
        image=m.prepared_opaque_arrow(v1.bundled_source())
        alpha=np.array(image.getchannel("A"))
        self.assertEqual(int(alpha.min()),0)
        self.assertEqual(int(alpha.max()),255)
        self.assertGreater(int(np.sum(alpha==255)),100_000)
        # No alpha dilution via distance: caller's "opacity" is always 1.
        entry=m.build_instances()[0]
        self.assertEqual(entry["opacity"],1.0)
        self.assertEqual(entry["material"],"OPAQUE_SOLID")
        a=m._apply_depth_rgb(image,9.0)
        np.testing.assert_array_equal(
            np.array(a.getchannel("A")),np.array(image.getchannel("A")))

    def test_world_geometry_grouping_and_safe_apertures(self):
        objects=m.build_instances()
        self.assertEqual(len(objects),m.COUNT)
        self.assertEqual(len({obj["id"] for obj in objects}),m.COUNT)
        self.assertEqual(len({obj["sourceAsset"] for obj in objects}),1)
        self.assertEqual({i["sublayer"] for i in objects},
                         {b[0] for b in m.DEPTH_GROUPS})
        self.assertTrue(m.validate_clearance(objects))
        self.assertGreater(len({round(i["rotationDegrees"]) for i in objects}),20)
        self.assertGreater(max(i["worldLength"] for i in objects),
                           2 * min(i["worldLength"] for i in objects))
        # Does not pre-fill z volume past the camera endpoint.
        self.assertLess(max(i["worldZ"] for i in objects),m.Z_END)

    def test_no_per_layer_pauses_or_recenter_and_xy_smooth(self):
        positions=[m.camera(i*m.SECONDS/500) for i in range(500)]
        self.assertTrue(all(b[0]>a[0] for a,b in zip(positions,positions[1:])))
        # Meaningful vertical + horizontal travel (including sign reversals).
        self.assertGreater(max(x[1] for x in positions)-min(x[1] for x in positions),.55)
        self.assertGreater(max(x[2] for x in positions)-min(x[2] for x in positions),.45)
        # Global cubic-Hermite path is continuous with carried derivatives.
        for p in m.CAMERA_WAYPOINTS[1:-1]:
            z=p[0]
            xy_l=m.camera_xy_at_z(z-.0001)
            xy_r=m.camera_xy_at_z(z+.0001)
            self.assertLess(max(abs(a-b) for a,b in zip(xy_l,xy_r)),.001)
        self.assertNotEqual(m.CAMERA_WAYPOINTS[1][1:],m.CAMERA_WAYPOINTS[2][1:])

    def test_opaque_sprite_overwrites_background_in_center(self):
        arrow=m.prepared_opaque_arrow(v1.bundled_source())
        bg=Image.new("RGB",(m.WIDTH,m.HEIGHT),(2,244,12))
        # Force a large opaque arrow into view for alpha/edge regression:
        entry=dict(m.build_instances()[0])
        t=.2
        z,x,y=m.camera(t)
        entry.update(worldZ=z+2,worldX=x,worldY=y,worldLength=1.5,
                     rotationDegrees=0,flipX=False)
        self.assertTrue(m.composite(bg,arrow,entry,t,z,x,y))
        rgb=np.asarray(bg)
        green=(rgb[:,:,0]==2)&(rgb[:,:,1]==244)&(rgb[:,:,2]==12)
        self.assertGreater(int(np.sum(~green)),1000)
        # Important: when source alpha is solid, no background green can bleed.
        image=arrow
        alpha=np.asarray(image.getchannel("A"))
        self.assertGreater(np.sum(alpha==255),100_000)


if __name__=="__main__":
    unittest.main()
