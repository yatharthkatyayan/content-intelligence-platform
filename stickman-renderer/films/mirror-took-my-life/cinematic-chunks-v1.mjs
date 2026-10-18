/**
 * Original film01 P05 resumable, bounded native resvg frame chunks.
 * Each chunk has 48 consecutive 24fps frames. 60 chunks span 120sec exactly.
 * Only the internal worker selects chunk index, never a user-supplied file path.
 *
 * Chunk PNG files are transient host-mount data. Worker atomically encodes each
 * into immutable H264 segments; a later stage assembles/mixes mastered sound.
 */
import {createHash,randomUUID} from 'node:crypto';
import {mkdir,readdir,readFile,rename,rm,stat,writeFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {renderVectorArt} from '../../art-fonts.mjs';
import {CINEMA,sceneSVG,shotForFrame,assertStorySvg} from './cinematic-scene-v1.mjs';

export const CHUNKS=Object.freeze({
  length:48,total:60,frames:2880,fps:24,width:1080,height:1920,
  rootName:'stickman-film01-cinematic-frames-v1',
  segmentDirName:'stickman-film01-cinematic-segments-v1',
  internalPreviewFrames:[36,410,817,1620,2125,2440],
});
if(CHUNKS.length*CHUNKS.total!==CINEMA.frames)throw new Error('Film01 chunk sequence does not cover story exactly');
const ROOT=resolve(process.env.STICKMAN_OUTPUT_DIR||'./out','..');
const PARENT=join(ROOT,CHUNKS.rootName);
const n=i=>String(i).padStart(3,'0');
const frameFile=i=>'frame-'+n(i)+'.png';
const folder=i=>'chunk-'+n(i);
const hash=b=>createHash('sha256').update(b).digest('hex');
const SOURCE_FINGERPRINT=hash(Buffer.concat([
  await readFile(new URL('./cinematic-scene-v1.mjs',import.meta.url)),
  await readFile(new URL('./film-plan-v1.json',import.meta.url)),
  await readFile(import.meta.url),
]));
const pngDims=p=>[p.readUInt32BE(16),p.readUInt32BE(20)];
function checkIndex(index){
  if(!Number.isSafeInteger(index)||index<0||index>=CHUNKS.total)throw new Error('Unsupported absolute film01 chunkIndex');
}
export async function inspectChunk(index) {
  checkIndex(index);
  const dir=join(PARENT,folder(index));
  const names=(await readdir(dir)).sort(),expected=Array.from({length:CHUNKS.length},(_,i)=>frameFile(i));
  if(names.length!==expected.length||names.some((value,i)=>value!==expected[i]))throw new Error('Filmmaking source chunk directory is incomplete');
  const first=await readFile(join(dir,frameFile(0))),last=await readFile(join(dir,frameFile(CHUNKS.length-1)));
  for(const b of [first,last]){
    if(b.length<8500||!b.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))||
      pngDims(b).join(',')!=='1080,1920')throw new Error('Chunk original vector-raster geometry not native');
  }
  return {
    chunkIndex:index,frameStart:index*CHUNKS.length,frameEndExclusive:(index+1)*CHUNKS.length,
    frameCount:CHUNKS.length,durationSeconds:2,
    fps:24,width:1080,height:1920,
    relativeFrameDir:'generated/'+CHUNKS.rootName+'/'+folder(index),
    firstFrameSha256:hash(first),lastFrameSha256:hash(last),
    renderer:'ORIGINAL_RESVG_CINEMATIC_FILM01',sourceFingerprint:SOURCE_FINGERPRINT,
    inFrameText:false,fullFilmRendered:false,productionReady:false
  };
}
export async function renderChunk(index){
  checkIndex(index);
  try{return {...await inspectChunk(index),status:'ALREADY_PRESENT'};}
  catch(e){if(e?.code!=='ENOENT')throw e;}
  await mkdir(PARENT,{recursive:true});
  const temp=join(PARENT,'.'+folder(index)+'-'+randomUUID()),target=join(PARENT,folder(index));
  await mkdir(temp);
  let moved=false;
  try{
    for(let i=0;i<CHUNKS.length;i++){
      const frame=index*CHUNKS.length+i;
      const svg=sceneSVG(frame);
      assertStorySvg(svg);
      const png=Buffer.from(renderVectorArt(svg,1080).asPng());
      if(png.length<8500||pngDims(png).join(',')!=='1080,1920')throw new Error('Bad native SVG frame: '+frame);
      await writeFile(join(temp,frameFile(i)),png,{flag:'wx'});
    }
    // Never overwrite a chunk directory; only one worker owns film01.
    try{await stat(target);throw new Error('Chunk exists; refuse overwrite');}
    catch(e){if(e?.code!=='ENOENT')throw e;}
    await rename(temp,target);moved=true;
    return {...await inspectChunk(index),status:'RENDERED'};
  }finally{if(!moved)await rm(temp,{recursive:true,force:true});}
}
export function previewStoryboard(){
  const images=CHUNKS.internalPreviewFrames.map(frame=>{
    const svg=sceneSVG(frame);
    assertStorySvg(svg);
    const png=Buffer.from(renderVectorArt(svg,270).asPng());
    if(png.length>95000)throw new Error('Film01 preview too large');
    const shot=shotForFrame(frame);
    return {frame,shotId:shot.shot.shotId,mimeType:'image/png',width:270,height:480,
      base64Data:png.toString('base64')};
  });
  return {filmId:'original.stickman.mirror-took-my-life.01',previewType:'FULL_STORY_EDITORIAL_STILLS_NOT_RENDER',
    totalFilmFrames:CINEMA.frames,shotCount:CINEMA.shots,previews:images,
    inFrameText:false,fullFilmRendered:false,productionReady:false,sourceFingerprint:SOURCE_FINGERPRINT};
}
