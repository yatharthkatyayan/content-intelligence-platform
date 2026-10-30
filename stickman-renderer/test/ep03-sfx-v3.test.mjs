import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,readFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {prepareEp03Sfx} from '../ep03-sfx-v3.mjs';

test('EP003 v3 original sound effects are deterministic and valid 48kHz PCM WAV',async()=>{
 const a=await mkdtemp(join(tmpdir(),'ep03-sfx-a-'));
 const b=await mkdtemp(join(tmpdir(),'ep03-sfx-b-'));
 try{
  const first=await prepareEp03Sfx(a),second=await prepareEp03Sfx(b);
  assert.equal(first.length,11);
  assert.deepEqual(first,second);
  for(const x of first){
   const buf=await readFile(join(a,x.filename));
   assert.equal(buf.subarray(0,4).toString(),'RIFF');
   assert.equal(buf.subarray(8,12).toString(),'WAVE');
   assert.equal(buf.readUInt16LE(20),1); // PCM
   assert.equal(buf.readUInt16LE(22),1); // mono
   assert.equal(buf.readUInt32LE(24),48000);
   assert.equal(buf.readUInt16LE(34),16);
   assert.equal(buf.length,x.sizeBytes);
   let max=0,energy=0;
   for(let i=44;i<buf.length;i+=2){const v=buf.readInt16LE(i)/32768;max=Math.max(max,Math.abs(v));energy+=v*v;}
   assert.ok(max<.96&&max>.005,x.filename+' nonzero controlled peak');
   assert.ok(energy>0,x.filename+' nonzero samples');
  }
 }finally{await rm(a,{recursive:true,force:true});await rm(b,{recursive:true,force:true});}
});
