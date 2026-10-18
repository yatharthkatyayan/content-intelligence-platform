/**
 * Editable multi-layer art prototype. Deliberately a STILLS-ONLY review path:
 * these hand-authored SVG layers are not approved as production animation.
 * Hero anatomy, facial designs and pivots are shared by unrelated stories.
 *
 * Scene definitions contain placement and pose only. No scene authors SVG
 * character paths, and there are no bitmap embeds or AI image calls.
 */
import {readFile,realpath} from 'node:fs/promises';
import {resolve,relative,isAbsolute} from 'node:path';
import {loadLibrary} from './registry.mjs';
import {REQUIRED_CHARACTER_LAYERS,validateAssetPath} from './schema-v1.mjs';

const WHITE='#FEFDF9', INK='#18181A', RED='#D73E3C', GRAY='#BEBEB7';
const escapeXML=(v)=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;')
  .replaceAll('"','&quot;');
const finite=n=>Number.isFinite(n);
const xy=(point)=>point.map(v=>Math.round(v*1000)/1000);
const arr=p=>Array.isArray(p)&&p.length===2&&p.every(finite);

export const REVIEW_VARIANTS=Object.freeze({
  run:{name:'stickman-neutral-hero-run-zombie-v0-2-r3.png',width:1080,height:1920},
  throw:{name:'stickman-neutral-hero-throw-v0-2-r3.png',width:1080,height:1920},
  bus:{name:'stickman-neutral-hero-missed-bus-v0-2-r3.png',width:1920,height:1080},
  sheet:{name:'stickman-neutral-hero-pose-sheet-v0-2-r3.png',width:1080,height:1920},
});

const POSES=Object.freeze({
  'panic-run':{
    hip:[0,0],shoulder:[33,-136],head:[52,-254],headTilt:-7,
    leftArm:{root:[13,-134],elbow:[-76,-174],hand:[-116,-237]},
    rightArm:{root:[55,-136],elbow:[140,-102],hand:[174,-34]},
    leftLeg:{root:[-14,4],knee:[75,63],foot:[140,119]},
    rightLeg:{root:[19,4],knee:[-65,73],foot:[-140,165]}
  },
  lookback:{
    hip:[0,0],shoulder:[23,-131],head:[-5,-250],headTilt:22,
    leftArm:{root:[-2,-132],elbow:[-86,-101],hand:[-110,-44]},
    rightArm:{root:[44,-128],elbow:[126,-181],hand:[177,-163]},
    leftLeg:{root:[-13,4],knee:[81,59],foot:[114,124]},
    rightLeg:{root:[18,4],knee:[-68,88],foot:[-135,155]}
  },
  throw:{
    hip:[0,0],shoulder:[20,-137],head:[32,-264],headTilt:-9,
    leftArm:{root:[-1,-137],elbow:[-56,-110],hand:[-85,-60]},
    rightArm:{root:[40,-136],elbow:[129,-218],hand:[224,-246]},
    leftLeg:{root:[-13,4],knee:[-94,89],foot:[-131,153]},
    rightLeg:{root:[16,4],knee:[101,83],foot:[143,146]}
  },
  climb:{
    hip:[0,0],shoulder:[9,-135],head:[15,-258],headTilt:8,
    leftArm:{root:[-15,-136],elbow:[-53,-203],hand:[-66,-278]},
    rightArm:{root:[30,-135],elbow:[70,-195],hand:[91,-261]},
    leftLeg:{root:[-15,4],knee:[-99,71],foot:[-103,136]},
    rightLeg:{root:[16,4],knee:[95,37],foot:[93,108]}
  },
  relief:{
    hip:[0,0],shoulder:[0,-133],head:[-2,-251],headTilt:4,
    leftArm:{root:[-22,-130],elbow:[-78,-83],hand:[-64,-4]},
    rightArm:{root:[24,-130],elbow:[89,-88],hand:[63,-3]},
    leftLeg:{root:[-15,4],knee:[-47,77],foot:[-58,162]},
    rightLeg:{root:[15,4],knee:[50,80],foot:[67,165]}
  }
});

export function getPose(pose) {
  if (!Object.hasOwn(POSES,pose)) throw new Error('Unknown hero pose: '+pose);
  return structuredClone(POSES[pose]);
}

function mustSafe(relativePath) {
  validateAssetPath(relativePath);
  return relativePath;
}

async function readLayer(relativePath, root) {
  mustSafe(relativePath);
  const allowedRoot=await realpath(resolve(root,'art'));
  const actual=await realpath(resolve(root,relativePath));
  const within=relative(allowedRoot,actual);
  if (isAbsolute(within)||within==='..'||within.startsWith('..'+(process.platform==='win32'?'\\':'/'))) {
    throw new Error('Art asset resolves outside approved art folder');
  }
  const xml=await readFile(actual,'utf8');
  if (/<!--|<script\b|<foreignObject\b|<image\b|<use\b|<!DOCTYPE|<!ENTITY|(?:href|src)\s*=\s*["']https?:\/\/|url\s*\(/i.test(xml)) {
    throw new Error('Unsafe SVG layer: '+relativePath);
  }
  const m=xml.match(/^\s*<svg\b[^>]*viewBox="0 0 (\d+) (\d+)"[^>]*>([\s\S]*?)<\/svg>\s*$/);
  if (!m || !/<(?:path|circle|ellipse|rect)\b/.test(m[3])) {
    throw new Error('Invalid or empty editable SVG layer: '+relativePath);
  }
  return {width:Number(m[1]),height:Number(m[2]),svg:m[3],source:relativePath};
}

export async function loadHeroDraft(root=resolve(import.meta.dirname,'..')) {
  const library=await loadLibrary();
  const hero=library.assets.find(a=>a.id==='character.neutral-stick-hero'&&a.version==='0.2.0');
  if (!hero || hero.status!=='draft'||hero.poseRigComplete!==false||
      hero.rigDraft?.topology!=='humanoid2d-v1') {
    throw new Error('Artwork preview requires the explicitly UNAPPROVED neutral hero draft 0.2.0');
  }
  const layerNames=[...REQUIRED_CHARACTER_LAYERS];
  if (!layerNames.every(name=>hero.rigDraft.layers[name]?.file)) {
    throw new Error('Draft hero lacks a required editable vector part');
  }
  const filenames=layerNames.map(n=>hero.rigDraft.layers[n].file);
  if (new Set(filenames).size!==filenames.length) throw new Error('Flattened art reused in separate rig slots');
  const entries=await Promise.all(layerNames.map(async name=>[name,
    await readLayer(hero.rigDraft.layers[name].file,root)]));
  const layer=Object.fromEntries(entries);
  for (const mood of ['panic','thinking','happy']) {
    for (const slot of ['eyes','mouth']) {
      const f=hero.expressionVariants?.[mood]?.[slot];
      if (!f) throw new Error('Draft hero expression missing: '+mood+'/'+slot);
      layer[slot+'-'+mood]=await readLayer(f,root);
    }
  }
  return Object.freeze({
    assetId:hero.id,version:hero.version,artworkApproval:'DRAFT_UNAPPROVED',
    poseRigComplete:false,layerCount:layerNames.length,layers:layer,
  });
}

function segment(piece, start, end, width=1) {
  if (!arr(start)||!arr(end)) throw new Error('Invalid animated segment endpoints');
  const dx=end[0]-start[0],dy=end[1]-start[1];
  const len=Math.hypot(dx,dy);
  if (len<8) throw new Error('Degenerate limb segment');
  const degrees=Math.atan2(-dx,dy)*180/Math.PI;
  const sx=width,sy=len/104;
  return '<g transform="translate('+xy(start).join(' ')+') rotate('+degrees.toFixed(3)+') scale('+
    sx.toFixed(4)+' '+sy.toFixed(4)+') translate(-60 -8)">'+piece.svg+'</g>';
}

function hand(piece, point, rot=0) {
  if (!arr(point)) throw new Error('Invalid hand joint');
  return '<g transform="translate('+xy(point).join(' ')+') rotate('+rot+') translate(-61 -44)">'+piece.svg+'</g>';
}

function head(part,eyes,mouth,point,tilt=0) {
  if (!arr(point)) throw new Error('Invalid neck/head joint');
  return '<g transform="translate('+xy(point).join(' ')+') rotate('+tilt+') translate(-120 -120)">'+
    part.svg+eyes.svg+mouth.svg+'</g>';
}

export function heroFigure(pack,opts) {
  const {pose,expression='panic',x,y,scale=1,flip=false,headExtra=0}=opts;
  if (![x,y,scale,headExtra].every(finite)||scale<=0||scale>4) {
    throw new Error('Invalid actor placement/scale');
  }
  const p=getPose(pose),l=pack.layers;
  const frame=[];
  // Behind body: back arms and legs, with true separate elbow/knee joints.
  for(const side of ['left','right']){
    const leg=p[side+'Leg'];
    frame.push(segment(l[side+'Thigh'],leg.root,leg.knee,1.0));
    frame.push(segment(l[side+'Shin'],leg.knee,leg.foot,1.0));
    frame.push(hand(l[side+'Foot'],leg.foot,side==='left'?-7:9));
  }
  const a=p.leftArm;
  frame.push(segment(l.leftUpperArm,a.root,a.elbow));
  frame.push(segment(l.leftForearm,a.elbow,a.hand));
  frame.push(hand(l.leftHand,a.hand,-23));
  frame.push(segment(l.torso,p.shoulder,p.hip,1.07));
  // Character front arm can cross the chest and the phone in future.
  const b=p.rightArm;
  frame.push(segment(l.rightUpperArm,b.root,b.elbow));
  frame.push(segment(l.rightForearm,b.elbow,b.hand));
  frame.push(hand(l.rightHand,b.hand,12));
  frame.push(head(l.head,l['eyes-'+expression],l['mouth-'+expression],
    p.head,p.headTilt+headExtra));
  if (expression==='panic') {
    frame.push('<path d="M'+(p.head[0]-113)+' '+(p.head[1]+20)+
      ' q-27 28 -13 58 q19 -3 22 -21z" fill="#90C5D5" stroke="#18181A" stroke-width="3"/>');
  }
  const trans='translate('+x+' '+y+') scale('+ (flip?-scale:scale)+' '+scale+')';
  return '<g data-asset="character.neutral-stick-hero@0.2.0" data-pose="'+
    escapeXML(pose)+'" data-expression="'+escapeXML(expression)+
    '" transform="'+trans+'">'+frame.join('')+'</g>';
}

function intro(width,height){return '<svg xmlns="http://www.w3.org/2000/svg" width="'+width+
  '" height="'+height+'" viewBox="0 0 '+width+' '+height+'">';}
const svgClose='</svg>';
function title(text,x,y,size=72){return '<text x="'+x+'" y="'+y+
  '" fill="#18181A" font-family="DejaVu Sans, Arial, sans-serif" font-weight="900" font-size="'+
  size+'" text-anchor="middle">'+escapeXML(text)+'</text>';}
function motionLines(x,y,flip=false){
  const sign=flip?-1:1;
  return Array.from({length:4},(_,i)=>{
    const yy=y+i*37;
    return '<path d="M'+(x-135*sign)+' '+yy+' l'+(89*sign)+' -8" fill="none" stroke="#B6B6B0" stroke-linecap="round" stroke-width="'+(6-i)+'"/>';
  }).join('');
}
function floor(y,width){return '<path d="M64 '+y+' Q'+width/2+' '+(y+15)+' '+(width-68)+
  ' '+y+'" fill="none" stroke="#CFCFCA" stroke-width="3"/>';}
function description(main,sub,width,height){
  return '<g transform="translate(0 '+(height-175)+')"><rect x="'+(width*.08)+
    '" y="3" width="'+(width*.84)+'" height="120" rx="28" fill="#F3F3F0"/>'+
    title(main,width/2,69,42)+title(sub,width/2,108,23)+'</g>';
}
export function comicBurstFontSize(message){
  // DejaVu Sans bold's wide caps (! and W in particular) must fit inside
  // the irregular starburst's approximately 150px safe central span.
  // Previous fixed 54px size escaped the border for 'THROW!'.
  if(typeof message!=='string' || !/^[A-Z0-9!? ]{1,12}$/.test(message)){
    throw new Error('Only bounded uppercase comic labels are allowed');
  }
  const normalized=message.trim();
  const approximateEmWidth=normalized.split('').reduce((sum,ch)=>{
    if(ch==='W'||ch==='M')return sum+1.08;
    if(ch==='I'||ch==='!'||ch==='1')return sum+0.35;
    if(ch===' ')return sum+0.4;
    return sum+0.76;
  },0);
  return Math.max(19,Math.min(49,Math.floor(137/approximateEmWidth)));
}

function burst(x,y,text,color=INK){
  return '<g><path d="M'+(x-98)+' '+(y-36)+' L'+(x-72)+' '+(y-83)+
    ' L'+(x-35)+' '+(y-63)+' L'+x+' '+(y-104)+' L'+(x+24)+' '+(y-63)+
    ' L'+(x+76)+' '+(y-76)+' L'+(x+76)+' '+(y-23)+' L'+(x+116)+' '+(y+7)+
    ' L'+(x+62)+' '+(y+34)+' L'+(x+39)+' '+(y+84)+' L'+(x-4)+' '+(y+50)+
    ' L'+(x-56)+' '+(y+81)+' L'+(x-67)+' '+(y+28)+' L'+(x-115)+' '+(y+8)+'Z" fill="#fff" stroke="#18181A" stroke-width="9" stroke-linejoin="round"/>'+
    '<text x="'+x+'" y="'+(y+Math.round(comicBurstFontSize(text)*.24))+'" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="'+comicBurstFontSize(text)+'" font-weight="900" fill="'+color+'">'+escapeXML(text)+'</text></g>';
}
function zombieDraft(pack,{x,y,s=.7,pose='lookback',expression='thinking',flip=false,tilt=0}){
  // Costume/monster treatment exists only in this draft look-development
  // scene. It is NOT a shipped reusable zombie actor asset.
  const p=getPose(pose);
  const ragged='<path d="M'+(p.shoulder[0]-28)+' '+(p.shoulder[1]+28)+
    ' L'+(p.shoulder[0]+32)+' '+(p.shoulder[1]+29)+
    ' L'+(p.hip[0]+39)+' '+(p.hip[1]-4)+
    ' L'+(p.hip[0]+14)+' '+(p.hip[1]-15)+
    ' L'+(p.hip[0]-8)+' '+(p.hip[1]+6)+
    ' L'+(p.hip[0]-45)+' '+(p.hip[1]-8)+' Z" fill="#E7E8DC" stroke="#18181A" stroke-width="6"/>';
  return heroFigure(pack,{pose,expression,x,y,scale:s,flip,headExtra:tilt})+
    '<g transform="translate('+x+' '+y+') scale('+(flip?-s:s)+' '+s+')">'+ragged+'</g>';
}

export function sceneSVG(pack,key){
  const variants=REVIEW_VARIANTS;
  if(!Object.hasOwn(variants,key))throw new Error('Unknown fixed pose review frame '+String(key));
  const {width:w,height:h}=variants[key];
  const art=[intro(w,h),'<rect width="100%" height="100%" fill="'+WHITE+'"/>'];
  if(key==='run'){
    art.push('<text x="90" y="142" font-family="DejaVu Sans" fill="#18181A" font-size="28" font-weight="800">SURVIVAL / CONCEPT FRAME</text>');
    art.push(motionLines(340,1000));
    art.push(zombieDraft(pack,{x:740,y:1174,s:.86,pose:'lookback',expression:'thinking',flip:true,tilt:8}));
    art.push(zombieDraft(pack,{x:918,y:1170,s:.68,pose:'panic-run',expression:'panic',flip:true,tilt:-12}));
    art.push(zombieDraft(pack,{x:990,y:1070,s:.52,pose:'relief',expression:'thinking',flip:true,tilt:17}));
    art.push(heroFigure(pack,{pose:'panic-run',expression:'panic',x:395,y:1170,scale:1.56,flip:true}));
    art.push(burst(679,409,'RUN!'));
    art.push(floor(1458,w));art.push(description('WHY DID MY PHONE RING?','ZOMBIE CHASE • HERO CHARACTER V0.2',w,h));
  }else if(key==='throw'){
    art.push('<text x="90" y="142" font-family="DejaVu Sans" fill="#18181A" font-size="28" font-weight="800">SURVIVAL / ACTION BEAT</text>');
    art.push(heroFigure(pack,{pose:'throw',expression:'thinking',x:310,y:1190,scale:1.57,flip:false}));
    art.push('<g transform="translate(751 1160)"><path d="M-105 26 Q-127 -81 -51 -90 L91 -90 Q133 -75 132 16 L127 73 L-119 73Z" fill="#F9F9F7" stroke="#18181A" stroke-width="12"/><path d="M-51 -90 L-13 -145 L75 -145 L105 -88" fill="none" stroke="#18181A" stroke-width="9"/><circle cx="-79" cy="73" r="37" fill="#18181A"/><circle cx="85" cy="73" r="37" fill="#18181A"/><circle cx="-79" cy="73" r="16" fill="#fff"/><circle cx="85" cy="73" r="16" fill="#fff"/></g>');
    art.push('<path d="M490 660 Q640 504 811 790" fill="none" stroke="#B4B4B1" stroke-width="8" stroke-dasharray="14 19"/><g transform="translate(794 803) rotate(34)"><rect x="-23" y="-46" width="46" height="90" rx="9" fill="#18181A"/><rect x="-16" y="-34" width="32" height="63" rx="5" fill="#fff"/><circle cx="0" cy="8" r="7" fill="#D73E3C"/></g>');
    art.push(burst(703,432,'THROW!'));art.push(floor(1510,w));art.push(description('PHONE DECOY','SAME HERO • DIFFERENT POSE',w,h));
  }else if(key==='bus'){
    art.push('<text x="80" y="110" font-family="DejaVu Sans" font-size="29" font-weight="800" fill="#18181A">EVERYDAY COMEDY / NEW STORY</text>');
    art.push('<g transform="translate(1280 263)"><rect width="523" height="453" rx="56" fill="#FBFBF8" stroke="#18181A" stroke-width="16"/><rect x="70" y="75" width="155" height="148" rx="16" fill="#EDF0F0" stroke="#18181A" stroke-width="10"/><rect x="259" y="75" width="200" height="148" rx="16" fill="#EDF0F0" stroke="#18181A" stroke-width="10"/><rect x="238" y="258" width="214" height="170" rx="12" fill="#FEFDF9" stroke="#18181A" stroke-width="10"/><text x="250" y="62" font-size="36" font-family="DejaVu Sans" font-weight="900" text-anchor="middle">BUS 42</text><circle cx="97" cy="448" r="41" fill="#18181A"/><circle cx="431" cy="448" r="41" fill="#18181A"/></g>');
    art.push(motionLines(515,670));
    art.push(heroFigure(pack,{pose:'lookback',expression:'panic',x:540,y:645,scale:1.19,flip:true}));
    art.push(burst(1047,333,'LATE!'));art.push(floor(844,w));
    art.push('<text x="980" y="1020" text-anchor="middle" font-family="DejaVu Sans" font-size="32" fill="#18181A">SAME CHARACTER. COMPLETELY DIFFERENT STORY.</text>');
  }else{
    const slots=[
      ['panic-run','panic',302,540,'PANIC RUN'],
      ['lookback','panic',799,540,'LOOK BACK'],
      ['throw','thinking',290,1267,'THROW'],
      ['relief','happy',789,1267,'RELIEF'],
    ];
    art.push('<text x="540" y="97" text-anchor="middle" fill="#18181A" font-family="DejaVu Sans" font-size="48" font-weight="900">HERO / REUSABLE POSES</text>');
    art.push('<text x="540" y="142" text-anchor="middle" fill="#5C5C5B" font-family="DejaVu Sans" font-size="25">ONE ART PACK • FOUR DISTINCT ACTING POSES</text>');
    art.push('<path d="M540 160 L540 1800 M60 966 L1015 966" stroke="#DADAD5" stroke-width="3"/>');
    for(const [pose,mood,x,y,legend] of slots){
      art.push(heroFigure(pack,{pose,expression:mood,x,y,scale:.94,flip:pose==='panic-run'}));
      art.push(title(legend,x,y+288,28));
    }
    art.push('<text x="540" y="1870" text-anchor="middle" font-family="DejaVu Sans" font-size="20" fill="#696968">DRAFT ORIGINAL SVG PARTS • ART QUALITY NOT APPROVED</text>');
  }
  art.push(svgClose);
  return art.join('');
}
