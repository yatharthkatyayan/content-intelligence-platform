/**
 * Generic story-independent scene definitions for reusable SVG/Remotion actors.
 * The scene expresses "what happens"; an asset pack expresses "how it looks".
 *
 * A draft scene may reference draft rigs for planning, but assertSceneRenderable
 * enforces the exact validated approved art before producing any animation.
 */
import {FORMATS,resolveAsset,assertRigReady,validateLibrary} from './schema-v1.mjs';

const ERROR_PREFIX = 'Stickman scene: ';
const fail = (reason) => { throw new Error(ERROR_PREFIX + reason); };
const OBJ = x => Boolean(x) && typeof x === 'object' && !Array.isArray(x);
const ID = /^[a-z][a-z0-9-]*(\.[a-z0-9-]+)+$/;
const VERSION = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;
const refCheck = ref => {
  if (!OBJ(ref) || !ID.test(ref.assetId||'') || !VERSION.test(ref.version||'')) {
    fail('asset must use a stable assetId and pinned semantic version');
  }
};
const number = (n,label) => {
  if (typeof n !== 'number' || !Number.isFinite(n)) fail(label+' must be finite');
};
const frac=(n,label)=>{number(n,label);if(n<0||n>1) fail(label+' outside normalized 0..1');};
const assetFrom=(library,ref,kind)=>{
  refCheck(ref);
  const asset=resolveAsset(library,ref.assetId,ref.version);
  if (asset.kind!==kind) fail(ref.assetId+' is not a '+kind);
  return asset;
};
export const CANVASES = Object.freeze({
  portrait:Object.freeze({width:1080,height:1920}),
  landscape:Object.freeze({width:1920,height:1080}),
  square:Object.freeze({width:1080,height:1080}),
});
export function resolveNormalizedPosition(position, format) {
  if (!FORMATS.includes(format)) fail('unsupported format');
  if (!OBJ(position)) fail('position missing');
  frac(position.x,'position x');
  frac(position.y,'position y');
  const {width,height}=CANVASES[format];
  return {x:Math.round(width*position.x),y:Math.round(height*position.y)};
}

export function validateScene(scene,library) {
  validateLibrary(library);
  if (!OBJ(scene) || scene.sceneSchemaVersion!==1) fail('scene schema must be V1');
  if (!ID.test(scene.sceneId||'')) fail('invalid sceneId');
  if (typeof scene.storyId!=='string' || !scene.storyId.trim()) fail('storyId missing');
  if (!FORMATS.includes(scene.format)) fail('unsupported format');
  const style=assetFrom(library,scene.style,'style');
  if (style.status!=='approved' || !style.formats.includes(scene.format)) fail('style not supported for format');
  if (!Array.isArray(scene.actors) || scene.actors.length===0) fail('scene must include actors');
  if (!Array.isArray(scene.props)) fail('props must be an array');
  const objectIds=new Set();
  const refs=[];
  for (const object of [...scene.actors,...scene.props]) {
    if (!OBJ(object) || typeof object.instanceId!=='string' ||
        !/^[a-z][a-z0-9-]*$/.test(object.instanceId)) {
      fail('invalid instance ID');
    }
    if (objectIds.has(object.instanceId)) fail('duplicated instanceId '+object.instanceId);
    objectIds.add(object.instanceId);
    if (!OBJ(object.position)) fail('missing instance position');
    resolveNormalizedPosition(object.position,scene.format);
    number(object.scale,'object scale');
    if(object.scale<=0||object.scale>5) fail('object scale out of bounds');
    if(object.rotationDeg!==undefined) {
      number(object.rotationDeg,'rotationDeg');
      if(Math.abs(object.rotationDeg)>360) fail('rotation outside -360..360');
    }
    if(!Number.isInteger(object.zIndex)||Math.abs(object.zIndex)>1000){
      fail('invalid zIndex');
    }
    refs.push(object.asset);
  }
  for (const actor of scene.actors) {
    const asset=assetFrom(library,actor.asset,'character');
    if (typeof actor.pose!=='string'||!actor.pose||typeof actor.expression!=='string'||!actor.expression) {
      fail('character pose/expression missing');
    }
    if (!OBJ(actor.flip)|| typeof actor.flip.x!=='boolean') {
      fail('character mirrored flag missing');
    }
    if (!asset) fail('missing character');
  }
  for(const prop of scene.props) assetFrom(library,prop.asset,'prop');
  return {sceneId:scene.sceneId,format:scene.format,
    actorCount:scene.actors.length,propCount:scene.props.length,
    output:CANVASES[scene.format]};
}

/** Block rendering for draft, reference-only, wrong-pose or missing-parts art. */
export function assertSceneRenderable(scene,library) {
  const summary=validateScene(scene,library);
  for(const actor of scene.actors) {
    const asset=assertRigReady(assetFrom(library,actor.asset,'character'));
    if(!asset.rig.poses.includes(actor.pose)) fail('unsupported pose '+actor.pose);
    if(!asset.rig.expressions.includes(actor.expression)) fail('unsupported expression '+actor.expression);
  }
  for(const prop of scene.props) {
    const asset=assetFrom(library,prop.asset,'prop');
    if(asset.status!=='approved') fail('prop art not approved '+asset.id);
  }
  return summary;
}
