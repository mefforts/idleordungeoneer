/* Test the exact standalone payload and loader, not just the authoring exports.
   Node reads image dimensions but cannot verify GPU pixels or mobile frame time. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),zlib=require('node:zlib'),crypto=require('node:crypto'),THREE=require('three');
global.self=global;global.createImageBitmap=async(blob)=>{
 const d=new Uint8Array(await blob.arrayBuffer());
 if(d[0]===137&&d[1]===80){const v=new DataView(d.buffer);return {width:v.getUint32(16),height:v.getUint32(20),close(){}}}
 if(d[0]===255&&d[1]===216){let p=2;while(p+8<d.length){const marker=d[p+1],s=d[p+2]*256+d[p+3];if([0xc0,0xc1,0xc2,0xc3].includes(marker))return {width:d[p+7]*256+d[p+8],height:d[p+5]*256+d[p+6],close(){}};if(s<2)break;p+=2+s;}}
 throw Error('Unrecognized texture');
};
const html=fs.readFileSync('index.html','utf8'),payload=Object.fromEntries([...html.matchAll(/<script id="sculptureAsset-([A-Za-z0-9-]+)" type="application\/octet-stream">([^<]+)<\/script>/g)].map(m=>[m[1],m[2]])),manifest=JSON.parse(fs.readFileSync('assets/sculpture/manifest.json'));
const env={THREE,console,Map,Set,Math,ArrayBuffer,Uint8Array,DataView,TextDecoder,Blob,URL,Response,DecompressionStream,atob,self:global,createImageBitmap:global.createImageBitmap,fetch,performance,navigator:global.navigator,document:{getElementById:id=>({textContent:payload[id.replace('sculptureAsset-','')],remove(){}})}};
vm.createContext(env);vm.runInContext(html.match(/<script id="sculptureVendor">([\s\S]*?)<\/script>/)[1],env);
for(const n of ['combat-3d','combat-models','combat-environment-3d','travel-wind','weapon-inlay','combat-sculpture'])vm.runInContext(fs.readFileSync('src/'+n+'.js','utf8'),env);
(async()=>{
 for(const name of Object.keys(manifest)){
  const bytes=Buffer.from(payload[name],'base64');assert.deepEqual(bytes,fs.readFileSync('assets/sculpture/'+name+'.glb.gz'));assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),manifest[name].sha256);
  const raw=zlib.gunzipSync(bytes);env.packedTest=raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength);const bin=Buffer.from(vm.runInContext('d3SculptureRestore(packedTest)',env));assert.equal(bin.length,manifest[name].glbBytes);if(manifest[name].restoredSha256)assert.equal(crypto.createHash('sha256').update(bin).digest('hex'),manifest[name].restoredSha256,'lossless GLB restore: '+name);assert.equal(bin.subarray(0,4).toString(),'glTF');
  const j=JSON.parse(bin.subarray(20,20+bin.readUInt32LE(12)));
  assert((j.images||[]).length===manifest[name].images,name);assert((j.images||[]).every(im=>!im.uri&&Number.isInteger(im.bufferView)));assert(j.buffers.every(b=>!b.uri));
 }
 for(const name of ['rift-slate','rift-observatory','rift-shards','rift-inlay','rift-slate-normal','rift-observatory-normal','rift-shards-normal','rift-inlay-normal','foundry-basalt','foundry-brick','foundry-slag','foundry-iron','foundry-basalt-normal','foundry-brick-normal','foundry-slag-normal','foundry-iron-normal','crypt-stone','crypt-court','crypt-debris','crypt-trim','crypt-stone-normal','crypt-court-normal','crypt-debris-normal','crypt-trim-normal','grove-earth','grove-stone','grove-moss','grove-autumn','grove-earth-normal','grove-stone-normal','grove-moss-normal','grove-autumn-normal']){const bytes=Buffer.from(payload[name],'base64');assert.deepEqual(bytes,fs.readFileSync('assets/sculpture/'+name+'.jpg'));assert.equal(bytes.readUInt16BE(0),0xffd8);}
 for(const key of Object.keys(manifest)){await vm.runInContext('d3SculptureRequest('+JSON.stringify(key)+')',env);assert.equal(vm.runInContext('D3_SCULPTURE_ASSETS.'+key+'.state',env),'ready',vm.runInContext('D3_SCULPTURE_ASSETS.'+key+'.error',env));}
 const result=vm.runInContext(`
 delve3D={geo:d3Geometries(),mats:new Map(),models:new Map(),shadowMat:new THREE.MeshBasicMaterial()};
 const fail=m=>{throw Error(m)},assert=(ok,msg)=>{if(!ok)fail(msg)};
 const active=g=>{let tris=0,meshes=0;g.traverseVisible(o=>{if(o.isMesh){meshes++;tris+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;}});return {tris,meshes}};
 const signatures=new Set(),stats=[];
 for(const kit of ['',...Object.keys(D3_KITS)]){
  const g=d3SculptureHero(d3HeroSpec({equippedArmor:kit})),u=g.userData;
  const visible=u.slots.filter(o=>o.visible&&D3_SCULPTURE_WARDROBES.includes(o.userData.asset_set));
  assert(visible.length===(kit?13:12),'wardrobe slot count: '+kit+' '+visible.length);
  assert(new Set(visible.map(o=>o.userData.equip_slot)).size===visible.length,'duplicate slot');
  const sig=[];u.rig.traverseVisible(o=>{if(o.isMesh)sig.push([o.name,o.material.color.toArray()]);});signatures.add(JSON.stringify(sig));
  for(const weapon of ['sword','greatsword','polearm','shield','bow','staff'])for(let tier=1;tier<=3;tier++){
   d3SculptureEquip(g,weapon,tier);const slots=u.slots.filter(o=>o.visible&&o.userData.asset_set==='weapons').map(o=>o.userData.equip_slot);
   assert(slots.length===(weapon==='shield'?2:1),'wrong weapons '+weapon);
   assert(!u.bow.visible,'unexpected classic bow fixture');
   if(weapon==='bow')assert(slots.includes('bow'),'authored bow not equipped');
   for(let mode=0;mode<3;mode++)assert(u.clips.has(d3HeroMotion(g,weapon,mode)),'missing weapon motion '+weapon+':'+mode);
  }
  d3SculptureEquip(g,'sword',1);stats.push({kit,...active(g)});
  d3SculptureDispose(g);
 }
 assert(signatures.size===10,'kit appearance not distinct');
 // Every combat-camera kit is the same modular authored rig, not a proxy.
 const combatStats=[];
 for(const kit of ['',...Object.keys(D3_KITS)]){
  const hi=d3SculptureHero(d3HeroSpec({equippedArmor:kit})),lo=d3SculptureHero(d3HeroSpec({equippedArmor:kit}),true),u=lo.userData;
  assert(u.geometryTier==='combat'&&hi.userData.geometryTier==='inspection','wrong geometry tier');
  assert(u.face.size===8&&u.clips.size===21,'combat rig lost expressions or clips');
  assert(JSON.stringify([...u.clips.keys()])===JSON.stringify([...hi.userData.clips.keys()]),'motion library changed');
  assert(JSON.stringify(u.slots.map(o=>o.userData.equip_slot))===JSON.stringify(hi.userData.slots.map(o=>o.userData.equip_slot)),'modular slot ordering changed');
  for(const weapon of ['sword','greatsword','polearm','shield','bow','staff'])for(let tier=1;tier<=3;tier++){
   d3SculptureEquip(hi,weapon,tier);d3SculptureEquip(lo,weapon,tier);
   const h=active(hi),l=active(lo);assert(l.tris>=10000&&l.tris<42000&&l.tris<h.tris*.68,'combat mesh budget '+kit+' '+weapon+' '+JSON.stringify({h,l}));
   assert(u.slots.filter(o=>o.visible).length===hi.userData.slots.filter(o=>o.visible).length,'combat wardrobe disappeared');
   // Verify that selected detail meshes and their animated skin are valid.
   d3SculpturePose(lo,d3HeroMotion(lo,weapon,2),.38,false);lo.updateMatrixWorld(true);
   u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const n of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1])assert(o.getVertexPosition(n,new THREE.Vector3()).toArray().every(Number.isFinite),'invalid combat skin');}});
  }
  d3SculptureEquip(hi,'sword',1);d3SculptureEquip(lo,'sword',1);
  combatStats.push({kit,high:active(hi).tris,low:active(lo).tris});
  d3SculptureDispose(hi);d3SculptureDispose(lo);
 }
 const blended=d3SculptureHero(d3HeroSpec({}),true),bu=blended.userData;
 d3SculpturePose(blended,'drawn weapon',0);
 const idle=bu.action;
 d3SculptureMotion(blended,'forward',.10,true,1,.14);assert(bu.motionWeights.size===2&&idle.getEffectiveWeight()>.99,'transition did not retain outgoing pose');
 d3SculptureMotion(blended,'forward',.17,true,1.07,.14);
 assert(Math.abs(idle.getEffectiveWeight()-.5)<.001&&Math.abs(bu.action.getEffectiveWeight()-.5)<.001,'nonlinear transition midpoint invalid');
 d3SculptureMotion(blended,'crescent slash',.20,false,1.07,.10);
 d3SculptureMotion(blended,'crescent slash',.40,false,1.12,.10);
 assert(bu.motionWeights.size===3&&Math.abs([...bu.motionWeights.values()].reduce((n,v)=>n+v,0)-1)<.0001,'interrupted blend loses pose weights');
 d3SculptureMotion(blended,'crescent slash',.67,false,1.18,.10);
 assert(bu.motionWeights.size===1&&bu.action.getEffectiveWeight()===1&&!bu.motionBlend,'blend did not settle');
 d3SculpturePose(blended,'drawn weapon',0);assert(!bu.motionWeights&&bu.animation==='drawn weapon','direct pose failed to clear blend');d3SculptureDispose(blended);
 console.log('Combat to inspection polygon budgets',JSON.stringify(combatStats));
 const hero=d3SculptureHero(d3HeroSpec({})),second=d3SculptureHero(d3HeroSpec({})),boss=d3SculptureActor('regent'),anim=[];
 assert(hero.userData.rig!==second.userData.rig,'shared rig');
 const oneBones=[],twoBones=[];hero.userData.rig.traverse(o=>{if(o.isBone)oneBones.push(o);});second.userData.rig.traverse(o=>{if(o.isBone)twoBones.push(o);});assert(oneBones.every((b,i)=>b!==twoBones[i]),'shared bone objects');d3SculptureDispose(second);
 for(const g of [hero,boss]){
  const u=g.userData,bones=[];u.rig.traverse(o=>{if(o.isBone)bones.push(o);});
  assert(bones.filter(o=>o.name.startsWith('cloth')).length>=70,'cloth rig missing');
  assert(bones.filter(o=>/^(thumb|index|middle|ring|little)/.test(o.name)).length>=30,'finger rig missing');
  for(const [name,action] of u.clips){
   const sig=new Set();for(const phase of [0,.15,.36,.55,.78,.95]){
    d3SculpturePose(g,name,phase,false);g.updateMatrixWorld(true);
    sig.add(JSON.stringify(bones.map(b=>b.quaternion.toArray())));
    u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const i of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1]){const v=o.getVertexPosition(i,new THREE.Vector3());assert(v.toArray().every(Number.isFinite),'invalid skin point');}}});
   }
   assert(sig.size>1,'clip did not animate '+name);anim.push(name);
  }
  d3SculpturePose(g,u.clips.keys().next().value,0);const a=bones.map(b=>b.quaternion.toArray());d3SculpturePose(g,u.clips.keys().next().value,0);assert(JSON.stringify(a)===JSON.stringify(bones.map(b=>b.quaternion.toArray())),'non-deterministic reduced motion');
 }
 assert(anim.length===24,'wrong clip count '+anim.length);
 const face=hero.userData.face;assert(face.size===8,'missing independently weighted expression joints');
 const eye=face.get('faceeyeL');assert(eye,'missing facial eye control');
 d3FacePose(hero,3.18,0,0,false);assert(eye.bone.scale.y<.1,'blink did not close');
 d3FacePose(hero,0,.8,0,true);assert(eye.bone.scale.y<.8&&eye.bone.scale.y>.5,'combat squint did not animate');
 let deform=null;hero.userData.rig.traverse(o=>{if(deform||!o.isSkinnedMesh||!o.geometry.attributes.skinIndex)return;const i=o.skeleton.bones.indexOf(eye.bone);if(i<0)return;const ix=o.geometry.attributes.skinIndex,w=o.geometry.attributes.skinWeight;for(let n=0;n<ix.count;n++){if(ix.getX(n)===i&&w.getX(n)>.75){deform={o,n};break;}}});
 assert(deform,'eye control not weighted into exported geometry');
 d3FacePose(hero,0,0,0,true);hero.updateMatrixWorld(true);deform.o.skeleton.update();const poseA=deform.o.getVertexPosition(deform.n,new THREE.Vector3());
 d3FacePose(hero,3.18,0,0,false);hero.updateMatrixWorld(true);deform.o.skeleton.update();const poseB=deform.o.getVertexPosition(deform.n,new THREE.Vector3());assert(poseA.distanceTo(poseB)>.0001,'facial joint did not deform actual surface');
 d3FacePose(hero,0,0,0,true);
 const bowBones=[];hero.userData.rig.traverse(o=>{if(o.isBone&&o.name.startsWith('bow'))bowBones.push(o);});
 assert(bowBones.length===6,'missing bow limb, string, and arrow joints');
 const nock=bowBones.find(o=>o.name.includes('nock')),arrow=bowBones.find(o=>o.name.includes('arrow'));
 assert(nock&&arrow,'missing bow string/arrow controllers');
 d3SculptureEquip(hero,'bow',3);d3SculpturePose(hero,'bow draw',.18,false);const drawn=nock.position.clone(),fired=arrow.scale.clone();
 d3SculpturePose(hero,'bow draw',.47,false);assert(nock.position.distanceTo(drawn)>.03,'bow string did not draw');assert(fired.x>.1&&arrow.scale.x<.05,'nocked arrow not hidden after release');
 const pooled=new Set(),meshCount={n:0};hero.userData.rig.traverse(o=>{if(o.isSkinnedMesh){pooled.add(o.skeleton);meshCount.n++;}});
 assert(pooled.size<meshCount.n,'identical palette not shared');
 const landmarks=[];for(const [kind,indices] of Object.entries(D3_SCULPTURE_LANDMARKS))for(const index of Object.keys(indices)){
  const o={index:Number(index),x:0,y:0,s:1};const classic=d3CachedScenery(+kind,o),hd=d3SculptureScenery(+kind,o);
  assert(hd.userData.sculptureLandmark===indices[index],'landmark fallback');
  for(const k of ['height','width','depth'])assert(hd.userData[k]===classic.userData[k],'footprint changed');
  hd.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(hd);assert(b.min.toArray().concat(b.max.toArray()).every(Number.isFinite),'invalid landmark');
  const high=active(hd);
  if([0,1,2,3].includes(+kind)){const mod=D3_SCULPTURE_ASSETS[+kind===0?'grove':+kind===1?'foundry':+kind===3?'rift':'landmarks'].modules.get(indices[index]);assert(mod.object.position.length()<.001,'landmark accidentally exported in gallery coordinates '+indices[index]);const u=hd.userData;assert(u.near.length>0&&u.near.length===u.far.length,'missing landmark distance mesh');u.near.forEach(o=>o.visible=false);u.far.forEach(o=>o.visible=true);const low=active(hd);assert(low.tris<high.tris*.65,'invalid landmark LOD budget '+u.sculptureLandmark);landmarks.push({name:u.sculptureLandmark,high,low});}
  else landmarks.push({name:hd.userData.sculptureLandmark,...high});
 }

 const cover=[];
 for(let i=0;i<D3_UNDERSTORY.length;i++){
  const root=d3SculptureUnderstory(i);assert(root.userData.understory===D3_UNDERSTORY[i],'understory missing');
  root.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(root);assert(b.min.y>=-.01&&b.max.y<24,'ground cover exceeds navigable height');
  const n=active(root);assert(n.tris>=100&&n.tris<1500,'understory triangle budget '+n.tris);
  cover.push({name:root.userData.understory,...n});
 }
 for(let i=0;i<D3_CRYPT_COVER_SIZES.length;i++){
  const m=d3SculptureCryptCover(i);assert(m.userData.cryptCover==='crypt_cover_'+i,'crypt cover missing');
  m.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(m);assert(b.min.y>=-.01&&b.max.y<17,'crypt ground cover too tall');
  const n=active(m);assert(n.tris>=50&&n.tris<850,'crypt cover triangles '+n.tris);cover.push({name:m.userData.cryptCover,...n});
 }
 for(let i=0;i<D3_FOUNDRY_COVER_SIZES.length;i++){
  const m=d3SculptureFoundryCover(i);assert(m.userData.foundryCover==='foundry_cover_'+i,'foundry cover missing');
  m.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(m);assert(b.min.y>=-.01&&b.max.y<15,'foundry low cover too tall');
  const n=active(m);assert(n.tris>=50&&n.tris<600,'foundry cover triangles '+n.tris);cover.push({name:m.userData.foundryCover,...n});
 }
 for(let i=0;i<D3_RIFT_COVER_SIZES.length;i++){
  const m=d3SculptureRiftCover(i);assert(m.userData.riftCover==='rift_cover_'+i,'rift cover missing');
  m.updateMatrixWorld(true);const b=new THREE.Box3().setFromObject(m);assert(b.min.y>=-.01&&b.max.y<15,'rift low cover too tall');
  const n=active(m);assert(n.tris>=50&&n.tris<600,'rift cover triangles '+n.tris);cover.push({name:m.userData.riftCover,...n});
 }
 const forest=[];
 for(let i=0;i<6;i++){
  const e={visualType:i,biome:0,rad:13,champion:false},g=d3SculptureForest(e),u=g.userData,clone=d3SculptureForest(e);
  assert(u.species===D3_FOREST_SPECIES[i]&&u.clips.size===3&&u.near.length===1&&u.far.length===1,'wrong forest asset or LOD '+i);
  assert(u.far.every(o=>!o.visible)&&u.near.every(o=>o.visible),'incorrect default forest LOD');
  const high=active(g);u.near.forEach(o=>o.visible=false);u.far.forEach(o=>o.visible=true);const low=active(g);
  assert(high.tris>low.tris&&high.tris<20000&&low.tris<10000,'forest LOD budget '+i+' '+JSON.stringify({high,low}));
  u.near.forEach(o=>o.visible=true);u.far.forEach(o=>o.visible=false);
  const bones=[],other=[];u.rig.traverse(o=>{if(o.isBone)bones.push(o);});clone.userData.rig.traverse(o=>{if(o.isBone)other.push(o);});
  assert(bones.length>8&&bones.every((b,j)=>b!==other[j]),'shared forest rig');
  const before=JSON.stringify(other.map(b=>b.quaternion.toArray()));
  for(const [name,action] of u.clips){
   const poses=new Set();for(const phase of [0,.18,.39,.64,.88]){
    d3SculpturePose(g,name,phase,false);g.updateMatrixWorld(true);poses.add(JSON.stringify(bones.map(b=>b.quaternion.toArray())));
    u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const n of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1])assert(o.getVertexPosition(n,new THREE.Vector3()).toArray().every(Number.isFinite),'invalid forest skin');}});
   }
   assert(poses.size>1,'static forest animation '+u.species+' '+name);
  }
  assert(before===JSON.stringify(other.map(b=>b.quaternion.toArray())),'forest clone action leaked');
  assert(d3SculptureForestEligible(e,0)&&!d3SculptureForestEligible({...e,boss:true},0)&&!d3SculptureForestEligible({...e,biome:1},0),'forest eligibility');
  forest.push({species:u.species,bones:bones.length,high,low});
  d3SculptureDispose(g);d3SculptureDispose(clone);
 }
 const cryptCreatures=[];
 for(let i=0;i<6;i++){
  const e={visualType:i,biome:2,rad:13,champion:false},g=d3SculptureCryptCreature(e),u=g.userData,clone=d3SculptureCryptCreature(e);
  assert(u.species===D3_CRYPT_SPECIES[i]&&u.clips.size===3&&u.near.length===1&&u.far.length===1,'wrong crypt asset or LOD '+i);
  assert(u.far.every(o=>!o.visible)&&u.near.every(o=>o.visible),'incorrect default crypt LOD');
  const high=active(g);u.near.forEach(o=>o.visible=false);u.far.forEach(o=>o.visible=true);const low=active(g);
  assert(high.tris>low.tris&&high.tris<24000&&low.tris<13500,'crypt LOD budget '+i+' '+JSON.stringify({high,low}));
  u.near.forEach(o=>o.visible=true);u.far.forEach(o=>o.visible=false);
  const bones=[],other=[];u.rig.traverse(o=>{if(o.isBone)bones.push(o);});clone.userData.rig.traverse(o=>{if(o.isBone)other.push(o);});
  assert(bones.length>16&&bones.every((b,j)=>b!==other[j]),'shared crypt rig');
  const names=bones.map(b=>b.name);
  if(i===1)assert(names.some(n=>n.endsWith('_jaw'))&&names.filter(n=>n.includes('digit')).length>=16&&names.some(n=>n.includes('loinclothTip')),'thrall anatomy missing');
  if(i===2)assert(names.filter(n=>n.includes('_wing')).length===8,'moth wing articulation missing');
  if(i===0||i===4)assert(names.some(n=>n.endsWith('tail3'))&&names.some(n=>n.includes('sleeveLtip')),'weighted shroud missing');
  assert((i===0||i===2||i===4)?u.hover>0:u.hover===0,'creature hover calibration');
  const before=JSON.stringify(other.map(b=>b.quaternion.toArray()));
  for(const [name,action] of u.clips){
   const poses=new Set();for(const phase of [0,.18,.39,.64,.88]){
    d3SculpturePose(g,name,phase,false);g.updateMatrixWorld(true);poses.add(JSON.stringify(bones.map(b=>b.quaternion.toArray())));
    u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const n of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1])assert(o.getVertexPosition(n,new THREE.Vector3()).toArray().every(Number.isFinite),'invalid crypt skin');}});
   }
   assert(poses.size>1,'static crypt animation '+u.species+' '+name);
  }
  assert(before===JSON.stringify(other.map(b=>b.quaternion.toArray())),'crypt clone action leaked');
  assert(d3SculptureCryptEligible(e,2)&&!d3SculptureCryptEligible({...e,boss:true},2)&&!d3SculptureCryptEligible({...e,biome:1},2),'crypt eligibility');
  cryptCreatures.push({species:u.species,bones:bones.length,high,low});
  d3SculptureDispose(g);d3SculptureDispose(clone);
 }
 const emberCreatures=[];
 for(let i=0;i<6;i++){
  const e={visualType:i,biome:1,rad:13,champion:false},g=d3SculptureEmberCreature(e),u=g.userData,clone=d3SculptureEmberCreature(e);
  assert(u.species===D3_EMBER_SPECIES[i]&&u.clips.size===3&&u.near.length===1&&u.far.length===1,'wrong Embervault asset or LOD '+i);
  assert(u.far.every(o=>!o.visible)&&u.near.every(o=>o.visible),'incorrect default Embervault LOD');
  const high=active(g);u.near.forEach(o=>o.visible=false);u.far.forEach(o=>o.visible=true);const low=active(g);
  assert(high.tris>low.tris&&high.tris<24000&&low.tris<12500,'Embervault LOD budget '+i+' '+JSON.stringify({high,low}));
  u.near.forEach(o=>o.visible=true);u.far.forEach(o=>o.visible=false);
  g.updateMatrixWorld(true);const bounds=new THREE.Box3().setFromObject(g);
  assert(u.height>18&&u.height<85&&Math.abs(bounds.min.y)<12,'Embervault physical scale '+i+' '+u.height+' '+bounds.min.y);
  const bones=[],other=[];u.rig.traverse(o=>{if(o.isBone)bones.push(o);});clone.userData.rig.traverse(o=>{if(o.isBone)other.push(o);});
  assert(bones.length>=[7,26,25,10,20,41][i]&&bones.every((b,j)=>b!==other[j]),'shared or absent Embervault rig');
  const names=bones.map(b=>b.name);
  const terminal=[['footL','footR'],['footL','footR'],['tipL0','tipL1','tipL2','tipR0','tipR1','tipR2'],[],['pawFL','pawFR','pawBL','pawBR'],['tipL0','tipL1','tipL2','tipL3','tipR0','tipR1','tipR2','tipR3']][i];
  assert(terminal.every(n=>names.some(b=>b.endsWith('_'+n))),'missing articulated feet '+i);
  assert((i===3)?u.hover>0:u.hover===0,'Embervault hover calibration');
  assert(u.nativeGaitStride>=8&&u.nativeGaitStride<=20,'native stride unavailable '+u.nativeGaitStride);
  const before=JSON.stringify(other.map(b=>b.quaternion.toArray()));
  for(const [name,action] of u.clips){
   const poses=new Set();for(const phase of [0,.18,.39,.64,.88]){
    d3SculpturePose(g,name,phase,false);g.updateMatrixWorld(true);poses.add(JSON.stringify(bones.map(b=>[b.quaternion.toArray(),b.position.toArray()])));
    u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const n of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1])assert(o.getVertexPosition(n,new THREE.Vector3()).toArray().every(Number.isFinite),'invalid Embervault skin');}});
   }
   assert(poses.size>1,'static Embervault animation '+u.species+' '+name);
  }
  assert(before===JSON.stringify(other.map(b=>b.quaternion.toArray())),'Embervault clone action leaked');
  const heat=[];u.rig.traverse(o=>{if(o.isMesh){const m=o.material;if(m?.name.includes('white-hot ember')||m?.name.includes('glowing furnace core')||m?.name.includes('molten glass optic'))heat.push(m);}});
  assert(heat.length&&heat.every(m=>m.vertexColors&&m.userData.actorLighting),'missing authored surface emission '+i);
  const motion={x:0,y:0};d3CreatureGait(u,motion,0,false,u.nativeGaitStride,true);
  for(let j=1;j<=10;j++){motion.x=u.nativeGaitStride*j/10;d3CreatureGait(u,motion,j/30,false,u.nativeGaitStride,true);}
  assert(Math.abs(u.gait.phase-1)<.00001,'physical gait drift '+i+' '+u.gait.phase);
  const motion2={x:0,y:0};u.gait=null;d3CreatureGait(u,motion2,0,false,u.nativeGaitStride,true);
  for(let j=1;j<=10;j++){motion2.y=u.nativeGaitStride*j/10/DELVE_3D_Z;d3CreatureGait(u,motion2,j/30,false,u.nativeGaitStride,true);}
  assert(Math.abs(u.gait.phase-1)<.00001,'projected gait drift '+i+' '+u.gait.phase);
  assert(d3SculptureEmberEligible(e,1)&&d3SculptureEmberEligible({...e,elite:true,champion:true},1)&&!d3SculptureEmberEligible({...e,boss:true},1)&&!d3SculptureEmberEligible({...e,elite:true},1)&&!d3SculptureEmberEligible({...e,biome:2},1),'Embervault eligibility');
  emberCreatures.push({species:u.species,bones:bones.length,height:u.height,stride:u.nativeGaitStride,high,low});
  d3SculptureDispose(g);d3SculptureDispose(clone);
 }
 const riftCreatures=[];
 for(let i=0;i<6;i++){
  const e={visualType:i,biome:3,rad:13,champion:false},g=d3SculptureRiftCreature(e),u=g.userData,clone=d3SculptureRiftCreature(e);
  assert(u.species===D3_RIFT_SPECIES[i]&&u.clips.size===3&&u.near.length===1&&u.far.length===1,'wrong Firmament asset or LOD '+i);
  assert(u.far.every(o=>!o.visible)&&u.near.every(o=>o.visible),'incorrect default Firmament LOD');
  const high=active(g);u.near.forEach(o=>o.visible=false);u.far.forEach(o=>o.visible=true);const low=active(g);
  assert(high.tris>low.tris&&high.tris<24000&&low.tris<12500,'Firmament LOD budget '+i+' '+JSON.stringify({high,low}));
  u.near.forEach(o=>o.visible=true);u.far.forEach(o=>o.visible=false);
  g.updateMatrixWorld(true);const bounds=new THREE.Box3().setFromObject(g);
  assert(u.height>18&&u.height<85&&Math.abs(bounds.min.y)<12,'Firmament physical scale '+i+' '+u.height+' '+bounds.min.y);
  const bones=[],other=[];u.rig.traverse(o=>{if(o.isBone)bones.push(o);});clone.userData.rig.traverse(o=>{if(o.isBone)other.push(o);});
  assert(bones.length>=[12,27,19,15,22,12][i]&&bones.every((b,j)=>b!==other[j]),'shared or absent Firmament rig');
  const names=bones.map(b=>b.name);
  const terminal=[['footL','footR'],['tipL0','tipL1','tipL2','tipR0','tipR1','tipR2'],['t0a','t0b','t7a','t7b'],['wingFL','wingFR','wingBL','wingBR'],['pawFL','pawFR','pawBL','pawBR'],['arcL','arcR','ribbonA','ribbonB']][i];
  assert(terminal.every(n=>names.some(b=>b.endsWith('_'+n))),'missing articulated feet '+i);
  assert(([0,2,3,5].includes(i))?u.hover>0:u.hover===0,'Firmament hover calibration');
  assert(u.nativeGaitStride>=8&&u.nativeGaitStride<=20,'native stride unavailable '+u.nativeGaitStride);
  const before=JSON.stringify(other.map(b=>b.quaternion.toArray()));
  for(const [name,action] of u.clips){
   const poses=new Set();for(const phase of [0,.18,.39,.64,.88]){
    d3SculpturePose(g,name,phase,false);g.updateMatrixWorld(true);poses.add(JSON.stringify(bones.map(b=>[b.quaternion.toArray(),b.position.toArray()])));
    u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const n of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1])assert(o.getVertexPosition(n,new THREE.Vector3()).toArray().every(Number.isFinite),'invalid Firmament skin');}});
   }
   assert(poses.size>1,'static Firmament animation '+u.species+' '+name);
  }
  assert(before===JSON.stringify(other.map(b=>b.quaternion.toArray())),'Firmament clone action leaked');
  const heat=[];u.rig.traverse(o=>{if(o.isMesh){const m=o.material;if(m?.name.includes('cyan inner lumen')||m?.name.includes('violet inner lumen')||m?.name.includes('eye catchlight'))heat.push(m);}});
  assert(heat.length&&heat.every(m=>m.vertexColors&&m.userData.actorLighting),'missing authored surface emission '+i);
  const motion={x:0,y:0};d3CreatureGait(u,motion,0,false,u.nativeGaitStride,true);
  for(let j=1;j<=10;j++){motion.x=u.nativeGaitStride*j/10;d3CreatureGait(u,motion,j/30,false,u.nativeGaitStride,true);}
  assert(Math.abs(u.gait.phase-1)<.00001,'physical gait drift '+i+' '+u.gait.phase);
  const motion2={x:0,y:0};u.gait=null;d3CreatureGait(u,motion2,0,false,u.nativeGaitStride,true);
  for(let j=1;j<=10;j++){motion2.y=u.nativeGaitStride*j/10/DELVE_3D_Z;d3CreatureGait(u,motion2,j/30,false,u.nativeGaitStride,true);}
  assert(Math.abs(u.gait.phase-1)<.00001,'projected gait drift '+i+' '+u.gait.phase);
  assert(d3SculptureRiftEligible(e,3)&&d3SculptureRiftEligible({...e,elite:true,champion:true},3)&&!d3SculptureRiftEligible({...e,boss:true},3)&&!d3SculptureRiftEligible({...e,elite:true},3)&&!d3SculptureRiftEligible({...e,biome:2},3),'Firmament eligibility');
  riftCreatures.push({species:u.species,bones:bones.length,height:u.height,stride:u.nativeGaitStride,high,low});
  d3SculptureDispose(g);d3SculptureDispose(clone);
 }
 const guardians=[];
 const regional=[
  ['root_sentinel','bramble_warden','elder_grove'],['cinder_guard','ash_knight','magma_heart'],
  ['crypt_keeper','spectral_knight'],['rift_watcher','star_eater','unmade']
 ];
 for(let kind=0;kind<4;kind++)for(let i=0;i<regional[kind].length;i++){
  const e={biome:kind,boss:true,elite:true,bossIndex:i,rad:32},g=d3SculptureGuardian(e),u=g.userData,echo=d3SculptureGuardian({...e,boss:false,bossElite:true});
  assert(u.species===regional[kind][i]&&u.clips.size===5&&u.near.length===(kind===0&&i===2?2:1)&&u.far.length===u.near.length,'wrong guardian catalog or LOD '+i);
  assert(u.near.every(o=>o.visible)&&u.far.every(o=>!o.visible)&&echo.userData.far.every(o=>o.visible),'guardian LOD not selected by role');
  const high=active(g),low=active(echo);
  assert(high.tris>low.tris&&high.tris<(kind?42000:60000)&&low.tris<(kind?20500:34000),'guardian triangle budget '+JSON.stringify({high,low}));
  const bones=[],other=[];u.rig.traverse(o=>{if(o.isBone)bones.push(o);});echo.userData.rig.traverse(o=>{if(o.isBone)other.push(o);});
  assert(bones.length===[[38,32,47],[26,28,24],[19,28],[10,14,22]][kind][i]&&bones.length===other.length&&bones.every((b,j)=>b!==other[j]),'missing independent guardian bones '+u.species);
  const before=JSON.stringify(other.map(b=>b.quaternion.toArray()));
  for(const [name,action] of u.clips){
   const poses=new Set();for(const phase of [0,.17,.39,.61,.86]){
    d3SculpturePose(g,name,phase,false);g.updateMatrixWorld(true);poses.add(JSON.stringify(bones.map(b=>b.quaternion.toArray())));
    u.rig.traverseVisible(o=>{if(o.isSkinnedMesh){o.skeleton.update();for(const n of [0,Math.floor(o.geometry.attributes.position.count/2),o.geometry.attributes.position.count-1])assert(o.getVertexPosition(n,new THREE.Vector3()).toArray().every(Number.isFinite),'invalid guardian skin '+u.species);}});
   }
   assert(poses.size>1,'static guardian clip '+u.species+' '+name);
  }
  assert(before===JSON.stringify(other.map(b=>b.quaternion.toArray())),'guardian clone action leaked');
  assert(d3SculptureGuardianEligible(e,kind)&&d3SculptureGuardianEligible({...e,boss:false,bossElite:true},kind),'guardian eligibility');
  assert(!d3SculptureGuardianEligible(e,(kind+1)%4)&&!d3SculptureGuardianEligible({...e,boss:false,elite:true,champion:true},kind),'unrelated actor');
  for(const idx of [-1,.5,regional[kind].length])assert(!d3SculptureGuardianEligible({...e,bossIndex:idx},kind),'invalid boss index');
  const route=d3BestiarySpec({cat:'Enemies',id:'boss_'+kind+'_'+i});
  assert(route?.catalog===D3_WARDENS[kind].catalog&&route.index===i&&route.biome===kind&&route.boss,'missing bestiary entry '+u.species);
  assert(u.strike>0&&u.strike<1,'missing sweep frame');
  if(kind===3)assert(Math.abs(u.rig.position.y+D3_SCULPTURE_ASSETS[route.catalog].modules.get(u.species).box.min.y*u.rig.scale.y-10)<.001,'Rift hover height');
  guardians.push({species:u.species,bones:bones.length,high,low});d3SculptureDispose(g);d3SculptureDispose(echo);
 }
 assert(d3SculptureRegent({biome:2,boss:true,bossIndex:2},2),'wrong boss mapping');
 assert(!d3SculptureRegent({biome:1,boss:true,bossIndex:2},1)&&!d3SculptureRegent({biome:2,boss:true,bossIndex:1},2),'other bosses changed');
 ({stats,anim,landmarks,cover,forest,cryptCreatures,emberCreatures,riftCreatures,guardians,boss:active(boss)})
 `,env);
 console.log('Blackglass standalone asset loading, all ten outfits, eighteen weapon states per outfit, twenty-four hero/regent clips and articulated bow string, cloth/finger skinning, twenty-four independently animated forest, Embervault, Crypt and Firmament creatures with near/far LOD, three independently rigged guardian models with fifteen clips, and landmark footprints/distance meshes passed.',JSON.stringify(result));
})().catch(e=>{console.error(e);process.exit(1)});
