/** Original premium, editable vector master for the Film01 mirror-trap still.
 * Fixed 1080x1920 scene; no reference PNG embedding, no video, no text.
 */
import {createHash} from 'node:crypto';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {renderVectorArt} from '../../art-fonts.mjs';
const W=1080,H=1920;
export const STILL={svg:'stickman-film01-premium-reference-still-v1.svg',png:'stickman-film01-premium-reference-still-v1.png'};
const sha=s=>createHash('sha256').update(s).digest('hex');
const path=(d,fill,attrs='')=>'<path d="'+d+'" fill="'+fill+'" '+attrs+'/>';
const line=(d,c,w=4,o=1)=>path(d,'none','stroke="'+c+'" stroke-width="'+w+'" opacity="'+o+'" stroke-linecap="round" stroke-linejoin="round"');
const circle=(cx,cy,r,fill,attrs='')=>'<circle cx="'+cx+'" cy="'+cy+'" r="'+r+'" fill="'+fill+'" '+attrs+'/>';
const ell=(cx,cy,rx,ry,fill,attrs='')=>'<ellipse cx="'+cx+'" cy="'+cy+'" rx="'+rx+'" ry="'+ry+'" fill="'+fill+'" '+attrs+'/>';
const rect=(x,y,w,h,fill,attrs='')=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+fill+'" '+attrs+'/>';
const defs=[
'<defs>',
'<linearGradient id="wall" x2=".9" y2=".4"><stop stop-color="#754b30"/><stop offset=".27" stop-color="#48312d"/><stop offset=".58" stop-color="#1c2234"/><stop offset="1" stop-color="#09132b"/></linearGradient>',
'<radialGradient id="warm" cx=".04" cy=".14" r=".85"><stop stop-color="#ffd190" stop-opacity=".70"/><stop offset=".27" stop-color="#ed9a51" stop-opacity=".19"/><stop offset="1" stop-color="#ae6f4a" stop-opacity="0"/></radialGradient>',
'<radialGradient id="cold" cx=".84" cy=".18" r=".82"><stop stop-color="#7293fc" stop-opacity=".24"/><stop offset="1" stop-color="#1c3057" stop-opacity="0"/></radialGradient>',
'<radialGradient id="head" cx=".33" cy=".25" r=".9"><stop stop-color="#3e3c55"/><stop offset=".32" stop-color="#28283f"/><stop offset=".74" stop-color="#12182e"/><stop offset="1" stop-color="#070e1e"/></radialGradient>',
'<radialGradient id="headReflect" cx=".33" cy=".19" r=".95"><stop stop-color="#373a52"/><stop offset=".36" stop-color="#25283f"/><stop offset="1" stop-color="#090f23"/></radialGradient>',
'<linearGradient id="hoodie" x1=".05" y1=".05" x2=".9" y2=".9"><stop stop-color="#66546d"/><stop offset=".24" stop-color="#41394e"/><stop offset=".6" stop-color="#2b2946"/><stop offset="1" stop-color="#151b30"/></linearGradient>',
'<linearGradient id="sleeve" x1="0" x2=".96" y2=".9"><stop stop-color="#73637e"/><stop offset=".25" stop-color="#4f4766"/><stop offset=".6" stop-color="#282f50"/><stop offset="1" stop-color="#171b31"/></linearGradient>',
'<linearGradient id="reflectionHood" x1="0" x2="1" y2=".8"><stop stop-color="#3b4161"/><stop offset=".4" stop-color="#444262"/><stop offset="1" stop-color="#1b2541"/></linearGradient>',
'<linearGradient id="mirror" x1="0" x2="1" y2="1"><stop stop-color="#0c1329"/><stop offset=".5" stop-color="#1c2745"/><stop offset="1" stop-color="#0c1228"/></linearGradient>',
'<linearGradient id="edge" x1="0" x2="1"><stop stop-color="#8a6b67"/><stop offset=".14" stop-color="#11162b"/><stop offset=".65" stop-color="#5772ae"/><stop offset=".97" stop-color="#15182c"/></linearGradient>',
'<linearGradient id="sink" x1="0" x2=".9" y2="1"><stop stop-color="#f5ded0"/><stop offset=".32" stop-color="#cbc1bf"/><stop offset=".6" stop-color="#9995a4"/><stop offset="1" stop-color="#4d4b61"/></linearGradient>',
'<linearGradient id="steel" x1="0" x2="1"><stop stop-color="#101622"/><stop offset=".24" stop-color="#64758d"/><stop offset=".52" stop-color="#182033"/><stop offset=".8" stop-color="#4f607a"/><stop offset="1" stop-color="#0b111d"/></linearGradient>',
'<filter id="blur"><feGaussianBlur stdDeviation="25"/></filter>',
'<clipPath id="glass"><path d="M510 6 L1035 6 L1035 1220 L505 1205Z"/></clipPath>',
'</defs>'
].join('');
function set(){
 let s=rect(0,0,W,H,'url(#wall)')+rect(0,0,W,H,'url(#warm)')+rect(0,0,W,H,'url(#cold)')+
 line('M157 0V998 M397 0V1160','#a77756',6,.35)+
 path('M0 251 L263 225L269 245L0 292Z','#322421')+
 ell(24,175,133,185,'#f5a958','opacity=".35" filter="url(#blur)"')+
 '<g data-prop="lamp">'+rect(53,-16,8,116,'#211b20')+
 path('M-31 76Q24 19 96 84L115 159Q38 178 -24 146Z','url(#steel)','stroke="#1c1b23" stroke-width="5"')+
 ell(30,148,74,23,'#ffe3ae')+'</g>'+
 // towel / painting / interior plant
 rect(303,160,115,248,'#1f1a27','stroke="#4b3537" stroke-width="12" transform="rotate(-9 303 160)"')+
 path('M337 346Q341 248 393 222L359 366Z','#454742','opacity=".54"')+
 path('M61 415Q81 524 10 664L-1 630L35 436Z','#877472','stroke="#2d242e" stroke-width="3"')+
 line('M75 424L39 576','#a9958c',5,.4);
 for(let i=0;i<13;i++){const x=80+i*11,y=264+Math.sin(i*2.22)*47;
 s+=line('M120 345Q'+x+' '+y+' '+(x+7)+' '+(y-87),'#2c3827',6,.45)+
 ell(x,y,16+(i%4)*2,24,'#2d412d','transform="rotate('+(i*36)+' '+x+' '+y+')" opacity=".45"');}
 return s;
}
function reflectedActor(){
 return '<g data-rig="reflection" data-part="actor">'+
 // head/shoulder hierarchy can receive independent timelines later
 path('M584 813Q625 736 704 712L879 689Q1007 713 1043 845L1090 1223H546Z','url(#reflectionHood)','stroke="#161b33" stroke-width="16"')+
 path('M643 756Q675 675 766 709L812 754L897 683Q973 706 992 781L872 831L788 854Z','#343653','stroke="#20243d" stroke-width="12"')+
 path('M668 827L739 853L752 1218L635 1201Z','#1a2340','opacity=".56"')+
 line('M765 855L756 1038','#b5b0c7',5,.61)+line('M889 845L897 1030','#a9afcb',5,.58)+
 line('M824 859V1218','#121a30',9,.74)+
 path('M960 825Q1058 838 1078 970L1087 1220L981 1192Q985 1011 918 926Z','url(#sleeve)','stroke="#161b33" stroke-width="13"')+
 line('M986 859Q1025 890 1035 950','#8190bc',7,.35)+
 // raised forearm, fist tucked near chin
 '<g data-part="reflection-forearm">'+
 path('M674 782Q620 850 585 991L550 1080Q551 1134 600 1134Q651 1111 677 1046L723 908Z','url(#sleeve)','stroke="#13192b" stroke-width="15"')+
 line('M565 1079Q601 1110 641 1083','#a2a0b7',9,.53)+
 path('M678 785Q650 779 648 752L668 718Q684 694 711 691L744 723L727 764Z','#111726','stroke="#090f1d" stroke-width="9"')+
 line('M664 749Q701 730 729 749','#515b77',5,.42)+'</g>'+
 '<g data-part="reflection-head">'+
 circle(800,518,159,'url(#headReflect)','stroke="#10152b" stroke-width="7"')+
 line('M724 373Q815 330 899 392','#7597ff',11,.81)+
 line('M902 399Q969 457 954 530','#708fff',9,.68)+
 line('M677 419Q702 376 729 374','#eda66f',5,.60)+
 ell(755,417,86,30,'#a8a4c0','transform="rotate(-27 755 417)" opacity=".11"')+
 // expression: one narrowed white eye, one raised and sinister smirk
 path('M666 562L737 583L733 605Q700 641 688 609Z','#fff1e9','stroke="#10172b" stroke-width="4"')+
 path('M763 579L883 521L871 581Q840 626 793 613Z','#fff5ed','stroke="#0c1326" stroke-width="5"')+
 line('M652 550L735 566','#cebdc7',5,.90)+line('M758 557L886 501','#c9c0df',5,.92)+
 line('M736 655Q783 677 837 624','#d3c9d8',5,.83)+
 '</g></g>';
}
function hero(){
 return '<g data-rig="protagonist" data-part="actor">'+
 // legs are in full perspective and mostly sink occluded
 path('M0 1260L345 1286L397 1920H0Z','#171723','stroke="#0d0e1c" stroke-width="8"')+
 path('M100 1390L286 1421L306 1920L204 1920Z','#393349','opacity=".35"')+
 // dimensional hoodie and hood with cloth panels
 path('M36 685Q73 599 174 557Q307 562 404 715L451 1156Q447 1322 337 1439L25 1401L-45 1224Z','url(#hoodie)','stroke="#171426" stroke-width="15"')+
 path('M43 670Q92 562 182 559Q277 586 361 694Q265 676 231 727Q143 757 57 737Z','#30263f','stroke="#171426" stroke-width="12"')+
 path('M0 849Q130 822 228 816Q261 936 255 1069L275 1276Q213 1363 107 1412L0 1355Z','#221d33','opacity=".61"')+
 line('M8 1001Q105 953 206 1013Q243 1082 217 1165','#806f8e',8,.40)+
 line('M3 1053Q103 1007 195 1040','#13182b',14,.77)+
 path('M25 1247Q111 1229 193 1299L176 1385L35 1383Z','#342a43','stroke="#1a1727" stroke-width="8"')+
 line('M22 1335Q145 1291 264 1341','#84728d',8,.44)+
 // pink-lined hood and visible fold grooves
 path('M36 660Q133 577 266 622Q341 651 387 711Q324 689 281 722L94 758L13 726Z','url(#sleeve)','stroke="#1b1729" stroke-width="12"')+
 line('M56 655Q185 624 302 680','#b68a94',8,.46)+line('M51 707Q130 734 196 705','#1b1829',13,.90)+
 // structural sleeve + cuff + exposed forearm ending on sink
 '<g data-part="hero-supporting-arm">'+
 path('M336 736Q428 727 453 855L479 1098Q493 1169 542 1293L478 1322Q434 1248 417 1166L353 961Z','url(#sleeve)','stroke="#111220" stroke-width="16"')+
 path('M360 811Q413 833 433 970L448 1089Q408 972 379 943Z','#a19cba','opacity=".19"')+
 path('M407 1053Q464 1046 489 1096L490 1168Q459 1194 418 1165Z','#38334c','stroke="#111525" stroke-width="10"')+
 line('M419 1129Q461 1143 486 1118','#aa99b1',9,.53)+
 path('M459 1156L494 1143L547 1345Q533 1407 491 1398Z','#111b2c','stroke="#0b0f1d" stroke-width="12"')+
 path('M484 1348Q511 1303 553 1319Q594 1306 623 1345Q643 1371 615 1390Q553 1422 495 1405Z','#161c2b','stroke="#0a101c" stroke-width="9"')+
 line('M521 1336Q572 1320 608 1351','#51576e',6,.65)+
 '</g>'+
 // head in very strong foreground perspective
 '<g data-part="hero-head">'+
 circle(317,468,192,'url(#head)','stroke="#050b19" stroke-width="8"')+
 line('M165 417Q192 305 310 281','#fbc08b',6,.79)+
 line('M353 282Q497 311 508 451','#6c91ff',11,.92)+
 line('M511 454Q499 533 458 581','#6489fe',7,.75)+
 ell(243,351,106,40,'#a8a3bf','transform="rotate(-35 243 351)" opacity=".15"')+
 path('M438 445L515 516L482 495L459 477Z','#14182b')+
 line('M453 461L505 501','#e1ced7',6,.88)+
 path('M482 509Q476 544 461 566Q439 588 426 560Q423 535 444 500L465 491Z','#fff2e9','stroke="#101529" stroke-width="4"')+
 line('M410 603Q435 600 452 618','#e2c8d0',5,.89)+
 '</g></g>';
}
function sink(){
 return '<g data-prop="sink" data-layer="foreground">'+
 path('M0 1424L1080 1401V1920H0Z','#241d2a')+
 path('M0 1401L1080 1377L1080 1529L0 1511Z','url(#sink)','stroke="#4a3e48" stroke-width="12"')+
 path('M268 1337Q434 1315 688 1334L1080 1337V1483Q820 1498 577 1451L290 1433Z','url(#sink)','stroke="#645668" stroke-width="12"')+
 path('M356 1363Q590 1329 896 1356L968 1393Q807 1443 537 1423L352 1403Z','#393244','stroke="#988993" stroke-width="7"')+
 ell(724,1390,191,20,'#090f1f','opacity=".59"')+
 rect(491,1572,459,301,'#1b1a27','rx="12"')+
 line('M564 1679L899 1677','#686981',11,.57)+
 // three convincing metal faucets on porcelain
 rect(766,1267,49,119,'url(#steel)','rx="7"')+
 path('M740 1273L820 1272L822 1296L753 1300Z','url(#steel)','stroke="#0c1422" stroke-width="7"')+
 rect(602,1282,34,104,'url(#steel)','rx="6"')+
 rect(922,1279,36,106,'url(#steel)','rx="6"')+
 rect(902,1232,78,23,'url(#steel)','rx="9"')+
 rect(912,1142,95,104,'#181c2c','rx="11" stroke="#525971" stroke-width="5"')+
 rect(935,1116,17,28,'#313b59','rx="3"')+
 rect(1037,1122,43,141,'#2f2937','rx="9"')+
 '</g>';
}
function glassGrain(){
 let n=41821, s='<g data-layer="condensation" opacity=".56">';
 const random=()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296;};
 for(let i=0;i<380;i++){
  const x=(512+random()*519).toFixed(1),y=(12+random()*1160).toFixed(1);
  const r=(.35+random()*1.65).toFixed(1);
  s+=ell(x,y,r,r,'#a3bcdf','opacity="'+(.06+random()*.37).toFixed(2)+'"');
 }
 for(let i=0;i<17;i++){const x=(525+random()*490).toFixed(1),y=(38+random()*800).toFixed(1);
 s+=line('M'+x+' '+y+'q-2 37 0 78','#adbcd6',1.3,.08+random()*.12);}
 return s+'</g>';
}
export function premiumReferenceStillSVG(){
 const out='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">'+defs+
 set()+
 '<g data-object="rectangular-mirror">'+
 rect(475,-33,599,1265,'url(#edge)','stroke="#080d1e" stroke-width="19"')+
 '<g clip-path="url(#glass)">'+rect(496,0,559,1233,'url(#mirror)')+
 rect(879,222,127,724,'#0e182d','opacity=".68"')+
 rect(737,171,109,589,'#0c1428','opacity=".48"')+
 line('M513 3V1176','#8fa0b9',5,.19)+
 reflectedActor()+rect(490,0,567,1230,'url(#cold)','opacity=".41"')+glassGrain()+'</g></g>'+
 hero()+sink()+
 // after-lighting layer: soft amber key and vivid blue glass edge
 ell(120,536,165,502,'#fbaa6b','opacity=".06" filter="url(#blur)"')+
 ell(1024,751,74,451,'#617cf7','opacity=".13" filter="url(#blur)"')+
 line('M503 8L501 1186','#d0aab0',5,.34)+
 line('M1039 8V1186','#85a0ff',5,.45)+
 ell(1093,1695,170,219,'#142222','opacity=".5" filter="url(#blur)"')+
 '</svg>';
 if(/<(?:image|text|foreignObject|script|use)\b/i.test(out))throw new Error('Embedded raster/text/script prohibited');
 if(!out.includes('data-rig="protagonist"')||!out.includes('data-rig="reflection"'))throw new Error('Missing original rig groups');
 return out;
}
const dir=resolve(process.env.STICKMAN_OUTPUT_DIR||'./generated/images');
export async function inspectPremiumReferenceStill(){
 const s=await readFile(join(dir,STILL.svg),'utf8'),b=await readFile(join(dir,STILL.png));
 if(s!==premiumReferenceStillSVG())throw new Error('Still source does not match deterministic model');
 if(b.subarray(0,8).toString('hex')!=='89504e470d0a1a0a'||b.readUInt32BE(16)!==W||b.readUInt32BE(20)!==H)throw new Error('Native vector PNG invalid');
 return {svgFile:'generated/images/'+STILL.svg,pngFile:'generated/images/'+STILL.png,
 width:W,height:H,svgSha256:sha(Buffer.from(s)),pngSha256:sha(b),
 pngBytes:b.length,svgBytes:Buffer.byteLength(s),renderer:'ORIGINAL_PREMIUM_SVG_STILL_RESVG',
 sourceImageEmbedded:false,onScreenText:false,videoRendered:false,artApproved:false,productionReady:false};
}
export async function renderPremiumReferenceStill(){
 await mkdir(dir,{recursive:true});
 try{return {status:'ALREADY_PRESENT',...await inspectPremiumReferenceStill()};}
 catch(e){if(e?.code!=='ENOENT')throw e;}
 const s=premiumReferenceStillSVG(),b=Buffer.from(renderVectorArt(s,1080).asPng());
 if(b.length<18000||b.readUInt32BE(16)!==W||b.readUInt32BE(20)!==H)throw new Error('Premium still raster failed');
 await writeFile(join(dir,STILL.svg),s,{flag:'wx'});
 await writeFile(join(dir,STILL.png),b,{flag:'wx'});
 return {status:'RENDERED',...await inspectPremiumReferenceStill()};
}
export function previewPremiumReferenceStill(){
 const b=Buffer.from(renderVectorArt(premiumReferenceStillSVG(),270).asPng());
 if(b.length>180000)throw new Error('Still thumb is too large');
 return {filmId:'original.stickman.mirror-took-my-life.01',width:270,height:480,mimeType:'image/png',
 previewBase64:b.toString('base64'),videoRendered:false,productionReady:false,artApproved:false};
}
