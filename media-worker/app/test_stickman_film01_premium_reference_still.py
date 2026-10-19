"""Bounded still-only media worker bridge assertions."""
import base64
import hashlib
import json
from unittest.mock import patch
import pytest
from fastapi import HTTPException
from . import stickman_film01_premium_reference_still as still


class Reply:
    def __init__(self, payload):
        self.value = json.dumps(payload).encode()
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, limit): return self.value[:limit]


def expected():
    return {
        "status": "RENDERED", "svgFile": "generated/images/" + still.SVG,
        "pngFile": "generated/images/" + still.PNG, "width": 1080, "height": 1920,
        "renderer": "ORIGINAL_PREMIUM_SVG_STILL_RESVG", "sourceImageEmbedded": False,
        "onScreenText": False, "videoRendered": False, "productionReady": False,
        "artApproved": False, "svgSha256": "a"*64, "pngSha256": "b"*64
    }


def test_render_is_no_input_json_and_still_only():
    with patch.object(still, "urlopen", return_value=Reply(expected())) as mocked:
        p = still._request("render")
    request = mocked.call_args.args[0]
    assert request.get_method() == "POST"
    assert request.data == b"{}"
    assert request.full_url.endswith("/premium-reference-still-v1/render")
    assert p["videoRendered"] is False


@pytest.mark.parametrize("corruption", [
    {"pngFile": "generated/videos/hijack.mp4"}, {"videoRendered": True},
    {"artApproved": True}, {"sourceImageEmbedded": True},
    {"width": 720}, {"pngSha256": "none"}, {"renderer": "RASTER_IMAGE_WARP"}
])
def test_reject_mismatched_sidecar(corruption):
    with patch.object(still,"urlopen",return_value=Reply({**expected(),**corruption})):
        with pytest.raises(HTTPException):
            still._request("render")


def test_local_png_and_svg_hash_verification(tmp_path):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"></svg>'
    png = b"\\x89PNG\\r\\n\\x1a\\n" + b"\\0"*8 + (1080).to_bytes(4,"big") + (1920).to_bytes(4,"big") + b"\\0"*18500
    (tmp_path / still.SVG).write_bytes(svg)
    (tmp_path / still.PNG).write_bytes(png)
    p = still.inspect(tmp_path)
    assert p["svgSha256"] == hashlib.sha256(svg).hexdigest()
    assert p["pngSha256"] == hashlib.sha256(png).hexdigest()
