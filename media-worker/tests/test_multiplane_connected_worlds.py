"""Generic portal-relative multiworld contract: depth, entrance, alpha and replay."""
from pathlib import Path
import hashlib
import tempfile

from PIL import Image, ImageDraw, ImageChops, ImageStat
import pytest

from app import forest_approach_b_camera_v1 as projector
from app import multiplane_connected_worlds as worlds
from app.multiplane_scene_config import _spec


def _image(root,name,color,ring=False,near=False):
    folder=root/"images"
    folder.mkdir(exist_ok=True)
    path=folder/name
    img=Image.new("RGBA",(320,180),(0,0,0,0) if near else color)
    if near:
        ImageDraw.Draw(img).rectangle((0,145,75,179),fill=color)
    if ring:
        ImageDraw.Draw(img).ellipse((115,45,205,135),
                                    outline=(0,255,200,255),width=6)
    img.save(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _test_request(root,origin_host="threshold",yaw=0,third=False):
    h={
        "near":_image(root,"near.png",(170,45,70,255),near=True),
        "host":_image(root,"host.png",(65,50,70,255),ring=True),
        "back":_image(root,"back.png",(25,40,120,255)),
        "sky":_image(root,"sky.png",(85,185,250,255)),
        "meadow":_image(root,"meadow.png",(35,135,45,255)),
        "hill":_image(root,"hill.png",(70,95,70,255)),
        "final":_image(root,"final.png",(230,160,60,255))
    }
    def lay(id_,file,z,x=0,y=0):
        return {"id":id_,"asset":file+".png","sha256":h[file],
                "z":z,"pose":{"screenX":x,"screenY":y,"scaleX":1,"scaleY":1}}
    a={"revision":"connected-source-a1","canvas":[320,180],
       "layers":[lay("backing","back",100),lay(origin_host,"host",35),
                 lay("near-prop","near",5)]}
    b={"revision":"connected-source-b1","canvas":[320,180],
       "layers":[lay("sky-layer","sky",80),lay("far-hill","hill",38),
                 lay("meadow-layer","meadow",18)]}
    connected=[
        {"fromWorld":"world-a","toWorld":"world-b",
         "openingHostLayerId":origin_host,
         "sourceEllipse":{"centerX":160,"centerY":90,"radiusX":30,"radiusY":30},
         "behindOpeningLayerIds":["backing"],
         "behindOpeningGapZ":1.5,"rearClearanceSlope":.7,
         "entryOrientationDegrees":[yaw,0,0],"entryScale":1}
    ]
    scene=[{"id":"world-a","scene":a},{"id":"world-b","scene":b}]
    if third:
        # Also link world B without any names from the real P2 scene.
        b["layers"].insert(1,lay("arch","host",30))
        # B's only backing is now its original sky Z80 and far hill Z38.
        connected.append({
            "fromWorld":"world-b","toWorld":"world-c",
            "openingHostLayerId":"arch",
            "sourceEllipse":{"centerX":160,"centerY":90,"radiusX":25,"radiusY":25},
            "behindOpeningLayerIds":["sky-layer","far-hill"],
            "behindOpeningGapZ":1.2,"rearClearanceSlope":.5,
            "entryOrientationDegrees":[-15,2,4],"entryScale":1})
        scene.append({"id":"world-c","scene":{
            "revision":"connected-source-c1","canvas":[320,180],
            "layers":[lay("warm-landscape","final",20)]}})
    return {"flightId":"flight-test-connected-a1","worlds":scene,
            "connections":connected,
            "flight":{"durationSeconds":6,"fps":12,"outputSize":[1280,720],
                "keyframes":[
                    {"timeSeconds":0,"worldId":"world-a","cameraXYZ":[0,0,0]},
                    {"timeSeconds":3,"worldId":"world-b","cameraXYZ":[0,0,0]},
                    {"timeSeconds":6,"worldId":"world-c" if third else "world-b",
                     "cameraXYZ":[0,0,6]}]}}


def test_chest_is_destination_camera_zero_and_backing_gap_is_fixed():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        request=_test_request(root)
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                for f in (root/"images").iterdir()}
        data=worlds._prepare(root,request)
        ids,scenes,edges,places=data[1:5]
        a=scenes["world-a"]
        b=scenes["world-b"]
        host=next(p for p,_,_ in a[4] if p.id=="threshold")
        backing=next(p for p,_,_ in a[4] if p.id=="backing")
        assert backing.z==pytest.approx(host.z+1.5)
        assert places["world-b"].origin==pytest.approx(worlds._host_center(host,edges["world-a"].ellipse))
        for p,_,_ in b[4]:
            assert places["world-b"].point((p.x,p.y,p.z))[2]==pytest.approx(host.z+p.z)
        assert {p.id:p.z for p,_,_ in b[4]}=={
            "sky-layer":80, "far-hill":38,"meadow-layer":18}
        assert data[-1][1].values[:3]==pytest.approx(places["world-b"].origin)
        # The destination must match its own standalone view from its origin.
        entry=places["world-b"].origin
        camera=projector.Camera(*entry)
        actual=worlds._render_world(1,ids,scenes,edges,places,camera,(320,180))
        standalone=Image.new("RGBA",(320,180),(0,0,0,0))
        for p,_,_ in sorted(b[4],key=lambda entry:-entry[0].z):
            projector._composite_quad(standalone,p.rgba,projector._vertical(p),
                                      projector.Camera(0,0,0),(320,180))
        # Perspective homography floating-point solvers may differ by tiny
        # interpolation rounding after a rigid world-coordinate translation.
        error=ImageStat.Stat(ImageChops.difference(actual,standalone)).mean
        assert max(error[:3])<1.5
        assert actual.getpixel((160,90))[:3]==standalone.getpixel((160,90))[:3]
        initial=worlds._render_frame(data,projector.Camera(0,0,0))
        # Giant original ring still exists; its center and A backdrop are opened.
        assert initial.getpixel((160,90))[:3]!=(65,50,70)
        assert initial.getpixel((160,45))[:3]==(0,255,200)
        assert hashes=={f.name:hashlib.sha256(f.read_bytes()).hexdigest()
                        for f in (root/"images").iterdir()}


def test_rotated_entry_and_generic_three_world_chain():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        req=_test_request(root,origin_host="archway",yaw=25,third=True)
        data=worlds._prepare(root,req)
        ids,scenes,edges,places=data[1:5]
        assert ids==["world-a","world-b","world-c"]
        assert places["world-b"].origin[2]==pytest.approx(35)
        assert places["world-c"].origin[2]>35
        assert places["world-b"].point((0,0,8)) != pytest.approx((0,0,43))
        for name in ids[1:]:
            rot=places[name].rotation
            at=worlds._angles(rot)
            reconstructed=worlds._rotation(at)
            assert all(abs(rot[i][j]-reconstructed[i][j])<1e-8
                       for i in range(3) for j in range(3))
        assert worlds._render_frame(data,projector.Camera(0,0,0)).size==(1280,720)


def test_rejects_missing_backing_non_physical_gap_and_unknown_world():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        req=_test_request(root)
        req["connections"][0]["behindOpeningGapZ"]=9
        with pytest.raises(ValueError):
            worlds._prepare(root,req)
        req=_test_request(root)
        req["connections"][0]["behindOpeningLayerIds"]=[]
        with pytest.raises(ValueError):
            worlds._prepare(root,req)
        req=_test_request(root)
        req["flight"]["keyframes"][-1]["worldId"]="unknown-world"
        with pytest.raises(ValueError):
            worlds._prepare(root,req)
        req=_test_request(root)
        req["connections"][0]["sourceEllipse"]["centerX"]=319
        with pytest.raises(ValueError):
            worlds._prepare(root,req)
