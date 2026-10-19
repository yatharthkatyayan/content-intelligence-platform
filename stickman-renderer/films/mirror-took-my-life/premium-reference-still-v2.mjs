/**
 * Film01 PREMIUM V2 still - vector-led art pass. Reference pixels never embedded.
 * Native resvg base is enhanced by the local Python media-worker compositor.
 * One frame only, versioned immutable artifacts, no video.
 */
import {createHash} from 'node:crypto';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {resolve,join} from 'node:path';
import {renderVectorArt} from '../../art-fonts.mjs';
import {premiumReferenceStillSVG} from './premium-reference-still-v1.mjs';

export const V2={
  svg:'stickman-film01-premium-reference-still-v2.svg',
  base:'stickman-film01-premium-reference-still-v2-base.png',
  width:1080,height:1920
};
const sha=b=>createHash('sha256').update(b).digest('hex');
const dir=resolve(process.env.STICKMAN_OUTPUT_DIR||'./generated/images');
const path=(d,fill,attr='')=>'<path d="'+d+'" fill="'+fill+'" '+attr+'/>';
const stroke=(d,color,w=3,opacity=.4)=>path(d,'none','stroke="'+color+'" stroke-width="'+w+'" opacity="'+opacity+'" stroke-linecap="round" stroke-linejoin="round"');
const ellipse=(x,y,rx,ry,fill,attr='')=>'<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'" fill="'+fill+'" '+attr+'/>';
const defs=[
'<radialGradient id="v2-head-sculpt" cx="31%" cy="22%" r="79%">',
'<stop offset="0" stop-color="#444052" stop-opacity=".63"/>',
'<stop offset=".43" stop-color="#342d41" stop-opacity=".17"/>',
'<stop offset=".84" stop-color="#03091d" stop-opacity=".04"/>',
'<stop offset="1" stop-color="#010614" stop-opacity=".64"/></radialGradient>',
'<radialGradient id="v2-blue-shape" cx="78%" cy="30%" r="78%">',
'<stop stop-color="#5773d3" stop-opacity=".32"/><stop offset=".43" stop-color="#303b7f" stop-opacity=".09"/>',
'<stop offset="1" stop-color="#030714" stop-opacity=".02"/></radialGradient>',
'<linearGradient id="v2-fold-warm" x1="0%" y1="0%" x2="100%" y2="68%">',
'<stop stop-color="#b7a0b6" stop-opacity=".50"/><stop offset=".27" stop-color="#5c475c" stop-opacity=".27"/>',
'<stop offset=".64" stop-color="#251d37" stop-opacity=".48"/><stop offset="1" stop-color="#050b23" stop-opacity=".76"/></linearGradient>',
'<linearGradient id="v2-fabric-edge" x1="0%" y1="0%" x2="100%" y2="70%">',
'<stop stop-color="#a58ca7" stop-opacity=".6"/><stop offset=".28" stop-color="#4b425c" stop-opacity=".1"/>',
'<stop offset=".73" stop-color="#252744" stop-opacity=".74"/><stop offset="1" stop-color="#111325" stop-opacity=".79"/></linearGradient>',
'<linearGradient id="v2-reflect-coat" x1="0%" y1="0%" x2="94%" y2="82%">',
'<stop stop-color="#8590bc" stop-opacity=".47"/><stop offset=".27" stop-color="#3c3654" stop-opacity=".38"/>',
'<stop offset=".66" stop-color="#111c39" stop-opacity=".28"/><stop offset="1" stop-color="#060e22" stop-opacity=".70"/></linearGradient>',
'<radialGradient id="v2-lamp-halo" cx="2%" cy="8%" r="68%">',
'<stop stop-color="#ffd79c" stop-opacity=".43"/><stop offset=".24" stop-color="#eaa36f" stop-opacity=".15"/>',
'<stop offset="1" stop-color="#b86c46" stop-opacity="0"/></radialGradient>',
'<radialGradient id="v2-glass-halo" cx="70%" cy="28%" r="78%">',
'<stop stop-color="#698aff" stop-opacity=".13"/><stop offset=".65" stop-color="#3040a1" stop-opacity=".07"/>',
'<stop offset="1" stop-color="#111932" stop-opacity="0"/></radialGradient>',
'<linearGradient id="v2-porcelain" x1="0%" y1="0%" x2="98%" y2="96%">',
'<stop stop-color="#fff0e1" stop-opacity=".67"/><stop offset=".23" stop-color="#d5d2dd" stop-opacity=".18"/>',
'<stop offset=".60" stop-color="#7a7896" stop-opacity=".22"/><stop offset="1" stop-color="#100d1d" stop-opacity=".31"/></linearGradient>',
'<clipPath id="v2-reflect-glass"><path d="M510 6H1035V1220L505 1205Z"/></clipPath>',
'<filter id="v2-shadow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>',
'<filter id="v2-smoke" x="-70%" y="-70%" width="240%" height="240%"><feGaussianBlur stdDeviation="45"/></filter>'
].join('');
function frontGarment(){
 return '<g data-material="hero-woven-heavy-cotton" opacity=".92">'+
 // built from anatomically motivated broad light volumes, not random lines
 path('M20 811Q111 763 246 757L278 832Q220 937 259 1092Q198 1002 173 1043Q126 982 5 1001Z','url(#v2-fold-warm)','opacity=".55"')+
 path('M0 913Q79 861 170 902L223 965Q126 928 9 1026Z','#111523','opacity=".53"')+
 path('M18 1088Q126 1000 221 1129Q194 1096 141 1163Q70 1136 0 1192Z','url(#v2-fabric-edge)','opacity=".43"')+
 path('M8 1277Q125 1187 248 1262Q177 1221 121 1335Q89 1360 10 1376Z','url(#v2-fold-warm)','opacity=".64"')+
 // knitted hood rim and actual projected volume to cast shadow
 path('M40 659Q133 560 265 624L359 708Q267 642 180 679Q111 702 38 728Z','url(#v2-fold-warm)','opacity=".57"')+
 path('M49 710Q173 749 277 675Q235 753 99 766Z','#0b0e20','opacity=".79"')+
 stroke('M58 659Q176 598 306 680','#c6a4ae',3,.38)+
 stroke('M85 681Q181 632 274 673','#f2ccba',2,.25)+
 stroke('M77 761Q151 790 244 737','#0d1020',8,.59)+
 stroke('M40 982Q117 946 170 990','#e2b6a5',3,.21)+
 stroke('M15 1131Q127 1061 186 1135','#c5abc0',3,.22)+
 stroke('M29 1308Q110 1241 203 1325','#c8adb7',3,.21)+
 // seams, jacket structure and pocket seam
 stroke('M177 804Q202 916 207 1042','#100e23',6,.44)+
 stroke('M179 798Q198 914 206 1012','#ab93ae',2,.23)+
 path('M-2 1077Q107 1028 181 1096L191 1218Q113 1182 6 1245Z','#201c31','opacity=".39"')+
 stroke('M7 1097Q97 1060 161 1113L171 1220','#a69bb5',2,.44)+
 // sleeve form not just a cylindrical flat block
 path('M348 759Q417 743 445 848L451 960Q398 885 364 931Z','url(#v2-fold-warm)','opacity=".57"')+
 path('M387 986Q448 957 462 1068L477 1133Q456 1090 420 1082Z','#111328','opacity=".48"')+
 path('M420 1092Q441 1057 482 1096L493 1131Q454 1133 424 1149Z','url(#v2-fold-warm)','opacity=".79"')+
 stroke('M423 1114Q456 1099 476 1123','#e4c0bf',2,.37)+
 stroke('M436 1156Q474 1173 490 1146','#0d1020',7,.58)+
 // fine regular stitched hem with physical perspective
 '<g stroke="#a28ca8" stroke-width="1.6" opacity=".25">'+
 Array.from({length:19},(_,i)=>stroke('M'+(14+i*12)+' '+(1371-Math.round(18*Math.sin((i/18)*Math.PI)))+'l3 5','#e3baba',1.1,.56)).join('')+
 '</g></g>';
}
function reflectionGarment(){
 return '<g data-material="reflect-woven-heavy-cotton" opacity=".93">'+
 path('M643 780Q725 744 776 825Q814 852 878 818Q946 761 995 804L1011 880Q928 832 860 908L757 924L674 835Z','url(#v2-reflect-coat)','opacity=".67"')+
 path('M716 861Q747 910 747 1034L708 1150Q718 972 674 932Z','#17203a','opacity=".68"')+
 path('M901 862Q940 814 978 851L1010 1070Q938 1014 934 925Z','url(#v2-reflect-coat)','opacity=".55"')+
 stroke('M709 819Q799 878 901 809','#acb0d4',3,.27)+
 stroke('M665 860Q680 927 668 992','#818cae',3,.31)+
 stroke('M898 881Q937 928 960 995','#bac2f2',2,.27)+
 stroke('M688 1050Q725 1028 751 1051','#8a91ac',2,.32)+
 stroke('M910 1034Q945 1004 974 1038','#8495c4',2,.24)+
 path('M580 1048Q629 1084 673 1050Q665 1130 610 1140Q567 1136 554 1093Z','url(#v2-reflect-coat)','opacity=".70"')+
 stroke('M561 1083Q605 1115 649 1082','#ced3e8',2,.42)+
 '</g>';
}
function materialProps(){
 return '<g data-material="brushed-metal-ceramic-and-atmosphere">'+
 // counter corner and basin specular light, thin instead of hard broad outlines
 path('M302 1345Q495 1333 697 1346L1080 1346L1080 1408Q877 1358 624 1392L334 1379Z','url(#v2-porcelain)','opacity=".45"')+
 stroke('M338 1350Q594 1328 903 1358','#fff0e8',3,.34)+
 stroke('M35 1483Q237 1473 446 1487','#d9bbab',4,.25)+
 '<g opacity=".39">'+
 stroke('M773 1277V1378','#f6ebde',3,.62)+
 stroke('M811 1275V1381','#a5b9e3',2,.74)+
 stroke('M604 1292L603 1375','#dfe3e9',2,.64)+
 stroke('M939 1291L937 1376','#c8c6f1',2,.64)+'</g>'+
 path('M916 1141Q929 1119 944 1120Q944 1163 977 1145L1002 1229L925 1240Z','#20243b','opacity=".40"')+
 stroke('M1029 1171l27 0','#f7c09e',2,.47)+
 '<g opacity=".16" filter="url(#v2-smoke)">'+
 ellipse(80,1031,143,456,'#ffab62')+
 ellipse(1052,1072,113,420,'#6b8eff')+
 '</g></g>';
}
function roomDetails(){
 let s='<g data-material="room-and-glass-air">'+
 '<rect x="0" y="0" width="1080" height="1920" fill="url(#v2-lamp-halo)" opacity=".65"/>'+
 '<rect x="0" y="0" width="1080" height="1920" fill="url(#v2-glass-halo)" opacity=".85"/>'+
 '<g clip-path="url(#v2-reflect-glass)" opacity=".33">'+
 stroke('M575 40Q565 212 579 434','#a2aed9',1.2,.35)+
 stroke('M962 61Q952 200 955 357','#c5c8e9',1.1,.23)+
 '</g></g>';
 return s;
}
function headFinishes(){
 return '<g data-material="hero-matte-graphite-ceramic" opacity=".84">'+
 ellipse(314,465,189,189,'url(#v2-head-sculpt)')+
 path('M170 412Q180 309 282 287Q224 340 190 431Z','#f9a56b','opacity=".08"')+
 path('M439 324Q494 387 503 452Q492 514 466 552Q494 475 480 412Z','#7597ff','opacity=".12"')+
 '</g>';
}
export function premiumReferenceStillV2SVG(){
 let s=premiumReferenceStillSVG();
 s=s.replace('</defs>',defs+'</defs>');
 // source actor rig identities remain v1; v2 shot-specific material and shading passes
 s=s.replace('<g data-part="reflection-head">',reflectionGarment()+'<g data-part="reflection-head">');
 s=s.replace('<g data-part="hero-head">',frontGarment()+'<g data-part="hero-head">');
 // head finishing must not cover the essential acting eyes: insert behind the iris features
 const heroBase='<circle cx="317" cy="468" r="192" fill="url(#head)" stroke="#050b19" stroke-width="8"/>';
 s=s.replace(heroBase,heroBase+headFinishes());
 s=s.replace('<g data-prop="sink" data-layer="foreground">', '<g data-prop="sink" data-layer="foreground">');
 s=s.replace('</svg>',materialProps()+roomDetails()+'</svg>');
 // Smaller double proportions with matching mirror plane
 s=s.replace('data-rig="reflection" data-part="actor">','data-rig="reflection" data-part="actor" transform="translate(108 88) scale(.86)">');
 // Preserve face readability, avoid a pasted sphere on top of eyes
 s=s.replace('<g data-part="hero-head">', '<g data-part="hero-head">');
 // Source includes only standard SVG elements: vector still, no outside asset or text.
 if(/<(?:image|text|script|foreignObject|use)\b/i.test(s))throw new Error('External pixels/text prohibited');
 if(!s.includes('data-material="hero-woven-heavy-cotton"')||!s.includes('data-rig="reflection"'))throw new Error('Missing actor/material layers');
 return s;
}
export async function inspectV2Base(){
 const svg=await readFile(join(dir,V2.svg),'utf8');
 const base=await readFile(join(dir,V2.base));
 if(svg!==premiumReferenceStillV2SVG())throw new Error('V2 source hash/version mismatch');
 if(base.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||base.readUInt32BE(16)!==1080||base.readUInt32BE(20)!==1920)throw new Error('V2 1080x1920 raster invalid');
 return {svgFile:'generated/images/'+V2.svg,baseFile:'generated/images/'+V2.base,
  svgSha256:sha(Buffer.from(svg)),baseSha256:sha(base),width:1080,height:1920,
  svgBytes:Buffer.byteLength(svg),baseBytes:base.length,renderer:'RESVG_ORIGINAL_V2_MATERIAL_BASE',
  referenceImageEmbedded:false,videoRendered:false};
}
export async function renderV2Base(){
 await mkdir(dir,{recursive:true});
 try{return {status:'ALREADY_PRESENT',...await inspectV2Base()};}
 catch(e){if(e?.code!=='ENOENT')throw e;}
 const svg=premiumReferenceStillV2SVG();
 const png=Buffer.from(renderVectorArt(svg,1080).asPng());
 if(png.length<25000||png.readUInt32BE(16)!==1080||png.readUInt32BE(20)!==1920)throw new Error('Invalid v2 resvg base render');
 await writeFile(join(dir,V2.svg),svg,{flag:'wx'});
 await writeFile(join(dir,V2.base),png,{flag:'wx'});
 return {status:'RENDERED',...await inspectV2Base()};
}
