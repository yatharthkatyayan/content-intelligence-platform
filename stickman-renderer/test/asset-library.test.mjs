import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,mkdtemp,mkdir,writeFile,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {resolve} from 'node:path';
import {
  REQUIRED_CHARACTER_LAYERS,RIG_JOINTS,assertRigReady,
  resolveAsset,validateAssetPath,validateLibrary,
} from '../library/schema-v1.mjs';
import {
  assertSceneRenderable,resolveNormalizedPosition,validateScene,
} from '../library/scenes.mjs';
import {loadLibrary,prepareScene,requireApprovedRig,assertApprovedArtFiles} from '../library/registry.mjs';

const file=async name=>JSON.parse(await readFile(resolve(import.meta.dirname,'..',name),'utf8'));
const copy=value=>structuredClone(value);

test('versioned reusable style/character/prop library and provenance',async()=>{
  const library=await loadLibrary();
  const validated=validateLibrary(library);
  assert.equal(validated.schemaVersion,1);
  assert.ok(validated.count>=7);
  const style=resolveAsset(library,'style.whiteboard-comic','1.0.0');
  assert.deepEqual(style.formats,['portrait','landscape','square']);
  assert.equal(style.palette.ink,'#18181A');
  assert.ok(library.assets.every(asset=>asset.license&&asset.provenance));
});

test('the approved composite reference is NOT animation-ready',async()=>{
  const library=await loadLibrary();
  const image=resolveAsset(library,'reference.run-zombie-comic','1.0.0');
  assert.equal(image.status,'reference_only');
  assert.equal(image.poseRigComplete,false);
  assert.throws(()=>assertRigReady(image),/not ready for animation/);
  assert.throws(()=>requireApprovedRig(library,'character.neutral-stick-hero','0.1.0'),
    /not ready for animation/);
});

test('zombie and comedy scenes share the SAME hero and phone in different aspect ratios',async()=>{
  const library=await loadLibrary();
  const chase=await file('library/examples/zombie-chase.scene.json');
  const bus=await file('library/examples/missed-bus.scene.json');
  assert.equal(validateScene(chase,library).actorCount,4);
  assert.equal(prepareScene(bus,library).actorCount,1);
  assert.equal(chase.format,'portrait');
  assert.equal(bus.format,'landscape');
  assert.deepEqual(chase.actors.find(a=>a.instanceId==='hero').asset,bus.actors[0].asset);
  assert.deepEqual(chase.props[0].asset,bus.props[0].asset);
  assert.equal(chase.actors[0].asset.assetId,'character.neutral-stick-hero');
  assert.deepEqual(resolveNormalizedPosition({x:.5,y:.5},'portrait'),{x:540,y:960});
  assert.deepEqual(resolveNormalizedPosition({x:.5,y:.5},'landscape'),{x:960,y:540});
  assert.deepEqual(resolveNormalizedPosition({x:.5,y:.5},'square'),{x:540,y:540});
  assert.throws(()=>assertSceneRenderable(chase,library),/not ready for animation/);
  assert.throws(()=>assertSceneRenderable(bus,library),/not ready for animation/);
});

test('reference-only composite cannot lie about rig readiness; duplicate IDs rejected',async()=>{
  const library=await loadLibrary();
  const bad=copy(library);
  bad.assets.find(x=>x.id==='reference.run-zombie-comic').poseRigComplete=true;
  assert.throws(()=>validateLibrary(bad),/composite scene cannot claim/);
  const duplicate=copy(library);
  duplicate.assets.push(copy(duplicate.assets[0]));
  assert.throws(()=>validateLibrary(duplicate),/duplicate asset/);
});

test('reject traversal, network asset paths and floating version packs',async()=>{
  for(const path of ['../secret.svg','https://evil.test/clip.svg','/absolute/actor.svg',
    'art/../../actor.svg','art/characters/actor.png','art//characters/actor.svg',
    'art/a.svg?remote=1']) assert.throws(()=>validateAssetPath(path),/unsafe/);
  assert.equal(validateAssetPath('art/characters/hero/v1/layers/head.svg'),
    'art/characters/hero/v1/layers/head.svg');
  const library=await loadLibrary();
  const noVersion=copy(library);
  noVersion.assets[0].version='latest';
  assert.throws(()=>validateLibrary(noVersion),/invalid asset version/);
});

test('approved character without independently editable parts fails closed',async()=>{
  const library=await loadLibrary();
  const bad=copy(library);
  const hero=bad.assets.find(x=>x.id==='character.neutral-stick-hero');
  hero.status='approved';
  hero.poseRigComplete=true;
  hero.rig={};
  assert.throws(()=>validateLibrary(bad),/unknown topology|viewBox|requires a rig/);
  hero.rig={topology:'humanoid2d-v1',viewBox:{width:100,height:100},
    layers:{},joints:{},expressions:['neutral','panic','happy'],poses:['idle','run','reach','turn']};
  assert.throws(()=>validateLibrary(bad),/required layer/);
});

test('complete rig requires distinct layers, pivots, joints and acyclic hierarchy',async()=>{
  const library=await loadLibrary();
  const draft=copy(library);
  const hero=draft.assets.find(x=>x.id==='character.neutral-stick-hero');
  hero.status='approved';
  hero.poseRigComplete=true;
  const parents={
    root:null,neck:'root',leftShoulder:'root',leftElbow:'leftShoulder',leftWrist:'leftElbow',
    rightShoulder:'root',rightElbow:'rightShoulder',rightWrist:'rightElbow',
    leftHip:'root',leftKnee:'leftHip',leftAnkle:'leftKnee',
    rightHip:'root',rightKnee:'rightHip',rightAnkle:'rightKnee'
  };
  hero.rig={
    topology:'humanoid2d-v1',viewBox:{width:1000,height:1000},
    layers:Object.fromEntries(REQUIRED_CHARACTER_LAYERS.map((key,i)=>[
      key,{file:'art/characters/hero/v1/layers/'+key+'.svg',attachTo:'root',
        pivot:[500,500],drawOrder:i}
    ])),
    joints:Object.fromEntries(RIG_JOINTS.map((key,i)=>[
      key,{position:[500+i,500+i],parent:parents[key]}
    ])),
    expressions:['neutral','panic','happy','thinking','relieved'],
    poses:['idle','run','reach','turn','throw','climb']
  };
  assert.equal(validateLibrary(draft).count,library.assets.length);
  assert.equal(assertRigReady(hero),hero);
  hero.rig.layers.leftForearm.file=hero.rig.layers.head.file;
  assert.throws(()=>validateLibrary(draft),/repeated flattened path/);
  hero.rig.layers.leftForearm.file='art/characters/hero/v1/layers/leftForearm.svg';
  hero.rig.joints.leftShoulder.parent='leftElbow';
  assert.throws(()=>validateLibrary(draft),/cyclic joints/);
});

test('cross-scene validation rejects missing actors and unsafe positions',async()=>{
  const library=await loadLibrary();
  const chase=await file('library/examples/zombie-chase.scene.json');
  const unsafe=copy(chase);
  unsafe.actors[0].position.x=1.45;
  assert.throws(()=>validateScene(unsafe,library),/outside normalized/);
  const dup=copy(chase);
  dup.actors[1].instanceId='hero';
  assert.throws(()=>validateScene(dup,library),/duplicated instanceId/);
  const missing=copy(chase);
  missing.actors[0].asset.version='99.0.0';
  assert.throws(()=>validateScene(missing,library),/unknown pinned asset/);
});


test('approved reusable prop must have actual safe SVG source, never a missing/remote reference',async()=>{
  const root=await mkdtemp(join(tmpdir(),'stickman-svg-assets-'));
  const relative='art/props/portablePhone/v1/phone.svg';
  const filename=join(root,relative);
  try{
    await mkdir(join(root,'art','props','portablePhone','v1'),{recursive:true});
    const prop={id:'prop.portable-phone',version:'1.0.0',kind:'prop',status:'approved',
      file:relative,sockets:{handGrip:[5,5]}};
    await writeFile(filename,'<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0 L10 10"/></svg>');
    assert.equal((await assertApprovedArtFiles(prop,root)).verifiedSvgLayers,1);
    await writeFile(filename,'<svg xmlns="http://www.w3.org/2000/svg"><image href="https://bad.example/a.png"/></svg>');
    await assert.rejects(assertApprovedArtFiles(prop,root),/Unsafe or missing actual vector art/);
    await rm(filename);
    await assert.rejects(assertApprovedArtFiles(prop,root),/ENOENT/);
  } finally {
    await rm(root,{recursive:true,force:true});
  }
});
