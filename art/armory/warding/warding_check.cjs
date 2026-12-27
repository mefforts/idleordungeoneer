// Test the packed Warding actions on the production GLTF bones, without a WebGL context.
const assert = require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const root=path.resolve(process.env.WARDING_ROOT||path.resolve(__dirname,'../../..'));
const src=name=>fs.readFileSync(path.join(root,'src',name),'utf8');
const bytes=name=>fs.readFileSync(path.join(root,'assets/sculpture',name));
const catalog=fs.readFileSync(process.env.WARDING_CATALOG||path.join(root,'src/warding-catalog.js'),'utf8');
const id=process.argv[2]||'heroCombat';
assert(['hero','heroCombat'].includes(id));

async function inspect(){
 const THREE=await import(path.join(root,'node_modules/three/build/three.module.js'));
 const {GLTFLoader}=await import(path.join(root,'node_modules/three/examples/jsm/loaders/GLTFLoader.js'));
 const app={THREE,atob,document:{getElementById:()=>({textContent:bytes('shared-images.bin').toString('base64'),remove(){}})},d3SculptureActorLight(){}};
 vm.createContext(app);
 vm.runInContext(src('combat-sculpture.js').split('const D3_SCULPTURE_FLOORS')[0],app);
 vm.runInContext(src('labor-sculpture.js')+'\n'+catalog+'\nthis.warding=D3_WARDING_CATALOG;',app);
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
 for(const kind of ['ward','rune']){
  const ink=app.warding[kind],contact=ink.contact;
  const {tool,tip}=app.d3LaborMesh(kind,ink);
  bones.get('weaponR').add(tool);
  assert.equal(tool.geometry.groups.length,2);
  assert.equal(tool.geometry.attributes.position.count,ink.vertices);
  const clip=app.d3LaborClip(kind,ink,bones),action=mixer.clipAction(clip);
  assert.equal(clip.duration,1);
  const position=o=>o.getWorldPosition(new THREE.Vector3());
  const meshBytes=[...Object.values(tool.geometry.attributes),tool.geometry.index].reduce((n,a)=>n+a.array.byteLength,0);
  const animationBytes=clip.tracks.reduce((n,t)=>n+t.values.byteLength+t.times.byteLength,0);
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
   if(kind==='ward'){
    const part=(item)=>{
     const [a,b,c]=item.phases;
     const f=smooth((t-a)/(b-a))-smooth((t-b)/(c-b));
     return vector(item.fromPoint).lerp(vector(item.toPoint),f);
    };
    const {shuttle,beater}=contact;
    const wrist=part(shuttle);
    wrist.y+=shuttle.lift*(1-smooth(t/.125)+smooth((t-.50)/.125));
    const marker=vector(shuttle.axis).multiplyScalar(shuttle.tip).add(wrist);
    error=Math.max(error,marker.distanceTo(at));
    guideError=Math.max(guideError,part(beater).distanceTo(other));
    const along=new THREE.Vector3(0,1,0).transformDirection(tool.matrixWorld);
    rotationError=Math.max(rotationError,along.angleTo(vector(shuttle.axis)));
   }else{
    guideError=Math.max(guideError,other.distanceTo(vector(contact.grip)));
    const {phases,points,frame}=contact;
    for(let j=0;j<phases.length-1;j++){
     const a=phases[j],b=phases[j+1];
     if(t<a||t>b)continue;
     const u=smooth((t-a)/(b-a));
     const mark=vector(points[j]).lerp(vector(points[j+1]),u);
     error=Math.max(error,mark.distanceTo(at));
     const origin=vector(frame.origin),normal=vector(frame.normal);
     const work=at.clone().sub(origin);
     assert(Math.abs(work.dot(normal))<.001);
     assert(work.length()<=contact.radius);
    }
   }
  }
  console.log(JSON.stringify({id,kind,triangles:tool.geometry.index.count/3,meshBytes,animationBytes,tracks:clip.tracks.length,minimum,lowestAt,drift,error,guideError,rotationError}));
  assert(error<.0015&&rotationError<.002&&drift<.001&&guideError<.002);
  if(process.env.WARDING_PROFILE){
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
