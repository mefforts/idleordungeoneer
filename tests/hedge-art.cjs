// Apply the game camera to every real Walking Hedge vertex, both directions.
// A height offset on vertical rows can put the leaf tip into a safe gap even
// when all the ground roots are correctly seated.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const THREE=require('three'),vm=require('node:vm');
const read=f=>fs.readFileSync(path.join(__dirname,'../src',f+'.js'),'utf8');
const game={camX:0,camY:0,viewWidth:520,viewHeight:800,scene:'combat',enemies:[],themedEvents:[]};
let hidden=false;
const classes={contains(){return hidden;},add(){hidden=true;},remove(){}};
const d={zone:0,scene:new THREE.Scene(),renderer:{domElement:{classList:classes},shadowMap:{enabled:false},render(){}}};
const world=vm.createContext({
 THREE,game,d,canvas:{classList:classes},
 d3SculptureEnvironmentLight(){},d3ClearBladeTrail(){},d3ClearNativeImpacts(){}
});
const api=vm.runInContext([read('combat-3d'),read('themed-encounters'),read('travelling-mechanics'),
 read('mechanic-presentation'),read('themed-encounter-art'),'delve3D=d;',
 '({update:()=>d3RenderPaint(d,false),hide:hideDelve3D,z:DELVE_3D_Z,angle:DELVE_3D_ELEVATION,rule:WALKING_HEDGE})'].join('\n'),world);
assert.equal(api.rule.gap,100);assert.equal(api.rule.width,26);
api.update();assert.equal(d.scene.children.length,0);
let shared;
const point=new THREE.Vector3(),transform=new THREE.Matrix4();
function project(horizontal,at,gap){
 const row={horizontal,at,gap,gapWidth:api.rule.gap,width:api.rule.width};
 const event={type:'walkingHedge',age:0,hedge:{horizontal,waves:[{start:at,speed:245,gap,index:0}]}};
 game.themedEvents=[event];const old=JSON.stringify(game);api.update();assert.equal(JSON.stringify(game),old);
 const mesh=d.walkingHedge;
 if(!shared)shared=mesh;
 assert.equal(mesh,shared);assert.equal(d.scene.children.length,1);
 assert(mesh.visible&&mesh.isInstancedMesh&&mesh.count>0&&mesh.count<20);
 assert(!mesh.castShadow&&!mesh.receiveShadow);
 const positions=mesh.geometry.attributes.position;
 assert(mesh.geometry.index.count/3<=800);
 const covered=new Set();
 for(let j=0;j<mesh.count;j++){
  mesh.getMatrixAt(j,transform);assert(transform.determinant()>0);
  for(let k=0;k<positions.count;k++){
   point.fromBufferAttribute(positions,k).applyMatrix4(transform);
   const x=point.x,y=point.z/api.z,top=y-point.y*Math.cos(api.angle);
   const distance=(horizontal?x:top)-gap;
   assert(Number.isFinite(distance)&&Math.abs(distance)>=row.gapWidth/2-1e-4,
    'intrusion into safe gap at '+distance);
   assert(Math.abs((horizontal?y:x)-at)<=row.width/2,'root outside damage strip');
   assert((horizontal?top:x)-at<=row.width/2,'art ahead of advancing edge');
   if(Math.abs(distance)<row.gapWidth/2+1)covered.add(Math.sign(distance));
  }
 }
 assert.equal(covered.size,2);
 event.done=true;api.update();assert(!mesh.visible&&!mesh.count);
}
for(const h of [true,false])for(const gap of [-122,.25,86])for(const at of [-132,0,56.25])project(h,at,gap);
// Reuse one draw for multiple fronts, then cross a scene boundary.
const row=game.themedEvents[0];row.done=false;
row.hedge.waves.push({start:-214,speed:245,gap:0,index:1});
api.update();assert(shared.visible&&shared.count>10);assert.equal(d.scene.children.length,1);
for(const toggle of [v=>d.zone=v?2:0,v=>game.scene=v?'labor':'combat',v=>hidden=v]){
 toggle(true);api.update();assert(!shared.visible&&!shared.count);
 toggle(false);api.update();assert(shared.visible);assert.equal(d.walkingHedge,shared);
}
api.hide();assert(hidden&&!shared.visible);
api.update();assert(!shared.visible&&!shared.count);
hidden=false;api.update();assert(shared.visible);
game.viewHeight=20000;api.update();assert(!shared.visible&&!shared.count);
game.viewHeight=800;api.update();assert(shared.visible);
row.hedge.waves.forEach(w=>w.retired=true);api.update();assert(!shared.visible);
console.log('Walking Hedge projection, gap, bank depth, renderer reuse and scene transitions passed.');
