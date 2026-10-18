"""Bounded offline stickman Short proof of concept for the local media worker.

Fixed storyboard and fixed basename only. No caller paths, commands, scripts, URLs,
network downloads, YouTube operations, or dependency on anime preprocessing.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
DEST_NAME = "stickman-two-minute-rule-vertical-worker-v1.mp4"
BG, INK = (250, 248, 243), (30, 39, 57)
BLUE, CORAL, GREEN = (68, 101, 233), (243, 119, 87), (66, 171, 134)
WHITE, PALE = (255, 255, 255), (229, 227, 219)
SCENES = (
    ("TOO MUCH TO DO?", "The overwhelm trap",
     "Ever stare at a huge to-do list... and do absolutely nothing?", "stuck"),
    ("THE FIRST STEP", "Feels bigger than it is",
     "It's not the work. It's the size of the first step.", "mountain"),
    ("JUST 2 MINUTES", "Shrink the starting line",
     "Try a two-minute start. Make the task ridiculously small.", "timer"),
    ("ONE TINY ACTION", "Not the whole project",
     "Open the book. Write one sentence. Or put your shoes on.", "tasks"),
    ("MOMENTUM BUILDS", "Small action, real progress",
     "Starting creates momentum. And momentum makes the next step easier.", "momentum"),
    ("START SMALL.", "Two minutes today. Go.",
     "Don't promise to finish. Promise to start... for two minutes.", "finish"),
)
_FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size: int, bold: bool = False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(_FONT_DIR / name), size)


def clamp(value: float) -> float:
    return max(0.0, min(1.0, value))


def ease(t: float) -> float:
    t = clamp(t)
    return t * t * (3 - 2 * t)


def center(draw: ImageDraw.ImageDraw, x: float, y: float, line: str,
           size: int, color=INK, bold=True):
    f = font(size, bold)
    bb = draw.textbbox((0, 0), line, font=f)
    draw.text((round(x - (bb[2] - bb[0]) / 2), round(y)), line, fill=color, font=f)


def pill(draw, bbox, fill, outline=None, radius=14):
    draw.rounded_rectangle(tuple(map(int, bbox)), radius=radius, fill=fill,
                           outline=outline, width=2)


def figure(draw, x, y, t, mood="idle", scale=1.0):
    """Simple expressive, posed stick figure; body moves and reacts by scene."""
    bob = 3 * math.sin(t * 7) if mood in ("happy", "run") else 0
    cx, hy = x, y - 140 * scale + bob
    if mood == "slump":
        cx -= 25 * scale
    head_r = 26 * scale
    stroke = max(4, round(8 * scale))
    draw.ellipse((x-43*scale,y+82*scale,x+43*scale,y+90*scale),
                 fill=(224, 222, 216))
    chest = (cx, y - 101*scale + bob)
    hip = (x, y)
    def segment(a, b):
        draw.line((a[0], a[1], b[0], b[1]), fill=INK, width=stroke)
    segment(chest, hip)
    if mood == "celebrate":
        arms = ((cx-45*scale,chest[1]-70*scale),
                (cx+45*scale,chest[1]-70*scale))
    elif mood == "point":
        arms = ((cx-40*scale,chest[1]+39*scale),
                (cx+64*scale,chest[1]-38*scale))
    elif mood == "think":
        arms = ((cx-40*scale,chest[1]+37*scale),
                (cx+12*scale,hy+20*scale))
    elif mood == "run":
        swing=math.sin(t*10)*27*scale
        arms = ((cx-40*scale,chest[1]+swing),
                (cx+40*scale,chest[1]-swing))
    else:
        arms = ((cx-39*scale,chest[1]+45*scale),
                (cx+39*scale,chest[1]+45*scale))
    for arm in arms:
        segment(chest, arm)
    swing = math.sin(t*10)*25*scale if mood == "run" else 0
    segment(hip, (x-37*scale+swing,y+90*scale))
    segment(hip, (x+37*scale-swing,y+90*scale))
    draw.ellipse((cx-head_r,hy-head_r,cx+head_r,hy+head_r),
                 fill=BG,outline=INK,width=stroke)
    for eye_x in (cx-9*scale,cx+9*scale):
        draw.ellipse((eye_x-2*scale,hy-5*scale,eye_x+2*scale,hy-1*scale),
                     fill=INK)
    draw.arc((cx-12*scale,hy-1*scale,cx+12*scale,hy+16*scale),
             0 if mood in ("happy","celebrate","run") else 180,
             180 if mood in ("happy","celebrate","run") else 345,
             fill=INK, width=3)


def wrap_lines(draw, text: str, max_width=446, size=25):
    f=font(size,True)
    lines=[]
    line=""
    for word in text.split():
        trial=(line+" "+word).strip()
        if line and draw.textbbox((0,0),trial,font=f)[2]>max_width:
            lines.append(line)
            line=word
        else:
            line=trial
    if line:
        lines.append(line)
    return lines


def frame(scene: int, sec: float, duration: float) -> Image.Image:
    title, sub, speech, motif = SCENES[scene]
    pct=clamp(sec/duration)
    im=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(im)
    d.ellipse((-220,190,165,590),fill=(245,242,234))
    d.ellipse((415,265,690,585),fill=(245,242,234))
    d.rounded_rectangle((26,28,514,930),radius=28,outline=PALE,width=2)
    pill(d,(50,49,169,85),INK)
    center(d,109,58,"MIND / 01",14,WHITE)
    d.text((386,58),"SHORT STORY",fill=(114,115,120),font=font(12,True))
    for j in range(len(SCENES)):
        x=68+j*68
        pill(d,(x,110,x+56,117),BLUE if j<=scene else PALE,radius=3)
    center(d,270,153,title,36 if len(title)>16 else 42)
    center(d,270,212,sub,21,(107,113,125),False)
    if motif=="stuck":
        figure(d,166,560,sec,"slump",1.15)
        for i,w in enumerate(("EMAILS","WORK","EXERCISE","STUDY")):
            x=255+9*math.sin(sec*1.9+i)
            y=300+i*76+7*math.cos(sec*2+i)
            pill(d,(x,y,x+186,y+58),WHITE,PALE)
            d.rectangle((x+14,y+19,x+34,y+39),outline=CORAL,width=3)
            d.text((x+44,y+18),w,fill=INK,font=font(18,True))
        center(d,174,660,"...WHERE DO I START?",15,CORAL)
    elif motif=="mountain":
        k=1-0.42*ease((sec-1)/max(duration-1.5,1))
        x,y=334,630
        d.polygon(((x-175*k,y),(x,y-270*k),(x+175*k,y)),
                  fill=(222,226,245))
        d.line(((x-175*k,y),(x,y-270*k),(x+175*k,y)),fill=BLUE,width=6)
        center(d,x,y-200*k,"BIG",27,BLUE)
        figure(d,142,560,sec,"think",1.05)
        d.line((80,670,470,670),fill=PALE,width=3)
        d.ellipse((133,656,161,684),fill=CORAL)
        d.ellipse((447,657,471,681),fill=GREEN)
    elif motif=="timer":
        d.ellipse((184,304,435,555),fill=(236,240,255),outline=BLUE,width=9)
        d.arc((194,314,425,545),-90,-90+round(360*pct),fill=CORAL,width=17)
        center(d,309,373,"02:00",64,BLUE)
        center(d,310,461,"TINY START",19)
        figure(d,111,582,sec,"point",0.85)
        d.line((74,683,473,683),fill=PALE,width=3)
        x=250+174*ease(pct)
        d.ellipse((x,646,x+22,668),fill=GREEN)
    elif motif=="tasks":
        for j,label in enumerate(("BOOK","ONE LINE","SHOES")):
            x=46+151*j
            active=j<=int(pct*3+0.4)
            pill(d,(x,336,x+141,558),WHITE if active else (245,243,238),
                 GREEN if active else PALE,radius=18)
            if j==0:
                d.rectangle((x+41,391,x+100,465),outline=BLUE,width=5)
                d.line((x+71,392,x+71,464),fill=BLUE,width=3)
            if j==1:
                d.line((x+37,417,x+107,417),fill=BLUE,width=4)
                d.line((x+37,436,x+91,436),fill=BLUE,width=4)
                d.line((x+87,460,x+110,430),fill=CORAL,width=6)
            if j==2:
                d.arc((x+26,412,x+113,464),0,180,fill=BLUE,width=7)
                d.line((x+35,449,x+109,449),fill=BLUE,width=6)
            center(d,x+70,506,label,17)
            if active:
                d.ellipse((x+109,348,x+129,368),fill=GREEN)
        figure(d,269,650,sec,"celebrate",0.38)
    elif motif=="momentum":
        for j in range(5):
            x=63+j*92
            top=612-j*54
            pill(d,(x,top,x+79,687),(222,229,252) if j<4 else (205,241,227),
                 radius=8)
            d.line((x,top,x+79,top),fill=BLUE if j<4 else GREEN,width=6)
        figure(d,94+336*ease(pct),510-177*ease(pct),sec,"run",0.62)
        center(d,269,649,"START > REPEAT > GROW",19,GREEN)
    elif motif=="finish":
        figure(d,270,559,sec,"celebrate",1.28)
        for i in range(17):
            x=77+(i*43)%391+8*math.sin(sec*2+i)
            y=313+(i*59)%285+10*math.sin(sec*3+i)
            d.line((x,y,x+7,y+6),fill=(BLUE,GREEN,CORAL)[i%3],width=4)
        pill(d,(128,640,412,689),BLUE,radius=22)
        center(d,270,654,"YOUR 2-MIN CHALLENGE",18,WHITE)
    d.line((70,703,470,703),fill=PALE,width=2)
    lines=wrap_lines(d,speech)
    size=25
    if len(lines)>3:
        size=22
        lines=wrap_lines(d,speech,size=size)
    y=746-(len(lines)-2)*13
    for i,line in enumerate(lines[:3]):
        center(d,270,y+i*39,line,size)
    d.text((56,907),f"{scene+1:02d} / 06",fill=(121,123,126),font=font(14,True))
    d.text((382,907),"KEEP GOING >",fill=BLUE,font=font(12,True))
    return im


def _run(command: list[str], timeout: int = 120) -> str:
    result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          text=True,timeout=timeout,check=False)
    if result.returncode:
        raise RuntimeError(f"{command[0]} failed: {result.stderr[-800:]}")
    return result.stdout


def _audio(tmp: Path) -> tuple[list[float], Path]:
    executable=shutil.which("espeak-ng") or shutil.which("espeak")
    if not executable:
        raise RuntimeError("Offline espeak-ng missing from media-worker image")
    rate=22050
    sections=[]
    times=[]
    for j,(_,_,speech,_) in enumerate(SCENES):
        path=tmp/f"voice-{j:02d}.wav"
        _run([executable,"-v","en-us","-s","156","-p","46","-a","175",
              "-w",str(path),speech],timeout=40)
        with wave.open(str(path),"rb") as audio:
            if audio.getnchannels()!=1 or audio.getsampwidth()!=2 or audio.getframerate()!=rate:
                raise RuntimeError("Unexpected eSpeak WAV format")
            pcm=np.frombuffer(audio.readframes(audio.getnframes()),
                              dtype="<i2").astype(np.float32)/32768.0
        hold=.95 if j in (0,5) else .63
        times.append(len(pcm)/rate+hold)
        sections.extend([pcm,np.zeros(round(rate*hold),dtype=np.float32)])
    speech=np.concatenate(sections)
    if not 18<=len(speech)/rate<=48:
        raise RuntimeError("Narration length outside bounded 18–48 second preview")
    n=len(speech)
    music=np.zeros(n,dtype=np.float32)
    chords=((164.81,196,246.94),(174.61,220,261.63),
            (146.83,185,220),(164.81,196,246.94))
    for i in range(math.ceil(n/(4*rate))):
        a=i*4*rate
        b=min(n,(i+1)*4*rate)
        idx=np.arange(b-a,dtype=np.float32)/rate
        p,q,r=chords[i%len(chords)]
        tone=(np.sin(2*np.pi*p*idx)+.55*np.sin(2*np.pi*q*idx)
              +.36*np.sin(2*np.pi*r*idx))/2
        env=(np.minimum(idx/.35,1)*np.minimum((b-a)/rate-idx,.35)/.35).clip(0,1)
        music[a:b]+=tone*env*.018
    signal=np.clip(speech*.87+music,-.98,.98)
    begin=min(n,round(.1*rate))
    end=min(n,round(.6*rate))
    signal[:begin]*=np.linspace(0,1,begin)
    signal[-end:]*=np.linspace(1,0,end)
    dest=tmp/"voice-music.wav"
    with wave.open(str(dest),"wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes((signal*32767).astype("<i2").tobytes())
    return times,dest


def _inspect(output: Path):
    probe=json.loads(_run([
        "ffprobe","-v","error","-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,avg_frame_rate",
        "-of","json",str(output)],timeout=20))
    streams=probe["streams"]
    video=next((x for x in streams if x["codec_type"]=="video"),{})
    audio=next((x for x in streams if x["codec_type"]=="audio"),{})
    seconds=float(probe["format"]["duration"])
    if (video.get("width"),video.get("height"))!=(1080,1920):
        raise RuntimeError("Wrong vertical output geometry")
    if video.get("codec_name")!="h264" or audio.get("codec_name")!="aac":
        raise RuntimeError("Expected H.264 video and AAC narration audio")
    if not 18<=seconds<=49:
        raise RuntimeError("Out-of-bounds video duration")
    data=output.read_bytes()
    return {"durationSeconds":seconds,"sizeBytes":len(data),
            "sha256":hashlib.sha256(data).hexdigest(),
            "width":1080,"height":1920,"fps":FPS}


def render_stickman_preview(video_dir: Path) -> dict:
    """One fixed local user-visible preview, never an arbitrary-file renderer."""
    video_dir.mkdir(parents=True,exist_ok=True)
    output=video_dir/DEST_NAME
    if output.is_file():
        check=_inspect(output)
        return {"status":"ALREADY_PRESENT","filePath":f"generated/videos/{DEST_NAME}",
                **check}
    with tempfile.TemporaryDirectory(prefix="stickman-v0-",dir=video_dir) as td:
        tmp=Path(td)
        times,audio=_audio(tmp)
        tmp_out=tmp/DEST_NAME
        cmd=[
            "ffmpeg","-nostdin","-hide_banner","-loglevel","error","-y",
            "-f","rawvideo","-s",f"{W}x{H}","-pix_fmt","rgb24",
            "-r",str(FPS),"-i","pipe:0","-i",str(audio),
            "-vf","scale=1080:1920:flags=lanczos,format=yuv420p",
            "-c:v","libx264","-preset","veryfast","-crf","21",
            "-r",str(FPS),"-c:a","aac","-b:a","160k",
            "-ar","44100","-movflags","+faststart",
            "-shortest",str(tmp_out),
        ]
        process=subprocess.Popen(cmd,stdin=subprocess.PIPE,
                                 stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        try:
            for j,duration in enumerate(times):
                for f in range(round(duration*FPS)):
                    image=frame(j,f/FPS,duration)
                    process.stdin.write(image.tobytes())
            process.stdin.close()
            # Communicate cannot flush stdin after close, use wait + stderr read.
            code=process.wait(timeout=600)
            err=process.stderr.read().decode(errors="replace")
            if code:
                raise RuntimeError(f"Stickman FFmpeg failed ({code}): {err[-800:]}")
            metadata=_inspect(tmp_out)
            os.replace(tmp_out,output)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=10)
            if process.stdin and not process.stdin.closed:
                process.stdin.close()
            if process.stderr:
                process.stderr.close()
    return {"status":"RENDERED","filePath":f"generated/videos/{DEST_NAME}",
            **metadata}
