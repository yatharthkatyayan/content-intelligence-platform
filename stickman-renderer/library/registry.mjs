/**
 * One index for all reusable asset packs, independent of episode/video.
 * Do not resolve a semver range at render-time: stories pin exact versions.
 */
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {assertRigReady,resolveAsset,validateLibrary} from './schema-v1.mjs';
import {assertSceneRenderable,validateScene} from './scenes.mjs';

export const MANIFEST_FILE=resolve(import.meta.dirname,'manifest-v1.json');

export async function loadLibrary() {
  const manifest=JSON.parse(await readFile(MANIFEST_FILE,'utf8'));
  validateLibrary(manifest);
  return manifest;
}

export function findAsset(library,id,version) {
  return resolveAsset(library,id,version);
}

export function requireApprovedRig(library,id,version) {
  return assertRigReady(resolveAsset(library,id,version));
}

/** Validate drafts for planning, then enforce strict approval before export. */
export function prepareScene(scene,library,{render=false}={}) {
  return render
    ? assertSceneRenderable(scene,library)
    : validateScene(scene,library);
}
