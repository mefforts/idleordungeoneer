/* Blackglass: original rigged, textured sculpture assets. This layer never writes
   simulation coordinates or stats. Classic models remain available while loading,
   for older devices, and for the full selection of classic appearance shapes. */
const D3_SCULPTURE_ASSETS={hero:{state:'idle'},regent:{state:'idle'},landmarks:{state:'idle'}};
const D3_SCULPTURE_WARDROBES=['wayfarer','oathbound','riftwarden'];
const D3_SCULPTURE_LANDMARKS={2:{1:'arch',2:'column',3:'ruin',4:'tomb',7:'tomb',9:'brazier',11:'brazier'},3:{7:'rime'}};
let d3SculpturePayload=null;
const D3_SCULPTURE_FLOORS={state:'idle',textures:{}};
function d3SculptureEnabled(){return data.sculptureDetail!==false&&!delve3D?.sculptureFailed;}
function d3SculptureRequest(key){
 const a=D3_SCULPTURE_ASSETS[key];if(a.state!=='idle')return a.promise;
 a.state='loading';
 a.promise=(async()=>{
  if(!THREE.SculptureLoader||typeof DecompressionStream!=='function')throw Error('Detailed renderer unavailable');
  if(!d3SculpturePayload)d3SculpturePayload=JSON.parse(document.getElementById('sculptureAssets').textContent);
  const binary=atob(d3SculpturePayload[key]),bytes=new Uint8Array(binary.length);
  for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const gltf=await new THREE.SculptureLoader().parseAsync(await new Response(stream).arrayBuffer(),'');
  if(key==='landmarks'){
   a.modules=new Map();gltf.scene.updateMatrixWorld(true);
   gltf.scene.traverse(o=>{if(o.userData.landmark){const box=new THREE.Box3().setFromObject(o),size=box.getSize(new THREE.Vector3());a.modules.set(o.userData.landmark,{object:o,box,size});}});
   if(!a.modules.size)throw Error('Landmark catalog empty');
  }
  a.gltf=gltf;a.state='ready';delete d3SculpturePayload[key];return gltf;
 })().catch(error=>{a.state='failed';a.error=String(error);return null;});
 return a.promise;
}
function d3SculptureReady(key){return D3_SCULPTURE_ASSETS[key].state==='ready';}
function d3SculptureLighting(d){
 if(d.sculptureLighting)return;
 // Tiny hand-painted reflection environment for polished edges, not a scene skybox.
 const c=document.createElement('canvas');c.width=256;c.height=128;
 const g=c.getContext('2d'),v=g.createLinearGradient(0,0,0,128);
 v.addColorStop(0,'#a5c1d9');v.addColorStop(.35,'#677b93');v.addColorStop(.53,'#454656');v.addColorStop(1,'#222330');g.fillStyle=v;g.fillRect(0,0,256,128);
 for(const [x,y,r,col] of [[48,35,38,'#f9dfc3'],[190,41,24,'#93c6db']]){
  const a=g.createRadialGradient(x,y,1,x,y,r);a.addColorStop(0,col);a.addColorStop(.22,col+'aa');a.addColorStop(1,col+'00');g.fillStyle=a;g.fillRect(x-r,y-r,r*2,r*2);
 }
 const tex=new THREE.CanvasTexture(c);tex.colorSpace=THREE.SRGBColorSpace;tex.mapping=THREE.EquirectangularReflectionMapping;
 const pmrem=new THREE.PMREMGenerator(d.renderer);d.sculptureLighting=pmrem.fromEquirectangular(tex);pmrem.dispose();tex.dispose();
 d.scene.environment=d.sculptureLighting.texture;
}
function d3SculptureTint(material,chosen,base,strength=.75){
 const color=new THREE.Color(chosen),reference=new THREE.Color(base);
 for(const channel of ['r','g','b'])material.color[channel]*=THREE.MathUtils.clamp(1+(color[channel]/Math.max(.03,reference[channel])-1)*strength,.30,2.8);
}
function d3SculptureHero(spec){
 const root=d3SculptureActor('hero'),u=root.userData,look=spec.look;
 const tier=Number(spec.kit.split('_')[1])||1,kit=D3_SCULPTURE_WARDROBES[tier-1],palette=D3_KITS[spec.kit];
 const discipline=spec.kit.split('_')[0],slotKit=slot=>{
  if(discipline==='melee'&&tier===1&&/^(chest|headgear|shoulders)/.test(slot))return 'oathbound';
  if(discipline==='ranged'&&tier>1&&/^(headgear|hands|shoulders)/.test(slot))return 'wayfarer';
  if(discipline==='magic'&&tier>1&&/^(neck|cloak)/.test(slot))return 'riftwarden';
  if(discipline==='magic'&&tier===1&&/^(neck|cloak)/.test(slot))return 'oathbound';
  return kit;
 };
 u.lookKey=spec.key;u.kit=spec.kit;u.wardrobe=kit;u.slots=[];u.ownedMaterials=new Set();
 const materials=new Map();
 u.rig.traverse(o=>{
  const {asset_set:set,equip_slot:slot}=o.userData;if(!set||!slot)return;
  u.slots.push(o);
  if(set==='base')o.visible=slot!=='hair'||!spec.kit;
  else if(set==='weapons')o.visible=false;
  else o.visible=set===slotKit(slot)&&(slot!=='headgear'||!!spec.kit);
  if(!o.visible&&set!=='weapons')return;
  o.traverse(m=>{
   if(!m.isMesh||!m.material?.color)return;
   const orig=m.material,n=orig.name.toLowerCase(),key=set+':'+slot+':'+orig.uuid;
   let mat=materials.get(key);
   if(!mat){
    mat=orig.clone();materials.set(key,mat);u.ownedMaterials.add(mat);
    if(set==='base'){
     if(n.includes('complexion'))d3SculptureTint(mat,look.skinColor,D3_BASE_LOOK.skinColor,1);
     else if(n.includes('hair'))d3SculptureTint(mat,look.hairColor,D3_BASE_LOOK.hairColor,1);
     else if(n.includes('iris'))d3SculptureTint(mat,look.eyeColor,'#3f9d6e',.95);
    }else if(set!=='weapons'){
     const textile=/cloth|wine|cloak/.test(n),leather=n.includes('leather'),metal=/iron|silver/.test(n);
     if(textile)d3SculptureTint(mat,palette?palette[4]:slot.startsWith('legs')?look.legsColor:look.chestColor,'#727a6e',.65);
     else if(leather)d3SculptureTint(mat,palette?palette[5]:look.bootsColor,'#93704f',.6);
     else if(metal&&palette)d3SculptureTint(mat,palette[0],'#819292',.58);
    }
    if(set==='weapons')mat.userData.sculptureRest=mat.color.toArray();
   }
   m.material=mat;
  });
 });
 u.bow=new THREE.Group();u.bow.scale.setScalar(.024);u.bow.visible=false;
 let socket;u.rig.traverse(o=>{if(o.isBone&&o.name.replace(/[^a-zA-Z0-9]/g,'')==='weaponR')socket=o;});
 if(socket){socket.add(u.bow);u.bow.position.x=-.26;}
 u.bowFixture={userData:{weapons:u.bow,offhand:new THREE.Group(),weapon:''}};
 return root;
}
function d3SculptureActor(key){
 const a=D3_SCULPTURE_ASSETS[key],root=new THREE.Group(),hero=key==='hero';
 d3Shadow(root,hero?58:90,hero?40:68);
 const body=d3Body(root),rig=THREE.SculptureClone(a.gltf.scene);
 body.add(rig);rig.scale.setScalar(hero?42:43);
 if(hero)root.scale.setScalar(1.17);
 const mixer=new THREE.AnimationMixer(rig),clips=new Map();
 for(const c of a.gltf.animations){const label=c.name.split(' • ')[1];if(label)clips.set(label,mixer.clipAction(c));}
 // Per-frame skinned bounding boxes are not needed: the simulation already
 // culls the actor group using world coordinates. Avoid clipping animated cloth.
 rig.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false;});
 root.userData={sculpture:key,body,rig,mixer,clips,action:null,animation:'',height:hero?78:98,large:!hero};
 return root;
}
function d3SculptureEquip(root,weapon,tier=1){
 const u=root.userData,key=weapon+':'+tier;if(key===u.weapon)return;
 u.weapon=key;const selection={sword:'longsword',shield:'longsword',polearm:'glaive',greatsword:'greatsword',staff:'staff'}[weapon];
 for(const o of u.slots)if(o.userData.asset_set==='weapons'){
  o.visible=o.userData.equip_slot===selection||(weapon==='shield'&&o.userData.equip_slot==='shield');
  if(o.visible)o.traverse(m=>{const mat=m.material;if(!mat?.userData.sculptureRest)return;mat.color.fromArray(mat.userData.sculptureRest);if(/iron|silver/.test(mat.name.toLowerCase()))d3SculptureTint(mat,D3_WEAPON_MATERIALS[Math.max(0,Math.min(2,tier-1))][0],D3_WEAPON_MATERIALS[0][0],.7);});
 }
 u.bow.visible=weapon==='bow';
 if(u.bow.visible)d3EquipHero(u.bowFixture,'bow',tier);
}
function d3SculpturePose(root,name,phase,loop=true){
 const u=root.userData,action=u.clips.get(name)||u.clips.values().next().value;if(!action)return;
 if(u.action!==action){u.action?.stop();u.action=action;u.animation=name;action.reset().play();action.paused=true;}
 const duration=action.getClip().duration;
 action.time=loop?((phase%duration)+duration)%duration:Math.max(0,Math.min(.999,phase))*duration;
 u.mixer.update(0);
}
function d3SculpturePosition(g,e,isPlayer){
 const u=g.userData,body=u.body,t=game.frame,still=reducedMotion();
 if(isPlayer){
  d3SculptureEquip(g,data.weaponType,typeof weaponArtTier==='function'?weaponArtTier():1);
  const move=Math.hypot(e.vx||0,e.vy||0)>.08,aim=e.aimTarget?e.aimAngle:move?Math.atan2(e.vy,e.vx):e.facing<0?Math.PI:0;
  body.rotation.y=Math.atan2(Math.cos(aim),Math.sin(aim));
  if(still)d3SculpturePose(g,'drawn weapon',0);
  else if(e.hp<=0||game.status==='dead')d3SculpturePose(g,'collapse',.99,false);
  else if(e.dashTime>0)d3SculpturePose(g,'sidestep',t*1.8);
  else if(e.attackPose>0)d3SculpturePose(g,data.weaponType==='shield'?'brace':'crescent slash',1-clamp(e.attackPose/.38,0,1),false);
  else if(move)d3SculpturePose(g,'forward',t*1.25);
  else d3SculpturePose(g,data.weaponType==='shield'?'brace':'drawn weapon',t);
  g.visible=!(e.invuln>0&&!still&&!game.menuPaused&&Math.sin(t*38)>0);
 }else{
  body.rotation.y=Math.atan2(game.player.x-e.x,game.player.y-e.y);
  const cast=e.cast,progress=cast?1-clamp((cast.windup||0)/Math.max(.01,cast.total||1),0,1):0;
  if(still)d3SculpturePose(g,'float',0);
  else if(cast)d3SculpturePose(g,'invocation',progress,false);
  else if(e.charge?.remaining>0||e.hitPose>0)d3SculpturePose(g,'oath cleave',t*1.4);
  else d3SculpturePose(g,'float',t);
  g.scale.setScalar(1.18+(e.bossIndex||0)*.20);
 }
}
function d3SculptureDispose(g){
 if(!g?.userData.sculpture)return;
 const u=g.userData;u.mixer.stopAllAction();u.mixer.uncacheRoot(u.rig);
 const skeletons=new Set();u.rig.traverse(o=>{if(o.isSkinnedMesh)skeletons.add(o.skeleton);});
 for(const s of skeletons)s.dispose();
 for(const m of u.ownedMaterials||[])m.dispose();
}
function d3SculptureLandmarkName(kind,index){return D3_SCULPTURE_LANDMARKS[kind]?.[index]||'';}
function d3SculptureScenery(kind,o){
 const legacy=d3CachedScenery(kind,o),name=d3SculptureLandmarkName(kind,o.index);
 const mod=D3_SCULPTURE_ASSETS.landmarks.modules?.get(name);
 if(!mod)return legacy;
 const root=new THREE.Group(),detail=mod.object.clone(true),meta=legacy.userData;
 const sx=meta.width/Math.max(.001,mod.size.x),sy=meta.height/Math.max(.001,mod.size.y),sz=meta.depth/Math.max(.001,mod.size.z);
 detail.scale.set(sx,sy,sz);detail.position.set(-(mod.box.min.x+mod.box.max.x)*.5*sx,-mod.box.min.y*sy,-(mod.box.min.z+mod.box.max.z)*.5*sz);
 root.add(detail);d3Shadow(root,91,63);root.userData={...meta,sculptureLandmark:name};root.rotation.copy(legacy.rotation);root.scale.copy(legacy.scale);d3LandmarkPool(root,kind,o.index);return root;
}
function d3SculptureRegent(e,kind){return (e.biome??kind)===2&&e.boss===true&&(e.bossIndex||0)===2;}

function d3SculptureRequestFloor(){
 const a=D3_SCULPTURE_FLOORS;if(a.state!=='idle')return;
 a.state='loading';
 if(!d3SculpturePayload)d3SculpturePayload=JSON.parse(document.getElementById('sculptureAssets').textContent);
 Promise.all(['crypt-stone','crypt-court'].map(async key=>{
  const tex=await new THREE.TextureLoader().loadAsync('data:image/jpeg;base64,'+d3SculpturePayload[key]);
  tex.wrapS=tex.wrapT=THREE.MirroredRepeatWrapping;tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=2;a.textures[key]=tex;delete d3SculpturePayload[key];
 })).then(()=>a.state='ready').catch(()=>a.state='failed');
}
function d3SculptureFloor(stage){return D3_SCULPTURE_FLOORS.state==='ready'?D3_SCULPTURE_FLOORS.textures[stage===3?'crypt-court':'crypt-stone']:null;}
