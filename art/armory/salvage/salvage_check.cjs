// Test the packed Salvage actions on the production GLTF bones, without a WebGL context.
const assert = require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const root=path.resolve(process.env.SALVAGE_ROOT||path.resolve(__dirname,'../../..'));
const src=name=>fs.readFileSync(path.join(root,'src',name),'utf8');
const bytes=name=>fs.readFileSync(path.join(root,'assets/sculpture',name));
const catalog=fs.readFileSync(process.env.SALVAGE_CATALOG||path.join(root,'src/salvage-catalog.js'),'utf8');
const id=process.argv[2]||'heroCombat';
assert(['hero','heroCombat'].includes(id));

async function inspect(){
 const THREE=await import(path.join(root,'node_modules/three/build/three.module.js'));
 const {GLTFLoader}=await import(path.join(root,'node_modules/three/examples/jsm/loaders/GLTFLoader.js'));
 const app={THREE,atob,document:{getElementById:()=>({textContent:bytes('shared-images.bin').toString('base64'),remove(){}})},d3SculptureActorLight(){}};
 vm.createContext(app);
 vm.runInContext(src('combat-sculpture.js').split('const D3_SCULPTURE_FLOORS')[0],app);
 vm.runInContext(src('labor-sculpture.js')+'\n'+catalog+'\nthis.salvage=D3_SALVAGE_CATALOG;',app);
 const data=z.gunzipSync(bytes(id+'.glb.gz'));
 const raw=Buffer.from(app.d3SculptureRestore(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength)));
 const manifest=JSON.parse(bytes('manifest.json'))[id];
 assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),manifest.restoredSha256);
 // The test uses the actual hierarchy and skinning, with images omitted from
 // the disposable in-memory scene. No textures are needed to read a joint.
 const length=raw.readUInt32LE(12),doc=JSON.parse(raw.subarray(20,20+length));
 delete doc.textures;delete doc.images;delete doc.samplers;
 doc.materials=doc.materials.map(m=>({name:m.name}));
 const compact=JSON.stringify(doc);assert(Buffer.byteLength(compact)<=length);
 raw.fill(32,20,20+length);raw.write(compact,20,'utf8');
 const gltf=await new GLTFLoader().parseAsync(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength),'');
 const rig=gltf.scene,bones=new Map(),vector=p=>new THREE.Vector3().fromArray(p);
 rig.traverse(o=>{if(o.isBone)bones.set(o.name.replace(/[^a-zA-Z0-9_]/g,''),o)});
 assert.equal(bones.size,213);
 const mixer=new THREE.AnimationMixer(rig);
 const meshes=new Set();
 rig.traverse(o=>{
  const {asset_set:set,equip_slot:slot}=o.userData;
  if(set==='base'||(set==='wayfarer'&&slot!=='headgear'))o.traverse(m=>{if(m.isMesh)meshes.add(m)});
 });
 assert(meshes.size>0);
 for(const kind of Object.keys(app.salvage)){
  const ink=app.salvage[kind],contact=ink.contact;
  const {tool,tip}=app.d3LaborMesh(kind,ink);
  bones.get('weaponR').add(tool);
  assert.equal(tool.geometry.groups.length,2);
  assert.equal(tool.geometry.attributes.position.count,ink.vertices);
  const clip=app.d3LaborClip(kind,ink,bones),action=mixer.clipAction(clip);
  assert.equal(clip.duration,1);
  const position=o=>o.getWorldPosition(new THREE.Vector3());
  const meshBytes=[...Object.values(tool.geometry.attributes),tool.geometry.index].reduce((n,a)=>n+a.array.byteLength,0);
  const animationBytes=clip.tracks.reduce((n,t)=>n+t.values.byteLength+t.times.byteLength,0);
  const {yaw,offset}={scavenge:{yaw:.58,offset:.18},clean:{yaw:.61,offset:.13},polish:{yaw:.83,offset:.17}}[kind];
  const ray=new THREE.Vector3(Math.cos(yaw),0,Math.sin(yaw));
  const frame={min:Infinity,max:-Infinity,floor:Infinity,peak:-Infinity};
  const scratch=new THREE.Vector3();
  const project=point=>{
   const x=point.dot(ray)-offset;
   frame.min=Math.min(frame.min,x);
   frame.max=Math.max(frame.max,x);
   frame.floor=Math.min(frame.floor,point.y);
   frame.peak=Math.max(frame.peak,point.y);
  };
  function envelope(mesh){
   for(let j=0;j<mesh.geometry.attributes.position.count;j++){
    mesh.getVertexPosition(j,scratch);
    project(scratch.applyMatrix4(mesh.matrixWorld));
   }
  }
  let foot,minimum=Infinity,lowestAt=0,drift=0,error=0,guideError=0,rotationError=0;
  action.reset().play();action.paused=true;
  for(let i=0;i<=256;i++){
   const t=i/256;
   action.time=t;mixer.update(0);rig.updateMatrixWorld(true);
   const sole=['footL','footR'].map(k=>position(bones.get(k)));
   foot??=sole;
   drift=Math.max(drift,sole[0].distanceTo(foot[0]),sole[1].distanceTo(foot[1]));
   const at=position(tip),other=position(bones.get('weaponL'));
   if(at.y<minimum){minimum=at.y;lowestAt=t}
   const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)};
   envelope(tool);
   for(const mesh of meshes)envelope(mesh);
   const leg=(t,a,b)=>smooth((t-a)/(b-a));
   if(kind==='scavenge'){
    const {relic,phases,points}=contact;
    const [a,b,c]=relic.phases;
    const lift=leg(t,a,b)-leg(t,b,c);
    const grip=vector(relic.fromPoint).lerp(vector(relic.toPoint),lift);
    const rotation=new THREE.Quaternion().setFromEuler(new THREE.Euler(relic.tilt*lift,relic.yaw,0,'YXZ'));
    for(const x of [-.118,.118])for(const y of [-relic.depth,0])for(const z of [-.027,.027]){
     project(new THREE.Vector3(x,y,z).applyQuaternion(rotation).add(grip));
    }
    guideError=Math.max(guideError,other.distanceTo(grip));
    const along=new THREE.Vector3(0,1,0).transformDirection(bones.get('weaponL').matrixWorld);
    rotationError=Math.max(rotationError,along.angleTo(vector(relic.axis).applyQuaternion(rotation)));
    if(t>=phases[0]&&t<=phases[1]){
     const mark=vector(points[0]).lerp(vector(points[1]),leg(t,...phases));
     error=Math.max(error,mark.distanceTo(at));
    }
   }
   if(kind==='clean'){
    const {shard,phases,pointsUV}=contact;
    const [a,b,c]=shard.phases;
    const w=t<c-1?t+1:t;
    const f=leg(w,a,b)-leg(w,b,c);
    const origin=vector(shard.fromPoint).lerp(vector(shard.toPoint),f);
    const rotation=new THREE.Quaternion().setFromEuler(new THREE.Euler(shard.pitch+shard.tilt*f,shard.yaw,0,'YXZ'));
    const place=v=>vector(v).applyQuaternion(rotation).add(origin);
    for(const x of [-.13,.13])for(const y of [-.106,.106])for(const z of [-.031,0])project(place([x,y,z]));
    const grip=place(shard.grip);
    guideError=Math.max(guideError,other.distanceTo(grip));
    const axis=new THREE.Vector3(0,1,0).transformDirection(bones.get('weaponL').matrixWorld);
    rotationError=Math.max(rotationError,axis.angleTo(vector(shard.axis).applyQuaternion(rotation)));
    for(const j of [0,2])if(t>=phases[j]&&t<=phases[j+1]){
     const mark=place([...pointsUV[j],0]).lerp(place([...pointsUV[j+1],0]),leg(t,phases[j],phases[j+1]));
     error=Math.max(error,mark.distanceTo(at));
    }
   }
   if(kind==='polish'){
    const {vise,points,phases}=contact;
    const [a,b,c,d]=vise.phases;
    const f=1-leg(t,a,b)+leg(t,c,d);
    const el=new THREE.Euler(vise.pitch,vise.yaw,0,'YXZ');
    const rotation=new THREE.Quaternion().setFromEuler(el)
      .multiply(new THREE.Quaternion().setFromAxisAngle(vector(vise.axis),vise.twist*f));
    const place=v=>vector(v).applyQuaternion(rotation).add(vector(vise.origin));
    const grip=place(vise.grip);
    guideError=Math.max(guideError,other.distanceTo(grip));
    const axis=new THREE.Vector3(0,1,0).transformDirection(bones.get('weaponL').matrixWorld);
    const handle=new THREE.Vector3(1,0,0).transformDirection(bones.get('weaponL').matrixWorld);
    rotationError=Math.max(rotationError,axis.angleTo(vector(vise.axis).applyQuaternion(rotation)),handle.angleTo(vector([1,0,0]).applyQuaternion(rotation)));
    if(t>=phases[0]&&t<=phases[1]){
     const mark=place(points[0]).lerp(place(points[1]),leg(t,...phases));
     error=Math.max(error,mark.distanceTo(at));
    }
    for(const x of [-vise.radius,vise.radius])for(const y of [vise.handleEnd,vise.tableHeight])for(const z of [-vise.radius,vise.radius])project(place([x,y,z]));
   }
  }
  console.log(JSON.stringify({id,kind,frame,triangles:tool.geometry.index.count/3,meshBytes,animationBytes,tracks:clip.tracks.length,minimum,lowestAt,drift,error,guideError,rotationError}));
  assert(frame.min>-.985&&frame.max<.985);
  assert(error<.0015&&rotationError<.002&&drift<.001&&guideError<.002);
  if(process.env.SALVAGE_PROFILE){
   const test=()=>{for(let i=0;i<200;i++){action.time=i/200;mixer.update(0);rig.updateMatrixWorld(true)}};
   test(); const timings=[];
   for(let pass=0;pass<9;pass++){
    const start=process.cpuUsage();test();const elapsed=process.cpuUsage(start);
    timings.push((elapsed.user+elapsed.system)/200);
   }
   const median=timings.sort((a,b)=>a-b)[4];
   console.log(JSON.stringify({id,kind,medianCpuMicroseconds:median,scope:'Mixer plus full matrix update, no GPU'}));
  }
  action.stop();tool.removeFromParent();tool.geometry.dispose();tool.material.forEach(m=>m.dispose());
 }
}
inspect().catch(e=>{console.error(e);process.exitCode=1});
