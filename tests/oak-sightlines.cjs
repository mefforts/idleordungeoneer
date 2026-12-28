// Native oak visibility on the Overgrowth court and approach. No display
// or GPU is needed. Read the actual wood and spray geometry from the GLB.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const vm=require('node:vm'),zlib=require('node:zlib'),THREE=require('three');
const root=path.resolve(__dirname,'..');
const bytes=name=>fs.readFileSync(path.join(root,'assets/sculpture',name));
const app={THREE,atob,document:{getElementById:()=>({textContent:bytes('shared-images.bin').toString('base64'),remove(){}})}};
vm.createContext(app);
for(const file of ['combat-3d','combat-models','combat-environment-3d','combat-sculpture','environment-composition']){
 vm.runInContext(fs.readFileSync(path.join(root,'src',file+'.js'),'utf8'),app);
}
// Use the normal scenery transform, including its legacy collision dimensions.
// The transparent contact decal only needs a canvas in the full renderer.
const modules=vm.runInContext(`
 delve3D={geo:d3Geometries(),mats:new Map(),models:new Map(),shadowMat:new THREE.MeshBasicMaterial(),
          player:{userData:{height:78},scale:{y:1.54}},actorMap:new Map()};
 d3SculptureContact=()=>true;
 D3_SCULPTURE_ASSETS.grove.modules=new Map()
`,app);
const packed=zlib.gunzipSync(bytes('grove.glb.gz'));
const raw=app.d3SculptureRestore(packed.buffer.slice(packed.byteOffset,packed.byteOffset+packed.byteLength));
const file=Buffer.from(raw),size=file.readUInt32LE(12),doc=JSON.parse(file.toString('utf8',20,20+size));
function attribute(index){
 const a=doc.accessors[index],v=doc.bufferViews[a.bufferView];
 const T={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
 const dim={SCALAR:1,VEC3:3}[a.type];
 assert(T&&dim&&!a.sparse&&!v.byteStride&&!a.normalized);
 const data=new T(raw,28+size+(v.byteOffset||0)+(a.byteOffset||0),dim*a.count);
 return new THREE.BufferAttribute(data,dim);
}
for(const label of ['ancient_oak','twisted_oak']){
 const node=doc.nodes.find(n=>n.extras?.landmark===label),object=new THREE.Group();
 for(const id of node.children){
  const n=doc.nodes[id],part=new THREE.Group();
  part.name=n.name;part.userData={...n.extras};
  for(const p of doc.meshes[n.mesh].primitives){
   const g=new THREE.BufferGeometry();
   g.setAttribute('position',attribute(p.attributes.POSITION));g.setIndex(attribute(p.indices));
   part.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial()));
  }
  object.add(part);
 }
 const box=new THREE.Box3().setFromObject(object);
 modules.set(label,{object,box,size:box.getSize(new THREE.Vector3())});
}
function oak(band,index){
 const o=app.environmentCompositionSite(0,band,0,0,0).find(p=>p.index===index);
 const model=app.d3SculptureScenery(0,o),u=model.userData;
 app.d3SetPosition(model,o.x,o.y);
 assert(u.nativeTree&&u.far.length);
 function view(p,enemies=[]){
  app.d3FadeScenery(model,app.d3SceneryOccludes(model,o,p,enemies));
  return u.occlusionMode;
 }
 return {o,u,model,view};
}
const court=oak(2,0),gate=oak(1,4);
const player={x:-8,y:64},cap={x:50,y:61,rad:14};
app.cap=cap;
vm.runInContext('delve3D.actorMap.set(cap,{userData:{height:38.39},scale:{y:14/13*1.08}})',app);
assert.equal(court.view(player),'canopy');
const grid=court.u.opticalMask,layers=court.u.faded;
assert(layers.some(part=>part.canopy)&&layers.some(part=>!part.canopy));
assert.equal(court.view(player,[cap]),'all','court bough still covers Capling');
for(const part of layers)assert.equal(part.o.material,part.fade);
assert.equal(court.view(player),'canopy');
for(const part of layers)assert.equal(part.o.material,part.canopy?part.fade:part.original);
assert.equal(court.u.opticalMask,grid);
for(const {o,u,view} of [court,gate]){
 const hero={x:o.x-230,y:o.y-77};
 assert.equal(view(hero),'none');
 const phases=[];
 for(let i=-230;i<=230;i++){
  hero.x=o.x+i;
  const mode=view(hero);
  if(mode!==phases.at(-1)?.mode)phases.push({mode,x:hero.x});
 }
 assert.deepEqual(phases.map(p=>p.mode),['none','canopy','all','canopy','none']);
 const mask=u.opticalMask,materials=u.faded;
 assert(mask.triangles>0&&mask.triangles<5000&&mask.depth.byteLength<=44*56*4);
 hero.x=phases[2].x;
 assert.equal(view(hero),'all');
 for(let i=0;i<60;i++){
  hero.x=phases[2].x-(i%2)*.6;
  assert.equal(view(hero),'all','flickering at branch edge');
 }
 hero.x=o.x+230;
 assert.equal(view(hero),'none');
 assert.equal(u.opticalMask,mask);assert.equal(u.faded,materials);
 console.log(u.sculptureLandmark,mask.triangles,'source triangles',phases);
}
// The camera tracks the fight across the top corner of the western oak.
// A short reversal in and out of the broad overlap used to flash the crown
// solid for a few frames. Simulate both axes and a handoff to a pursuer.
const leaves=oak(1,4);
const {visualHeight,visualWidth,visualDepth}=leaves.u;
const east=leaves.o.x+Math.max(visualWidth,visualDepth)*leaves.model.scale.x*.44+8;
const north=leaves.o.y-visualHeight*leaves.model.scale.y*Math.cos(Math.PI*.18)-16;
const outside={x:east+50,y:north-33};
assert.equal(leaves.view({x:east+1,y:north-14}),'none','crown faded before overlap');
assert.equal(leaves.view(player),'canopy','opening canopy');
const leafMats=leaves.u.faded,leafMask=leaves.u.opticalMask;
for(let i=0;i<90;i++){
 const x=east-2+15*Math.sin(i*.23),y=north-13+12*Math.cos(i*.23);
 assert.equal(leaves.view({x,y}),'canopy','crown flashed during camera tracking');
}
const pursuit={x:east+11,y:north-15,rad:14};
assert.equal(leaves.view(outside,[pursuit]),'canopy','gap on pursuer handoff');
assert.equal(leaves.view(outside),'none','clear crown did not recover');
assert.equal(leaves.view(outside,[pursuit]),'none','release margin must not trigger a new fade');
assert.equal(leaves.u.faded,leafMats);
assert.equal(leaves.u.opticalMask,leafMask);
for(const m of leafMats)assert.equal(m.o.material,m.original);
const crowd=[...Array.from({length:12},(_,i)=>({x:i*3-22,y:50+i*6,rad:14})),cap];
const start=performance.now();
for(let i=0;i<10000;i++)court.view(player,crowd);
assert.equal(court.u.opticalMask,grid);assert.equal(court.u.faded,layers);
console.log('Cached 13-enemy projection, microseconds per check',(performance.now()-start)/10);
