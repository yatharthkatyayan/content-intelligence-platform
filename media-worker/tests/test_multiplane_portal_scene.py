"""Source-immutable projected portal aperture and rear-scene masking."""
import hashlib
from pathlib import Path
import tempfile

from PIL import Image, ImageDraw
import pytest

from app.multiplane_portal_scene import (
    _validated, render_portal_frame, render_portal_static,
    verify_portal_static, inspect_portal_static,
)


def _file(root: Path, name: str, image: Image.Image):
    directory=root/"images"
    directory.mkdir(exist_ok=True)
    path=directory/name
    image.save(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload(root: Path):
    back=Image.new("RGBA",(320,180),(25,55,160,255))
    forest=Image.new("RGBA",(320,180),(35,190,90,255))
    giant=Image.new("RGBA",(320,180),(70,48,78,255))
    draw=ImageDraw.Draw(giant)
    draw.ellipse((117,47,203,133),outline=(15,255,245,255),width=6)
    bgsha=_file(root,"back.png",back)
    fsha=_file(root,"forest.png",forest)
    gsha=_file(root,"giant.png",giant)
    def layer(id,name,sha,z):
        return {"id":id,"asset":name,"sha256":sha,"z":z,
                "pose":{"screenX":0,"screenY":0,"scaleX":1,"scaleY":1}}
    return {"revision":"scene-projected-portal-test-a1",
            "scene":{"revision":"scene-source-a1","canvas":[320,180],
                     "layers":[layer("backdrop","back.png",bgsha,100),
                               layer("giant","giant.png",gsha,35)]},
            "destination":{"revision":"scene-target-b1","canvas":[320,180],
                           "layers":[layer("forest","forest.png",fsha,150)]},
            "portal":{"hostLayerId":"giant","sourceEllipse":{
                "centerX":160,"centerY":90,"radiusX":32,"radiusY":32}}}


def test_actual_source_pixels_open_chest_and_matching_backplate():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        payload=_payload(root)
        original={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in (root/"images").iterdir()}
        _,a,b,ellipse=_validated(root,payload)
        img=render_portal_frame(a,b,ellipse)
        assert img.getpixel((160,90))[:3]==(35,190,90)
        # Cyan original material is NOT painted over; ring remains intact.
        assert img.getpixel((160,47))[:3]==(15,255,245)
        assert img.getpixel((10,10))[:3]==(70,48,78)
        result=render_portal_static(root,payload)
        assert result["status"]=="WINDOWS_PROJECTED_TWO_WORLD_PORTAL_STATIC_READY_FOR_REVIEW"
        assert inspect_portal_static(root,payload["revision"])["sampleBase64"]
        assert verify_portal_static(root,payload["revision"])["outputSHA256"]==result["outputSHA256"]
        with pytest.raises(FileExistsError):
            render_portal_static(root,payload)
        assert original == {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in (root/"images").iterdir()}


def test_unsafe_or_misaligned_holes_are_rejected():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        payload=_payload(root)
        payload["portal"]["sourceEllipse"]["centerX"]=318
        with pytest.raises(ValueError):
            _validated(root,payload)
        payload=_payload(root)
        payload["portal"]["hostLayerId"]="missing"
        with pytest.raises(ValueError):
            _validated(root,payload)
        payload=_payload(root)
        payload["destination"]["canvas"]=[300,200]
        with pytest.raises(ValueError):
            _validated(root,payload)
