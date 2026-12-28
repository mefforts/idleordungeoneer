// Test rank ownership and shader composition without a GPU. The browser
// fixture also exercises both native vertex layouts and both lighting rigs.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const THREE=require('three');
const source=id=>fs.readFileSync(path.join(__dirname,'../src',id+'.js'),'utf8');
const between=(id,start,end)=>{
 const s=source(id);
 const a=s.indexOf('function '+start+'('),b=s.indexOf('function '+end+'(',a+1);
 assert(a>=0&&b>a);
 return s.slice(a,b);
};
const data={weaponType:'sword',unlockedWeapons:['sword'],weapon:9,
 styles:{melee:{tier:1,weapon:0},magic:{tier:1,weapon:2},ranged:{tier:2,weapon:1}}};
const app={THREE,data,DELVE_3D_Z:1/Math.sin(.18*Math.PI),styleForWeapon:id=>id==='bow'?'ranged':id==='staff'?'magic':'melee',
 TIER_LIMITS:{1:{weapon:3},2:{weapon:10}},delve3D:{groundUniforms:{}}};
vm.createContext(app);
vm.runInContext(between('combat-environment-3d','d3CoherentLightGLSL','d3GroundCast'),app);
vm.runInContext(between('combat-sculpture','d3SculptureActorLight','d3SculptureHero'),app);
vm.runInContext(source('weapon-inlay'),app);
const rank=app.d3InlayRank,glow=app.d3InlayReturn;
assert.equal(rank('sword',1),0);
data.styles.melee.weapon=1;
assert.equal(rank('sword',1),1);
assert.equal(rank('sword',1,true),0);
assert.equal(rank('sword',2),0);
assert.equal(rank('staff',1),0);
data.weaponType='staff';
assert.equal(rank('staff',1),0);
data.unlockedWeapons.push('staff','bow','shield');
assert.equal(rank('staff',1),2);
data.weaponType='shield';
assert.equal(rank('shield',1),1);
data.styles.melee={tier:2,weapon:0};
assert.equal(rank('shield',2),0);
data.weaponType='bow';
assert.equal(rank('bow',2),1);
for(const value of [-1,.8,Infinity,NaN,null,'2']){
 data.styles.ranged.weapon=value;assert.equal(rank('bow',2),0);
}
const guard={caught:1,spent:-1,chargedUntil:3.2};
assert.equal(glow(null,1),0);
assert.equal(glow(guard,1.2),0);
guard.spent=1.5;
assert.equal(glow(guard,1.49),0);
assert.equal(glow(guard,1.5),1);
assert(Math.abs(glow(guard,1.68)-.5)<1e-6);
assert.equal(glow(guard,1.87),0);
assert.equal(glow({...guard,spent:4},4),0);
assert.equal(glow({...guard,caught:-1},1.5),0);

const eligible={
 longsword:['Silver','Iron'],greatsword:['Blackiron'],glaive:['Blackiron'],
 shield:['Blackiron','Silver'],staff:['Soulglass • fractured observatory deep glacial crystal','Soulglass • fractured observatory luminous facet'],
 bow:['Bow • aged walnut laminated heartwood','Bow • weathered horn lamination']
};
const finishes=new Set([...Object.values(eligible).flat(),'amber','soul','Brass','Bow • waxed flax string','Darkleather','Soulglass • seated fractured star rivet']);
let count=0,previous=null;
for(const combat of [false,true]){
 const actor={},slots=new Set();
 for(const [slot,names] of Object.entries(eligible))for(const name of finishes){
  const mat=new THREE.MeshStandardMaterial({name,color:0xa79689,metalness:.41,roughness:.47});
  app.d3SculptureActorLight(mat,combat,true,{value:new THREE.Vector2()});
  const old=mat.customProgramCacheKey(),color=mat.color.clone(),before=mat.onBeforeCompile;
  app.d3InlayMaterial(mat,slot,actor);
  if(!names.includes(name)){
   assert.equal(mat.onBeforeCompile,before);
   assert.equal(mat.customProgramCacheKey(),old);mat.dispose();continue;
  }
  const key=mat.customProgramCacheKey(),version=mat.version;
  assert.notEqual(key,old);
  app.d3InlayMaterial(mat,slot,actor);
  assert.equal(mat.version,version);
  const {vertexShader,fragmentShader}=THREE.ShaderLib.standard;
  const shader={uniforms:{},vertexShader,fragmentShader};
  mat.onBeforeCompile(shader);
  assert.equal(shader.uniforms.inlayPower,actor.inlay);
  assert.equal((shader.vertexShader.match(/varying vec3 vInlay;/g)||[]).length,1);
  assert(shader.vertexShader.indexOf('vec3 forgePoint=position')<shader.vertexShader.indexOf('#include <skinning_vertex>'));
  assert(shader.vertexShader.includes('vec3 forgePoint=position'));
  assert(shader.fragmentShader.includes('totalEmissiveRadiance+=mask'));
  assert(shader.fragmentShader.includes(combat?'bgPaintSurface':'contourEdge'));
  assert(mat.color.equals(color)&&mat.roughness===.47&&mat.metalness===.41);
  app.d3InlayShow({userData:actor},2,.5);
  assert.deepEqual(actor.inlay.value.toArray(),[2,.5]);
  app.d3InlayShow({userData:actor},0,1);
  assert.deepEqual(actor.inlay.value.toArray(),[0,0]);
  assert.equal(mat.customProgramCacheKey(),key);assert.equal(mat.version,version);
  slots.add(slot);count++;mat.dispose();
 }
 assert.equal(slots.size,6);assert.notEqual(actor.inlay,previous);previous=actor.inlay;
}
assert.equal(count,20);
console.log('Split leaf',count,'materials across field and portrait lighting');
