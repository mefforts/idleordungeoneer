// The actual workpieces must meet the Blender contact planes at both
// ends of a stroke and all the way across it, including after a rewind.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const THREE=require('three');
const image={naturalWidth:1024,naturalHeight:1024};
const app={THREE,campArt:{7:image},clamp:(n,a,b)=>Math.max(a,Math.min(n,b))};
vm.createContext(app);
for(const name of ['salvage-catalog','labor-artisan','labor-salvage']){
 const source=fs.readFileSync(path.join(__dirname,'../src',name+'.js'),'utf8');
 vm.runInContext(source,app,{filename:name+'.js'});
}
const catalog=vm.runInContext('D3_SALVAGE_CATALOG',app);
const vector=a=>new THREE.Vector3(...a);
function gap(group,id,point){
 let d=Infinity;
 const tri=new THREE.Triangle(),hit=new THREE.Vector3();
 for(const m of group.children)if(m.userData.pivot===id){
  const p=m.geometry.attributes.position;
  for(let i=0;i<p.count;i+=3){
   tri.a.fromBufferAttribute(p,i);
   tri.b.fromBufferAttribute(p,i+1);
   tri.c.fromBufferAttribute(p,i+2);
   d=Math.min(d,tri.closestPointToPoint(point,hit).distanceTo(point));
  }
 }
 return d;
}
const plans=[
 ['scavenge',.58,'relic',['scavenge','ancientScavenge','deepScavenge']],
 ['clean',.61,'shard',['relicClean','cleanAncient','garnetSearch','restoreEnchanted','sapphireSearch']],
 ['polish',.83,'vise',['polish','garnetCut','sapphireCut']]
];
let recipes=0,samples=0;
for(const [kind,yaw,id,keys] of plans)for(const key of keys){
 const c=catalog[kind].contact,part=c[id];
 assert.equal(c.referenceFrame,1+64*c.referencePhase);
 const group=app.laborSalvage(kind,key,yaw);
 const {guide,animate,ink}=group.userData;
 assert.equal(guide.userData.pivot,id);
 assert.equal(group.rotation.y,yaw);
 assert.equal(ink.image,image);
 let triangles=0,mapped=0;
 const pivot=name=>group.children.find(m=>m.userData.pivot===name);
 const sizes=new Map();
 for(const m of group.children){
  const geo=m.geometry,a=geo.attributes;
  assert.equal(geo.index,null);
  assert.equal(a.position.count%3,0);
  assert.equal(a.position.count,a.color.count);
  for(const attr of Object.values(a))assert(attr.array.every(Number.isFinite));
  if(m.material.map){
   assert.equal(m.material.map,ink);
   assert.equal(a.position.count,a.uv.count);
   assert(a.uv.array.every(x=>x>=0&&x<=1));
   mapped++;
  }
  triangles+=a.position.count/3;
  sizes.set(m,a.position.array);
 }
 assert(triangles>500&&triangles<14000&&mapped>=2);
 for(const j of kind==='clean'?[0,2]:[0]){
  const points=kind==='clean'?c.pointsUV.map(v=>[...v,0]):c.points;
  const a=vector(points[j]),b=vector(points[j+1]);
  for(let i=0;i<=16;i++){
   const at=a.clone().lerp(b,i/16);
   const err=gap(group,kind==='scavenge'?'frame':id,at);
   assert(err<.0001,key+' missed contact surface by '+err+' m');
   samples++;
  }
 }
 function sample(t){
  animate(t);
  group.updateMatrixWorld(true);
  return group.children.map(m=>{
   assert.equal(m.geometry.attributes.position.array,sizes.get(m));
   assert(m.matrixWorld.elements.every(Number.isFinite));
   if(m.userData.pivot===id){
    assert(m.position.equals(guide.position));
    assert(m.quaternion.equals(guide.quaternion));
   }
   return [m.visible,...m.matrixWorld.elements];
  });
 }
 const start=sample(0);
 const moving=sample(part.phases[1]);
 assert.notDeepEqual(start,moving);
 if(part.toPoint)assert(guide.position.distanceTo(vector(part.toPoint))<1e-6);
 if(kind==='clean'){
  sample(c.phases[1]);
  assert(!pivot('upper').visible&&pivot('lower').visible);
  sample(c.phases[3]);
  assert(!pivot('upper').visible&&!pivot('lower').visible);
 }
 for(let i=64;i>=0;i--)sample(i/64);
 assert.deepEqual(sample(part.phases[1]),moving);
 assert.deepEqual(sample(0),start);
 const end=sample(1);
 for(let i=0;i<end.length;i++){
  assert.equal(end[i][0],start[i][0]);
  for(let j=1;j<end[i].length;j++)assert(Math.abs(end[i][j]-start[i][j])<1e-7);
 }
 for(const m of group.children){m.geometry.dispose();m.material.dispose();}
 ink.dispose();
 recipes++;
}
console.log('Salvage workpieces',recipes,'recipes',samples,'contact samples');
