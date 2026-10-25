"""Seven user-downloaded typography layers, ONE -> SEVEN, moving in apparent Z.

Opt-in fixed /poc endpoint. Reuses the proven Windows media-worker frame-FFmpeg
pipeline and does not alter earlier multiplane, Gothic, AMV or creative renders.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw, ImageFilter

from .multiplane_depth_travel import ease, image_digest
from .asset_library import resolve_library_asset

router = APIRouter()
FORMAT = "WORD_DEPTH_TRAVEL_V1"
OUTPUT_NAME = "multiplane-words-one-to-seven-r1.mp4"
OUTPUT_NAME_R2 = "multiplane-words-one-to-seven-r2.mp4"
OUTPUT_NAME_R3 = "multiplane-words-negative-space-r3.mp4"
OUTPUT_NAME_R4 = "multiplane-words-continuous-drone-r4.mp4"
OUTPUT_NAME_R5 = "multiplane-words-full-xy-drone-r5.mp4"
SIZE = (1080, 1920)
FPS = 24
SECONDS = 8.0
TRAVEL_SECONDS = 7.20
WORDS = (
    ("ONE", "ChatGPT Image Oct 25, 2026, 02_03_43 AM.png",
     "a62c8be77ff2e32987b5d4849d1a00e6397c82f4d2392217146d7792d3d06554"),
    ("TWO", "ChatGPT Image Oct 25, 2026, 02_03_53 AM.png",
     "8549c4ffe7325e12e02d9ed84487fe496afde2272655edfbce402578c46b319a"),
    ("THREE", "ChatGPT Image Oct 25, 2026, 02_04_00 AM.png",
     "3eced896b671d7899f4532cdaba56a68927310c8f79661f28054dba0376968ce"),
    ("FOUR", "ChatGPT Image Oct 25, 2026, 02_04_07 AM.png",
     "7e722588dca4658eec1e728247e016894cda8e0178c2a7f117639f6e53e8f179"),
    ("FIVE", "ChatGPT Image Oct 25, 2026, 02_04_13 AM.png",
     "e2fcf95d7701c6f1a20f7e61cc93894faec8fe047e8b5e2a352aeb9507a182a7"),
    ("SIX", "ChatGPT Image Oct 25, 2026, 02_04_20 AM.png",
     "d612f62a9362972cd6a2471c2ccdeec52018fe7ae5ad26903bc1f48a47b2fb24"),
    ("SEVEN", "ChatGPT Image Oct 25, 2026, 02_04_25 AM.png",
     "b7cae5f26b081297d709cf432f6be8b6b034840d8c44cfedbe109ca4186023e6"),
)


def _load_words(root: Path, verify_hash: bool = True):
    base = (root.resolve() / "images").resolve()
    images = []
    records = []
    for index, (word, filename, digest) in enumerate(WORDS):
        path = (resolve_library_asset(root, filename, digest)
                if verify_hash else (base / filename).resolve())
        if not path.is_relative_to(base) or path.is_symlink() or not path.is_file():
            raise ValueError("Missing word layer: " + word)
        if path.stat().st_size > 20_000_000:
            raise ValueError("Word layer is unexpectedly large: " + word)
        observed = image_digest(path)
        if verify_hash and observed != digest:
            raise ValueError("Word layer hash changed: " + word)
        with Image.open(path) as original:
            if original.format != "PNG" or original.size != (941, 1672):
                raise ValueError("Unexpected PNG format or dimensions: " + word)
            if original.mode not in ("RGBA", "LA", "P"):
                raise ValueError("Word layer must have alpha: " + word)
            layer = original.convert("RGBA")
            minimum, maximum = layer.getchannel("A").getextrema()
            if minimum != 0 or maximum < 180:
                raise ValueError("Word layer alpha unusable: " + word)
            images.append(layer.resize(SIZE, Image.Resampling.LANCZOS))
        records.append({"number": index+1, "word": word, "filename": filename,
                        "sha256": observed, "alpha": True})
    return images, records


def _background():
    """Dark unobtrusive background rather than another picture layer."""
    w, h = SIZE
    bg = Image.new("RGBA", SIZE, (7, 10, 22, 255))
    d = ImageDraw.Draw(bg)
    for y in range(h):
        dist = abs(y/h-.52)
        k = max(0, 1-dist*2)
        d.line((0, y, w, y),
               fill=(round(7+6*k), round(10+8*k), round(22+13*k),255))
    return bg


def _scale_word(image: Image.Image, scale: float, shift_x: float = 0.0,
                shift_y: float = 0.0, opacity: float = 1.0):
    """Inverse affine: cap memory even for extreme close-up pass-through frames."""
    w, h = SIZE
    inv = 1.0/max(scale, 0.001)
    cx, cy = .5*w, .5*h
    warped = image.transform(
        SIZE, Image.Transform.AFFINE,
        (inv, 0, cx-(cx+shift_x)*inv,
         0, inv, cy-(cy+shift_y)*inv),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0, 0, 0, 0),
    )
    if opacity < 1:
        opacity = max(0.0, min(1.0, opacity))
        warped.putalpha(warped.getchannel("A").point(
            [round(v*opacity) for v in range(256)]))
    return warped


def _smooth_window(x: float):
    return ease(max(0.0,min(1.0,x)))


def frame_at(seconds: float, layers: list[Image.Image],
             background: Image.Image, refined: bool = False) -> Image.Image:
    """Progressively enlarge current plane, uncover the next, then pass it.

    Unlike a pile of full-size opaque text cards, only adjacent Z planes
    participate per segment: the receding word stays readable, and the upcoming
    word grows out of the gap. The current plane pushes off-axis as it crosses
    the camera, with a short visibility feather rather than a hard disappear.
    """
    if len(layers) != 7:
        raise ValueError("Must have exactly seven word planes")
    position = min(6.0, max(0.0, seconds) / TRAVEL_SECONDS * 6.0)
    index = min(6, int(position))
    phase = position-index
    frame = background.copy()
    if index == 6:
        # A deliberate short end hold ensures the final word can be read.
        frame.alpha_composite(_scale_word(layers[6], .78 if refined else 1.0))
        return frame.convert("RGB")
    # r2: hold each title fully legible before rushing past it. All seven PNGs
    # are nearly canvas-wide, so starting at 1x cut letters at the sides.
    # Enter/exit scales match at exactly .78x for continuity at layer boundaries.
    in_ease = _smooth_window(phase)
    if refined:
        next_scale = .17 + .61 * in_ease
        next_opacity = .15 + .85 * _smooth_window((phase-.30)/.67)
    else:
        next_scale = .19 + .81 * in_ease
        next_opacity = .28 + .72 * _smooth_window((phase-.08)/.85)
    frame.alpha_composite(_scale_word(
        layers[index+1], next_scale, opacity=next_opacity))
    # Current word approaches the viewer at increasingly strong perspective.
    # Steering around the letters in the final third evokes passing *between*
    # typography planes rather than a centered flat Ken Burns zoom.
    if refined:
        push = _smooth_window((phase-.27)/.72)
        zoom = .78 + 4.55 * push
        exit_p = _smooth_window((phase-.58)/.41)
        visibility = 1.0 - _smooth_window((phase-.79)/.19)
    else:
        zoom = 1.0 + 4.2 * in_ease
        exit_p = _smooth_window((phase-.57)/.42)
        visibility = 1.0 - _smooth_window((phase-.72)/.25)
    direction = -1 if index % 2 == 0 else 1
    shift_x = direction * SIZE[0] * 1.22 * exit_p
    shift_y = -SIZE[1] * .07 * exit_p
    if visibility > 0:
        frame.alpha_composite(_scale_word(
            layers[index], zoom, shift_x, shift_y, visibility))
    return frame.convert("RGB")



# The camera passes through original transparent pixels, not a synthetic window.
# Coordinates are measured on the exact hash-pinned 941x1672 original PNGs.
# O counters: ONE / TWO / FOUR; R counter: THREE; inter-letter gap: FIVE;
# X negative space: SIX. SEVEN is the final destination.
NEGATIVE_SPACE_TARGETS = (
    (205, 837), (755, 795), (717, 768),
    (186, 779), (645, 900), (570, 818),
)
NEGATIVE_SPACE_DURATION = 8.0
NEGATIVE_SPACE_TRAVEL = 7.2
NEGATIVE_SPACE_DEPTH_STEP = 1.0
NEGATIVE_SPACE_FOCAL = .78


def _verify_negative_space_targets(layers: list[Image.Image]) -> list[dict]:
    """Fail closed unless every chosen tunnel is genuinely transparent.

    Verify the unaltered output-size alpha near each aperture center. This also
    prevents a changed typeface/word from silently replacing a hole with glyph.
    """
    if len(layers) != 7:
        raise ValueError("All seven original word planes are required")
    found = []
    ow, oh = 941, 1672
    w, h = SIZE
    for i, (px, py) in enumerate(NEGATIVE_SPACE_TARGETS):
        x = round(px * w / ow)
        y = round(py * h / oh)
        alpha = layers[i].getchannel("A")
        check = alpha.crop((x-6, y-6, x+7, y+7))
        if check.getextrema()[1] > 80:
            raise ValueError("Selected gap in " + WORDS[i][0] +
                             " is not transparent enough for camera passage")
        found.append({"word": WORDS[i][0], "originalPixel": [px, py],
                      "renderPixel": [x, y], "maximumAlpha": check.getextrema()[1],
                      "type": "COUNTER" if i in (0, 1, 2, 3) else "LETTER_GAP"})
    return found


def _r3_path(progress: float, holes: list[dict]):
    """Single camera orbit in 3D space; word textures are never side-shifted.

    Each gap is where the camera physically intersects the current plane.
    The next plane's center is directly behind that hole, so the next word
    becomes visible THROUGH transparency as the foreground enlarges.
    """
    progress = min(6.0, max(0.0, progress))
    i = min(5, int(progress))
    phase = progress - i if progress < 6 else 1.0
    plane_centers = [(0.0, 0.0)]
    for target in holes:
        hx, hy = target["renderPixel"]
        prior_x, prior_y = plane_centers[-1]
        plane_centers.append((prior_x + hx - SIZE[0]/2,
                              prior_y + hy - SIZE[1]/2))
    # Ease Z to near-zero velocity precisely at each hole crossing: last
    # pre-crossing frame sees only transparent pixels and no cut/pop.
    camera_z = i + ease(phase)
    start_x, start_y = plane_centers[i]
    end_x, end_y = plane_centers[i+1]
    steer = ease(max(0.0, min(1.0, (phase-.10)/.58)))
    camera_x = start_x + (end_x-start_x)*steer
    camera_y = start_y + (end_y-start_y)*steer
    return camera_z, (camera_x, camera_y), plane_centers


def _r3_warp(image: Image.Image, plane_center, camera_xy, perspective_scale):
    """Project fixed RGBA image plane through a virtual pinhole camera."""
    w, h = SIZE
    inv = 1.0 / perspective_scale
    cx, cy = w/2, h/2
    return image.transform(
        SIZE, Image.Transform.AFFINE,
        (inv, 0, cx*(1-inv) + camera_xy[0]-plane_center[0],
         0, inv, cy*(1-inv) + camera_xy[1]-plane_center[1]),
        resample=Image.Resampling.BICUBIC,
        fillcolor=(0, 0, 0, 0),
    )


def frame_at_negative_space(seconds: float, layers: list[Image.Image],
                            background: Image.Image, holes: list[dict]) -> Image.Image:
    """Composite ALL fixed-depth word planes; pass only through real PNG gaps."""
    progress = max(0.0, min(6.0, seconds/NEGATIVE_SPACE_TRAVEL*6.0))
    z, cam, centers = _r3_path(progress, holes)
    frame = background.copy()
    # Draw far-to-near; behind a counter, smaller deeper letters are already
    # visible before the camera crosses the current surface.
    for i in range(6, -1, -1):
        distance = i + 1.0 - z
        if distance <= 0:
            continue
        scale = NEGATIVE_SPACE_FOCAL / distance
        if scale < .105:
            # sub-10%-width far planes contribute imperceptible detail.
            continue
        plane = _r3_warp(layers[i], centers[i], cam, scale)
        frame.alpha_composite(plane)
    return frame.convert("RGB")




# Deliberately exercise the full vertical span for the r5 sample. These are
# desired gap points, NOT world object translations. The planner can use ANY
# normalized X/Y coordinates, including outside this demonstration's values.
# The first uses ONE's existing O-counter, others intentionally alternate
# between upper/lower real transparent background regions and letter gaps.
R5_DESIRED_XY = (
    (205/941, 837/1672),
    (.80, .27),
    (.76, .71),
    (.20, .29),
    (.69, .73),
    (.61, .28),
)


def resolve_xy_gap_targets(layers: list[Image.Image],
                           requested_xy: tuple[tuple[float, float], ...],
                           *, max_nudge_px: int = 0,
                           clearance_radius_px: int = 6) -> list[dict]:
    """Accept arbitrary normalized XY for actual alpha-open passage points.

    Each waypoint is validated on its OWN source layer. With max_nudge_px=0
    an explicitly selected opaque point is rejected, never secretly routed
    through a different hole. For automatic preview framing a bounded
    nearest-clear search can locate a nearby opening. Both axes are treated
    equally; no horizontal-band/center-X/Y restriction or object translation.
    """
    if len(layers) != 7 or len(requested_xy) != 6:
        raise ValueError("Seven fixed word planes and six 2D waypoints required")
    if not isinstance(max_nudge_px, int) or max_nudge_px < 0 or max_nudge_px > 240:
        raise ValueError("Invalid camera waypoint search radius")
    if not isinstance(clearance_radius_px, int) or not 1 <= clearance_radius_px <= 40:
        raise ValueError("Invalid alpha aperture clearance radius")
    w, h = SIZE
    out = []
    for i, pair in enumerate(requested_xy):
        if len(pair) != 2:
            raise ValueError("Each waypoint must contain X and Y")
        nx, ny = (float(pair[0]), float(pair[1]))
        if not (math.isfinite(nx) and math.isfinite(ny)
                and 0 <= nx <= 1 and 0 <= ny <= 1):
            raise ValueError("Waypoint X and Y must be finite 0..1 coordinates")
        px, py = round(nx*(w-1)), round(ny*(h-1))
        radius = clearance_radius_px
        safe = layers[i].getchannel("A").filter(ImageFilter.MaxFilter(radius*2+1))
        def is_valid(x: int, y: int) -> bool:
            return (radius <= x < w-radius and radius <= y < h-radius
                    and safe.getpixel((x,y)) <= 80)
        found = (px,py) if is_valid(px,py) else None
        if found is None and max_nudge_px:
            # Radial nearest search, balanced on X and Y. Coarse grid then
            # exact neighboring pixels ensures stable output and bounded work.
            candidates = []
            stride = 4
            for yy in range(max(radius,py-max_nudge_px),
                            min(h-radius,py+max_nudge_px+1), stride):
                for xx in range(max(radius,px-max_nudge_px),
                                min(w-radius,px+max_nudge_px+1), stride):
                    dist = (xx-px)**2+(yy-py)**2
                    if dist <= max_nudge_px**2 and is_valid(xx,yy):
                        candidates.append((dist,xx,yy))
            if candidates:
                _, xx, yy = min(candidates)
                found = (xx,yy)
        if found is None:
            raise ValueError("No sufficiently transparent opening near " +
                             WORDS[i][0] + " requested XY")
        x,y = found
        out.append({
            "word": WORDS[i][0], "renderPixel": [x,y],
            "normalizedXY": [round(x/(w-1),5),round(y/(h-1),5)],
            "requestedNormalizedXY": [nx,ny],
            "maximumAlpha": int(safe.getpixel((x,y))),
            "clearanceRadiusPx": radius,
            "type": "ARBITRARY_XY_ALPHA_GAP",
            "nudgedPx": round(math.hypot(x-px,y-py),2),
        })
    return out


# r4: The 7 word planes are physically fixed at the SAME XY origin.
# ONLY the camera moves; unlike r3, no next-word plane is placed underneath
# the camera to recenter it after passing each gap.
R4_FOCAL = .57
R4_Z_END = 6.20
R4_GLOBAL_EASE_EXPONENT = 1.6


def _r4_waypoints(holes: list[dict]) -> tuple[tuple[float, float], ...]:
    """Six physical gap coordinates relative to fixed world-plane centers."""
    if len(holes) != 6:
        raise ValueError("Exactly six original transparent passage holes required")
    cx, cy = SIZE[0]/2, SIZE[1]/2
    return ((0.0, 0.0), *tuple(
        (float(h["renderPixel"][0])-cx, float(h["renderPixel"][1])-cy)
        for h in holes
    ))


def _r4_hermite_camera_xy(z: float, points: tuple[tuple[float,float], ...]):
    """C1-continuous camera flight through points at consecutive Z=0..6.

    Uses shared tangent at EACH inter-plane knot, preserving lateral momentum
    at the exact hole crossing. No per-plane easing or recenter/reset.
    """
    if len(points) != 7:
        raise ValueError("r4 requires camera origin plus exactly six waypoints")
    if z >= 6.0:
        tangent = (points[6][0]-points[5][0],
                   points[6][1]-points[5][1])
        return (points[6][0] + (z-6.0)*tangent[0],
                points[6][1] + (z-6.0)*tangent[1])
    z = max(0.0,z)
    i = min(5,int(z))
    u = z-i
    prev = points[max(0,i-1)]
    nxt = points[min(6,i+2)]
    p = points[i]
    q = points[i+1]
    m0 = ((q[0]-prev[0]) / (1 if i == 0 else 2),
          (q[1]-prev[1]) / (1 if i == 0 else 2))
    m1 = ((nxt[0]-p[0]) / (1 if i+1 == 6 else 2),
          (nxt[1]-p[1]) / (1 if i+1 == 6 else 2))
    a = 2*u**3-3*u**2+1
    b = u**3-2*u**2+u
    d = -2*u**3+3*u**2
    e = u**3-u**2
    return (a*p[0]+b*m0[0]+d*q[0]+e*m1[0],
            a*p[1]+b*m0[1]+d*q[1]+e*m1[1])


def _r4_path(seconds: float, holes: list[dict]):
    """One continuous drone timeline, with nonzero forward speed at planes.

    Global ease-out is applied only over the whole 8-second shot, not
    separately at every word. Forward speed never falls to zero at a crossing.
    The last approach to SEVEN slows gracefully near the film's endpoint.
    """
    u = min(1.0,max(0.0,seconds/SECONDS))
    z = R4_Z_END * (1.0 - (1.0-u)**R4_GLOBAL_EASE_EXPONENT)
    camera_xy = _r4_hermite_camera_xy(z, _r4_waypoints(holes))
    return z, camera_xy


def frame_at_continuous_drone(seconds: float, layers: list[Image.Image],
                              background: Image.Image, holes: list[dict]) -> Image.Image:
    """Perspective composite of 7 fixed planes from one moving virtual camera."""
    if len(layers) != 7:
        raise ValueError("All seven word planes required for the drone path")
    z, camera_xy = _r4_path(seconds, holes)
    canvas = background.copy()
    for plane_index in range(6,-1,-1):
        distance = plane_index+1.0-z
        if distance <= 0:
            continue
        scale = R4_FOCAL/distance
        if scale < .08:
            continue
        # Every single plane's origin is fixed in world XY space: (0,0).
        # The renderer does not re-center or translate any word after crossing.
        projected = _r3_warp(layers[plane_index], (0.0,0.0),
                             camera_xy, scale)
        canvas.alpha_composite(projected)
    return canvas.convert("RGB")


def render_words(root: Path, *, verify_hash: bool = True,
                 revision: str = "r1") -> dict:
    if revision not in ("r1", "r2", "r3", "r4", "r5"):
        raise ValueError("Unsupported word depth revision")
    name = (OUTPUT_NAME_R5 if revision == "r5" else
            OUTPUT_NAME_R4 if revision == "r4" else
            OUTPUT_NAME_R3 if revision == "r3" else
            OUTPUT_NAME_R2 if revision == "r2" else OUTPUT_NAME)
    root = root.resolve()
    folder = root / "videos"
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / name
    sidecar = output.with_suffix(".json")
    lock = output.with_suffix(".lock")
    if output.exists() or sidecar.exists():
        raise FileExistsError("Immutable seven-word r1 already exists")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    try:
        if output.exists() or sidecar.exists():
            raise FileExistsError("Immutable seven-word r1 already exists")
        layers, records = _load_words(root, verify_hash=verify_hash)
        bg = _background()
        holes = (resolve_xy_gap_targets(layers, R5_DESIRED_XY, max_nudge_px=80)
                 if revision == "r5" else
                 _verify_negative_space_targets(layers) if revision in ("r3","r4") else [])
        frames = round(FPS*SECONDS)
        with tempfile.TemporaryDirectory(prefix=".words-depth-", dir=folder) as temp:
            tmp = Path(temp)
            video = tmp / name
            process = subprocess.Popen([
                "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error", "-y",
                "-f", "rawvideo", "-pixel_format", "rgb24",
                "-video_size", f"{SIZE[0]}x{SIZE[1]}",
                "-framerate", str(FPS), "-i", "pipe:0",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video),
            ], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                assert process.stdin is not None
                for i in range(frames):
                    frame = (frame_at_continuous_drone(i/FPS,layers,bg,holes)
                             if revision in ("r4","r5") else
                             frame_at_negative_space(i/FPS,layers,bg,holes)
                             if revision == "r3" else
                             frame_at(i/FPS,layers,bg,refined=(revision == "r2")))
                    process.stdin.write(frame.tobytes())
                process.stdin.close()
                process.stdin = None
                _, stderr = process.communicate(timeout=150)
                if process.returncode:
                    raise RuntimeError("FFmpeg word-POC encoding failed: " +
                                       stderr.decode(errors="replace")[-600:])
            except Exception:
                if process.poll() is None:
                    process.kill()
                process.communicate()
                raise
            probe = subprocess.run([
                "ffprobe", "-v", "error", "-show_entries",
                "stream=width,height,r_frame_rate,nb_frames:format=duration",
                "-of", "json", str(video),
            ], capture_output=True, text=True, timeout=25, check=True)
            result_probe = json.loads(probe.stdout)
            stream = next((s for s in result_probe.get("streams", [])
                           if s.get("width") == SIZE[0]), None)
            if not stream or stream["height"] != SIZE[1]:
                raise RuntimeError("Word-POC video dimensions failed ffprobe")
            if abs(float(result_probe["format"]["duration"])-SECONDS) > .03:
                raise RuntimeError("Word-POC duration failed ffprobe")
            result = {
                "formatType": FORMAT, "outputName": name, "revision": revision,
                "relativePath": str(output.relative_to(root)),
                "sha256": image_digest(video), "bytes": video.stat().st_size,
                "width": SIZE[0], "height": SIZE[1],
                "fps": FPS, "durationSeconds": float(result_probe["format"]["duration"]),
                "frameCount": frames, "layers": records,
                "realAlphaHoles": holes,
                "layerOrder": [w[0] for w in WORDS],
                "camera": {"mode": ("CONTINUOUS_DRONE_FIXED_WORLD_PLANES_ANY_XY" if revision == "r5" else
                                     "CONTINUOUS_DRONE_FIXED_WORLD_PLANES" if revision == "r4"
                                     else "TRUE_NEGATIVE_SPACE_PERSPECTIVE" if revision == "r3"
                                     else "CONTINUOUS_SEQUENTIAL_DEPTH_TRAVEL"),
                           "transitions": 6, "movementSeconds": SECONDS if revision in ("r4","r5") else TRAVEL_SECONDS,
                           "finalHoldSeconds": 0.0 if revision in ("r4","r5") else round(SECONDS-TRAVEL_SECONDS,3),
                           "exitMotion": ("NONE_FIXED_PLANES" if revision in ("r3","r4","r5")
                                          else "ALTERNATING_LATERAL_PASS"),
                           "background": "DARK_GRADIENT",
                           "readableInitialHold": revision == "r2",
                           "baselineScale": .78 if revision in ("r2","r3") else 1.0,
                           "alphaTunnelCrossing": revision in ("r3","r4","r5"),
                           "allPlanesDepthStacked": revision in ("r3","r4","r5"),
                           "cameraPath": ("GLOBAL_C1_HERMITE_FIXED_XY_PLANES" if revision in ("r4","r5") else None),
                           "gapPlanning": "ANY_XY_TRUE_ALPHA" if revision == "r5" else None,
                           "perLayerStops": False if revision in ("r4","r5") else None,
                           "perLayerRecentering": False if revision in ("r4","r5") else None,
                           "physicalPlaneWorldXY": [0,0] if revision in ("r4","r5") else None,
                           "globalZEnd": R4_Z_END if revision in ("r4","r5") else None,
                           "globalEaseExponent": R4_GLOBAL_EASE_EXPONENT if revision in ("r4","r5") else None,
                           "cameraZEnd": 6.0 if revision == "r3" else None},
                "audio": False, "youtubePublished": False, "immutable": True,
            }
            receipt = tmp / (output.stem+".json")
            receipt.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
            if output.exists() or sidecar.exists():
                raise FileExistsError("Refusing to overwrite existing word output")
            os.replace(video,output)
            os.replace(receipt,sidecar)
            return result
    finally:
        lock.unlink(missing_ok=True)


@router.post("/api/v1/media/multiplane-depth-travel/words/render")
def word_multiplane_render():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")))
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Word depth-travel render failed") from e


@router.post("/api/v1/media/multiplane-depth-travel/words/r2/render")
def word_multiplane_render_r2():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")),
                            revision="r2")
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Word r2 depth-travel render failed") from e


@router.post("/api/v1/media/multiplane-depth-travel/words/r3/render")
def word_multiplane_render_r3():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")),
                            revision="r3")
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Word r3 negative-space render failed") from e


@router.post("/api/v1/media/multiplane-depth-travel/words/r4/render")
def word_multiplane_render_r4():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")),
                            revision="r4")
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Continuous word drone r4 rendering failed") from e


@router.post("/api/v1/media/multiplane-depth-travel/words/r5/render")
def word_multiplane_render_r5():
    try:
        return render_words(Path(os.getenv("MEDIA_ROOT", "/app/generated")),
                            revision="r5")
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except (ValueError, OSError) as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except (subprocess.SubprocessError, RuntimeError) as e:
        raise HTTPException(status_code=500, detail="Word r5 full-XY drone render failed") from e
