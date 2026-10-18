"""Original 2D stickman zombie survival Short for the local media worker.

No arbitrary script, path or network argument. Offline CPU visuals + Kokoro.
Self-contained scene beats; phrase captions use the actual measured TTS clips.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

from .tts_engine import KokoroTtsEngine, release_tts_resources

W, H, FPS = 540, 960, 24
OUTPUT_NAME = "stickman-zombie-survival-kokoro-cinematic-v1.mp4"
DARK = (8, 17, 30)
NAVY = (14, 30, 44)
SHADOW = (23, 44, 60)
SKY = (37, 65, 77)
INK = (235, 245, 248)
CYAN = (81, 232, 244)
LIME = (161, 240, 120)
RED = (255, 93, 103)
GOLD = (255, 203, 117)
MUTED = (145, 166, 176)

# A single measured Kokoro phrase per semantic scene means caption timing
# follows narration without relying on synthetic character-to-word timestamps.
BEATS = (
    ("THE WRONG RING",
     "The worst sound in a zombie outbreak? Your phone ringing.", "phone"),
    ("EMPTY STREET",
     "Mine went off in a street that looked completely empty.", "street"),
    ("THE CHASE",
     "Three heads snapped toward me. I ran.", "chase"),
    ("DEAD END",
     "A fence blocked the alley. Dead end.", "fence"),
    ("THE DISTRACTION",
     "I slid my phone under a car and triggered its alarm.", "slide"),
    ("CLIMB",
     "The zombies chased the noise. I climbed.", "climb"),
    ("SAFE?",
     "I dropped safely onto the other side.", "land"),
    ("ANOTHER RING",
     "Then my smartwatch lit up. Incoming call.", "watch"),
    ("YOUR MOVE",
     "Would you answer it?", "question"),
)
FONT_ROOT = Path("/usr/share/fonts/truetype/dejavu")
FONT_BOLD = FONT_ROOT / "DejaVuSans-Bold.ttf"
FONT_REG = FONT_ROOT / "DejaVuSans.ttf"


@lru_cache(maxsize=12)
def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT_REG), size)


def ease(t: float) -> float:
    t = min(1, max(0, t))
    return t*t*(3-2*t)


def mix(a: float, b: float, t: float) -> float:
    return a+(b-a)*ease(t)


def line(draw, xy, color=INK, width=5):
    draw.line(tuple(round(v) for v in xy), fill=color, width=width, joint="curve")


def rect(draw, box, fill, outline=None, radius=8, width=2):
    draw.rounded_rectangle(tuple(round(v) for v in box), radius=radius,
                           fill=fill, outline=outline, width=width)


def center(draw, y, text, size=25, color=INK, bold=True, x=270):
    f=font(size, bold)
    bb=draw.textbbox((0,0),text,font=f)
    draw.text((round(x-(bb[2]-bb[0])/2),round(y)),text,font=f,fill=color,
              stroke_width=0)


def ellipse(draw,x,y,r,fill=None,outline=None,width=2):
    draw.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),
                 fill=fill,outline=outline,width=width)


@lru_cache(maxsize=1)
def backdrop():
    im=Image.new("RGB",(W,H))
    p=im.load()
    for y in range(H):
        q=y/H
        col=(int(8+13*q), int(17+19*q),int(31+18*q))
        for x in range(W):
            p[x,y]=col
    return im


def skyline(d,t,scroll=0.0,light=False):
    # Layered moving skyline: building positions shift with virtual camera.
    d.ellipse((320,110,456,246),fill=(41,69,81))
    d.ellipse((333,118,444,230),fill=(69,92,95))
    for layer in range(2):
        stride=100 if layer==0 else 77
        offset=(-scroll*(.35 if layer==0 else .82))%stride
        for i in range(-2,10):
            x=round(i*stride+offset-70)
            h=190+(i*47+layer*63)%170
            bottom=690 if layer==0 else 750
            color=(16,36,51) if layer==0 else (21,48,61)
            d.rectangle((x,bottom-h,x+stride-7,bottom),fill=color)
            for wy in range(bottom-h+24,bottom-18,34):
                for wx in range(x+15,x+stride-12,28):
                    if ((wx//10+wy//12+i*13)%5)==0:
                        d.rectangle((wx,wy,wx+9,wy+13),
                                    fill=(62,80,73) if not light else GOLD)
    d.polygon(((0,676),(540,686),(540,895),(0,897)),fill=(26,47,61))
    line(d,(0,697,540,704),(69,92,99),2)
    for i in range(-2,10):
        x=i*124-int(scroll*2)%124
        line(d,(x,845,x+51,845),(87,103,109),4)


def street_lamp(d,x=420,y=635,blink=1):
    line(d,(x,y,x,y-320),(87,121,129),7)
    line(d,(x-9,y-321,x+44,y-330),(87,121,129),6)
    d.ellipse((x+31,y-342,x+74,y-324),fill=GOLD if blink else MUTED)
    if blink:
        d.polygon(((x+43,y-318),(x+76,y-318),(x+149,y-4),(x-21,y-4)),
                  fill=(39,57,62))


def rain(d,t,amount=28,shift=0):
    for k in range(amount):
        x=(k*73+int(t*(74+3*(k%4)))+shift)%600-30
        y=(k*137+int(t*230))%680+45
        line(d,(x,y,x-7,y+18),(79,112,124),1)


def sparks(d,x,y,t,color=RED,n=7,large=48):
    for k in range(n):
        a=(k/n)*math.tau+t*.6
        r=large*(.6+.4*math.sin(t*2+k)**2)
        line(d,(x+math.cos(a)*(r-6),y+math.sin(a)*(r-6),
                x+math.cos(a)*(r+5),y+math.sin(a)*(r+5)),
             color,3)


def phone(d,x,y,t,ring=False,scale=1):
    ww=34*scale;hh=63*scale
    rect(d,(x-ww/2,y-hh/2,x+ww/2,y+hh/2),(15,21,35),CYAN if ring else MUTED,7,3)
    rect(d,(x-ww*.35,y-hh*.3,x+ww*.35,y+hh*.28),
         (24,89,100) if ring else (33,54,60),radius=3)
    if ring:
        ellipse(d,x,y,7,RED)
        for j in (0,1):
            r=27*scale+14*j+6*math.sin(t*9)
            d.arc((x-r,y-r,x+r,y+r),-48,48,fill=RED,width=3)
            d.arc((x-r,y-r,x+r,y+r),132,228,fill=RED,width=3)


def draw_person(d,x,ground,t,role="human",pose="stand",s=1.0,facing=1):
    """Draw articulated original stick-character limbs with motion and reactions."""
    zombie=role=="zombie"
    c=LIME if zombie else CYAN
    stroke=max(4,int(7*s))
    run=math.sin(t*(8 if zombie else 12))
    bob=abs(math.sin(t*(8 if zombie else 12)))*7*s if pose in ("run","walk") else 0
    crouch=0
    if pose=="crouch":
        crouch=27*s
    if pose=="land":
        crouch=(24+26*(1-ease(t/1.2)))*s
    shoulder=(x+(-10 if pose=="run" else 5)*s,ground-124*s+bob+crouch)
    hip=(x,ground-60*s+bob+crouch)
    neck=(shoulder[0],shoulder[1]-9*s)
    head=(neck[0],neck[1]-39*s)
    if pose=="run":
        swing=52*s*run
        arms=((shoulder[0]-49*s,shoulder[1]+swing),
              (shoulder[0]+49*s,shoulder[1]-swing))
        legs=((hip[0]-44*s+36*s*run,ground+5*s),
              (hip[0]+44*s-36*s*run,ground+5*s))
    elif pose=="walk":
        swing=20*s*run
        arms=((shoulder[0]+65*s*facing,shoulder[1]+10*s+swing),
              (shoulder[0]-41*s*facing,shoulder[1]+19*s-swing))
        legs=((hip[0]-30*s+16*s*run,ground+5*s),
              (hip[0]+30*s-16*s*run,ground+5*s))
    elif pose=="panic":
        arms=((shoulder[0]-57*s,shoulder[1]-57*s),
              (shoulder[0]+60*s,shoulder[1]-54*s))
        legs=((x-39*s,ground),(x+39*s,ground))
    elif pose=="climb":
        arms=((x-28*s,shoulder[1]-80*s+12*s*math.sin(t*5)),
              (x+35*s,shoulder[1]-49*s-13*s*math.sin(t*5)))
        legs=((x-33*s,ground-30*s+18*s*math.sin(t*6)),
              (x+30*s,ground-15*s-18*s*math.sin(t*6)))
    elif pose=="crouch":
        arms=((shoulder[0]+62*s,shoulder[1]+35*s),
              (shoulder[0]-51*s,shoulder[1]+45*s))
        legs=((x-48*s,ground),(x+47*s,ground))
    elif pose=="land":
        arms=((shoulder[0]-53*s,shoulder[1]+30*s),
              (shoulder[0]+53*s,shoulder[1]+20*s))
        legs=((x-43*s,ground),(x+46*s,ground))
    elif pose=="call":
        arms=((shoulder[0]-41*s,shoulder[1]+42*s),
              (shoulder[0]+57*s,shoulder[1]-20*s))
        legs=((x-37*s,ground),(x+36*s,ground))
    else:
        arms=((shoulder[0]-40*s,shoulder[1]+43*s),
              (shoulder[0]+41*s,shoulder[1]+38*s))
        legs=((x-36*s,ground),(x+36*s,ground))
    ellipse(d,x,ground+9*s,38*s,(18,35,47))
    line(d,(*shoulder,*hip),c,stroke)
    for ex in arms:
        line(d,(*shoulder,*ex),c,stroke)
        ellipse(d,*ex,max(3,3*s),c)
    for ex in legs:
        line(d,(*hip,*ex),c,stroke)
    ellipse(d,*head,24*s,DARK,c,max(3,stroke-2))
    look=facing*(4 if pose in ("run","walk","call") else 0)
    for offset in (-9,9):
        ellipse(d,head[0]+offset*s+look,head[1]-2*s,3*s,
                LIME if zombie else INK)
    if zombie:
        line(d,(head[0]-10*s,head[1]+9*s,head[0]+7*s,head[1]+12*s),LIME,3)
        ellipse(d,head[0]+10*s,head[1]+9*s,4*s,RED)
    elif pose in ("panic","crouch"):
        ellipse(d,head[0],head[1]+11*s,5*s,RED)
    else:
        d.arc((head[0]-10*s,head[1]+3*s,head[0]+10*s,head[1]+18*s),
              3,175,fill=INK,width=2)


def fence(d,x=370,left=None):
    left=x if left is None else left
    d.rectangle((left,290,540,806),fill=(16,31,43))
    for xx in range(int(left),570,23):
        line(d,(xx,285,xx,807),(121,144,148),2)
    for yy in range(294,811,24):
        line(d,(left,yy,540,yy),(72,104,108),1)
    for xx in range(int(left)-30,580,35):
        for yy in range(302,782,36):
            line(d,(xx,yy,xx+22,yy+21),(62,88,98),1)
            line(d,(xx+22,yy,xx,yy+21),(62,88,98),1)
    line(d,(left,282,540,282),MUTED,6)
    line(d,(left,808,540,808),MUTED,6)
    rect(d,(left+12,458,left+60,497),(67,49,56),RED,4,2)


def car(d,x=355,y=747,t=0,alarm=False):
    # Compact 2D car with a legible under-car phone and flashing alarm.
    col=(71,76,93) if not alarm else ((150,57,66) if int(t*5)%2==0 else (46,83,111))
    d.polygon(((x-124,y-35),(x-75,y-104),(x+60,y-104),
               (x+110,y-35),(x+137,y-35),(x+137,y+17),(x-131,y+17)),
              fill=col)
    rect(d,(x-73,y-98,x+56,y-41),(29,57,72),CYAN,8,2)
    line(d,(x-9,y-100,x-9,y-40),MUTED,3)
    for xx in (x-84,x+86):
        ellipse(d,xx,y+17,22,DARK,(124,139,145),6)
    if alarm:
        ellipse(d,x+77,y-80,8,RED)
        for j in range(3):
            r=19+j*24+10*math.sin(t*7)**2
            d.arc((x+75-r,y-80-r,x+75+r,y-80+r),200,342,fill=RED,width=4)


def caption_lines(text,limit=405):
    words=text.split()
    d=ImageDraw.Draw(Image.new("RGB",(1,1)))
    result=[]
    current=""
    for word in words:
        test=(current+" "+word).strip()
        if current and d.textbbox((0,0),test,font=font(24))[2]>limit:
            result.append(current)
            current=word
        else:
            current=test
    if current:
        result.append(current)
    return result


def overlay(d,idx,speech,t):
    # No full-slide paragraphs. Exact narrated sentence within a safe caption area.
    rect(d,(35,39,505,100),(15,29,43),outline=(42,70,78),radius=17)
    d.text((55,57),"SURVIVAL / 001",font=font(14),fill=LIME)
    d.text((423,58),f"{idx+1:02d} / 09",font=font(13),fill=MUTED)
    header=BEATS[idx][0]
    center(d,128,header,33 if len(header)<14 else 29,
           RED if idx in (0,3,7) else CYAN)
    d.rectangle((59,718,480,861),fill=(11,23,36))
    line(d,(60,719,478,719),(59,92,99),2)
    lines=caption_lines(speech)
    # Long beats can use three lines; large fonts remain readable at 1080p.
    size=24 if len(lines)<=3 else 20
    if len(lines)>3:
        words=speech.split()
        midway=max(1,len(words)//2)
        lines=[ " ".join(words[:midway]), " ".join(words[midway:]) ]
        size=19
    top=751-(len(lines)-2)*14
    for i,part in enumerate(lines):
        center(d,top+36*i,part,size,INK)
    for i in range(9):
        x=63+i*46
        rect(d,(x,880,x+36,886),CYAN if i<=idx else (46,72,77),radius=3)


def scene_frame(idx,t,duration):
    p=min(1,t/max(duration,.01))
    im=backdrop().copy()
    d=ImageDraw.Draw(im)
    mode=BEATS[idx][2]
    scroll=(t*155) if mode=="chase" else (t*26 if mode in ("street","fence") else 0)
    skyline(d,t,scroll,mode=="street")
    rain(d,t,shift=idx*37)
    if mode=="phone":
        street_lamp(d,421,685)
        draw_person(d,315,697,t,"human","call",1.02)
        phone(d,382+4*math.sin(t*17),494+3*math.cos(t*17),t,True,1.6)
        for zz in (105,158):
            ellipse(d,zz,485,6,LIME)
            ellipse(d,zz+14,484,6,LIME)
        center(d,278,"INCOMING CALL",18,RED)
    elif mode=="street":
        street_lamp(d,185,674,blink=False)
        draw_person(d,145,720,t,"human","panic",.98)
        for j in range(3):
            x=mix(630+j*75,345+j*53,p)
            draw_person(d,x,731-j*10,t+j,"zombie","walk",.81-j*.05,-1)
        sparks(d,145,448,t,RED,8,31)
    elif mode=="chase":
        # Foreground action/leg cycles + street light streaks imply real velocity.
        for j in range(10):
            y=350+j*46
            v=(j*83-int(t*240))%650-70
            line(d,(v,y,v-65,y+13),(53,87,97),3)
        draw_person(d,205+7*math.sin(t*8),711,t,"human","run",1.2,-1)
        for j in range(3):
            x=405+j*77-95*ease(p)
            draw_person(d,x,722-j*19,t+j*.5,"zombie","walk",.92-j*.12,-1)
        for i in range(5):
            line(d,(84+i*11,710+i*7,130+i*11,710+i*7),(104,125,126),2)
    elif mode=="fence":
        draw_person(d,mix(100,332,p*.5),719,t,"human",
                    "run" if p<.47 else "panic",1.11,1)
        fence(d,381)
        for j in range(2):
            x=mix(-115-j*100,95-j*50,p)
            draw_person(d,x,719,t+j,"zombie","walk",.78,1)
        if p>.5:
            sparks(d,378,493,t,GOLD,5,25)
    elif mode=="slide":
        car(d,340,731,t)
        draw_person(d,113,747,t,"human","crouch",.95,1)
        # Sliding phone and a curved throw/slip trail below the vehicle.
        x=mix(178,367,p*.7)
        y=694-26*math.sin(p*math.pi) if p<.6 else 698
        phone(d,x,y,t,p>.73,.48)
        line(d,(x-46,y+25,x-8,y+25),CYAN,3)
        if p>.65:
            car(d,340,731,t,alarm=True)
            center(d,341,"WEE-OO! WEE-OO!",19,RED)
    elif mode=="climb":
        car(d,158,743,t,alarm=True)
        for j in range(3):
            x=mix(520-j*62,205+j*24,p)
            draw_person(d,x,740,t+j,"zombie","walk",.75-j*.03,-1)
        # Shift fence behind hero. Rig climbs against visible rungs.
        fence(d,346)
        progress=ease(p)
        cy=730-282*progress
        draw_person(d,416,cy,t,"human","climb",.86,1)
        sparks(d,177,636,t,RED,6,40)
    elif mode=="land":
        for j in range(2):
            draw_person(d,53+j*70,720,t+j,"zombie","walk",.63,1)
        fence(d,188)
        cy=mix(390,721,min(1,p*1.6))
        draw_person(d,357,cy,t,"human","land" if p>.5 else "panic",1.0,1)
        if p>.5:
            center(d,432,"MADE IT.",24,LIME)
    elif mode=="watch":
        draw_person(d,340,729,t,"human","call",.95,-1)
        # Extreme foreground watch: a clean graphic insert, not a text slide.
        d.line((71,550,226,498),fill=CYAN,width=30)
        rect(d,(111,382,260,538),(18,39,51),CYAN,19,6)
        rect(d,(123,394,249,525),(39,71,79),radius=13)
        center(d,439,"CALL",33,RED,x=185)
        ellipse(d,187,487,10,RED)
        for k in range(2):
            r=86+26*k+5*math.sin(t*9)
            d.arc((187-r,457-r,187+r,457+r),-62,30,fill=RED,width=3)
        for xx in (417,464):
            ellipse(d,xx,368,5,LIME)
            ellipse(d,xx+14,368,5,LIME)
    elif mode=="question":
        for j,x in enumerate((85,165,420,475)):
            ellipse(d,x,451+(j%2)*50,8,LIME)
            ellipse(d,x+20,451+(j%2)*50,8,LIME)
        draw_person(d,275,724,t,"human","panic",1.19)
        sparks(d,279,513,t,RED,10,60)
        center(d,287,"ANSWER IT?",37,RED)
        # Fast ominous dark pulses without hard photo flashes.
        if int(t*4)%3==1:
            d.rectangle((0,226,540,251),fill=(45,48,61))
    overlay(d,idx,BEATS[idx][1],t)
    return im


def command(args,timeout=150):
    result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          encoding="utf-8",errors="replace",timeout=timeout,check=False)
    if result.returncode:
        raise RuntimeError(f"{args[0]} failed: {result.stderr[-1300:]}")
    return result.stdout


def _narration(work):
    # Never select TTS_ENGINE env fallback. The user explicitly requested Kokoro.
    engine=KokoroTtsEngine()
    engine.voice="am_michael"
    engine.lang_code="a"
    engine.speed=1.12
    buffers=[]
    durations=[]
    sample_rate=24000
    for i,(_,text,_) in enumerate(BEATS):
        out=work/f"kokoro-scene-{i}.wav"
        engine.synthesize(text,out,voice=engine.voice)
        audio,rate=sf.read(str(out),always_2d=False,dtype="float32")
        if rate!=sample_rate:
            raise RuntimeError(f"Kokoro unexpectedly returned {rate}Hz (expected 24000)")
        if getattr(audio,"ndim",0)!=1 or len(audio)<sample_rate//2:
            raise RuntimeError(f"Kokoro narration missing/invalid in scene {i}")
        if not np.all(np.isfinite(audio)):
            raise RuntimeError("Nonfinite Kokoro output")
        silence=.3 if i not in (2,5,8) else .43
        buffers.extend((audio,np.zeros(round(sample_rate*silence),dtype=np.float32)))
        durations.append((len(audio)/sample_rate)+silence)
    speech=np.concatenate(buffers)
    secs=len(speech)/sample_rate
    if not 20<=secs<=59:
        raise RuntimeError(f"Unexpected Kokoro story duration {secs:.2f}s (20-59 required)")
    return speech,durations,sample_rate


def _mix_audio(work,speech,durations,rate):
    total=len(speech)
    secs=np.arange(total,dtype=np.float32)/rate
    # Original synthesized nondiegetic ambient soundtrack: no external music.
    drone=(.52*np.sin(2*np.pi*56*secs)+.29*np.sin(2*np.pi*84*secs)
           +.16*np.sin(2*np.pi*112*secs))*.028
    # Slow tension pulses; subtly duck effects under the narration.
    pulse=np.sin(2*np.pi*(.8*secs+secs*secs*.002))
    drone += np.maximum(pulse,0)**7*.009
    def tone(start,end,freq,amp=.08,mod=0):
        lo=max(0,int(start*rate)); hi=min(total,int(end*rate))
        if hi<=lo:return
        local=np.arange(hi-lo,dtype=np.float32)/rate
        wave=np.sin(2*np.pi*(freq*local+mod*local*local))
        env=np.minimum(1,local/.035)*np.minimum(1,((hi-lo)/rate-local)/.11)
        drone[lo:hi]+=wave*np.maximum(env,0)*amp
    cursor=0
    for i,duration in enumerate(durations):
        if i in (0,1,7,8):
            tone(cursor+.25,cursor+.45,800,.065)
            tone(cursor+.53,cursor+.72,950,.055)
        if i in (4,5):
            for j in range(5):
                tone(cursor+j*.65,cursor+j*.65+.25,570 if j%2 else 690,.05)
        if i in (2,3):
            tone(cursor+.2,cursor+.35,130,.035)
        cursor+=duration
    speech_peak=float(np.max(np.abs(speech)))
    speech_norm=speech/max(1.0,speech_peak/.82)
    soundtrack=np.clip(.86*speech_norm+drone,-.96,.96)
    fade_len=int(.18*rate)
    soundtrack[:fade_len]*=np.linspace(0,1,fade_len)
    tail_len=int(.36*rate)
    soundtrack[-tail_len:]*=np.linspace(1,0,tail_len)
    output=work/"mix-kokoro.wav"
    sf.write(output,soundtrack,rate)
    return output


def inspect(output: Path):
    meta=json.loads(command([
        "ffprobe","-v","error","-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
        "-of","json",str(output)],timeout=30))
    streams=meta["streams"]
    v=next((v for v in streams if v.get("codec_type")=="video"),{})
    a=next((v for v in streams if v.get("codec_type")=="audio"),{})
    duration=float(meta["format"]["duration"])
    if v.get("width")!=1080 or v.get("height")!=1920:
        raise RuntimeError("Wrong MP4 dimensions")
    if v.get("codec_name")!="h264" or v.get("avg_frame_rate")!="24/1":
        raise RuntimeError("Wrong MP4 video encoder/framerate")
    if a.get("codec_name")!="aac":
        raise RuntimeError("Kokoro narrated AAC track not present")
    if not 20<=duration<=59.5:
        raise RuntimeError("Unexpected output MP4 duration")
    sha=hashlib.sha256()
    with output.open("rb") as file:
        while block:=file.read(1048576):
            sha.update(block)
    return {
        "durationSeconds":duration,
        "sizeBytes":output.stat().st_size,
        "sha256":sha.hexdigest(),
        "width":1080,"height":1920,"fps":FPS,
        "audioPresent":True,"ttsEngine":"kokoro","voice":"am_michael",
        "sceneCount":len(BEATS),
    }


def render(video_dir: Path):
    """Fixed, idempotent local review preview. Immutable prior outputs."""
    video_dir.mkdir(parents=True,exist_ok=True)
    target=video_dir/OUTPUT_NAME
    if target.exists():
        # Never re-render over another version; inspect existing output.
        meta=inspect(target)
        return {"status":"ALREADY_PRESENT",
                "filePath":f"generated/videos/{OUTPUT_NAME}",**meta}
    try:
        with tempfile.TemporaryDirectory(prefix="stickman-zombie-v1-",dir=video_dir) as temp:
            work=Path(temp)
            speech,durations,rate=_narration(work)
            audio=_mix_audio(work,speech,durations,rate)
            work_output=work/OUTPUT_NAME
            args=[
                "ffmpeg","-nostdin","-hide_banner","-loglevel","error","-y",
                "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
                "-r",str(FPS),"-i","pipe:0",
                "-i",str(audio),
                "-vf","scale=1080:1920:flags=lanczos,format=yuv420p",
                "-c:v","libx264","-preset","veryfast","-crf","20",
                "-c:a","aac","-b:a","160k","-ar","48000",
                "-movflags","+faststart","-shortest",str(work_output)
            ]
            proc=subprocess.Popen(args,stdin=subprocess.PIPE,
                                  stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            try:
                for i,duration in enumerate(durations):
                    for f in range(round(duration*FPS)):
                        im=scene_frame(i,f/FPS,duration)
                        proc.stdin.write(im.tobytes())
                proc.stdin.close()
                code=proc.wait(timeout=600)
                err=proc.stderr.read().decode(errors="replace")
                if code:
                    raise RuntimeError(f"Zombie render FFmpeg exit {code}: {err[-900:]}")
                meta=inspect(work_output)
                os.replace(work_output,target)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=10)
                if proc.stdin is not None and not proc.stdin.closed:
                    proc.stdin.close()
                if proc.stderr is not None:
                    proc.stderr.close()
        return {"status":"RENDERED",
                "filePath":f"generated/videos/{OUTPUT_NAME}",**meta}
    finally:
        release_tts_resources()


# V1 is immutable. V2 is a stream-copy audio-only revision justified by the
# measured -27.91 LUFS source and independently positive two-pass preview.
MASTER_NAME = "stickman-zombie-survival-kokoro-cinematic-mastered-v2.mp4"
V1_VERIFIED_SHA256 = (
    "be7c3c8cbc81d18b35ec8251ffac4583a5ac6578cd741d8f0bbdf4e19d9298d8"
)


def master_audio(video_dir: Path):
    """Only remaster this SHA-verified generated Short, no arbitrary file access."""
    src = video_dir / OUTPUT_NAME
    dst = video_dir / MASTER_NAME
    if not src.is_file():
        raise FileNotFoundError(f"Required zombie preview is absent: {OUTPUT_NAME}")
    original = inspect(src)
    if original["sha256"] != V1_VERIFIED_SHA256:
        raise RuntimeError("Zombie V1 source hash mismatch; refusing unverified remaster")
    if dst.exists():
        final = inspect(dst)
        if abs(final["durationSeconds"]-original["durationSeconds"])>.12:
            raise RuntimeError("Existing mastered V2 duration differs from source")
        return {"status":"ALREADY_PRESENT","filePath":f"generated/videos/{MASTER_NAME}",
                "sourceSha256":V1_VERIFIED_SHA256,**final}

    # Reuse the exact local worker's established tested EBU-R128 two-pass
    # master implementation. This copies the H.264 bitstream unchanged.
    from .main import remaster_video_audio_two_pass
    with tempfile.TemporaryDirectory(prefix="stickman-zombie-master-",dir=video_dir) as temp:
        target = Path(temp)/MASTER_NAME
        source_loudness, mastered_loudness = remaster_video_audio_two_pass(src,target)
        actual = float(mastered_loudness["input_i"])
        true_peak = float(mastered_loudness["input_tp"])
        if not (-18.5 <= actual <= -14.0 and true_peak <= -1.2):
            raise RuntimeError(
                f"Zombie audio mastering missed safe loudness/peak gate: {actual}, {true_peak}"
            )
        final = inspect(target)
        if abs(final["durationSeconds"]-original["durationSeconds"])>.12:
            raise RuntimeError("Audio mastering unexpectedly changed video duration")
        os.replace(target,dst)
    return {"status":"MASTERED","filePath":f"generated/videos/{MASTER_NAME}",
            "sourceSha256":V1_VERIFIED_SHA256,
            "sourceIntegratedLufs":float(source_loudness["input_i"]),
            "outputIntegratedLufs":actual,
            "outputTruePeakDbtp":true_peak,**final}
