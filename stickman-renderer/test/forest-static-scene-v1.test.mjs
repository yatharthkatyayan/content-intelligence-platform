import test from 'node:test';
import assert from 'node:assert/strict';
import {verifySceneLayout} from '../forest-static-scene-v1.mjs';

test('one calibrated world camera exactly reconstructs ten immutable placements',()=>{
 const W=1672,H=941,fx=(W/2)/Math.tan(55*Math.PI/360);
 const instances=[];
 for(let i=0;i<10;i++){
  const z=3+i*3,u=100+i*110,v=130+i*39,w=150,h=200;
  const nb=[0,0,300,400], sx=w/300,sy=h/400;
  instances.push({
    id:'placement_'+i,asset:'master_'+(i%7),depth:z,
    visualBoxPx:[u,v,w,h],
    originalNativeBounds:nb,imageAffineAtView:[sx,sy,u,v],
    world:{x:((u+w/2)-W/2)*z/fx,y:-((v+h/2)-H/2)*z/fx,
      z,width:w*z/fx,height:h*z/fx}
  });
 }
 const good={
  propsImmutable:true,worldPropCount:10,referenceSize:[W,H],
  openingCamera:{horizontalFovDegrees:55,position:[0,0,0],
    orientationDegrees:{yaw:0,pitch:0,roll:0},fxPixels:fx},
  worldProps:instances
 };
 const result=verifySceneLayout(good);
 assert.equal(result.immutableProps,10);
 assert.equal(result.masterCount,7);
 assert.equal(result.ok,true);
 assert.throws(()=>verifySceneLayout({...good,worldProps:instances.slice(0,9)}),/ten immutable props/);
 assert.throws(()=>verifySceneLayout({...good,openingCamera:{
   ...good.openingCamera,horizontalFovDegrees:67}}),/initial camera model/);
 assert.throws(()=>verifySceneLayout({...good,worldProps:[
   {...instances[0],world:{...instances[0].world,x:300}},...instances.slice(1)
 ]}),/back-projection mismatch/);
 assert.throws(()=>verifySceneLayout({...good,worldProps:[
   {...instances[0],imageAffineAtView:[10,1,0,0]},...instances.slice(1)
 ]}),/opening visible box/);
});
