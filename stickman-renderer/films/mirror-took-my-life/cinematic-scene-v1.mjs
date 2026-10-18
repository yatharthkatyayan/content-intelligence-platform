/**
 * Film01 cinematic scene engine V1. EVERY absolute frame is generated from
 * original vector actors/props and shot-specific timed performance.
 *
 * Reuse subject geometry and authoritative film-plan shot durations. This is
 * not raster-pan animation: head, eyes, brows, mouth, shoulder/elbow/hand,
 * anticipation, cup physics, lighting and framing recompute per frame.
 *
 * Compact per-shot native SVG->resvg rendering is owned by shot-chunks-v1.mjs.
 * A compositional film-engine prototype until full AV and QA is complete.
 */
import film from './film-plan-v1.json' with {type:'json'};
import {validateOriginalFilmPlan} from '../film-plan-validator.mjs';
validateOriginalFilmPlan(film);
export const CINEMA=Object.freeze({fps:24,width:1080,height:1920,frames:2880,shots:18});
const N=x=>Number(x.toFixed(2));
const clamp=x=>Math.max(0,Math.min(1,x));
const S=x=>{x=clamp(x);return x*x*(3-2*x)};
const E=(t,a,b)=>S((t-a)/(b-a));
const L=(a,b,f)=>a+(b-a)*f;
const P=(t,at,radius)=>clamp(1-Math.abs(t-at)/radius);
const colors={ink:'#111924',line:'#070e17',head:'#f8f5ef',cyan:'#43bfc5',amber:'#d6a56e',fear:'#bc4f65'};
const svgOpen='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">';
const svgClose='</svg>';
const st=(v)=>String(N(v));

function armSVG({dir,rootY,side,reach,point,claw,knock,gesture,color}){
  // "toward" is always on mirror side; all other arms rest outward, never
  // cross through the torso. Pose interpolated at shoulder, elbow and wrist.
  const toward=side==='toward';
  const d=toward?dir:-dir;
  const active=toward?clamp(Math.max(reach,point,knock,gesture)):0;
  const shoulder=[d*57,rootY+19];
  const elbow=[L(d*105,d*130,active),L(-286,-371,active)];
  const wrist=[L(d*133,d*249,active),L(-224,-357+35*gesture,active)];
  const q=(d*102);
  const path='M'+st(shoulder[0])+' '+st(shoulder[1])+
    ' Q'+st(q)+' '+st(elbow[1]+25*(1-active))+' '+st(elbow[0])+' '+st(elbow[1])+
    ' Q'+st(elbow[0]+d*17)+' '+st(elbow[1])+' '+st(wrist[0])+' '+st(wrist[1]);
  const hand='<ellipse cx="'+st(wrist[0])+'" cy="'+st(wrist[1])+'" rx="'+st(23+8*active)+'" ry="'+st(30+10*active)+'" fill="'+color+'" stroke="'+colors.line+'" stroke-width="7"/>';
  const tips=active>.35?
    [0,1,2,3].map((i)=>{
      const spread=(i-1.5)*16;
      const tx=wrist[0]+d*(32+(point?16:0));
      const fy=wrist[1]+spread;
      const fclaw=claw*13;
      return '<path d="M'+st(wrist[0]+d*19)+' '+st(wrist[1]+spread*.7)+
        ' Q'+st(tx+d*fclaw)+' '+st(fy-5)+
        ' '+st(tx+d*(7+fclaw))+' '+st(fy+(claw?10:0))+'" stroke="'+colors.line+'" stroke-width="10" stroke-linecap="round" fill="none"/>'+
        '<path d="M'+st(wrist[0]+d*21)+' '+st(wrist[1]+spread*.7)+
        ' L'+st(tx+d*(6+fclaw))+' '+st(fy+(claw?10:0))+'" stroke="'+color+'" stroke-width="6" stroke-linecap="round"/>';
    }).join(''):'';
  return '<g data-part="'+(toward?'mirror-facing-arm':'outer-arm')+'">'+
    '<path d="'+path+'" fill="none" stroke="'+colors.line+'" stroke-width="43" stroke-linecap="round" stroke-linejoin="round"/>'+
    '<path d="'+path+'" fill="none" stroke="'+color+'" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>'+
    hand+tips+'</g>';
}
function actor({who,frame,t,x,y,scale=1,reach=0,point=0,knock=0,gesture=0,
  fear=0,predator=0,smile=0,look=0,blink=0,step=0,lean=0,claw=0,opacity=1}){
  const reflection=who==='reflection',dir=reflection?1:-1;
  const breath=1.4*Math.sin(t*2.35+(reflection?.7:0));
  const rootY=-361+breath;
  const ink=reflection?'#142532':colors.ink;
  const stride=clamp(step);
  // Explicit foot-contact while standing: feet stay at fixed positions; when
  // walking they step with staggered toe lift, rather than translate PNG body.
  function leg(side){
    const q=side,offset=stride*Math.sin(t*9+side*2.1);
    const kneeX=q*56+offset*25,footX=q*67+offset*45;
    const kneeY=-96-Math.max(0,offset)*18,fy=-22-Math.max(0,offset)*25;
    const shape='M'+st(q*38)+' -162 Q'+st(kneeX)+' '+st(kneeY-12)+' '+st(kneeX)+' '+st(kneeY)+
      ' L'+st(footX)+' '+st(fy);
    return '<g data-part="'+(q<0?'left-leg':'right-leg')+'">'+
      '<path d="'+shape+'" fill="none" stroke="'+colors.line+'" stroke-width="44" stroke-linecap="round"/>'+
      '<path d="'+shape+'" fill="none" stroke="'+ink+'" stroke-width="30" stroke-linecap="round"/>'+
      '<ellipse cx="'+st(footX+q*16)+'" cy="'+st(fy)+'" rx="46" ry="23" fill="'+ink+'" stroke="'+colors.line+'" stroke-width="8"/></g>';
  }
  const eyeY=-522;const pupils=clamp(look)*10;
  const eyeHt=(1-.95*clamp(blink))*(1-.48*predator);
  const brow=predator?
    '<path d="M-81 -574 L-17 -545 M18 -545 L81 -574" stroke="'+colors.line+'" stroke-width="11" fill="none" stroke-linecap="round"/>':
    '<path d="M-82 '+st(-574-9*fear)+' Q-44 '+st(-598-17*fear)+' -17 '+st(-571+8*fear)+
    ' M17 '+st(-571+8*fear)+' Q48 '+st(-598-17*fear)+' 82 '+st(-574-9*fear)+'" stroke="'+colors.line+'" stroke-width="10" fill="none" stroke-linecap="round"/>';
  const mouth=predator>.6?
    '<path d="M-42 -470 Q2 -421 43 -470 Q3 -448 -42 -470Z" fill="'+colors.line+'"/>'+
    '<path d="M-22 -463 Q2 '+st(-462+20*fear)+' 24 -463" fill="none" stroke="'+colors.line+'" stroke-width="'+st(8+fear*3)+'" stroke-linecap="round"/>';
  const actorHead='<g data-part="head">'+
    '<path d="M-104 -519 C-101 -581 -55 -620 2 -621 C58 -621 103 -581 104 -518 C104 -455 62 -417 0 -418 C-62 -418 -104 -454 -104 -519Z" fill="'+colors.head+'" stroke="'+colors.line+'" stroke-width="13"/>'+
    brow+
    '<ellipse cx="'+st(-47+look*12)+'" cy="'+st(eyeY)+'" rx="'+st(12-2*predator)+'" ry="'+st(Math.max(1,26*eyeHt))+'" fill="'+colors.line+'"/>'+
    '<ellipse cx="'+st(45+look*12)+'" cy="'+st(eyeY)+'" rx="'+st(12-2*predator)+'" ry="'+st(Math.max(1,26*eyeHt))+'" fill="'+colors.line+'"/>'+
    (blink<.7?'<ellipse cx="'+st(-43+look*12)+'" cy="-531" rx="3" ry="7" fill="#fff" opacity=".8"/><ellipse cx="'+st(49+look*12)+'" cy="-531" rx="3" ry="7" fill="#fff" opacity=".8"/>':'')+
    (fear>.6?'<ellipse cx="0" cy="-458" rx="'+st(8+fear*6)+'" ry="'+st(7+fear*8)+'" fill="'+colors.line+'"/>':mouth)+
    (smile>.4&&fear<.4&&predator<.4?'<path d="M-26 -466 Q0 -438 31 -466" fill="none" stroke="'+colors.line+'" stroke-width="6"/>':'')+
    '</g>';
  const chest='<g data-part="torso"><path d="M-61 '+st(rootY)+' Q0 '+st(rootY-16)+' 61 '+st(rootY)+' L58 -156 Q0 -130 -58 -157 Z" stroke="'+colors.line+'" stroke-width="10" fill="'+ink+'"/>'+
    '<path d="M-24 -417 L22 -417 25 -370 -22 -369Z" fill="'+ink+'" stroke="'+colors.line+'" stroke-width="8"/>'+
    '<path d="M-20 -338 Q-6 -292 -18 -243" stroke="#344753" opacity=".6" stroke-width="8" fill="none" stroke-linecap="round"/></g>';
  const worldX=x+lean*24*dir,worldY=y+breath;
  return '<g data-character="'+who+'" transform="translate('+st(worldX)+' '+st(worldY)+') scale('+st(scale)+')" opacity="'+st(opacity)+'">'+
    leg(-1)+leg(1)+armSVG({dir,rootY,side:'outer',reach:0,point:0,claw:0,knock:0,gesture:0,color:ink})+
    chest+armSVG({dir,rootY,side:'toward',reach,point,knock,gesture,color:ink})+
    actorHead+'</g>';
}
function cupSVG(x,y,angle,mirror=false){
  return '<g data-prop="cup" transform="translate('+st(x)+' '+st(y)+') rotate('+st(angle)+')" opacity="'+(mirror?.68:1)+'">'+
    '<path d="M-29 -42 H29 L23 24 Q0 36 -23 24Z" fill="'+(mirror?'#a7dad9':'#ece3d4')+'" stroke="#111923" stroke-width="7"/>'+
    '<path d="M28 -30 C65 -31 65 6 26 7" stroke="#d8d6c9" stroke-width="10" fill="none"/>'+
    '<ellipse cx="0" cy="-42" rx="30" ry="9" fill="#66838c" stroke="#111923" stroke-width="5"/></g>';
}
function room({t,mirrorPulse=0,danger=0}){
  const f=st(.11+.09*mirrorPulse+.04*Math.sin(t*1.6));
  return '<defs>'+
    '<linearGradient id="wall" x1="0" x2="1" y1="0" y2="1"><stop stop-color="#253446"/><stop offset=".52" stop-color="#0f1b2a"/><stop offset="1" stop-color="#0b121b"/></linearGradient>'+
    '<linearGradient id="glass" x1="0" x2="1"><stop stop-color="#325a67"/><stop offset=".55" stop-color="#153245"/><stop offset="1" stop-color="#102b39"/></linearGradient>'+
    '<radialGradient id="lamp"><stop stop-color="#d6a56e" stop-opacity=".38"/><stop offset="1" stop-color="#d6a56e" stop-opacity="0"/></radialGradient>'+
    '<clipPath id="mirror-clip"><rect x="86" y="359" width="434" height="1167" rx="215"/></clipPath>'+
    '</defs>'+
    '<rect width="1080" height="1920" fill="url(#wall)"/>'+
    '<rect x="0" y="1484" width="1080" height="436" fill="#141c27"/>'+
    '<path d="M0 1484 H1080" stroke="#45525c" stroke-width="10"/>'+
    '<path d="M0 1840 H1080" stroke="#35404c" stroke-width="7"/>'+
    '<ellipse cx="834" cy="1120" rx="460" ry="620" fill="url(#lamp)" opacity="'+st(.65-.35*danger)+'"/>'+
    '<path d="M566 0 V1483 M1045 0 V1483" stroke="#8292a0" opacity=".1" stroke-width="6"/>'+
    '<rect x="53" y="324" width="500" height="1234" rx="246" fill="#0c1420" stroke="#839b9e" stroke-width="18"/>'+
    '<rect x="78" y="348" width="450" height="1182" rx="222" fill="url(#glass)" stroke="#70aeb2" stroke-width="6"/>'+
    '<ellipse cx="283" cy="1522" rx="151" ry="25" fill="#000a13" opacity=".45"/>'+
    '<ellipse cx="788" cy="1527" rx="151" ry="27" fill="#000a13" opacity=".52"/>'+
    '<rect x="974" y="647" width="43" height="217" rx="18" fill="#3c5161" stroke="#0a121d" stroke-width="9"/>'+
    '<ellipse cx="996" cy="640" rx="55" ry="26" fill="#c9a16d"/>'+
    '<rect x="616" y="1241" width="402" height="20" rx="10" fill="#34424e" stroke="#0b1219" stroke-width="7"/>'+
    '<path d="M663 1259 V1483 M973 1259 V1483" stroke="#28323e" stroke-width="23"/>'+
    '<rect x="882" y="1222" width="120" height="4" fill="#efcf9d" opacity="'+f+'"/>';
}
const mirrorShadow=(progress)=>'<path d="M520 1506 Q'+st(408-80*progress)+' '+st(1290-175*progress)+' '+st(160-40*progress)+
  ' '+st(1489-210*progress)+' L128 1537Z" fill="#050d17" opacity="'+st(.25+.5*progress)+'"/>';
function mirrorGroup(content,light){
  return '<g clip-path="url(#mirror-clip)"><path d="M83 1330 Q330 1152 525 1320 V1550 H80Z" fill="#1c3b4b" opacity=".55"/>'+
    content+
    '<rect x="87" y="350" width="438" height="1180" rx="219" fill="'+colors.cyan+'" opacity="'+st(light*.22)+'"/></g>'+
    '<path d="M73 350 Q298 288 535 365 V1300 Q526 1512 299 1541 Q79 1525 73 1296Z" fill="none" stroke="#c8eeea" stroke-opacity="'+st(.24+.55*light)+'" stroke-width="'+st(6+6*light)+'"/>'+
    '<path d="M127 440 Q108 687 143 861" fill="none" stroke="#d2ffff" opacity=".22" stroke-width="8"/>';
}
function doorSVG({opening=0,lock=0}={}){
  return '<g data-prop="door" transform="translate(701 415)">'+
    '<rect width="316" height="1070" rx="10" fill="#1d2c3b" stroke="#0a111b" stroke-width="17"/>'+
    '<path d="M35 33 H274 V1012 H35Z" fill="#263649" stroke="#3c5564" stroke-width="8"/>'+
    '<path d="M75 81 H238 V368 H75Z" fill="#293b4c" stroke="#465d67" stroke-width="5"/>'+
    '<ellipse cx="251" cy="615" rx="20" ry="20" fill="#d8ae75" stroke="#1b2531" stroke-width="7"/>'+
    '<path d="M238 639 V696" stroke="#d8ae75" stroke-width="11"/>'+
    '<path d="M220 698 H280" stroke="'+(lock>.5?colors.amber:'#536b75')+'" stroke-width="17" stroke-linecap="round"/>'+
    '</g>';
}
function performance(shot,local){
  const v=shot.visualEvent;
  const lead=E(local,.16,.69);
  const tail=E(local,.48,.9);
  const idle=Math.sin(local*5)*.02;
  const p={mirror:{fear:.22,reach:0,predator:0,look:0,blink:0,point:0,knock:0,gesture:0,claw:0,smile:0,step:0},
    hero:{fear:.27,reach:0,predator:0,look:0,blink:0,point:0,knock:0,gesture:0,claw:0,smile:0,step:0},
    pulse:0,shadow:0,door:0,cupR:0,cupM:0,swap:0,flash:0,exiting:0};
  if(v==='mirror-blink-early'){p.mirror.blink=P(local,.38,.22);p.hero.blink=P(local,.74,.2);p.hero.fear=.3+.3*tail;}
  if(v==='reflection-three-beats-ahead'){p.mirror.blink=P(local,.2,.14);p.hero.blink=P(local,.65,.16);p.hero.fear=.35+.35*lead;p.mirror.predator=.12;}
  if(v==='mirror-hand-precedes'){p.mirror.reach=E(local,.06,.47);p.hero.reach=E(local,.62,.96);p.hero.fear=.45;p.mirror.look=.5;}
  if(v==='cup-future'){p.mirror.look=.7;p.hero.look=-.4;p.cupM=E(local,.2,.8);p.hero.fear=.4+.3*tail;}
  if(v==='cup-save-contact'){p.cupR=E(local,.14,.7);p.hero.reach=E(local,.2,.73);p.hero.step=lead*.5;p.hero.fear=.95;p.mirror.predator=.18;}
  if(v==='double-smiles-first'){p.hero.fear=.1+.3*idle;p.hero.smile=E(local,.59,.85)*.62;p.mirror.smile=E(local,.17,.44)*.6;p.mirror.predator=.27;}
  if(v==='double-points-door'){p.mirror.point=E(local,.07,.4);p.mirror.fear=1;p.hero.fear=.75;p.hero.look=lead;}
  if(v==='shadow-only-in-reflection'){p.shadow=lead;p.mirror.fear=1;p.hero.fear=.93;p.hero.look=.85;}
  if(v==='mirror-lock-moves'){p.door=E(local,.3,.58);p.hero.fear=.7;p.hero.reach=E(local,.08,.45);}
  if(v==='beckon-glass'){p.mirror.gesture=.9*E(local,.15,.43);p.mirror.fear=1;p.hero.fear=.7+.25*tail;p.hero.step=E(local,.55,.95)*.4;}
  if(v==='dark-approach-inside'){p.shadow=lead;p.mirror.knock=E(local,.14,.46);p.mirror.fear=1;p.pulse=P(local,.66,.22);}
  if(v==='foreshadow-grab'){p.mirror.reach=.84;p.mirror.claw=P(local,.47,.16);p.mirror.predator=P(local,.5,.23);p.hero.fear=.72;}
  if(v==='reach-with-grounded-feet'){p.hero.reach=E(local,.15,.95);p.hero.step=.2*E(local,.1,.5);p.hero.fear=.62;p.mirror.gesture=.72;p.mirror.predator=.27;}
  if(v==='mirror-liquid-grab'){p.hero.reach=1;p.mirror.reach=1;p.mirror.claw=E(local,.4,.86);p.mirror.predator=1;p.pulse=E(local,.25,.8);p.flash=P(local,.87,.13);}
  if(v==='body-swap'){p.hero.reach=1;p.mirror.reach=1;p.mirror.predator=1;p.hero.fear=1;p.swap=E(local,.18,.72);p.flash=P(local,.55,.16);}
  if(v==='imposter-straightens'){p.mirror.predator=.65;p.hero.fear=1;p.swap=1;p.mirror.gesture=E(local,.18,.46);}
  if(v==='hero-knocks-behind'){p.mirror.predator=.84;p.hero.knock=E(local,.25,.55);p.hero.fear=1;p.swap=1;}
  if(v==='empty-room-glass'){p.swap=1;p.exiting=E(local,.18,.79);p.hero.knock=.7*(1-p.exiting);p.hero.fear=1;p.mirror.predator=1;}
  return p;
}
export function shotForFrame(frame){
  if(!Number.isInteger(frame)||frame<0||frame>=CINEMA.frames)throw new Error('Film01 absolute frame out of bounds');
  const shot=film.shots.find(s=>frame>=s.startFrame&&frame<s.endFrame);
  if(!shot)throw new Error('Film01 missing source shot');
  return {shot,shotIndex:film.shots.indexOf(shot),fraction:(frame-shot.startFrame)/(shot.endFrame-shot.startFrame-1),frame};
}
export function sceneSVG(frame){
  const {shot,shotIndex,fraction}=shotForFrame(frame);
  const t=frame/CINEMA.fps,p=performance(shot,fraction),v=shot.visualEvent;
  // Shots are geographically coherent but deliberately change viewer attention.
  const cameras={
    'extreme-close':[1.5,320,1050],
    'close':[1.23,480,1150],
    'medium':[1.05,540,1180],
    'wide':[.84,540,1070],
    'dynamic-wide':[.92,540,1150],
    'insert':[1.36,695,1230],
    'detail':[1.47,360,1130],
  };
  let [zoom,fx,fy]=cameras[shot.camera];
  // Stage expansion at impact and gradual pullback at the final beat.
  if(v==='body-swap'){zoom+=p.flash*.07;}
  if(v==='empty-room-glass'){zoom=L(1.03,.78,p.exiting);fx=520;}
  const anchorX=540-(fx-540)*zoom,anchorY=960-(fy-960)*zoom;
  const movingX=v==='body-swap'?p.swap*443:0;
  let mx=294+movingX,rx=785-movingX;
  if(v==='imposter-straightens'||v==='hero-knocks-behind'||v==='empty-room-glass'){mx=790+p.exiting*320;rx=292;}
  const reflection=actor({who:'reflection',frame,t,x:mx,y:1520,scale:.83,reach:p.mirror.reach,point:p.mirror.point,knock:p.mirror.knock,gesture:p.mirror.gesture,
    fear:p.mirror.fear,predator:p.mirror.predator,blink:p.mirror.blink,look:p.mirror.look,smile:p.mirror.smile,
    step:p.exiting,claw:p.mirror.claw});
  const hero=actor({who:'real',frame,t,x:rx,y:1530,scale:.88,reach:p.hero.reach,point:p.hero.point,knock:p.hero.knock,gesture:p.hero.gesture,
    fear:p.hero.fear,predator:p.hero.predator,blink:p.hero.blink,look:p.hero.look,smile:p.hero.smile,
    step:p.hero.step,opacity:v==='empty-room-glass'?.9:1});
  let mirrored=reflection,outer=hero;
  if(p.swap>.01){
    // During/after swap: original protagonist becomes trapped behind glass.
    // Draw HERO inside mirror using the same reference anatomy, but with
    // x projected into the glass clip (never moving an external PNG).
    mirrored=actor({who:'real',frame,t,x:294+(1-p.swap)*260,y:1517,scale:.83,
      fear:1,knock:p.swap,reach:1-p.swap,blink:0,claw:0});
    outer=actor({who:'reflection',frame,t,x:785-p.swap*12+p.exiting*340,y:1526,scale:.89,
      predator:1,step:p.exiting,smile:0,look:-.1,reach:0,gesture:0});
  }
  const withinDoor=v==='mirror-lock-moves'||v==='shadow-only-in-reflection';
  const mirrorCupY=1208+p.cupM*220,realCupY=1204+p.cupR*80;
  const mirrorStuff=(p.shadow>0?mirrorShadow(p.shadow):'')+mirrored+
    (['cup-future','cup-save-contact'].includes(v)?cupSVG(427,mirrorCupY,80*p.cupM,true):'');
  const background=room({t,mirrorPulse:p.pulse,danger:p.mirror.predator});
  const props=withinDoor?doorSVG({lock:p.door}):
    (['cup-future','cup-save-contact'].includes(v)?cupSVG(921,realCupY,110*p.cupR,false):'');
  const ring=p.pulse>.02?'<g data-effect="glass-contact" fill="none" stroke="#a2ffff" opacity="'+st((1-p.pulse)*.65)+'">'+
    '<ellipse cx="518" cy="1227" rx="'+st(12+110*p.pulse)+'" ry="'+st(12+142*p.pulse)+'" stroke-width="9"/>'+
    '<ellipse cx="518" cy="1227" rx="'+st(5+55*p.pulse)+'" ry="'+st(9+71*p.pulse)+'" stroke-width="5"/></g>':'';
  const flash=p.flash>.02?'<rect x="0" y="0" width="1080" height="1920" fill="#b9f7eb" opacity="'+st(p.flash*.42)+'"/>':'';
  return svgOpen+'<g data-shot="'+shot.shotId+'" transform="translate('+st(anchorX)+' '+st(anchorY)+') scale('+st(zoom)+') translate('+st(540-fx)+' '+st(960-fy)+')">'+
    background+mirrorGroup(mirrorStuff,p.pulse)+props+outer+ring+'</g>'+flash+svgClose;
}
export function assertStorySvg(svg){
  if(!svg.startsWith(svgOpen)||!svg.endsWith(svgClose))throw new Error('Bad original SVG geometry');
  if(/<(?:text|image|script|foreignObject|use|iframe)\b/i.test(svg))throw new Error('Film01: in-frame words, raster actor, references and scripts forbidden');
  if(!svg.includes('data-character="real"')||!svg.includes('data-character="reflection"'))throw new Error('Missing original actor identity in scene');
  return true;
}
export const FILM_PLAN=film;
