"""Generic, data-only PNG/SVG cutout registration at a fixed initial camera.

Uses the existing pinhole/camera-facing world XY projector; never regenerates
or extracts cutouts and never changes source artwork. One endpoint and schema
serve scenery, rocks, trees, people, and any future source cutout.
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath

from PIL import Image

from . import forest_approach_b_camera_v1 as projector
from .forest_v2_reference_alignment import _immutable
from .multiplane_free_flight import validate_drone_keyframes, drone_pose_at, camera_path_manifest
from .multiplane_layer_motion import validate_motion_tracks, motion_pose_at, moved_quad, motion_manifest

VERSION = "CONFIGURABLE_MULTIPLANE_PNG_SVG_V1"
SCENES = Path("images/scene-renders/configurable-multiplane-v1")
MAX_ASSET_BYTES = 16_000_000
MAX_CANVAS = 4096
MAX_LAYERS = 48
MAX_PIXELS_PER_SOURCE = 20_000_000
REVISION_RE = re.compile(r"scene-[a-z0-9][a-z0-9-]{1,54}$")
ID_RE = re.compile(r"[a-z][a-z0-9_-]{0,63}$")
SHA_RE = re.compile(r"[0-9a-f]{64}$")
SVG_NS = "{http://www.w3.org/2000/svg}"
XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
URL_REFERENCE = re.compile(r"url\s*\(\s*([^)]*)\)", flags=re.I)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json(data: object) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf8")


def _number(value, name: str, low: float, high: float) -> float:
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(name + " must be a finite number")
    if not low <= float(value) <= high:
        raise ValueError(name + " outside supported range")
    return float(value)


def _revision(value) -> str:
    if not isinstance(value, str) or not REVISION_RE.fullmatch(value):
        raise ValueError("Revision must use scene- followed by safe lower-case slug")
    return value


def _source(root: Path, item: dict) -> tuple[bytes, str, Path]:
    if not isinstance(item, dict) or not {"asset", "sha256"} <= set(item):
        raise ValueError("Each asset must have a relative asset and SHA256")
    name, expected = item["asset"], item["sha256"]
    if not isinstance(name, str) or not name or not isinstance(expected, str) or not SHA_RE.fullmatch(expected):
        raise ValueError("Asset name or pinned 64-digit SHA invalid")
    if "\\" in name or ":" in name or len(name) > 280:
        raise ValueError("Only relative Windows-image-library POSIX paths allowed")
    rel = PurePosixPath(name)
    if rel.is_absolute() or any(c in ("..", ".", "") for c in rel.parts):
        raise ValueError("Asset must not traverse or escape the Windows image library")
    if rel.suffix.lower() not in (".png", ".svg"):
        raise ValueError("Only PNG and SVG cutouts supported")
    images_root = (root.resolve() / "images")
    path = images_root.joinpath(*rel.parts)
    if any(part.is_symlink() for part in (images_root, *[images_root.joinpath(*rel.parts[:n]) for n in range(1,len(rel.parts)+1)])):
        raise ValueError("Symlink source paths are prohibited")
    if not path.is_file() or path.stat().st_size > MAX_ASSET_BYTES:
        raise ValueError("Source absent/oversize: " + name)
    raw = path.read_bytes()
    if _sha(raw) != expected:
        raise ValueError("Source asset checksum mismatch: " + name)
    return raw, rel.suffix.lower(), path


def _svg_safe(raw: bytes):
    """Allow self-contained vectors and embedded base64 raster images only."""
    low = raw.lower()
    if any(t in low for t in (b"<!doctype", b"<!entity", b"<![cdata[", b"<script", b"<foreignobject", b"@import", b"javascript:", b"file:")):
        raise ValueError("SVG references/scripting/doc types not permitted")
    try:
        doc = ET.fromstring(raw)
    except ET.ParseError as err:
        raise ValueError("Invalid SVG XML") from err
    if doc.tag != SVG_NS + "svg":
        raise ValueError("SVG root element required")
    for element in doc.iter():
        tag = element.tag.lower()
        if any(t in tag for t in ("script", "foreignobject", "iframe")):
            raise ValueError("Active SVG elements forbidden")
        for k,v in element.attrib.items():
            if k.lower().split("}")[-1].startswith("on"):
                raise ValueError("SVG event handlers forbidden")
            if k in ("href", XLINK_HREF) or k.lower().endswith("}href"):
                if not (v.startswith("#") or
                        (v.startswith("data:image/png;base64,") and len(v) < 5_000_000) or
                        (v.startswith("data:image/jpeg;base64,") and len(v) < 5_000_000)):
                    raise ValueError("SVG may reference only local IDs or embedded PNG/JPEG")
            for url in URL_REFERENCE.findall(v):
                if not url.strip().strip("\"'").startswith("#"):
                    raise ValueError("External SVG CSS URL blocked")
        if element.text:
            for url in URL_REFERENCE.findall(element.text):
                if not url.strip().strip("\"'").startswith("#"):
                    raise ValueError("External SVG style URL blocked")


def _image(raw: bytes, kind: str, item: dict) -> Image.Image:
    if kind == ".png":
        if item.get("rasterSize") is not None:
            raise ValueError("PNG rasterization size is intrinsic; set layer pose size")
        with Image.open(io.BytesIO(raw)) as opened:
            if opened.format != "PNG" or opened.width*opened.height > MAX_PIXELS_PER_SOURCE:
                raise ValueError("PNG source format or pixel count invalid")
            opened.load()
            return opened.convert("RGBA")
    _svg_safe(raw)
    raster = item.get("rasterSize")
    if (not isinstance(raster, list) or len(raster)!=2 or
        any(type(n) is not int or n < 1 or n > MAX_CANVAS for n in raster) or
        raster[0]*raster[1]>MAX_PIXELS_PER_SOURCE):
        raise ValueError("SVG requires rasterSize [width,height] between 1..4096")
    # CairoSVG rasterizes original vector geometry; it never substitutes art.
    # XML and URI checks above prohibit external resources/network access.
    import cairosvg
    png = cairosvg.svg2png(bytestring=raw, output_width=raster[0],
                           output_height=raster[1], unsafe=False)
    with Image.open(io.BytesIO(png)) as im:
        im.load()
        if im.size != tuple(raster):
            raise ValueError("SVG rasterization dimensions inconsistent")
        return im.convert("RGBA")


def _layer_world(item: dict, size: tuple[int,int], canvas: tuple[int,int]):
    if not isinstance(item, dict) or set(item) != {"id", "asset", "sha256", "z", "pose"} and set(item) != {"id", "asset", "sha256", "z", "pose", "rasterSize"}:
        raise ValueError("Layer schema: id, asset, sha256, z, pose; SVG adds rasterSize")
    if not isinstance(item["id"], str) or not ID_RE.fullmatch(item["id"]):
        raise ValueError("Layer id must be lower-case slug")
    z = _number(item["z"], "z", 0.25, 5000)
    pose = item["pose"]
    if not isinstance(pose, dict):
        raise ValueError("Layer pose must be an object")
    if set(pose)=={"screenX","screenY","scaleX","scaleY"}:
        sx=_number(pose["scaleX"],"scaleX",0.01,15)
        sy=_number(pose["scaleY"],"scaleY",0.01,15)
        px=_number(pose["screenX"],"screenX",-10000,10000)
        py=_number(pose["screenY"],"screenY",-10000,10000)
        pixel_w,pixel_h=size[0]*sx,size[1]*sy
        factor=z/_focal(canvas)
        x,y=(px+pixel_w/2-canvas[0]/2)*factor,(canvas[1]/2-py-pixel_h/2)*factor
        w,h=pixel_w*factor,pixel_h*factor
        origin = {"screenX":px, "screenY":py,"scaleX":sx,"scaleY":sy}
    elif set(pose)=={"x","y","width","height"}:
        x=_number(pose["x"],"x",-10000,10000)
        y=_number(pose["y"],"y",-10000,10000)
        w=_number(pose["width"],"width",0.001,10000)
        h=_number(pose["height"],"height",0.001,10000)
        origin={"x":x,"y":y,"width":w,"height":h}
    else:
        raise ValueError("Pose must be screenX/Y plus scaleX/Y OR world x/y/width/height")
    return z,x,y,w,h,origin


def _focal(canvas):
    return projector.FOCAL_REF * canvas[0] / projector.REF_W


def _spec(root: Path, payload: dict):
    if not isinstance(payload,dict) or set(payload) not in ({"revision","canvas","layers"},{"revision","canvas","layers","background"}):
        raise ValueError("Generic scene accepts only revision, canvas, layers, optional background")
    rev = _revision(payload["revision"])
    dims=payload["canvas"]
    if (not isinstance(dims,list) or len(dims)!=2 or
        any(type(v) is not int or v<64 or v>MAX_CANVAS for v in dims) or
        dims[0]*dims[1] > MAX_PIXELS_PER_SOURCE):
        raise ValueError("Canvas must be bounded [width,height]")
    size=tuple(dims)
    items=payload["layers"]
    if not isinstance(items,list) or not 1<=len(items)<=MAX_LAYERS:
        raise ValueError("Scene requires 1..48 cutouts")
    background = payload.get("background")
    base = Image.new("RGBA",size,(0,0,0,0))
    bg_info=None
    if background is not None:
        if not isinstance(background,dict) or set(background) != {"asset","sha256"}:
            raise ValueError("Background only supports pinned image asset and SHA256")
        raw,kind,_=_source(root,background)
        if kind!=".png":
            raise ValueError("Background must be an opaque PNG")
        base = _image(raw,kind,background)
        if base.size != size or base.getchannel("A").getextrema() != (255,255):
            raise ValueError("Background dimensions/opacity must match canvas")
        bg_info={"asset":background["asset"],"sha256":background["sha256"]}
    layers=[];ids=set()
    for index,item in enumerate(items):
        raw,kind,_=_source(root,item)
        rgba = _image(raw,kind,item)
        z,x,y,w,h,origin = _layer_world(item, rgba.size, size)
        if item["id"] in ids: raise ValueError("Duplicate layer ID")
        ids.add(item["id"])
        if w > 2e4 or h > 2e4: raise ValueError("Overlarge transformed cutout")
        quad=projector.Prop(item["id"],item["asset"],z,x,y,w,h,rgba)
        metadata={"id":item["id"],"asset":item["asset"],"sha256":item["sha256"],
                  "kind":kind.removeprefix(".").upper(),
                  "sourcePixels":[rgba.width,rgba.height],"z":z,
                  "worldXYZ":[x,y,z],"worldWidthHeight":[w,h],
                  "pose":origin,"originalCutoutUnmodified":True}
        layers.append((quad,metadata,index))
    return rev,size,base,bg_info,layers


def _render_scene(root: Path, payload: dict):
    rev,size,base,bg_info,layers=_spec(root,payload)
    ordered=sorted(layers,key=lambda pair:(-pair[0].z,pair[2]))
    cam=projector.Camera(0.,0.,0.)
    for prop,_,_ in ordered:
        projector._composite_quad(base,prop.rgba,projector._vertical(prop),cam,size)
    return rev,base,bg_info,[meta for _,meta,_ in ordered]


def render(root: Path, payload: dict):
    root=root.resolve()
    revision,image,background,world = _render_scene(root,payload)
    out=root/SCENES/revision
    buf=io.BytesIO()
    image.save(buf,format="PNG",optimize=True)
    png=buf.getvalue()
    _immutable(out/"opening.png",png)
    record={"schema":VERSION,"revision":revision,"canvas":payload["canvas"],
            "cameraXYZ":[0,0,0],"cameraRotationDegrees":[0,0,0],
            "projection":"EXISTING_PINHOLE_WORLD_XY_QUADS",
            "background":background,"layers":world,"layerCount":len(world),
            "poseSpec":payload,"outputSHA256":_sha(png),
            "originalSourcesUnchanged":True,"artisticApproved":False}
    _immutable(out/"world-scene.json",_json(record))
    return {"status":"GENERIC_MULTIPLANE_READY_FOR_ART_REVIEW",
            "revision":revision,"layers":len(world),"outputSHA256":_sha(png),
            "relativeFolder":(SCENES/revision).as_posix(),
            "worldLayers":world,"background":background,
            "noDeploymentNeededForNextPose":True,"artisticApproved":False}


def _receipt(root: Path, revision: str):
    revision = _revision(revision)
    target=root.resolve()/SCENES/revision
    info=json.loads((target/"world-scene.json").read_text("utf8"))
    if info.get("schema")!=VERSION or info.get("revision")!=revision:
        raise ValueError("Generic scene receipt is not valid")
    path=target/"opening.png"
    if path.is_symlink() or _sha(path.read_bytes()) != info["outputSHA256"]:
        raise ValueError("Rendered image was modified since receipt")
    return info,path


def inspect(root: Path, revision: str):
    info,path=_receipt(root,revision)
    with Image.open(path) as image:
        display=image.convert("RGB")
        display.thumbnail((1000,564),Image.Resampling.LANCZOS)
        jpeg=io.BytesIO()
        display.save(jpeg,format="JPEG",quality=59,optimize=True)
    return {"status":"READY","revision":revision,"layers":info["layerCount"],
            "outputSHA256":info["outputSHA256"],
            "relativeFolder":(SCENES/revision).as_posix(),
            "worldLayers":info["layers"],
            "sampleBase64":base64.b64encode(jpeg.getvalue()).decode("ascii"),
            "sampleMimeType":"image/jpeg","artisticApproved":False}


def verify(root: Path, revision: str):
    info,path=_receipt(root,revision)
    rev,image,bg,world=_render_scene(root.resolve(),info["poseSpec"])
    b=io.BytesIO()
    image.save(b,format="PNG",optimize=True)
    if (rev != revision or world != info["layers"] or bg != info["background"]
            or _sha(b.getvalue()) != info["outputSHA256"]):
        raise ValueError("Source-verified scene replay failed")
    return {"status":"GENERIC_MULTIPLANE_REPLAY_VERIFIED",
            "revision":revision,"layers":len(world),
            "outputSHA256":info["outputSHA256"],"worldLayers":world,
            "noDeploymentNeededForNextPose":True,"artisticApproved":False}


# One reusable forward-camera movie path for ANY existing generic PNG/SVG scene.
# This shares exact source loader/quad math with the still endpoint and borrows
# the proven Windows-only FFmpeg workflow from forest_approach_b_camera_v1.
import os as _os
import subprocess as _subprocess
import tempfile as _tempfile

FLIGHTS = Path("videos/configurable-multiplane-v1")
FLIGHT_FRAMES = Path("images/scene-renders/configurable-multiplane-v1/camera-previews")
FLIGHT_SCHEMA = "CONFIGURABLE_MULTIPLANE_CAMERA_ONLY_MP4_V1"
FLIGHT_SCHEMA_ANIMATED = "CONFIGURABLE_MULTIPLANE_CAMERA_AND_LAYERS_MP4_V2"
FLIGHT_RE = re.compile(r"flight-[a-z0-9][a-z0-9-]{1,54}$")


def _flight_request(request):
    if not isinstance(request, dict) or set(request) != {"flightId", "scene", "flight"}:
        raise ValueError("Expected flightId, original scene JSON, and flight settings")
    flight_id = request["flightId"]
    if not isinstance(flight_id, str) or not FLIGHT_RE.fullmatch(flight_id):
        raise ValueError("Invalid immutable flight ID")
    flight=request["flight"]
    legacy_keys={"durationSeconds","fps","outputSize","startCameraXYZ","endCameraXYZ"}
    drone_keys={"durationSeconds","fps","outputSize","keyframes"}
    animated_keys=drone_keys|{"layerAnimations"}
    if not isinstance(flight,dict) or set(flight) not in (legacy_keys,drone_keys,animated_keys):
        raise ValueError("Flight requires legacy endpoints, generic camera keyframes, or keyframes with layerAnimations")
    duration = _number(flight["durationSeconds"],"durationSeconds",2,18)
    fps = flight["fps"]
    if type(fps) is not int or not 8<=fps<=24:
        raise ValueError("Expected 8..24 FPS")
    size = flight["outputSize"]
    if not isinstance(size,list) or len(size)!=2 or any(type(x) is not int or x<320 or x>1280 for x in size):
        raise ValueError("Flight outputSize is two integer dimensions [320..1280]")
    if size[0]*size[1]>1280*720 or any(x%2 for x in size):
        raise ValueError("Only H264-safe even-sized <=720p previews allowed")
    if round(duration*fps)>288:
        raise ValueError("Max 288 video frames per preview")
    if "keyframes" in flight:
        # Fully authored ANY-direction camera route. No forest-specific Z38,
        # no mandatory forward Z, no forced camera-0 start or XY corridor.
        keys=validate_drone_keyframes(flight["keyframes"],duration)
        start,end=list(keys[0].values[:3]),list(keys[-1].values[:3])
        return flight_id,flight,duration,fps,tuple(size),start,end
    endpoints=[]
    for key in ("startCameraXYZ","endCameraXYZ"):
        xyz=flight[key]
        if not isinstance(xyz,list) or len(xyz)!=3:
            raise ValueError("Camera endpoint must be XYZ triples")
        endpoints.append([_number(v,key,-1000,1000) for v in xyz])
    start,end=endpoints
    if start != [0.,0.,0.] or not (38.1 <= end[2] <= 70 and end[2]>start[2]):
        raise ValueError("Start at camera zero; end beyond forest mountain plane Z38")
    if abs(end[0])>10 or abs(end[1])>10:
        raise ValueError("Camera X/Y steering outside bounded corridor")
    return flight_id,flight,duration,fps,tuple(size),start,end


def _camera_flight_at(i, frames, start, end):
    # Smooth monotonic physical camera motion, no per-layer animation.
    u=i/(frames-1)
    smooth=u*u*(3-2*u)
    xyz=[start[k]+(end[k]-start[k])*smooth for k in range(3)]
    return projector.Camera(xyz[0],xyz[1],xyz[2])


def _flight_frame(prepared, cam, output_size, motion_tracks=None, seconds=0.0):
    props=prepared[4]
    out=Image.new("RGBA",output_size,(0,0,0,0))
    # Camera and object motion are independent. Static layers keep the exact
    # original source bytes and projected geometry; animated layers only alter
    # world-space quad vertices, preserving native image-alpha transparency.
    bg=prepared[2]
    if bg.getchannel("A").getextrema() == (255,255):
        sky=bg.resize(output_size,Image.Resampling.BILINEAR)
        out.alpha_composite(sky)
    ordered=[]
    for prop,_,index in props:
        quad=projector._vertical(prop)
        track=(motion_tracks or {}).get(prop.id)
        if track:
            quad=moved_quad(quad,motion_pose_at(track,seconds),track.pivot)
        ordered.append((quad[0][2],index,prop,quad))
    for _,_,prop,quad in sorted(ordered,key=lambda e:(-e[0],e[1])):
        projector._composite_quad(out,prop.rgba,quad,cam,output_size)
    return out.convert("RGB")


def _flight_root(root,flight_id):
    if not isinstance(flight_id,str) or not FLIGHT_RE.fullmatch(flight_id):
        raise ValueError("Invalid flight id")
    return root.resolve()/FLIGHTS/flight_id


def render_camera_flight(root: Path, request: dict):
    flight_id, settings,duration,fps,out_size,start,end=_flight_request(request)
    root=root.resolve()
    prepared=_spec(root,request["scene"])
    scene_revision=prepared[0]
    canvas=prepared[1]
    if abs(canvas[0]/canvas[1]-out_size[0]/out_size[1])>0.007:
        raise ValueError("Output aspect ratio must match existing scene canvas")
    drone_mode="keyframes" in settings
    drone_keys=(validate_drone_keyframes(settings["keyframes"],duration)
                if drone_mode else None)
    ids={x[0].id:x[0].z for x in prepared[4]}
    tracks=(validate_motion_tracks(settings["layerAnimations"],duration,ids.keys())
            if "layerAnimations" in settings else ())
    motion_by_id={track.layer_id:track for track in tracks}
    # Old approved V1 flight remains exact; generic timed flight has no
    # "mountains" name/depth constraint and can translate in any direction.
    if not drone_mode and ids.get("mountains") != 38:
        raise ValueError("Mountain target Z38 must be present; never substitute backdrop")
    out=_flight_root(root,flight_id)
    video=out/"camera-flight.mp4"
    receipt=out/"flight-manifest.json"
    if out.exists() or video.is_symlink() or receipt.is_symlink():
        raise FileExistsError("Immutable flight ID exists; choose another flightId")
    out.parent.mkdir(parents=True,exist_ok=True)
    frames=round(duration*fps)
    indices=sorted(set([0,frames//5,2*frames//5,3*frames//5,4*frames//5,frames-1]))
    saved=[]
    with _tempfile.TemporaryDirectory(prefix=".camera-flight-",dir=out.parent) as td:
        staged=Path(td)/"camera-flight.mp4"
        cmd=["ffmpeg","-hide_banner","-nostdin","-loglevel","error","-y",
             "-f","rawvideo","-pixel_format","rgb24","-video_size",
             f"{out_size[0]}x{out_size[1]}","-framerate",str(fps),
             "-i","pipe:0","-an","-c:v","libx264","-preset","ultrafast",
             "-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",str(staged)]
        proc=_subprocess.Popen(cmd,stdin=_subprocess.PIPE,stderr=_subprocess.PIPE)
        try:
            for i in range(frames):
                if drone_mode:
                    # Sampling normalized to the authored duration includes the
                    # exact final endpoint in the last encoded frame.
                    state=drone_pose_at(drone_keys,duration*i/(frames-1))
                    cam=projector.Camera(state.x,state.y,state.z,
                                         state.yaw,state.pitch_down,state.roll)
                else:
                    cam=_camera_flight_at(i,frames,start,end)
                image=_flight_frame(prepared,cam,out_size,motion_by_id,
                                    duration*i/(frames-1))
                if i in indices:
                    raw=io.BytesIO()
                    image.save(raw,format="JPEG",quality=76,optimize=True)
                    saved.append((i,cam,raw.getvalue()))
                assert proc.stdin is not None
                proc.stdin.write(image.tobytes())
            proc.stdin.close();proc.stdin=None
            _,err=proc.communicate(timeout=240)
            if proc.returncode:
                raise RuntimeError("FFmpeg failed: "+err.decode(errors="replace")[-900:])
        except Exception:
            if proc.poll() is None:proc.kill()
            proc.communicate()
            raise
        probe=_subprocess.run(["ffprobe","-v","error","-show_entries",
                "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration",
                "-of","json",str(staged)],capture_output=True,text=True,timeout=40,check=True)
        evidence=json.loads(probe.stdout)
        streams=evidence.get("streams",[])
        if len(streams)!=1 or streams[0].get("codec_name")!="h264":
            raise ValueError("Expected exactly one H264 video stream")
        if (streams[0]["width"],streams[0]["height"])!=out_size:
            raise ValueError("Wrong Windows encoded image dimensions")
        if abs(float(evidence["format"]["duration"])-frames/fps)>0.09:
            raise ValueError("Video duration does not equal encoded frames / fps")
        # Original source files are rechecked after encoding; no art mutations.
        checked=_spec(root,request["scene"])
        if [(a.id,a.x,a.y,a.z,a.width,a.height) for a,_,_ in prepared[4]] != [(a.id,a.x,a.y,a.z,a.width,a.height) for a,_,_ in checked[4]]:
            raise ValueError("Source world changed during encode")
        preview_root=root/FLIGHT_FRAMES/flight_id
        preview_info=[]
        for i,cam,jpg in saved:
            name=f"preview-{i:03d}.jpg"
            _immutable(preview_root/name,jpg)
            preview_info.append({"index":i,"timeSeconds":round(i/fps,4),
                "cameraXYZ":[cam.x,cam.y,cam.z],
                "cameraRotationDegrees":[cam.yaw,cam.pitch_down,cam.roll],
                "file":name,"sha256":_sha(jpg)})
        digest=_sha(staged.read_bytes())
        path_manifest=(camera_path_manifest(drone_keys) if drone_mode
                       else {"start":start,"end":end,"easing":"smoothstep"})
        if tracks:
            path_manifest["sceneObjectsFixed"]=False
        record={"schema":(FLIGHT_SCHEMA_ANIMATED if tracks else FLIGHT_SCHEMA),
                "flightId":flight_id,
            "sceneRevision":scene_revision,"scene":request["scene"],
            "sceneOriginalLayerHashes":[{"id":p.id,"sha256":m["sha256"],"z":p.z} for p,m,_ in prepared[4]],
            "cameraOnly":not bool(tracks),"allWorldPlanesFixed":not bool(tracks),
            "cameraPath":path_manifest,
            "layerAnimations":motion_manifest(tracks) if tracks else [],
            "durationSeconds":frames/fps,"fps":fps,"frames":frames,
            "outputSize":list(out_size),"videoSHA256":digest,
            "relativePath":str((FLIGHTS/flight_id/"camera-flight.mp4")).replace("\\","/"),
            "previewRelativeFolder":str(FLIGHT_FRAMES/flight_id).replace("\\","/"),
            "sampledFrames":preview_info,
            "mountainPlaneZ":(None if drone_mode else 38),
            "endBehindMountain":(False if drone_mode else end[2]>38),
            "originalCutoutsUnmodified":True,"ownerApproval":False}
        _immutable(out/"flight-manifest.json",_json(record))
        _os.replace(staged,video)
    return {"status":("WINDOWS_ANIMATED_MULTIPLANE_READY_FOR_REVIEW" if tracks
                       else "WINDOWS_CAMERA_FLIGHT_READY_FOR_REVIEW"),
            "relativePath":record["relativePath"],"videoSHA256":digest,
            "durationSeconds":frames/fps,"fps":fps,"frames":frames,
            "width":out_size[0],"height":out_size[1],
            "cameraStartXYZ":start,"cameraEndXYZ":end,
            "mountainZ":(None if drone_mode else 38),
            "endBehindMountain":(False if drone_mode else True),
            "cameraPath":record["cameraPath"],
            "sampledFrames":preview_info,
            "layerAnimations":record["layerAnimations"],
            "noNewArt":True,"cameraOnly":not bool(tracks),
            "ownerApproval":False}


def inspect_camera_flight(root: Path, flight_id: str, which: int):
    out=_flight_root(root,flight_id)
    record=json.loads((out/"flight-manifest.json").read_text("utf8"))
    if record.get("schema") not in (FLIGHT_SCHEMA,FLIGHT_SCHEMA_ANIMATED) or record.get("flightId")!=flight_id:
        raise ValueError("Wrong flight manifest")
    if type(which) is not int or which<0 or which>=len(record["sampledFrames"]):
        raise ValueError("Invalid saved flight preview index")
    item=record["sampledFrames"][which]
    file=root.resolve()/FLIGHT_FRAMES/flight_id/item["file"]
    content=file.read_bytes()
    if file.is_symlink() or _sha(content)!=item["sha256"]:
        raise ValueError("Window flight preview image changed")
    return {"status":"READY","flightId":flight_id,"sample":item,
            "videoSHA256":record["videoSHA256"],
            "sampleBase64":base64.b64encode(content).decode("ascii"),
            "sampleMimeType":"image/jpeg"}


def verify_camera_flight(root: Path, flight_id: str):
    root=root.resolve()
    out=_flight_root(root,flight_id)
    record=json.loads((out/"flight-manifest.json").read_text("utf8"))
    if record.get("schema") not in (FLIGHT_SCHEMA,FLIGHT_SCHEMA_ANIMATED) or record.get("flightId")!=flight_id:
        raise ValueError("Wrong version or flight")
    path=out/"camera-flight.mp4"
    if path.is_symlink() or _sha(path.read_bytes())!=record["videoSHA256"]:
        raise ValueError("Encoded MP4 checksum mismatch")
    probe=_subprocess.run(["ffprobe","-v","error",
        "-show_entries","stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration",
        "-of","json",str(path)],capture_output=True,text=True,timeout=40,check=True)
    details=json.loads(probe.stdout)
    stream=details["streams"][0]
    if (stream["codec_name"],stream["width"],stream["height"]) != ("h264",*record["outputSize"]):
        raise ValueError("FFprobe codec and dimensions differ")
    if abs(float(details["format"]["duration"])-record["durationSeconds"])>0.09:
        raise ValueError("FFprobe duration mismatch")
    current=_spec(root,record["scene"])
    by_id={p.id:(meta["sha256"],p.z) for p,meta,_ in current[4]}
    if by_id!={m["id"]:(m["sha256"],m["z"]) for m in record["sceneOriginalLayerHashes"]}:
        raise ValueError("Original static world source hashes/depths differ")
    if record["schema"]==FLIGHT_SCHEMA_ANIMATED:
        tracks=validate_motion_tracks(record["layerAnimations"],
                                      record["durationSeconds"],by_id.keys())
        if motion_manifest(tracks)!=record["layerAnimations"] or record["cameraOnly"]:
            raise ValueError("Animated motion track receipt invalid")
    for item in record["sampledFrames"]:
        image=root/FLIGHT_FRAMES/flight_id/item["file"]
        if image.is_symlink() or _sha(image.read_bytes())!=item["sha256"]:
            raise ValueError("Preview frame altered")
    return {"status":"WINDOWS_CAMERA_FLIGHT_VERIFIED",
            "videoSHA256":record["videoSHA256"],
            "relativePath":record["relativePath"],
            "durationSeconds":record["durationSeconds"],
            "fps":record["fps"],"frames":record["frames"],
            "cameraPath":record["cameraPath"],
            "endBehindMountain":record["endBehindMountain"],
            "sampledFramesVerified":len(record["sampledFrames"]),
            "worldImmutable":True,"cameraOnly":record["cameraOnly"],
            "layerAnimations":record.get("layerAnimations",[])}
