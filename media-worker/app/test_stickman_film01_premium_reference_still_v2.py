"""V2 image-render contract: only original SVG and deterministic CPU finishing."""
import hashlib
import io
import json
from unittest.mock import patch
import pytest
from fastapi import HTTPException
from PIL import Image
from . import stickman_film01_premium_reference_still_v2 as film

class Reply:
    def __init__(self, data):
        self.data=json.dumps(data).encode()
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self, maximum): return self.data[:maximum]

def data():
    return {"svgFile":film.DIR+film.SVG,"baseFile":film.DIR+film.BASE_PNG,
            "width":1080,"height":1920,"renderer":"RESVG_ORIGINAL_V2_MATERIAL_BASE",
            "referenceImageEmbedded":False,"videoRendered":False,
            "svgSha256":"a"*64,"baseSha256":"b"*64}

def test_fixed_v2_endpoint_never_accepts_external_scenes():
    with patch.object(film,"urlopen",return_value=Reply(data())) as mocked:
        payload=film._read_base_response()
    req=mocked.call_args.args[0]
    assert req.data==b"{}"
    assert req.get_method()=="POST"
    assert req.full_url.endswith("/premium-reference-still-v2/render")
    assert payload["videoRendered"] is False

@pytest.mark.parametrize("override",[
 {"svgFile":"generated/images/other.svg"},
 {"baseFile":"generated/videos/other.mp4"},
 {"referenceImageEmbedded":True},
 {"videoRendered":True},{"width":720},{"svgSha256":"?"}
])
def test_incorrect_node_art_identity_rejected(override):
    with patch.object(film,"urlopen",return_value=Reply({**data(),**override})):
        with pytest.raises(HTTPException):
            film._read_base_response()

def test_cpu_finishing_is_deterministic_and_keeps_native_png():
    image=Image.new("RGB",(1080,1920),(37,40,59))
    raw=io.BytesIO()
    image.save(raw,format="PNG")
    a=film.composite_vector_materials(raw.getvalue())
    b=film.composite_vector_materials(raw.getvalue())
    assert hashlib.sha256(a).hexdigest()==hashlib.sha256(b).hexdigest()
    out=Image.open(io.BytesIO(a))
    assert out.size==(1080,1920)
    assert out.getpixel((0,200)) != image.getpixel((0,200))
