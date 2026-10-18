import {createHash,randomUUID} from 'node:crypto';
import {mkdir,readFile,readdir,rm,rename,stat,writeFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {renderVectorArt} from '../../art-fonts.mjs';
/** Original premium 2.5D SVG puppet: editable geometry, not the approved PNG concept. */
export const PREMIUM_STYLE={ink:'#0c1323',cloth:'#39365e',rim:'#6a91ff',amber:'#e8ad77'};
const N=n=>Number(n.toFixed(2));const E=(t,a,b)=>{let x=Math.max(0,Math.min(1,(t-a)/(b-a)));return x*x*(3-2*x)};
export function puppetDefs(){return '<defs><radialGradient id="p-head" cx=".38" cy=".22" r=".95"><stop stop-color="#39415b"/><stop offset=".4" stop-color="#1b2339"/><stop offset="1" stop-color="#080e20"/></radialGradient><linearGradient id="p-cloth" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#80769b"/><stop offset=".4" stop-color="#484366"/><stop offset=".8" stop-color="#272c50"/><stop offset="1" stop-color="#171e37"/></linearGradient><linearGradient id="p-sleeve" x1="0" x2="1"><stop stop-color="#73688f"/><stop offset=".5" stop-color="#393959"/><stop offset="1" stop-color="#17203b"/></linearGradient><linearGradient id="p-pants" x1="0" x2=".8" y1="0" y2="1"><stop stop-color="#404862"/><stop offset="1" stop-color="#111c32"/></linearGradient><radialGradient id="p-amber"><stop stop-color="#e6aa6d" stop-opacity=".38"/><stop offset="1" stop-color="#e6aa6d" stop-opacity="0"/></radialGradient><radialGradient id="p-blue"><stop stop-color="#698dff" stop-opacity=".33"/><stop offset="1" stop-color="#698dff" stop-opacity="0"/></radialGradient></defs>'}

function hands(x,y,d,open){
 let fingers='';
 for(let i=0;i<4;i++){const yy=(i-1.5)*12;fingers+='<path d="M'+N(x+d*12)+' '+N(y+yy*.7)+' Q'+N(x+d*34)+' '+N(y+yy*1.3-6)+' '+N(x+d*(32+18*open))+' '+N(y+yy*1.5)+'" fill="none" stroke="#090f20" stroke-width="11" stroke-linecap="round"/><path d="M'+N(x+d*13)+' '+N(y+yy*.7)+' L'+N(x+d*(31+17*open))+' '+N(y+yy*1.5)+'" fill="none" stroke="#333950" stroke-width="6" stroke-linecap="round"/>';}
 return '<ellipse cx="'+N(x)+'" cy="'+N(y)+'" rx="24" ry="29" fill="#171d31" stroke="#0a0f20" stroke-width="7"/>'+fingers;
}
function arm(d,active,front){
 const dir=front?d:-d,sh=dir*77,el=dir*(112+30*active),wr=dir*(142+100*active),ey=-295-78*active,wy=-232-130*active;
 const line='M'+N(sh)+' -352 Q'+N(dir*134)+' '+N(ey-5)+' '+N(el)+' '+N(ey)+' L'+N(wr)+' '+N(wy);
 return '<g data-part="'+(front?'front-arm':'rear-arm')+'"><path d="'+line+'" stroke="#0a1123" stroke-width="78" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="'+line+'" stroke="url(#p-sleeve)" stroke-width="63" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M'+N(sh)+' -368 Q'+N(dir*107)+' -382 '+N(dir*124)+' -331" fill="none" stroke="#ba9bad" stroke-width="7" opacity=".5"/><path d="M'+N(wr-dir*20)+' '+N(wy+8)+' L'+N(wr+dir*7)+' '+N(wy-5)+'" stroke="#9b88b3" stroke-width="14"/>'+hands(wr,wy,dir,active)+'</g>';
}
function leg(d,walk){
 const knee=d*60+walk*d*19,ank=d*64+walk*d*34,lift=Math.max(0,walk*d)*14;
 const path='M'+N(d*43)+' -160 Q'+N(knee)+' -104 '+N(knee)+' -92 L'+N(ank)+' '+N(-49-lift);
 return '<g data-part="'+(d<0?'left-leg':'right-leg')+'"><path d="'+path+'" stroke="#091126" stroke-width="70" fill="none" stroke-linecap="round"/><path d="'+path+'" stroke="url(#p-pants)" stroke-width="53" fill="none" stroke-linecap="round"/><path d="M'+N(ank-39)+' '+N(-51-lift)+' Q'+N(ank+9)+' '+N(-70-lift)+' '+N(ank+57)+' '+N(-40-lift)+' L'+N(ank+55)+' '+N(-14-lift)+' Q'+N(ank+5)+' '+N(-3-lift)+' '+N(ank-42)+' '+N(-19-lift)+'Z" stroke="#0b1022" stroke-width="7" fill="#1b253e"/><path d="M'+N(ank-36)+' '+N(-16-lift)+' Q'+N(ank+10)+' '+N(-6-lift)+' '+N(ank+53)+' '+N(-15-lift)+'" stroke="#b1aec8" stroke-width="10" fill="none"/></g>';
}
function face(emotion,time,mirror){
 const fear=emotion==='fear',pred=emotion==='predator';
 const blink=Math.max(0,1-Math.abs(time-(mirror?0.65:1.52))/.16);
 const wide=fear?28:pred?11:19,ey=fear?-537:-526;
 let eyes='';
 for(const x of [-47,46])eyes+=blink>.75?
 '<path d="M'+(x-23)+' '+ey+' Q'+x+' '+(ey-6)+' '+(x+23)+' '+ey+'" stroke="#fff8fa" stroke-width="8" stroke-linecap="round" fill="none"/>':
 '<path d="M'+(x-22)+' '+(ey-7)+' Q'+x+' '+(ey-wide*2)+' '+(x+22)+' '+(ey-7)+' Q'+x+' '+(ey+wide)+' '+(x-22)+' '+(ey-7)+'Z" fill="#f8f5f4" stroke="#151729" stroke-width="5"/>';
 const brow=pred?'<path d="M-80 -571 L-19 -543 M20 -543 L80 -571" stroke="#c7b8d5" stroke-width="8" stroke-linecap="round"/>':'<path d="M-81 -572 Q-49 '+(fear?-608:-589)+' -17 -569 M18 -569 Q50 '+(fear?-608:-589)+' 82 -572" stroke="#d4c3d7" stroke-width="7" fill="none" stroke-linecap="round"/>';
 const mouth=fear?'<ellipse cx="0" cy="-459" rx="12" ry="15" fill="#c7c0d0"/>':pred?'<path d="M-29 -473 Q3 -450 33 -479" stroke="#bcb4d0" stroke-width="5" fill="none"/>':'<path d="M-17 -465 Q1 -468 18 -465" stroke="#8a899f" stroke-width="4" fill="none"/>';
 return '<g data-part="face">'+brow+eyes+'<path d="M-65 -484 Q-43 -474 -21 -480 M23 -480 Q44 -476 67 -485" stroke="#6a6681" stroke-width="3" opacity=".53" fill="none"/>'+mouth+'</g>';
}
export function premiumActor({x,y,scale=1,time=0,emotion='suspicious',reach=0,mirror=false,walk=0}={}){
 const d=mirror?1:-1;
 const breathe=2*Math.sin(time*2.7+(mirror?.7:0));
 return '<g data-character="'+(mirror?'mirror-double':'hero')+'" transform="translate('+N(x)+' '+N(y+breathe)+') scale('+N(scale)+')">'+
 '<ellipse cx="0" cy="-5" rx="151" ry="24" fill="#020813" opacity=".45"/>'+
 leg(-1,walk)+leg(1,walk)+
 '<g data-part="upper-body" transform="rotate('+N((mirror?-1:1)*reach*2.7)+' 0 -190)">'+
 '<path d="M-97 -393 Q-118 -446 -59 -477 Q0 -490 58 -477 Q116 -446 98 -393 L73 -343 -74 -343Z" fill="#20233d" stroke="#0a1022" stroke-width="10"/>'+
 arm(d,0,false)+
 '<g data-part="jacket"><path d="M-78 -394 Q-125 -370 -112 -294 L-89 -171 Q0 -142 89 -171 L111 -296 Q127 -373 77 -395 L44 -397 L-43 -397Z" fill="url(#p-cloth)" stroke="#0a1021" stroke-width="12"/>'+
 '<path d="M-59 -387 Q-9 -337 -4 -305 L-17 -174 L-74 -183Z" fill="#af8da5" opacity=".14"/>'+
 '<path d="M64 -369 Q97 -337 86 -234 L63 -169 L20 -168 L42 -308Z" fill="#0c1533" opacity=".49"/>'+
 '<path d="M-56 -384 L-29 -342 L-3 -362 L26 -343 L57 -384" fill="none" stroke="#9e83ab" stroke-width="12" stroke-linejoin="round"/>'+
 '<path d="M-25 -339 L-20 -212 M22 -337 L26 -216" stroke="#a99bbc" stroke-width="5"/>'+
 '<path d="M-2 -349 V-170" stroke="#11172c" stroke-width="9"/>'+
 '<path d="M-80 -249 Q-44 -270 -13 -245 L-18 -205 L-81 -204Z M16 -246 Q44 -269 81 -251 L81 -204 L19 -207Z" fill="#1c223e" stroke="#6b5d87" stroke-width="5"/>'+
 '<path d="M-81 -184 Q-1 -166 81 -185" fill="none" stroke="#9589aa" stroke-width="17" opacity=".7"/>'+
 '<path d="M-98 -363 Q-126 -317 -108 -271" fill="none" stroke="#b9a2b7" stroke-width="8" opacity=".5"/></g>'+
 arm(d,reach,true)+
 '<path d="M-18 -408 L-19 -441 L18 -441 L19 -408Z" fill="#11182a" stroke="#070b19" stroke-width="7"/>'+
 '<g data-part="head" transform="rotate('+(emotion==='fear'?-6:emotion==='predator'?5:0)+' 0 -519)">'+
 '<circle cx="0" cy="-520" r="115" fill="url(#p-head)" stroke="#050a18" stroke-width="10"/>'+
 '<path d="M-107 -563 Q-90 -619 -34 -634" stroke="#ffc18d" stroke-width="11" stroke-linecap="round" fill="none" opacity=".9"/>'+
 '<path d="M53 -629 Q123 -592 111 -520 Q105 -469 84 -449" stroke="#678bff" stroke-width="12" stroke-linecap="round" fill="none" opacity=".95"/>'+
 '<ellipse cx="-39" cy="-588" rx="52" ry="20" transform="rotate(-25 -39 -588)" fill="#8f9abc" opacity=".15"/>'+
 face(emotion,time,mirror)+'</g></g></g>';
}

export const PREMIUM_SAMPLE={frames:96,fps:24,width:1080,height:1920,durationSeconds:4};

const filmEase=(t,a,b)=>{const x=Math.max(0,Math.min(1,(t-a)/(b-a)));return x*x*(3-2*x)};

function premiumRoom(){
 return '<rect width="1080" height="1920" fill="#172137"/>'+
 '<rect y="1450" width="1080" height="470" fill="#1e2b41"/>'+
 '<path d="M0 1450H1080" stroke="#51627e" stroke-width="10"/>'+
 '<rect x="620" y="235" width="372" height="535" rx="14" fill="#0b1328" stroke="#61738f" stroke-width="20"/>'+
 '<rect x="638" y="253" width="336" height="497" fill="#294561"/>'+
 '<path d="M642 619Q810 530 974 645V752H642Z" fill="#172b4b"/>'+
 '<path d="M804 253V750 M638 481H974" stroke="#40506d" stroke-width="13"/>'+
 '<ellipse cx="786" cy="1060" rx="430" ry="590" fill="url(#p-amber)"/>'+
 '<ellipse cx="288" cy="1000" rx="392" ry="653" fill="url(#p-blue)"/>'+
 '<rect x="602" y="1296" width="420" height="25" rx="9" fill="#707d94"/>'+
 '<rect x="629" y="1321" width="368" height="204" rx="11" fill="#313a53"/>'+
 '<path d="M648 1366H978 M648 1453H978" stroke="#60728c" stroke-width="6"/>'+
 '<ellipse cx="811" cy="1303" rx="89" ry="11" fill="#9eabb9" opacity=".55"/>'+
 '<rect x="964" y="779" width="45" height="307" rx="18" fill="#354358"/>'+
 '<ellipse cx="985" cy="774" rx="65" ry="30" fill="#efbc8a"/>';
}

export function premiumSceneSVG(frame){
 if(!Number.isInteger(frame)||frame<0||frame>=96)throw Error('Premium Film01 frame outside 0..95');
 const t=frame/24,du=filmEase(t,1.08,2.57),he=filmEase(t,2.51,3.85),glow=filmEase(t,2.6,3.86);
 const mirror=premiumActor({x:291,y:1517,scale:.84,time:t+.2,emotion:t<2.2?'suspicious':'predator',reach:du,mirror:true});
 const real=premiumActor({x:785-12*he,y:1542,scale:.98,time:t,emotion:t<1.2?'suspicious':t<2.7?'fear':'suspicious',reach:he});
 const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">'+puppetDefs()+
 '<defs><linearGradient id="premium-glass"><stop stop-color="#345b6a"/><stop offset=".5" stop-color="#182c44"/><stop offset="1" stop-color="#3d5d6d"/></linearGradient><clipPath id="premium-glass-cut"><rect x="76" y="307" width="456" height="1246" rx="221"/></clipPath></defs>'+
 premiumRoom()+
 '<g data-object="mirror"><rect x="42" y="273" width="516" height="1291" rx="255" fill="#0b1627" stroke="#7b8da5" stroke-width="23"/>'+
 '<rect x="76" y="306" width="457" height="1249" rx="224" fill="url(#premium-glass)" stroke="#bbc9df" stroke-width="8"/>'+
 '<g clip-path="url(#premium-glass-cut)"><path d="M76 1112Q279 995 533 1138V1553H76Z" fill="#1b344b" opacity=".54"/>'+mirror+
 '<rect x="76" y="306" width="457" height="1249" rx="223" fill="#799dff" opacity="'+(.04+.16*glow)+'"/></g>'+
 '<path d="M118 382Q97 658 143 839" stroke="#e1edff" opacity=".31" stroke-width="11" fill="none"/></g>'+
 real+(glow>.01?'<g fill="none" stroke="#c5efff" opacity="'+(0.68*(1-glow))+'"><ellipse cx="520" cy="1150" rx="'+(18+100*glow)+'" ry="'+(20+150*glow)+'" stroke-width="8"/></g>':'')+'</svg>';
 if(/<(?:text|image|script|foreignObject|use)\b/i.test(svg))throw Error('Only original vector and no text');
 return svg;
}

const premiumRoot=resolve(process.env.STICKMAN_OUTPUT_DIR||'./out','..');
const premiumDir=join(premiumRoot,'stickman-film01-premium-frames-v1');
const premiumImages=join(premiumRoot,'images');
const premiumName=i=>'frame-'+String(i).padStart(3,'0')+'.png';
const hash=b=>createHash('sha256').update(b).digest('hex');
const premiumSvgFile='stickman-film01-premium-master-v1.svg',premiumPngFile='stickman-film01-premium-master-v1.png';
export function premiumPng(frame,width=1080){return Buffer.from(renderVectorArt(premiumSceneSVG(frame),width).asPng());}
export function premiumPreview(){
 const samples=[11,50,87].map(frame=>{
  const png=premiumPng(frame,270);
  if(png.length>140000)throw Error('Premium preview exceeded safe size');
  return {frame,width:270,height:480,mimeType:'image/png',previewBase64:png.toString('base64')};
 });
 return {filmId:'original.stickman.mirror-took-my-life.01',durationSeconds:4,fps:24,frames:96,
  samples,onScreenText:false,productionReady:false,fullFilmRendered:false,originalVector:true};
}
export async function premiumInspect(){
 const names=(await readdir(premiumDir)).filter(x=>/^frame-\d{3}\.png$/.test(x)).sort();
 if(names.length!==96||names.some((x,i)=>x!==premiumName(i)))throw Error('Premium POC frames incomplete');
 const svg=await readFile(join(premiumImages,premiumSvgFile),'utf8'),png=await readFile(join(premiumImages,premiumPngFile));
 if(!svg.startsWith('<svg')||/<(?:text|image|script|foreignObject|use)\b/i.test(svg)||
 png.readUInt32BE(16)!==1080||png.readUInt32BE(20)!==1920)throw Error('Premium editable SVG or native still bad');
 return {frames:96,frameCount:96,width:1080,height:1920,fps:24,durationSeconds:4,
  frameDir:'generated/stickman-film01-premium-frames-v1',
  svgFile:'generated/images/'+premiumSvgFile,pngFile:'generated/images/'+premiumPngFile,
  svgSha256:hash(Buffer.from(svg)),pngSha256:hash(png),
  renderer:'ORIGINAL_PREMIUM_2P5D_SVG_RESVG',onScreenText:false,fullFilmRendered:false,productionReady:false};
}

export async function premiumRender(){
 try{return {status:'ALREADY_PRESENT',...await premiumInspect()};}
 catch(e){if(e?.code!=='ENOENT')throw e;}
 await mkdir(premiumImages,{recursive:true});
 const temporary=join(premiumRoot,'.premium-svg-'+randomUUID());
 await mkdir(temporary);
 let promoted=false;
 try{
  for(let i=0;i<96;i++){
   const frame=premiumPng(i);
   if(frame.length<12000||frame.readUInt32BE(16)!==1080||frame.readUInt32BE(20)!==1920)
    throw Error('Premium native frame failed: '+i);
   await writeFile(join(temporary,premiumName(i)),frame,{flag:'wx'});
  }
  for(const dest of [premiumDir,join(premiumImages,premiumSvgFile),join(premiumImages,premiumPngFile)]){
   try{await stat(dest);throw Error('Existing premium art cannot be overwritten');}
   catch(e){if(e?.code!=='ENOENT')throw e;}
  }
  await writeFile(join(premiumImages,premiumSvgFile),premiumSceneSVG(72),{flag:'wx'});
  await writeFile(join(premiumImages,premiumPngFile),premiumPng(72),{flag:'wx'});
  await rename(temporary,premiumDir);
  promoted=true;
  return {status:'RENDERED',...await premiumInspect()};
 }finally{if(!promoted)await rm(temporary,{recursive:true,force:true});}
}
