"""Coherent fixed-world cartoon forest r5, Windows-media-worker-only renderer.

All sprite roots, terrain features, paths and mountain silhouettes are authored in
one XYZ coordinate system; projection depends only on one continuous camera pose.
No bob, drift, per-object move, independent scale animation or frame-fixed ground.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw

from .cartoon_forest_multilevel import ATLAS_SHA, BUNDLED, load_assets, register_assets, sha

router = APIRouter()
NAME = "cartoon-forest-forward-z-coherent-world-windows-r5.mp4"
FORMAT = "CARTOON_FOREST_COHERENT_FIXED_WORLD_R5"
W, H, FPS, SECONDS = 1280, 720, 24, 10.0
FOCAL = 745.0
HORIZON = 275.0
GATE_Z = 13.10
END_Z = 16.10
SKY = (194, 224, 230)
OUTLINE = (69, 86, 69)


@dataclass(frozen=True)
class CameraPose:
    x: float
    y: float
    z: float


@dataclass(frozen=True)
class WorldProp:
    id: str
    asset: str
    x: float
    y: float
    z: float
    height: float
    scene: str
    flip: bool = False


@dataclass(frozen=True)
class Landform:
    id: str
    z: float
    side: str
    scene: str
    fill: tuple[int, int, int]
    vertices: tuple[tuple[float, float], ...]


def camera(t: float) -> CameraPose:
    """Continuous, strictly-forward camera. No local stop/recenter at scene boundary."""
    u = max(0.0, min(1.0, t / SECONDS))
    z = END_Z * (1.0 - (1.0 - u) ** 1.42)
    # Gentle XY course correction is the only lateral movement in the picture.
    x = -0.08 + 0.28 * u + 0.10 * math.sin(math.pi * u)
    y = 1.65 + 0.035 * math.sin(math.pi * u)
    return CameraPose(x, y, z)


def project(x: float, y: float, z: float, cam: CameraPose):
    depth = z - cam.z
    if depth <= 0.34:
        return None
    return (W / 2 + FOCAL * (x - cam.x) / depth,
            HORIZON + FOCAL * (cam.y - y) / depth,
            depth)


def stage() -> tuple[WorldProp, ...]:
    """Each prop has one immutable foot location and one fixed physical height.

    The path center remains clear; scenery on either side creates natural passes.
    Reusing source art is intentional, but planted arrangements differ by zone.
    """
    return (
        WorldProp("woodland-near-olive-left", "olive_tree", -4.00, 0, 3.7, 4.55, "scene1"),
        WorldProp("woodland-near-pine-right", "pine_tree", 4.25, 0, 4.0, 5.10, "scene1", True),
        WorldProp("woodland-near-rock-left", "rocks", -2.65, 0, 5.1, 0.78, "scene1"),
        WorldProp("woodland-fern-right", "bush", 2.75, 0, 5.4, 1.12, "scene1"),
        WorldProp("woodland-middle-pine-left", "pine_tree", -2.92, 0, 7.1, 3.65, "scene1"),
        WorldProp("woodland-middle-olive-right", "olive_tree", 3.12, 0, 7.5, 3.32, "scene1"),
        WorldProp("woodland-walker-fixed", "walk_boy", 1.66, 0, 8.15, 1.84, "scene1"),
        WorldProp("woodland-olive-behind", "olive_tree", -4.20, 0, 9.05, 3.65, "scene1"),
        WorldProp("woodland-low-bush-left", "bush", -2.36, 0, 9.25, 0.96, "scene1"),
        WorldProp("woodland-bare-right", "bare_tree", 3.35, 0, 9.7, 2.92, "scene1"),
        WorldProp("woodland-sage-pine", "pine_tree", -3.70, 0, 11.6, 2.95, "scene1"),
        WorldProp("woodland-ochre-tree", "olive_tree", 4.00, 0, 11.85, 3.05, "scene1", True),
        WorldProp("woodland-gate-boulder-l", "rocks", -2.98, 0, 12.25, 0.84, "scene1"),
        WorldProp("woodland-gate-boulder-r", "rocks", 2.99, 0, 12.34, 0.79, "scene1", True),
        # A visibly different, more enclosed grove beyond the valley gate.
        WorldProp("grove-entrance-pine-left", "pine_tree", -3.8, 0, 17.2, 4.15, "scene2"),
        WorldProp("grove-entrance-olive-right", "olive_tree", 4.25, 0, 17.6, 4.05, "scene2"),
        WorldProp("grove-quiet-character", "idle_boy", 1.05, 0, 21.2, 1.78, "scene2"),
        WorldProp("grove-olive-arch-left", "olive_tree", -2.8, 0, 21.5, 3.40, "scene2"),
        WorldProp("grove-pine-arch-right", "pine_tree", 2.95, 0, 21.8, 3.28, "scene2"),
        WorldProp("grove-bush-low-left", "bush", -1.85, 0, 22.0, 0.81, "scene2"),
        WorldProp("grove-rocks-right", "rocks", 2.0, 0, 22.2, 0.72, "scene2"),
        WorldProp("grove-bare-silhouette", "bare_tree", -4.5, 0, 23.8, 3.0, "scene2"),
        WorldProp("grove-pine-row-left", "pine_tree", -3.2, 0, 25.0, 3.15, "scene2"),
        WorldProp("grove-olive-row-right", "olive_tree", 3.65, 0, 25.2, 3.22, "scene2"),
        WorldProp("grove-low-olive", "olive_tree", -1.7, 0, 27.4, 2.7, "scene2"),
        WorldProp("grove-back-pine", "pine_tree", 1.95, 0, 28.3, 3.1, "scene2"),
    )


def mountains() -> tuple[Landform, ...]:
    """Bespoke fixed-world valley landforms, with natural sloped INNER edges.

    Their true geometry leaves the path corridor x=-2.5..2.5 open. No rectangular
    half-image crops, no sideward slide, no fades or false mountain 'curtains'.
    """
    return (
        Landform("far-left-ridge", 32.0, "left", "scene2", (160, 183, 166), (
            (-48, 0), (-48, 5.0), (-15, 4.1), (-11, 5.9), (-7.4, 3.3),
            (-5.0, 4.2), (-3.0, 2.05), (-2.2, 0))),
        Landform("far-right-ridge", 32.05, "right", "scene2", (172, 185, 153), (
            (2.2, 0), (3.8, 2.5), (6.2, 4.8), (9.2, 3.5), (12.7, 5.4),
            (18, 3.6), (48, 5.0), (48, 0))),
        Landform("woodland-left-ridge", GATE_Z, "left", "scene1", (155, 171, 144), (
            (-45, 0), (-45, 5.6), (-11, 4.7), (-8.1, 6.15), (-6.4, 4.3),
            (-4.6, 5.25), (-3.52, 3.28), (-2.62, 1.72), (-2.48, 0))),
        Landform("woodland-right-ridge", GATE_Z + .04, "right", "scene1",
                 (190, 184, 141), (
            (2.55, 0), (2.90, 1.7), (4.16, 3.08), (5.45, 5.25),
            (7.18, 4.15), (9.38, 6.03), (12.65, 4.7), (45, 5.2), (45, 0))),
    )


def _grass_ground(cam: CameraPose, im: Image.Image):
    """A ground plane and winding path projected in the same world as tree feet."""
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, HORIZON, W, H), fill=(175, 192, 151))
    # World Z-dependent planted meadow bands; draw farther ground first.
    for zfar, znear, color in (
        (60.0, 24.0, (180, 193, 153)),
        (24.0, 13.5, (184, 197, 151)),
        (13.5, 5.6, (189, 198, 148)),
        (5.6, 0.0, (197, 197, 150)),
    ):
        a = project(-90, 0, zfar, cam)
        b = project(-90, 0, max(znear, cam.z + .36), cam)
        if a is None or b is None:
            continue
        draw.rectangle((0, min(a[1], b[1]), W, max(a[1], b[1])), fill=color)
    # Entire path is fixed in world coordinates, not a frame-space trapezoid.
    segments = 85
    far = 64.0
    near = max(cam.z + .45, 0.45)
    for i in range(segments - 1, -1, -1):
        za = near + (far - near) * i / segments
        zb = near + (far - near) * (i + 1) / segments
        def path_x(z):
            return 0.08 + 0.18 * math.sin(z * .20)
        half = 0.78
        points = (project(path_x(za)-half, 0.012, za, cam),
                  project(path_x(za)+half, 0.012, za, cam),
                  project(path_x(zb)+half, 0.012, zb, cam),
                  project(path_x(zb)-half, 0.012, zb, cam))
        if all(p is not None for p in points):
            poly = [(round(p[0]), round(p[1])) for p in points]
            draw.polygon(poly, fill=(218, 199, 150))
    # Depth-anchored grass tufts; their locations never depend on camera time.
    for i in range(112):
        z = 2.1 + (i * 0.61803398875 % 1.0) * 40.0
        x = (-1 if i % 2 else 1) * (1.3 + (i * .41421356 % 1) * 9.0)
        p = project(x, 0.022, z, cam)
        if p is None:
            continue
        px, py, d = p
        size = min(9, max(1, 18.0 / d))
        if -10 < px < W+10 and HORIZON < py < H+10:
            draw.arc((px-size, py-size, px+size, py+size), 195, 335,
                     fill=(112, 137, 101), width=1)


def _draw_landform(im: Image.Image, shape: Landform, cam: CameraPose):
    if shape.z <= cam.z + .35:
        return False
    verts = [project(x, y, shape.z, cam) for x, y in shape.vertices]
    if any(p is None for p in verts):
        return False
    poly = [(round(p[0]), round(p[1])) for p in verts]
    draw = ImageDraw.Draw(im)
    draw.polygon(poly, fill=shape.fill)
    stroke = max(1, min(4, round(11 / (shape.z-cam.z))))
    # Trace the entire natural irregular silhouette without any vertical seam.
    draw.line(poly+[poly[0]], fill=(78, 91, 72), width=stroke, joint="curve")
    return True


@lru_cache(maxsize=1)
def _sky() -> Image.Image:
    im = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(im)
    for yy in range(H):
        u = min(1.0, yy / H)
        draw.line((0, yy, W, yy),
                  fill=(round(191 + 33 * u), round(218 + 11 * u),
                        round(231 - 46 * u)))
    # Sun and cloud are treated as near-infinite-distant atmosphere only.
    draw.ellipse((1010, 71, 1093, 154), fill=(253, 236, 195))
    for cx, cy, r in ((130, 135, 1.0), (475, 110, .72), (1105, 199, .71)):
        draw.ellipse((cx, cy+18*r, cx+102*r, cy+49*r), fill=(245, 237, 220))
        draw.ellipse((cx+24*r, cy, cx+115*r, cy+54*r), fill=(245, 237, 220))
        draw.ellipse((cx+67*r, cy+15*r, cx+152*r, cy+52*r),
                     fill=(245, 237, 220))
    return im


def _draw_sprite(im: Image.Image, o: WorldProp, cam: CameraPose,
                 images: dict[str, Image.Image], cache: dict) -> bool:
    p = project(o.x, o.y, o.z, cam)
    if p is None:
        return False
    px, py, depth = p
    native = images[o.asset]
    height = FOCAL * o.height / depth
    if height < 3:
        return False
    width = height * native.width / native.height
    # Clipped actors and trees are legitimate perspective, but do not allocate
    # enormous images after a billboard is effectively out of the camera view.
    if max(width, height) > 2300:
        return False
    if px + width/2 < 0 or px-width/2 > W or py < 0 or py-height > H:
        return False
    ih = max(2, round(height))
    iw = max(2, round(width))
    key = (o.asset, iw, ih, o.flip)
    sprite = cache.get(key)
    if sprite is None:
        sprite = native.resize((iw, ih), Image.Resampling.LANCZOS)
        if o.flip:
            sprite = sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if len(cache) < 350:
            cache[key] = sprite
    # World-anchored foot shadow; its projection changes only with the camera.
    if "boy" in o.asset:
        draw = ImageDraw.Draw(im)
        sw = min(120, 0.35 * FOCAL / depth)
        sh = min(15, .055 * FOCAL / depth)
        draw.ellipse((px-sw, py-sh, px+sw, py+sh), fill=(142, 156, 126))
    left, top = round(px-iw/2), round(py-ih)
    x0, y0 = max(0, left), max(0, top)
    x1, y1 = min(W, left+iw), min(H, top+ih)
    if x1 <= x0 or y1 <= y0:
        return False
    crop = sprite.crop((x0-left, y0-top, x1-left, y1-top))
    im.paste(crop, (x0, y0), crop.getchannel("A"))
    return True


def draw_frame(t: float, images: dict[str, Image.Image],
               props: tuple[WorldProp, ...] | None = None,
               lands: tuple[Landform, ...] | None = None,
               scaled: dict | None = None):
    if props is None:
        props = stage()
    if lands is None:
        lands = mountains()
    if scaled is None:
        scaled = {}
    cam = camera(t)
    frame = _sky().copy()
    _grass_ground(cam, frame)
    visible = []
    geometry = [(o.z, "prop", o) for o in props] + [(h.z, "mountain", h) for h in lands]
    for _, kind, obj in sorted(geometry, key=lambda item: -item[0]):
        if kind == "mountain":
            if _draw_landform(frame, obj, cam):
                visible.append(obj.id)
        elif _draw_sprite(frame, obj, cam, images, scaled):
            visible.append(obj.id)
    return frame, visible


def validate_world(props: tuple[WorldProp, ...], lands: tuple[Landform, ...]):
    ids = [p.id for p in props] + [l.id for l in lands]
    if len(ids) != len(set(ids)):
        raise ValueError("World contains duplicate element IDs")
    if not any(o.scene=="scene1" for o in props) or not any(o.scene=="scene2" for o in props):
        raise ValueError("Both scenes must exist in the same world")
    if not all(o.y == 0 and o.height > 0 for o in props):
        raise ValueError("All sprite roots must contact fixed world ground")
    if not all(l.z > 0 for l in lands):
        raise ValueError("Landforms must remain in front of the initial camera")
    assert camera(0).z < GATE_Z < camera(SECONDS * .83).z
    assert camera(SECONDS).z > GATE_Z + 2
    points = [camera(i * SECONDS/100) for i in range(101)]
    if not all(a.z < b.z for a,b in zip(points,points[1:])):
        raise ValueError("Camera must have positive Z momentum throughout")
    if max(abs(p.x) for p in points) > 0.8:
        raise ValueError("Camera should never drift sideways outside central path")
    # Real XY clearance at the gate: the inner ridge silhouettes occupy |X| >= 2.48.
    if max(abs(p.x) for p in points) >= 1.0:
        raise ValueError("Insufficient gate corridor margin")


def render(media_root: Path) -> dict:
    root = media_root.resolve()
    movies = root / "videos"
    scenes = root / "scene-plans"
    movies.mkdir(parents=True, exist_ok=True)
    scenes.mkdir(parents=True, exist_ok=True)
    output = movies / NAME
    scene = scenes / NAME.replace(".mp4", ".json")
    receipt = output.with_suffix(".json")
    if any(p.exists() for p in (output, scene, receipt)):
        raise FileExistsError("Immutable coherent forest r5 output exists")
    lock = output.with_suffix(".lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        images = load_assets(BUNDLED)
        catalog = register_assets(root, images)
        props, lands = stage(), mountains()
        validate_world(props, lands)
        scene_data = {
            "format": FORMAT, "category": "MULTILEVEL_MULTILAYER_VIDEO",
            "cameraMode": "CAMERA_ONLY_FIXED_WORLD_PINHOLE_PROJECTION",
            "objectsStationary": True, "groundPlaneProjected": True,
            "gateClearanceWorldX": [-2.48, 2.55], "gateZ": GATE_Z,
            "scene1": "anchored pastel woodland", "scene2": "anchored enclosed grove",
            "sourceAtlasSHA256": ATLAS_SHA, "sourceCatalog": catalog["category"],
            "props": [asdict(p) for p in props],
            "landforms": [asdict(s) for s in lands],
            "camera": [dict(t=t, **asdict(camera(t)))
                       for t in (0., 1.5, 3., 5., 6.5, 7.8, 8.7, 9.95)],
            "frameSize": [W, H], "fps": FPS, "durationSeconds": SECONDS,
        }
        sample_frames = (0, 36, 72, 120, 156, 188, 208, 239)
        with tempfile.TemporaryDirectory(prefix=".forest-world-r5-", dir=movies) as tmp:
            td = Path(tmp)
            temp_video = td / NAME
            cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
                   "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{W}x{H}",
                   "-framerate", str(FPS), "-i", "pipe:0", "-an",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temp_video)]
            process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            counts = {}
            cache = {}
            try:
                for i in range(round(FPS * SECONDS)):
                    frame, visible = draw_frame(i/FPS, images, props, lands, cache)
                    if i in sample_frames:
                        counts[str(i)] = {
                            "visibleIds": visible,
                            "scene1": sum(x.startswith("woodland-") for x in visible),
                            "scene2": sum(x.startswith("grove-") for x in visible),
                        }
                    assert process.stdin is not None
                    process.stdin.write(frame.tobytes())
                process.stdin.close()
                process.stdin = None
                _, errors = process.communicate(timeout=180)
                if process.returncode:
                    raise RuntimeError("FFmpeg failed: " + errors.decode(errors="replace")[-900:])
            except Exception:
                if process.poll() is None:
                    process.kill()
                process.communicate()
                raise
            probe = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries",
                 "stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration",
                 "-of", "json", str(temp_video)],
                capture_output=True, text=True, check=True, timeout=30)
            metadata = json.loads(probe.stdout)
            stream = metadata["streams"][0]
            if ((stream["width"], stream["height"], stream["r_frame_rate"])
                != (W, H, "24/1") or
                abs(float(metadata["format"]["duration"]) - SECONDS) > .05):
                raise RuntimeError("Final Windows r5 metadata mismatch")
            if counts["208"]["scene2"] < 5 or counts["239"]["scene2"] < 5:
                raise RuntimeError("Second fixed world is not visible late in the film")
            scene_data["sampledVisibility"] = counts
            scene_tmp = td / "scene.json"
            scene_tmp.write_text(json.dumps(scene_data, indent=2) + "\n", encoding="utf-8")
            record = {
                "format": FORMAT,
                "relativePath": str(output.relative_to(root)).replace("\\", "/"),
                "sceneRelativePath": str(scene.relative_to(root)).replace("\\", "/"),
                "videoSHA256": sha(temp_video), "bytes": temp_video.stat().st_size,
                "width": W, "height": H, "fps": FPS,
                "frames": round(FPS*SECONDS), "durationSeconds": SECONDS,
                "props": len(props), "landforms": len(lands),
                "scene2LateVisibility": counts["239"]["scene2"],
                "cameraOnlyMotion": True, "gateCrossed": True,
                "sourceAtlasSHA256": ATLAS_SHA, "sampledVisibility": counts,
                "youtubePublished": False,
            }
            rec_tmp = td / "receipt.json"
            rec_tmp.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            os.replace(temp_video, output)
            os.replace(scene_tmp, scene)
            os.replace(rec_tmp, receipt)
            return record
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/cartoon-forest-coherent-world-r5/render")
def render_route():
    try:
        return render(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
