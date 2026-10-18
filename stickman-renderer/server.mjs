import {createServer} from 'node:http';
import {renderRun,inspectExisting,previewRun} from './render-lib.mjs';
import {loadLibrary} from './library/registry.mjs';
import {renderPoseSet,inspectAllPoses,previewPose} from './render-hero-art.mjs';
import {renderFrameSet,inspectFrames,frameSVG} from './svg-motion-v1.mjs';
import {renderVectorArt} from './art-fonts.mjs';

// Validate all approved asset metadata before serving any render request.
// Draft, unsegmented actors remain explicitly NOT ready for animation.
const assetLibrary=await loadLibrary();

const PORT=Number(process.env.STICKMAN_PORT||8095);
const MAX_BODY=1024;

function send(res,status,value){
  const bytes=Buffer.from(JSON.stringify(value));
  res.writeHead(status,{'content-type':'application/json; charset=utf-8',
    'content-length':bytes.length,'cache-control':'no-store'});
  res.end(bytes);
}

const server=createServer(async(req,res)=>{
  try{
    if(req.method==='GET'&&req.url==='/health'){
      return send(res,200,{status:'HEALTHY',service:'stickman-svg-renderer',gpu:false,assetLibraryId:assetLibrary.libraryId,libraryVersion:assetLibrary.libraryVersion,approvedRigCount:assetLibrary.assets.filter(a=>a.kind==='character'&&a.status==='approved'&&a.poseRigComplete===true).length});
    }
    // Fixed, motion-only four-second full-resolution VECTOR raster sequence.
    if(req.method==='POST'&&req.url==='/api/v1/stickman/svg-motion-v1/render-frames'){
      let body='';
      for await(const chunk of req){
        body+=chunk.toString('utf8');
        if(body.length>MAX_BODY)return send(res,413,{error:'Request too large'});
      }
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty payload only'});
      return send(res,200,await renderFrameSet());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/svg-motion-v1/inspect'){
      return send(res,200,await inspectFrames());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/svg-motion-v1/preview'){
      const saved=await inspectFrames();
      const png=Buffer.from(renderVectorArt(frameSVG(14),270).asPng());
      if(png.length>100000)throw new Error('Bounded SVG motion preview too large');
      return send(res,200,{...saved,previewMimeType:'image/png',
        previewWidth:270,previewHeight:480,previewBase64:png.toString('base64')});
    }
    if(req.method==='POST'&&req.url==='/api/v1/stickman/hero-art/render'){
      let body='';
      for await(const chunk of req){
        body+=chunk.toString('utf8');
        if(body.length>MAX_BODY)return send(res,413,{error:'Request too large'});
      }
      if(body.trim() && body.trim()!=='{}')return send(res,400,{error:'Fixed empty payload only'});
      return send(res,200,await renderPoseSet());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/hero-art/inspect'){
      return send(res,200,await inspectAllPoses());
    }
    for(const key of ['run','throw','bus','sheet']){
      if(req.method==='GET'&&req.url==='/api/v1/stickman/hero-art/preview-'+key){
        return send(res,200,await previewPose(key));
      }
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/run-still-inspect'){
      return send(res,200,await inspectExisting());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/run-still-preview'){
      return send(res,200,await previewRun());
    }
    if(req.method==='POST'&&req.url==='/api/v1/stickman/render-run-still'){
      // No caller-supplied script, path, URL, prompts or overwrite options.
      let size=0;
      for await(const chunk of req){
        size+=chunk.length;
        if(size>MAX_BODY) return send(res,413,{error:'Payload too large'});
        if(size>0 && chunk.toString('utf8').trim()!=='{}') {
          return send(res,400,{error:'Only an empty JSON object is allowed'});
        }
      }
      return send(res,200,await renderRun());
    }
    return send(res,404,{error:'Unknown fixed route'});
  }catch(error){
    const code=error?.code==='ENOENT'?404:500;
    console.error('stickman renderer error',error?.message||String(error));
    return send(res,code,{error:String(error?.message||error).slice(0,500)});
  }
});
server.requestTimeout=15000;
server.headersTimeout=12000;
server.listen(PORT,'0.0.0.0',()=>console.log(`Stickman SVG renderer listening ${PORT}`));
