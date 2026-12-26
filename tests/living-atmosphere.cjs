const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const THREE=require('three');
const source=fs.readFileSync('src/combat-environment-3d.js','utf8');
const env={THREE,Math,Float32Array,game:{camX:0,camY:0,frame:0,player:{x:0,y:0}},DELVE_3D_Z:1.866,reducedMotion:()=>false};
vm.createContext(env);vm.runInContext(source,env);
const samples=(x,z,w,h,q)=>vm.runInContext(`d3AirCells(${x},${z},${w},${h},${q})`,env);
for(const q of [0,1,2])for(const viewport of [[320,844],[844,390],[1440,900]]){
 const a=samples(-410,205,...viewport,q);assert.ok(a.length<=[36,64,96][q]);
 assert.equal(new Set(a.map(p=>p.id)).size,a.length);
 const b=samples(-407,206,...viewport,q);
 assert.deepEqual(JSON.parse(JSON.stringify(a)),JSON.parse(JSON.stringify(b)),'Positions shift with camera');
 const c=samples(-250,205,...viewport,q),m=new Map(a.map(p=>[p.id,p]));
 for(const p of c)if(m.has(p.id))for(const key of ['x','z','seed','variation','type'])assert.equal(p[key],m.get(p.id)[key]);
 for(const k of [0,1,2,3])for(const p of a)for(const t of [0,.2,6,37,600]){
  env.seed=p;const v=vm.runInContext(`d3AirParticle(seed,${k},3,${t})`,env);
  assert.ok(Object.values(v).every(Number.isFinite));assert.ok(v.opacity>=0&&v.opacity<.36&&v.size<=9&&v.y>=0);
 }
}
env.d={scene:new THREE.Scene(),renderer:{domElement:{width:390}},gpuQuality:1};
for(let k=0;k<4;k++){
 vm.runInContext(`d3SetupAtmosphere(d,${k},2);d3UpdateAtmosphere(d,390,844)`,env);
 assert.equal(env.d.scene.children.length,1,'Leaked prior biome atmosphere');
 assert.ok(env.d.air.geometry.drawRange.count<=64);
 assert.equal(env.d.air.material.depthWrite,false);
 assert.equal(env.d.air.material.depthTest,true);
 for(const a of Object.values(env.d.air.geometry.attributes))assert.ok(a.array.every(Number.isFinite));
}
console.log('Stable world anchors, four biome motion profiles, bounded GPU budget and no atmospheric depth writes verified.');
