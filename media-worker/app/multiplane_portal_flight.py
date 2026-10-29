"""Generic HD camera approach and image-source-preserving projected portal reveal.

The camera flies through original World A planes up to a source-detail-safe
range, then expands a projected aperture while native World B cutouts smoothly
unfold from the previously approved portal-opening registration. This is an
editorial continuous reveal, NOT a physically reconstructed 3D backside.

Uses registered SHA-locked full-resolution cutouts every frame; never scales a
previous video, low-res preview, or precomposited 100-pixel portal snapshot.
"""
from __future__ import annotations

from dataclasses import replace
import base64
import io
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from . import forest_approach_b_camera_v1 as projector
from .multiplane_portal_scene import _validated, _screen_aperture, render_portal_frame
from .multiplane_scene_config import FLIGHTS, FLIGHT_RE, _sha, _json, _immutable, _spec

router = APIRouter()
SCHEMA = "SHA_PINNED_HD_MULTIPLANE_PROJECTED_PORTAL_CAMERA_V1"
FOLDER = FLIGHTS / "projected-portals"


def _number(value, name, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"{name} outside supported finite range")
    return float(value)


def _validate(root: Path, payload: dict):
    if not isinstance(payload, dict) or set(payload) != {"flightId", "portalScene", "destinationFull", "flight"}:
        raise ValueError("Expected flightId, portalScene, destinationFull, flight")
    fid = payload["flightId"]
    if not isinstance(fid, str) or not FLIGHT_RE.fullmatch(fid):
        raise ValueError("Unsafe flight ID")
    _, a, mini, aperture = _validated(root, payload["portalScene"])
    full = _spec(root, payload["destinationFull"])
    if a[1] != mini[1] or mini[1] != full[1]:
        raise ValueError("World aspect/canvas mismatch")
    ids_mini = {p.id:(p,m) for p,m,_ in mini[4]}
    ids_full = {p.id:(p,m) for p,m,_ in full[4]}
    if set(ids_mini) != set(ids_full) or len(ids_mini) < 2:
        raise ValueError("Miniature portal and full destination need exactly matching original assets")
    for id_, (p,m) in ids_mini.items():
        q, n=ids_full[id_]
        if m["sha256"] != n["sha256"] or p.z != q.z:
            raise ValueError("Unpinned destination asset replacement or incorrect Z")
    f=payload["flight"]
    if not isinstance(f, dict) or set(f) != {
        "durationSeconds","fps","outputSize","approachEndXYZ",
        "portalExpandStartSeconds","portalExpandEndSeconds","destinationEndXYZ"
    }:
        raise ValueError("Flight requires bounded camera and portal expansion fields")
    dur = _number(f["durationSeconds"], "duration", 5.0, 12.0)
    fps=f["fps"]
    if type(fps) is not int or not 12 <= fps <= 24 or dur*fps > 240:
        raise ValueError("FPS/frame count outside HD render budget")
    size=f["outputSize"]
    if not isinstance(size,list) or len(size)!=2 or size not in ([1920,1080],[1600,900],[1280,720]):
        raise ValueError("HD frame must be [1920,1080] or [1600,900], with 720p test fallback")
    # Existing historical 1672x941 art is effectively 16:9 with a 1px
    # rounding difference; projected output frames use a 16:9 canvas.
    if abs(a[1][0]/a[1][1]-size[0]/size[1])>0.007:
        raise ValueError("Output and original scene aspect mismatch")
    start = _number(f["portalExpandStartSeconds"],"expand start",2.0,dur-1.5)
    end = _number(f["portalExpandEndSeconds"],"expand end",start+0.8,dur-0.3)
    xyz=f["approachEndXYZ"]
    if not isinstance(xyz,list) or len(xyz)!=3:
        raise ValueError("Approach XYZ required")
    x,y,z=(_number(v,"approach XYZ",-20,20) for v in xyz)
    host=next(p for p,_,_ in a[4] if p.id==aperture.layer_id)
    if z<0 or z>host.z*0.43:
        raise ValueError("Approach cannot cross the host or enlarge it beyond source-detail-safe zoom")
    v=f["destinationEndXYZ"]
    if not isinstance(v,list) or len(v)!=3:
        raise ValueError("Destination XYZ required")
    bx,by,bz=(_number(x,"destination XYZ",-6,6) for x in v)
    if bz<0 or bz>5.0:
        raise ValueError("Keep destination travel in bounded camera range")
    return fid,a,mini,full,aperture,dur,fps,tuple(size),(x,y,z),(bx,by,bz),start,end


def _ease(u):
    q=max(0.,min(1.,u))
    return q*q*(3.0-2.0*q)


def _camera(t, end_time, target):
    q=_ease(t/end_time)
    # Subtle curved, low-altitude drone approach; gentle starting drift is
    # reversible and leaves frame zero exactly unchanged.
    return projector.Camera(target[0]*q-0.11*math.sin(math.pi*q),
                            target[1]*q+0.05*math.sin(math.pi*q),
                            target[2]*q, 0., 0., 0.)


def _tracked_mini(mini,a,aperture,cam):
    """Pin the tiny world to the MOVING projected host aperture.

    Without this adjustment World B remains at its frame-zero XY even as the
    real chest window pans under the moving camera, showing only empty sky.
    Every layer is shifted at its OWN z distance using inverse pinhole math,
    so the original asset image, scale, relative arrangement, z and alpha
    remain unchanged.
    """
    host=next(p for p,_,_ in a[4] if p.id==aperture.layer_id)
    source=_screen_aperture(host,aperture,projector.Camera(0.,0.,0.),a[1])
    projected=_screen_aperture(host,aperture,cam,a[1])
    if source is None or projected is None:
        raise ValueError("Aperture leaves valid projected camera view")
    sx,sy,_=_aperture_center(source)
    tx,ty,_=_aperture_center(projected)
    dx,dy=tx-sx,ty-sy
    focal=projector._focal(a[1])
    moved=[]
    for p,meta,index in mini[4]:
        if p.id=="sky":
            v=p
        else:
            v=replace(p,x=p.x+dx*p.z/focal,
                      y=p.y-dy*p.z/focal)
        moved.append((v,meta,index))
    return (mini[0],mini[1],mini[2],mini[3],moved)


def _destination(mini,full,mix):
    """Reconstruct at source resolution, never upscale a tiny portal bitmap."""
    fmap={p.id:p for p,_,_ in full[4]}
    props=[]
    for p,meta,i in mini[4]:
        target=fmap[p.id]
        if p.id=="sky":
            # Preserve original full-size sky backing throughout first view.
            new=p
        else:
            k=mix
            new=replace(p,
                x=p.x+(target.x-p.x)*k, y=p.y+(target.y-p.y)*k,
                width=p.width+(target.width-p.width)*k,
                height=p.height+(target.height-p.height)*k)
        props.append((new,meta,i))
    return (mini[0],mini[1],mini[2],mini[3],props)


def _draw_destination(prepared, cam, size):
    out=Image.new("RGBA",size,(0,0,0,0))
    bg=prepared[2]
    if bg.getchannel("A").getextrema()==(255,255):
        out.alpha_composite(bg.resize(size,Image.Resampling.LANCZOS))
    for prop,_,_ in sorted(prepared[4],key=lambda a:(-a[0].z,a[2])):
        projector._composite_quad(out,prop.rgba,projector._vertical(prop),cam,size)
    return out


def _aperture_center(mask):
    box=mask.getbbox()
    if box is None:
        raise ValueError("Portal invisible before reveal")
    return ((box[0]+box[2])/2,(box[1]+box[3])/2,
            max(box[2]-box[0],box[3]-box[1])/2)


def _expanded_mask(size,original,ease):
    cx,cy,r=_aperture_center(original)
    if ease<=0:
        return original
    # Accelerating iris from actual projected chest location. Reveals *full
    # native source art* rather than upscaling the tiny approved preview.
    radius=r+(math.hypot(size[0],size[1])+r)*(ease**5)
    mask=Image.new("L",size,0)
    ImageDraw.Draw(mask).ellipse((int(cx-radius),int(cy-radius),
                                 int(cx+radius),int(cy+radius)),fill=255)
    return mask


def _render_frame(a,mini,full,aperture,t,approach,arrival,start,end,size):
    cam_a=_camera(min(t,start),start,approach)
    aligned_mini=_tracked_mini(mini,a,aperture,cam_a)
    if t<start:
        # Existing source-verified projected aperture remains exact at frame0.
        frame=render_portal_frame(a,aligned_mini,aperture,cam_a,output_size=size)
        return frame.convert("RGB")

    progress=_ease((t-start)/(end-start))
    cam_b=projector.Camera(arrival[0]*_ease((t-start)/(end-start+1.0)),
                           arrival[1]*_ease((t-start)/(end-start+1.0)),
                           arrival[2]*_ease((t-start)/(end-start+1.0)))
    reg=_destination(aligned_mini,full,progress)
    target=_draw_destination(reg,cam_b,size)
    if progress>=1.0:
        return target.convert("RGB")

    # This base stays at bounded magnification. The actual iris grows to
    # screen fill, but A artwork never gets enlarged to arbitrary sizes.
    base=render_portal_frame(a,aligned_mini,aperture,cam_a,output_size=size)
    host=next(p for p,_,_ in a[4] if p.id==aperture.layer_id)
    projected=_screen_aperture(host,aperture,cam_a,size)
    if projected is None:
        raise ValueError("Camera invalid at physical aperture")
    # During iris opening, the target forest's original registered art smoothly
    # expands from the tiny portal to its own natural full opening image.
    mask=_expanded_mask(size,projected,progress)
    base.paste(target,(0,0),mask)
    return base.convert("RGB")


def _probe(movie, fps, size, frames):
    p=subprocess.run(["ffprobe","-v","error","-show_entries",
        "stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate:format=duration",
        "-of","json",str(movie)],capture_output=True,text=True,timeout=40,check=True)
    obj=json.loads(p.stdout)
    streams=obj.get("streams",[])
    if (len(streams)!=1 or streams[0].get("codec_type")!="video"
        or streams[0].get("codec_name")!="h264"
        or [streams[0].get("width"),streams[0].get("height")]!=list(size)
        or int(streams[0].get("nb_frames",0))!=frames
        or abs(float(obj["format"]["duration"])-frames/fps)>.09):
        raise ValueError("Independently probed encoded HD video failed invariants")
    return obj


def _film_dir(root,fid):
    if not isinstance(fid,str) or not FLIGHT_RE.fullmatch(fid):
        raise ValueError("Unsafe flight ID")
    return root.resolve()/FOLDER/fid


def render_portal_flight(root:Path,payload:dict):
    root=root.resolve()
    fid,a,mini,full,aperture,dur,fps,size,approach,arrival,start,end=_validate(root,payload)
    out=_film_dir(root,fid)
    if out.exists() or out.is_symlink():
        raise FileExistsError("Immutable projected portal flight already exists")
    out.parent.mkdir(parents=True,exist_ok=True)
    frames=round(dur*fps)
    samples=sorted(set([0,frames//4,max(0,round(start*fps)-1),
                        round((start+end)*fps/2),min(frames-1,round(end*fps)),
                        frames-1]))
    with tempfile.TemporaryDirectory(prefix=".hd-portal-flight-",dir=out.parent) as td:
        tmp=Path(td)
        movie=tmp/"camera-flight.mp4"
        cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
             "-f","rawvideo","-pixel_format","rgb24","-video_size",
             f"{size[0]}x{size[1]}","-framerate",str(fps),"-i","pipe:0",
             "-an","-c:v","libx264","-preset","veryfast","-crf","17",
             "-tune","animation","-pix_fmt","yuv420p","-movflags","+faststart",str(movie)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            for i in range(frames):
                t=dur*i/(frames-1)
                frame=_render_frame(a,mini,full,aperture,t,approach,arrival,start,end,size)
                assert proc.stdin is not None
                proc.stdin.write(frame.tobytes())
            proc.stdin.close()
            proc.stdin=None
            _,err=proc.communicate(timeout=360)
            if proc.returncode:
                raise RuntimeError("Windows HD FFmpeg failed: "+err.decode(errors="replace")[-800:])
        except Exception:
            if proc.poll() is None:
                proc.kill()
            proc.communicate()
            raise
        _probe(movie,fps,size,frames)
        preview=[]
        for index in samples:
            name=f"preview-{index:03d}.jpg"
            file=tmp/name
            filt=f"select=eq(n\\,{index})"
            subprocess.run(["ffmpeg","-hide_banner","-nostdin","-loglevel","error",
                            "-i",str(movie),"-vf",filt,"-vsync","0",
                            "-frames:v","1","-q:v","3",str(file)],
                            check=True,capture_output=True,timeout=45)
            raw=file.read_bytes()
            if len(raw)<500:
                raise ValueError("Decoded HD frame preview is empty")
            preview.append({"index":index,"timeSeconds":round(index/fps,4),
                            "file":name,"sha256":_sha(raw)})
        # Revalidate all original high-resolution sources after encode.
        _validate(root,payload)
        receipt={"schema":SCHEMA,"flightId":fid,"poseSpec":payload,
                 "videoSHA256":_sha(movie.read_bytes()),"fps":fps,"frames":frames,
                 "durationSeconds":frames/fps,"outputSize":list(size),
                 "relativePath":(FOLDER/fid/"camera-flight.mp4").as_posix(),
                 "sampledFrames":preview,"worldASourceCount":len(a[4]),
                 "worldBSourceCount":len(full[4]),
                 "fullSourceCutoutsEveryFrame":True,"videoUpscaleUsed":False,
                 "sourceArtUnmodified":True,
                 "physicalPortalTraversalProven":False,
                 "transitionType":"PROJECTED_CHEST_IRIS_SOURCE_RESOLUTION_REVEAL",
                 "ownerApproval":False}
        (tmp/"flight-manifest.json").write_bytes(_json(receipt))
        os.replace(tmp,out)
    return {"status":"WINDOWS_HD_PROJECTED_PORTAL_FLIGHT_READY_FOR_REVIEW",
            "flightId":fid,"relativePath":receipt["relativePath"],
            "videoSHA256":receipt["videoSHA256"],"width":size[0],
            "height":size[1],"fps":fps,"frames":frames,
            "durationSeconds":frames/fps,"sampledFrames":preview,
            "originalSourceArtUnmodified":True,"physicalPortalTraversalProven":False,
            "videoUpscaleUsed":False,"ownerApproval":False}


def _receipt(root,fid):
    folder=_film_dir(root,fid)
    path=folder/"flight-manifest.json"
    movie=folder/"camera-flight.mp4"
    if folder.is_symlink() or path.is_symlink() or movie.is_symlink():
        raise ValueError("Unsafe existing HD flight path")
    j=json.loads(path.read_text("utf8"))
    if j.get("schema")!=SCHEMA or j.get("flightId")!=fid:
        raise ValueError("Unexpected HD flight schema")
    return folder,movie,j


def inspect_portal_flight(root,fid,which):
    folder,movie,j=_receipt(root,fid)
    if type(which) is not int or not 0<=which<len(j["sampledFrames"]):
        raise ValueError("Invalid sampled frame index")
    s=j["sampledFrames"][which]
    file=folder/s["file"]
    raw=file.read_bytes()
    if file.is_symlink() or _sha(raw)!=s["sha256"]:
        raise ValueError("Sampled JPEG checksum mismatch")
    return {"status":"READY","flightId":fid,"sample":s,
            "videoSHA256":j["videoSHA256"],
            "sampleBase64":base64.b64encode(raw).decode("ascii"),
            "sampleMimeType":"image/jpeg"}


def verify_portal_flight(root,fid):
    folder,movie,j=_receipt(root,fid)
    if _sha(movie.read_bytes())!=j["videoSHA256"]:
        raise ValueError("HD output video SHA mismatch")
    _probe(movie,j["fps"],j["outputSize"],j["frames"])
    _validate(root.resolve(),j["poseSpec"])
    for s in j["sampledFrames"]:
        file=folder/s["file"]
        if file.is_symlink() or _sha(file.read_bytes())!=s["sha256"]:
            raise ValueError("Decoded frame checksum mismatch")
    return {"status":"WINDOWS_HD_PROJECTED_PORTAL_FLIGHT_VERIFIED",
            "flightId":fid,"videoSHA256":j["videoSHA256"],
            "relativePath":j["relativePath"],"fps":j["fps"],
            "frames":j["frames"],"durationSeconds":j["durationSeconds"],
            "outputSize":j["outputSize"],"decodedSamplesVerified":len(j["sampledFrames"]),
            "originalCutoutsUnmodified":True,"fullSourceCutoutsEveryFrame":True,
            "videoUpscaleUsed":False,"physicalPortalTraversalProven":False}


def _media_root():
    return Path(os.getenv("MEDIA_ROOT","/app/generated"))


@router.post("/api/v1/media/multiplane-portal-flight/render")
def portal_flight_render(payload:dict):
    try:
        return render_portal_flight(_media_root(),payload)
    except FileExistsError as e:
        raise HTTPException(status_code=409,detail=str(e)) from e
    except ValueError as e:
        raise HTTPException(status_code=422,detail=str(e)) from e


@router.get("/api/v1/media/multiplane-portal-flight/inspect/{flight_id}/{which}")
def portal_flight_inspect(flight_id:str,which:int):
    try:
        return inspect_portal_flight(_media_root(),flight_id,which)
    except (FileNotFoundError,ValueError) as e:
        raise HTTPException(status_code=422,detail=str(e)) from e


@router.get("/api/v1/media/multiplane-portal-flight/verify/{flight_id}")
def portal_flight_verify(flight_id:str):
    try:
        return verify_portal_flight(_media_root(),flight_id)
    except (FileNotFoundError,ValueError) as e:
        raise HTTPException(status_code=422,detail=str(e)) from e
