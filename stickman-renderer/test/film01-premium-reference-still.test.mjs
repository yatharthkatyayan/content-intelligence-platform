import test from 'node:test';
import assert from 'node:assert/strict';
import {premiumReferenceStillSVG,previewPremiumReferenceStill,STILL} from '../films/mirror-took-my-life/premium-reference-still-v1.mjs';

test('Premium mirror still is original, text-free and made of addressable actors',()=>{
 const s=premiumReferenceStillSVG();
 assert.match(s,/viewBox="0 0 1080 1920"/);
 assert.match(s,/data-rig="protagonist"/);
 assert.match(s,/data-rig="reflection"/);
 assert.match(s,/data-prop="sink"/);
 assert.match(s,/rectangular-mirror/);
 assert.match(s,/glass-condensation|condensation/);
 assert.doesNotMatch(s,/<(?:text|image|foreignObject|script|use)\\b/i);
 assert.ok(s.length>18000,'Layered vector art must not be trivial schematic geometry');
 assert.match(STILL.png,/\.png$/);
 assert.match(STILL.svg,/\.svg$/);
});
test('Sidecar can raster preview without touching old video or renderer assets',()=>{
 const p=previewPremiumReferenceStill();
 assert.equal(p.width,270);
 assert.equal(p.height,480);
 assert.equal(p.mimeType,'image/png');
 assert.equal(p.videoRendered,false);
 assert.equal(p.artApproved,false);
 const b=Buffer.from(p.previewBase64,'base64');
 assert.equal(b.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
 assert.equal(b.readUInt32BE(16),270);
 assert.equal(b.readUInt32BE(20),480);
});