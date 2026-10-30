"""EP003 five-minute review render. Exact canonical PNGs on Windows, no source modifications."""
from __future__ import annotations
import hashlib,json,os,re,subprocess,threading
from datetime import datetime,timezone
from pathlib import Path
from PIL import Image
from .derpy_episode03_batches import _folder
from .tts_engine import synthesize_speech,release_tts_resources

SCRIPT=Path(__file__).resolve().parents[1]/"assets"/"ep003"/"ww2-narration-v2_1.json"
NAME="EP003-WW2-Europes-Worst-Group-Chat-motion-review-r1.mp4"
WORK="ep003-ww2-motion-review-r1"
_LOCK=threading.Lock()
_RUNNING=False

def _status_path(root):
    return root/"work"/WORK/"status.json"

def _set(root,**updates):
    path=_status_path(root)
    path.parent.mkdir(parents=True,exist_ok=True)
    data=json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
    data.update(updates)
    data["updatedUtc"]=datetime.now(timezone.utc).isoformat()
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,indent=2),encoding="utf8")
    tmp.replace(path)

def status(root):
    p=_status_path(root)
    return json.loads(p.read_text(encoding="utf8")) if p.exists() else {"state":"NOT_STARTED","outputRelativeToGenerated":f"videos/{NAME}"}

def _cmd(argv,label,timeout=900):
    r=subprocess.run(argv,text=True,capture_output=True,timeout=timeout)
    if r.returncode:
        raise RuntimeError(f"{label}: ffmpeg failed ({r.returncode}): {r.stderr[-1400:]}")
    return r

def _duration(path):
    return float(_cmd(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(path)],"probe").stdout.strip())

def _sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""): h.update(b)
    return h.hexdigest()

def _sources(root):
    result=[]
    for n in range(1,121):
        batch=(n-1)//15+1
        path=_folder(root,batch)/f"EP003-WW2-I{n:03d}-STILL-v02.png"
        if not path.is_file() or path.is_symlink(): raise ValueError(f"Missing canonical Batch {batch} image I{n:03d}")
        with Image.open(path) as img:
            w,h=img.size
            img.verify()
        if w<1200 or h<675: raise ValueError(f"Unexpected dimensions for image {n}")
        result.append({"id":f"WW2-I{n:03d}","batch":batch,"path":path,"sha256":_sha(path),"width":w,"height":h})
    if len({v["sha256"] for v in result})<110: raise ValueError("Unexpected many identical source PNGs")
    return result

def _timestamp(s):
    cs=round(s*100)
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"

def _escape(t):
    return t.replace("\\","\\\\").replace("{","(").replace("}",")").replace("\n","\\N")

def _phrases(text):
    out=[];group=[]
    for word in text.split():
        group.append(word)
        if len(group)>=5 or (len(group)>=3 and word.endswith((".","!","?",";"))):
            out.append(" ".join(group));group=[]
    if group:
        if len(group)<3 and out: out[-1]+=" "+" ".join(group)
        else: out.append(" ".join(group))
    return out

def _subtitle_file(script,path):
    contents="""[Script Info]
Title: EP003 Five-Minute Illustrated Review
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CAP,DejaVu Sans,56,&H00FFFFFF,&H00FFFFFF,&H00152439,&H6A001327,-1,0,0,0,100,100,0,0,1,4,2,2,155,155,107,1
Style: TOP,DejaVu Sans,32,&H00FFFFFF,&H00FFFFFF,&H00152439,&H8B001327,-1,0,0,0,100,100,0,0,1,3,1,7,96,96,80,1
Style: YEAR,DejaVu Sans,51,&H0000DFFF,&H0000DFFF,&H00152439,&H8B001327,-1,0,0,0,100,100,0,0,1,4,1,9,95,105,79,1
Style: HERO,DejaVu Sans,73,&H00FFFFFF,&H00FFFFFF,&H00152439,&H84001327,-1,0,0,0,100,100,0,0,1,5,2,8,100,100,210,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev=[]
    for i,beat in enumerate(script["beats"]):
        start=i*10.0
        ev.append((1,start,start+10,"TOP",r"{\fad(220,200)}"+_escape((beat["section"]+" / "+beat["heading"]).upper())))
        year=re.search(r"\b(19(?:1[89]|[234]\d))\b",beat["narration"])
        if not year and 25<=i<=29: year=re.search("1939","1939")
        if year: ev.append((2,start,start+8.5,"YEAR",r"{\fad(250,300)}"+year.group()))
        chunks=_phrases(beat["narration"])
        weights=[max(1,len(c.replace(" ",""))) for c in chunks]
        cursor=start;total=sum(weights)
        for j,(chunk,w) in enumerate(zip(chunks,weights)):
            end=start+10 if j==len(chunks)-1 else cursor+10*w/total
            ev.append((5,cursor,end,"CAP",r"{\fad(85,85)}"+_escape(chunk)))
            cursor=end
    ev.append((3,0,3.7,"HERO",r"{\fad(200,420)}"+"EUROPE'S WORST GROUP CHAT"))
    for k in range(120):
        px=int(1920*(k+1)/120)
        drawing=r"{\an7\pos(0,1068)\p1\bord0\shad0\c&H00DFFF&}"+f"m 0 0 l {px} 0 {px} 6 0 6"+r"{\p0}"
        ev.append((0,k*2.5,(k+1)*2.5,"TOP",drawing))
    for lay,a,b,sty,t in sorted(ev,key=lambda x:(x[1],x[0])):
        contents+=f"Dialogue: {lay},{_timestamp(a)},{_timestamp(b)},{sty},,0,0,0,,{t}\n"
    path.write_text(contents,encoding="utf8")

def _voice(script,work,root):
    d=work/"voice";d.mkdir(parents=True,exist_ok=True)
    parts=[]
    for i,beat in enumerate(script["beats"],1):
        narration=beat["narration"]
        ident=hashlib.sha256((narration+"|"+os.getenv("TTS_ENGINE","kokoro")+"|"+os.getenv("KOKORO_VOICE","am_michael")).encode()).hexdigest()[:16]
        raw=d/f"B{i:02d}-{ident}-raw.wav";fit=d/f"B{i:02d}-{ident}-10s.wav"
        if not fit.is_file() or abs(_duration(fit)-10)>0.05:
            if not raw.is_file(): synthesize_speech(narration,raw)
            seconds=_duration(raw);tempo=seconds/9.85
            if not 0.5<=tempo<=2: raise ValueError(f"TTS beat {i} requires excessive speed change, {seconds:.2f}s")
            _cmd(["ffmpeg","-y","-loglevel","error","-i",str(raw),"-af",f"atempo={tempo:.6f},apad,atrim=duration=10,asetpts=PTS-STARTPTS","-ar","48000","-ac","2","-c:a","pcm_s16le",str(fit)],f"fit narration B{i:02d}")
        parts.append(fit)
        _set(root,stage="SYNTHESIZE_NARRATION",audioBeatsComplete=i)
    listing=work/"audio-list.txt"
    listing.write_text("".join("file '"+str(p).replace("'","'\\''")+"'\n" for p in parts),encoding="utf8")
    full=work/"narration-preview.wav"
    if not full.is_file() or abs(_duration(full)-300)>0.08:
        _cmd(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(listing),"-c:a","pcm_s16le",str(full)],"join narrator")
    return full

def _shot(image,path,n):
    x=(.40,.52,.61,.48)[(n-1)%4]
    y=(.48,.51,.47,.53)[(n-1)%4]
    z0=(1.025,1.031,1.018,1.030)[(n-1)%4]
    z=f"{z0:.3f}+0.00027*on" if n%3 else f"{z0+0.020:.3f}-0.00027*on"
    filt=("scale=2048:1152:force_original_aspect_ratio=increase:flags=lanczos,"
          "crop=2048:1152,"
          f"zoompan=z='{z}':x='(iw-iw/zoom)*{x:.3f}':y='(ih-ih/zoom)*{y:.3f}':d=1:s=1920x1080:fps=30,"
          "format=yuv420p")
    temp=path.with_suffix(".partial.mp4")
    _cmd(["ffmpeg","-y","-loglevel","error","-loop","1","-framerate","30","-i",str(image),"-vf",filt,
          "-frames:v","75","-an","-c:v","libx264","-preset","veryfast","-crf","19",
          "-pix_fmt","yuv420p","-r","30",str(temp)],f"render image {n}")
    temp.replace(path)

def _render(root):
    global _RUNNING
    try:
        script=json.loads(SCRIPT.read_text(encoding="utf8"))
        if len(script.get("beats",[]))!=30: raise ValueError("Expected 30 authoritative narration beats")
        images=_sources(root);work=_status_path(root).parent
        work.mkdir(parents=True,exist_ok=True)
        (work/"image-provenance.json").write_text(json.dumps([{k:v for k,v in im.items() if k!="path"} for im in images],indent=2),encoding="utf8")
        _set(root,stage="PREFLIGHT_PASSED",imagesVerified=120,imagesTotal=120)
        voice=_voice(script,work,root)
        _subtitle_file(script,work/"captions.ass")
        shots=work/"shots";shots.mkdir(exist_ok=True)
        for n,im in enumerate(images,1):
            clip=shots/f"I{n:03d}.mp4"
            if not clip.is_file() or abs(_duration(clip)-2.5)>.05: _shot(im["path"],clip,n)
            _set(root,stage="RENDERING_SHOTS",shotsRendered=n)
        listing=work/"shots-list.txt"
        listing.write_text("".join("file '"+str(shots/f"I{n:03d}.mp4").replace("'","'\\''")+"'\n" for n in range(1,121)),encoding="utf8")
        silent=work/"silent-300s.mp4"
        if not silent.is_file() or abs(_duration(silent)-300)>.12:
            _set(root,stage="JOINING_SHOTS")
            _cmd(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(silent)],"join visuals")
        _set(root,stage="ENCODING_CAPTIONS_AND_VOICE")
        out=root/"videos"/NAME
        out.parent.mkdir(parents=True,exist_ok=True)
        if out.exists(): raise ValueError("Output already exists; never overwrite approved render")
        temp=work/"final.partial.mp4"
        sub=str((work/"captions.ass").resolve()).replace("\\","/").replace(":","\\:").replace("'","\\'")
        _cmd(["ffmpeg","-y","-loglevel","error","-i",str(silent),"-i",str(voice),"-vf",f"ass='{sub}'",
              "-map","0:v:0","-map","1:a:0","-c:v","libx264","-preset","veryfast","-crf","18",
              "-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t","300","-movflags","+faststart",str(temp)],
             "final 1080p review encode",timeout=1800)
        d=_duration(temp)
        if abs(d-300)>.15: raise RuntimeError(f"Final duration mismatched: {d:.3f}s")
        temp.replace(out)
        _set(root,state="COMPLETED",stage="WINDOWS_MP4_RENDERED",durationSeconds=d,
             outputRelativeToGenerated=f"videos/{NAME}",sizeBytes=out.stat().st_size,sha256=_sha(out),
             syntheticVoiceTrack=True,captionTiming="PROVISIONAL_BEAT_WEIGHTED_NOT_WORD_ALIGNED")
    except Exception as error:
        _set(root,state="FAILED",stage="FAILED",error=f"{type(error).__name__}: {error}"[:1500])
    finally:
        try: release_tts_resources()
        except Exception: pass
        with _LOCK: _RUNNING=False

def start(root):
    global _RUNNING
    with _LOCK:
        if _RUNNING: return {**status(root),"reusedExisting":True}
        if (root/"videos"/NAME).exists(): return {**status(root),"alreadyExists":True}
        _RUNNING=True
        _set(root,state="PROCESSING",stage="INITIALIZING",shotsRendered=0,audioBeatsComplete=0,
             outputRelativeToGenerated=f"videos/{NAME}",error=None)
        threading.Thread(target=_render,args=(root,),daemon=True,name="ep003-ww2-render").start()
    return status(root)
