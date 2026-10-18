/**
 * Real 2D vector-motion prototype. Every frame is freshly evaluated SVG geometry,
 * rasterized by resvg at 1080x1920; no Pillow, traced flat PNG or AI frame invention.
 * The standalone sample deliberately has NO text, logo, captions or asset-pack release.
 * Actor anatomy/face markup and per-part group identity never change across frames.
 */
import {createHash,randomUUID} from 'node:crypto';
import {mkdir,readFile,rename,rm,readdir,stat,writeFile} from 'node:fs/promises';
import {join,resolve,dirname} from 'node:path';
import {renderVectorArt} from './art-fonts.mjs';

export const MOTION_V1=Object.freeze({
  width:1080,height:1920,fps:24,frames:96,durationSeconds:4,
  videoName:'stickman-svg-vector-chase-v1.mp4',
  svgName:'stickman-svg-hero-motion-v1.svg',
  pngName:'stickman-svg-hero-motion-v1.png',
  frameFolder:'stickman-svg-motion-frames-v1',
  style:'CRISP_SVG_FILLED_VECTOR',
});
const ROOT=resolve(process.env.STICKMAN_OUTPUT_DIR||'./out','..');
const IMAGES=resolve(ROOT,'images');
const FRAMES=resolve(ROOT,MOTION_V1.frameFolder);
const FRAME_NAME=i=>'frame-'+String(i).padStart(3,'0')+'.png';
const hex=buf=>createHash('sha256').update(buf).digest('hex');
const n=x=>Number(x.toFixed(3));
const p=arr=>arr.map(n).join(' ');
const mod=(x,m)=>((x%m)+m)%m;

export function characterSVG({time=0,x=540,y=1300,scale=1,kind='hero',variant=0}={}) {
  if(![time,x,y,scale].every(Number.isFinite)||time<0||time>4||scale<=0||scale>2||
      !['hero','zombie'].includes(kind)||![0,1,2].includes(variant)){
    throw new Error('Invalid bounded character parameters');
  }
  const zombie=kind==='zombie';
  const rate=zombie?1.65:2.1;
  const cycle=2*Math.PI*rate*time+(zombie?variant*.9:0);
  const bounce=Math.abs(Math.sin(cycle))*8;
  const lean=zombie?-16:17;
  // Exactly two alternate legs and arms, in the same canonical body topology.
  const leg=(side)=>{
    const theta=cycle+(side==='left'?0:Math.PI);
    const swing=Math.cos(theta);
    const lift=Math.max(0,Math.sin(theta));
    const hip=[side==='left'?-21:22,6];
    const foot=[n(145*swing),n(310-57*lift)];
    const knee=[n(hip[0]+(foot[0]-hip[0])*.54+57),n(166-36*lift)];
    const shoe=(zombie?'#25282a':'#121417');
    return '<g data-part="'+side+'-leg">'+
      '<path d="M'+p(hip)+' Q'+p([hip[0]+12,88])+' '+p(knee)+'"'+
      ' fill="none" stroke="'+shoe+'" stroke-width="48" stroke-linecap="round"/>'+
      '<path d="M'+p(knee)+' Q'+p([(knee[0]+foot[0])/2,252-lift*40])+' '+p(foot)+'"'+
      ' fill="none" stroke="'+shoe+'" stroke-width="39" stroke-linecap="round"/>'+
      '<ellipse cx="'+n(foot[0]+21)+'" cy="'+n(foot[1]+8)+'" rx="51" ry="26" fill="'+shoe+'"/>'+
      '<path d="M'+n(foot[0]+5)+' '+n(foot[1]+15)+' q23 7 48 -5" fill="none" stroke="#54575b" stroke-width="6" stroke-linecap="round"/>'+
      '</g>';
  };
  const arm=(side)=>{
    const theta=cycle+(side==='left'?Math.PI:0);
    const swing=Math.sin(theta);
    const shoulder=[side==='left'?-1:58,-206];
    const elbow=[n(shoulder[0]+(zombie?65:85)*swing),n(-101+28*Math.cos(theta))];
    const wrist=[n(elbow[0]+(zombie?90:95)*swing+36),n(elbow[1]+(zombie?-42:63)*Math.cos(theta))];
    return '<g data-part="'+side+'-arm">'+
      '<path d="M'+p(shoulder)+' Q'+p([n((shoulder[0]+elbow[0])/2+12),n((shoulder[1]+elbow[1])/2)])+' '+p(elbow)+'" fill="none" stroke="#121417" stroke-width="42" stroke-linecap="round"/>'+
      '<path d="M'+p(elbow)+' Q'+p([n((elbow[0]+wrist[0])/2),n((elbow[1]+wrist[1])/2+10)])+' '+p(wrist)+'" fill="none" stroke="#151719" stroke-width="37" stroke-linecap="round"/>'+
      '<ellipse cx="'+n(wrist[0])+'" cy="'+n(wrist[1])+'" rx="'+(zombie?28:34)+'" ry="'+(zombie?30:34)+'" fill="#181a1d" stroke="#090a0c" stroke-width="6"/>'+
      '<path d="M'+n(wrist[0]-11)+' '+n(wrist[1]+7)+' q13 -12 27 -3" fill="none" stroke="#515458" stroke-width="5" stroke-linecap="round"/>'+
      '</g>';
  };
  const headY=-350; // head bottom at -215; torso neck at -234 => no detached head.
  const headX=42+(zombie?-16:12);
  const blink=kind==='hero'&&mod(time+.16,2.2)>2.115;
  const eyes=zombie
    ? '<ellipse cx="'+n(headX-43)+'" cy="-361" rx="29" ry="35" fill="#161819"/>'+
      '<ellipse cx="'+n(headX+40)+'" cy="-359" rx="26" ry="31" fill="#161819"/>'+
      '<circle cx="'+n(headX-40)+'" cy="-369" r="8" fill="#f6f9ee"/>'+
      '<circle cx="'+n(headX+43)+'" cy="-366" r="7" fill="#f6f9ee"/>'
    : blink
    ? '<path d="M'+n(headX-70)+' -364 q29 -7 58 0 M'+n(headX+20)+' -364 q29 -7 58 0" fill="none" stroke="#08090b" stroke-width="11" stroke-linecap="round"/>'
    : '<ellipse cx="'+n(headX-43)+'" cy="-356" rx="29" ry="43" fill="#090a0b"/>'+
      '<ellipse cx="'+n(headX+48)+'" cy="-356" rx="28" ry="41" fill="#090a0b"/>'+
      '<ellipse cx="'+n(headX-35)+'" cy="-369" rx="8" ry="13" fill="#fff"/>'+
      '<ellipse cx="'+n(headX+56)+'" cy="-370" rx="7" ry="12" fill="#fff"/>';
  const face='<g data-part="face">'+eyes+
    '<path d="M'+n(headX-88)+' -424 Q'+n(headX-45)+' -454 '+n(headX-12)+' -409 M'+
     n(headX+18)+' -411 Q'+n(headX+58)+' -447 '+n(headX+92)+' -420" fill="none" stroke="#111316" stroke-width="'+(zombie?11:13)+'" stroke-linecap="round"/>'+
    (zombie
      ? '<path d="M'+n(headX-51)+' -307 Q'+headX+' -271 '+n(headX+54)+' -307 Q'+headX+' -265 '+n(headX-51)+' -307 Z" fill="#151719"/>'+
        '<path d="M'+n(headX-26)+' -293 v17 M'+headX+' -287 v17 M'+n(headX+28)+' -293 v18" stroke="#f5f7ef" stroke-width="8"/>'
      : '<path d="M'+n(headX-62)+' -310 Q'+headX+' -266 '+n(headX+60)+' -313 Q'+headX+' -235 '+n(headX-62)+' -310 Z" fill="#151619"/>'+
        '<path d="M'+n(headX-17)+' -280 Q'+headX+' -257 '+n(headX+24)+' -278" fill="none" stroke="#e54661" stroke-width="13" stroke-linecap="round"/>')+
    '</g>';
  const head='<g data-part="head">'+
    '<circle cx="'+n(headX)+'" cy="'+headY+'" r="'+(zombie?128:133)+'" fill="'+(zombie?'#e8efe0':'#ffffff')+'" stroke="#07090b" stroke-width="16"/>'+
    face+'</g>';
  const body='<g data-part="torso">'+
    '<path d="M2 -240 Q24 -263 69 -231 Q103 -173 75 -93 L43 14 Q-12 36 -45 3 Q-37 -123 2 -240Z" fill="#101214"/>'+
    '<path d="M17 -209 Q-2 -91 -14 -11" stroke="#373b40" stroke-width="9" fill="none" opacity=".6" stroke-linecap="round"/>'+
    (zombie?'<path d="M-12 -180 L57 -153 L68 -108 L35 -119 L4 -97 L-35 -111Z" fill="#8b9887" opacity=".85"/>':'')+
    '</g>';
  const model='<g data-character="'+kind+'-'+variant+'" transform="translate('+n(x)+' '+n(y-bounce)+') scale('+n(scale)+') rotate('+lean+' 0 -90)">'+
    '<g data-part="rear-legs">'+leg('left')+leg('right')+'</g>'+
    arm('left')+body+arm('right')+head+'</g>';
  return model;
}

export function frameSVG(frameIndex){
  if(!Number.isInteger(frameIndex)||frameIndex<0||frameIndex>=MOTION_V1.frames){
    throw new Error('Frame index outside fixed motion clip');
  }
  const time=frameIndex/MOTION_V1.fps;
  // Deliberately no text, scenery, effects or captions. Two stable, clearly
  // separated actors on a bright neutral canvas to evaluate clean vector art.
  const zombie=characterSVG({time,x:230+12*time,y:1375,scale:.62,kind:'zombie',variant:1});
  const hero=characterSVG({time,x:660+8*Math.sin(time*1.6),y:1390,scale:1.02,kind:'hero'});
  return '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" '+
    'viewBox="0 0 1080 1920">'+
    '<rect width="1080" height="1920" fill="#f9f9f7"/>'+
    '<ellipse cx="250" cy="1580" rx="160" ry="15" fill="#d9d9d5" opacity=".38"/>'+
    '<ellipse cx="685" cy="1721" rx="240" ry="19" fill="#d9d9d5" opacity=".43"/>'+
    zombie+hero+'</svg>';
}

export function renderFrame(frameIndex){
  const svg=frameSVG(frameIndex);
  if(/<(?:text|image|foreignObject|script)\b/i.test(svg))throw new Error('Forbidden embedded media or onscreen text');
  return Buffer.from(renderVectorArt(svg,MOTION_V1.width).asPng());
}

export async function inspectFrames(){
  const entries=await readdir(FRAMES);
  const frameNames=entries.filter(name=>/^frame-\d{3}\.png$/.test(name));
  if(frameNames.length!==MOTION_V1.frames)throw new Error('Motion frame collection incomplete');
  const svgFile=join(IMAGES,MOTION_V1.svgName);
  const pngFile=join(IMAGES,MOTION_V1.pngName);
  const svg=await readFile(svgFile,'utf8');
  const still=await readFile(pngFile);
  if(!svg.startsWith('<svg')||/<(?:text|image|foreignObject|script)\b/i.test(svg))throw new Error('Motion still is not clean SVG');
  if(still.readUInt32BE(16)!==1080||still.readUInt32BE(20)!==1920)throw new Error('Motion still raster dimensions invalid');
  return {
    status:'PRESENT',frameCount:MOTION_V1.frames,fps:MOTION_V1.fps,
    width:1080,height:1920,durationSeconds:4,
    frameDirectory:'generated/'+MOTION_V1.frameFolder,
    stillSvg:'generated/images/'+MOTION_V1.svgName,
    stillPng:'generated/images/'+MOTION_V1.pngName,
    svgSha256:hex(Buffer.from(svg)),pngSha256:hex(still),
    renderer:'RESVG_TRUE_VECTOR_GEOMETRY',onScreenText:false,
    userApproved:false,productionReady:false,
  };
}

export async function renderFrameSet(){
  try{return {...await inspectFrames(),status:'ALREADY_PRESENT'};}
  catch(error){if(error?.code!=='ENOENT')throw error;}
  await mkdir(IMAGES,{recursive:true});
  const temp=join(ROOT,'.stickman-svg-v1-'+randomUUID());
  await mkdir(temp,{recursive:false});
  let moved=false;
  try{
    for(let i=0;i<MOTION_V1.frames;i++){
      const png=renderFrame(i);
      if(png.length<6000||png.readUInt32BE(16)!==1080||png.readUInt32BE(20)!==1920){
        throw new Error('Invalid or empty resvg frame '+i);
      }
      await writeFile(join(temp,FRAME_NAME(i)),png,{flag:'wx'});
    }
    const hero=frameSVG(14);
    const screenshot=renderFrame(14);
    // Verify no previous immutable final art was accidentally overwritten.
    for(const file of [FRAMES,join(IMAGES,MOTION_V1.svgName),join(IMAGES,MOTION_V1.pngName)]){
      try{await stat(file);throw new Error('Refuse to overwrite existing SVG motion artifact: '+file);}
      catch(e){if(e?.code!=='ENOENT')throw e;}
    }
    await writeFile(join(IMAGES,MOTION_V1.svgName),hero,{flag:'wx'});
    await writeFile(join(IMAGES,MOTION_V1.pngName),screenshot,{flag:'wx'});
    await rename(temp,FRAMES);
    moved=true;
    return {...await inspectFrames(),status:'RENDERED'};
  } finally{if(!moved)await rm(temp,{recursive:true,force:true});}
}
