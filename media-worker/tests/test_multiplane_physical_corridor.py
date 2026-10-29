"""Permanent source-world transparency across midground and background.

No iris animation, no source bitmap mutation, no independent per-plane motion.
"""
import hashlib
from pathlib import Path
import tempfile
from PIL import Image, ImageDraw
import pytest

from app import multiplane_physical_corridor as corridor


def _asset(root,name,color,ring=False):
    folder=root/"images"
    folder.mkdir(exist_ok=True)
    path=folder/name
    img=Image.new("RGBA",(320,180),color)
    if ring:
        ImageDraw.Draw(img).ellipse((125,55,195,125),
                                    outline=(0,255,245,255),width=5)
    img.save(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _request(root):
    hashes={name:_asset(root,name,color,name=="giant.png") for name,color in (
        ("worlda.png",(90,45,140,255)),("rear.png",(90,45,110,255)),
        ("giant.png",(70,50,70,255)),("sky.png",(120,170,210,255)),
        ("hill.png",(30,150,50,255)))}
    def layer(name,z,x=0,scale=1):
        return {"id":name.removesuffix(".png"),"asset":name,
                "sha256":hashes[name],"z":z,
                "pose":{"screenX":x,"screenY":0,
                        "scaleX":scale,"scaleY":scale}}
    scene={"revision":"scene-source-corridor-a1","canvas":[320,180],
           "layers":[layer("worlda.png",100),layer("rear.png",45),
                     layer("giant.png",35)]}
    mini={"revision":"scene-dest-mini-a1","canvas":[320,180],
          "layers":[layer("sky.png",1000),layer("hill.png",38,130,.064)]}
    full={"revision":"scene-dest-full-a1","canvas":[320,180],
          "layers":[layer("sky.png",1000),layer("hill.png",38)]}
    return {"flightId":"flight-physical-corridor-test-a1",
            "portalScene":{"revision":"scene-portal-a1","scene":scene,
                "destination":mini,"portal":{"hostLayerId":"giant",
                "sourceEllipse":{"centerX":160,"centerY":90,
                                  "radiusX":27,"radiusY":27}}},
            "destinationFull":full,
            "flight":{"durationSeconds":8,"fps":15,
                      "outputSize":[1280,720],"pastoralBaseZ":140,
                      "pastoralDepthSpread":.02,
                      "rearClearanceSlope":.65,"endZ":130}}


def test_one_static_world_and_true_multiple_z_holes():
    with tempfile.TemporaryDirectory() as path:
        root=Path(path)
        req=_request(root)
        initial={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in (root/"images").iterdir()}
        fid,a,mini,hole,dur,fps,size,host,base,spread,clearance,end=corridor._validate(root,req)
        physical=corridor._static_destination(mini,base,spread)
        names={p.id:p for p,_,_ in physical[4]}
        assert names["hill"].z>100
        # Destination sky must be BEHIND its newly offset mountains/trees.
        # Regression: P1 placed original sky z1000? no: unshifted Z80, which
        # covered all B scenery in early actual Windows frames.
        assert names["sky"].z>names["hill"].z
        assert names["sky"].z>max(p.z for p,_,_ in a[4])
        assert names["hill"].rgba is next(p for p,_,_ in mini[4] if p.id=="hill").rgba
        for p,_,_ in mini[4]:
            if p.id=="sky":
                continue
            dest=names[p.id]
            assert abs(dest.width/dest.z-p.width/p.z)<1e-9
            assert abs(dest.x/dest.z-p.x/p.z)<1e-9
        start=corridor._camera(0,dur,end,host,hole)
        assert start.z==0
        approach=corridor._camera(2.8,dur,end,host,hole)
        beyond=corridor._camera(4.7,dur,end,host,hole)
        shot0=corridor._render_frame(a,physical,hole,start,(320,180),host,clearance)
        shot1=corridor._render_frame(a,physical,hole,approach,(320,180),host,clearance)
        shot2=corridor._render_frame(a,physical,hole,beyond,(320,180),host,clearance)
        assert all(x.mode=="RGB" and x.size==(320,180) for x in (shot0,shot1,shot2))
        rear_mask=corridor._projected_world_hole(host,hole,100,beyond,(320,180),clearance)
        assert rear_mask is not None
        assert rear_mask.getbbox() is not None
        assert not hasattr(req["flight"],"portalExpandStartSeconds")
        assert initial=={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in (root/"images").iterdir()}


def test_no_hidden_animation_and_invalid_world_order():
    with tempfile.TemporaryDirectory() as path:
        root=Path(path)
        req=_request(root)
        req["flight"]["portalExpandStartSeconds"]=2
        with pytest.raises(ValueError):
            corridor._validate(root,req)
        req=_request(root)
        req["flight"]["endZ"]=150
        with pytest.raises(ValueError):
            corridor._validate(root,req)
        req=_request(root)
        req["flight"]["pastoralBaseZ"]=80
        with pytest.raises(ValueError):
            corridor._validate(root,req)
        req=_request(root)
        req["flight"]["rearClearanceSlope"]=0
        with pytest.raises(ValueError):
            corridor._validate(root,req)
