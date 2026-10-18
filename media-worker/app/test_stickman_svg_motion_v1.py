"""Minimal fixed-geometry safety tests for true local SVG video handoff."""
import json
import unittest
from unittest.mock import patch
from fastapi import HTTPException
from . import stickman_svg_motion_v1 as sv

class MockResponse:
    def __init__(self,result):self.result=json.dumps(result).encode('utf8')
    def __enter__(self):return self
    def __exit__(self,*_):return False
    def read(self,n):return self.result[:n]

def valid():
    return {**sv.FILES,"frameCount":96,"fps":24,"width":1080,"height":1920,
            "durationSeconds":4,"renderer":"RESVG_TRUE_VECTOR_GEOMETRY",
            "onScreenText":False,"productionReady":False,
            "svgSha256":"a"*64,"pngSha256":"b"*64}

class SvgMotionSafety(unittest.TestCase):
    def test_renderer_uses_only_fixed_internal_post(self):
        with patch.object(sv,"urlopen",return_value=MockResponse(valid())) as open_:
            self.assertEqual(sv._api("render")["frameCount"],96)
        req=open_.call_args.args[0]
        self.assertEqual(req.get_method(),"POST")
        self.assertEqual(req.data,b'{}')
        self.assertTrue(req.full_url.endswith('/api/v1/stickman/svg-motion-v1/render-frames'))
    def test_rejects_rogue_path_and_wrong_render_kind(self):
        for change in ({"frameDirectory":"generated/private-files"},
                       {"renderer":"RASTER_PIL"},{"onScreenText":True},
                       {"svgSha256":"short"},{"productionReady":True}):
            with patch.object(sv,"urlopen",return_value=MockResponse({**valid(),**change})):
                with self.assertRaises(HTTPException):sv._api("render")
    def test_no_dynamic_endpoints_allowed(self):
        with self.assertRaises(ValueError):sv._api("delete")
    def test_preview_is_bounded_and_still_not_approved(self):
        v={**valid(),"previewMimeType":"image/png","previewWidth":270,
           "previewHeight":480,"previewBase64":"AAAA"}
        with patch.object(sv,"urlopen",return_value=MockResponse(v)):
            self.assertFalse(sv.inspect_preview()["productionReady"])
        v["previewBase64"]="A"*135001
        with patch.object(sv,"urlopen",return_value=MockResponse(v)):
            with self.assertRaises(HTTPException):sv.inspect_preview()
if __name__=="__main__":unittest.main()
