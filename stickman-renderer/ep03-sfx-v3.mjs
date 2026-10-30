// Episode 03 v3: all cues are ORIGINAL deterministic synthesis, not sampled content.
// Built at render time, so every immutable MP4 has reproducible WAV provenance.
// 48kHz mono, PCM signed 16-bit, tuned for gentle YouTube narration-underlay use.
import {mkdir,writeFile,readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';

const RATE=48000;
const TWO_PI=Math.PI*2;
const CUES={
  'chat-pop':{sec:.18,type:'pop'},
  'double-pop':{sec:.30,type:'double'},
  'rule-swipe':{sec:.40,type:'swipe'},
  'reaction':{sec:.34,type:'boing'},
  'alert':{sec:.48,type:'alert'},
  'stamp':{sec:.29,type:'stamp'},
  'soft-note':{sec:.68,type:'soft'},
  'map-sweep':{sec:.49,type:'sweep'},
  'tension':{sec:.62,type:'tension'},
  'timeline-shift':{sec:.54,type:'shift'},
  'year-tick':{sec:.31,type:'year'},
};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const noise=(i)=>{let x=((i+1)*747796405+2891336453)>>>0;x=Math.imul(x^(x>>>16),2246822519)>>>0;return (((x^(x>>>13))>>>0)/4294967295)*2-1;};
function synth(type,t,d,i){
  const u=t/d, fade=Math.pow(Math.sin(Math.PI*clamp(u,0,1)),.72);
  const wave=(hz)=>Math.sin(TWO_PI*hz*t);
  switch(type){
    case 'pop': return (wave(710-420*u)*.66+wave(1280-500*u)*.25)*Math.pow(1-u,3)*.7;
    case 'double': {
      const p=t<.145?t:t-.145;
      const v=Math.pow(Math.max(0,1-p/.15),3);
      return (Math.sin(TWO_PI*(650-350*p/.15)*p)+.3*Math.sin(TWO_PI*1000*p))*v*.36;
    }
    case 'swipe': return noise(i)*Math.pow(1-u,1.9)*Math.pow(Math.sin(Math.PI*u),.8)*.18 +wave(210+920*u)*fade*.19;
    case 'boing': return (wave(510-260*u)+.3*wave(1030-420*u))*Math.pow(1-u,2.3)*.3;
    case 'alert': return (wave(520+160*Math.sin(u*Math.PI*2))+ .22*wave(1040))*Math.pow(Math.sin(Math.PI*u),.55)*.23;
    case 'stamp': return (wave(90-38*u)*.72+noise(i)*.17)*Math.exp(-10*u)*.55;
    case 'soft': return (wave(175)+wave(259)*.25)*Math.sin(Math.PI*u)*.115;
    case 'sweep': return noise(i)*fade*.11 + wave(280+740*u)*Math.pow(1-u,.8)*.16;
    case 'tension': return (wave(190+270*u)+.17*wave(400+360*u))*fade*.20;
    case 'shift': return (wave(380-200*u)+noise(i)*.25)*fade*.20;
    case 'year': return (wave(900-400*u)+wave(1300-550*u)*.3)*Math.exp(-5*u)*.28;
    default: return 0;
  }
}
function wav(name,spec){
 const frames=Math.ceil(spec.sec*RATE),data=Buffer.alloc(frames*2);
 for(let i=0;i<frames;i++){
  const t=i/RATE,v=clamp(synth(spec.type,t,spec.sec,i),-.95,.95);
  data.writeInt16LE(Math.round(v*32767),i*2);
 }
 const b=Buffer.alloc(data.length+44);
 b.write('RIFF',0);b.writeUInt32LE(b.length-8,4);b.write('WAVE',8);
 b.write('fmt ',12);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);
 b.writeUInt16LE(1,22);b.writeUInt32LE(RATE,24);
 b.writeUInt32LE(RATE*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);
 b.write('data',36);b.writeUInt32LE(data.length,40);data.copy(b,44);
 return b;
}
export async function prepareEp03Sfx(directory){
 await mkdir(directory,{recursive:true});
 const assets=[];
 for(const [name,spec] of Object.entries(CUES)){
  const filename='ep03-'+name+'.wav',path=join(directory,filename);
  const bytes=wav(name,spec);
  // Preserve byte-for-byte output and fail rather than silently reuse stale sounds.
  await writeFile(path,bytes,{flag:'w'});
  const actual=await readFile(path);
  const hash=createHash('sha256').update(actual).digest('hex');
  if(hash!==createHash('sha256').update(bytes).digest('hex'))throw new Error('SFX verification failed: '+name);
  assets.push({filename,durationSeconds:spec.sec,sizeBytes:actual.length,sha256:hash,origin:'deterministic-original-synthesis'});
 }
 return assets;
}
