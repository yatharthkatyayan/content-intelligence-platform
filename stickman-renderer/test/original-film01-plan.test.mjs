import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {validateOriginalFilmPlan} from "../films/film-plan-validator.mjs";
const f = new URL("../films/mirror-took-my-life/film-plan-v1.json",import.meta.url);
const plan=JSON.parse(await readFile(f,"utf8"));
const clone=()=>structuredClone(plan);
test("psychological mini-thriller niche approval and exact 120sec 24fps SVG cinematic timeline",()=>{
  const result=validateOriginalFilmPlan(clone());
  assert.equal(result.valid,true);
  assert.equal(result.frameCount,2880);
  assert.equal(result.shots,18);
  assert.ok(result.motionShots>=10);
  assert.equal(result.hasRenderedVideo,false);
  assert.equal(result.productionReady,false);
});
test("on-frame text, direct publication and output-path spoofing are always blocked",()=>{
  for(const field of ["onScreenText","captions","titleCard","logo","hud"]){
    const other=clone();other.textPolicy[field]=true;
    assert.throws(()=>validateOriginalFilmPlan(other),/no-text/);
  }
  const evil=clone();evil.targetWindowsOutput="../../hostfile.mp4";
  assert.throws(()=>validateOriginalFilmPlan(evil),/unsafe output path/);
});
test("timeline cannot have gaps, overlaps, non-native resolution or missing acting",()=>{
  const broken=[()=>{const x=clone();x.shots[3].startFrame++;return x;},
    ()=>{const x=clone();x.shots[9].endFrame++;return x;},
    ()=>{const x=clone();x.canvas.height=720;return x;},
    ()=>{const x=clone();for(let i=0;i<x.shots.length;i++)x.shots[i].motionPolicy="MEANINGFUL_INTERNAL_ACTING";return x;}];
  for(const fn of broken)assert.throws(()=>validateOriginalFilmPlan(fn()));
});
test("niche is explicitly approved but script cannot declare rendered or production-ready",()=>{
  const plan2=clone();plan2.releaseStatus="RENDERED";
  assert.throws(()=>validateOriginalFilmPlan(plan2),/cannot self-approve/);
  const plan3=clone();plan3.niche="ANIME_CLIP_EDITS";
  assert.throws(()=>validateOriginalFilmPlan(plan3),/niche not user approved/);
});
