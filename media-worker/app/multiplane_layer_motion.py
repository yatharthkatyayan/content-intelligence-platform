"""Data-only independent per-cutout motion for generic 2.5D scenes.

Works on existing source-verified registered PNG/SVG cards. Never changes source
pixels or locks an object to camera screen space. An object's stepped pose clock
is independent from the smoothly sampled global drone camera clock.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class MotionKey:
    time: float
    values: tuple[float, float, float, float, float]


@dataclass(frozen=True)
class MotionTrack:
    layer_id: str
    pose_fps: int
    pivot: str
    keys: tuple[MotionKey, ...]


@dataclass(frozen=True)
class MotionPose:
    dx: float
    dy: float
    dz: float
    rotation: float
    scale: float


def _finite(value, what: str, low: float, high: float) -> float:
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(what + " must be finite")
    v=float(value)
    if v<low or v>high:
        raise ValueError(what + " outside supported range")
    return v


def validate_motion_tracks(raw, duration: float, known_ids) -> tuple[MotionTrack,...]:
    """No per-object hardcoding. Fail closed on missing/duplicate/invalid tracks."""
    if not isinstance(raw,list) or not 1<=len(raw)<=32:
        raise ValueError("layerAnimations expects 1..32 tracks")
    allowed=set(known_ids)
    tracks=[]
    seen=set()
    for item in raw:
        if not isinstance(item,dict) or set(item)!={"layerId","poseFps","pivot","keyframes"}:
            raise ValueError("Animation track must define layerId, poseFps, pivot, keyframes")
        layer_id=item["layerId"]
        if not isinstance(layer_id,str) or layer_id not in allowed or layer_id in seen:
            raise ValueError("Animation has unknown or repeated layerId")
        seen.add(layer_id)
        fps=item["poseFps"]
        if type(fps) is not int or fps<2 or fps>24:
            raise ValueError("poseFps must be 2..24 distinct poses per second")
        pivot=item["pivot"]
        if pivot not in ("CENTER","BOTTOM_CENTER"):
            raise ValueError("pivot must be CENTER or BOTTOM_CENTER")
        keys=item["keyframes"]
        if not isinstance(keys,list) or not 2<=len(keys)<=32:
            raise ValueError("Motion track requires 2..32 timed keyframes")
        parsed=[]
        for k in keys:
            if not isinstance(k,dict) or set(k)!={"timeSeconds","offsetXYZ","rotationDegrees","scale"}:
                raise ValueError("Motion key requires exact time, offset, rotation, scale")
            t=_finite(k["timeSeconds"],"timeSeconds",0,duration)
            xyz=k["offsetXYZ"]
            if not isinstance(xyz,list) or len(xyz)!=3:
                raise ValueError("offsetXYZ must be [dx,dy,dz]")
            vals=tuple(_finite(v,"offsetXYZ",-100,100) for v in xyz)+(
                _finite(k["rotationDegrees"],"rotationDegrees",-360,360),
                _finite(k["scale"],"scale",.1,5),
            )
            if parsed and t-parsed[-1].time<.001:
                raise ValueError("Motion keys must strictly increase")
            parsed.append(MotionKey(t,vals))
        if abs(parsed[0].time)>1e-7 or abs(parsed[-1].time-duration)>1e-6:
            raise ValueError("Motion keys must cover full clip duration")
        if any(abs(v)>1e-8 for v in parsed[0].values[:4]) or abs(parsed[0].values[4]-1)>1e-8:
            raise ValueError("First motion pose must be identity to preserve opening image")
        tracks.append(MotionTrack(layer_id,fps,pivot,tuple(parsed)))
    return tuple(tracks)


def _tangent(keys, i, axis):
    if i==0: a,b=keys[0],keys[1]
    elif i==len(keys)-1:a,b=keys[-2],keys[-1]
    else:a,b=keys[i-1],keys[i+1]
    return (b.values[axis]-a.values[axis])/(b.time-a.time)


def motion_pose_at(track: MotionTrack, seconds: float, *, step: bool=True) -> MotionPose:
    if not math.isfinite(seconds):
        raise ValueError("Nonfinite animation time")
    t=max(0.,min(seconds,track.keys[-1].time))
    if step and t<track.keys[-1].time:
        t=math.floor(t*track.pose_fps+1e-9)/track.pose_fps
    if t<=0:return MotionPose(*track.keys[0].values)
    if t>=track.keys[-1].time:return MotionPose(*track.keys[-1].values)
    ks=track.keys
    idx=next(i for i in range(len(ks)-1) if ks[i].time<=t<ks[i+1].time)
    a,b=ks[idx],ks[idx+1]
    dt=b.time-a.time
    u=(t-a.time)/dt
    h00=2*u**3-3*u*u+1
    h10=u**3-2*u*u+u
    h01=-2*u**3+3*u*u
    h11=u**3-u*u
    v=tuple(
        h00*a.values[axis]+h10*dt*_tangent(ks,idx,axis)+
        h01*b.values[axis]+h11*dt*_tangent(ks,idx+1,axis)
        for axis in range(5)
    )
    # Cubic curves may overshoot between keyframes; never produce zero/negative scale.
    return MotionPose(v[0],v[1],v[2],v[3],max(.1,min(5.,v[4])))


def moved_quad(original_vertices, pose: MotionPose, pivot: str):
    """Apply authored local movement/rotation/scale in immutable world coords."""
    cx=sum(p[0] for p in original_vertices)/4.
    cy=sum(p[1] for p in original_vertices)/4.
    if pivot=="BOTTOM_CENTER":
        cy=min(p[1] for p in original_vertices)
    angle=math.radians(pose.rotation)
    co,si=math.cos(angle),math.sin(angle)
    result=[]
    for x,y,z in original_vertices:
        dx=(x-cx)*pose.scale
        dy=(y-cy)*pose.scale
        result.append((cx+pose.dx+dx*co-dy*si,
                       cy+pose.dy+dx*si+dy*co,
                       z+pose.dz))
    return result


def motion_manifest(tracks: tuple[MotionTrack,...]) -> list[dict]:
    return [
        {"layerId":t.layer_id,"poseFps":t.pose_fps,"pivot":t.pivot,
         "keyframes":[{"timeSeconds":k.time,"offsetXYZ":list(k.values[:3]),
                       "rotationDegrees":k.values[3],"scale":k.values[4]} for k in t.keys]}
        for t in tracks
    ]
