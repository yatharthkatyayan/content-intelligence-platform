import {Resvg} from '@resvg/resvg-js';
import {createHash, randomUUID} from 'node:crypto';
import {mkdir,readFile,rename,rm,stat,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';

export const OUTPUT_NAME='stickman-run-reference-svg-benchmark-v1.png';
export const WIDTH=1080;
export const HEIGHT=1920;
export const SVG_FILE=resolve(import.meta.dirname,'public','run-approved.svg');
export const OUTPUT_DIR=resolve(process.env.STICKMAN_OUTPUT_DIR ?? './out');
export const OUTPUT_PATH=join(OUTPUT_DIR,OUTPUT_NAME);
export const STYLE='WHITE_BACKGROUND_BLACK_INK';
export const PROVENANCE='USER_APPROVED_REFERENCE_VECTOR_TRACE';

export const inspectPng=(buffer)=>{
  if(buffer.length<25 || !buffer.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10]))){
    throw new Error('Invalid PNG signature');
  }
  const width=buffer.readUInt32BE(16),height=buffer.readUInt32BE(20);
  if(width!==WIDTH || height!==HEIGHT) {
    throw new Error(`Wrong PNG geometry ${width}x${height}; expected ${WIDTH}x${HEIGHT}`);
  }
  return {
    width,height,sizeBytes:buffer.length,
    sha256:createHash('sha256').update(buffer).digest('hex'),
    renderer:'resvg',compositionId:'RunZombieStill',
    style:STYLE,provenance:PROVENANCE,
    poseRigComplete:false,
  };
};

export async function inspectExisting(){
  const data=await readFile(OUTPUT_PATH);
  return {status:'PRESENT',filePath:`generated/images/${OUTPUT_NAME}`,...inspectPng(data)};
}

export async function renderRun(){
  await mkdir(OUTPUT_DIR,{recursive:true});
  try{
    const state=await inspectExisting();
    return {...state,status:'ALREADY_PRESENT'};
  }catch(error){
    if(error?.code!=='ENOENT')throw error;
  }
  const svg=await readFile(SVG_FILE,'utf8');
  if(!svg.startsWith('<svg ') || !svg.includes('id="ink"')) {
    throw new Error('Approved RUN SVG asset is missing or invalid');
  }
  const renderer=new Resvg(svg,{fitTo:{mode:'width',value:WIDTH}});
  const png=Buffer.from(renderer.render().asPng());
  const meta=inspectPng(png);
  const tmp=join(OUTPUT_DIR,`.${OUTPUT_NAME}.${randomUUID()}.tmp`);
  try{
    await writeFile(tmp,png,{flag:'wx'});
    try{
      await stat(OUTPUT_PATH);
      throw new Error('Output already exists; refuse to overwrite');
    }catch(e){if(e?.code!=='ENOENT')throw e;}
    await rename(tmp,OUTPUT_PATH);
  }finally{
    await rm(tmp,{force:true});
  }
  return {status:'RENDERED',filePath:`generated/images/${OUTPUT_NAME}`,...meta};
}

// Preview resvg render is the very same SVG art, reduced for safe read-only QA.
// It does not expose arbitrary image paths or directory scans.
export async function previewRun(){
  const existing=await inspectExisting();
  const svg=await readFile(SVG_FILE,'utf8');
  const small=Buffer.from(new Resvg(svg,{fitTo:{mode:'width',value:270}}).render().asPng());
  if(small.length>45000)throw new Error('Preview exceeds bounded control response');
  return {...existing,previewWidth:270,previewHeight:480,previewMimeType:'image/png',
    previewBase64:small.toString('base64')};
}
