/** Fixed-world pastoral forest Approach B opening still: Windows-host assets only.
 * Seven source SVGs (strict SHA), ten immutable placements, one 55° camera.
 * The output is a vector scene and static PNG. No video or camera movement.
 */
import {createHash} from 'node:crypto';
import {readFile, mkdir, open, rm} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {renderVectorArt} from './art-fonts.mjs';

const sha=data=>createHash('sha256').update(data).digest('hex');
export const ROOT=resolve(process.env.STICKMAN_OUTPUT_DIR||'/app/generated/images');
export const PACK=join(ROOT,'scene-packs','pastoral-forest','approach-b-v1');
export const PREVIEW=join(PACK,'preview');
export const NAME='forest-approach-b-fixed-depth-opening-windows-v1';
const W=1672,H=941;
const normalize=b=>Buffer.from(b.toString('utf8').replace(/\r\n/g,'\n'),'utf8');
const fileName=n=>/^[a-z][a-z0-9_]*$/.test(n);
const close=(a,b,tol=1e-6)=>Math.abs(a-b)<tol;

export function verifySceneLayout(layout){
  if(!layout||layout.propsImmutable!==true||layout.worldPropCount!==10
     ||!Array.isArray(layout.worldProps)||layout.worldProps.length!==10)throw Error('Expected ten immutable props');
  const cam=layout.openingCamera||{};
  if(!Array.isArray(layout.referenceSize)||layout.referenceSize[0]!==W||layout.referenceSize[1]!==H
    ||cam.horizontalFovDegrees!==55||!Array.isArray(cam.position)
    ||cam.position.some(z=>z!==0)||!cam.orientationDegrees
    ||Object.values(cam.orientationDegrees).some(v=>v!==0))throw Error('Unexpected initial camera model');
  const focal=(W/2)/Math.tan(55*Math.PI/360);
  if(!close(focal,cam.fxPixels,1e-5))throw Error('Focal length mismatch');
  const ids=new Set(), sourceNames=new Set();
  for(const p of layout.worldProps){
    if(ids.has(p.id)||typeof p.id!=='string'||!fileName(p.id))throw Error('Duplicate/bad scene prop ID');
    ids.add(p.id);
    if(!fileName(p.asset))throw Error('Invalid source asset name');
    sourceNames.add(p.asset);
    if(!Number.isFinite(p.depth)||p.depth<=0||!p.world||p.world.z!==p.depth)throw Error('Bad immutable world Z');
    if(!Array.isArray(p.visualBoxPx)||p.visualBoxPx.length!==4
      ||!p.visualBoxPx.every(Number.isFinite)||p.visualBoxPx[2]<=0||p.visualBoxPx[3]<=0)throw Error('Bad visible reference box');
    if(!Array.isArray(p.imageAffineAtView)||p.imageAffineAtView.length!==4
      ||!p.imageAffineAtView.every(Number.isFinite))throw Error('Missing fixed reference transform');
    if(!Array.isArray(p.originalNativeBounds)||p.originalNativeBounds.length!==4
      ||!p.originalNativeBounds.every(Number.isFinite))throw Error('Missing source silhouette bounds');
    const [u,v,w,h]=p.visualBoxPx, d=p.depth;
    const predicted={
      x:((u+w/2)-W/2)*d/focal,
      y:-((v+h/2)-H/2)*d/focal,
      width:w*d/focal,height:h*d/focal
    };
    for(const k of ['x','y','width','height']){
      if(!Number.isFinite(p.world[k])||!close(predicted[k],p.world[k],1e-6))
        throw Error('Reference back-projection mismatch: '+p.id+' '+k);
    }
    const [sx,sy,tx,ty]=p.imageAffineAtView,[x0,y0,x1,y1]=p.originalNativeBounds;
    if(sx<=0||sy<=0||!close(sx*(x1-x0),w,1e-4)||!close(sy*(y1-y0),h,1e-4)
      ||!close(sx*x0+tx,u,1e-4)||!close(sy*y0+ty,v,1e-4))
      throw Error('Image transform does not reproduce opening visible box: '+p.id);
  }
  if(sourceNames.size!==7)return {ok:true,masterCount:sourceNames.size}; // prove link to manifest separately
  return {ok:true,masterCount:7,maxReferencePlacementErrorPx:1e-4,immutableProps:10,depths:layout.worldProps.map(p=>({id:p.id,z:p.depth}))};
}
function validateSvg(bytes,label){
  if(bytes.length>200000||bytes.length<30||/<(?:image|script|foreignObject|use)\b|<!DOCTYPE|<!ENTITY|href=|url\(/i.test(bytes.toString('utf8')))
    throw Error('Unsafe source SVG '+label);
  const s=bytes.toString('utf8');
  const m=s.match(/^<svg\b[^>]*>([\s\S]*)<\/svg>\s*$/);
  if(!m||!m[1].includes('<path ')||m[1].includes('<svg')||/<rect\b|<circle\b|<text\b/i.test(m[1]))
    throw Error('Source cutout is not self-contained vector paths '+label);
  return m[1].replace(/<title>[\s\S]*?<\/title>/g,'').replace(/<desc>[\s\S]*?<\/desc>/g,'');
}
function nums(a){return a.map(n=>Number(n.toFixed(9)));}
export async function buildScene(){
  const layout=JSON.parse((await readFile(join(PACK,'metadata','opening-hybrid-layout.json'))).toString('utf8'));
  const manifest=JSON.parse((await readFile(join(PACK,'metadata','asset-manifest.json'))).toString('utf8'));
  const check=verifySceneLayout(layout);
  if(manifest.schema!=='forest-svg-kit-v1'||!Array.isArray(manifest.assets)||manifest.assets.length!==7
     ||check.masterCount!==7)throw Error('Missing exact 7-SVG manifest');
  const pieces=new Map(),sourceHashes={};
  for(const a of manifest.assets){
    if(!fileName(a.assetId?.replace('forest.svg.v1.',''))||a.svg!=='svg/'+a.assetId.replace('forest.svg.v1.','')+'.svg')throw Error('Source path out of allowlist');
    const bytes=normalize(await readFile(join(PACK,a.svg)));
    if(bytes.length!==a.svgBytes||sha(bytes)!==a.svgSha256)throw Error('Source SVG SHA mismatch '+a.svg);
    pieces.set(a.assetId.replace('forest.svg.v1.',''),validateSvg(bytes,a.svg));
    sourceHashes[a.svg]=a.svgSha256;
  }
  if(pieces.size!==7)throw Error('Not seven distinct SVG assets');
  const sky=[
    '<defs><linearGradient id="sky" x1="0" y1="0" x2=".25" y2="1"><stop stop-color="#b6d3d8"/><stop offset="1" stop-color="#d3ddd1"/></linearGradient></defs>',
    '<rect width="1672" height="941" fill="url(#sky)"/>'
  ];
  const terrain=[
    // Explicit draft environmental plate, NOT an independent fly-by prop.
    '<g data-role="provisional-static-terrain" data-not-3d="true">',
    '<path fill="#a9b58a" d="M0 670Q268 644 510 675Q840 636 1115 685Q1415 651 1672 674L1672 941H0Z"/>',
    '<path fill="#babd79" d="M0 724Q345 687 678 734Q1060 698 1672 735L1672 941H0Z"/>',
    '<path fill="#b5ad77" opacity=".68" d="M0 845Q530 782 926 822T1672 828L1672 941H0Z"/>',
    '<path fill="#cfb480" opacity=".63" d="M465 831Q845 808 1168 849Q1337 868 1672 857L1672 907Q1117 871 785 876Q539 874 279 897Z"/>',
    '</g>'
  ];
  const all=layout.worldProps.slice().sort((a,b)=>b.depth-a.depth);
  const byId=[],used=new Set();
  for(const p of all){
    const inner=pieces.get(p.asset);
    if(!inner)throw Error('Unknown asset referenced in layout: '+p.asset);
    const [sx,sy,tx,ty]=nums(p.imageAffineAtView);
    byId.push({id:p.id,asset:p.asset,depth:p.depth,
      markup:'<g data-prop="'+p.id+'" data-master="'+p.asset+'" data-depth="'+p.depth+
      '" transform="matrix('+sx+' 0 0 '+sy+' '+tx+' '+ty+')">'+inner+'</g>'});
    used.add(p.asset);
  }
  if(used.size!==7)throw Error('One original SVG master not placed in world');
  // Sky, mountain, scenic terrain, forest, individual trees, character, foreground
  const scene=[
    '<svg xmlns="http://www.w3.org/2000/svg" width="1672" height="941" viewBox="0 0 1672 941">',
    '<title>Pastoral forest Approach B: fixed-depth initial view</title>',
    '<desc>Ten immutable planes, 7 original vector assets, one frontal calibrated 55-degree virtual camera. Terrain plate provisional; no flight.</desc>',
    ...sky,
    byId[0].markup,
    ...terrain,
    ...byId.slice(1).map(x=>x.markup),
    '</svg>'
  ].join('\n');
  return {scene,layout,check,sourceHashes};
}
async function writeImmutable(file,content){
  let existing;
  try{existing=await readFile(file)}catch(e){if(e.code!=='ENOENT')throw e}
  if(existing){
    if(sha(existing)!==sha(content))throw Error('Immutable visual preview already exists with DIFFERENT bytes: '+file);
    return 'REUSED_IDENTICAL';
  }
  const f=await open(file,'wx',0o644);
  try{await f.writeFile(content);await f.sync();}finally{await f.close();}
  return 'CREATED';
}
export async function renderStaticForest(){
  const {scene,layout,check,sourceHashes}=await buildScene();
  const png=Buffer.from(renderVectorArt(scene,W).asPng());
  if(png.length<20000||png.length>12000000||png.subarray(0,8).toString('hex')!=='89504e470d0a1a0a')
    throw Error('Actual Windows raster PNG was not produced');
  const files=[
    {path:NAME+'.svg',content:Buffer.from(scene,'utf8')},
    {path:NAME+'.png',content:png}
  ];
  const manifest={
    format:'FOREST_APPROACH_B_STATIC_INITIAL_CAMERA_COMPOSITION_V1',
    status:'STATIC_PREVIEW_FOR_OWNER_REVIEW_NOT_APPROVED',
    canvas:{width:W,height:H},
    camera:layout.openingCamera,
    originalMasterCount:7,worldPropCount:10,
    fixedWorldZ:check.depths,referencePlacementTolerancePx:check.maxReferencePlacementErrorPx,
    immutableWorld:true,sourceHashes,
    visualLimitations:['provisional flat illustrated terrain; not yet a horizontal 3D ground mesh',
      'sky is a noninteractive original-style backdrop',
      'art is approximate AI vector cutouts; not pixel-identical source segmentation',
      'this is one static calibrated camera pose; no leg flight or movement is verified'],
    outputs:files.map(f=>({relativePath:'images/scene-packs/pastoral-forest/approach-b-v1/preview/'+f.path,
      sha256:sha(f.content),bytes:f.content.length}))
  };
  const m=Buffer.from(JSON.stringify(manifest,null,2)+'\n','utf8');
  files.push({path:NAME+'.json',content:m});
  await mkdir(PREVIEW,{recursive:true});
  const results=[];
  for(const file of files){
    const state=await writeImmutable(join(PREVIEW,file.path),file.content);
    results.push({filename:file.path,status:state,bytes:file.content.length,sha256:sha(file.content)});
  }
  return {status:'READY',sceneId:NAME,sourceMasterCount:7,worldPropCount:10,
    camera:layout.openingCamera,canvas:{width:W,height:H},files:results,
    windowsRelativeFolder:'images/scene-packs/pastoral-forest/approach-b-v1/preview',
    videoRendered:false,creativeApproved:false};
}
export async function inspectStaticForest(){
  const {scene,layout,sourceHashes}=await buildScene();
  const files=[];
  for(const ext of ['svg','png','json']){
    const filepath=join(PREVIEW,NAME+'.'+ext);
    let data;try{data=await readFile(filepath)}catch(e){if(e.code==='ENOENT')return {status:'NOT_READY',missing:NAME+'.'+ext};throw e}
    files.push({filename:NAME+'.'+ext,bytes:data.length,sha256:sha(data)});
  }
  const small=Buffer.from(renderVectorArt(scene,340).asPng());
  if(small.length>95000)throw Error('Refusing an unbounded visual preview');
  return {status:'READY',sceneId:NAME,width:W,height:H,files,sourceMasterCount:7,
    worldPropCount:10,camera:layout.openingCamera,previewWidth:340,
    previewMimeType:'image/png',previewBase64:small.toString('base64'),
    videoRendered:false,creativeApproved:false};
}
