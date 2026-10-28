"""Reusable timed drone-camera keyframes for ANY registered multiplane scene.

This extracts the established R4/R5 C1-Hermite continuous XY path principle
from word_multiplane into a scene-neutral, position + viewing-angle timeline.
Scene art never moves; authored XY, Z and yaw/pitch/roll may move in any
direction, with no automatic pause or recenter at interior keyframes.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


MAX_KEYFRAMES = 24


@dataclass(frozen=True)
class CameraKey:
    time: float
    values: tuple[float, float, float, float, float, float]


@dataclass(frozen=True)
class DronePose:
    x: float
    y: float
    z: float
    yaw: float
    pitch_down: float
    roll: float


def _finite(value, label: str, low: float, high: float) -> float:
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(label + " must be finite")
    value = float(value)
    if not low <= value <= high:
        raise ValueError(label + " outside supported range")
    return value


def validate_drone_keyframes(raw: object, duration: float) -> tuple[CameraKey, ...]:
    """Validate independent user-authored camera POSES, not art-dependent routes.

    A renderer subsequently checks source hashes/aspect. These constraints bound
    interpolation/runtime but do not claim a real flat-card scene is volumetric.
    """
    if not isinstance(raw, list) or not 2 <= len(raw) <= MAX_KEYFRAMES:
        raise ValueError("Drone needs 2..24 keyed camera poses")
    keys = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict) or not {"timeSeconds", "cameraXYZ"} <= set(item) or (
            set(item)-{"timeSeconds", "cameraXYZ", "yawDegrees", "pitchDownDegrees", "rollDegrees"}
        ):
            raise ValueError("Camera key requires timeSeconds, cameraXYZ and optional angles")
        time = _finite(item["timeSeconds"], "timeSeconds", 0.0, duration)
        xyz = item["cameraXYZ"]
        if not isinstance(xyz, list) or len(xyz)!=3:
            raise ValueError("cameraXYZ must be [x,y,z]")
        vals = tuple(_finite(v, "cameraXYZ", -1000, 1000) for v in xyz)
        angles = (
            _finite(item.get("yawDegrees", 0), "yawDegrees", -85, 85),
            _finite(item.get("pitchDownDegrees", 0), "pitchDownDegrees", -75, 75),
            _finite(item.get("rollDegrees", 0), "rollDegrees", -60, 60),
        )
        if keys and time-keys[-1].time < .001:
            raise ValueError("Camera keyframe times must strictly increase")
        keys.append(CameraKey(time, vals + angles))
    if abs(keys[0].time) > 1e-7 or abs(keys[-1].time-duration)>1e-6:
        raise ValueError("Drone starts at t=0 and ends at durationSeconds")
    return tuple(keys)


def _tangent(keys: tuple[CameraKey, ...], i: int, axis: int) -> float:
    """Centered physical velocity with one-sided endpoint tangents (R4 concept)."""
    if i == 0:
        first, last = keys[0], keys[1]
    elif i == len(keys)-1:
        first, last = keys[-2], keys[-1]
    else:
        first, last = keys[i-1], keys[i+1]
    return (last.values[axis]-first.values[axis])/(last.time-first.time)


def drone_pose_at(keys: tuple[CameraKey, ...], seconds: float) -> DronePose:
    """C1 position AND orientation: no local smoothstep braking at knots.

    Unlike the older forest start/end smoothstep, camera can reverse, fly up,
    turn, pitch or roll. The R4 cubic-Hermite tangent-sharing idea is applied
    to each of the three world coordinates and three bounded angles.
    """
    if not math.isfinite(seconds):
        raise ValueError("Nonfinite camera sample time")
    t = max(keys[0].time, min(keys[-1].time, seconds))
    if t <= keys[0].time:
        return DronePose(*keys[0].values)
    if t >= keys[-1].time:
        return DronePose(*keys[-1].values)
    i = next(j for j in range(len(keys)-1) if keys[j].time<=t<keys[j+1].time)
    a,b = keys[i],keys[i+1]
    dt=b.time-a.time
    u=(t-a.time)/dt
    h00=2*u*u*u-3*u*u+1
    h10=u*u*u-2*u*u+u
    h01=-2*u*u*u+3*u*u
    h11=u*u*u-u*u
    values=tuple(
        h00*a.values[axis] + h10*dt*_tangent(keys,i,axis) +
        h01*b.values[axis] + h11*dt*_tangent(keys,i+1,axis)
        for axis in range(6)
    )
    return DronePose(*values)


def camera_path_manifest(keys: tuple[CameraKey, ...]) -> dict:
    return {
        "mode": "GENERIC_XYZ_YAW_PITCH_ROLL_C1_HERMITE_V2",
        "interpolation": "PHYSICAL_TIME_C1_HERMITE_SHARED_TANGENTS",
        "keyframes": [
            {"timeSeconds": k.time, "cameraXYZ": list(k.values[:3]),
             "yawDegrees": k.values[3], "pitchDownDegrees": k.values[4],
             "rollDegrees": k.values[5]} for k in keys
        ],
        "perKeyframeStop": False, "perLayerRecenter": False,
        "sceneObjectsFixed": True,
    }
