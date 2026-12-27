// Test the packed Timber actions on the production GLTF bones, without a WebGL context.
const assert = require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const root=path.resolve(process.env.TIMBER_ROOT||path.resolve(__dirname,'../../..'));
const src=name=>fs.readFileSync(path.join(root,'src',name),'utf8');
const bytes=name=>fs.readFileSync(path.join(root,'assets/sculpture',name));
const catalog=fs.readFileSync(process.env.TIMBER_CATALOG||path.join(root,'src/timber-catalog.js'),'utf8');
const id=process.argv[2]||'heroCombat';
assert(['hero','heroCombat'].includes(id));

async function inspect(){
 const THREE=await import(path.join(root,'node_modules/three/build/three.module.js'));
 const {GLTFLoader}=await import(path.join(root,'node_modules/three/examples/jsm/loaders/GLTFLoader.js'));
 const app={THREE,atob,document:{getElementById:()=>({textContent:bytes('shared-images.bin').toString('base64'),remove(){}})},d3SculptureActorLight(){}};
 vm.createContext(app);
 vm.runInContext(src('combat-sculpture.js').split('const D3_SCULPTURE_FLOORS')[0],app);
 vm.runInContext(src('labor-sculpture.js')+'\n'+catalog+'\nthis.timber=D3_TIMBER_CATALOG;',app);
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
 for(const kind of ['wood','fletch']){
  const ink=app.timber[kind],contact=ink.contact;
  const {tool,tip}=app.d3LaborMesh(kind,ink);
  bones.get('weaponR').add(tool);
  assert.equal(tool.geometry.groups.length,2);
  assert.equal(tool.geometry.attributes.position.count,ink.vertices);
  const clip=app.d3LaborClip(kind,ink,bones),action=mixer.clipAction(clip);
  assert.equal(clip.duration,1);
  const position=o=>o.getWorldPosition(new THREE.Vector3());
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
   if(kind==='wood'){
    const guide=tool.worldToLocal(other);
    assert(guide.y>=.093&&guide.y<=.24);
    guideError=Math.max(guideError,Math.hypot(guide.x,guide.z));
    if(t===contact.phase)error=at.distanceTo(vector(contact.point));
   }else{
    guideError=Math.max(guideError,other.distanceTo(vector(contact.grip)));
    if(t>=contact.start&&t<=contact.end){
     const f=(t-contact.start)/(contact.end-contact.start);
     const expected=vector(contact.fromPoint).lerp(vector(contact.toPoint),f*f*(3-2*f));
     error=Math.max(error,at.distanceTo(expected));
     const normal=new THREE.Vector3(-1,0,0).transformDirection(tool.matrixWorld);
     const along=new THREE.Vector3(0,1,0).transformDirection(tool.matrixWorld);
     rotationError=Math.max(rotationError,normal.angleTo(vector(contact.normal)),along.angleTo(vector(contact.tangent)));
    }
   }
  }
  console.log(JSON.stringify({id,kind,tracks:clip.tracks.length,minimum,lowestAt,drift,error,guideError,rotationError}));
  if(kind==='wood')assert.equal(lowestAt,.625);
  assert(error<.001&&rotationError<.001&&drift<.001&&guideError<.004);
  action.stop();tool.removeFromParent();tool.geometry.dispose();tool.material.forEach(m=>m.dispose());
 }
}
inspect().catch(e=>{console.error(e);process.exitCode=1});
