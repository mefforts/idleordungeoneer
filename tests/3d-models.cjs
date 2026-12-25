const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),THREE=require('three'),crypto=require('node:crypto');
const c={THREE,Math,Map,Set,console};vm.createContext(c);
for(const n of ['combat-3d','combat-models','combat-environment-3d'])vm.runInContext(fs.readFileSync('src/'+n+'.js','utf8'),c);
const result=vm.runInContext(`delve3D={geo:d3Geometries(),mats:new Map(),models:new Map(),shadowMat:new THREE.MeshBasicMaterial()};
const stats=[],scenery=[];for(let kind=0;kind<4;kind++){
 for(let i=0;i<9;i++){
  const r=i<6?0:i-5,v=i%6,a=d3Creature(kind,v,r,false),b=d3CachedCreature(kind,v,r,false),c=d3CachedCreature(kind,v,r,false);
  a.updateMatrixWorld(true);b.updateMatrixWorld(true);let p=[],count=0;for(const m of [a,b,c]){let n=0;m.traverse(o=>{if(o.isMesh){n++;if(o.geometry.attributes.position.array.some(x=>!Number.isFinite(x)))throw Error('Nonfinite mesh');}});p.push(n);}
  const box=new THREE.Box3().setFromObject(a,true),box2=new THREE.Box3().setFromObject(b,true);
  if(box.min.distanceTo(box2.min)>.001||box.max.distanceTo(box2.max)>.001)throw Error('Batch changes bounds');
  if(b.userData.body===c.userData.body||b.userData.limbs.some((x,i)=>x===c.userData.limbs[i]))throw Error('Shared animation instance');
  const am=[],cm=[];b.traverse(o=>{if(o.isMesh)am.push(o.geometry);});c.traverse(o=>{if(o.isMesh)cm.push(o.geometry);});if(am.some((g,j)=>g!==cm[j]))throw Error('Missing shared mesh cache');
  const signature=[];a.traverse(o=>{if(o.isMesh)signature.push([o.geometry.type,o.material.color.getHexString(),o.position.toArray(),o.scale.toArray()]);});stats.push({name:r?D3_BOSSES[kind][r-1]:D3_SPECIES[kind][v],signature:JSON.stringify(signature),raw:p[0],batched:p[1]});
 }
 for(let i=0;i<12;i++){const o={index:i,s:1,x:0},raw=d3Scenery(kind,o),a=d3CachedScenery(kind,o),b=d3CachedScenery(kind,o);if(!a.children.length||a.userData.name!==D3_ENV_NAMES[kind][i])throw Error('Missing scenery');
  raw.updateMatrixWorld(true);a.updateMatrixWorld(true);const bounds=new THREE.Box3().setFromObject(raw,true),batched=new THREE.Box3().setFromObject(a,true);if(bounds.min.distanceTo(batched.min)>.002||bounds.max.distanceTo(batched.max)>.002)throw Error('Scenery batch changes bounds '+kind+':'+i);
  const am=[],bm=[],sig=[];a.traverse(m=>{if(m.isMesh){am.push(m.geometry);if(m.geometry.attributes.position.array.some(x=>!Number.isFinite(x)))throw Error('Nonfinite scenery');sig.push([m.material.color.getHexString(),m.geometry.attributes.position.count]);}});b.traverse(m=>{if(m.isMesh)bm.push(m.geometry);});if(am.some((m,j)=>m!==bm[j]))throw Error('Scenery cache geometry should be reused');scenery.push([a.userData.name,JSON.stringify(sig)]);}

}
const wardrobe=[],weaponStudies=[];
for(const kit of ['',...Object.keys(D3_KITS)]){const a=d3Hero({equippedArmor:kit});let n=0;const sig=[];a.traverse(o=>{if(o.isMesh){n++;if(o.geometry.attributes.position.array.some(x=>!Number.isFinite(x)))throw Error('Nonfinite hero');sig.push([o.geometry.type,o.material.color.getHexString(),o.position.toArray(),o.scale.toArray()]);}});wardrobe.push(JSON.stringify(sig));if(n<30)throw Error('Missing armor geometry');}
for(const w of ['sword','greatsword','polearm','shield','bow','staff'])for(let tier=1;tier<=3;tier++){const a=d3Hero();d3EquipHero(a,w,tier);if(!a.userData.weapons.children.length)throw Error('Missing weapon');if(!!a.userData.offhand.children.length!==(w==='shield'))throw Error('Offhand mismatch');const sig=[];a.userData.weapons.traverse(o=>{if(o.isMesh)sig.push([o.geometry.type,o.material.color.getHexString(),o.position.toArray(),o.scale.toArray()]);});a.userData.offhand.traverse(o=>{if(o.isMesh)sig.push([o.geometry.type,o.material.color.getHexString(),o.position.toArray(),o.scale.toArray()]);});weaponStudies.push(JSON.stringify(sig));}
({stats,scenery,wardrobe,weaponStudies})`,c);
assert.equal(result.stats.length,36);assert.equal(new Set(result.stats.map(x=>x.name)).size,36);assert.equal(new Set(result.stats.map(x=>crypto.createHash('sha256').update(x.signature).digest('hex'))).size,36);assert.equal(result.scenery.length,48);assert.equal(new Set(result.scenery.map(x=>x[0])).size,48);assert.equal(new Set(result.scenery.map(x=>x[1])).size,48);
assert.equal(new Set(result.wardrobe).size,10);assert.equal(new Set(result.weaponStudies).size,18);assert.ok(result.stats.every(x=>x.batched<=x.raw));console.log('3D bestiary: 36 distinct species/boss models, 48 scenery variants, ten armor outfits and eighteen weapon studies; cache, geometry and batching checks passed');
