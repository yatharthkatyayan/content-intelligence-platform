import test from 'node:test';
import assert from 'node:assert/strict';
import {sceneSVG,pngForFrame,filmPlanVerified,BENCHMARK} from '../films/mirror-took-my-life/acting-benchmark-v1.mjs';
test('native 8-second film acting keeps actual vector art and not text frames',()=>{
  const s=sceneSVG(0);
  assert.match(s,/xmlns="http:\/\/www.w3.org\/2000\/svg"/);
  assert.match(s,/data-actor="real"/);
  assert.match(s,/data-actor="reflection"/);
  assert.match(s,/data-part="mirror-facing-arm"/);
  assert.doesNotMatch(s,/<(?:text|image|foreignObject|script)\b/i);
  assert.equal(BENCHMARK.frames,192);
  assert.equal(filmPlanVerified.frameCount,2880);
  assert.equal(filmPlanVerified.productionReady,false);
});
test('reflection blinks independently of real hero',()=>{
  const blink=sceneSVG(16),real=sceneSVG(34);
  assert.notEqual(blink,real);
  const reflectionStart=blink.indexOf('data-actor="reflection"');
  const realStart=blink.indexOf('data-actor="real"');
  assert.ok(reflectionStart>0 && realStart>reflectionStart);
  assert.match(blink.slice(reflectionStart,realStart),/data-part="head"/);
  assert.doesNotMatch(real,/<text\b/);
});
test('hands reach at different time, yet actors retain same identifiers and proportions',()=>{
  const a=sceneSVG(70),b=sceneSVG(164);
  for(const id of ['real','reflection'])assert.ok(a.includes('data-actor="'+id+'"')&&b.includes('data-actor="'+id+'"'));
  assert.notEqual(a,b);
  assert.equal(sceneSVG(70),a);
  assert.throws(()=>sceneSVG(-1),/bounds/);
  assert.throws(()=>sceneSVG(192),/bounds/);
});
test('resvg directly produces full native 1080x1920 raster of a vector shot',()=>{
  const png=pngForFrame(16);
  assert.ok(png.length>8000);
  assert.equal(png.readUInt32BE(16),1080);
  assert.equal(png.readUInt32BE(20),1920);
});
