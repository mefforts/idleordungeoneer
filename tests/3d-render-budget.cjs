const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const env={Math,document:{hidden:false}};vm.createContext(env);vm.runInContext(fs.readFileSync('src/combat-3d.js','utf8'),env);
const result=vm.runInContext(`
 const sizes=[];
 for(const q of [0,1,2])for(const [w,h,dpr] of [[390,844,3],[1366,936,1],[2560,1440,2],[320,500,1]]){
  const [x,y]=d3RenderSize(w,h,dpr,q);sizes.push({q,w,h,x,y,pixels:x*y,cap:D3_RENDER_BUDGETS[q].pixels,ratio:x/y/(w/h)});
 }
 const d={gpuQuality:2,gpuFrameMs:16.7,gpuSlowSince:0,gpuFastSince:0,lastFrameTime:1};
 let t=1;
 for(let i=0;i<90;i++){t+=65;d3UpdateBudget(d,t,false);}
 const low=d.gpuQuality;
 for(let i=0;i<150;i++){t+=65;d3UpdateBudget(d,t,true);}
 const paused=d.gpuQuality;
 for(let i=0;i<900;i++){t+=16.7;d3UpdateBudget(d,t,false);}
 ({sizes,low,paused,recovery:d.gpuQuality})
`,env);
for(const s of result.sizes){assert.ok(s.pixels<=s.cap&&s.x<=2048&&s.y<=2048);assert.ok(Math.abs(s.ratio-1)<.02);}
assert.equal(result.low,0);assert.equal(result.paused,0);assert.equal(result.recovery,2);
console.log('Adaptive render budget: resolution caps, sustained-load downshift, pause immunity and gradual recovery passed.',JSON.stringify(result));

// A six-layer wall in front of a combatant should still transmit half its light.
// Native closed shells need one transparent pass. Keep the shared paint hooks,
// the opaque material and its contact shadow intact for the next clear frame.
const THREE=require('three');
env.THREE=THREE;
vm.runInContext('delve3D={shadowMat:new THREE.MeshBasicMaterial()}',env);
const wall=new THREE.Group(),slab=new THREE.BoxGeometry(),ink=new THREE.MeshStandardMaterial({side:THREE.DoubleSide});
wall.userData.sculptureLandmark='mausoleum';
ink.onBeforeCompile=()=>{};ink.customProgramCacheKey=()=>'painted';
for(let i=0;i<6;i++)wall.add(new THREE.Mesh(slab,ink));
const contact=new THREE.Mesh(slab,ink);
contact.userData.nativeContact=true;wall.add(contact);
env.d3FadeScenery(wall,true);
const layers=wall.userData.faded;
assert.equal(layers.length,6);assert.equal(contact.material,ink);
let transmission=1;
for(const {o,fade} of layers){
 assert.equal(o.material,fade);assert(fade.transparent&&!fade.depthWrite&&fade.opacity>0);
 assert.equal(fade.side,THREE.FrontSide);assert.equal(fade.onBeforeCompile,ink.onBeforeCompile);
 assert.equal(fade.customProgramCacheKey,ink.customProgramCacheKey);
 transmission*=1-fade.opacity;
}
assert(transmission>=.5);
env.d3FadeScenery(wall,false);
assert(wall.children.every(o=>o.material===ink));
assert.equal(ink.side,THREE.DoubleSide);assert.equal(ink.opacity,1);
env.d3FadeScenery(wall,true);
assert.equal(wall.userData.faded,layers);
console.log('Six-layer native occlusion, material reuse and restoration passed.',transmission);

// An overhanging bough leaves the trunk solid until the actor moves behind it.
// Keep both faces of the painted leaves visible and restore the shared ink.
const oak=new THREE.Group(),bough=new THREE.Group(),leaf=new THREE.Mesh(slab,ink),trunk=new THREE.Mesh(slab,ink);
oak.userData={nativeTree:true,sculptureLandmark:'ancient_oak'};
bough.name='Canopy';bough.add(leaf);oak.add(bough,trunk);
env.d3FadeScenery(oak,true);
const crown=leaf.material;
assert.equal(crown.opacity,.076);assert.equal(crown.side,THREE.DoubleSide);
assert.equal(trunk.material,ink);assert.equal(oak.userData.occlusionMode,'canopy');
oak.userData.occlusionTrunk=true;
env.d3FadeScenery(oak,true);
assert.equal(leaf.material,crown);assert.equal(trunk.material.opacity,.105);
assert.equal(oak.userData.occlusionMode,'all');
oak.userData.occlusionTrunk=false;
env.d3FadeScenery(oak,true);
assert.equal(leaf.material,crown);assert.equal(trunk.material,ink);
env.d3FadeScenery(oak,false);
assert.equal(leaf.material,ink);assert.equal(trunk.material,ink);
console.log('Grove canopy and trunk sightlines passed.');

// One slow shader compilation is very different from sustained device load.
const profile=vm.runInContext(`(()=>{
 const q={gpuQuality:2,gpuFrameMs:16.7,gpuSlowSince:0,gpuFastSince:0,lastFrameTime:1};
 let time=1;
 const sample=(count,delta)=>{for(let i=0;i<count;i++)d3UpdateBudget(q,time+=delta,false)};
 sample(1,280);sample(1,1800);sample(120,16.7);
 const afterCompilation=q.gpuQuality;
 sample(70,60);
 const reserve=!!q.reserveScale,stressed=d3RenderSize(390,844,3,q.gpuQuality,reserve);
 sample(150,16.7);
 return {afterCompilation,reserve,stressed,restored:!q.reserveScale,
  sizes:[0,1,2].map(k=>d3RenderSize(390,844,3,k))};
})()`,env);
assert.equal(profile.afterCompilation,2);assert(profile.reserve&&profile.restored);
assert.equal(profile.stressed[0],319);
for(const [i,n] of [380,480,620].entries())assert(profile.sizes[i][0]>=n);
console.log('Phone resolution and sustained-load reserve',JSON.stringify(profile));
