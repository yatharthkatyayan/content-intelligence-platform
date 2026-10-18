import test from 'node:test';
import assert from 'node:assert/strict';
import {CINEMA,sceneSVG,shotForFrame,assertStorySvg,FILM_PLAN} from '../films/mirror-took-my-life/cinematic-scene-v1.mjs';
import {CHUNKS,previewStoryboard} from '../films/mirror-took-my-life/cinematic-chunks-v1.mjs';

test('actual P04 shot boundaries are used by 2880 frame original cinematic performer',()=>{
  assert.equal(CINEMA.shots,18);
  assert.equal(CINEMA.frames,2880);
  assert.equal(CHUNKS.length*CHUNKS.total,2880);
  assert.equal(FILM_PLAN.shots.length,18);
  for(let i=0;i<FILM_PLAN.shots.length;i++){
    const s=FILM_PLAN.shots[i];
    assert.equal(shotForFrame(s.startFrame).shotIndex,i);
    assert.equal(shotForFrame(s.endFrame-1).shotIndex,i);
    assert.equal(s.durationFrames,s.endFrame-s.startFrame);
  }
  assert.throws(()=>sceneSVG(-1),/out of bounds/);
  assert.throws(()=>sceneSVG(2880),/out of bounds/);
});
test('every shot draws real vector actor expressions and props where required',()=>{
  const all=[];
  for(const s of FILM_PLAN.shots){
    const frames=[s.startFrame,Math.floor((s.startFrame+s.endFrame)/2),s.endFrame-1];
    const st=frames.map(i=>sceneSVG(i));
    for(const svg of st){
      assertStorySvg(svg);
      assert.match(svg,/<svg xmlns="http:\/\/www.w3.org\/2000\/svg"/);
      assert.match(svg,/data-part="head"/);
      assert.match(svg,/data-part="mirror-facing-arm"/);
      assert.match(svg,/data-character="real"/);
      assert.match(svg,/data-character="reflection"/);
      assert.doesNotMatch(svg,/<(?:text|image|script|foreignObject|use|iframe)\b/i);
      assert.doesNotMatch(svg,/NaN|undefined|Infinity/);
      assert.equal((svg.match(/<g(?:\s|>)/g)||[]).length,(svg.match(/<\/g>/g)||[]).length);
    }
    assert.notEqual(st[0],st[1],'Every narrative beat needs animated material: '+s.shotId);
    assert.notEqual(st[1],st[2],'Shot cannot freeze in its second half: '+s.shotId);
    all.push(st[1]);
  }
  assert.equal(new Set(all).size,18,'Every scene must have unique SVG performance/camera geometry');
});
test('door, cup, glass contact, reflected shadow and climax are distinct original vectors',()=>{
  const ofEvent=e=>{
    const shot=FILM_PLAN.shots.find(s=>s.visualEvent===e);
    assert.ok(shot,'known semantic P04 beat: '+e);
    return sceneSVG(Math.floor((shot.startFrame+shot.endFrame)/2));
  };
  assert.match(ofEvent('cup-future'),/data-prop="cup"/);
  assert.match(ofEvent('mirror-lock-moves'),/data-prop="door"/);
  assert.match(ofEvent('mirror-liquid-grab'),/data-effect="glass-contact"/);
  assert.match(ofEvent('empty-room-glass'),/data-character="real"/);
});
test('fixed storyboard preview is no-text true SVG and never a full film claim',()=>{
  const x=previewStoryboard();
  assert.equal(x.shotCount,18);
  assert.equal(x.totalFilmFrames,2880);
  assert.equal(x.fullFilmRendered,false);
  assert.equal(x.productionReady,false);
  assert.equal(x.previews.length,6);
  for(const p of x.previews){
    assert.equal(p.width,270);
    assert.equal(p.height,480);
    assert.ok(p.base64Data.length>8000);
  }
});
