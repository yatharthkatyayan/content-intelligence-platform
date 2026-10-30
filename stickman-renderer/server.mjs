import {createServer} from 'node:http';
import {renderEpisode03Preview30} from './ep03-remotion-preview.mjs';
import {renderEpisode03Preview30V3} from './ep03-remotion-v3.mjs';
import {renderRun,inspectExisting,previewRun} from './render-lib.mjs';
import {loadLibrary} from './library/registry.mjs';
import {renderPoseSet,inspectAllPoses,previewPose} from './render-hero-art.mjs';
import {renderFrameSet,inspectFrames,frameSVG} from './svg-motion-v1.mjs';
import {renderVectorArt} from './art-fonts.mjs';
import {renderStaticForest,inspectStaticForest} from './forest-static-scene-v1.mjs';
import {renderComparison,renderComparisonRegistered} from './forest-png-svg-compare-v1.mjs';
import {premiumPreview,premiumRender,premiumInspect} from './films/mirror-took-my-life/premium-puppet-v1.mjs';
import {renderPremiumReferenceStill,inspectPremiumReferenceStill,previewPremiumReferenceStill} from './films/mirror-took-my-life/premium-reference-still-v1.mjs';
import {renderV2Base,inspectV2Base} from './films/mirror-took-my-life/premium-reference-still-v2.mjs';
import {renderBenchmark,inspectBenchmark,sceneSVG,pngForFrame,filmPlanVerified} from './films/mirror-took-my-life/acting-benchmark-v1.mjs';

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
    // Exact Episode 03 improved motion-graphics/SFX preview; fixed no-args only.
    if(req.method==='POST'&&req.url==='/api/v1/ep03/remotion-preview30-v3/render'){
      let body='';
      for await(const chunk of req){body+=chunk.toString('utf8');if(body.length>64)return send(res,413,{error:'Empty JSON only'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'No caller scripts, files or options accepted'});
      return send(res,200,await renderEpisode03Preview30V3());
    }
    // Fixed owner-authorized Episode 03 first 30s: original Windows PNGs only.
    if(req.method==='POST'&&req.url==='/api/v1/ep03/remotion-preview30/render'){
      let body='';
      for await(const chunk of req){body+=chunk.toString('utf8');if(body.length>64)return send(res,413,{error:'Empty JSON only'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'No arbitrary command, path or script is accepted'});
      return send(res,200,await renderEpisode03Preview30());
    }
    if(req.method==='GET'&&req.url==='/health'){
      return send(res,200,{status:'HEALTHY',service:'stickman-svg-renderer',gpu:false,assetLibraryId:assetLibrary.libraryId,libraryVersion:assetLibrary.libraryVersion,approvedRigCount:assetLibrary.assets.filter(a=>a.kind==='character'&&a.status==='approved'&&a.poseRigComplete===true).length});
    }
    if(req.method==='POST'&&req.url==='/api/v1/stickman/scene-packs/forest-png-svg-compare-v1/render'){
      let body='';
      for await(const chunk of req){body+=chunk.toString('utf8');if(body.length>MAX_BODY)return send(res,413,{error:'Too large'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty JSON only'});
      return send(res,200,await renderComparison());
    }
    if(req.method==='POST'&&req.url==='/api/v1/stickman/scene-packs/forest-png-svg-compare-v2/render'){
      let body='';
      for await(const chunk of req){body+=chunk.toString('utf8');if(body.length>MAX_BODY)return send(res,413,{error:'Too large'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty JSON only'});
      return send(res,200,await renderComparisonRegistered());
    }
    // Fixed seven-source true-vector forest still. The Windows media worker
    // mediates the single allowlisted request; never accepts arbitrary SVG.
    if(req.method==='POST'&&req.url==='/api/v1/stickman/scene-packs/forest-approach-b-static-v1/render'){
      let body='';
      for await(const chunk of req){body+=chunk.toString('utf8');if(body.length>MAX_BODY)return send(res,413,{error:'Too large'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty JSON only'});
      return send(res,200,await renderStaticForest());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/scene-packs/forest-approach-b-static-v1/inspect'){
      return send(res,200,await inspectStaticForest());
    }
    // V2 single-frame 2.5D vector BASE only; final pixels from local media worker compositor.
    if(req.method==='POST'&&req.url==='/api/v1/stickman/film01/premium-reference-still-v2/render'){
      let body='';
      for await(const part of req){body+=part.toString('utf8');if(body.length>MAX_BODY)return send(res,413,{error:'Too large'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty JSON only'});
      return send(res,200,await renderV2Base());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/premium-reference-still-v2/inspect'){
      return send(res,200,await inspectV2Base());
    }
    // Still-only visual-art approval gate; no arbitrary SVG or video frame payload.
    if(req.method==='POST'&&req.url==='/api/v1/stickman/film01/premium-reference-still-v1/render'){
      let body='';
      for await(const part of req){body+=part.toString('utf8');if(body.length>MAX_BODY)return send(res,413,{error:'Too large'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty JSON only'});
      return send(res,200,await renderPremiumReferenceStill());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/premium-reference-still-v1/inspect'){
      return send(res,200,await inspectPremiumReferenceStill());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/premium-reference-still-v1/preview'){
      return send(res,200,previewPremiumReferenceStill());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/premium-v1/preview'){
      return send(res,200,premiumPreview());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/premium-v1/inspect'){
      return send(res,200,await premiumInspect());
    }
    if(req.method==='POST'&&req.url==='/api/v1/stickman/film01/premium-v1/render-frames'){
      let body='';
      for await(const part of req){body+=part.toString('utf8');if(body.length>MAX_BODY)return send(res,413,{error:'Too large'});}
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Fixed empty JSON only'});
      return send(res,200,await premiumRender());
    }
    // Film 01 Phase 2 — bounded original SVG-acting benchmark only.
    // This is NOT the final 120-second film nor any generic arbitrary script route.
    if(req.method==='POST'&&req.url==='/api/v1/stickman/film01/mirror-acting-v1/render-frames'){
      let body='';
      for await(const chunk of req){
        body+=chunk.toString('utf8');
        if(body.length>MAX_BODY)return send(res,413,{error:'Request too large'});
      }
      if(body.trim()&&body.trim()!=='{}')return send(res,400,{error:'Empty JSON only'});
      return send(res,200,await renderBenchmark());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/mirror-acting-v1/inspect'){
      return send(res,200,await inspectBenchmark());
    }
    if(req.method==='GET'&&req.url==='/api/v1/stickman/film01/mirror-acting-v1/preview'){
      const ids=[16,118];
      const previews=ids.map(index=>({
        frame:index,width:270,height:480,mimeType:'image/png',
        previewBase64:Buffer.from(renderVectorArt(sceneSVG(index),270).asPng()).toString('base64')
      }));
      for(const p of previews)if(p.previewBase64.length>140000)throw new Error('Unbounded frame preview');
      return send(res,200,{filmId:filmPlanVerified.filmId,
        renderState:'INTERNAL_PHASE2_SCENE_PREVIEW_NOT_FULL_FILM',previews,
        vector:true,onScreenText:false,productionReady:false});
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
