/**
 * Deterministic free system-font binding for @resvg/resvg-js.
 *
 * A font-family on SVG text is NOT proof of actual text rasterization:
 * the V0.2 Windows preview silently omitted ALL comic labels. Explicitly
 * load a known open-source system font, fail closed if absent and require
 * a glyph-presence pixel regression test. No font data is copied to GitHub.
 */
import {existsSync} from 'node:fs';
import {Resvg} from '@resvg/resvg-js';

export const FONT_CANDIDATES=Object.freeze([
  '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
  '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
  '/usr/local/share/fonts/DejaVuSans-Bold.ttf',
]);

export function resolvedFontFile(){
  const path=FONT_CANDIDATES.find(candidate=>existsSync(candidate));
  if(!path){
    throw new Error('SVG typography blocked: local open-source DejaVu font unavailable; '+
      'install fonts-dejavu-core; do not produce invisible-label artwork');
  }
  return path;
}

export function resvgArtOptions(width){
  if(!Number.isInteger(width)||width<64||width>4096){
    throw new Error('Invalid fixed art render width');
  }
  return {
    fitTo:{mode:'width',value:width},
    font:{fontFiles:[resolvedFontFile()],
      loadSystemFonts:false,defaultFontFamily:'DejaVu Sans'},
  };
}

export function renderVectorArt(svg,width) {
  return new Resvg(svg,resvgArtOptions(width)).render();
}

/** Count dark rendered pixels in a known isolated text-only patch. */
export function assertComicTextGlyphs(){
  const width=360,height=110;
  const glyphTest='<svg xmlns="http://www.w3.org/2000/svg" '+
    'width="360" height="110" viewBox="0 0 360 110">'+
    '<rect width="360" height="110" fill="#ffffff"/>'+
    '<text x="16" y="80" font-family="DejaVu Sans" font-size="76" '+
    'font-weight="900" fill="#18181A">RUN!</text></svg>';
  const surface=renderVectorArt(glyphTest,width);
  const pixels=surface.pixels;
  if(!(pixels instanceof Uint8Array) ||
     pixels.length!==width*height*4){
    throw new Error('Cannot independently verify vector-text pixels');
  }
  let dark=0;
  for(let y=10;y<height-5;y++){
    for(let x=12;x<350;x++){
      const i=(y*width+x)*4;
      if(pixels[i]<100&&pixels[i+1]<100&&pixels[i+2]<100&&pixels[i+3]>240)dark++;
    }
  }
  if(dark<1100)throw new Error('SVG typography visibly missing: RUN! glyphs did not render');
  return {fontSource:'FREE_LOCAL_SYSTEM_DEJAVU',glyphInkPixels:dark,fontFileResolved:true};
}
