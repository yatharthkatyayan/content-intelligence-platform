"""Source-pinned HD drone flying through a persistent inter-world aperture.

Unlike the historical animated iris/mini-to-full morph, this renderer places
both original layered worlds in a single fixed XYZ coordinate space. The giant
has an author-specified chest alpha hole and all farther World A planes are
transparent along its projected gateway corridor. World B has its original
full-res source cutouts fixed beyond World A. ONLY the camera moves.

World A consists of camera-facing 2.5D quads; it is not real stone volume or
hand-painted reverse-side scenery. No source PNG is destructively edited.
"""
from __future__ import annotations

from dataclasses import replace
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
from .multiplane_portal_scene import _validated, _giant_hole, _screen_aperture
from .multiplane_scene_config import FLIGHTS, FLIGHT_RE, _json, _sha, _spec
from .multiplane_portal_flight import _probe

router = APIRouter()
SCHEMA = "PERSISTENT_PROJECTED_WORLD_CORRIDOR_HD_V1"
FOLDER = FLIGHTS / "physical-corridors"


def _finite(value, label, minimum, maximum):
    if type(value) not in (int,float) or not math.isfinite(value) or not minimum <= value <= maximum:
        raise ValueError(f"{label} must be a finite number in range")
    return float(value)


def _validate(root, request):
    if not isinstance(request,dict) or set(request)!={"flightId","portalScene","destinationFull","flight"}:
        raise ValueError("Expected immutable flightId, portalScene, destinationFull and flight")
    fid=request["flightId"]
    if not isinstance(fid,str) or not FLIGHT_RE.fullmatch(fid):
        raise ValueError("Unsafe flightId")
    _,a,mini,ellipse=_validated(root,request["portalScene"])
    full=_spec(root,request["destinationFull"])
    if a[1] != mini[1] or mini[1]!=full[1]:
        raise ValueError("World canvases must match")
    if a[2].getchannel("A").getextrema() != (0,0):
        raise ValueError("World A needs independently placed far background planes")
    names_mini={p.id:(p,meta) for p,meta,_ in mini[4]}
    names_full={p.id:(p,meta) for p,meta,_ in full[4]}
    if set(names_mini)!=set(names_full) or len(names_full)<2:
        raise ValueError("Whole original Pastoral World must be present in both source views")
    for name,(p,meta) in names_mini.items():
        q,other=names_full[name]
        if meta["sha256"]!=other["sha256"] or abs(p.z-q.z)>1e-6:
            raise ValueError("Pastoral source image or depth differs from original")
    f=request["flight"]
    expected={"durationSeconds","fps","outputSize","endZ",
              "pastoralBaseZ","pastoralDepthSpread","rearClearanceSlope"}
    if not isinstance(f,dict) or set(f)!=expected:
        raise ValueError("Expected static depth positioning and one drone endZ, no animated transitions")
    duration=_finite(f["durationSeconds"],"duration",6,13)
    fps=f["fps"]
    if type(fps) is not int or not 12<=fps<=24 or duration*fps>240:
        raise ValueError("Unbounded or invalid fps/frame count")
    size=f["outputSize"]
    if size not in ([1920,1080],[1600,900],[1280,720]):
        raise ValueError("Expected one native source-render size")
    if abs(a[1][0]/a[1][1]-size[0]/size[1]) > 0.007:
        raise ValueError("World aspect ratios do not match")
    host=next(p for p,_,_ in a[4] if p.id==ellipse.layer_id)
    base=_finite(f["pastoralBaseZ"],"pastoralBaseZ",110,350)
    spread=_finite(f["pastoralDepthSpread"],"pastoralDepthSpread",0.001,0.5)
    clearance=_finite(f["rearClearanceSlope"],"rearClearanceSlope",0.22,1.2)
    end_z=_finite(f["endZ"],"endZ",host.z+1,base-3)
    if base+spread*min(p.z for p,_,_ in mini[4]) <= max(p.z for p,_,_ in a[4]):
        raise ValueError("Whole destination must be beyond every World A plane")
    if not any(p.id=="sky" for p,_,_ in mini[4]):
        raise ValueError("Pastoral world requires its original sky source")
    if end_z <= max(p.z for p,_,_ in a[4]):
        raise ValueError("The camera must traverse host and old backdrop")
    # A source-dimension-safe 1080p proof; a true 3D stone backside is not assumed.
    return fid,a,mini,ellipse,duration,fps,tuple(size),host,base,spread,clearance,end_z


def _gate_center(host, ellipse):
    quad=projector._vertical(host)
    iw,ih=host.rgba.size
    return (quad[0][0]+ellipse.center_x/iw*host.width,
            quad[0][1]-ellipse.center_y/ih*host.height)


def _static_destination(mini, base, spread):
    """Relocate source-locked original Pastoral PNG quads ONCE, before flight.

    Conversion preserves the approved mini camera-zero silhouette since
    screen projection depends on width/z and x/z; the camera alone zooms as
    it approaches. No interpolation, keyframe size morph or view replacement.
    """
    prepared=[]
    for p,meta,index in mini[4]:
        if p.id=="sky":
            # The original Pastoral sky is Z80 in its independent scene.
            # Once the forest is moved behind Ancient Runes at Z140, sky Z80
            # would be in FRONT of every tree/hill and hide all scenery
            # until the camera crosses it. Put that SAME source-sky card at
            # genuine distant depth while preserving camera-zero coverage.
            far_z=max(1000.0,base+spread*max(q.z for q,_,_ in mini[4])+50.0)
            factor=far_z/p.z
            sky=replace(p,z=far_z,x=p.x*factor,y=p.y*factor,
                        width=p.width*factor,height=p.height*factor)
            prepared.append((sky,meta,index))
            continue
        z=base+p.z*spread
        factor=z/p.z
        moved=replace(p,z=z,x=p.x*factor,y=p.y*factor,
                      width=p.width*factor,height=p.height*factor)
        prepared.append((moved,meta,index))
    return (mini[0],mini[1],mini[2],mini[3],prepared)


def _eased(u):
    q=max(0.,min(1.,u))
    return q*q*(3-2*q)


def _camera(t,duration,end_z,host,ellipse):
    q=_eased(t/duration)
    z=end_z*q
    cx,cy=_gate_center(host,ellipse)
    # Constant physical sightline through the source-local chest aperture:
    # it never drifts away from its opening as camera Z advances.
    return projector.Camera(cx*z/host.z,cy*z/host.z,z,0.,0.,0.)


def _projected_world_hole(host,ellipse,z,cam,size,clearance):
    """Fixed back-plane aperture: ONE 3D clear tunnel, not identical XY holes.

    The rear shaft widens behind the giant. The near giant is the limiting
    throat for every camera ray before it is crossed; after crossing, the
    larger real rear openings let the view reveal naturally by perspective.
    """
    cx,cy=_gate_center(host,ellipse)
    iw,ih=host.rgba.size
    rx=ellipse.radius_x*host.width/iw
    ry=ellipse.radius_y*host.height/ih
    factor=z/host.z
    delta=z-host.z
    radius_x=max(rx*factor,clearance*delta)
    radius_y=max(ry*factor,clearance*delta)
    points=[]
    for i in range(96):
        angle=i*2*math.pi/96
        p=projector._project((cx*factor+radius_x*math.cos(angle),
                              cy*factor+radius_y*math.sin(angle),z),cam,size)
        if p is None:
            return None
        points.append(p)
    mask=Image.new("L",size,0)
    ImageDraw.Draw(mask).polygon(points,fill=255)
    return mask


def _draw_pastoral(out,mini,cam,size):
    sky=next(p for p,_,_ in mini[4] if p.id=="sky")
    # Same original sky PNG as the distant full-screen backing; no generated
    # or magnified miniature screenshot. Moving artwork uses native source.
    out.alpha_composite(sky.rgba.resize(size,Image.Resampling.LANCZOS))
    for p,_,index in sorted(mini[4],key=lambda t:(-t[0].z,t[2])):
        projector._composite_quad(out,p.rgba,projector._vertical(p),cam,size)


def _render_frame(a,pastoral,ellipse,cam,size,host,clearance):
    world=Image.new("RGBA",size,(0,0,0,0))
    _draw_pastoral(world,pastoral,cam,size)
    ordered=sorted(a[4],key=lambda t:(-t[0].z,t[2]))
    # BEFORE the chest plane, the authentic chest rim is the strict limiting
    # ray aperture. This preserves approved S02 camera-zero with zero leaks.
    if cam.z < host.z - 0.1:
        rear=Image.new("RGBA",size,(0,0,0,0))
        for p,_,_ in ordered:
            if p.z>host.z:
                projector._composite_quad(rear,p.rgba,projector._vertical(p),cam,size)
        opening=_screen_aperture(host,ellipse,cam,size)
        if opening is None:
            raise ValueError("Camera cannot see original physical chest")
        alpha=rear.getchannel("A")
        alpha.paste(0,(0,0),opening)
        rear.putalpha(alpha)
        world.alpha_composite(rear)
    else:
        # AFTER the throat: real rear-Z planar window geometry. Each distant
        # plane gets a different world-space hole along the same corridor.
        for p,_,_ in ordered:
            if p.z<=host.z or p.z<=cam.z+0.07:
                continue
            layer=Image.new("RGBA",size,(0,0,0,0))
            projector._composite_quad(layer,p.rgba,projector._vertical(p),cam,size)
            opening=_projected_world_hole(host,ellipse,p.z,cam,size,clearance)
            if opening is not None:
                alpha=layer.getchannel("A")
                alpha.paste(0,(0,0),opening)
                layer.putalpha(alpha)
            world.alpha_composite(layer)
    for p,_,_ in ordered:
        if p.z>host.z:
            continue
        image=_giant_hole(p.rgba,ellipse) if p.id==host.id else p.rgba
        projector._composite_quad(world,image,projector._vertical(p),cam,size)
    return world.convert("RGB")


def _film(root,fid):
    if not isinstance(fid,str) or not FLIGHT_RE.fullmatch(fid):
        raise ValueError("Invalid film ID")
    return root.resolve()/FOLDER/fid


def render_corridor_flight(root,request):
    root=root.resolve()
    fid,a,mini,ellipse,duration,fps,size,host,base,spread,clearance,end_z=_validate(root,request)
    out=_film(root,fid)
    if out.exists() or out.is_symlink():
        raise FileExistsError("Immutable physical-corridor flight exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    frames=round(duration*fps)
    source=_static_destination(mini,base,spread)
    sample_idx=sorted(set([0,round(frames*.25),round(frames*.37),
                           round(frames*.60),round(frames*.81),frames-1]))
    with tempfile.TemporaryDirectory(prefix=".physical-corridor-",dir=out.parent) as tmp:
        folder=Path(tmp)
        video=folder/"camera-flight.mp4"
        args=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
              "-f","rawvideo","-pixel_format","rgb24","-video_size",
              f"{size[0]}x{size[1]}","-framerate",str(fps),
              "-i","pipe:0","-an","-c:v","libx264","-preset","veryfast",
              "-crf","17","-tune","animation","-pix_fmt","yuv420p",
              "-movflags","+faststart",str(video)]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for i in range(frames):
                t=duration*i/(frames-1)
                cam=_camera(t,duration,end_z,host,ellipse)
                frame=_render_frame(a,source,ellipse,cam,size,host,clearance)
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
            proc.stdin=None
            _,err=proc.communicate(timeout=360)
            if proc.returncode:
                raise RuntimeError("Windows FFmpeg failed: "+err.decode(errors="replace")[-850:])
        except BaseException:
            if proc.poll() is None:
                proc.kill()
            proc.communicate()
            raise
        _probe(video,fps,size,frames)
        samples=[]
        for i in sample_idx:
            path=folder/f"preview-{i:03d}.jpg"
            subprocess.run(["ffmpeg","-hide_banner","-nostdin","-loglevel","error",
                            "-i",str(video),"-vf",f"select=eq(n\\,{i})",
                            "-vsync","0","-frames:v","1","-q:v","3",str(path)],
                           check=True,capture_output=True,timeout=50)
            raw=path.read_bytes()
            if len(raw)<500:
                raise ValueError("HD decoded frame sample is empty")
            samples.append({"index":i,"timeSeconds":round(i/fps,4),
                            "sha256":_sha(raw),"file":path.name})
        _validate(root,request)
        receipt={"schema":SCHEMA,"flightId":fid,"poseSpec":request,
                 "videoSHA256":_sha(video.read_bytes()),"frames":frames,
                 "fps":fps,"outputSize":list(size),"durationSeconds":frames/fps,
                 "relativePath":(FOLDER/fid/"camera-flight.mp4").as_posix(),
                 "samples":samples,"worldALayers":len(a[4]),"worldBLayers":len(source[4]),
                 "originalSourcesUnmodified":True,
                 "allWorldPlanesStatic":True,"animatedIris":False,
                 "noIntermediateSceneMorph":True,
                 "transparency":"PERSISTENT_CHEST_AND_DEPTH_PROJECTED_REAR_WORLD_APERTURES",
                 "physicalStoneThicknessReconstructed":False,
                 "ownerApproval":False}
        (folder/"flight-manifest.json").write_bytes(_json(receipt))
        os.replace(folder,out)
    return {"status":"WINDOWS_HD_PHYSICAL_CORRIDOR_READY_FOR_ART_REVIEW",
            "flightId":fid,"videoSHA256":receipt["videoSHA256"],
            "relativePath":receipt["relativePath"],"fps":fps,
            "frames":frames,"durationSeconds":frames/fps,
            "outputSize":list(size),"samples":samples,
            "allWorldPlanesStatic":True,"animatedIris":False,
            "sourceArtUnmodified":True,"ownerApproval":False}


def _receipt(root,fid):
    out=_film(root,fid)
    p=out/"flight-manifest.json"
    video=out/"camera-flight.mp4"
    if out.is_symlink() or p.is_symlink() or video.is_symlink():
        raise ValueError("Unsafe film receipt path")
    record=json.loads(p.read_text("utf8"))
    if record.get("schema")!=SCHEMA or record.get("flightId")!=fid:
        raise ValueError("Invalid physical-corridor receipt")
    return out,video,record


def inspect_corridor_flight(root,fid,which):
    out,video,record=_receipt(root,fid)
    if type(which) is not int or not 0<=which<len(record["samples"]):
        raise ValueError("Invalid six-sample index")
    entry=record["samples"][which]
    path=out/entry["file"]
    raw=path.read_bytes()
    if path.is_symlink() or _sha(raw)!=entry["sha256"]:
        raise ValueError("Physical corridor decoded sample changed")
    return {"status":"READY","flightId":fid,"sample":entry,
            "videoSHA256":record["videoSHA256"],"sampleMimeType":"image/jpeg",
            "sampleBase64":base64.b64encode(raw).decode("ascii")}


def verify_corridor_flight(root,fid):
    out,video,record=_receipt(root,fid)
    if _sha(video.read_bytes())!=record["videoSHA256"]:
        raise ValueError("Encoded video SHA mismatch")
    _probe(video,record["fps"],tuple(record["outputSize"]),record["frames"])
    _validate(root.resolve(),record["poseSpec"])
    for entry in record["samples"]:
        p=out/entry["file"]
        if p.is_symlink() or _sha(p.read_bytes())!=entry["sha256"]:
            raise ValueError("Decoded frame SHA mismatch")
    return {"status":"WINDOWS_HD_PHYSICAL_CORRIDOR_VERIFIED",
            "videoSHA256":record["videoSHA256"],"relativePath":record["relativePath"],
            "fps":record["fps"],"frames":record["frames"],
            "outputSize":record["outputSize"],"samplesVerified":len(record["samples"]),
            "originalSourcesUnmodified":True,"allWorldPlanesStatic":True,
            "animatedIris":False,"physicalStoneThicknessReconstructed":False}


def _media_root():
    return Path(os.getenv("MEDIA_ROOT","/app/generated"))


@router.post("/api/v1/media/multiplane-physical-corridor/render")
def physical_render(payload:dict):
    try:
        return render_corridor_flight(_media_root(),payload)
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except ValueError as e:
        raise HTTPException(status_code=422,detail=str(e)) from e


@router.get("/api/v1/media/multiplane-physical-corridor/inspect/{flight_id}/{which}")
def physical_inspect(flight_id:str,which:int):
    try:
        return inspect_corridor_flight(_media_root(),flight_id,which)
    except (ValueError,FileNotFoundError) as e:
        raise HTTPException(status_code=422,detail=str(e)) from e


@router.get("/api/v1/media/multiplane-physical-corridor/verify/{flight_id}")
def physical_verify(flight_id:str):
    try:
        return verify_corridor_flight(_media_root(),flight_id)
    except (ValueError,FileNotFoundError) as e:
        raise HTTPException(status_code=422,detail=str(e)) from e
