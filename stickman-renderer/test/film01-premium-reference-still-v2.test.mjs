import test from 'node:test';
import assert from 'node:assert/strict';
import {premiumReferenceStillV2SVG,V2} from '../films/mirror-took-my-life/premium-reference-still-v2.mjs';
import {renderVectorArt} from '../art-fonts.mjs';
test('Film01 V2 is vector-original, editable actors, material passes and no video/text',()=>{
 const svg=premiumReferenceStillV2SVG();
 assert.ok(svg.startsWith('<svg'));
 assert.match(svg,/data-rig="protagonist"/);
 assert.match(svg,/data-rig="reflection"/);
 assert.match(svg,/data-material="hero-woven-heavy-cotton"/);
 assert.match(svg,/data-material="reflect-woven-heavy-cotton"/);
 assert.match(svg,/data-material="brushed-metal-ceramic-and-atmosphere"/);
 assert.match(svg,/v2-head-sculpt/);
 assert.match(svg,/viewBox="0 0 1080 1920"/);
 assert.doesNotMatch(svg,/<(?:image|text|foreignObject|use|script)\b/i);
 assert.ok(svg.length>22000,'V2 source must contain actual material geometry');
 assert.ok(V2.svg.endsWith('v2.svg')&&V2.base.endsWith('v2-base.png'));
});
test('Film01 V2 material vector rasterizes as expected in resvg without third party images',()=>{
 const png=Buffer.from(renderVectorArt(premiumReferenceStillV2SVG(),270).asPng());
 assert.equal(png.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
 assert.equal(png.readUInt32BE(16),270);
 assert.equal(png.readUInt32BE(20),480);
 assert.ok(png.length>18000);
});
