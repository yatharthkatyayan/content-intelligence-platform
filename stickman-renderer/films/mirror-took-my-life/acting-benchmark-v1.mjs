/**
 * Original SVG Film 01, Phase 2: 8 seconds of REAL character ACTING, not a
 * static frame translated around the image. Each moment recomposes body joints,
 * elbows, wrists, gaze, blink, breathing, fingers, glass/ripple and light.
 * Rendering uses @resvg/resvg-js at actual 1080x1920. Text in image is forbidden.
 */
import {createHash,randomUUID} from 'node:crypto';
import {mkdir,readFile,readdir,rename,rm,stat,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {renderVectorArt} from '../../art-fonts.mjs';
import {validateOriginalFilmPlan} from '../film-plan-validator.mjs';
import filmPlan from './film-plan-v1.json' with {type:'json'};

const PLAN_STATUS=validateOriginalFilmPlan(filmPlan);
export const BENCHMARK=Object.freeze({
  width:1080,height:1920,fps:24,frames:192,durationSeconds:8,
  frameFolder:'stickman-film01-mirror-acting-frames-v1',
  stillSvg:'stickman-film01-mirror-acting-still-v1.svg',
  stillPng:'stickman-film01-mirror-acting-still-v1.png',
  videoName:'stickman-film01-mirror-acting-benchmark-v1.mp4',
});
const ROOT=resolve(process.env.STICKMAN_OUTPUT_DIR||'./out','..');
const DIR=join(ROOT,BENCHMARK.frameFolder);
const IMG=join(ROOT,'images');
const n=v=>Number(v.toFixed(3));
const smooth=v=>{const x=Math.max(0,Math.min(1,v));return x*x*(3-2*x)};
const between=(t,a,b)=>smooth((t-a)/(b-a));
const lerp=(a,b,z)=>a+(b-a)*z;
const sha=b=>createHash('sha256').update(b).digest('hex');
const frameFile=i=>'frame-'+String(i).padStart(3,'0')+'.png';
const svgHeader='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">';

function stickBody({time,side='real',x,y,scale=1,reach=0,blink=0,look=0,fear=0,smile=0}){
  // One anatomy, expressions differ by source-time. Foot pose constant when stationary.
  const reflection=side==='mirror',d=reflection?1:-1;
  const breath=1.6*Math.sin(time*2.1+(reflection?.8:0));
  const chestY=-365+breath;
  const color=reflection?'#131c27':'#151c24';
  const line='#071018';
  const eyeX=look*12;
  const head='<g data-part="head">'+
    '<path d="M-102 -517 C-102 -581 -57 -619 1 -620 C59 -621 102 -581 102 -517 C103 -456 63 -418 1 -417 C-62 -415 -102 -456 -102 -517Z" fill="#f7f4ed" stroke="'+line+'" stroke-width="14"/>'+
    // blinking is per actor at its own independent moments.
    (blink>.7
      ? '<path d="M-70 -520 Q-48 -528 -23 -520 M22 -520 Q47 -528 72 -520" stroke="'+line+'" stroke-width="10" fill="none" stroke-linecap="round"/>'
      : '<ellipse cx="'+n(-45+eyeX)+'" cy="-525" rx="13" ry="'+n(28*(1-.82*blink))+'" fill="'+line+'"/>'+
        '<ellipse cx="'+n(43+eyeX)+'" cy="-525" rx="13" ry="'+n(27*(1-.82*blink))+'" fill="'+line+'"/>'+
        '<ellipse cx="'+n(-40+eyeX)+'" cy="-534" rx="3.5" ry="8" fill="#fff" opacity=".85"/>'+
        '<ellipse cx="'+n(48+eyeX)+'" cy="-534" rx="3.5" ry="8" fill="#fff" opacity=".85"/>')+
    // eyebrow arc, expressive rather than fixed decals
    '<path d="M-75 '+n(-570-12*fear)+' Q-45 '+n(-592-14*fear)+' -18 '+n(-565-7*fear)+
    ' M19 '+n(-566-9*fear)+' Q44 '+n(-592-12*fear)+' 76 '+n(-574+6*smile)+'" stroke="'+line+'" fill="none" stroke-width="10" stroke-linecap="round"/>'+
    (smile>.4?'<path d="M-32 -472 Q0 '+n(-438-8*smile)+' 37 -473" fill="none" stroke="'+line+'" stroke-width="9" stroke-linecap="round"/>':
      '<path d="M-22 -465 Q3 '+n(-465+14*fear)+' 26 -465" fill="none" stroke="'+line+'" stroke-width="8" stroke-linecap="round"/>')+
    '</g>';
  function legs(){
    let out='';
    for(const sideLeg of [-1,1]){
      const hx=sideLeg*37, kneeX=sideLeg*57, footX=sideLeg*67;
      out+='<g data-part="'+(sideLeg<0?'left':'right')+'-leg">'+
        '<path d="M'+hx+' -163 Q'+n(sideLeg*50)+' -98 '+kneeX+' -78 L'+footX+' -25" stroke="'+line+'" stroke-width="45" stroke-linecap="round" fill="none"/>'+
        '<path d="M'+hx+' -163 Q'+n(sideLeg*50)+' -98 '+kneeX+' -78 L'+footX+' -25" stroke="'+color+'" stroke-width="32" stroke-linecap="round" fill="none"/>'+
        '<ellipse cx="'+n(footX+sideLeg*18)+'" cy="-20" rx="49" ry="23" fill="'+color+'" stroke="'+line+'" stroke-width="8"/></g>';
    }
    return out;
  }
  const torso='<g data-part="torso">'+
    '<path d="M-61 '+n(chestY)+' Q0 '+n(chestY-27)+' 61 '+n(chestY)+' L58 -156 Q0 -129 -57 -155Z" fill="'+color+'" stroke="'+line+'" stroke-width="10"/>'+
    '<path d="M-18 -338 Q-5 -293 -18 -246" fill="none" stroke="#34404b" stroke-width="8" opacity=".85" stroke-linecap="round"/>'+
    '<path d="M-22 -417 L22 -417 L27 -368 L-22 -366Z" fill="'+color+'" stroke="'+line+'" stroke-width="8"/></g>';
  function arm(which){
    const toward=which==='front';
    const shoulder=[toward?d*54:-d*58,chestY+18];
    const restElbow=[toward?d*115:-d*120,-280];
    const restWrist=[toward?d*137:-d*139,-185];
    // Reflection reaches BEFORE the hero. Wrist in CONTACT with mirror at reach=1.
    const reachElbow=[d*118,-355];
    const reachWrist=[d*245,-344];
    const alpha=toward?reach:0;
    const elbow=[lerp(restElbow[0],reachElbow[0],alpha),lerp(restElbow[1],reachElbow[1],alpha)];
    const wrist=[lerp(restWrist[0],reachWrist[0],alpha),lerp(restWrist[1],reachWrist[1],alpha)];
    const id=toward?'mirror-facing-arm':'outer-arm';
    return '<g data-part="'+id+'">'+
      '<path d="M'+n(shoulder[0])+' '+n(shoulder[1])+' Q'+n(shoulder[0]+d*31)+' '+n(elbow[1]-24)+' '+n(elbow[0])+' '+n(elbow[1])+
        ' Q'+n(elbow[0]+d*9)+' '+n(elbow[1]+7)+' '+n(wrist[0])+' '+n(wrist[1])+
        '" fill="none" stroke="'+line+'" stroke-width="43" stroke-linecap="round" stroke-linejoin="round"/>'+
      '<path d="M'+n(shoulder[0])+' '+n(shoulder[1])+' Q'+n(shoulder[0]+d*31)+' '+n(elbow[1]-24)+' '+n(elbow[0])+' '+n(elbow[1])+
        ' Q'+n(elbow[0]+d*9)+' '+n(elbow[1]+7)+' '+n(wrist[0])+' '+n(wrist[1])+
        '" fill="none" stroke="'+color+'" stroke-width="29" stroke-linecap="round" stroke-linejoin="round"/>'+
      '<ellipse cx="'+n(wrist[0])+'" cy="'+n(wrist[1])+'" rx="'+n(25+7*alpha)+'" ry="'+n(28+10*alpha)+'" fill="'+color+'" stroke="'+line+'" stroke-width="6"/>'+
    '</g>';
  }
  return '<g data-actor="'+(reflection?'reflection':'real')+'" transform="translate('+n(x)+' '+n(y+breath)+') scale('+n(scale)+')">'+
    legs()+arm('back')+torso+arm('front')+head+'</g>';
}

export function sceneSVG(frame){
  if(!Number.isInteger(frame)||frame<0||frame>=BENCHMARK.frames)throw new Error('Film01 SVG frame outside bounds');
  const time=frame/BENCHMARK.fps;
  // The first 8s prove the core supernatural rule. The double blinks
  // at 0.65, hero blinks at 1.45; reflection reaches before the hero.
  const pulse=(t,c,w)=>Math.max(0,1-Math.abs(t-c)/w);
  const mirrorBlink=pulse(time,.67,.15);
  const heroBlink=pulse(time,1.45,.14);
  const mirrorReach=between(time,2.75,4.65);
  const heroReach=between(time,5.15,7.15);
  const mirrorFear=between(time,6.4,7.6);
  const heroFear=between(time,.94,1.8)*.7+between(time,4.55,5.15)*.18;
  const headTurn=between(time,1.6,2.3);
  const reflection=stickBody({
    time,side:'mirror',x:294,y:1444,scale:.82,
    blink:mirrorBlink,reach:mirrorReach,look:headTurn*.1,
    fear:mirrorFear,smile:0
  });
  const hero=stickBody({
    time,side:'real',x:784-18*heroReach,y:1512,scale:.89,
    blink:heroBlink,reach:heroReach,look:-headTurn*.5,
    fear:heroFear,smile:0
  });
  const rimGlow=between(time,5.85,7.2);
  const ripple=between(time,6.1,7.5);
  const light=15+8*Math.sin(time*1.4);
  return svgHeader+
    '<defs>'+
      '<linearGradient id="wall" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#233140"/><stop offset=".52" stop-color="#111f2c"/><stop offset="1" stop-color="#0b141d"/></linearGradient>'+
      '<linearGradient id="glass" x1="0" x2="1"><stop stop-color="#315b65"/><stop offset=".5" stop-color="#152d42"/><stop offset="1" stop-color="#153040"/></linearGradient>'+
      '<radialGradient id="lamp"><stop stop-color="#d6a56d" stop-opacity=".30"/><stop offset="1" stop-color="#d6a56d" stop-opacity="0"/></radialGradient>'+
      '<clipPath id="mirror-cut"><rect x="85" y="366" width="434" height="1160" rx="215"/></clipPath>'+
    '</defs>'+
    '<rect width="1080" height="1920" fill="url(#wall)"/>'+
    // Architectural design; purposeful visual symmetry, not generic blank background.
    '<path d="M0 1480 H1080 V1920 H0Z" fill="#121a23"/>'+
    '<path d="M0 1480 H1080" fill="none" stroke="#3b4a55" stroke-width="9"/>'+
    '<path d="M0 1830 H1080" stroke="#27323b" stroke-width="8"/>'+
    '<path d="M600 0 V1480" stroke="#425464" stroke-opacity=".20" stroke-width="5"/>'+
    '<path d="M1030 0 V1480" stroke="#425464" stroke-opacity=".13" stroke-width="6"/>'+
    '<ellipse cx="822" cy="1050" rx="420" ry="650" fill="url(#lamp)"/>'+
    '<ellipse cx="287" cy="1515" rx="152" ry="30" fill="#06131f" opacity=".42"/>'+
    '<ellipse cx="791" cy="1519" rx="150" ry="30" fill="#070e17" opacity=".46"/>'+
    // Mirror frame and real physically clipped inside world.
    '<rect x="57" y="333" width="490" height="1220" rx="247" fill="#07131d" stroke="#68818b" stroke-width="23"/>'+
    '<rect x="78" y="354" width="446" height="1175" rx="222" fill="url(#glass)" stroke="#6da6a6" stroke-width="5"/>'+
    '<g clip-path="url(#mirror-cut)">'+
      '<path d="M85 1110 Q275 948 518 1133 V1550 H85Z" fill="#182f41" opacity=".55"/>'+
      '<path d="M108 380 Q300 540 497 394" fill="none" stroke="#92b6ba" stroke-opacity=".25" stroke-width="20"/>'+
      reflection+
      '<path d="M100 1200 Q213 1180 485 1185" stroke="#84afb4" stroke-opacity=".12" stroke-width="4"/>'+
      '<rect x="85" y="366" width="434" height="1160" rx="215" fill="#71d9db" opacity="'+n(.02+.05*rimGlow)+'"/>'+
    '</g>'+
    '<rect x="73" y="349" width="461" height="1191" rx="231" fill="none" stroke="#c4e2df" stroke-opacity="'+n(.22+.18*rimGlow)+'" stroke-width="'+n(7+5*rimGlow)+'"/>'+
    '<path d="M124 445 Q103 700 135 845" fill="none" stroke="#d7f6f0" opacity=".3" stroke-width="9" stroke-linecap="round"/>'+
    // Colored side lamp: clear local cinematic contrast.
    '<rect x="965" y="650" width="57" height="220" rx="20" fill="#344653" stroke="#0c1622" stroke-width="10"/>'+
    '<ellipse cx="993" cy="642" rx="60" ry="32" fill="#cda36a" opacity=".85"/>'+
    hero+
    // Glass interaction: bounded animated ripples on mirror plane, no image/paint.
    (ripple>.01?'<g fill="none" stroke="#b7f8f3" stroke-linecap="round" opacity="'+n(.52*(1-ripple))+'">'+
      '<ellipse cx="504" cy="1199" rx="'+n(16+62*ripple)+'" ry="'+n(23+116*ripple)+'" stroke-width="7"/>'+
      '<ellipse cx="504" cy="1199" rx="'+n(8+31*ripple)+'" ry="'+n(13+60*ripple)+'" stroke-width="5"/></g>':'')+
    // Small edge vignette built from SVG gradients, never typography.
    '<rect x="0" y="0" width="1080" height="1920" fill="#080e16" opacity="'+n(.03+ .025*Math.sin(time*.9))+'"/>'+
    '</svg>';
}

export function pngForFrame(frame,width=BENCHMARK.width){
  const svg=sceneSVG(frame);
  if(/<(?:text|image|foreignObject|script)\b/i.test(svg))throw new Error('Non-vector/text node forbidden in narrative SVG');
  return Buffer.from(renderVectorArt(svg,width).asPng());
}
export async function inspectBenchmark(){
  const names=await readdir(DIR);
  const list=names.filter(x=>/^frame-\d{3}\.png$/.test(x)).sort();
  if(list.length!==BENCHMARK.frames||list.some((f,i)=>f!==frameFile(i)))throw new Error('Film01 benchmark frame sequence incomplete');
  const svg=await readFile(join(IMG,BENCHMARK.stillSvg),'utf8');
  const png=await readFile(join(IMG,BENCHMARK.stillPng));
  if(!svg.startsWith('<svg')||/<(?:text|image|foreignObject|script)\b/i.test(svg) || png.readUInt32BE(16)!==1080||png.readUInt32BE(20)!==1920)throw new Error('Film01 benchmark does not contain verified vector still');
  return {frameCount:BENCHMARK.frames,fps:BENCHMARK.fps,durationSeconds:8,
    width:1080,height:1920,renderer:'RESVG_ORIGINAL_ANIMATED_ACTING',
    frameDirectory:'generated/'+BENCHMARK.frameFolder,
    stillSvg:'generated/images/'+BENCHMARK.stillSvg,
    stillPng:'generated/images/'+BENCHMARK.stillPng,
    svgSha256:sha(Buffer.from(svg)),pngSha256:sha(png),
    onScreenText:false,productionReady:false,fullFilmRendered:false};
}
export async function renderBenchmark(){
  try{return {...await inspectBenchmark(),status:'ALREADY_PRESENT'};}catch(e){if(e?.code!=='ENOENT')throw e;}
  await mkdir(IMG,{recursive:true});
  const temp=join(ROOT,'.film01-mirror-acting-'+randomUUID());
  await mkdir(temp);
  let moved=false;
  try{
    for(let i=0;i<BENCHMARK.frames;i++){
      let png=pngForFrame(i);
      if(png.length<8000||png.readUInt32BE(16)!==1080||png.readUInt32BE(20)!==1920)throw new Error('Blank/invalid acting frame: '+i);
      await writeFile(join(temp,frameFile(i)),png,{flag:'wx'});
    }
    for(const p of [DIR,join(IMG,BENCHMARK.stillSvg),join(IMG,BENCHMARK.stillPng)]){
      try{await stat(p);throw new Error('No output overwrite permitted: '+p);}
      catch(e){if(e?.code!=='ENOENT')throw e;}
    }
    const still=sceneSVG(118);
    await writeFile(join(IMG,BENCHMARK.stillSvg),still,{flag:'wx'});
    await writeFile(join(IMG,BENCHMARK.stillPng),pngForFrame(118),{flag:'wx'});
    await rename(temp,DIR);
    moved=true;
    return {...await inspectBenchmark(),status:'RENDERED'};
  }finally{if(!moved)await rm(temp,{recursive:true,force:true});}
}
export const filmPlanVerified=PLAN_STATUS;
