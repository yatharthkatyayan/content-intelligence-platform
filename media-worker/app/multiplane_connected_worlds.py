"""Generic, source-pinned connected 2.5D worlds with portal-relative origins.

Every world has its own camera-zero scene. A projected opening in its host
becomes the next world's actual camera origin. Positions, card dimensions and
camera waypoints share one fixed world-space transform; no mini-scene zoom,
animated iris, scene-specific object names or changes to legacy P1/P2 renders.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import base64
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from . import forest_approach_b_camera_v1 as projector
from .multiplane_free_flight import (
    drone_pose_at, validate_drone_keyframes, camera_path_manifest,
)
from .multiplane_portal_scene import PortalDefinition, _giant_hole, _ellipse_mask
from .multiplane_scene_config import FLIGHTS, FLIGHT_RE, ID_RE, _json, _sha, _spec
from .multiplane_portal_flight import _probe

router = APIRouter()
SCHEMA = "GENERIC_PORTAL_RELATIVE_CONNECTED_WORLDS_V1"
FOLDER = FLIGHTS / "connected-worlds"


def _finite(value, name, lo, hi):
    if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
        raise ValueError(name + " must be finite and in range")
    return float(value)


def _matmul(a, b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _apply(r, p):
    return tuple(sum(r[i][j]*p[j] for j in range(3)) for i in range(3))


def _rotation(angles):
    """Camera-local to global rotation, inverse of the shared pinhole projector.

    R = Ry(yaw) Rx(pitchDown) Rz(roll). The projector cancels the view roll.
    """
    yaw, pitch, roll = (math.radians(x) for x in angles)
    cy,sy=math.cos(yaw),math.sin(yaw)
    cp,sp=math.cos(pitch),math.sin(pitch)
    cr,sr=math.cos(roll),math.sin(roll)
    ry=((cy,0.,sy),(0.,1.,0.),(-sy,0.,cy))
    rx=((1.,0.,0.),(0.,cp,-sp),(0.,sp,cp))
    rz=((cr,-sr,0.),(sr,cr,0.),(0.,0.,1.))
    return _matmul(_matmul(ry,rx),rz)


def _angles(r):
    p=-math.asin(max(-1.,min(1.,r[1][2])))
    return tuple(math.degrees(v) for v in (
        math.atan2(r[0][2], r[2][2]),p,math.atan2(r[1][0],r[1][1])))


@dataclass(frozen=True)
class Placement:
    origin: tuple[float,float,float]
    rotation: tuple
    scale: float

    def point(self, point):
        v=_apply(self.rotation, tuple(float(x)*self.scale for x in point))
        return tuple(self.origin[i]+v[i] for i in range(3))


IDENTITY=Placement((0.,0.,0.),_rotation((0.,0.,0.)),1.)


@dataclass(frozen=True)
class Connection:
    source: str
    target: str
    host_id: str
    ellipse: PortalDefinition
    gap: float
    clearance: float
    backing_ids: tuple[str,...]
    entry_angles: tuple[float,float,float]
    entry_scale: float


def _host_center(prop, ellipse):
    iw,ih=prop.rgba.size
    return (prop.x-prop.width/2+ellipse.center_x/iw*prop.width,
            prop.y+prop.height/2-ellipse.center_y/ih*prop.height,
            prop.z)


def _ellipse_points(prop, ellipse, n=96):
    iw,ih=prop.rgba.size
    cx,cy,_=_host_center(prop,ellipse)
    rx=ellipse.radius_x/iw*prop.width
    ry=ellipse.radius_y/ih*prop.height
    return [(cx+rx*math.cos(i*2*math.pi/n),
             cy+ry*math.sin(i*2*math.pi/n),prop.z) for i in range(n)]


def _source_connection(raw, parent):
    if not isinstance(raw,dict) or set(raw)!={
        "fromWorld","toWorld","openingHostLayerId","sourceEllipse",
        "behindOpeningLayerIds","behindOpeningGapZ",
        "rearClearanceSlope","entryOrientationDegrees","entryScale"}:
        raise ValueError("Connection requires full explicit opening and entry geometry")
    source,target=raw["fromWorld"],raw["toWorld"]
    if not isinstance(source,str) or not isinstance(target,str) or source==target:
        raise ValueError("Distinct world IDs required")
    host_id=raw["openingHostLayerId"]
    match=[p for p,_,_ in parent[4] if p.id==host_id]
    if len(match)!=1:
        raise ValueError("Opening host must exist in its source world")
    host=match[0]
    e=raw["sourceEllipse"]
    if not isinstance(e,dict) or set(e)!={"centerX","centerY","radiusX","radiusY"}:
        raise ValueError("Source ellipse must specify centerX/Y and radiusX/Y")
    iw,ih=host.rgba.size
    cx=_finite(e["centerX"],"centerX",1,iw-1)
    cy=_finite(e["centerY"],"centerY",1,ih-1)
    rx=_finite(e["radiusX"],"radiusX",3,min(iw,ih)*.25)
    ry=_finite(e["radiusY"],"radiusY",3,min(iw,ih)*.25)
    if cx-rx<1 or cx+rx>=iw or cy-ry<1 or cy+ry>=ih:
        raise ValueError("Source opening must fit entirely within its host image")
    backing=raw["behindOpeningLayerIds"]
    rear={p.id for p,_,_ in parent[4] if p.z>host.z}
    if (not isinstance(backing,list) or not backing or len(set(backing))!=len(backing)
            or set(backing)!=rear):
        raise ValueError("Every behind-opening source layer must be explicit")
    gap=_finite(raw["behindOpeningGapZ"],"behindOpeningGapZ",1.,2.)
    # Multiple backings may overlap, but ALL remain within the 1-2 Z band.
    if gap+.03*(len(backing)-1)>2.:
        raise ValueError("Too many behind-opening planes for chosen 1-2 Z gap")
    orientation=raw["entryOrientationDegrees"]
    if not isinstance(orientation,list) or len(orientation)!=3:
        raise ValueError("Entry orientation must contain yaw,pitchDown,roll")
    angles=tuple(_finite(v,"entryOrientationDegrees",-60.,60.) for v in orientation)
    return Connection(source,target,host_id,PortalDefinition(host_id,cx,cy,rx,ry),
                      gap,_finite(raw["rearClearanceSlope"],"rearClearanceSlope",.1,3.),
                      tuple(backing),angles,_finite(raw["entryScale"],"entryScale",.1,5.))


def _move_backings(prepared, connection):
    host=next(p for p,_,_ in prepared[4] if p.id==connection.host_id)
    changed=[]
    for p,meta,index in prepared[4]:
        if p.id in connection.backing_ids:
            order=connection.backing_ids.index(p.id)
            z=host.z+connection.gap+.03*order
            factor=z/p.z
            moved=replace(p,z=z,x=p.x*factor,y=p.y*factor,
                          width=p.width*factor,height=p.height*factor)
            changed.append((moved,meta,index))
        else:
            changed.append((p,meta,index))
    return (*prepared[:4],changed)


def _prepare(root, request):
    if not isinstance(request,dict) or set(request)!={"flightId","worlds","connections","flight"}:
        raise ValueError("Required flightId, worlds, connections, flight only")
    fid=request["flightId"]
    if not isinstance(fid,str) or not FLIGHT_RE.fullmatch(fid):
        raise ValueError("Invalid immutable flight ID")
    worlds=request["worlds"]
    connections=request["connections"]
    if not isinstance(worlds,list) or not 2<=len(worlds)<=8:
        raise ValueError("Connected worlds require 2-8 independent scenes")
    if not isinstance(connections,list) or len(connections)!=len(worlds)-1:
        raise ValueError("Require one ordered transition between successive worlds")
    ids=[]
    prepared={}
    for world in worlds:
        if not isinstance(world,dict) or set(world)!={"id","scene"}:
            raise ValueError("Each world requires ID and original scene")
        name=world["id"]
        if not isinstance(name,str) or not ID_RE.fullmatch(name) or name in ids:
            raise ValueError("World ID must be unique, safe and stable")
        spec=_spec(root,world["scene"])
        if spec[2].getchannel("A").getextrema()!=(0,0):
            raise ValueError("Worlds must use genuine depth layers, not canvas backing")
        if any(p.z<=.06 for p,_,_ in spec[4]):
            raise ValueError("All scene layers must lie in front of its own camera-zero")
        if ids and spec[1]!=prepared[ids[0]][1]:
            raise ValueError("Worlds must have consistent canvas dimensions")
        ids.append(name)
        prepared[name]=spec
    edges={}
    placements={ids[0]:IDENTITY}
    for index,raw in enumerate(connections):
        current=ids[index]
        next_id=ids[index+1]
        edge=_source_connection(raw,prepared[current])
        if (edge.source,edge.target)!=(current,next_id):
            raise ValueError("Connections must follow world order with no cycles")
        # A's near backgrounds are reprojected from its initial camera; all
        # original source hashes, alpha and camera-zero outlines are retained.
        prepared[current]=_move_backings(prepared[current],edge)
        host=next(p for p,_,_ in prepared[current][4] if p.id==edge.host_id)
        parent=placements[current]
        center=parent.point(_host_center(host,edge.ellipse))
        next_rotation=_matmul(parent.rotation,_rotation(edge.entry_angles))
        placements[next_id]=Placement(center,next_rotation,parent.scale*edge.entry_scale)
        edges[current]=edge

    flight=request["flight"]
    if not isinstance(flight,dict) or set(flight)!={
            "durationSeconds","fps","outputSize","keyframes"}:
        raise ValueError("Flight requires duration, fps, output and named-world keyframes")
    duration=_finite(flight["durationSeconds"],"durationSeconds",2,18)
    fps=flight["fps"]
    if type(fps) is not int or not 8<=fps<=24 or round(duration*fps)>288:
        raise ValueError("Unbounded camera flight")
    size=flight["outputSize"]
    if size not in ([1920,1080],[1600,900],[1280,720],[960,540]):
        raise ValueError("Unsupported output format")
    canvas=prepared[ids[0]][1]
    if abs(canvas[0]/canvas[1]-size[0]/size[1])>.007:
        raise ValueError("Scene and output aspect ratio mismatch")
    raw_keys=flight["keyframes"]
    if not isinstance(raw_keys,list):
        raise ValueError("Flight keyframes must be a list")
    mapped=[]
    for item in raw_keys:
        if not isinstance(item,dict) or set(item)-{
            "worldId","timeSeconds","cameraXYZ","yawDegrees","pitchDownDegrees","rollDegrees"
        } or "worldId" not in item or "cameraXYZ" not in item:
            raise ValueError("Keyframes require source-world ID and local cameraXYZ")
        if item["worldId"] not in placements:
            raise ValueError("Unknown waypoint world")
        xyz=item["cameraXYZ"]
        if not isinstance(xyz,list) or len(xyz)!=3:
            raise ValueError("Camera coordinates must be local [x,y,z]")
        local_xyz=tuple(_finite(x,"local camera coordinate",-500,500) for x in xyz)
        place=placements[item["worldId"]]
        global_xyz=place.point(local_xyz)
        local_angles=(
            _finite(item.get("yawDegrees",0),"yawDegrees",-60,60),
            _finite(item.get("pitchDownDegrees",0),"pitchDownDegrees",-60,60),
            _finite(item.get("rollDegrees",0),"rollDegrees",-50,50),
        )
        absolute=_angles(_matmul(place.rotation,_rotation(local_angles)))
        mapped.append({"timeSeconds":item["timeSeconds"],"cameraXYZ":list(global_xyz),
                       "yawDegrees":absolute[0],"pitchDownDegrees":absolute[1],
                       "rollDegrees":absolute[2]})
    keys=validate_drone_keyframes(mapped,duration)
    if max(abs(v) for v in keys[0].values[:3])>1e-6:
        raise ValueError("The first camera must be World 1 camera-zero")
    return fid,ids,prepared,edges,placements,duration,fps,tuple(size),keys


def _quad(prop,place):
    return [place.point(v) for v in projector._vertical(prop)]


def _aperture_points(prop,edge,place):
    return [place.point(v) for v in _ellipse_points(prop,edge.ellipse)]


def _polygon(points,cam,size):
    pixels=[projector._project(v,cam,size) for v in points]
    if any(p is None for p in pixels):
        return None
    mask=Image.new("L",size,0)
    ImageDraw.Draw(mask).polygon(pixels,fill=255)
    return mask


def _backing_corridor(host,edge,place,back_z,cam,size):
    """Depth-projected distinct opening on each A backing plane."""
    center=_host_center(host,edge.ellipse)
    iw,ih=host.rgba.size
    rx=edge.ellipse.radius_x/iw*host.width
    ry=edge.ellipse.radius_y/ih*host.height
    factor=back_z/host.z
    delta=back_z-host.z
    radx=max(rx*factor,edge.clearance*delta)
    rady=max(ry*factor,edge.clearance*delta)
    points=[place.point((center[0]*factor+radx*math.cos(i*2*math.pi/96),
                          center[1]*factor+rady*math.sin(i*2*math.pi/96),
                          back_z)) for i in range(96)]
    return _polygon(points,cam,size)


def _layer_composite(out,image,quad,cam,size,mask=None):
    if mask is None:
        projector._composite_quad(out,image,quad,cam,size)
        return
    overlay=Image.new("RGBA",size,(0,0,0,0))
    projector._composite_quad(overlay,image,quad,cam,size)
    alpha=overlay.getchannel("A")
    alpha.paste(0,(0,0),mask)
    overlay.putalpha(alpha)
    out.alpha_composite(overlay)


def _render_world(index,ids,prepared,edges,placements,cam,size):
    world_id=ids[index]
    spec=prepared[world_id]
    place=placements[world_id]
    scene=Image.new("RGBA",size,(0,0,0,0))
    if index<len(ids)-1:
        # Destination is a full fixed layered world, not a tiny rendered insert.
        scene=_render_world(index+1,ids,prepared,edges,placements,cam,size)
        edge=edges[world_id]
        host=next(p for p,_,_ in spec[4] if p.id==edge.host_id)
        portal=_polygon(_aperture_points(host,edge,place),cam,size)
        # Camera crossing depth in A's own frame; this also works when A
        # is rotated into an arbitrary entry orientation by its parent.
        rel=tuple(cam.__getattribute__(k)-place.origin[j] for j,k in enumerate(("x","y","z")))
        inv=tuple(sum(place.rotation[i][j]*rel[i] for i in range(3))/place.scale for j in range(3))
        before=inv[2]<host.z-.10
        if before:
            # The child world is visible ONLY through the opening while
            # the camera is outside its host. Even gaps in an incomplete A
            # backdrop must not leak a second world across the frame.
            if portal is None:
                scene=Image.new("RGBA",size,(0,0,0,0))
            else:
                from PIL import ImageChops
                scene.putalpha(ImageChops.multiply(scene.getchannel("A"),portal))
    else:
        edge=host=portal=None
        before=False
    for prop,_,idx in sorted(spec[4],key=lambda entry:(-entry[0].z,entry[2])):
        quad=_quad(prop,place)
        image=prop.rgba
        mask=None
        if edge is not None:
            if prop.id==host.id:
                image=_giant_hole(prop.rgba,edge.ellipse)
            elif prop.z>host.z:
                mask=portal if before else _backing_corridor(host,edge,place,prop.z,cam,size)
                if mask is None:
                    # A far backing is behind the camera or the projected
                    # contour is no longer viewable; never cover B blindly.
                    continue
        _layer_composite(scene,image,quad,cam,size,mask=mask)
    return scene


def _render_frame(data,cam):
    fid,ids,prepared,edges,placements,duration,fps,size,keys=data
    return _render_world(0,ids,prepared,edges,placements,cam,size).convert("RGB")


def _path(root,flight_id):
    if not isinstance(flight_id,str) or not FLIGHT_RE.fullmatch(flight_id):
        raise ValueError("Invalid flight ID")
    return root.resolve()/FOLDER/flight_id


def render_connected_flight(root,request):
    root=root.resolve()
    data=_prepare(root,request)
    fid,ids,prepared,edges,places,duration,fps,size,keys=data
    out=_path(root,fid)
    if out.exists() or out.is_symlink():
        raise FileExistsError("Immutable connected-world flight already exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    n=round(duration*fps)
    indices=sorted({0,round(n*.20),round(n*.35),round(n*.52),round(n*.78),n-1})
    with tempfile.TemporaryDirectory(prefix=".connected-worlds-",dir=out.parent) as temp:
        folder=Path(temp)
        movie=folder/"camera-flight.mp4"
        args=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
              "-f","rawvideo","-pixel_format","rgb24","-video_size",
              f"{size[0]}x{size[1]}","-framerate",str(fps),
              "-i","pipe:0","-an","-c:v","libx264","-preset","veryfast",
              "-crf","17","-tune","animation","-pix_fmt","yuv420p",
              "-movflags","+faststart",str(movie)]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for i in range(n):
                seconds=duration*i/(n-1)
                pose=drone_pose_at(keys,seconds)
                camera=projector.Camera(pose.x,pose.y,pose.z,
                                        pose.yaw,pose.pitch_down,pose.roll)
                frame=_render_frame(data,camera)
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
            proc.stdin=None
            _,errors=proc.communicate(timeout=360)
            if proc.returncode:
                raise RuntimeError("Windows source-native encode failed: "+errors.decode(errors="replace")[-800:])
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            proc.communicate()
            raise
        _probe(movie,fps,size,n)
        samples=[]
        for i in indices:
            file=folder/f"preview-{i:03d}.jpg"
            subprocess.run(["ffmpeg","-hide_banner","-nostdin","-loglevel","error",
                            "-i",str(movie),"-vf",f"select=eq(n\\,{i})",
                            "-vsync","0","-frames:v","1","-q:v","3",str(file)],
                           check=True,capture_output=True,timeout=60)
            raw=file.read_bytes()
            if len(raw)<500:
                raise ValueError("Decoded Windows sample too small")
            samples.append({"index":i,"timeSeconds":round(i/fps,4),
                            "sha256":_sha(raw),"file":file.name})
        _prepare(root,request)
        layout={}
        for id_ in ids:
            p=places[id_]
            layout[id_]={"originXYZ":list(p.origin),"rotation":p.rotation,
                         "scale":p.scale,
                         "layers":[{"id":prop.id,"localXYZ":[prop.x,prop.y,prop.z],
                                    "globalXYZ":list(p.point((prop.x,prop.y,prop.z))),
                                    "localWidthHeight":[prop.width,prop.height]}
                                   for prop,_,_ in prepared[id_][4]]}
        receipt={"schema":SCHEMA,"flightId":fid,"sourceRequest":request,
                 "videoSHA256":_sha(movie.read_bytes()),"fps":fps,
                 "frames":n,"durationSeconds":n/fps,"outputSize":list(size),
                 "relativePath":(FOLDER/fid/"camera-flight.mp4").as_posix(),
                 "samples":samples,"worldPlacement":layout,
                 "cameraPath":camera_path_manifest(keys),
                 "sourceArtUnmodified":True,"animatedIris":False,
                 "allWorldPlanesStatic":True,"ownerApproval":False}
        (folder/"flight-manifest.json").write_bytes(_json(receipt))
        os.replace(folder,out)
    return {"status":"WINDOWS_CONNECTED_WORLDS_READY_FOR_ART_REVIEW",
            "flightId":fid,"videoSHA256":receipt["videoSHA256"],
            "relativePath":receipt["relativePath"],
            "durationSeconds":n/fps,"fps":fps,"frames":n,
            "outputSize":list(size),"samples":samples,
            "worldPlacement":layout,"ownerApproval":False}


def _receipt(root,fid):
    folder=_path(root,fid)
    manifest=folder/"flight-manifest.json"
    movie=folder/"camera-flight.mp4"
    if folder.is_symlink() or manifest.is_symlink() or movie.is_symlink():
        raise ValueError("Symlinked movie or receipt")
    record=json.loads(manifest.read_text("utf8"))
    if record.get("schema")!=SCHEMA or record.get("flightId")!=fid:
        raise ValueError("Invalid connected-world manifest")
    return folder,movie,record


def inspect_connected_flight(root,fid,index):
    folder,movie,record=_receipt(root,fid)
    if type(index) is not int or not 0<=index<len(record["samples"]):
        raise ValueError("Invalid sample index")
    info=record["samples"][index]
    img=folder/info["file"]
    raw=img.read_bytes()
    if img.is_symlink() or _sha(raw)!=info["sha256"]:
        raise ValueError("Sample SHA mismatch")
    return {"status":"READY","flightId":fid,"videoSHA256":record["videoSHA256"],
            "sample":info,"sampleMimeType":"image/jpeg",
            "sampleBase64":base64.b64encode(raw).decode("ascii")}


def verify_connected_flight(root,fid):
    folder,movie,record=_receipt(root,fid)
    if _sha(movie.read_bytes())!=record["videoSHA256"]:
        raise ValueError("Encoded video SHA mismatch")
    _probe(movie,record["fps"],tuple(record["outputSize"]),record["frames"])
    data=_prepare(root.resolve(),record["sourceRequest"])
    for s in record["samples"]:
        path=folder/s["file"]
        if path.is_symlink() or _sha(path.read_bytes())!=s["sha256"]:
            raise ValueError("Decoded frame SHA mismatch")
    return {"status":"WINDOWS_CONNECTED_WORLDS_VERIFIED",
            "videoSHA256":record["videoSHA256"],
            "relativePath":record["relativePath"],
            "fps":record["fps"],"frames":record["frames"],
            "samplesVerified":len(record["samples"]),
            "worldPlacement":record["worldPlacement"],
            "originalSourcesUnmodified":True,"animatedIris":False,
            "ownerApproval":False}


def _root():
    return Path(os.getenv("MEDIA_ROOT","/app/generated"))


@router.post("/api/v1/media/multiplane-connected-worlds/render")
def connected_render(payload:dict):
    try:
        return render_connected_flight(_root(),payload)
    except FileExistsError as exc:
        raise HTTPException(status_code=409,detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc


@router.get("/api/v1/media/multiplane-connected-worlds/inspect/{flight_id}/{which}")
def connected_inspect(flight_id:str,which:int):
    try:
        return inspect_connected_flight(_root(),flight_id,which)
    except (ValueError,FileNotFoundError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc


@router.get("/api/v1/media/multiplane-connected-worlds/verify/{flight_id}")
def connected_verify(flight_id:str):
    try:
        return verify_connected_flight(_root(),flight_id)
    except (ValueError,FileNotFoundError) as exc:
        raise HTTPException(status_code=422,detail=str(exc)) from exc
