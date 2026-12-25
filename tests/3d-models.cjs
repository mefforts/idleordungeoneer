const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),THREE=require('three'),crypto=require('node:crypto');
const c={THREE,Math,Map,Set,console};vm.createContext(c);
for(const n of ['combat-3d','combat-models'])vm.runInContext(fs.readFileSync('src/'+n+'.js','utf8'),c);
const result=vm.runInContext(`delve3D={geo:d3Geometries(),mats:new Map(),models:new Map(),shadowMat:new THREE.MeshBasicMaterial()};
const stats=[];for(let kind=0;kind<4;kind++){
 for(let i=0;i<9;i++){
  const r=i<6?0:i-5,v=i%6,a=d3Creature(kind,v,r,false),b=d3CachedCreature(kind,v,r,false),c=d3CachedCreature(kind,v,r,false);
  a.updateMatrixWorld(true);b.updateMatrixWorld(true);let p=[],count=0;for(const m of [a,b,c]){let n=0;m.traverse(o=>{if(o.isMesh){n++;if(o.geometry.attributes.position.array.some(x=>!Number.isFinite(x)))throw Error('Nonfinite mesh');}});p.push(n);}
  const box=new THREE.Box3().setFromObject(a,true),box2=new THREE.Box3().setFromObject(b,true);
  if(box.min.distanceTo(box2.min)>.001||box.max.distanceTo(box2.max)>.001)throw Error('Batch changes bounds');
  if(b.userData.body===c.userData.body||b.userData.limbs.some((x,i)=>x===c.userData.limbs[i]))throw Error('Shared animation instance');
  const am=[],cm=[];b.traverse(o=>{if(o.isMesh)am.push(o.geometry);});c.traverse(o=>{if(o.isMesh)cm.push(o.geometry);});if(am.some((g,j)=>g!==cm[j]))throw Error('Missing shared mesh cache');
  const signature=[];a.traverse(o=>{if(o.isMesh)signature.push([o.geometry.type,o.material.color.getHexString(),o.position.toArray(),o.scale.toArray()]);});stats.push({name:r?D3_BOSSES[kind][r-1]:D3_SPECIES[kind][v],signature:JSON.stringify(signature),raw:p[0],batched:p[1]});
 }
 for(let i=0;i<8;i++){const o={index:i,s:1,x:0},a=d3CachedScenery(kind,o);if(!a.children.length)throw Error('Missing scenery');}
}
for(const w of ['sword','greatsword','polearm','shield','bow','staff']){const a=d3Hero();d3EquipHero(a,w);if(!a.userData.weapons.children.length)throw Error('Missing weapon');}
stats`,c);
assert.equal(result.length,36);assert.equal(new Set(result.map(x=>x.name)).size,36);assert.equal(new Set(result.map(x=>crypto.createHash('sha256').update(x.signature).digest('hex'))).size,36);
assert.ok(result.every(x=>x.batched<=x.raw));console.log('3D bestiary: 36 distinct species/boss models, 32 scenery variants, six weapon loadouts; cache, geometry and batching checks passed');
