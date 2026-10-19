import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const fp = new URL('../films/mirror-took-my-life/flow-generation-plan-v1.json', import.meta.url);
const plan = JSON.parse(readFileSync(fp, 'utf8'));
const src = JSON.parse(readFileSync(new URL('../films/mirror-took-my-life/film-plan-v1.json', import.meta.url), 'utf8'));

test('Flow Film01 covers existing 18 original beats and exact contiguous 120 seconds',()=>{
 assert.equal(plan.filmId,src.filmId);
 assert.equal(plan.durationSeconds,120);
 assert.equal(plan.shots.length,18);
 assert.equal(plan.integrity.originalShots,18);
 assert.equal(plan.integrity.editorialDurationVerified,true);
 assert.equal(plan.deliverable.onScreenText,false);
 assert.equal(plan.deliverable.generatedDialogue,false);
 let cursor=0,totalCredits=0;
 for(let i=0;i<plan.shots.length;i++){
  const s=plan.shots[i];
  const initial=src.shots[i];
  assert.equal(s.shotId,initial.shotId);
  assert.equal(s.startsAtSeconds,cursor);
  assert.equal(s.endsAtSeconds,initial.endFrame/24);
  assert.equal(s.editorialDurationSeconds,(initial.endFrame-initial.startFrame)/24);
  assert.ok(s.referenceAssetKeys.length>0);
  assert.ok(['INGREDIENTS','FRAMES'].includes(s.preferredMode));
  let within=0;
  for(const g of s.generations){
   assert.ok([4,6,8].includes(g.requestedGenerationSeconds));
   assert.ok(g.editorialDurationSeconds>0 && g.editorialDurationSeconds<=8);
   assert.ok(g.editorialDurationSeconds<=g.requestedGenerationSeconds);
   assert.equal(g.trimToSeconds,g.editorialDurationSeconds);
   assert.equal(g.estimatedCredits,10);
   within+=g.editorialDurationSeconds;
   totalCredits+=g.estimatedCredits;
  }
  assert.equal(within,s.editorialDurationSeconds);
  cursor=s.endsAtSeconds;
 }
 assert.equal(cursor,120);
 assert.equal(plan.shots.flatMap(s=>s.generations).length,22);
 assert.equal(totalCredits,220);
 assert.equal(plan.credits.baselineLiteCredits,220);
});
test('Flow Film01 narrator preserves existing five scripted phrases/timing',()=>{
 assert.equal(plan.voiceover.length,src.editorial.narration.length);
 plan.voiceover.forEach((v,i)=>{
  assert.equal(v.timeSeconds,src.editorial.narration[i].atFrame/24);
  assert.equal(v.line,src.editorial.narration[i].spoken);
  assert.ok(v.timeSeconds>=0&&v.timeSeconds<120);
 });
});
test('Flow film lock: user must approve quality before video output',()=>{
 assert.match(plan.status,/VIDEO_NOT_RENDERED/);
 assert.equal(plan.integrity.prematureVideoRendering,false);
 assert.equal(plan.deliverable.width,1080);
 assert.equal(plan.deliverable.height,1920);
 assert.equal(plan.deliverable.aspectRatio,'9:16');
 assert.equal(plan.deliverable.fps,24);
 assert.equal(plan.assets.length,4);
 assert.ok(plan.assets.every(a=>a.status.startsWith('GENERATED_IN_CHAT_NOT_IN_FLOW')));
});
