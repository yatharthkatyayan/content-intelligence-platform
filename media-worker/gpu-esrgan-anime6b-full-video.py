"""Bounded, standalone, full-frame Anime 6B comparison and movie encoder.

Runs on a PREBUILT CUDA PyTorch image with ffmpeg+ffprobe. No pip/bootstrap.
Usage: python -u gpu-esrgan-anime6b-full-video.py INPUT.mp4 OUTPUT.mp4
       --mode trial | full --max-runtime-sec 1100
Input: 1080x1080 24000/1001 MP4. Output: 1080x1080 MP4, audio stream copied.
NEVER silently accept unsupported input formats or a model weight mismatch.
This is a candidate visual finisher, not an automatic production promoter.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

URL = ("https://github.com/xinntao/Real-ESRGAN/releases/download/"
       "v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth")
MODEL = "RealESRGAN_x4plus_anime_6B"
WIDTH = HEIGHT = 1080
BYTES_PER_FRAME = WIDTH * HEIGHT * 3
FPS = "24000/1001"
MAX_FRAMES = 1800
MAX_SECONDS = 72.0
MAX_MODEL_BYTES = 30_000_000


def log(kind, **fields):
    print("ANIME6B_"+kind+" "+json.dumps(fields,sort_keys=True),flush=True)


def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()


def metadata(path):
    command=["ffprobe","-v","error","-select_streams","v:0",
             "-show_entries","stream=width,height,avg_frame_rate,nb_frames,duration",
             "-of","json",str(path)]
    p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                     timeout=15,check=True,text=True)
    streams=json.loads(p.stdout).get("streams") or []
    if len(streams)!=1:
        raise RuntimeError("Video stream count must be 1")
    v=streams[0]
    duration=float(v.get("duration") or 0)
    frames=int(v.get("nb_frames") or round(duration*24000/1001))
    if (v.get("width")!=WIDTH or v.get("height")!=HEIGHT
        or v.get("avg_frame_rate")!=FPS
        or not 69.0<=duration<=MAX_SECONDS
        or not 1600<=frames<=MAX_FRAMES):
        raise ValueError("Unexpected Ryu native-square 70s source metadata "+str(v))
    return {"durationSeconds":duration,"frames":frames,"frameRate":FPS,
            "width":WIDTH,"height":HEIGHT}


def get_weight(cache):
    cache.mkdir(parents=True,exist_ok=True)
    dst=cache/"RealESRGAN_x4plus_anime_6B.pth"
    if not dst.exists():
        log("WEIGHT_DOWNLOAD_START")
        tmp=cache/"6b.partial"
        try:
            with urlopen(URL,timeout=25) as f,tmp.open("wb") as o:
                size=0
                while True:
                    b=f.read(262144)
                    if not b:break
                    size+=len(b)
                    if size>MAX_MODEL_BYTES:raise ValueError("Model download too large")
                    o.write(b)
            if size<1_000_000:raise ValueError("Weights unexpectedly tiny")
            os.replace(tmp,dst)
        finally:
            tmp.unlink(missing_ok=True)
    if not 1_000_000<=dst.stat().st_size<=MAX_MODEL_BYTES:
        raise ValueError("Model weight size outside limits")
    log("WEIGHT_READY",bytes=dst.stat().st_size,sha256=sha(dst))
    return dst


def build_model(torch):
    from torch import nn
    from torch.nn import functional as F
    class RDB(nn.Module):
        def __init__(self,nf=64,gc=32):
            super().__init__()
            self.conv1=nn.Conv2d(nf,gc,3,1,1)
            self.conv2=nn.Conv2d(nf+gc,gc,3,1,1)
            self.conv3=nn.Conv2d(nf+gc*2,gc,3,1,1)
            self.conv4=nn.Conv2d(nf+gc*3,gc,3,1,1)
            self.conv5=nn.Conv2d(nf+gc*4,nf,3,1,1)
            self.lrelu=nn.LeakyReLU(negative_slope=0.2,inplace=True)
        def forward(self,x):
            x1=self.lrelu(self.conv1(x))
            x2=self.lrelu(self.conv2(torch.cat((x,x1),1)))
            x3=self.lrelu(self.conv3(torch.cat((x,x1,x2),1)))
            x4=self.lrelu(self.conv4(torch.cat((x,x1,x2,x3),1)))
            x5=self.conv5(torch.cat((x,x1,x2,x3,x4),1))
            return x+x5*0.2
    class RRDB(nn.Module):
        def __init__(self,nf=64,gc=32):
            super().__init__()
            self.rdb1=RDB(nf,gc)
            self.rdb2=RDB(nf,gc)
            self.rdb3=RDB(nf,gc)
        def forward(self,x):
            return x+(self.rdb3(self.rdb2(self.rdb1(x)))-x)*0.2
    class RRDBNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.scale=4
            self.conv_first=nn.Conv2d(3,64,3,1,1)
            self.body=nn.Sequential(*(RRDB() for _ in range(6)))
            self.conv_body=nn.Conv2d(64,64,3,1,1)
            self.conv_up1=nn.Conv2d(64,64,3,1,1)
            self.conv_up2=nn.Conv2d(64,64,3,1,1)
            self.conv_hr=nn.Conv2d(64,64,3,1,1)
            self.conv_last=nn.Conv2d(64,3,3,1,1)
            self.lrelu=nn.LeakyReLU(negative_slope=0.2,inplace=True)
        def forward(self,x):
            feat=self.conv_first(x)
            feat=feat+self.conv_body(self.body(feat))
            feat=self.lrelu(self.conv_up1(F.interpolate(feat,scale_factor=2,mode="nearest")))
            feat=self.lrelu(self.conv_up2(F.interpolate(feat,scale_factor=2,mode="nearest")))
            out=self.conv_last(self.lrelu(self.conv_hr(feat)))
            return out
    return RRDBNet()


def load_model(weights,torch):
    model=build_model(torch)
    state=torch.load(str(weights),map_location="cpu",weights_only=True)
    state=state.get("params_ema",state.get("params",state))
    model.load_state_dict(state,strict=True)
    model.to("cuda:0").eval()
    log("CUDA_MODEL_READY",name=MODEL,device=torch.cuda.get_device_name(0))
    return model


def enhance(frame,torch,model,tile=256,pad=16):
    from torch.nn import functional as F
    source=torch.frombuffer(bytearray(frame),dtype=torch.uint8).reshape(HEIGHT,WIDTH,3)
    source=source.float().div_(255)
    output=torch.empty((HEIGHT,WIDTH,3),dtype=torch.uint8,device="cpu")
    with torch.inference_mode():
        for y in range(0,HEIGHT,tile):
            for x in range(0,WIDTH,tile):
                x0=max(0,x-pad); y0=max(0,y-pad)
                x1=min(WIDTH,x+tile+pad); y1=min(HEIGHT,y+tile+pad)
                chunk=source[y0:y1,x0:x1].permute(2,0,1)[None].to("cuda:0")
                # Model is x4, but we intentionally return to native1080 for
                # identical framing and placement to the existing Ryu master.
                result=model(chunk).clamp_(0,1)
                sx=(x-x0)*4;sy=(y-y0)*4
                w=min(tile,WIDTH-x);h=min(tile,HEIGHT-y)
                small=F.interpolate(result[:,:,sy:sy+4*h,sx:sx+4*w],
                                   size=(h,w),mode="bicubic",
                                   align_corners=False,antialias=True)
                output[y:y+h,x:x+w]=small[0].permute(1,2,0).mul(255).round().clamp(0,255).to(torch.uint8).cpu()
    return output.contiguous().numpy().tobytes()


def read_exact(pipe,n):
    chunks=[];remaining=n
    while remaining>0:
        part=pipe.read(remaining)
        if not part:break
        chunks.append(part);remaining-=len(part)
    return b"".join(chunks)


def process(src,dst,mode,max_runtime_sec,tile):
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("PREBUILT_FFMPEG_MISSING: abort instead of expensive apt setup")
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("PREBUILT_CUDA_UNAVAILABLE: abort without pip installs")
    a=torch.ones((32,32),device="cuda:0")
    torch.cuda.synchronize()
    assert bool((a@a).isfinite().all().item())
    log("CUDA_SMOKE_OK",gpu=torch.cuda.get_device_name(0),torch=torch.__version__)
    props=metadata(src)
    log("SOURCE_VALIDATED",sourceSha256=sha(src),**props)
    model=load_model(get_weight(dst.parent/"models"),torch)
    end_frames=24 if mode=="trial" else props["frames"]
    start=time.monotonic()
    decode=subprocess.Popen(["ffmpeg","-nostdin","-v","error","-i",str(src),
                             "-map","0:v:0","-pix_fmt","rgb24","-f","rawvideo","-"],
                            stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    partial=dst.with_suffix(".partial.mp4")
    partial.unlink(missing_ok=True)
    encode=subprocess.Popen(
        ["ffmpeg","-nostdin","-v","error","-y",
         "-f","rawvideo","-pix_fmt","rgb24","-s:v","1080x1080","-r",FPS,
         "-i","pipe:0","-i",str(src),
         "-map","0:v:0","-map","1:a:0?","-c:v","libx264",
         "-preset","veryfast","-crf","17","-pix_fmt","yuv420p",
         "-c:a","copy","-shortest","-movflags","+faststart",
         str(partial)],
        stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    completed=0
    try:
        for idx in range(end_frames):
            if time.monotonic()-start>max_runtime_sec:
                raise TimeoutError("GPU_RUNNING_WALL_GUARD")
            buf=read_exact(decode.stdout,BYTES_PER_FRAME)
            if len(buf)!=BYTES_PER_FRAME:
                raise RuntimeError("Input decode reached EOF unexpectedly at frame "+str(idx))
            finished=enhance(buf,torch,model,tile=tile)
            encode.stdin.write(finished)
            completed+=1
            elapsed=time.monotonic()-start
            if completed in (1,8,24) or completed%24==0:
                log("FRAME_PROGRESS",frames=completed,total=end_frames,elapsedSec=round(elapsed,2),
                    averageFps=round(completed/max(.01,elapsed),3))
            if mode=="full" and completed==24:
                prediction=(elapsed/24)*end_frames
                log("RUN_PROJECTION",seconds=round(prediction,1),limitSeconds=max_runtime_sec)
                if prediction>max_runtime_sec*.80:
                    raise TimeoutError("FULL_DURATION_PREDICTION_EXCEEDS_BUDGET_GUARD")
        encode.stdin.close()
        rc=encode.wait(timeout=80)
        if rc!=0:raise RuntimeError("GPU_VIDEO_ENCODE_FAILED code "+str(rc))
        if not partial.exists() or partial.stat().st_size<200_000:
            raise RuntimeError("GPU_VIDEO_ARTIFACT_EMPTY")
        os.replace(partial,dst)
        log("COMPLETED",frames=completed,elapsedSec=round(time.monotonic()-start,2),
            outputBytes=dst.stat().st_size,outputSha256=sha(dst))
    finally:
        if encode.poll() is None:
            encode.kill()
        if decode.poll() is None:
            decode.kill()
        if decode.stdout:decode.stdout.close()
        if encode.stdin and not encode.stdin.closed:encode.stdin.close()
        if encode.poll() is None:encode.wait(timeout=7)
        if decode.poll() is None:decode.wait(timeout=7)


def cli(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--mode",choices=("trial","full"),default="trial")
    p.add_argument("--max-runtime-sec",type=int,default=980)
    p.add_argument("--tile",type=int,choices=(96,128,192,256),default=256)
    args=p.parse_args(argv)
    if not 20<=args.max_runtime_sec<=1250:
        p.error("Runtime must be bounded to <=1250 seconds")
    if args.input.resolve()==args.output.resolve():
        p.error("Cannot modify the original source")
    return args


if __name__=="__main__":
    try:
        opts=cli()
        process(opts.input,opts.output,opts.mode,opts.max_runtime_sec,opts.tile)
    except Exception as e:
        log("FAILED",type=type(e).__name__,error=str(e)[-550:])
        raise SystemExit(1)
