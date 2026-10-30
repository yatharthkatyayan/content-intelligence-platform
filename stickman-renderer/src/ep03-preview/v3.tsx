import React from 'react';
import {AbsoluteFill,Audio,Img,Sequence,Easing,interpolate,spring,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';

// EP003 v3: 12 SHA-verified owner originals. No substituted/AI-redrawn artwork.
// Graphics explain the existing art; overlays deliberately stay in the upper corners,
// preserving characters/eyes and keeping the bottom lower third legible.
const shots=[
 {id:'I001',title:"EUROPE'S WORST GROUP CHAT",sub:'A fictional chat explaining a real crisis',mode:'chat',tone:'#f1d6a0',x:0,fx:[['chat-pop',7,.29],['double-pop',38,.24]]},
 {id:'I002',title:'BREAKING THE RULES',sub:'',mode:'rules',tone:'#ff9986',x:-12,fx:[['rule-swipe',11,.27],['stamp',40,.19]]},
 {id:'I003',title:'BRITAIN & FRANCE REACT',sub:'',mode:'reaction',tone:'#f1d6a0',x:6,fx:[['reaction',10,.27],['chat-pop',44,.16]]},
 {id:'I004',title:'WARNING SIGNS',sub:'',mode:'warning',tone:'#ff9f87',x:0,fx:[['alert',7,.25]]},
 {id:'I005',title:'DIPLOMACY UNDER PRESSURE',sub:'',mode:'diplomacy',tone:'#f1d6a0',x:0,fx:[['stamp',12,.22],['tension',43,.17]]},
 {id:'I006',title:'THE HUMAN COST WAS REAL',sub:'The suffering was not a joke.',mode:'respect',tone:'#f5e9d7',x:0,fx:[['soft-note',8,.18]]},
 {id:'I007',title:'TENSIONS ACROSS EUROPE',sub:'',mode:'map',tone:'#f1d6a0',x:-7,fx:[['map-sweep',13,.22]]},
 {id:'I008',title:'THE CRISIS SPREADS',sub:'',mode:'reaction',tone:'#ff9986',x:8,fx:[['reaction',12,.21],['tension',40,.16]]},
 {id:'I009',title:'EUROPE ON THE EDGE',sub:'',mode:'tension',tone:'#f1d6a0',x:-4,fx:[['rule-swipe',13,.18],['tension',37,.20]]},
 {id:'I010',title:'ESCALATING DANGER',sub:'',mode:'warning',tone:'#ff9986',x:0,fx:[['alert',10,.22],['timeline-shift',47,.16]]},
 {id:'I011',title:'WAR IN ASIA: 1931',sub:'Japan invaded Manchuria.',mode:'year1931',tone:'#f5e9d7',x:0,fx:[['timeline-shift',4,.23],['year-tick',22,.20]]},
 {id:'I012',title:'FULL-SCALE WAR: 1937',sub:'Japan and China in devastating conflict.',mode:'year1937',tone:'#ff9986',x:0,fx:[['year-tick',9,.21],['soft-note',47,.12]]},
] as const;
type Shot=(typeof shots)[number];
const CLIP=75;
const clamp=(v:number,min=0,max=1)=>Math.min(max,Math.max(min,v));
const enter=(f:number,delay=0)=>clamp((f-delay)/11);
const exit=(f:number)=>clamp((76-f)/11);
const smooth=(v:number)=>v*v*(3-2*v);

const Tag:React.FC<{heading:string,detail?:string,color:string,f:number,align?:'left'|'right'}>=({heading,detail,color,f,align='left'})=>{
 const alpha=smooth(enter(f,6))*smooth(exit(f));
 return <div style={{position:'absolute',top:136,[align==='left'?'left':'right']:92,
   maxWidth:570,opacity:alpha,translate:`${(1-alpha)*(align==='left'?-40:40)}px 0`,
   padding:'15px 23px 16px',background:'rgba(14,20,31,.85)',borderLeft:`7px solid ${color}`,
   borderRadius:9,boxShadow:'0 5px 24px rgba(0,0,0,.18)'}}>
   <div style={{color,fontWeight:900,letterSpacing:3,fontFamily:'Arial, sans-serif',fontSize:24}}>{heading}</div>
   {detail&&<div style={{color:'#fff5e5',fontFamily:'Arial, sans-serif',fontSize:21,fontWeight:650,marginTop:6}}>{detail}</div>}
 </div>;
};

const Ripple:React.FC<{f:number,color:string,centerX:number,centerY:number}>=({f,color,centerX,centerY})=>{
 const t=clamp((f-12)/40),opacity=(1-t)*.3;
 return <svg width={1920} height={1080} viewBox="0 0 1920 1080"
   style={{position:'absolute',inset:0,pointerEvents:'none',opacity}}>
   <circle cx={centerX} cy={centerY} r={45+t*220} fill="none" stroke={color} strokeWidth={7*(1-t)+1}/>
   <circle cx={centerX} cy={centerY} r={25+t*120} fill="none" stroke={color} strokeWidth={4}/>
 </svg>;
};

const Graphics:React.FC<{shot:Shot,f:number}>=({shot,f})=>{
 const fade=smooth(enter(f,6))*smooth(exit(f));
 const p=spring({frame:Math.max(0,f-8),fps:30,config:{damping:16,stiffness:130}});
 switch(shot.mode){
  case 'chat':
   return <>
     <Tag f={f} color={shot.tone} heading="GROUP CHAT · 1930s" detail="A modern metaphor, not real messages"/>
     <div style={{position:'absolute',right:125,top:168,background:'rgba(17,29,44,.88)',
       borderRadius:35,border:'2px solid #c9dbea',padding:'14px 24px',opacity:fade,
       color:'#e6f2fa',fontWeight:850,fontSize:22,letterSpacing:2}}>
       NEW ACTIVITY <span style={{color:'#ff8f7f',fontSize:24}}>{'.'.repeat(1+Math.floor(f/9)%3)}</span>
     </div>
     <Ripple f={f} color="#c8dff4" centerX={1650} centerY={290}/>
   </>;
  case 'rules':
   return <>
     <Tag f={f} color={shot.tone} heading="RULES? IGNORED." detail="Increasingly aggressive moves"/>
     <svg viewBox="0 0 190 110" width={190} height={110} style={{position:'absolute',right:126,top:175,opacity:fade}}>
       <rect x="14" y="13" width="155" height="85" rx="9" fill="#1b2331" fillOpacity=".87" stroke="#fcb9a4" strokeWidth="3"/>
       <path d="M42 38H137 M42 57H117 M42 77H133" stroke="#e4dddd" strokeWidth="6" strokeLinecap="round"/>
       <path d="M29 24L155 90" stroke="#ff7865" strokeWidth="9" strokeLinecap="round"
         strokeDasharray="150" strokeDashoffset={150*(1-smooth(enter(f,15)))}/>
     </svg>
   </>;
  case 'reaction':
   return <>
     <Tag f={f} color={shot.tone} heading="THE CHAT REACTS"/>
     <div style={{position:'absolute',right:135,top:140,opacity:fade,scale:.84+.16*p,
       fontSize:70,fontFamily:'Arial Black, sans-serif',fontWeight:950,color:shot.tone,
       textShadow:'0 3px 9px rgba(0,0,0,.8)',rotate:`${4*Math.sin(f/9)}deg`}}>?!</div>
     <Ripple f={f} color={shot.tone} centerX={1650} centerY={265}/>
   </>;
  case 'warning':
   return <>
     <Tag f={f} color={shot.tone} heading="RED FLAGS" detail="An escalating diplomatic crisis"/>
     <div style={{position:'absolute',inset:0,border:`${6+4*Math.max(0,Math.sin(f*.20))}px solid rgba(241,89,73,.32)`,
       opacity:.4+Math.max(0,Math.sin(f*.22))*.34,pointerEvents:'none'}}/>
     <svg width={115} height={115} viewBox="0 0 110 110" style={{position:'absolute',right:132,top:155,opacity:fade,scale:.93+.07*p}}>
       <path d="M55 9L106 98H4Z" fill="rgba(34,22,23,.88)" stroke="#ff907b" strokeWidth="6" strokeLinejoin="round"/>
       <path d="M55 36V65" stroke="#ffe1c8" strokeWidth="9" strokeLinecap="round"/>
       <circle cx="55" cy="80" r="5.5" fill="#ffe1c8"/>
     </svg>
   </>;
  case 'diplomacy':
   return <>
     <Tag f={f} color={shot.tone} heading="DIPLOMACY STRAINS"/>
     <div style={{position:'absolute',right:116,top:160,color:'#fff0d5',opacity:fade,
       fontSize:23,fontWeight:850,background:'rgba(21,26,35,.9)',borderRadius:12,
       padding:'13px 20px',letterSpacing:2}}>TENSIONS <span style={{color:'#ff9388'}}>↗</span></div>
   </>;
  case 'respect':
   return <>
     <div style={{position:'absolute',inset:0,background:'rgba(17,20,28,.16)',pointerEvents:'none'}}/>
     <Tag f={f} color={shot.tone} heading="THE HUMAN COST" detail="Millions of lives would be affected"/>
   </>;
  case 'map':
   return <>
     <Tag f={f} color={shot.tone} heading="EUROPE IN CRISIS"/>
     <div style={{position:'absolute',right:110,top:148,width:152,height:152,
       borderRadius:'50%',border:'4px solid rgba(243,217,163,.85)',background:'rgba(22,28,41,.75)',
       color:'#fff0ce',display:'flex',alignItems:'center',justifyContent:'center',opacity:fade,
       scale:.84+.16*p,fontSize:22,fontWeight:850,letterSpacing:2}}>EUROPE</div>
   </>;
  case 'tension':
   return <>
     <Tag f={f} color={shot.tone} heading="ESCALATION" detail="The stakes kept rising"/>
     <div style={{position:'absolute',right:118,top:175,display:'flex',gap:9,alignItems:'flex-end',opacity:fade}}>
       {[0,1,2,3].map(i=><div key={i} style={{width:25,height:30+i*17,
           background:i===3?'#f68f78':'#e8cb90',borderRadius:5,
           scale:clamp((f-10-i*7)/11)}}/>)}
     </div>
   </>;
  case 'year1931':
  case 'year1937': {
   const year=shot.mode==='year1931'?'1931':'1937';
   return <>
    <Tag f={f} color={shot.tone} heading="ASIA WAS ALREADY AT WAR" detail={shot.mode==='year1931'?'Invasion of Manchuria':'Full-scale war with China'}/>
    <div style={{position:'absolute',right:111,top:174,opacity:fade,scale:.80+.20*p,
       fontFamily:'Arial Black, Arial, sans-serif',fontSize:93,fontWeight:1000,letterSpacing:-3,
       color:shot.tone,textShadow:'0 5px 16px rgba(0,0,0,.75)'}}>{year}</div>
   </>;
  }
 }
};

const Scene:React.FC<{shot:Shot,index:number}>=({shot,index})=>{
 const frame=useCurrentFrame(),{fps}=useVideoConfig();
 const t=frame/(CLIP-1);
 const careful=shot.mode==='respect'||shot.mode==='year1931';
 const a=shot.mode==='reaction'?.055:careful?.014:.028;
 const b=shot.mode==='reaction'?.016:careful?.033:.075;
 const zoom=1+a+(b-a)*smooth(t);
 const bump=(shot.mode==='warning'||shot.mode==='reaction')?Math.sin(frame*.7)*Math.exp(-Math.pow((frame-17)/11,2))*3:0;
 const pan=interpolate(t,[0,1],[-shot.x,shot.x+6]);
 const titleShow=smooth(enter(frame,5))*smooth(clamp((65-frame)/13));
 const titleSpring=spring({frame:Math.max(0,frame-6),fps,config:{damping:18,stiffness:135}});
 return <AbsoluteFill style={{overflow:'hidden',background:'#19202c'}}>
  <Img src={staticFile(`ep03-preview/EP003-WW2-${shot.id}-STILL-v02.png`)}
    style={{position:'absolute',inset:0,width:'100%',height:'100%',objectFit:'cover',
      scale:zoom,translate:`${pan+bump}px ${bump*.4}px`}}/>
  <Graphics shot={shot} f={frame}/>
  <div style={{position:'absolute',bottom:0,height:235,left:0,right:0,background:'linear-gradient(0deg,rgba(7,12,20,.85),rgba(7,12,20,.54) 55%,transparent)',pointerEvents:'none'}}/>
  <div style={{position:'absolute',left:92,right:150,bottom:61,opacity:titleShow,
      translate:`${(1-titleSpring)*-30}px 0`,fontFamily:'Arial Black, Arial, sans-serif',
      fontWeight:950,color:shot.tone,fontSize:shot.title.length>30?55:64,
      letterSpacing:-1.4,lineHeight:1.07,textShadow:'0 4px 11px rgba(0,0,0,.7)'}}>
      <div style={{display:'flex',alignItems:'center',gap:12,marginBottom:13,color:'#fff0da',fontFamily:'Arial,sans-serif',
        fontSize:18,fontWeight:900,letterSpacing:4}}>
        <span style={{background:shot.tone,width:9,height:9,borderRadius:'50%'}}/> EPISODE 03 · AN ILLUSTRATED EXPLAINER
      </div>
      {shot.title}
      {shot.sub&&<div style={{fontFamily:'Arial,sans-serif',fontSize:25,color:'#fff3e3',fontWeight:650,marginTop:10,letterSpacing:.25}}>{shot.sub}</div>}
  </div>
  <div style={{position:'absolute',top:42,right:78,color:'#f2e6cb',fontWeight:850,fontSize:16,
       letterSpacing:2.3,padding:'10px 16px',borderRadius:7,background:'rgba(12,18,29,.77)'}}>
     WW2 · {String(index+1).padStart(3,'0')}
  </div>
  <div style={{position:'absolute',bottom:0,left:0,height:6,width:`${((index+(frame+1)/CLIP)/shots.length)*100}%`,
       background:shot.tone}}/>
  {shot.fx.map(([name,at,volume],i)=><Sequence key={i} name={`SFX ${name}`}
      from={at} durationInFrames={Math.min(CLIP-at,30)} premountFor={fps}>
     <Audio src={staticFile(`ep03-preview/sfx/ep03-${name}.wav`)} volume={volume}/>
   </Sequence>)}
 </AbsoluteFill>;
};

export const Episode03Preview30V3:React.FC=()=>(
 <AbsoluteFill style={{background:'#19202c'}}>
 {shots.map((shot,index)=><Sequence key={shot.id} name={shot.id} from={index*CLIP}
   durationInFrames={CLIP} premountFor={30}><Scene shot={shot} index={index}/></Sequence>)}
 </AbsoluteFill>
);
