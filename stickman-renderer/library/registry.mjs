/**
 * One index for all reusable asset packs, independent of episode/video.
 * Do not resolve a semver range at render-time: stories pin exact versions.
 */
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {readFile as loadArtFile, realpath} from 'node:fs/promises';
import {relative as relativePath, isAbsolute} from 'node:path';
import {assertRigReady,resolveAsset,validateAssetPath,validateLibrary} from './schema-v1.mjs';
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


/**
 * Render-time art existence and safe SVG checks.
 * Library schema alone proves geometry/metadata, not that actual approved
 * source assets are present. Do not silently substitute placeholders.
 */
export async function assertApprovedArtFiles(asset, root=resolve(import.meta.dirname,'..')) {
  const files=[];
  if (asset.kind==='character') {
    assertRigReady(asset);
    files.push(...Object.values(asset.rig.layers).map(part=>part.file));
  } else if (['prop','effect'].includes(asset.kind)) {
    if (asset.status!=='approved') {
      throw new Error('Asset not approved: '+asset.id);
    }
    files.push(asset.file);
  } else {
    throw new Error('Asset is not an independently rigged/approved art component');
  }
  for(const relative of files) {
    // Regex and realpath containment are deliberately both checked:
    // filenames in a manifest are untrusted until validated.
    validateAssetPath(relative);
    const full=resolve(root,relative);
    const artRoot=await realpath(resolve(root,'art'));
    const resolved=await realpath(full);
    const within=relativePath(artRoot,resolved);
    if(isAbsolute(within) || within==='..' || within.startsWith('..'+(process.platform==='win32'?'\\':'/'))) {
      throw new Error('SVG source escapes the artwork root');
    }
    const svg=await loadArtFile(resolved,'utf8');
    if(!/^\s*<svg\b/.test(svg) ||
       !/(?:<path\b|<circle\b|<ellipse\b|<rect\b)/.test(svg) ||
       /<script\b|<foreignObject\b|<image\b|javascript:|data:|(?:href|src)\s*=\s*["']https?:\/\//i.test(svg)) {
      throw new Error('Unsafe or missing actual vector art: '+relative);
    }
  }
  return {assetId:asset.id,version:asset.version,verifiedSvgLayers:files.length};
}

export async function assertApprovedSceneFiles(scene,library,root=resolve(import.meta.dirname,'..')) {
  const summary=prepareScene(scene,library,{render:true});
  for(const instance of [...scene.actors,...scene.props]) {
    const asset=findAsset(library,instance.asset.assetId,instance.asset.version);
    await assertApprovedArtFiles(asset,root);
  }
  return summary;
}
