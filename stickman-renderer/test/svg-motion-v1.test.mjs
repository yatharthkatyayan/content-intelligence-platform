import test from 'node:test';
import assert from 'node:assert/strict';
import {MOTION_V1,characterSVG,frameSVG,renderFrame} from '../svg-motion-v1.mjs';

test('motion is genuine vector, no onscreen text or external images',()=>{
  const f=frameSVG(0);
  assert.match(f,/<svg xmlns="http:\/\/www.w3.org\/2000\/svg"/);
  assert.doesNotMatch(f,/<(?:text|script|image|foreignObject)\b/i);
  assert.match(f,/data-part="left-leg"/);
  assert.match(f,/data-part="right-arm"/);
  assert.match(f,/data-part="head"/);
  assert.match(f,/data-character="hero-0"/);
  assert.match(f,/data-character="zombie-1"/);
  assert.match(f,/stroke-linecap="round"/);
});
test('stable identity across consecutive 24fps poses, with actual unique joint geometry',()=>{
  const a=frameSVG(12),b=frameSVG(18);
  assert.notEqual(a,b);
  for(const key of ['data-character="hero-0"','data-character="zombie-1"','data-part="face"']){
    assert.ok(a.includes(key)&&b.includes(key));
  }
  assert.equal(frameSVG(12),a);
  assert.equal(MOTION_V1.frames,96);
  assert.equal(MOTION_V1.durationSeconds,4);
  assert.throws(()=>frameSVG(-1),/outside/);
  assert.throws(()=>frameSVG(96),/outside/);
  assert.throws(()=>characterSVG({time:Infinity}),/Invalid/);
});
test('actual full-res raster comes from resvg-rendered SVG geometry',()=>{
  const png=renderFrame(14);
  assert.ok(png.length>6000);
  assert.equal(png.readUInt32BE(16),1080);
  assert.equal(png.readUInt32BE(20),1920);
});
