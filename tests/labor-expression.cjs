// Test the workshop expressions on the production GLTF bones, without a WebGL context.
const assert = require('node:assert/strict'), fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto');
const root=path.resolve(process.env.LABOR_ROOT||path.resolve(__dirname,'..'));
const src=name=>{
 const selected=path.join(process.env.LABOR_PATCH||root,'src',name);
 return fs.readFileSync(fs.existsSync(selected)?selected:path.join(root,'src',name),'utf8');
};
const bytes=name=>fs.readFileSync(path.join(root,'assets/sculpture',name));
const salvage=src('salvage-catalog.js');
const id=process.argv[2]||'heroCombat';
assert(['hero','heroCombat'].includes(id));

async function inspect(){
 const THREE=await import(path.join(root,'node_modules/three/build/three.module.js'));
 const {GLTFLoader}=await import(path.join(root,'node_modules/three/examples/jsm/loaders/GLTFLoader.js'));
 const app={THREE,atob,document:{getElementById:()=>({textContent:bytes('shared-images.bin').toString('base64'),remove(){}})},d3SculptureActorLight(){}};
 vm.createContext(app);
 vm.runInContext(src('combat-sculpture.js').split('const D3_SCULPTURE_FLOORS')[0],app);
 const combat=src('combat-sculpture.js');
 const fn=name=>{const start=combat.indexOf('function '+name+'(');assert(start>=0);return combat.slice(start,combat.indexOf('\n}',start)+2)};
 const files=['labor-catalog.js','timber-catalog.js','warding-catalog.js','labor-sculpture.js','vigil-expression.js','labor-expression.js'];
 vm.runInContext([...files.map(src),salvage,fn('d3FacePose'),fn('d3SculpturePose'),'function d3TravelWindClear(){}',
   'this.catalog={...D3_LABOR_CATALOG,...D3_TIMBER_CATALOG,...D3_WARDING_CATALOG,...D3_SALVAGE_CATALOG};this.rows=D3_LABOR_EXPRESSION;'].join('\n'),app);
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
 const face=new Map();
 for(const [key,bone] of bones){
  if(key.startsWith('face'))face.set(key,{bone,rest:bone.position.clone(),scale:bone.scale.clone()});
 }
 assert.equal(face.size,8);
 const head=bones.get('head'),neck=bones.get('neck');
 const hero=new THREE.Group(),clips=new Map();hero.add(rig);
 Object.assign(hero.userData,{rig,mixer,clips,face,labor:{bones},sculpture:'hero'});
 const snap=()=>[...bones.values()].filter(b=>!b.name.startsWith('face')).flatMap(b=>[
  ...b.position.toArray(),...b.quaternion.toArray(),...b.scale.toArray()]);
 const expression=()=>[...face.values()].flatMap(a=>[...a.bone.scale.toArray(),...a.bone.position.toArray()]);
 const eyes=()=>face.get('faceeyeL').bone.getWorldPosition(new THREE.Vector3())
  .add(face.get('faceeyeR').bone.getWorldPosition(new THREE.Vector3())).multiplyScalar(.5);
 const q={hero,lastFrame:{cycle:3}};
 const cue=app.d3LaborExpressionCue,apply=app.d3LaborExpression,release=app.d3LaborExpressionRestore;
 assert.deepEqual(Object.keys(app.rows).sort(),Object.keys(app.catalog).sort());
 let checked=0,smallestLift=Infinity,largestLift=0;
 for(const [kind,catalog] of Object.entries(app.catalog)){
  q.kind=kind;q.key='test-'+kind;
  const key='labor '+kind,row=app.rows[kind];
  clips.set(key,mixer.clipAction(app.d3LaborClip(kind,catalog,bones)));
  const bonus={key:q.key,age:.26,duration:1,variant:1};
  assert.equal(cue(q,0,true,true,bonus),null);
  assert.equal(cue(q,0,false,false,{...bonus,key:'other'}),null);
  assert.equal(cue(q,0,false,false,null),null);
  for(let style=0;style<4;style++){
   hero.userData.eyeStyle=style;
   const eye=face.get('faceeyeL');
   apply(q,null);const rest=expression();
   const scale=eye.bone.scale.y/eye.scale.y;
   assert(Math.abs(scale-[1,.79,1.16,.92][style]*(1-.03*.92))<1e-6);
   apply(q,cue(q,row[1],true,false,null));
   assert(eye.bone.scale.y<scale*eye.scale.y);
   apply(q,cue(q,row[4],true,false,null));
   assert(eye.bone.scale.y/eye.scale.y<.032);
   const swatch=hero.userData.eyeStyle;
   for(const phase of [0,.125,row[1],.625,.8125,row[4],.999]){
    app.d3SculpturePose(hero,key,phase,false);
    hero.updateMatrixWorld(true);
    const prior=snap(),neckQ=neck.quaternion.clone();
    const grasp=['weaponR','weaponL'].map(n=>bones.get(n).matrixWorld.clone());
    const active=cue(q,phase,true,false,bonus);
    const old=eyes().y;
    apply(q,active);hero.updateMatrixWorld(true);
    const y=eyes().y-old;
    if(!phase){
     smallestLift=Math.min(y,smallestLift);
     largestLift=Math.max(y,largestLift);
    }
    const headQ=head.quaternion.clone(),faceAfter=expression();
    for(let j=0;j<3;j++){
     release(q);assert.deepEqual(snap(),prior);
     app.d3SculpturePose(hero,key,phase,false);
     apply(q,active);
     hero.updateMatrixWorld(true);
     assert(headQ.equals(head.quaternion));
     assert(neckQ.equals(neck.quaternion));
     assert.deepEqual(expression(),faceAfter);
     for(const [i,b] of ['weaponR','weaponL'].entries())assert(grasp[i].equals(bones.get(b).matrixWorld));
    }
    release(q);release(q);
    apply(q,cue(q,0,true,true,bonus));
    assert.deepEqual(expression(),rest);
    assert.deepEqual(snap(),prior);
    assert.equal(hero.userData.eyeStyle,swatch);
    checked++;
   }
  }
 }
 console.log(JSON.stringify({id,stations:Object.keys(app.rows).length,styles:4,checked,smallestLift,largestLift}));
 assert(smallestLift>.004&&largestLift<.040);
}
inspect().catch(e=>{console.error(e);process.exitCode=1});
