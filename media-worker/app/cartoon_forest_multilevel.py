"""Opt-in, source-grounded pastel-cartoon multilevel walk (Windows media worker).

A separate creative category prototype, not a Lanka/AMV production override.
Eight source-based RGBA props extracted non-destructively from a lossless
atlas, held at authored world positions in six actual depth ranges.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import subprocess
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException
from PIL import Image, ImageDraw, ImageFilter

router = APIRouter()
NAME = 'cartoon-forest-walk-multilevel-landscape-r1.mp4'
FORMAT = 'CARTOON_FOREST_MULTILEVEL_WALK_V1'
W,H,FPS,SECONDS = 1280,720,24,10.0
ATLAS_SHA='5d9664954bee26421f11c69ac5346c84fa6672176a1bb9517665c759f51f9951'
ATLAS_NAME='forest-walk-cartoon-source-props-v1.png'
REL='props/cartoon/forest-walk/v1'
RECTS={
 'pine_tree':(18,18,388,750),
 'olive_tree':(424,18,299,730),
 'bare_tree':(741,18,321,720),
 'walk_boy':(1080,18,341,660),
 'idle_boy':(1439,18,253,660),
 'hills':(1710,18,700,397),
 'bush':(18,786,390,230),
 'rocks':(426,786,380,227),
}
SOURCE_FILES={
 'pine_tree':'minimalist_evergreen_tree_cartoon.png',
 'olive_tree':'minimal_olive_canopy_cartoon_tree.png',
 'bare_tree':'minimalist_leafless_tree_asset.png',
 'walk_boy':'pensive_boy_walking_in_charcoal_hoodie.png',
 'idle_boy':'minimalist_white_haired_hoodie_character.png',
 'hills':'layered_pastel_mountain_landscape.png',
 'bush':'olive_cloud_shaped_cartoon_bush.png',
 'rocks':'minimalist_cartoon_rock_cluster.png',
}
SOURCE_HASHES={
 'pine_tree':'83b926b3e07c4c476c0ad40276a4d15656db312318bd890bd6578e7f61551395',
 'olive_tree':'4d998763f32e4c9e058ad72dcb6074e82d3f327c6daf0a4642c61ed885feb553',
 'bare_tree':'5772714676b509f626216b092c0e22efeadae24b5ea3b073b45ed3855e26dc35',
 'walk_boy':'c918ec646335b0c12158a1cc7f74a6fd249faa259b8b2042f297d3ae5ebc2c9e',
 'idle_boy':'f63b5d5dcc7a5da59b40a2f8531090c86523de132f44c15b6e68076776c23b10',
 'hills':'3a611e8a2083141b0d6bc5185479db501ac3fa1258fe2e7fc902239b870c7bec',
 'bush':'faf5b6d97ca008e46696a14d50f2b5627d3ff31bb1a086e664d0467435faf509',
 'rocks':'4abec52714db93d4e2de72d86b5f5de0e68d3ba75a2443d67a758d7120ec737d',
}
BUNDLED=Path(__file__).resolve().parent.parent/'assets'/'cartoon'/ATLAS_NAME


def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):
            h.update(b)
    return h.hexdigest()


def load_assets(atlas_path:Path) -> dict[str,Image.Image]:
    if sha(atlas_path)!=ATLAS_SHA:
        raise RuntimeError('cartoon source atlas SHA mismatch; refusing unrelated artwork')
    with Image.open(atlas_path) as im:
        rgba=im.convert('RGBA')
        if rgba.size!=(2560,1034):
            raise RuntimeError('cartoon source atlas dimensions mismatch')
        return {key:rgba.crop((x,y,x+w,y+h)) for key,(x,y,w,h) in RECTS.items()}


def register_assets(root:Path,imgs:dict[str,Image.Image]):
    root=root.resolve()
    base=(root/'images'/REL).resolve()
    base.mkdir(parents=True,exist_ok=True)
    entries=[]
    for key in RECTS:
        output=base/(key+'.png')
        if output.exists():
            with Image.open(output) as old:
                if old.mode!='RGBA' or old.size!=imgs[key].size or old.tobytes()!=imgs[key].tobytes():
                    raise FileExistsError('Refusing to overwrite existing asset '+str(output))
        else:
            tmp=output.with_suffix('.png.tmp')
            imgs[key].save(tmp,format='PNG')
            os.replace(tmp,output)
        entries.append({'id':f'cartoon.forest.v1.{key}','path':str(output.relative_to(root)).replace('\\','/'),
            'sourceName':SOURCE_FILES[key],'sourceSha256':SOURCE_HASHES[key],
            'assetSha256':sha(output),'dimensions':list(imgs[key].size),
            'tags':['cartoon','flat-pastel','outlined','rgba','multilevel','forest-walk',key],
            'description':{'walk_boy':'White-haired figure in charcoal hoodie, mid-step pose',
            'idle_boy':'Same figure in neutral standing pose','pine_tree':'Tall sage-green evergreen','olive_tree':'Rounded olive ochre tree',
            'bare_tree':'Brown leafless branches','hills':'Layered pastel mountains and green foothills',
            'rocks':'Soft grey black-outlined boulders','bush':'Olive-green outlined broadleaf shrub'}[key]})
    cat=root/'images'/'_library'/'cartoon-forest-walk-v1.json'
    cat.parent.mkdir(parents=True,exist_ok=True)
    data={'schema':FORMAT,'category':'MULTILEVEL_MULTILAYER_VIDEO',
        'sourceAtlasSha256':ATLAS_SHA,'sourceCount':8,'assets':entries}
    if cat.exists():
        old=json.loads(cat.read_text(encoding='utf-8'))
        if old!=data:raise FileExistsError('Refusing to replace different existing cartoon catalog')
    else:
        temp=cat.with_suffix('.tmp');temp.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');os.replace(temp,cat)
    return data


@dataclass(frozen=True)
class Obj:
    id:str
    asset:str
    x:float   # local authored scene screen-space X, before camera parallax
    ground:float
    height:float
    z:float
    group:str
    flip:bool=False


def stage() -> list[Obj]:
    # Deliberate visual storyboard — no random cloud/identical repeated grid.
    # Ground is bottom of sprite; character animates via independent world X.
    objects=[
        Obj('far-hills-1','hills',710,538,365,19,'far-landscape'),
        Obj('far-hills-2','hills',1200,525,245,22,'far-landscape',True),
        Obj('horizon-pine-1','pine_tree',150,554,180,15,'distant-tree-line'),
        Obj('horizon-pine-2','pine_tree',400,558,136,16,'distant-tree-line'),
        Obj('horizon-pine-3','pine_tree',890,553,174,14,'distant-tree-line'),
        Obj('horizon-pine-4','pine_tree',1060,569,147,15,'distant-tree-line'),
        Obj('back-olive-left','olive_tree',80,581,265,11,'rear-woodland'),
        Obj('back-pine-left','pine_tree',345,595,325,9.5,'rear-woodland'),
        Obj('back-olive-right','olive_tree',1240,602,315,9.2,'rear-woodland'),
        Obj('back-bush-left','bush',120,605,110,10,'rear-woodland'),
        Obj('back-bush-right','bush',1015,614,130,9,'rear-woodland'),
        Obj('middle-bare-left','bare_tree',-30,625,290,7.8,'middle-forest'),
        Obj('middle-pine-right','pine_tree',1380,635,398,7,'middle-forest'),
        Obj('middle-olive-left','olive_tree',275,630,310,7.5,'middle-forest'),
        Obj('middle-rock-right','rocks',1180,654,145,6.3,'middle-forest'),
        Obj('middle-bush-right','bush',1385,676,160,6.1,'middle-forest'),
        Obj('character','walk_boy',535,659,354,5.4,'walking-character'),
        Obj('near-bush-left','bush',-55,733,220,3.8,'near-foreground'),
        Obj('near-rock-left','rocks',195,772,258,3.4,'near-foreground'),
        Obj('near-bush-right','bush',1455,762,260,3.3,'near-foreground'),
        Obj('near-rock-right','rocks',1550,754,185,3.7,'near-foreground'),
        Obj('hero-tree-left','olive_tree',-110,766,750,2.15,'extreme-foreground'),
        Obj('hero-tree-right','pine_tree',1735,805,830,2.2,'extreme-foreground'),
    ]
    return objects


def camera(t:float):
    u=max(0,min(1,t/SECONDS))
    # A global forward/sideways camera move; no pause/recenter at layer edges.
    forward=1.24*(1-(1-u)**1.30)
    # eased authored lateral dolly with uninterrupted motion
    x=240*(3*u*u-2*u*u*u)
    y=5*math.sin(u*math.pi)
    return x,y,forward


def backdrop(t:float):
    frame=Image.new('RGB',(W,H));d=ImageDraw.Draw(frame)
    # Painterly flat pastel sky, never baked into source asset.
    for yy in range(H):
        u=yy/H
        d.line((0,yy,W,yy),fill=(round(181+59*u),round(215+6*u),round(219-62*u)))
    d.ellipse((980,68,1084,172),fill=(255,232,178))
    clouds=[(60,84,1.0),(500,145,.8),(790,95,.62),(1150,220,.85)]
    for index,(cx,cy,sc) in enumerate(clouds):
        cx=cx-(camera(t)[0]*.09)
        ivory=(249,238,215)
        d.ellipse((cx,cy+20*sc,cx+95*sc,cy+60*sc),fill=ivory)
        d.ellipse((cx+27*sc,cy,cx+125*sc,cy+60*sc),fill=ivory)
        d.ellipse((cx+70*sc,cy+19*sc,cx+163*sc,cy+61*sc),fill=ivory)
    # Ground is a distant matte, physically separate from props.
    d.polygon([(0,498),(195,490),(470,512),(700,486),(1000,506),(1280,489),(1280,720),(0,720)],
              fill=(180,189,137))
    d.polygon([(0,590),(252,570),(550,588),(760,575),(1040,591),(1280,565),(1280,720),(0,720)],
              fill=(194,195,131))
    d.polygon([(0,679),(310,661),(690,670),(900,661),(1280,673),(1280,720),(0,720)],
              fill=(192,172,114))
    # Warm walking path, with organic linework instead of distracting texture.
    d.polygon([(0,649),(360,626),(665,642),(940,620),(1280,650),(1280,720),(0,720)],
              fill=(206,189,131))
    rng=random.Random(1234)
    for _ in range(52):
        x=rng.randrange(W);y=rng.randint(562,713)
        c=(96,108,75)
        d.arc((x-7,y-9,x+1,y+5),210,320,fill=c,width=2)
        d.arc((x,y-11,x+11,y+6),180,265,fill=c,width=2)
    return frame


@lru_cache(maxsize=600)
def _scaled(cache_id:str,w:int,h:int,flip:bool,asset_bytes_identifier:str):
    # Replaced at runtime below through the immutable object-key image cache.
    raise RuntimeError('Image cache not initialized')


def draw_frame(t:float, images:dict[str,Image.Image], objects:list[Obj], render_width:int=W):
    if render_width!=W:raise ValueError('Native compositor is fixed 1280x720')
    out=backdrop(t)
    cx,cy,cz=camera(t)
    # small local render-size cache per frame ensures antialiased original edges
    scaled={}
    report=[]
    for o in sorted(objects,key=lambda o:-o.z):
        depth=max(.5,o.z-cz)
        parallax=1/(1+depth*.21)
        factor=(o.z/(o.z-cz))**.38 if o.z>cz else 1
        foot_x=o.x-cx*(.17+1.9*parallax)
        ground=o.ground+cy*parallax
        height=o.height*factor
        if o.id=='character':
            walk_u=min(1,t/9.7)
            foot_x+=275*(walk_u**.92)
            ground+=3.2*math.sin(t*math.pi*2*1.55)
            height=height*(1+.003*math.sin(t*math.pi*2*1.55))
        native=images[o.asset]
        target_h=max(4,round(height))
        target_w=max(4,round(target_h*native.width/native.height))
        # safeguard sprite count and near-object size
        if max(target_w,target_h)>1700:continue
        k=(o.asset,target_w,target_h,o.flip)
        if k not in scaled:
            sprite=native.resize((target_w,target_h),Image.Resampling.LANCZOS)
            if o.flip:sprite=sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            scaled[k]=sprite
        sprite=scaled[k]
        x=round(foot_x-sprite.width/2);y=round(ground-sprite.height)
        if x>=W or y>=H or x+sprite.width<=0 or y+sprite.height<=0:continue
        if o.id=='character':
            # crisp but restrained illustrated ground shadow
            overlay=ImageDraw.Draw(out)
            overlay.ellipse((foot_x-49,ground-6,foot_x+51,ground+3),fill=(115,118,91))
        x0,y0=max(0,x),max(0,y)
        x1,y1=min(W,x+sprite.width),min(H,y+sprite.height)
        crop=sprite.crop((x0-x,y0-y,x1-x,y1-y))
        out.paste(crop,(x0,y0),crop.getchannel('A'))
        report.append(o.id)
    return out,report


def render(media_root:Path):
    root=media_root.resolve()
    movies=root/'videos';scenes=root/'scene-plans'
    movies.mkdir(parents=True,exist_ok=True);scenes.mkdir(parents=True,exist_ok=True)
    output=movies/NAME
    scene=scenes/NAME.replace('.mp4','.json')
    receipt=output.with_suffix('.json')
    if any(p.exists() for p in (output,scene,receipt)):
        raise FileExistsError('Immutable cartoon walk r1 already exists')
    lock=output.with_suffix('.lock')
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    try:
        images=load_assets(BUNDLED)
        catalog=register_assets(root,images)
        objs=stage()
        if len(objs)<19 or len({i.group for i in objs})<6:
            raise ValueError('Missing independently composed scene depth layers')
        scene_data={'format':FORMAT,'category':'MULTILEVEL_MULTILAYER_VIDEO',
          'reference':'Pastoral Walk Through Rolling Hills uploaded image; source art separate',
          'originalAtlasSHA256':ATLAS_SHA,'sourceAssetCount':8,'instanceCount':len(objs),
          'camera':'ONE_UNINTERRUPTED_GLOBAL_XY_Z_PARALLAX_TRACKING',
          'propLayerMode':'SOURCE_RGBA_FIXED_WORLD_XY_DEPTH_GROUPS','output':[W,H,FPS,SECONDS],
          'groups':sorted(set(i.group for i in objs)),
          'objects':[vars(i) for i in objs]}
        frames=round(FPS*SECONDS)
        with tempfile.TemporaryDirectory(prefix='.forest-walk-r1-',dir=movies) as tmp:
            td=Path(tmp);rendered=td/NAME
            cmd=['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',
                '-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
                '-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264',
                '-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                '-movflags','+faststart',str(rendered)]
            proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.PIPE)
            frame_notes={}
            try:
                for i in range(frames):
                    frame,visible=draw_frame(i/FPS,images,objs)
                    if i in (0,40,80,120,160,200,239):frame_notes[str(i)]=visible
                    proc.stdin.write(frame.tobytes())
                proc.stdin.close();proc.stdin=None
                _,err=proc.communicate(timeout=120)
                if proc.returncode:raise RuntimeError('FFmpeg failed: '+err.decode(errors='replace')[-800:])
            except Exception:
                if proc.poll() is None:proc.kill()
                proc.communicate();raise
            check=subprocess.run(['ffprobe','-v','error','-show_entries',
                'stream=width,height,codec_name,r_frame_rate:format=duration',
                '-of','json',str(rendered)],capture_output=True,text=True,check=True,timeout=30)
            info=json.loads(check.stdout)
            video=info['streams'][0]
            if (video['width'],video['height'],video['r_frame_rate'])!=(W,H,'24/1') or abs(float(info['format']['duration'])-SECONDS)>.05:
                raise RuntimeError('Final Windows film has unexpected FFprobe dimensions or timing')
            scene_data['sampledVisibleProps']=frame_notes
            receipt_data={'format':FORMAT,'relativePath':str(output.relative_to(root)).replace('\\','/'),
                'sceneRelativePath':str(scene.relative_to(root)).replace('\\','/'),
                'assetCatalog':str((root/'images'/'_library'/'cartoon-forest-walk-v1.json').relative_to(root)).replace('\\','/'),
                'width':W,'height':H,'fps':FPS,'frames':frames,'durationSeconds':SECONDS,
                'instanceCount':len(objs),'sourceAssets':len(catalog['assets']),'atlasSHA256':ATLAS_SHA,
                'videoSHA256':sha(rendered),'bytes':rendered.stat().st_size,
                'renderStyle':'SHARP_OUTLINED_PASTEL_CARTOON_2D','sampledVisibleProps':frame_notes,
                'animationCaveat':'Independent PNG character slides and bobs; not skeletal walk cycle'}
            tmp_scene=td/'scene.json';tmp_receipt=td/'receipt.json'
            tmp_scene.write_text(json.dumps(scene_data,indent=2)+'\n',encoding='utf8')
            tmp_receipt.write_text(json.dumps(receipt_data,indent=2)+'\n',encoding='utf8')
            os.replace(rendered,output);os.replace(tmp_scene,scene);os.replace(tmp_receipt,receipt)
            return receipt_data
    finally:
        lock.unlink(missing_ok=True)


@router.post('/api/v1/media/multiplane-depth-travel/cartoon-forest-walk-r1/render')
def render_route():
    try:return render(Path(os.getenv('MEDIA_ROOT','/app/generated')))
    except FileExistsError as ex:raise HTTPException(status_code=409,detail=str(ex)) from ex
    except (ValueError,OSError,RuntimeError,subprocess.CalledProcessError) as ex:
        raise HTTPException(status_code=400,detail=str(ex)) from ex