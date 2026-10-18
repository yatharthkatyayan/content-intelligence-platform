import test from 'node:test';
import assert from 'node:assert/strict';
import {premiumSceneSVG,PREMIUM_SAMPLE,premiumPng,premiumPreview} from '../films/mirror-took-my-life/premium-puppet-v1.mjs';

test('premium POC is four seconds of original no-text dimensional vectors',()=>{
 assert.deepEqual(PREMIUM_SAMPLE,{frames:96,fps:24,width:1080,height:1920,durationSeconds:4});
 for(const i of [0,11,50,87,95]){
   const s=premiumSceneSVG(i);
   assert.match(s,/data-character="hero"/);
   assert.match(s,/data-character="mirror-double"/);
   assert.match(s,/data-part="jacket"/);
   assert.match(s,/data-part="head"/);
   assert.doesNotMatch(s,/<(?:text|image|script|foreignObject|use)\\b/i);
   assert.equal(premiumSceneSVG(i),s);
 }
 assert.notEqual(premiumSceneSVG(30),premiumSceneSVG(83));
 assert.throws(()=>premiumSceneSVG(96),/outside/);
});
test('resvg native PNG and bounded samples remain decodable',()=>{
 const png=premiumPng(50);
 assert.ok(png.length>12000);
 assert.equal(png.readUInt32BE(16),1080);
 assert.equal(png.readUInt32BE(20),1920);
 const samples=premiumPreview().samples;
 assert.deepEqual(samples.map(x=>x.frame),[11,50,87]);
 assert.ok(samples.every(x=>x.width===270&&x.height===480&&x.mimeType==='image/png'));
});
