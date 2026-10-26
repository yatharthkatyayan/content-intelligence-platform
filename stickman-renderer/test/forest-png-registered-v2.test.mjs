import test from 'node:test';
import assert from 'node:assert/strict';
import {alphaBoundsFromPixels,registeredAffineForBox} from '../forest-png-svg-compare-v1.mjs';

test('alpha bounds ignore the transparent PNG canvas and preserve visible ink geometry',()=>{
  const W=12,H=10,pixels=new Uint8Array(W*H*4);
  for(let y=2;y<=7;y++)for(let x=3;x<=8;x++)pixels[(y*W+x)*4+3]=255;
  pixels[0*4+3]=12; // antialias/soft corner must not enlarge source registration
  const a=alphaBoundsFromPixels(pixels,W,H,64);
  assert.deepEqual(a.bounds,[3,2,9,8]);
  assert.equal(a.opaquePixels,36);
  const [sx,sy,tx,ty]=registeredAffineForBox([100,150,240,300],a);
  assert.equal(sx,40);assert.equal(sy,50);
  assert.equal(sx*3+tx,100); assert.equal(sy*2+ty,150);
  assert.equal(sx*9+tx,340); assert.equal(sy*8+ty,450);
});
test('registration rejects bad inputs instead of making huge/fake planes',()=>{
  assert.throws(()=>alphaBoundsFromPixels(new Uint8Array(32),20,20),/Invalid PNG/);
  assert.throws(()=>alphaBoundsFromPixels(new Uint8Array(4*4*4),4,4),/no usable opaque/);
  assert.throws(()=>registeredAffineForBox([1,2,100,100],{bounds:[2,3,2,8]}),/positive alpha/);
  assert.throws(()=>registeredAffineForBox([1,2,-100,100],{bounds:[2,3,4,8]}),/geometry/);
});
