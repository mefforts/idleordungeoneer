const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),THREE=require('three');
const frames=Array.from({length:4},(_,i)=>({cx:i*10,cy:i*30,rot:Math.PI*.5*i,flip:i%2?1:-1}));
const ctx={THREE,DELVE_3D_Z:1/Math.sin(.18*Math.PI),game:{camX:0,camY:0},
 zoneNumber:()=>4,zoneStage:()=>20,environmentGroundFrames:()=>frames};
vm.createContext(ctx);vm.runInContext(fs.readFileSync('src/combat-environment-3d.js','utf8'),ctx);
vm.runInContext('const delve3D={groundUniforms:d3GroveGroundUniforms(),scene:new THREE.Scene()}',ctx);
const d=vm.runInContext('delve3D',ctx),u=d.groundUniforms,z=ctx.DELVE_3D_Z;
u.groveMoss.value=new THREE.Texture();
const counts=[],visible=()=>d.scene.children.filter(m=>m.visible);
function refresh(stage,enabled=true){
 ctx.d3UpdateGroundSites(d,3,stage,390,844,enabled);
 ctx.d3RiftCourt(d,enabled,stage);
}
for(const stage of [1,3,2,1,2,3]){
 const old=d.riftCourt?.[stage];
 refresh(stage);
 assert.equal(visible().length,1);
 const m=visible()[0],g=m.geometry;
 if(old)assert.equal(m,old);
 assert(m.isInstancedMesh&&m.count===4&&m.receiveShadow&&!m.castShadow);
 assert.equal(m.material.map,u.groveMoss.value);
 assert.equal(m.material.side,THREE.DoubleSide);
 assert(!m.material.transparent&&m.material.depthTest&&m.material.depthWrite);
 for(const a of Object.values(g.attributes))assert(a.array.every(Number.isFinite));
 const p=g.attributes.position,flip=g.attributes.riftFlip;
 g.computeBoundingBox();const box=g.boundingBox;
 assert(box.min.y>-.81&&box.max.y<.17,'floor/contact clearance');
 assert(g.index.array.every(i=>i<p.count));
 const triangles=g.index.count/3;
 assert(triangles<=6200&&triangles>250);
 for(let i=0;i<g.index.count;i+=3){
  const vertices=[0,1,2].map(k=>new THREE.Vector3().fromBufferAttribute(p,g.index.getX(i+k)));
  // Every triangle stays fully outside the open 114 x 120 centre.
  assert([1,-1].some(s=>vertices.every(v=>v.x*s>57)||vertices.every(v=>v.z*s>60)),'crowded court');
  const [a,b,c]=vertices;
  assert(b.sub(a).cross(c.sub(a)).y>0,'underside or zero-area triangle');
 }
 counts[stage-1]=triangles;
 const version=m.instanceMatrix.version,mirrorVersion=flip.version;
 refresh(stage);
 assert.equal(m.instanceMatrix.version,version,'stationary instances uploaded again');
 assert.equal(flip.version,mirrorVersion);
 for(let i=0;i<4;i++){
  const f=frames[i],map=new THREE.Matrix4();m.getMatrixAt(i,map);
  assert(map.determinant()>0);
  assert.equal(flip.getX(i),f.flip);
  const v=new THREE.Vector3(29*flip.getX(i),0,61).applyMatrix4(map);
  const x=f.cx+29*f.flip*Math.cos(f.rot)-61*Math.sin(f.rot);
  const y=f.cy+29*f.flip*Math.sin(f.rot)+61*Math.cos(f.rot);
  assert(Math.abs(v.x-x)+Math.abs(v.z/z-y)<1e-4,'local positions drifted from the stage');
 }
 const shader={...THREE.ShaderLib.standard,uniforms:{}};
 m.material.onBeforeCompile(shader);
 assert.equal(shader.uniforms.groundCast,u.groundCast);
 assert.equal(shader.uniforms.riftStage,u.riftStage);
 assert.equal(shader.fragmentShader.split('getShadow( directionalShadowMap').length,2);
 assert.match(shader.vertexShader,/transformed\.x\s*\*=\s*riftFlip/);
 assert.match(shader.vertexShader,/objectNormal\.x\s*\*=\s*riftFlip/);
 assert.match(shader.fragmentShader,/normal\s*\*=\s*faceDirection/);
 refresh(stage,false);
 assert.equal(visible().length,0);
}
assert.equal(d.scene.children.length,3);
frames.length=0;
refresh(2);
assert.equal(visible().length,0);
ctx.game.camX=880;
frames.push({cx:880,cy:0,rot:Math.PI/2,flip:1});
refresh(2);
assert.equal(visible()[0].count,1);
assert.equal(visible()[0].geometry.attributes.riftFlip.getX(0),1);
console.log('Rift instrument clearance, rotations, reflections, single submission and site reuse passed.',counts);
