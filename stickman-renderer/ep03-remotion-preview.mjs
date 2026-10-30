import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {copyFile, mkdir, readFile, stat, writeFile} from 'node:fs/promises';
import {join, resolve} from 'node:path';

const GENERATED_ROOT=resolve(process.env.CONTENT_PLATFORM_GENERATED_DIR||'/app/generated');
const SRC=join(GENERATED_ROOT,'derpy-meme-images','timeline changing events','episode 03 - europe group chat','batch 1');
const PUBLIC=resolve('public/ep03-preview');
const OUTPUT=join(GENERATED_ROOT,'videos','ep03-europe-group-chat-remotion-first30-v2.mp4');
const MANIFEST=join(GENERATED_ROOT,'videos','ep03-europe-group-chat-remotion-first30-v2.json');
let busy=false;

async function sha256(file){
 const buf=await readFile(file);
 return createHash('sha256').update(buf).digest('hex');
}
function execFile(binary,args,maxMs=18*60*1000){
 return new Promise((done,fail)=>{
  const child=spawn(binary,args,{cwd:'/app',stdio:['ignore','pipe','pipe'],env:{...process.env,REMOTION_BROWSER_EXECUTABLE:'/usr/bin/chromium'}});
  let log='';
  const capture=(d)=>{log=(log+d.toString()).slice(-16000);};
  child.stdout.on('data',capture);
  child.stderr.on('data',capture);
  const deadline=setTimeout(()=>child.kill('SIGKILL'),maxMs);
  child.on('error',(err)=>{clearTimeout(deadline);fail(err)});
  child.on('close',code=>{clearTimeout(deadline);if(code===0)done(log);else fail(new Error('Command exited '+code+': '+log.slice(-3000)))});
 });
}
export async function renderEpisode03Preview30(){
 if(busy)throw new Error('EP003 Remotion render is already running');
 busy=true;
 try{
  await mkdir(PUBLIC,{recursive:true});
  await mkdir(join(GENERATED_ROOT,'videos'),{recursive:true});
  const assets=[];
  for(let n=1;n<=12;n++){
   const id=String(n).padStart(3,'0');
   const file=`EP003-WW2-I${id}-STILL-v02.png`;
   const source=join(SRC,file),dest=join(PUBLIC,file);
   const s=await stat(source);
   if(s.size<50000)throw new Error('Unexpectedly small/missing original EP003 asset: '+file);
   const hash=await sha256(source);
   await copyFile(source,dest);
   if(hash!==await sha256(dest))throw new Error('Copied source hash changed: '+file);
   assets.push({id:'I'+id,source:'generated/derpy-meme-images/timeline changing events/episode 03 - europe group chat/batch 1/'+file,sha256:hash,sizeBytes:s.size});
  }
  try{
   const size=await stat(OUTPUT);
   if(size.size>100000){
    const old=JSON.parse(await readFile(MANIFEST,'utf8'));
    if(JSON.stringify(old.assets)!==JSON.stringify(assets))throw new Error('Immutable preview path already exists with different inputs; do not overwrite');
    return {status:'EXISTING_VERIFIED_SOURCE_MATCH',relativeOutputPath:'generated/videos/'+OUTPUT.split('/').at(-1),sizeBytes:size.size,assets:assets.length,sha256:await sha256(OUTPUT)};
   }
  }catch(e){if(e.code!=='ENOENT')throw e;}
  await execFile('./node_modules/.bin/remotion',['render','src/ep03-preview/index.ts','EuropeGroupChatPreview30',OUTPUT,'--codec=h264','--crf=19','--concurrency=2','--browser-executable=/usr/bin/chromium','--chrome-mode=chrome-for-testing','--muted','--log=verbose']);
  const data=await stat(OUTPUT);
  if(data.size<100000)throw new Error('Rendered MP4 unexpectedly small');
  const probe=await execFile('ffprobe',['-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',OUTPUT],20000);
  const duration=Number(probe.trim());
  if(!(duration>=29.9&&duration<=30.1))throw new Error('Rendered duration is not 30 seconds: '+probe);
  const result={status:'RENDERED_AND_FFPROBE_VALIDATED',createdUtc:new Date().toISOString(),renderer:'Remotion 4.0.448',composition:'EuropeGroupChatPreview30',fps:30,width:1920,height:1080,durationSeconds:duration,audio:'none',relativeOutputPath:'generated/videos/'+OUTPUT.split('/').at(-1),sizeBytes:data.size,sha256:await sha256(OUTPUT),assets};
  await writeFile(MANIFEST,JSON.stringify(result,null,2),'utf8');
  return result;
 } finally{busy=false;}
}
