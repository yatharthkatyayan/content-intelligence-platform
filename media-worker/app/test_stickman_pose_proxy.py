"""Strict allowlisted bridge to original local draft stickman art stills."""
import json
import unittest
from unittest.mock import patch

from fastapi import HTTPException

from . import stickman_pose_proxy as p


class FakeResponse:
    def __init__(self, value):
        self.body=json.dumps(value).encode("utf8")
    def read(self, size):
        return self.body[:size]
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False


class StickmanPoseProxyTests(unittest.TestCase):
    def entry(self, key):
        name,w,h=p.KNOWN[key]
        return {
            "key":key,
            "filePath":"generated/images/"+name,
            "width":w,"height":h,
            "sizeBytes":50000,"sha256":"a"*64,
            "poseRigComplete":False,
            "artworkApproval":"DRAFT_REVIEW_ONLY",
        }

    def test_render_all_uses_fixed_internal_post_and_preserves_draft_quality_status(self):
        data={"status":"RENDERED_OR_REUSED",
              "count":4,"files":[self.entry(x) for x in p.KNOWN]}
        with patch.object(p,"urlopen",return_value=FakeResponse(data)) as endpoint:
            got=p.call_hero_pose("render")
        self.assertEqual(got["count"],4)
        req=endpoint.call_args.args[0]
        self.assertEqual(req.get_method(),"POST")
        self.assertEqual(b"{}",req.data)
        self.assertTrue(req.full_url.endswith("/api/v1/stickman/hero-art/render"))

    def test_missing_frame_and_unexpected_path_are_rejected(self):
        frames=[self.entry(x) for x in p.KNOWN]
        with patch.object(p,"urlopen",return_value=FakeResponse({"files":frames[:3]})):
            with self.assertRaises(HTTPException):
                p.call_hero_pose("inspect")
        frames[1]["filePath"]="generated/images/../../secret.png"
        with patch.object(p,"urlopen",return_value=FakeResponse({"files":frames})):
            with self.assertRaises(HTTPException):
                p.call_hero_pose("render")

    def test_rogue_art_approval_and_unbounded_thumbnail_fail(self):
        bad=self.entry("run")
        bad["poseRigComplete"]=True
        bad["previewMimeType"]="image/png"
        bad["previewBase64"]="a"
        with patch.object(p,"urlopen",return_value=FakeResponse(bad)):
            with self.assertRaises(HTTPException):
                p.call_hero_pose("preview-run")
        bad=self.entry("run")
        bad["previewMimeType"]="image/png"
        bad["previewBase64"]="a"*165001
        with patch.object(p,"urlopen",return_value=FakeResponse(bad)):
            with self.assertRaises(HTTPException):
                p.call_hero_pose("preview-run")

    def test_only_four_fixed_preview_keys_are_allowed(self):
        for key in ("preview-run","preview-throw","preview-bus","preview-sheet"):
            meta=self.entry(key.split("-",1)[1])
            meta["previewMimeType"]="image/png"
            meta["previewBase64"]="abcd"
            with patch.object(p,"urlopen",return_value=FakeResponse(meta)) as client:
                self.assertEqual(p.call_hero_pose(key)["key"],meta["key"])
                self.assertEqual(client.call_args.args[0].get_method(),"GET")
        with self.assertRaises(ValueError):
            p.call_hero_pose("preview-../../private")


if __name__=="__main__":
    unittest.main()
