import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,mkdir,mkdtemp,writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {Resvg} from '@resvg/resvg-js';
import {inspectPng, WIDTH, HEIGHT, SVG_FILE} from '../render-lib.mjs';

test('approved RUN! illustration is truly vector SVG art, no raster embed',async()=>{
  const svg=await readFile(SVG_FILE,'utf8');
  assert.match(svg,/id="ink"/);
  assert.match(svg,/<path /);
  assert.doesNotMatch(svg,/<image[ >]/);
  assert.doesNotMatch(svg,/<script\\b|<foreignObject\\b/i);
  // Namespace xmlns="http://www.w3.org/2000/svg" is mandatory/harmless.
  // Reject only EXTERNAL HTTP resource references, not the SVG namespace.
  assert.doesNotMatch(svg,/(?:href|src)=["']https?:\\/\\//i);
});

test('resvg renders complete 1080x1920 PNG',async()=>{
  const svg=await readFile(SVG_FILE,'utf8');
  const image=Buffer.from(new Resvg(svg,{fitTo:{mode:'width',value:WIDTH}}).render().asPng());
  const meta=inspectPng(image);
  assert.equal(meta.width,1080);
  assert.equal(meta.height,1920);
  assert.ok(meta.sizeBytes>25000);
  assert.equal(meta.poseRigComplete,false);
  assert.equal(meta.provenance,'USER_APPROVED_REFERENCE_VECTOR_TRACE');
});

test('PNG inspector rejects invalid bytes and bad aspect ratio',()=>{
  assert.throws(()=>inspectPng(Buffer.from('not a png')),/Invalid PNG/);
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><rect width="100" height="100"/></svg>';
  const square=Buffer.from(new Resvg(svg).render().asPng());
  assert.throws(()=>inspectPng(square),/Wrong PNG geometry/);
});
