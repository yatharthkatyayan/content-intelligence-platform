/**
 * Shared library invariant checks for original stickman artwork.
 *
 * These constraints intentionally distinguish an approved composite reference
 * from an approved, individually articulated animated character. Failing closed
 * prevents moving a flat illustration from being sold as a rig.
 *
 * This module has NO network, browser, Remotion or paid GPU dependencies.
 */
export const SCHEMA_VERSION = 1;
export const KINDS = Object.freeze([
  'style', 'scene-reference', 'character', 'prop', 'effect', 'motion',
]);
export const STATES = Object.freeze([
  'draft', 'reference_only', 'approved',
]);
export const FORMATS = Object.freeze([
  'portrait', 'landscape', 'square',
]);
export const REQUIRED_CHARACTER_LAYERS = Object.freeze([
  'head', 'eyes', 'mouth', 'torso',
  'leftUpperArm', 'leftForearm', 'leftHand',
  'rightUpperArm', 'rightForearm', 'rightHand',
  'leftThigh', 'leftShin', 'leftFoot',
  'rightThigh', 'rightShin', 'rightFoot',
]);
export const RIG_JOINTS = Object.freeze([
  'root', 'neck', 'leftShoulder', 'leftElbow', 'leftWrist',
  'rightShoulder', 'rightElbow', 'rightWrist',
  'leftHip', 'leftKnee', 'leftAnkle',
  'rightHip', 'rightKnee', 'rightAnkle',
]);
const SVG_ASSET_PATH = /^art\/[a-zA-Z0-9/_-]+\.svg$/;
const REF_SOURCE_PATH = /^art\/[a-zA-Z0-9/_-]+\.svg\.zlib\.b64$/;
const IDENTIFIER = /^[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+$/;
const VERSION = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;
const HEX = /^#[0-9A-Fa-f]{6}$/;
const isObject = (value) => Boolean(value) && typeof value === 'object' &&
  !Array.isArray(value);
const error = (why) => { throw new Error('Stickman asset library: ' + why); };
const oneOf = (value, accepted, label) => {
  if (!accepted.includes(value)) error(label + ' unsupported: ' + String(value));
};
const textNonBlank = (value, label) => {
  if (typeof value !== 'string' || !value.trim()) error(label + ' missing');
};
const finite = (value, label) => {
  if (typeof value !== 'number' || !Number.isFinite(value)) {
    error(label + ' must be finite');
  }
};
const point = (value, label) => {
  if (!Array.isArray(value) || value.length !== 2) error(label+' must be a 2D point');
  for (const axis of value) finite(axis,label+' coordinate');
};
const positiveCanvas = (value, label) => {
  if (!isObject(value)) error(label+' missing');
  for (const side of ['width','height']) {
    if (!Number.isInteger(value[side]) || value[side] <= 0 || value[side] > 8192) {
      error(label+'.'+side+' invalid');
    }
  }
};

/** Only relative, checked-in SVG paths; never URLs, absolute paths or raster embeds. */
export function validateAssetPath(path, kind='svg') {
  const pattern = kind === 'reference' ? REF_SOURCE_PATH : SVG_ASSET_PATH;
  if (typeof path !== 'string' || !pattern.test(path) ||
      path.includes('//') || path.includes('..')) {
    error('unsafe ' + kind + ' asset path: ' + String(path));
  }
  return path;
}

function validateRig(rig, name) {
  if (!isObject(rig)) error(name+' approved character requires a rig');
  if (rig.topology !== 'humanoid2d-v1') error(name+' unknown topology');
  positiveCanvas(rig.viewBox,name+' viewBox');
  if (!isObject(rig.layers) || !isObject(rig.joints)) {
    error(name+' missing layer/joint dictionaries');
  }
  for (const key of REQUIRED_CHARACTER_LAYERS) {
    const layer = rig.layers[key];
    if (!isObject(layer)) error(name+' required layer '+key+' absent');
    validateAssetPath(layer.file);
    if (!Number.isInteger(layer.drawOrder)) error(name+' layer '+key+' drawOrder missing');
    point(layer.pivot,name+' layer '+key+' pivot');
    if (!RIG_JOINTS.includes(layer.attachTo)) {
      error(name+' layer '+key+' unknown joint '+String(layer.attachTo));
    }
  }
  const paths = REQUIRED_CHARACTER_LAYERS.map(k=>rig.layers[k].file);
  if (new Set(paths).size !== paths.length) {
    error(name+' repeated flattened path across required character layers');
  }
  for (const key of RIG_JOINTS) {
    const joint=rig.joints[key];
    if (!isObject(joint)) error(name+' missing joint '+key);
    point(joint.position,name+' joint '+key);
    if (key === 'root') {
      if (joint.parent !== null) error(name+' root parent must be null');
    } else if (!RIG_JOINTS.includes(joint.parent) || joint.parent === key) {
      error(name+' invalid parent for joint '+key);
    }
  }
  for (const key of RIG_JOINTS) {
    const seen = new Set([key]);
    let parent = rig.joints[key].parent;
    while (parent !== null) {
      if (seen.has(parent)) error(name+' cyclic joints');
      seen.add(parent);
      parent=rig.joints[parent].parent;
    }
  }
  if (!Array.isArray(rig.expressions) ||
      !['neutral','panic','happy'].every(x=>rig.expressions.includes(x))) {
    error(name+' missing core expression art');
  }
  if (!Array.isArray(rig.poses) ||
      !['idle','run','reach','turn'].every(x=>rig.poses.includes(x))) {
    error(name+' missing reusable core poses');
  }
}

/** Throws for malformed or misleading packs. Must be run before scene resolution. */
export function validateLibrary(library) {
  if (!isObject(library) || library.schemaVersion !== SCHEMA_VERSION) {
    error('unknown manifest schema version');
  }
  textNonBlank(library.libraryId,'libraryId');
  if (!IDENTIFIER.test(library.libraryId)) error('invalid library id');
  if (!VERSION.test(library.libraryVersion || '')) error('invalid library version');
  if (!Array.isArray(library.assets) || !library.assets.length) error('empty assets');
  const keys = new Set();
  for (const asset of library.assets) {
    if (!isObject(asset) || !IDENTIFIER.test(asset.id||'')) error('invalid asset id');
    if (!VERSION.test(asset.version||'')) error('invalid asset version for '+asset.id);
    oneOf(asset.kind,KINDS,asset.id+' kind');
    oneOf(asset.status,STATES,asset.id+' status');
    textNonBlank(asset.license,asset.id+' license');
    textNonBlank(asset.provenance,asset.id+' provenance');
    const key=asset.id+'@'+asset.version;
    if (keys.has(key)) error('duplicate asset '+key);
    keys.add(key);
    if (asset.kind === 'scene-reference') {
      validateAssetPath(asset.file,'reference');
      if (asset.status !== 'reference_only' || asset.poseRigComplete !== false) {
        error(key+' composite scene cannot claim to be a rig');
      }
    }
    if (asset.kind === 'style') {
      if (asset.status !== 'approved') error(key+' draft style cannot be channel default');
      if (!isObject(asset.palette)) error(key+' missing palette');
      for (const col of ['background','ink']) {
        if (!HEX.test(asset.palette[col] || '')) error(key+' invalid '+col+' color');
      }
      if (!Array.isArray(asset.formats) ||
          !FORMATS.every(format=>asset.formats.includes(format))) {
        error(key+' style needs portable 9:16, 16:9 and square layout');
      }
    }
    if (asset.kind === 'character') {
      if (asset.status === 'approved') {
        if (asset.poseRigComplete !== true) error(key+' approved character without complete rig');
        validateRig(asset.rig,key);
      } else if (asset.poseRigComplete !== false) {
        error(key+' unapproved character cannot claim complete rig');
      }
    }
    if (['prop','effect'].includes(asset.kind) && asset.status === 'approved') {
      validateAssetPath(asset.file);
      if (!isObject(asset.sockets)) error(key+' approved prop/effect missing sockets');
      for (const [name,location] of Object.entries(asset.sockets)) {
        if (!/^[a-z][A-Za-z0-9]*$/.test(name)) error(key+' unsafe socket '+name);
        point(location,key+' socket '+name);
      }
    }
  }
  return Object.freeze({
    schemaVersion:library.schemaVersion,
    count:keys.size,
    keys:[...keys],
  });
}

export function resolveAsset(library, id, version) {
  validateLibrary(library);
  const found=library.assets.find(item=>item.id===id && item.version===version);
  if (!found) error('unknown pinned asset '+id+'@'+version);
  return found;
}

export function assertRigReady(asset) {
  if (!isObject(asset) || asset.kind !== 'character' ||
      asset.status !== 'approved' || asset.poseRigComplete !== true) {
    error('character not ready for animation: '+String(asset?.id));
  }
  validateRig(asset.rig,asset.id+'@'+asset.version);
  return asset;
}
