/**
 * Original narrative SVG film preflight. This validates the EDITORIAL CONTRACT,
 * not animation quality or on-disk output; later runtime gates must actually
 * render and verify character contact, image/audio quality and whole AV playback.
 */
const CAMERAS = new Set(["extreme-close","close","medium","insert","detail","wide","dynamic-wide"]);
const POLICIES = new Set(["FULL_CHARACTER_AND_PROP_MOTION","MEANINGFUL_INTERNAL_ACTING"]);
const ID = /^[a-z0-9][a-z0-9.-]*$/;
const safe=(value)=>typeof value==="string" && value.trim()!=="" && value.length<1200 &&
  !/javascript:|https?:\/\/|<script\b|<image\b|<foreignObject\b|data:image/i.test(value);
const finiteInt=(value)=>Number.isSafeInteger(value) && value>=0;
function assert(cond,msg){if(!cond)throw new Error("Film plan rejected: "+msg);}
export function validateOriginalFilmPlan(p) {
  assert(p && typeof p==="object" && !Array.isArray(p),"plan must be object");
  assert(p.schemaVersion===1,"schema version");
  assert(safe(p.filmId) && safe(p.niche) && safe(p.workingTitle),"identity missing or unsafe");
  assert(p.niche==="PSYCHOLOGICAL_WHAT_IF_MINI_THRILLERS","niche not user approved");
  assert(p.releaseStatus==="PREPRODUCTION_NOT_RENDERED","plan cannot self-approve production");
  assert(p.fps===24 && p.totalFrames===2880 && p.durationSeconds===120,"exact frame clock");
  assert(p.canvas?.format==="portrait" && p.canvas.width===1080 && p.canvas.height===1920,"native portrait canvas");
  for(const attr of ["onScreenText","captions","titleCard","logo","hud"]){
    assert(p.textPolicy?.[attr]===false,"no-text video policy violated: "+attr);
  }
  assert(p.sourceArtwork==="ORIGINAL_TRUE_SVG_NO_EXTERNAL_IP","original vectors required");
  assert(Array.isArray(p.shots) && p.shots.length>=14 && p.shots.length<=24,"invalid shot count");
  let pos=0,full=0;const shotIds=new Set();
  for(const shot of p.shots){
    assert(safe(shot.shotId) && ID.test(shot.shotId) && !shotIds.has(shot.shotId),"invalid/duplicate shot ID");
    shotIds.add(shot.shotId);
    assert(finiteInt(shot.startFrame) && finiteInt(shot.endFrame) &&
      shot.startFrame===pos && shot.endFrame>shot.startFrame &&
      shot.endFrame<=p.totalFrames,"shot boundaries must be exact/contiguous");
    assert(shot.durationFrames===shot.endFrame-shot.startFrame,"duration mismatch");
    assert(CAMERAS.has(shot.camera),"unsupported shot camera grammar");
    for(const field of ["storyBeat","actorPerformance","visualEvent","lighting","soundCue"]){
      assert(safe(shot[field]),"unsafe/missing "+field+" for "+shot.shotId);
    }
    assert(POLICIES.has(shot.motionPolicy),"missing truthful movement policy");
    if(shot.motionPolicy==="FULL_CHARACTER_AND_PROP_MOTION")full++;
    assert(shot.qualityGate==="NO_STATIC_SLIDE_OR_RASTER_CHARACTER","rig requirement must stay on");
    pos=shot.endFrame;
  }
  assert(pos===p.totalFrames,"shot plan must end at exact final frame");
  assert(full>=10,"insufficient story-relevant moving character shots");
  assert(p.visualBible?.actors?.length===2,"this film must use one original character and its reflected counterpart");
  assert(p.visualBible?.animationRules?.some(v=>v.includes("feet planted")),"missing planted-foot rule");
  const cues=p.editorial?.narration;
  assert(Array.isArray(cues) && cues.length<=10,"bounded sparse original narration");
  let previous=-1;
  for(const cue of cues){
    assert(finiteInt(cue.atFrame) && cue.atFrame>previous && cue.atFrame<p.totalFrames,"VO order and range");
    assert(safe(cue.spoken) && cue.spoken.length<=200,"VO text missing or untrusted");
    previous=cue.atFrame;
  }
  assert(p.editorial?.soundtrackMood && safe(p.editorial.soundtrackMood),"audio design missing");
  assert(p.targetWindowsOutput==="generated/videos/stickman-thriller-mirror-took-my-life-director-v1.mp4","unsafe output path");
  assert(!p.externalFootageUrls && !p.sourceVideoUrl && !p.externalMedia,"no external sourced artwork");
  return Object.freeze({
    valid:true,filmId:p.filmId,niche:p.niche,frameCount:p.totalFrames,
    durationSeconds:p.durationSeconds,shots:p.shots.length,motionShots:full,
    narratedLines:cues.length,onScreenText:false,hasRenderedVideo:false,
    productionReady:false
  });
}
