import test from 'node:test';
import assert from 'node:assert/strict';
import {renderVectorArt,assertComicTextGlyphs,resolvedFontFile} from '../art-fonts.mjs';
import {readFile,rm,mkdtemp} from 'node:fs/promises';
import {join} from 'node:path';
import {tmpdir} from 'node:os';

import {loadLibrary,requireApprovedRig} from '../library/registry.mjs';
import {getPose,loadHeroDraft,sceneSVG,REVIEW_VARIANTS,comicBurstFontSize} from '../library/hero-preview.mjs';
import {inspectPng} from '../render-hero-art.mjs';

const sha=(x)=>x.length;
test('draft art uses at least sixteen genuinely separate editable vector files',async()=>{
  const pack=await loadHeroDraft();
  assert.equal(pack.assetId,'character.neutral-stick-hero');
  assert.equal(pack.version,'0.2.0');
  assert.equal(pack.artworkApproval,'DRAFT_UNAPPROVED');
  assert.equal(pack.poseRigComplete,false);
  assert.equal(pack.layerCount,16);
  const files=Object.values(pack.layers).map(x=>x.source);
  assert.equal(new Set(files).size,20);
  for(const part of Object.values(pack.layers)){
    assert.match(part.svg,/<path\b|<ellipse\b|<circle\b/);
    assert.doesNotMatch(part.svg,/<script|<image|<foreignObject|https?:\/\//i);
  }
});

test('same exact hero pack has genuinely distinct head/eyes/mouth/limb poses',async()=>{
  const pack=await loadHeroDraft();
  const run=getPose('panic-run'),throwPose=getPose('throw'),climb=getPose('climb');
  assert.notDeepEqual(run.leftArm,throwPose.leftArm);
  assert.notDeepEqual(climb.rightLeg,run.rightLeg);
  assert.notEqual(pack.layers['eyes-panic'].svg,pack.layers['eyes-happy'].svg);
  assert.notEqual(pack.layers['mouth-thinking'].svg,pack.layers['mouth-panic'].svg);
  const identity=['panic-run','lookback','throw','climb','relief'].map(pose=>
    sceneSVG(pack,pose==='throw'?'throw':'sheet'));
  assert.ok(identity.every(x=>x.includes('character.neutral-stick-hero@0.2.0')));
});

test('original black-ink hero art composes 4 complete PNG stills with 9:16 and 16:9',async()=>{
  const pack=await loadHeroDraft();
  const digests=[];
  for (const key of Object.keys(REVIEW_VARIANTS)){
    const source=sceneSVG(pack,key);
    assert.ok(source.includes('data-asset="character.neutral-stick-hero@0.2.0"'));
    assert.doesNotMatch(source,/<image\b|<script\b|(?:href|src)=["']https?:\/\//i);
    const png=Buffer.from(renderVectorArt(source,REVIEW_VARIANTS[key].width).asPng());
    const result=inspectPng(key,png);
    assert.equal(result.width,REVIEW_VARIANTS[key].width);
    assert.equal(result.height,REVIEW_VARIANTS[key].height);
    assert.ok(result.sizeBytes>12000);
    assert.equal(result.poseRigComplete,false);
    digests.push(result.sha256);
  }
  assert.equal(new Set(digests).size,4);
});

test('story and format neutral hero draft still cannot enter approved animation',async()=>{
  const lib=await loadLibrary();
  assert.throws(()=>requireApprovedRig(lib,'character.neutral-stick-hero','0.2.0'),/not ready for animation/);
});

test('fixed still renderer refuses wrong image pixels and unknown frame keys',async()=>{
  assert.throws(()=>inspectPng('not-an-image',Buffer.alloc(200)),/Incomplete|wrong-sized/);
  const pack=await loadHeroDraft();
  assert.throws(()=>sceneSVG(pack,'../any-path'),/Unknown fixed pose review/);
});


test('comic typography is nonblank in rendered pixels with free local DejaVu font',()=>{
  const file=resolvedFontFile();
  assert.match(file,/DejaVuSans/);
  const proof=assertComicTextGlyphs();
  assert.equal(proof.fontFileResolved,true);
  assert.ok(proof.glyphInkPixels>1100);
});

test('R2 PNG output names are immutable and distinct from original V0.2 art',()=>{
  const files=Object.values(REVIEW_VARIANTS).map(x=>x.name);
  assert.equal(new Set(files).size,4);
  assert.ok(files.every(f=>f.endsWith('-v0-2-r3.png')));
  assert.ok(files.every(f=>!f.includes('run-reference-svg-benchmark-v1')));
});


test('real DejaVu text pixels fit inside comic burst safe width',()=>{
  const label='THROW!';
  const size=comicBurstFontSize(label);
  assert.ok(size<40 && size>=24);
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="400" height="120" '+
    'viewBox="0 0 400 120"><rect width="400" height="120" fill="#ffffff"/>'+
    '<text x="200" y="85" text-anchor="middle" font-family="DejaVu Sans" '+
    'font-weight="900" font-size="'+size+'" fill="#18181A">'+label+'</text></svg>';
  const pixels=renderVectorArt(svg,400).pixels;
  assert.ok(pixels instanceof Uint8Array);
  let ink=0,outside=0;
  for(let y=18;y<115;y++)for(let x=0;x<400;x++){
    const offset=(y*400+x)*4;
    if(pixels[offset]<110&&pixels[offset+1]<110&&pixels[offset+2]<110&&pixels[offset+3]>240){
      ink++;
      if(x<123||x>277)outside++;
    }
  }
  assert.ok(ink>300,'THROW! glyphs must actually be visible');
  assert.equal(outside,0,'no comic glyph may overrun the interior starburst safe area');
  assert.throws(()=>comicBurstFontSize('OVERSIZE INTERVIEWED WORDS'),/bounded uppercase/);
});
