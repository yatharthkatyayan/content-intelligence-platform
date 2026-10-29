"""HD portal flight geometry, source preservation and safe request checks."""
import hashlib
import json
from pathlib import Path
import tempfile
from PIL import Image, ImageDraw
import pytest

from app import multiplane_portal_flight as hd


def _png(root, name, color):
    p=root/"images"
    p.mkdir(exist_ok=True)
    file=p/name
    x=Image.new("RGBA",(320,180),color)
    if name=="giant.png":
        ImageDraw.Draw(x).ellipse((114,50,205,141),outline=(0,255,240,255),width=6)
    x.save(file)
    return hashlib.sha256(file.read_bytes()).hexdigest()


def _scene(root):
    assets={f:_png(root,f,c) for f,c in (
        ("sunset.png",(90,35,130,255)),("giant.png",(60,45,55,255)),
        ("sky.png",(90,180,220,255)),("hills.png",(40,140,60,255)))}
    def prop(name,z,px,scale=1):
        return {"id":name.split(".")[0],"asset":name,"sha256":assets[name],
                "z":z,"pose":{"screenX":px,"screenY":0,"scaleX":scale,"scaleY":scale}}
    a={"revision":"scene-hd-portal-test-a","canvas":[320,180],
       "layers":[prop("sunset.png",100,0),prop("giant.png",35,0)]}
    mini={"revision":"scene-hd-portal-test-mini","canvas":[320,180],
          "layers":[prop("sky.png",80,0),prop("hills.png",38,145,0.08)]}
    full={"revision":"scene-hd-portal-test-full","canvas":[320,180],
          "layers":[prop("sky.png",80,0),prop("hills.png",38,0,1)]}
    return {"flightId":"flight-hd-portal-test-a1",
            "portalScene":{"revision":"scene-hd-portal-test-static",
                  "scene":a,"destination":mini,"portal":{
                  "hostLayerId":"giant","sourceEllipse":{
                  "centerX":160,"centerY":90,"radiusX":30,"radiusY":30}}},
            "destinationFull":full,
            "flight":{"durationSeconds":6,"fps":12,"outputSize":[1280,720],
            "approachEndXYZ":[0,0,10],
            "portalExpandStartSeconds":3,
            "portalExpandEndSeconds":5,
            "destinationEndXYZ":[0,0,1]}}
            

def test_edited_native_props_never_enlarge_rasterized_preview():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        req=_scene(root)
        _,a,mini,full,hole,dur,fps,size,approach,arrival,start,end=hd._validate(root,req)
        first=hd._destination(mini,full,0)
        last=hd._destination(mini,full,1)
        for (m,_,_),(n,_,_) in zip(first[4],mini[4]):
            assert (m.x,m.y,m.width,m.height)==(n.x,n.y,n.width,n.height)
            assert m.rgba is n.rgba
        for (m,_,_),(n,_,_) in zip(last[4],full[4]):
            assert (m.x,m.y,m.width,m.height)==(n.x,n.y,n.width,n.height)
        # Original portal registration must follow moving host screen pixels.
        # This was the exact production A1 defect: the chest panned, but
        # miniature trees/mountains remained stuck at camera-zero.
        cam=hd._camera(2.8,start,approach)
        anchored=hd._tracked_mini(mini,a,hole,cam)
        hill_before=next(p for p,_,_ in mini[4] if p.id=="hills")
        hill_after=next(p for p,_,_ in anchored[4] if p.id=="hills")
        assert abs(hill_before.x-hill_after.x)+abs(hill_before.y-hill_after.y)>0.00001
        assert hill_before.rgba is hill_after.rgba
        assert hill_before.z==hill_after.z
        assert hill_before.width==hill_after.width
        assert hill_before.height==hill_after.height
        frame=hd._render_frame(a,mini,full,hole,0,approach,arrival,start,end,(320,180))
        assert frame.size==(320,180)
        assert frame.mode=="RGB"
        frame2=hd._render_frame(a,mini,full,hole,5.5,approach,arrival,start,end,(320,180))
        assert frame2.size==(320,180)


def test_bounded_video_requests():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        base=_scene(root)
        for change in (
            {"durationSeconds":13},
            {"fps":30},
            {"outputSize":[2048,1152]},
            {"approachEndXYZ":[0,0,23]},
            {"destinationEndXYZ":[0,0,25]},
            {"portalExpandEndSeconds":2.5},
        ):
            req=json.loads(json.dumps(base))
            req["flight"].update(change)
            with pytest.raises(ValueError):
                hd._validate(root,req)
        bad=json.loads(json.dumps(base))
        bad["destinationFull"]["layers"][1]["sha256"]="0"*64
        with pytest.raises(ValueError):
            hd._validate(root,bad)


def test_portal_iris_does_not_expose_destination_card_edges_too_early():
    mask=Image.new("L",(320,180),0)
    ImageDraw.Draw(mask).ellipse((130,60,190,120),fill=255)
    half=hd._expanded_mask((320,180),mask,0.5)
    # At the halfway reveal the original chest remains a circular window;
    # nearby rectangular scenery edges must stay behind Ancient Runes.
    assert half.getpixel((160,90))==255
    assert half.getpixel((10,10))==0
    complete=hd._expanded_mask((320,180),mask,1.0)
    assert complete.getpixel((0,0))==255
    assert complete.getpixel((319,179))==255
