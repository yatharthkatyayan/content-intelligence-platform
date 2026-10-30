import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// The first 12 *existing* verified Episode 03 image assets. Never replace these
// with regenerated illustrations. The Node preflight copies them byte-for-byte
// from generated/derpy-meme-images/.../batch 1 into public/ep03-preview/.
const shots = [
  {id:'I001',label:'EUROPE\'S WORST GROUP CHAT',sub:'An illustrated history of the road to WWII',tone:'#E1C97E',kind:'intro',x:0,y:0,drift:1},
  {id:'I002',label:'ONE MEMBER BREAKS EVERY RULE',sub:'',tone:'#FA8179',kind:'push',x:-18,y:0,drift:1},
  {id:'I003',label:'BRITAIN & FRANCE REACT',sub:'',tone:'#E1C97E',kind:'reaction',x:0,y:0,drift:1},
  {id:'I004',label:'THE WARNING SIGNS',sub:'',tone:'#FA8179',kind:'warning',x:0,y:0,drift:1},
  {id:'I005',label:'DIPLOMACY UNDER PRESSURE',sub:'',tone:'#E1C97E',kind:'standoff',x:6,y:0,drift:-1},
  {id:'I006',label:'THE HUMAN COST WAS REAL',sub:'The comedy is about failed decisions—not suffering.',tone:'#FFF2D9',kind:'solemn',x:0,y:0,drift:0},
  {id:'I007',label:'TENSIONS ACROSS EUROPE',sub:'',tone:'#E1C97E',kind:'map',x:-8,y:0,drift:1},
  {id:'I008',label:'THE CRISIS SPREADS',sub:'',tone:'#FA8179',kind:'reaction',x:10,y:0,drift:-1},
  {id:'I009',label:'EUROPE ON THE EDGE',sub:'',tone:'#E1C97E',kind:'push',x:4,y:0,drift:1},
  {id:'I010',label:'THE DANGER WAS GROWING',sub:'',tone:'#FA8179',kind:'warning',x:0,y:0,drift:0},
  {id:'I011',label:'ASIA WAS ALREADY IN CONFLICT',sub:'Japan invaded Manchuria in 1931',tone:'#FFF2D9',kind:'solemn',x:8,y:0,drift:-1},
  {id:'I012',label:'FULL-SCALE WAR IN CHINA: 1937',sub:'Japan and China in a devastating conflict',tone:'#FA8179',kind:'standoff',x:0,y:0,drift:1},
] as const;

const CLIP_FRAMES = 75;
const fps=30;

const Shutter: React.FC<{shot: typeof shots[number], index:number}> = ({shot,index}) => {
 const frame=useCurrentFrame();
 const {fps}=useVideoConfig();
 const t=frame/(CLIP_FRAMES-1);
 const quiet=shot.kind==='solemn';
 const slow=shot.kind==='map'||quiet;
 const zoomFrom=shot.kind==='reaction'?1.065:shot.kind==='intro'?1.01:1.035;
 const zoomTo=shot.kind==='reaction'?1.015:slow?1.06:1.09;
 const scale=interpolate(t,[0,1],[zoomFrom,zoomTo]);
 const tx=interpolate(t,[0,1],[-shot.x,shot.x+shot.drift*18]);
 const ty=interpolate(t,[0,1],[shot.y-4,shot.y+5]);
 const fade=interpolate(frame,[0,5,CLIP_FRAMES-6,CLIP_FRAMES-1],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
 const titleIn=spring({frame:frame-5,fps,config:{damping:18,stiffness:155}});
 const textOpacity=interpolate(frame,[4,9,CLIP_FRAMES-12,CLIP_FRAMES-4],[0,1,1,0],{extrapolateLeft:'clamp',extrapolateRight:'clamp'});
 const badgePulse=1+0.065*Math.sin(frame*0.18);
 const n=String(index+1).padStart(3,'0');
 return <AbsoluteFill style={{overflow:'hidden',background:'#141922',opacity:fade}}>
    <Img src={staticFile(`ep03-preview/EP003-WW2-${shot.id}-STILL-v02.png`)}
      style={{width:'100%',height:'100%',objectFit:'cover',scale,translate:`${tx}px ${ty}px`}}/>
    {shot.kind==='warning'&&<AbsoluteFill style={{border:'13px solid rgba(243,90,77,0.38)',opacity:0.2+0.4*Math.max(0,Math.sin(frame*.22))}}/>}
    {shot.kind==='map'&&<div style={{position:'absolute',right:105,top:113,border:'3px solid #EDCB8A',borderRadius:90,padding:'14px 23px',fontSize:32,fontWeight:900,color:'#FCE7BA',background:'rgba(18,31,43,.76)',scale:badgePulse}}>EUROPE</div>}
    <div style={{position:'absolute',inset:'auto 0 0',height:quiet?260:240,background:'linear-gradient(0deg,rgba(9,13,19,.84),rgba(9,13,19,.54) 48%,transparent)',pointerEvents:'none'}}/>
    <div style={{position:'absolute',bottom:quiet?83:83,left:90,right:80,opacity:textOpacity,translate:`${Math.round((1-titleIn)*-36)}px 0`}}>
      <div style={{display:'inline-flex',alignItems:'center',gap:16,marginBottom:13}}>
        <span style={{width:12,height:12,borderRadius:99,background:shot.tone,boxShadow:`0 0 12px ${shot.tone}`}}/>
        <span style={{fontSize:21,letterSpacing:5,color:'#F4E9D5',fontWeight:900}}>EP. 03  ·  WW2 EXPLAINED</span>
      </div>
      <div style={{fontFamily:'Arial Black, Arial, sans-serif',fontSize:shot.label.length>31?55:68,fontWeight:1000,lineHeight:1.07,letterSpacing:-1.5,WebkitTextStroke:'1px rgba(16,22,28,.25)',color:shot.tone,textShadow:'0px 5px 12px rgba(0,0,0,.65)'}}>{shot.label}</div>
      {shot.sub&&<div style={{fontFamily:'Arial, sans-serif',fontSize:29,fontWeight:700,marginTop:12,color:'#FFFFFF',maxWidth:1480,textShadow:'0 3px 7px rgba(0,0,0,.7)'}}>{shot.sub}</div>}
    </div>
    <div style={{position:'absolute',right:80,top:56,display:'flex',gap:10,alignItems:'center',background:'rgba(20,26,38,.83)',padding:'12px 20px',borderRadius:8,color:'#F6EEDF',fontSize:21,fontWeight:800,letterSpacing:2}}>
      <span style={{width:8,height:8,borderRadius:99,background:'#FA8179'}}/> WW2 · {n}
    </div>
    <div style={{position:'absolute',bottom:0,left:0,width:`${(index+(frame+1)/CLIP_FRAMES)/shots.length*100}%`,height:7,background:shot.tone}} />
 </AbsoluteFill>;
};

export const Episode03Preview30:React.FC=()=>(
 <AbsoluteFill style={{background:'#131824'}}>
   {shots.map((shot,index)=><Sequence key={shot.id} name={shot.id} from={index*CLIP_FRAMES} durationInFrames={CLIP_FRAMES} premountFor={fps}>
      <Shutter shot={shot} index={index}/>
   </Sequence>)}
 </AbsoluteFill>
);
