"""Whiteboard stickman comic: a true articulated action-animation experiment.

Fixed nine-shot ORIGINAL zombie-phone survival story, 9:16. No user-supplied
scripts, external footage, downloads, paths, APIs, licensed music or GPUs.
Uses only existing worker Pillow/Kokoro/FFmpeg and shared two-pass audio mastering.

Every scene repositions/interpolates limbs, facial expression, character world
position and relevant props. Static illustrations/pan-only slides are not used.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

from .tts_engine import KokoroTtsEngine, release_tts_resources

W, H, FPS = 540, 960, 24
FILENAME = "stickman-zombie-whiteboard-expressive-comic-v4.mp4"
PAPER = (254, 253, 249)
BLACK = (24, 24, 26)
INK = (38, 38, 39)
GRAY = (188, 188, 183)
PALE = (234, 234, 229)
RED = (215, 62, 60)
GREEN = (114, 151, 93)
YELLOW = (243, 202, 91)
WHITE = (255, 255, 255)
FONTS = Path("/usr/share/fonts/truetype/dejavu")

# Narration exists ONLY here. Scene captions partition the exact original words.
BEATS = (
    ("RING", "My phone rang. In the middle of a zombie outbreak.", "phone"),
    ("THEY HEARD", "The street was empty. Until three heads turned.", "turn"),
    ("RUN", "I ran. They ran faster.", "chase"),
    ("DEAD END", "Dead end. One fence. Zero exits.", "fence"),
    ("AN IDEA", "Then I had the dumbest idea of my life.", "idea"),
    ("THROW", "I hurled my phone beneath a car.", "throw"),
    ("ESCAPE", "The ringtone pulled them away. I climbed.", "climb"),
    ("SAFE?", "Made it. Safe. For about two seconds.", "land"),
    ("ANSWER?", "My watch started ringing. Would you pick up?", "watch"),
)


@lru_cache(maxsize=32)
def font(size: int, bold: bool = True):
    return ImageFont.truetype(
        str(FONTS / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),
        size,
    )


def bound(t: float) -> float:
    return min(1., max(0., t))


def ease(t: float) -> float:
    p = bound(t)
    return p * p * (3 - 2*p)


def blend(start, end, t):
    return start + (end-start)*ease(t)


def circ(d, x, y, radius, *, fill=None, outline=None, width=3):
    d.ellipse((round(x-radius),round(y-radius),
               round(x+radius),round(y+radius)),
              fill=fill,outline=outline,width=width)


def stroke(d, coords, fill=BLACK, width=7):
    """Rounded joint/cap vector strokes rather than angular flat slides."""
    xy = [(round(x),round(y)) for x,y in coords]
    if len(xy)<2:
        return
    d.line(xy,fill=fill,width=width,joint="curve")
    radius=max(1,width//2)
    for x,y in (xy[0],xy[-1]):
        circ(d,x,y,radius,fill=fill)


def label(d, text, x, y, size=28, color=BLACK):
    f=font(size)
    box=d.textbbox((0,0),text,font=f)
    d.text((round(x-(box[2]-box[0])/2),round(y)),
           text,font=f,fill=color)


def burst(d,x,y,t=0,color=BLACK,radius=37,count=7):
    for i in range(count):
        angle=2*math.pi*i/count
        r=radius*(.88+.10*math.sin(t*5+i))
        stroke(d,[(x+math.cos(angle)*r,y+math.sin(angle)*r),
                  (x+math.cos(angle)*(r+11),y+math.sin(angle)*(r+11))],
               color,3)


def scribble(d,x,y,scale=1,color=GRAY):
    for i in range(3):
        rr=14*scale*i
        stroke(d,[(x-rr,y+rr/4),(x-rr-10*scale,y+rr/4-3*scale)],
               color,max(1,int(2*scale)))


def ground(d, y=713, start=20, end=520, shade=True):
    stroke(d,[(start,y),(end,y)],(193,193,187),2)
    if shade:
        for x in range(start+25,end-15,92):
            stroke(d,[(x,y+18),(x+27,y+18)],PALE,2)


def _round_rect(d,xy,fill=None,outline=None, radius=8,width=3):
    d.rounded_rectangle(tuple(round(v) for v in xy), radius=radius,
                        fill=fill,outline=outline,width=width)


def phone(d,x,y,t,scale=1,ring=False):
    # Completely new world-coordinate phone pose; small shaking is local.
    x+=3*math.sin(t*31)*scale if ring else 0
    y+=2*math.cos(t*23)*scale if ring else 0
    _round_rect(d,(x-22*scale,y-36*scale,x+22*scale,y+36*scale),
                (38,38,41),BLACK,max(4,round(7*scale)),max(2,round(3*scale)))
    _round_rect(d,(x-16*scale,y-26*scale,x+16*scale,y+24*scale),
                (243,247,237) if ring else PALE,None,3)
    if ring:
        circ(d,x,y,5*scale,fill=RED)
        for delta in (34,46):
            d.arc((x-delta*scale,y-delta*scale,x+delta*scale,y+delta*scale),
                  -51,48,fill=RED,width=max(2,int(2*scale)))
    else:
        stroke(d,[(x-6*scale,y+13*scale),(x+7*scale,y+13*scale)],GRAY,2)


def _face(d,hx,hy,r,mood,t,gaze=1,zombie=False,blink=False):
    """Hand-inked cartoon face with exaggerated head/eyes and changing acting."""
    r=max(12.,r)
    weight=max(5,round(r*.11))
    circ(d,hx,hy,r,fill=PAPER,outline=BLACK,width=weight)
    if zombie:
        for a in (-.75,-.35,.12,.55):
            angle=a*math.pi
            sx=hx+r*.87*math.sin(angle)
            sy=hy-r*.87*math.cos(angle)
            stroke(d,[(sx,sy),
                      (sx+math.sin(angle-.2)*r*.25,
                       sy-math.cos(angle-.2)*r*.25)],
                   BLACK,max(3,round(r*.056)))
    er=r*(.32 if not zombie else .29)
    for k in (-1,1):
        xx=hx+k*r*.43
        yy=hy-r*.11
        if blink and not zombie:
            stroke(d,[(xx-er,yy),(xx+er,yy)],BLACK,max(3,round(r*.05)))
            continue
        d.ellipse((xx-er,yy-er,xx+er,yy+er),
                  fill=WHITE,outline=BLACK,width=max(3,round(r*.062)))
        pupil=r*(.086 if not zombie else .073)
        cx=xx+gaze*r*.12
        cy=yy+r*.08
        circ(d,cx,cy,pupil,fill=BLACK if not zombie else (53,60,53))
        circ(d,cx-pupil*.28,cy-pupil*.35,
             max(1,pupil*.24),fill=WHITE)
    brow=max(4,round(r*.066))
    if zombie:
        stroke(d,[(hx-r*.80,hy-r*.86),(hx-r*.35,hy-r*.68)],BLACK,brow)
        stroke(d,[(hx+r*.23,hy-r*.72),(hx+r*.64,hy-r*.89)],BLACK,brow)
        d.ellipse((hx-r*.31,hy+r*.22,hx+r*.30,hy+r*.78),fill=BLACK)
        for k in (-1,0,1):
            stroke(d,[(hx+k*r*.16,hy+r*.29),
                      (hx+k*r*.16,hy+r*.40)],WHITE,max(2,round(r*.045)))
        circ(d,hx+r*.24,hy+r*.69,r*.10,fill=GREEN)
    elif mood in ("scared","shock","panic"):
        stroke(d,[(hx-r*.81,hy-r*.76),(hx-r*.46,hy-r*1.02)],BLACK,brow)
        stroke(d,[(hx+r*.28,hy-r*.99),(hx+r*.67,hy-r*.77)],BLACK,brow)
        d.ellipse((hx-r*.27,hy+r*.27,hx+r*.31,hy+r*.82),fill=BLACK)
        d.arc((hx-r*.20,hy+r*.53,hx+r*.25,hy+r*.82),
              180,350,fill=RED,width=max(3,round(r*.06)))
        d.ellipse((hx-r*1.0,hy+r*.09,hx-r*.79,hy+r*.43),
                  fill=(143,190,208))
        for j in range(3):
            a=-2.60+j*.27
            stroke(d,[(hx+math.cos(a)*r*1.20,hy+math.sin(a)*r*1.20),
                      (hx+math.cos(a)*r*1.36,hy+math.sin(a)*r*1.36)],
                   BLACK,max(3,round(r*.058)))
    elif mood in ("thinking","focused"):
        stroke(d,[(hx-r*.84,hy-r*.79),(hx-r*.42,hy-r*.69)],BLACK,brow)
        stroke(d,[(hx+r*.32,hy-r*.68),(hx+r*.8,hy-r*.84)],BLACK,brow)
        stroke(d,[(hx-r*.05,hy+r*.45),(hx+r*.32,hy+r*.45)],
               BLACK,max(4,round(r*.088)))
    else:
        stroke(d,[(hx-r*.82,hy-r*.80),(hx-r*.43,hy-r*.90)],BLACK,brow)
        stroke(d,[(hx+r*.29,hy-r*.93),(hx+r*.76,hy-r*.79)],BLACK,brow)
        d.arc((hx-r*.34,hy+r*.18,hx+r*.34,hy+r*.69),
              5,175,fill=BLACK,width=max(4,round(r*.08)))


def rig(d, x, foot, t, scale=1.0, pose="idle", mood="scared",
        face=1, zombie=False, progress=0.0):
    """Articulated fixed-identity black-ink 2D character.

    Pose paths are keyframed at elbows/knees/feet, not translated flat art.
    Separate head/eyes/mouth are redrawn every frame. All dimensions relative
    to foot position for consistent full-body continuity at any scene scale.
    """
    s=scale
    phase=t*(7.3 if zombie else 11.5)
    phase2=math.sin(phase)
    phase3=math.cos(phase)
    lean=12 if pose=="sprint" else (-10 if zombie else 0)
    hop=(3 if pose=="idle" else 7)*abs(math.sin(phase)) if pose in ("sprint","shamble") else 0
    crouch=0
    if pose=="skid":
        lean=23
        crouch=22
    if pose=="throw":
        lean=16*math.sin(progress*math.pi)
        crouch=15
    if pose=="land":
        crouch=50*(1-ease(progress*1.5))+7
    if pose=="panic":
        crouch=12
    cx=x+lean*s
    shoulder=(cx,foot+(-171+hop+crouch)*s)
    hip=(x,foot+(-85+hop+crouch)*s)
    neck=(shoulder[0],shoulder[1]-12*s)
    head=(cx,foot+(-242+hop+crouch)*s)
    # Elbow/hand and knee/foot locations expressed relative to anchor.
    if pose=="sprint":
        a=phase2
        arms=[
            ((shoulder[0]-48*s,shoulder[1]+(-15+37*a)*s),
             (shoulder[0]-63*s,shoulder[1]+(10+62*a)*s)),
            ((shoulder[0]+44*s,shoulder[1]+(15-39*a)*s),
             (shoulder[0]+67*s,shoulder[1]+(-6-65*a)*s)),
        ]
        legs=[
            ((hip[0]-32*s,hip[1]+(38-17*a)*s),
             (hip[0]+(-61+48*a)*s,foot+(-6-42*max(0,a))*s)),
            ((hip[0]+32*s,hip[1]+(40+17*a)*s),
             (hip[0]+(58-48*a)*s,foot+(-7-42*max(0,-a))*s)),
        ]
    elif pose=="shamble":
        a=phase2
        arms=[
            ((shoulder[0]-54*s,shoulder[1]-7*s),
             (shoulder[0]-87*s,shoulder[1]-17*s)),
            ((shoulder[0]+55*s,shoulder[1]-4*s),
             (shoulder[0]+85*s,shoulder[1]+(7+18*a)*s)),
        ]
        legs=[
            ((hip[0]-26*s,hip[1]+46*s),
             (x+(-32+22*a)*s,foot)),
            ((hip[0]+31*s,hip[1]+50*s),
             (x+(36-22*a)*s,foot)),
        ]
    elif pose=="climb":
        a=phase2
        arms=[
            ((x-45*s,shoulder[1]-53*s),
             (x-32*s,shoulder[1]+(-105+10*a)*s)),
            ((x+42*s,shoulder[1]-43*s),
             (x+35*s,shoulder[1]+(-104-13*a)*s)),
        ]
        legs=[
            ((x-35*s,hip[1]+13*s),
             (x-47*s,foot+(-43+24*a)*s)),
            ((x+45*s,hip[1]+5*s),
             (x+47*s,foot+(-28-24*a)*s)),
        ]
    elif pose=="throw":
        wind=ease(progress*2.0)
        follow=ease((progress-.36)*2.7)
        arms=[
            ((shoulder[0]-35*s,shoulder[1]+33*s),
             (shoulder[0]-57*s,shoulder[1]+65*s)),
            ((shoulder[0]+(12+48*follow)*s,
              shoulder[1]+(-63+82*follow)*s),
             (shoulder[0]+(-34+153*follow-22*wind)*s,
              shoulder[1]+(-90+100*follow)*s)),
        ]
        legs=[
            ((hip[0]-36*s,hip[1]+43*s),(x-67*s,foot)),
            ((hip[0]+42*s,hip[1]+45*s),(x+68*s,foot)),
        ]
    elif pose=="skid":
        arms=[
            ((shoulder[0]-42*s,shoulder[1]+27*s),
             (shoulder[0]-65*s,shoulder[1]-7*s)),
            ((shoulder[0]+56*s,shoulder[1]-25*s),
             (shoulder[0]+116*s,shoulder[1]-34*s)),
        ]
        legs=[
            ((hip[0]-35*s,hip[1]+57*s),(x-97*s,foot)),
            ((hip[0]+40*s,hip[1]+47*s),(x+45*s,foot)),
        ]
    elif pose=="panic":
        arms=[
            ((shoulder[0]-53*s,shoulder[1]-15*s),
             (shoulder[0]-87*s,shoulder[1]-91*s)),
            ((shoulder[0]+46*s,shoulder[1]-14*s),
             (shoulder[0]+75*s,shoulder[1]-106*s)),
        ]
        legs=[
            ((hip[0]-27*s,hip[1]+47*s),(x-46*s,foot)),
            ((hip[0]+30*s,hip[1]+51*s),(x+53*s,foot)),
        ]
    elif pose=="land":
        arms=[
            ((shoulder[0]-42*s,shoulder[1]+17*s),
             (shoulder[0]-73*s,shoulder[1]+65*s)),
            ((shoulder[0]+48*s,shoulder[1]+21*s),
             (shoulder[0]+75*s,shoulder[1]+57*s)),
        ]
        legs=[
            ((hip[0]-38*s,hip[1]+49*s),(x-68*s,foot)),
            ((hip[0]+35*s,hip[1]+45*s),(x+61*s,foot)),
        ]
    else:
        sway=math.sin(t*3)*7*s
        arms=[
            ((shoulder[0]-43*s,shoulder[1]+34*s),
             (shoulder[0]-48*s,shoulder[1]+79*s)),
            ((shoulder[0]+39*s,shoulder[1]+36*s),
             (shoulder[0]+50*s+sway,shoulder[1]+73*s)),
        ]
        legs=[
            ((hip[0]-30*s,hip[1]+47*s),(x-43*s,foot)),
            ((hip[0]+27*s,hip[1]+45*s),(x+46*s,foot)),
        ]
    # subtle shadow is separate from dynamic foot positions
    d.ellipse((x-57*s,foot+2*s,x+59*s,foot+15*s),fill=PALE)
    line_w=max(9,round(16*s))
    stroke(d,[shoulder,hip],BLACK,line_w+1)
    for elbow,hand in arms:
        stroke(d,[shoulder,elbow,hand],BLACK,line_w)
        circ(d,hand[0],hand[1],10*s,fill=BLACK)
        stroke(d,[(hand[0]-3*s,hand[1]),(hand[0]-16*s,hand[1]-9*s)],
               BLACK,max(2,round(4*s)))
    for knee,ankle in legs:
        stroke(d,[hip,knee,ankle],BLACK,line_w)
        d.ellipse((ankle[0]-19*s,ankle[1]-8*s,
                   ankle[0]+20*s,ankle[1]+8*s),fill=BLACK)
    stroke(d,[neck,(neck[0],neck[1]+16*s)],BLACK,max(4,round(7*s)))
    blink=not zombie and (int(t*4.3)%23==0)
    _face(d,*head,71*s,mood,t,gaze=face,zombie=zombie,blink=blink)
    if zombie:
        # Crooked ink-outline ragged garment and claw gestures.
        mx=shoulder[0]
        my=shoulder[1]
        d.polygon([(mx-25*s,my-3*s),(mx+24*s,my-3*s),
                   (hip[0]+30*s,hip[1]-10*s),
                   (hip[0]+13*s,hip[1]-14*s),
                   (hip[0],hip[1]+1*s),
                   (hip[0]-23*s,hip[1]-13*s)],
                  fill=(235,235,228),outline=BLACK)
        for elbow,hand in arms:
            for k in (-1,0,1):
                stroke(d,[(hand[0],hand[1]),
                          (hand[0]+(k-1)*6*s,hand[1]+11*s)],
                       BLACK,max(2,round(3*s)))
    return {"head":head,"leftHand":arms[0][1],"rightHand":arms[1][1],
            "leftFoot":legs[0][1],"rightFoot":legs[1][1],"hip":hip}


def fence(d,x=391):
    # Grounded original pencil-mesh prop; no full-screen detailed world.
    stroke(d,[(x-13,279),(x-13,716)],BLACK,8)
    stroke(d,[(x+121,280),(x+121,716)],BLACK,8)
    stroke(d,[(x-18,295),(x+131,295)],BLACK,7)
    stroke(d,[(x-18,713),(x+131,713)],BLACK,6)
    for yy in range(325,701,38):
        for xx in range(x-13,x+120,38):
            stroke(d,[(xx,yy),(xx+17,yy+20)],GRAY,1)
            stroke(d,[(xx+17,yy),(xx,yy+20)],GRAY,1)


def car(d,x,y=690):
    # Small readable car rather than detailed city/environment graphics.
    _round_rect(d,(x-123,y-75,x+118,y+9),fill=(249,249,246),
                outline=BLACK,radius=24,width=6)
    stroke(d,[(x-79,y-75),(x-48,y-119),(x+57,y-119),(x+91,y-75)],BLACK,6)
    stroke(d,[(x-45,y-117),(x-28,y-77)],GRAY,3)
    stroke(d,[(x+44,y-115),(x+61,y-77)],GRAY,3)
    for v in (-78,77):
        circ(d,x+v,y+9,25,fill=BLACK)
        circ(d,x+v,y+9,10,fill=WHITE)
    _round_rect(d,(x-118,y-49,x-91,y-31),fill=YELLOW,radius=5)
    _round_rect(d,(x+87,y-49,x+119,y-31),fill=RED,radius=5)


def _caption_words(script: str):
    # Exact ordered partition: no captions omitted, inserted or rewritten.
    tokens=script.split()
    groups=[]
    chunk=[]
    for token in tokens:
        chunk.append(token)
        if len(chunk)>=4 or token.endswith((".", "?", "!")):
            groups.append(" ".join(chunk))
            chunk=[]
    if chunk:
        groups.append(" ".join(chunk))
    assert " ".join(groups)==script
    return groups


def caption(d, script: str, time: float, speech_length: float):
    groups=_caption_words(script)
    # Approximate phrase clock by phrase character weights; the exact
    # consecutive Kokoro audio length is measured, but per-word aligner is not
    # available in this scoped experiment. Do not claim word-level timestamps.
    weights=[max(1,len(s)) for s in groups]
    pos=bound(time/max(.001,speech_length))*sum(weights)
    total=0
    shown=groups[-1]
    for group,weight in zip(groups,weights):
        total+=weight
        if pos<=total:
            shown=group
            break
    for size in (29,27,25,23):
        width=d.textbbox((0,0),shown,font=font(size))[2]
        if width<=451:
            break
    # Plain comic subtitles in safe zone, not a boxed static paragraph.
    text_width=d.textbbox((0,0),shown,font=font(size))[2]
    pos_x=round((W-text_width)/2)
    _round_rect(d,(max(35,pos_x-13),815,max(35,pos_x-13)+text_width+26,872),
                fill=(248,248,243),radius=16)
    d.text((pos_x,822),shown,font=font(size),fill=BLACK)


def compose(index: int, t: float, duration: float, speech_duration: float):
    """One entire scene is continuously animated at 24 fps."""
    frac=bound(t/max(.001,duration))
    im=Image.new("RGB",(W,H),PAPER)
    d=ImageDraw.Draw(im)
    ground(d)
    name,script,mode=BEATS[index]
    # Very small channel category: no colored HUD, progress bar or full slides.
    d.text((32,40),"SURVIVAL / 001",font=font(18),fill=INK)
    stroke(d,[(32,71),(185,71)],BLACK,2)
    # A comic shot has a punchy word only where the physical action earns it.
    if mode=="phone":
        face_x=blend(245,185,frac*.5)
        hero=rig(d,face_x,719,t,1.35,
                 "panic" if frac<.65 else "sprint",
                 mood="scared",face=1)
        phone(d,hero["rightHand"][0]+12,hero["rightHand"][1]-9,t,
              .84,True)
        for j in range(2):
            rig(d,575-103*j-65*ease(frac),716,t+j*.32,
                .82-j*.09,"shamble",zombie=True,mood="scared")
        burst(d,420,385,t,RED,36)
        label(d,"RING! RING!",393,239,31,BLACK)
    elif mode=="turn":
        for j in range(3):
            x=142+j*135
            alert=ease((frac-.12-j*.13)*4.0)
            rig(d,x+alert*(j-1)*11,714,t+j*.35,
                .88+j*.025,
                "shamble" if alert>.5 else "idle",
                zombie=True,mood="scared",face=-1)
            if alert>.4:
                burst(d,x,383,t,RED,22,5)
        label(d,"...THEY HEARD IT.",273,251,22)
        # Physical zombie heads/arms/legs turn through independent poses.
    elif mode=="chase":
        # Hero/chasers advance at different speeds; true run cycles at all t.
        tracks=t*54
        for j in range(5):
            y=477+j*46
            x=(j*157-int(t*270))%650-65
            stroke(d,[(x,y),(x-67,y)],GRAY,3)
        x=blend(232,139,frac)
        rig(d,x,708+4*math.sin(t*12),t,1.35,"sprint","panic",face=-1)
        for j in range(3):
            zombie_x=blend(585+j*130,335+j*76,frac)
            rig(d,zombie_x,712,t+j*.3,.93-j*.08,"shamble",
                zombie=True,face=-1)
        label(d,"RUN!",359,228,44)
    elif mode=="fence":
        x=blend(70,288,frac*1.35)
        pose="sprint" if frac<.50 else "skid"
        hero=rig(d,x,718,t,1.20,pose,"scared")
        fence(d,360)
        if frac>.5:
            burst(d,342,510,t,RED,20)
            label(d,"THUD!",263,260,33)
        for j in range(2):
            rig(d,blend(-150-j*75,105+j*67,frac),719,t+j*.4,
                .70,"shamble",zombie=True)
    elif mode=="idea":
        # Strong close-up acting beat: expression, head/hand and phone
        # deliberately transition from terror to a focused plan.
        progress=ease(frac)
        hero=rig(d,201+12*progress,730,t,1.68,
                 "panic" if frac<.40 else "idle",
                 "scared" if frac<.35 else "thinking")
        phone(d,363,548+20*math.sin(t*2),t,1.12,False)
        car(d,434,744)
        if frac>.45:
            burst(d,343,372,t,YELLOW,34)
            label(d,"WAIT...",347,270,31)
    elif mode=="throw":
        hero=rig(d,112,715,t,1.04,"throw","focused",progress=frac)
        car(d,372,710)
        # Device leaves hand after windup then takes an actual ballistic path
        # under the car, finishing stationary as the ringtone lures zombies.
        q=ease((frac-.29)/.64)
        px=blend(166,410,q)
        py=blend(500,720,q)-60*math.sin(q*math.pi)
        phone(d,px,py,t,.55,ring=frac>.68)
        if .26<frac<.92:
            stroke(d,[(px-53,py+8),(px-23,py+4)],GRAY,3)
        if frac>.67:
            label(d,"RING!",382,310,31,RED)
            for j in range(2):
                rig(d,520+j*76-110*ease((frac-.5)*2),722,
                    t+j,.76,"shamble",zombie=True,face=-1)
    elif mode=="climb":
        fence(d,321)
        if frac<.37:
            # Moving zombies follow the phone; hero acts independently.
            for j in range(3):
                xx=blend(560+j*80,162+j*83,frac*2.3)
                rig(d,xx,713,t+j*.5,.83-j*.07,"shamble",
                    zombie=True,face=-1)
            rig(d,405,714,t,1.02,"panic","scared")
            label(d,"GO!",167,305,37)
        else:
            q=ease((frac-.37)/.63)
            for j in range(2):
                rig(d,120+j*97,716,t+j*.39,.78,"shamble",
                    zombie=True,face=-1)
            # Climbing requires changing alternating arms/legs AND vertical
            # root motion; the top rail acts as a physically visible goal.
            rig(d,383,blend(745,512,q),t,1.0,"climb","panic",
                progress=q)
            if frac>.72:
                label(d,"CLIMB!",207,255,32)
    elif mode=="land":
        q=ease(frac*1.8)
        hero_y=blend(550,721,q)
        rig(d,259,hero_y,t,1.32,"land" if frac<.72 else "idle",
            "scared" if frac<.42 else "relieved",progress=frac)
        # Rung edge behind character contextualizes who made it across.
        stroke(d,[(49,250),(49,715)],BLACK,5)
        stroke(d,[(45,310),(125,310)],BLACK,6)
        if frac>.4:
            label(d,"PHEW.",355,264,33)
        if frac>.68:
            # Watch vibrates and gets increasingly uncomfortable.
            phone(d,375,552,t,.57,True)
            burst(d,373,551,t,RED,23,4)
    elif mode=="watch":
        x=174-17*ease(frac)
        rig(d,x,731,t,1.40,"panic","shock",face=1)
        # An enlarged watch inset in the action shot, not a separate slide.
        _round_rect(d,(321,456,455,592),fill=(33,35,37),
                    outline=BLACK,radius=26,width=6)
        _round_rect(d,(332,467,444,581),fill=WHITE,radius=18)
        label(d,"CALL",389,482,21,BLACK)
        circ(d,367,536,14,fill=RED)
        circ(d,412,536,14,fill=GREEN)
        burst(d,388,515,t,RED,86,5)
        for j in range(2):
            xx=blend(608+j*70,486+j*75,frac)
            rig(d,xx,719,t+j*.4,.77,"shamble",
                zombie=True,face=-1)
        if frac>.43:
            label(d,"ANSWER IT?",280,224,35,BLACK)
    caption(d,script,t,speech_duration)
    return im


def _run(args: list[str],timeout=100):
    done=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                        encoding="utf-8",errors="replace",check=False,timeout=timeout)
    if done.returncode:
        raise RuntimeError(f"Process {args[0]} failed: {done.stderr[-1200:]}")
    return done.stdout


def _voice(work):
    engine=KokoroTtsEngine()
    engine.lang_code="a"
    engine.voice="am_michael"
    engine.speed=1.08
    rate=24000
    segments=[]
    lengths=[]
    spoken_lengths=[]
    for i,(_,spoken,_) in enumerate(BEATS):
        wav=work/f"kokoro-phrase-{i:02d}.wav"
        engine.synthesize(spoken,wav,voice="am_michael")
        arr,sample_rate=sf.read(wav,dtype="float32",always_2d=False)
        if sample_rate!=rate or arr.ndim!=1 or len(arr)<rate//3:
            raise RuntimeError(f"Real Kokoro narration segment {i} invalid")
        if not np.all(np.isfinite(arr)):
            raise RuntimeError("Real Kokoro returned non-finite samples")
        gap=(.22 if i in (0,1,3,5,7) else .14)
        segments.extend((arr,np.zeros(round(rate*gap),dtype=np.float32)))
        spoken_lengths.append(len(arr)/rate)
        lengths.append(len(arr)/rate+gap)
    speech=np.concatenate(segments)
    if not 20<=len(speech)/rate<=52:
        raise RuntimeError("Kokoro total duration violates 20-52 second target")
    return speech,lengths,spoken_lengths,rate


def _audio_mix(work,speech,segments,rate):
    # Original diegetic phone pips/impact/footsteps, mixed under narration.
    n=len(speech)
    effect=np.zeros(n,dtype=np.float32)
    offsets=np.cumsum([0]+segments[:-1])
    def beep(start,duration,freq,amp=.048,sweep=0):
        beg=max(0,round(start*rate))
        end=min(n,round((start+duration)*rate))
        if beg>=end:
            return
        time=np.arange(end-beg,dtype=np.float32)/rate
        envelope=np.minimum(1,time/.014)*np.minimum(1,(duration-time)/.055)
        wave=np.sin(2*math.pi*(freq*time+.5*sweep*time*time))
        effect[beg:end]+=wave*np.maximum(0,envelope)*amp
    for idx,start in enumerate(offsets):
        if idx in (0,5,8):
            for j in range(3):
                beep(start+.20+j*.47,.17,860,.062)
                beep(start+.42+j*.47,.08,1130,.045)
        if idx in (2,6):
            for j in range(7):
                beep(start+.14+j*.29,.055,110+j%2*60,.023)
        if idx==3:
            beep(start+1.12,.18,80,.09)
        if idx==7:
            beep(start+.56,.22,120,.060)
    # Light quirky rhythm, not a dramatic/somber movie soundtrack.
    t=np.arange(n,dtype=np.float32)/rate
    beat=np.maximum(0,np.sin(2*math.pi*1.7*t))**22
    bed=beat*.008
    combined=np.clip(speech*.91+effect+bed,-.96,.96)
    intro=round(.05*rate)
    ending=round(.32*rate)
    combined[:intro]*=np.linspace(0,1,intro)
    combined[-ending:]*=np.linspace(1,0,ending)
    mixed=work/"kokoro-comic-mix.wav"
    sf.write(mixed,combined,rate)
    return mixed


def inspect(path: Path):
    j=json.loads(_run([
        "ffprobe","-v","error","-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
        "-of","json",str(path)],timeout=35))
    streams=j.get("streams",[])
    v=next((x for x in streams if x.get("codec_type")=="video"),{})
    a=next((x for x in streams if x.get("codec_type")=="audio"),{})
    secs=float(j["format"]["duration"])
    if (v.get("width"),v.get("height"),v.get("avg_frame_rate"))!=(1080,1920,"24/1"):
        raise RuntimeError("Whiteboard comic 9:16 geometry or fps incorrect")
    if v.get("codec_name")!="h264" or a.get("codec_name")!="aac":
        raise RuntimeError("Missing H.264 or Kokoro AAC narration")
    if not 20<=secs<=54:
        raise RuntimeError(f"Unexpected finished duration {secs}")
    hasher=hashlib.sha256()
    with path.open("rb") as fh:
        while chunk:=fh.read(1024*1024):
            hasher.update(chunk)
    return {"width":1080,"height":1920,"fps":24,
            "sizeBytes":path.stat().st_size,
            "durationSeconds":secs,"sha256":hasher.hexdigest(),
            "audioPresent":True,"ttsEngine":"kokoro","voice":"am_michael",
            "sceneCount":len(BEATS),"visualStyle":"WHITEBOARD_HAND_DRAWN_COMIC",
            "characterAnimation":"KEYFRAMED_JOINTS"}


def render(video_dir: Path):
    """Only fixed approved 9-beat story; atomic final under local Windows mount."""
    video_dir.mkdir(parents=True,exist_ok=True)
    final=video_dir/FILENAME
    if final.exists():
        return {"status":"ALREADY_PRESENT",
                "filePath":f"generated/videos/{FILENAME}",**inspect(final)}
    try:
        with tempfile.TemporaryDirectory(prefix="whiteboard-stickman-v3-",dir=video_dir) as tmp:
            work=Path(tmp)
            speech,durations,spoken_durations,rate=_voice(work)
            audio=_audio_mix(work,speech,durations,rate)
            draft=work/"whiteboard-draft.mp4"
            proc=subprocess.Popen([
                "ffmpeg","-hide_banner","-loglevel","error",
                "-nostdin","-y","-f","rawvideo","-pix_fmt","rgb24",
                "-s",f"{W}x{H}","-r",str(FPS),"-i","pipe:0",
                "-i",str(audio),
                "-vf","scale=1080:1920:flags=lanczos,format=yuv420p",
                "-c:v","libx264","-preset","veryfast","-crf","18",
                "-c:a","aac","-b:a","160k","-ar","48000",
                "-movflags","+faststart","-shortest",str(draft),
            ],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
               stderr=subprocess.PIPE)
            try:
                for i,duration in enumerate(durations):
                    frames=round(duration*FPS)
                    for frame in range(frames):
                        im=compose(i,frame/FPS,duration,spoken_durations[i])
                        proc.stdin.write(im.tobytes())
                proc.stdin.close()
                code=proc.wait(timeout=900)
                error=proc.stderr.read().decode(errors="replace")
                if code:
                    raise RuntimeError(f"FFmpeg whiteboard video encode failed: {error[-900:]}")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=10)
                if proc.stdin is not None and not proc.stdin.closed:
                    proc.stdin.close()
                if proc.stderr:
                    proc.stderr.close()
            # The previously proven worker mastering path is used here in the
            # SAME job: no known -27 LUFS first release or manually delayed V2.
            from .main import remaster_video_audio_two_pass
            tmpout=work/FILENAME
            before,after=remaster_video_audio_two_pass(draft,tmpout)
            loudness=float(after["input_i"])
            truepeak=float(after["input_tp"])
            if not (-18.5<=loudness<=-14.0 and truepeak<=-1.2):
                raise RuntimeError(
                    f"Measured 2-pass loudness gate failed: {loudness} LUFS / {truepeak} dBTP")
            output=inspect(tmpout)
            if abs(output["durationSeconds"]-sum(durations))>.55:
                raise RuntimeError("Audio/video duration discrepancy beyond 550ms")
            os.replace(tmpout,final)
        return {"status":"RENDERED","filePath":f"generated/videos/{FILENAME}",
                "integratedLufs":loudness,"truePeakDbtp":truepeak,
                "sourceIntegratedLufs":float(before["input_i"]),**output}
    finally:
        release_tts_resources()
