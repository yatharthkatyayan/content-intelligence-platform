import {readFileSync, mkdirSync, writeFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {inflateSync} from 'node:zlib';

// Transparent provenance: this SVG is a deterministic vector trace of the
// user-approved ChatGPT-generated RUN! reference. It has not yet been rigged.
const root = resolve(import.meta.dirname, '..');
const raw = readFileSync(join(root,'art','run-approved.svg.zlib.b64'),'utf8').trim();
const svg = inflateSync(Buffer.from(raw,'base64')).toString('utf8');
if (!svg.startsWith('<svg ') || !svg.includes('id="ink"') || !svg.endsWith('</svg>')) {
  throw new Error('Invalid or changed approved SVG reference payload');
}
const dest=join(root,'public');
mkdirSync(dest,{recursive:true});
writeFileSync(join(dest,'run-approved.svg'),svg,{flag:'w'});
console.log('materialized approved vector RUN! reference:',svg.length,'bytes');
