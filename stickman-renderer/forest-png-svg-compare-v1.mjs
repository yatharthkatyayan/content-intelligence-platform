/** Compare original PNG vs SVG foreground at IDENTICAL fixed 2.5D positions.
 * Every visible pixel comes from one of the nine owner-approved source cutouts:
 * 7 scene PNGs OR corresponding 7 true SVGs, plus identical sky + ground PNGs.
 * No artificial gradient, shapes or drawn ground. Static camera only.
 */
import {createHash} from 'node:crypto';
import {readFile,mkdir,open} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {renderVectorArt} from './art-fonts.mjs';
import {verifySceneLayout} from './forest-static-scene-v1.mjs';

const W=1672,H=941;
const root=resolve(process.env.STICKMAN_OUTPUT_DIR||'/app/generated/images');
const vectorPack=join(root,'scene-packs/pastoral-forest/approach-b-v1');
const pngPack=join(root,'scene-packs/pastoral-forest/approach-b-png-v1');
const outputDir=join(pngPack,'preview');
const prefix='forest-approach-b-cutout-only-windows-v1';
const sha=b=>createHash('sha256').update(b).digest('hex');
const normalize=b=>Buffer.from(b.toString('utf8').replace(/\r\n/g,'\n'),'utf8');
const allowed=/^[a-z][a-z0-9_]*$/;
const srcMime='image/png';
function imageElement(pngBytes,transform,w,h,attrs=''){
  const encoded=pngBytes.toString('base64');
  return '<image '+attrs+' width="'+w+'" height="'+h+'" '+
    (transform?'transform="'+transform+'" ':'')+
    'preserveAspectRatio="none" href="data:'+srcMime+';base64,'+encoded+'"/>';
}
function validateOriginalSvg(contents,id){
  let s=contents.toString('utf8');
  if(!/^<svg\b/.test(s)||!s.includes('<path ')||/<image\b|<script\b|<foreignObject\b|<use\b|data:image/i.test(s))
    throw Error('Untrusted SVG master '+id);
  let first=s.indexOf('>'),last=s.lastIndexOf('</svg>');
  if(first<0||last<0)return '';
  return s.slice(first+1,last).replace(/<title>[\s\S]*?<\/title>/g,'').replace(/<desc>[\s\S]*?<\/desc>/g,'');
}
async function load(){
  const layout=JSON.parse((await readFile(join(vectorPack,'metadata','opening-hybrid-layout.json'))).toString());
  const valid=verifySceneLayout(layout);
  if(valid.immutableProps!==10||valid.masterCount!==7)throw Error('Invalid reference world');
  const pManifestBytes=await readFile(join(pngPack,'metadata','source-manifest.json'));
  const pManifest=JSON.parse(pManifestBytes.toString());
  const imported=JSON.parse((await readFile(join(pngPack,'metadata','import-verified.json'))).toString());
  if(imported.schema!=='FOREST_PNG_IMPORT_PIXEL_VERIFIED_V2' ||
     imported.originalSourceManifestSHA256!==sha(pManifestBytes) || imported.images?.length!==9)
    throw Error('PNG source manifest and immutable verified import do not match');
  const importedByName=new Map(imported.images.map(i=>[i.name,i]));
  const sManifest=JSON.parse((await readFile(join(vectorPack,'metadata','asset-manifest.json'))).toString());
  if(pManifest.schema!=='FOREST_PNG_MASTER_SOURCES_V1'||pManifest.items?.length!==9||
     sManifest.assets?.length!==7)throw Error('Missing source assets');
  const pngs=new Map(), svgs=new Map(), hashes={};
  for(const item of pManifest.items){
    if(!/^[a-z][a-z0-9_]*\.png$/.test(item.name))throw Error('Unsafe asset filename');
    const b=await readFile(join(pngPack,'source-png',item.name));
    const installed=importedByName.get(item.name);
    if(!installed || sha(b)!==installed.sha256 ||
       installed.pixelSha256!==item.pixelSha256 ||
       installed.originalFileSHA256!==item.sha256 || b.length!==installed.bytes)
      throw Error('PNG source or independent Windows pixel verification mismatch: '+item.name);
    pngs.set(item.name.replace('.png',''),b);
    hashes[item.name]=installed.sha256;
  }
  for(const item of sManifest.assets){
    const name=item.assetId.replace('forest.svg.v1.','');
    if(!allowed.test(name)||item.svg!=='svg/'+name+'.svg')throw Error('Unsafe SVG asset filename');
    const b=normalize(await readFile(join(vectorPack,item.svg)));
    if(b.length!==item.svgBytes||sha(b)!==item.svgSha256)throw Error('SVG source checksum mismatch '+name);
    svgs.set(name,validateOriginalSvg(b,name));
    hashes[name+'.svg']=item.svgSha256;
  }
  if(pngs.size!==9||svgs.size!==7)throw Error('Incomplete sources');
  return {layout,pngs,svgs,hashes};
}
function compose({layout,pngs,svgs,hashes},variant,registration=null){
  if(variant!=='png'&&variant!=='svg')throw Error('Bad variant');
  const out=[
    '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="'+W+'" height="'+H+'" viewBox="0 0 '+W+' '+H+'">',
    '<title>Approach B cutout-only '+variant+' reference-view comparison</title>',
    '<desc>Static 55-degree camera; all scenery sourced from original 9 PNGs (or 7 matching SVG foregrounds). No procedural sky or floor.</desc>',
    imageElement(pngs.get('sky_sun_clouds'),'',W,H,'data-role="source-sky"')
  ];
  // Ground plate authored from actual source PNG; it is NOT yet physical 3D terrain.
  const world=layout.worldProps.slice().sort((a,b)=>b.depth-a.depth);
  for(const p of world){
    if(p.depth < 26 && !out.some(x=>x.includes('data-role="source-ground"')))
      out.push(imageElement(pngs.get('ground_meadow'),'',W,H,'data-role="source-ground"'));
    const [sx,sy,tx,ty]=registration && variant==='png'
      ? registeredAffineForBox(p.visualBoxPx,registration.get(p.asset))
      : p.imageAffineAtView;
    const tr='matrix('+[sx,0,0,sy,tx,ty].map(x=>Number(x.toFixed(9))).join(' ')+')';
    let inner;
    if(variant==='svg')inner=svgs.get(p.asset);
    else{
      const b=pngs.get(p.asset);
      const dims={
        character_white_hair_walking:[1086,1448],
        forest_treeline_midground:[1672,941],
        mountains_hills_far:[1672,941],
        rocks_leaves_left:[1448,1086],
        rocks_shrubs_right:[1448,1086],
        tree_olive_hero:[1086,1448],
        tree_pine_hero:[1086,1448]
      }[p.asset];
      if(!b||!dims)throw Error('Missing original image '+p.asset);
      inner=imageElement(b,'',dims[0],dims[1]);
    }
    if(!inner)throw Error('Unknown original asset '+p.asset);
    out.push('<g data-world-id="'+p.id+'" data-asset="'+p.asset+'" data-fixed-z="'+p.depth+'" transform="'+tr+'">'+inner+'</g>');
  }
  out.push('</svg>');
  return out.join('\n');
}
async function immutableFile(path,bytes){
  try{
    const existing=await readFile(path);
    if(sha(existing)!==sha(bytes))throw Error('Refusing to overwrite different Windows preview '+path);
    return 'REUSED_IDENTICAL';
  }catch(e){if(e.code!=='ENOENT')throw e}
  const f=await open(path,'wx',0o644);
  try{await f.writeFile(bytes);await f.sync()}finally{await f.close()}
  return 'INSTALLED';
}
export async function renderComparison(){
  const data=await load();
  const versions=[];
  const generated=[];
  for(const variant of ['png','svg']){
    const svg=compose(data,variant);
    const png=Buffer.from(renderVectorArt(svg,W).asPng());
    if(png.length<15000||png.subarray(0,8).toString('hex')!=='89504e470d0a1a0a')
      throw Error('Invalid generated '+variant+' PNG');
    generated.push({variant,bytes:png,name:prefix+'-'+variant+'.png'});
  }
  await mkdir(outputDir,{recursive:true});
  for(const g of generated){
    const state=await immutableFile(join(outputDir,g.name),g.bytes);
    versions.push({variant:g.variant,filename:g.name,sha256:sha(g.bytes),
                   bytes:g.bytes.length,status:state});
  }
  const receipt={schema:'FOREST_CUTOUT_ONLY_PNG_VS_SVG_V1',
    status:'READY_FOR_OWNER_REVIEW',canvas:{width:W,height:H},
    camera:data.layout.openingCamera,
    staticWorldProps:10,svgMasterCount:7,pngMasterCount:9,
    noProceduralSkyOrGround:true,skySource:'sky_sun_clouds.png',
    groundSource:'ground_meadow.png',
    groundIsStaticPlateNotYetWorldTerrain:true,
    variants:versions,sourceSHA256:data.hashes,
    artisticApproval:false,videoRendered:false,
    notes:['Same sky and ground PNGs, same positions, same camera and Z for both variants.',
           'Ground is a real authored cutout but still presented as a static camera-facing plate, not horizontal mesh.',
           'Do not treat a flattened source image as a 2.5D scene or this preview as a camera flight.']};
  await immutableFile(join(outputDir,prefix+'.json'),Buffer.from(JSON.stringify(receipt,null,2)+'\n'));
  return {status:'READY',windowsRelativeFolder:'images/scene-packs/pastoral-forest/approach-b-png-v1/preview',
          variants:versions,sourcePngCount:9,sourceSvgCount:7,
          staticWorldProps:10,noProceduralSkyOrGround:true,
          videoRendered:false,artisticApproval:false};
}

// V2 is deliberately a NEW immutable comparison, not a rerender/overwrite of V1.
// All card Z depths, normals, draw order and world-space anchors remain unchanged.
// Only the one-time source-PNG-to-authored-silhouette registration is corrected.
export function alphaBoundsFromPixels(pixels,width,height,threshold=64){
  if(!Number.isInteger(width)||!Number.isInteger(height)||width<1||height<1||
     !Number.isInteger(threshold)||threshold<1||threshold>254||
     !pixels||pixels.length!==width*height*4)
    throw Error('Invalid PNG alpha raster/geometry');
  let minX=width,minY=height,maxX=-1,maxY=-1,count=0;
  for(let y=0;y<height;y++)for(let x=0;x<width;x++){
    if(pixels[(y*width+x)*4+3]>=threshold){
      if(x<minX)minX=x;if(x>maxX)maxX=x;
      if(y<minY)minY=y;if(y>maxY)maxY=y;count++;
    }
  }
  if(maxX<minX||maxY<minY||count<8)throw Error('PNG has no usable opaque subject');
  return {bounds:[minX,minY,maxX+1,maxY+1],opaquePixels:count,
          coverage:count/(width*height)};
}
export function registeredAffineForBox(box,alpha){
  if(!Array.isArray(box)||box.length!==4||!box.every(Number.isFinite)||
     box[2]<=0||box[3]<=0||!alpha||!Array.isArray(alpha.bounds)||
     alpha.bounds.length!==4||!alpha.bounds.every(Number.isFinite))
    throw Error('Invalid registered source geometry');
  const [x0,y0,x1,y1]=alpha.bounds,[u,v,w,h]=box;
  if(x1<=x0||y1<=y0)throw Error('Invalid positive alpha bounds');
  const sx=w/(x1-x0),sy=h/(y1-y0),tx=u-sx*x0,ty=v-sy*y0;
  if(![sx,sy,tx,ty].every(Number.isFinite))throw Error('Unprojectable PNG geometry');
  return [sx,sy,tx,ty];
}
function originalDimensions(name){
  const dims={
    character_white_hair_walking:[1086,1448],
    forest_treeline_midground:[1672,941],
    mountains_hills_far:[1672,941],
    rocks_leaves_left:[1448,1086],
    rocks_shrubs_right:[1448,1086],
    tree_olive_hero:[1086,1448],
    tree_pine_hero:[1086,1448]
  }[name];
  if(!dims)throw Error('Unregistered forest prop '+name);
  return dims;
}
function registerOriginalPngs(data){
  const registered=new Map();
  const used=new Set(data.layout.worldProps.map(p=>p.asset));
  if(used.size!==7)throw Error('Unexpected forest asset count');
  for(const name of used){
    const [width,height]=originalDimensions(name);
    const bytes=data.pngs.get(name);
    if(!bytes)throw Error('Missing verified original PNG '+name);
    // Uses the SAME resvg renderer as the real still; inspect the native
    // alpha pixels, not the surrounding 1086x1448/1672x941 PNG canvas.
    const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+
       '" height="'+height+'" viewBox="0 0 '+width+' '+height+'">'+
       imageElement(bytes,'',width,height)+'</svg>';
    const raster=renderVectorArt(svg,width);
    const result=alphaBoundsFromPixels(raster.pixels,width,height,64);
    registered.set(name,result);
  }
  return registered;
}
export async function renderComparisonRegistered(){
  const data=await load(); // exact nine SHA-pin checks and seven source SVG checks
  const registration=registerOriginalPngs(data);
  const v2prefix='forest-approach-b-alpha-registered-windows-v2';
  const variants=[];
  const generated=[];
  for(const variant of ['png','svg']){
    const scene=compose(data,variant,registration);
    const pixels=Buffer.from(renderVectorArt(scene,W).asPng());
    if(pixels.length<15000||pixels.subarray(0,8).toString('hex')!=='89504e470d0a1a0a')
      throw Error('Invalid V2 '+variant+' PNG output');
    generated.push({variant,bytes:pixels,filename:v2prefix+'-'+variant+'.png'});
  }
  await mkdir(outputDir,{recursive:true});
  for(const item of generated){
    const status=await immutableFile(join(outputDir,item.filename),item.bytes);
    variants.push({variant:item.variant,filename:item.filename,
      sha256:sha(item.bytes),bytes:item.bytes.length,status});
  }
  const transforms=data.layout.worldProps.map(p=>({
    id:p.id,asset:p.asset,worldDepth:p.depth,world:p.world,
    authoredVisualBoxPx:p.visualBoxPx,
    originalPngAlphaBounds:registration.get(p.asset).bounds,
    pngAffineAtOpening:registeredAffineForBox(p.visualBoxPx,registration.get(p.asset)),
    svgAffineAtOpening:p.imageAffineAtView
  }));
  const receipt={schema:'FOREST_CUTOUT_ONLY_PNG_VS_SVG_V2',
    status:'READY_FOR_OWNER_VISUAL_REVIEW',canvas:{width:W,height:H},
    camera:data.layout.openingCamera,staticWorldProps:10,
    pngSourceCount:9,svgSourceCount:7,
    noProceduralSkyOrGround:true,
    registrationMethod:'NATIVE_RES_VECTORIZED_PNG_ALPHA_THRESHOLD_64_OF_255',
    registrationByAsset:Object.fromEntries(registration),
    openingTransforms:transforms,
    immutableWorld:true,originalSourceSHA256:data.hashes,
    groundIsStaticPlateNotYetWorldTerrain:true,
    variants,artisticApproval:false,videoRendered:false,
    note:'Alpha-pivot registration occurs exactly once. Neither cutouts nor camera move in this static composition.'};
  await immutableFile(join(outputDir,v2prefix+'.json'),
    Buffer.from(JSON.stringify(receipt,null,2)+'\n'));
  return {status:'READY',windowsRelativeFolder:
    'images/scene-packs/pastoral-forest/approach-b-png-v1/preview',
    variants,sourcePngCount:9,sourceSvgCount:7,
    staticWorldProps:10,alphaRegistrationCount:registration.size,
    noProceduralSkyOrGround:true,videoRendered:false,artisticApproval:false};
}
