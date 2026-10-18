/**
 * Isolated STILLS-only, local original-art quality experiment.
 * Fixed outputs into mounted generated/images. No external URL, script, source
 * path, video, audio, AI calls, GPU, or YouTube mutation.
 *
 * DRAFT_REVIEW_ONLY is intentional: high-fidelity art acceptance is human.
 */
import {Resvg} from '@resvg/resvg-js';
import {createHash,randomUUID} from 'node:crypto';
import {readFile,mkdir,rename,rm,stat,writeFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {loadHeroDraft,sceneSVG,REVIEW_VARIANTS} from './library/hero-preview.mjs';

export const ART_PREVIEW_DIR=resolve(process.env.STICKMAN_OUTPUT_DIR||'./out');
const KEY_SET=Object.keys(REVIEW_VARIANTS);
const PNG_SIGNATURE=Buffer.from([137,80,78,71,13,10,26,10]);

const outputFor=(key)=>{
  if(!Object.hasOwn(REVIEW_VARIANTS,key))throw new Error('Unknown safe pose image key');
  return join(ART_PREVIEW_DIR,REVIEW_VARIANTS[key].name);
};
const sha=buf=>createHash('sha256').update(buf).digest('hex');
export function inspectPng(key,bytes) {
  const {width,height,name}=REVIEW_VARIANTS[key]||{};
  if(!width||!bytes.subarray(0,8).equals(PNG_SIGNATURE)||
      bytes.length<33||bytes.readUInt32BE(16)!==width||bytes.readUInt32BE(20)!==height) {
    throw new Error('Incomplete or wrong-sized pose art PNG: '+key);
  }
  return {key,filePath:'generated/images/'+name,width,height,
    sizeBytes:bytes.length,sha256:sha(bytes),renderer:'resvg',
    artPack:'character.neutral-stick-hero@0.2.0',
    poseRigComplete:false,artworkApproval:'DRAFT_REVIEW_ONLY'};
}
export async function inspectPose(key) {
  const bytes=await readFile(outputFor(key));
  return inspectPng(key,bytes);
}
export async function inspectAllPoses() {
  const files=await Promise.all(KEY_SET.map(inspectPose));
  return {status:'PRESENT',count:files.length,artPack:'character.neutral-stick-hero@0.2.0',
    artworkApproval:'DRAFT_REVIEW_ONLY',poseRigComplete:false,files};
}
export async function renderPoseSet() {
  const pack=await loadHeroDraft();
  await mkdir(ART_PREVIEW_DIR,{recursive:true});
  const results=[];
  for(const key of KEY_SET) {
    const target=outputFor(key);
    try {
      const old=await inspectPose(key);
      results.push({...old,status:'ALREADY_PRESENT'});
      continue;
    }catch(e){if(e?.code!=='ENOENT')throw e;}
    const content=sceneSVG(pack,key);
    const png=Buffer.from(new Resvg(content,{
      fitTo:{mode:'width',value:REVIEW_VARIANTS[key].width},
      font:{fontFiles:[],loadSystemFonts:true,defaultFontFamily:'DejaVu Sans'}
    }).render().asPng());
    const meta=inspectPng(key,png);
    if(meta.sizeBytes<12000)throw new Error('Pose art frame abnormally empty: '+key);
    const temp=join(ART_PREVIEW_DIR,'.'+REVIEW_VARIANTS[key].name+'.'+randomUUID()+'.tmp');
    try{
      await writeFile(temp,png,{flag:'wx'});
      try{
        await stat(target);
        throw new Error('Refusing to overwrite an existing pose image');
      }catch(e){if(e?.code!=='ENOENT')throw e;}
      await rename(temp,target);
    }finally{
      await rm(temp,{force:true});
    }
    results.push({...meta,status:'RENDERED'});
  }
  return {status:'RENDERED_OR_REUSED',count:results.length,
    artPack:'character.neutral-stick-hero@0.2.0',
    artSource:'SEPARATE_EDITABLE_SVG_LAYERS',poseRigComplete:false,
    artworkApproval:'DRAFT_REVIEW_ONLY',
    files:results};
}

export async function previewPose(key) {
  // Only four keys are possible, each tied to an immutable file in output dir.
  const full=await inspectPose(key);
  const pack=await loadHeroDraft();
  const raw=sceneSVG(pack,key);
  const thumbnail=Buffer.from(new Resvg(raw,{
    fitTo:{mode:'width',value:key==='bus'?380:270},
    font:{fontFiles:[],loadSystemFonts:true,defaultFontFamily:'DejaVu Sans'}
  }).render().asPng());
  if(thumbnail.length>120000)throw new Error('Bounded PNG thumbnail exceeds review limit');
  return {...full,previewWidth:key==='bus'?380:270,
    previewHeight:key==='bus'?214:480,previewMimeType:'image/png',
    previewBase64:thumbnail.toString('base64')};
}
