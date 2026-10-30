// Fixed Episode 03 v3 workflow: immutable first 30 seconds, owner PNGs and generated original SFX only.
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {copyFile,mkdir,readFile,stat,writeFile} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {prepareEp03Sfx} from './ep03-sfx-v3.mjs';

const ROOT=resolve(process.env.CONTENT_PLATFORM_GENERATED_DIR||'/app/generated');
const SOURCE=join(ROOT,'derpy-meme-images','timeline changing events','episode 03 - europe group chat','batch 1');
const PUBLIC=resolve('/app/public/ep03-preview');
const OUTPUT=join(ROOT,'videos','ep03-europe-group-chat-remotion-first30-v3.mp4');
const MANIFEST=join(ROOT,'videos','ep03-europe-group-chat-remotion-first30-v3.json');
const EXPECTED=[
 'a2148e1bc95eb735453b29821b6cbe1e7e45ca1e9c8da898d87e4bbe55256b3e',
 'ad267736871c9fcb7187d5c277f82aa19f63931d92a2bd9381df964cc440a7b8',
 '36114e73eb2cf5f8ad0a89e3067e4772212f1296aa63efb823aae48f553ffd48',
 '35cc12a3ae6d67ca2bcd65402e857b90cfeacc7f5aadfe826bd031cace4e50ac',
 'b83411d5bc9bce31ea5efe9e406e90f8c792072e9364ff9f98bbb47957a5eb0f',
 '4c43cb4decb039a3e58dbed7848d2d8fe16c34efbb128e0ac4a0e6a8f701c3c9',
 '0ab7836550f45e74badcce662f9fc0914b43441040e441f97afb622bec1630dc',
 '28bc4155ec4e3b6db299842e882f3c2267d82627560bde156cb43aef3040e859',
 'ae16028773e394fb4e54f726bb042597a906d923d941f9f95a09712069d7092a',
 '7148a4ba421c61308bb94195bc952502cbe78bbf21758cffaaec5170cd71a80a',
 '5f64ebd1e2986e63e4d0d41d58ea7580d6ae6219af0c0f91ac2cfdc56662e7a5',
 'e9deadb463d10da9a36f6826bd0e599ab89ff8bdfebb9ca4a971a25c1fe1f4ca'
];
// Pin original-art content to the ACTUAL v2 QA manifest; never accept a renamed or regenerated replacement.
// Recheck these values against the independently verified v2 receipt when authoring changes.
let running=false;
async function hash(file){return createHash('sha256').update(await readFile(file)).digest('hex');}
function command(exe,args,timeoutMs=20*60*1000){
 return new Promise((resolvePromise,reject)=>{
  const cp=spawn(exe,args,{cwd:'/app',stdio:['ignore','pipe','pipe'],env:{...process.env,REMOTION_BROWSER_EXECUTABLE:'/usr/bin/chromium'}});
  let output='';
  for(const stream of [cp.stdout,cp.stderr])stream.on('data',d=>{output=(output+d.toString()).slice(-16000);});
  let ended=false;
  const timeout=setTimeout(()=>{if(!ended)cp.kill('SIGKILL');},timeoutMs);
  cp.on('error',err=>{ended=true;clearTimeout(timeout);reject(err)});
  cp.on('close',code=>{
   ended=true;clearTimeout(timeout);
   if(code===0)resolvePromise(output);
   else reject(new Error('Render subprocess failed ('+code+'): '+output.slice(-3200)));
  });
 });
}
async function mediaProbe(path){
 const out=await command('ffprobe',['-v','error','-show_entries','format=duration:stream=codec_type,codec_name,width,height,r_frame_rate','-of','json',path],30000);
 return JSON.parse(out);
}
export async function renderEpisode03Preview30V3(){
 if(running)throw new Error('Episode 03 v3 render already in progress');
 running=true;
 try{
  await mkdir(PUBLIC,{recursive:true});
  await mkdir(join(ROOT,'videos'),{recursive:true});
  const assets=[];
  for(let n=1;n<=12;n++){
   const id=String(n).padStart(3,'0');
   const name='EP003-WW2-I'+id+'-STILL-v02.png';
   const source=join(SOURCE,name),dest=join(PUBLIC,name);
   const bytes=await stat(source);
   if(bytes.size<50000)throw new Error('Missing or tiny original PNG '+name);
   const sha=await hash(source);
   if(sha!==EXPECTED[n-1])throw new Error('Original-art SHA lock failed for '+name+'. Stop; do not replace user art.');
   await copyFile(source,dest);
   if(await hash(dest)!==sha)throw new Error('Copy integrity failure '+name);
   assets.push({id:'I'+id,source:'generated/derpy-meme-images/timeline changing events/episode 03 - europe group chat/batch 1/'+name,
    sha256:sha,sizeBytes:bytes.size});
  }
  const sfx=await prepareEp03Sfx(join(PUBLIC,'sfx'));
  try{
   const st=await stat(OUTPUT);
   if(st.size>100000){
    const old=JSON.parse(await readFile(MANIFEST,'utf8'));
    if(JSON.stringify(old.assets)!==JSON.stringify(assets) || JSON.stringify(old.sfx)!==JSON.stringify(sfx)){
      throw new Error('Immutable v3 already exists with different inputs; refusing overwrite');
    }
    const current=await hash(OUTPUT);
    if(current!==old.sha256)throw new Error('Existing v3 MP4 hash differs from saved manifest');
    return {status:'EXISTING_VERIFIED',relativeOutputPath:'generated/videos/'+OUTPUT.split('/').at(-1),
      fullSha256:current,sizeBytes:st.size,sourceImages:assets.length,originalSfxFiles:sfx.length};
   }
  }catch(e){if(e.code!=='ENOENT')throw e;}
  await command('./node_modules/.bin/remotion',[
   'render','src/ep03-preview/index.ts','EuropeGroupChatPreview30V3',OUTPUT,
   '--codec=h264','--crf=19','--concurrency=2',
   '--browser-executable=/usr/bin/chromium','--chrome-mode=chrome-for-testing',
   '--audio-codec=aac','--log=error'],20*60*1000);
  const st=await stat(OUTPUT);
  if(st.size<100000)throw new Error('v3 output suspiciously small');
  const info=await mediaProbe(OUTPUT);
  const duration=Number(info.format?.duration);
  const streams=info.streams||[];
  const video=streams.find(s=>s.codec_type==='video');
  const audio=streams.find(s=>s.codec_type==='audio');
  if(!(duration>=29.95&&duration<=30.15))throw new Error('v3 wrong duration '+duration);
  if(!video||video.width!==1920||video.height!==1080||video.r_frame_rate!=='30/1')throw new Error('v3 wrong video format');
  if(!audio||audio.codec_name!=='aac')throw new Error('v3 missing required AAC SFX track');
  const result={status:'RENDERED_AND_FFPROBE_VALIDATED',createdUtc:new Date().toISOString(),
   renderer:'Remotion 4.0.448',composition:'EuropeGroupChatPreview30V3',
   durationSeconds:duration,fps:30,width:1920,height:1080,audioPresent:true,audioCodec:'aac',
   narrationIncluded:false,backgroundMusicIncluded:false,originalSfxFileCount:sfx.length,
   relativeOutputPath:'generated/videos/'+OUTPUT.split('/').at(-1),sizeBytes:st.size,
   sha256:await hash(OUTPUT),assets,sfx};
  await writeFile(MANIFEST,JSON.stringify(result,null,2),'utf8');
  return result;
 } finally{running=false;}
}
