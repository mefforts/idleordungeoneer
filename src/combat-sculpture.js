/* Blackglass: original rigged, textured sculpture assets. This layer never writes
   simulation coordinates or stats. Classic models remain available while loading,
   for older devices, and for the full selection of classic appearance shapes. */
const D3_SCULPTURE_ASSETS={hero:{state:'idle'},heroCombat:{state:'idle'},regent:{state:'idle'},landmarks:{state:'idle'},foundry:{state:'idle'},rift:{state:'idle'},forest:{state:'idle'},cryptCreatures:{state:'idle'},emberCreatures:{state:'idle'},riftCreatures:{state:'idle'},grove:{state:'idle'},guardians:{state:'idle'},emberGuardians:{state:'idle'},cryptGuardians:{state:'idle'},riftGuardians:{state:'idle'},understory:{state:'idle'}};
const D3_SCULPTURE_WARDROBES=['wayfarer','oathbound','riftwarden'];
const D3_SCULPTURE_LANDMARKS={0:{0:'ancient_oak',1:'weathered_shrine',2:'standing_stone',3:'moss_boulder',4:'twisted_oak',5:'hollow_stump',6:'fallen_log',7:'rooted_menhir',8:'woodland_ferns',9:'toadstool_colony',10:'root_tangle',11:'moss_plinth'},1:{0:'iron_furnace',1:'foundry_arch',2:'obsidian_pillar',3:'coal_boulder',4:'smelting_furnace',5:'coal_cart',6:'pipework',7:'basalt_columns',8:'slag_heap',9:'chimney',10:'foundry_wall',11:'ember_monolith'},2:{0:'grave_marker',1:'arch',2:'column',3:'ruin',4:'tomb',5:'mausoleum',6:'dead_tree',7:'grave_cluster',8:'bone_heap',9:'votive_candles',10:'fallen_effigy',11:'brazier'},3:{0:'crystal_pinnacle',1:'astral_gateway',2:'split_spire',3:'shard_boulder',4:'crystal_arch',5:'armillary',6:'astral_obelisk',7:'shard_cluster',8:'star_dais',9:'broken_bridge',10:'split_column',11:'moon_marker'}};
// Each catalog has its own inert DOM payload. Read and release only the
// bytes needed for the currently visible biome or inspection. Never parse
// a giant JSON dictionary or retain two copies of every compressed model.
function d3SculptureEncoded(key){
 const node=document.getElementById('sculptureAsset-'+key);
 if(!node||!node.textContent)throw Error('Missing detailed asset: '+key);
 return node.textContent;
}
function d3SculptureRelease(key){document.getElementById('sculptureAsset-'+key)?.remove();}
function d3SculptureDecode(key){
 const text=d3SculptureEncoded(key),end=text.endsWith('==')?2:text.endsWith('=')?1:0;
 const bytes=new Uint8Array(text.length/4*3-end);
 // Decode bounded base64 slices on both desktop and older mobile engines.
 // Intermediate binary strings remain small instead of duplicating a GLB.
 for(let i=0,offset=0;i<text.length;i+=65536){
  const binary=atob(text.slice(i,i+65536));
  for(let j=0;j<binary.length;j++)bytes[offset++]=binary.charCodeAt(j);
 }
 return bytes;
}
// Shared byte-identical images are loaded only on the first catalog that uses them.
let d3SculptureSharedImageBytes;
function d3SculptureRestoreImages(buffer){
 const v=new DataView(buffer);
 if(buffer.byteLength<12)throw Error('Short shared-image catalog');
 const size=v.getUint32(4,true),count=v.getUint32(8,true),header=12+count*12;
 if(!count||count>100000||size!==buffer.byteLength-header||size<12)throw Error('Invalid shared-image table');
 const result=buffer.slice(header),dst=new Uint8Array(result),inner=new DataView(result);
 if(![0x324c4742,0x46546c67].includes(inner.getUint32(0,true)))throw Error('Invalid inner catalog');
 if(!d3SculptureSharedImageBytes){
  d3SculptureSharedImageBytes=d3SculptureDecode('sharedImages');
  d3SculptureRelease('sharedImages');
 }
 const dictionary=d3SculptureSharedImageBytes;
 let previous=0;
 for(let i=0;i<count;i++){
  const p=12+i*12,off=v.getUint32(p,true),n=v.getUint32(p+4,true),source=v.getUint32(p+8,true);
  if(!n||off<previous||off<28||off+n>size||source+n>dictionary.length)throw Error('Invalid shared-image span');
  for(let j=off;j<off+n;j++)if(dst[j]!==0)throw Error('Unexpected shared-image data');
  dst.set(dictionary.subarray(source,source+n),off);previous=off+n;
 }
 return result;
}
// Restore exact GLB bytes from a losslessly preconditioned gzip. BGL2 is
// a bounded stream table, never executable content and never an external
// decoder dependency. Old, plain gzip GLBs still load unchanged.
function d3SculptureRestore(buffer){
 const packed=new Uint8Array(buffer),v=new DataView(buffer);
 if(packed.length<12)throw Error('Short detailed catalog');
 const magic=v.getUint32(0,true);
 if(magic===0x46546c67)return buffer;
 if(magic===0x334c4742)return d3SculptureRestore(d3SculptureRestoreImages(buffer));
 if(magic!==0x324c4742)throw Error('Unknown detailed catalog encoding');
 const size=v.getUint32(4,true),count=v.getUint32(8,true),header=12+count*16;
 if(header>packed.length||size!==packed.length-header||count>100000)throw Error('Invalid stream table');
 const output=buffer.slice(header),dst=new Uint8Array(output),words=new DataView(output),rows=[];
 for(let i=0;i<count;i++){
  const p=12+i*16,off=v.getUint32(p,true),n=v.getUint32(p+4,true),parts=v.getUint8(p+8),width=v.getUint8(p+9),mode=v.getUint8(p+10),scale=v.getUint32(p+12,true),stride=parts*width,len=n*stride;
  if(!n||!parts||parts>16||![1,2,4].includes(width)||mode<1||mode>5||off+len>size||off<28||(mode>=4&&(width!==4||!scale)))throw Error('Invalid stream span');
  rows.push([off,n,parts,width,mode,scale,stride,len]);
 }
 rows.sort((a,b)=>a[0]-b[0]);
 for(let i=0;i<rows.length;i++){
  const [off,n,parts,width,mode,scale,stride,len]=rows[i];
  if(i&&off<rows[i-1][0]+rows[i-1][7])throw Error('Overlapping stream spans');
  for(let k=0;k<stride;k++){
   let from=header+off+k*n,to=off+k;
   for(let j=0;j<n;j++,to+=stride)dst[to]=packed[from+j];
  }
  if(mode===1)continue;
  const read=width===1?p=>words.getUint8(p):width===2?p=>words.getUint16(p,true):p=>words.getUint32(p,true);
  const write=width===1?(p,x)=>words.setUint8(p,x):width===2?(p,x)=>words.setUint16(p,x,true):(p,x)=>words.setUint32(p,x,true);
  if(mode!==4)for(let k=0;k<parts;k++){
   let prior=read(off+k*width),p=off+k*width+stride;
   for(let j=1;j<n;j++,p+=stride){const word=read(p),next=mode===2?(prior^word):(prior+word);write(p,next);prior=read(p);}
  }
  if(mode>=4)for(let p=off;p<off+len;p+=4)words.setFloat32(p,words.getInt32(p,true)/scale,true);
 }
 if(words.getUint32(0,true)!==0x46546c67||words.getUint32(8,true)!==size)throw Error('Restored GLB header is invalid');
 return output;
}
const D3_SCULPTURE_FLOORS={state:'idle',groveState:'idle',foundryState:'idle',riftState:'idle',textures:{}};
const D3_FOREST_SPECIES=['mossling','moss_beetle','walking_sapling','capling','bramble_hound','root_crawler'];
// World units are calibrated to the classic species' physical dimensions.
// The combat simulation, effective radius and spawn coordinates stay unchanged.
const D3_FOREST_SCALES=[40,42,35,39,34,35];
const D3_CRYPT_SPECIES=['shade','bone_thrall','grave_moth','bone_scarab','shroudling','grave_crawler'];
const D3_CRYPT_SCALES=[39,37,28,41,44,33],D3_CRYPT_HOVER=[8,0,15,0,6,0];
// Existing Foundry creature identities retain their original combat stats.
const D3_EMBER_SPECIES=['emberling','ash_imp','slag_beetle','soot_wisp','furnace_hound','obsidian_crawler'];
const D3_EMBER_SCALES=[34,32,40,32,26,33],D3_EMBER_HOVER=[0,0,0,7,0,0];
// Existing Firmament visualType identities, their original rig replacements.
const D3_RIFT_SPECIES=['riftling','shard_crawler','astral_jelly','star_moth','void_hound','rift_wisp'];
const D3_RIFT_SCALES=[34,36,34,28,31,34],D3_RIFT_HOVER=[6,0,7,8,0,8];
const D3_GUARDIANS=['root_sentinel','bramble_warden','elder_grove'];
const D3_GUARDIAN_HEIGHTS=[100,98,148];
// In portrait framing the slender Sovereign occupies a smaller area than
// his retainers at their old uniform scale. Reserve his actual crown height.
const D3_REGENT_HEIGHT=137;
// Indexed by native biome and by wave. The Pale Sovereign keeps its
// separate rig. An unknown index must never substitute a different actor.
const D3_WARDENS=[
 {catalog:'guardians',species:D3_GUARDIANS,heights:D3_GUARDIAN_HEIGHTS,strike:[.64,.64,.64]},
 {catalog:'emberGuardians',species:['cinder_guard','ash_knight','magma_heart'],heights:[115,126,131],strike:[.786,.771,.773]},
 {catalog:'cryptGuardians',species:['crypt_keeper','spectral_knight'],heights:[124,124,D3_REGENT_HEIGHT],strike:[.80,.80]},
 {catalog:'riftGuardians',species:['rift_watcher','star_eater','unmade'],heights:[113,107,131],hover:10,strike:[.39,.39,.39]}
];
function d3GuardianCatalog(key){return D3_WARDENS.some(row=>row.catalog===key);}
function d3SculptureEnabled(){return data.sculptureDetail!==false&&!delve3D?.sculptureFailed;}
function d3SculptureRequest(key){
 const a=D3_SCULPTURE_ASSETS[key];if(a.state!=='idle')return a.promise;
 a.state='loading';
 a.promise=(async()=>{
  if(!THREE.SculptureLoader||typeof DecompressionStream!=='function')throw Error('Detailed renderer unavailable');
  const bytes=d3SculptureDecode(key);
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const gltf=await new THREE.SculptureLoader().parseAsync(d3SculptureRestore(await new Response(stream).arrayBuffer()),'');
  if(key==='landmarks'||key==='foundry'||key==='rift'||key==='grove'||key==='forest'||key==='cryptCreatures'||key==='emberCreatures'||key==='riftCreatures'||d3GuardianCatalog(key)||key==='understory'){
   a.modules=new Map();gltf.scene.updateMatrixWorld(true);
   gltf.scene.traverse(o=>{const id=(key==='forest'||key==='cryptCreatures'||key==='emberCreatures'||key==='riftCreatures'||d3GuardianCatalog(key))?o.userData.creature:o.userData.landmark;if(id){const box=new THREE.Box3().setFromObject(o),size=box.getSize(new THREE.Vector3());a.modules.set(id,{object:o,box,size});}});
   if(!a.modules.size)throw Error('Sculpture catalog empty: '+key);
  }
  if(d3GuardianCatalog(key)){
   const row=D3_WARDENS.find(r=>r.catalog===key);
   for(const species of row.species){
    if(!a.modules.has(species))throw Error('Missing guardian '+species);
    for(const action of ['idle','travel','attack','invocation','stagger'])
     if(!gltf.animations.some(c=>c.name===species+' • '+action))throw Error('Missing guardian clip '+species+' '+action);
   }
  }
  if(typeof d3RegaliaPrepare==='function'&&(key==='hero'||key==='heroCombat'))await d3RegaliaPrepare(key);
  a.gltf=gltf;a.state='ready';d3SculptureRelease(key);return gltf;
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
// Retain the original painted ink of the starter. For custom dyes work
// from value, so deep blue lacquer can turn gold without flattening its
// dark roots, directional grain, or raised bands of specular light.
function d3SculptureHairTint(mat,hue){
 if(hue!==D3_BASE_LOOK.hairColor)mat.userData.dye={kind:'hair',hue};
}
function d3SculptureDye(shader,dye){
 const hair=dye.kind==='hair';
 shader.uniforms.dyedTone={value:new THREE.Color(dye.hue)};
 shader.fragmentShader='uniform vec3 dyedTone;\n'+shader.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
 float pigment=max(.0,dot(diffuseColor.rgb,vec3(.2126,.7152,.0722)));
 ${hair?`
 float fiber=clamp(pigment*94.,0.,10.);
 float body=pow(fiber,.65)*.29;
 float glint=smoothstep(2.,9.,fiber);
 diffuseColor.rgb=mix(diffuseColor.rgb*.64,dyedTone*body,.96)+glint*vec3(.077,.09,.13);`:`
 float grain=clamp(pigment*11.,0.,3.);
 diffuseColor.rgb=diffuseColor.rgb*.12+dyedTone*grain*.68;`}
 `);
}
// Every leather panel has its own equipment slot. Editing a boot should
// never recolor trousers, scabbard straps or gloves.
function d3TravelDye(mat,name,slot,look){
 const region=slot.split('.')[0];
 if(name==='leather'||name.includes('welt leather')||name==='cloth'){
  // Thigh lames follow the hip joint. Only the plates use leather in
  // that slot, while belt, pouch and edging use the dark leather.
  const leg=region==='legs'||slot==='waist'&&name==='leather';
  const field=region==='chest'||region==='shoulders'?'chestColor':leg?'legsColor':region==='boots'?'bootsColor':'';
  if(field&&look[field]!==D3_BASE_LOOK[field])mat.userData.dye={kind:'leather',hue:look[field]};
 }
 // The red pilgrim scarf and its dyed bindings remain the hero's signature.
 if(/cloth|wine|cloak/.test(name))d3SculptureTint(mat,D3_BASE_LOOK.chestColor,'#727a6e',.65);
}
// Armor palettes read as dyed fabric and alloy rather than opaque candy
// coatings; preserve the progression hue with perceptual luminance and
// apply only to selected equipment, never the player's chosen complexion,
// hair, eyes or base customization colors.
function d3ForgedPaletteColor(chosen,neutral=.35){
 const c=new THREE.Color(chosen),Y=c.r*.2126+c.g*.7152+c.b*.0722;
 return c.lerp(new THREE.Color().setRGB(Y,Y,Y),neutral);
}
// A restrained stylized contour catches light on dark armor and creature silhouettes.
// Retain painted vertex colours, PBR normals/metal and physical shadows beneath it.
function d3SculptureActorLight(mat,combat=true,subject=false,response=null){
 if(!mat?.isMeshStandardMaterial||mat.userData.actorLighting)return;
 mat.userData.actorLighting=true;mat.userData.actorSubject=!!(combat&&subject);
 const ember=mat.name.includes('Embervault bestiary'),rift=mat.name.includes('Firmament bestiary'),heat=ember?mat.name.includes('white-hot ember')?.86:mat.name.includes('glowing furnace core')?.62:mat.name.includes('molten glass optic')?.46:0:rift?mat.name.includes('cyan inner lumen')?.49:mat.name.includes('violet inner lumen')?.40:mat.name.includes('eye catchlight')?.075:0:0;
 // Native vertex pigment is the actual orange/amber fracture color.
 // Suppress the generic GLTF constant emission and radiate the pigment in
 // the same surface shader, preserving the hand-painted warm hue.
 if(heat&&mat.emissive)mat.emissive.setRGB(0,0,0);
 mat.envMapIntensity=combat?(subject?1.17:1.20):1.48;
 mat.onBeforeCompile=shader=>{
  if(mat.userData.dye)d3SculptureDye(shader,mat.userData.dye);
  if(combat){d3PaintStageMaterial(shader,true,subject,heat,response);return;}
  // Inspection is an independent three-point studio with its own exposure.
  shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>', `#include <opaque_fragment>
vec3 contourN=normalize(normal);float facing=clamp(dot(contourN,normalize(vViewPosition)),0.0,1.0);
float contourEdge=pow(1.0-facing,2.05);
float contourKey=smoothstep(-.65,.8,contourN.x+contourN.y*.75);
float value=dot(gl_FragColor.rgb,vec3(.2126,.7152,.0722));
float bounce=1.0-smoothstep(.018,.21,value);
gl_FragColor.rgb+=diffuseColor.rgb*bounce*.16;
${heat?`gl_FragColor.rgb+=diffuseColor.rgb*${heat.toFixed(3)};`:''}
gl_FragColor.rgb+=contourEdge*mix(vec3(.044,.083,.129),vec3(.16,.121,.074),contourKey)*.82;
vec3 portraitLinear=max(vec3(0.0),gl_FragColor.rgb)*.90;
gl_FragColor.rgb=clamp((portraitLinear*(2.51*portraitLinear+.03))/(portraitLinear*(2.43*portraitLinear+.59)+.14),0.0,1.0);
`);
 };
 mat.customProgramCacheKey=()=> 'blackglass-painted-actor-v1:'+combat+':'+subject+':'+heat+':'+(mat.userData.dye?.kind||'');mat.needsUpdate=true;
}
function d3SculptureHero(spec,combat=false){
 const root=d3SculptureActor(combat?'heroCombat':'hero'),u=root.userData,look=spec.look;
 const tier=Number(spec.kit.split('_')[1])||1,kit=D3_SCULPTURE_WARDROBES[tier-1],palette=D3_KITS[spec.kit];
 const discipline=spec.kit.split('_')[0],slotKit=slot=>{
  if(discipline==='melee'&&tier===1&&/^(chest|headgear|shoulders)/.test(slot))return 'oathbound';
  if(discipline==='ranged'&&tier>1&&/^(headgear|hands|shoulders)/.test(slot))return 'wayfarer';
  if(discipline==='magic'&&tier>1&&/^(neck|cloak)/.test(slot))return 'riftwarden';
  if(discipline==='magic'&&tier===1&&/^(neck|cloak)/.test(slot))return 'oathbound';
  return kit;
 };
 u.response={value:new THREE.Vector2()};u.eyeStyle=look.eyes||0;u.lookKey=spec.key;u.kit=spec.kit;u.wardrobe=kit;u.slots=[];u.ownedMaterials=new Set();
 const materials=new Map();
 u.rig.traverse(o=>{
  const {asset_set:set,equip_slot:slot}=o.userData;if(!set||!slot)return;
  u.slots.push(o);
  if(set==='base')o.visible=slot!=='hair'||!spec.helmet;
  else if(set==='weapons')o.visible=false;
  else o.visible=set===slotKit(slot)&&(slot!=='headgear'||spec.helmet);
  if(!o.visible&&set!=='weapons')return;
  o.traverse(m=>{
   if(!m.isMesh||!m.material?.color)return;
   const orig=m.material,n=orig.name.toLowerCase(),key=set+':'+slot+':'+orig.uuid;
   let mat=materials.get(key);
   if(!mat){
    mat=orig.clone();materials.set(key,mat);u.ownedMaterials.add(mat);
    if(set==='base'){
     if(n.includes('complexion'))d3SculptureTint(mat,look.skinColor,D3_BASE_LOOK.skinColor,1);
     else if(n.includes('hair'))d3SculptureHairTint(mat,look.hairColor);
     else if(n.includes('iris'))d3SculptureTint(mat,look.eyeColor,'#3f9d6e',.95);
    }else if(set!=='weapons'){
     if(n.includes('hair'))d3SculptureHairTint(mat,look.hairColor);
     const textile=/cloth|wine|cloak/.test(n),leather=n.includes('leather'),metal=/iron|silver/.test(n);
     if(!palette)d3TravelDye(mat,n,slot,look);
     else if(textile){d3SculptureTint(mat,d3ForgedPaletteColor(palette[4],.18),'#727a6e',.48);mat.roughness=Math.min(1,Math.max(.76,mat.roughness));}
     else if(leather)d3SculptureTint(mat,palette[5],'#93704f',.6);
     else if(metal&&palette){d3SculptureTint(mat,d3ForgedPaletteColor(palette[0],.46),'#819292',.43);mat.roughness=THREE.MathUtils.clamp(mat.roughness,.27,.66);mat.color.multiplyScalar(.90);}
     else if(palette&&/brass|gold/.test(n)){mat.color.multiplyScalar(.82);mat.roughness=THREE.MathUtils.clamp(mat.roughness+.035,.30,.65);}
    }
    d3SculptureActorLight(mat,combat,true,u.response);mat.color.multiplyScalar(set==='base'||set==='weapons'||!palette||/hair|complexion|iris/.test(n)?(combat?1.20:1.10):(combat?1.13:1.04));
    if(set==='weapons'){
     mat.userData.sculptureRest=mat.color.toArray();
     d3InlayMaterial(mat,slot,u);
    }
   }
   m.material=mat;
  });
 });
 u.bow=new THREE.Group();u.bow.scale.setScalar(.024);u.bow.visible=false;
 let socket;u.rig.traverse(o=>{if(o.isBone&&o.name.replace(/[^a-zA-Z0-9]/g,'')==='weaponR')socket=o;});
 if(socket){socket.add(u.bow);u.bow.position.x=-.26;}
 u.bowFixture={userData:{weapons:u.bow,offhand:new THREE.Group(),weapon:''}};
 u.face=new Map();u.rig.traverse(o=>{if(!o.isBone)return;const n=o.name.replace(/[^a-zA-Z0-9]/g,'');if(n.startsWith('face'))u.face.set(n,{bone:o,rest:o.position.clone(),scale:o.scale.clone()});});
 if(typeof d3HairFit==='function')d3HairFit(root,spec,combat);
 if(typeof d3RegaliaFit==='function')d3RegaliaFit(root,spec,combat);
 if(typeof d3SwordWatch==='function')d3SwordWatch(root);
 if(typeof d3SwordCut==='function')d3SwordCut(root);
 return root;
}
// A GLTF clone gives each mesh its own Skeleton object even when the skin
// has exactly the same ordered joint palette and inverse-bind matrices.
// Pool identical palettes within (never between) each independently animated
// actor, preventing the GPU and CPU from uploading the same bones per garment.
function d3CloneSculpture(source){
 const rig=THREE.SculptureClone(source),skins=new Map();
 rig.traverse(o=>{
  if(!o.isSkinnedMesh)return;
  const skin=o.skeleton,signature=skin.bones.map((b,i)=>b.uuid+':'+skin.boneInverses[i].elements.join(',')).join('|'),shared=skins.get(signature);
  if(shared){o.bind(shared,o.bindMatrix);if(skin!==shared)skin.dispose();}
  else skins.set(signature,skin);
 });
 return rig;
}
function d3SculptureActor(key){
 const a=D3_SCULPTURE_ASSETS[key],root=new THREE.Group(),hero=key==='hero'||key==='heroCombat';
 d3Shadow(root,hero?58:90,hero?40:68);
 const body=d3Body(root),rig=d3CloneSculpture(a.gltf.scene);
 body.add(rig);rig.scale.setScalar(hero?42:43*D3_REGENT_HEIGHT/98);
 if(hero)root.scale.set(key==='heroCombat'?1.29:1.17,key==='heroCombat'?1.54:1.17,key==='heroCombat'?1.29:1.17);
 const mixer=new THREE.AnimationMixer(rig),clips=new Map();
 for(const c of a.gltf.animations){const label=c.name.split(' • ')[1];if(label)clips.set(label,mixer.clipAction(c));}
 // Per-frame skinned bounding boxes are not needed: the simulation already
 // culls the actor group using world coordinates. Avoid clipping animated cloth.
 const shadowMeshes=[];rig.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false;if(o.isMesh){shadowMeshes.push(o);o.receiveShadow=true;if(!hero)d3SculptureActorLight(o.material);}});
 root.userData={sculpture:hero?'hero':key,strike:hero?undefined:.62,geometryTier:key==='heroCombat'?'combat':hero?'inspection':'native',body,rig,mixer,clips,action:null,animation:'',height:hero?78:D3_REGENT_HEIGHT,large:!hero,shadowMeshes};
 return root;
}
function d3SculptureForest(e){return d3SculptureCreature(e,'forest');}
function d3SculptureCryptCreature(e){return d3SculptureCreature(e,'cryptCreatures');}
function d3SculptureEmberCreature(e){return d3SculptureCreature(e,'emberCreatures');}
function d3SculptureRiftCreature(e){return d3SculptureCreature(e,'riftCreatures');}
function d3SculptureCreature(e,catalog){
 const crypt=catalog==='cryptCreatures',ember=catalog==='emberCreatures',rift=catalog==='riftCreatures',v=((Number(e.visualType||0)%6)+6)%6,id=(rift?D3_RIFT_SPECIES:ember?D3_EMBER_SPECIES:crypt?D3_CRYPT_SPECIES:D3_FOREST_SPECIES)[v],a=D3_SCULPTURE_ASSETS[catalog],mod=a.modules.get(id);
 const root=new THREE.Group(),body=d3Body(root),rig=d3CloneSculpture(mod.object),scale=(rift?D3_RIFT_SCALES:ember?D3_EMBER_SCALES:crypt?D3_CRYPT_SCALES:D3_FOREST_SCALES)[v],hover=rift?D3_RIFT_HOVER[v]:ember?D3_EMBER_HOVER[v]:crypt?D3_CRYPT_HOVER[v]:0;
 d3Shadow(root,Math.max(43,mod.size.x*scale*1.16),Math.max(34,mod.size.z*scale*.85));
 body.add(rig);rig.scale.setScalar(scale);rig.position.y=-mod.box.min.y*scale+hover;
 const mixer=new THREE.AnimationMixer(rig),clips=new Map(),near=[],far=[],shadowMeshes=[];
 for(const c of a.gltf.animations){const [species,label]=c.name.split(' • ');if(species===id&&label)clips.set(label,mixer.clipAction(c));}
 rig.traverse(o=>{const lod=o.userData.sculpture_lod;if(lod==='near')near.push(o);else if(lod==='far'){far.push(o);o.visible=false;}
  if(o.isSkinnedMesh)o.frustumCulled=false;if(o.isMesh){shadowMeshes.push(o);o.receiveShadow=true;d3SculptureActorLight(o.material);}
 });
 let height=mod.size.y*scale+hover;
 if(e.champion){
  const crown=d3P(body,'torus','#e7bf73',0,height+6,0,13,13,13,0,true);crown.rotation.x=Math.PI/2;
  for(let i=0;i<3;i++)d3H(body,'#e7bf73',(i-1)*9,height+9,0,2,5,0,true);height+=12;
 }
 root.userData={sculpture:rift?'riftCreature':ember?'emberCreature':crypt?'cryptCreature':'forest',species:id,body,rig,mixer,clips,action:null,animation:'',height,large:false,near,far,lod:'near',shadowMeshes,hover,restY:rig.position.y,nativeGaitStride:ember||rift?Number(mod.object.userData.gait_stride||.45)*scale:0};
 return root;
}
function d3SculptureGuardianEligible(e,kind){
 const v=e.bossIndex??0;
 return (e.biome??kind)===kind&&!!(e.boss||e.bossElite||e.elite&&!e.champion)&&
  Number.isInteger(v)&&v>=0&&v<(D3_WARDENS[kind]?.species.length||0);
}
function d3SculptureGuardian(e,kind=0){
 const v=e.bossIndex||0,row=D3_WARDENS[e.biome??kind],id=row.species[v];
 const a=D3_SCULPTURE_ASSETS[row.catalog],mod=a.modules.get(id),height=row.heights[v];
 const root=new THREE.Group(),body=d3Body(root),rig=d3CloneSculpture(mod.object);
 // Keep the hanging train above the floor throughout the Keeper's swing.
 // Float the celestial rigs clear of their contact shadows.
 const clearance=id==='crypt_keeper'?Math.max(0,mod.box.min.y*height/Math.max(.001,mod.size.y)):row.hover||0;
 const scale=height/Math.max(.001,mod.size.y);
 d3Shadow(root,Math.max(65,mod.size.x*scale*1.12),Math.max(50,mod.size.z*scale*.90));
 body.add(rig);rig.scale.setScalar(scale);rig.position.y=clearance-mod.box.min.y*scale;
 const mixer=new THREE.AnimationMixer(rig),clips=new Map(),near=[],far=[],shadowMeshes=[];
 for(const c of a.gltf.animations){const [species,label]=c.name.split(' • ');if(species===id&&label)clips.set(label,mixer.clipAction(c));}
 rig.traverse(o=>{const lod=o.userData.sculpture_lod;if(lod==='near')near.push(o);else if(lod==='far')far.push(o);
  if(o.isSkinnedMesh)o.frustumCulled=false;if(o.isMesh){shadowMeshes.push(o);o.receiveShadow=true;d3SculptureActorLight(o.material);}
 });
 const distant=!e.boss;near.forEach(o=>o.visible=!distant);far.forEach(o=>o.visible=distant);
 root.userData={sculpture:'guardian',species:id,body,rig,mixer,clips,strike:row.strike[v],clearance,action:null,animation:'',height,large:true,near,far,lod:distant?'far':'near',shadowMeshes};
 return root;
}
function d3SculptureForestEligible(e,kind){
 return (e.biome??kind)===0&&!e.boss&&!e.bossElite&&!(e.elite&&!e.champion);
}
function d3SculptureCryptEligible(e,kind){return (e.biome??kind)===2&&!e.boss&&!e.bossElite&&!(e.elite&&!e.champion);}
function d3SculptureEmberEligible(e,kind){return (e.biome??kind)===1&&!e.boss&&!e.bossElite&&!(e.elite&&!e.champion);}
function d3SculptureRiftEligible(e,kind){return (e.biome??kind)===3&&!e.boss&&!e.bossElite&&!(e.elite&&!e.champion);}
function d3SculptureForestLOD(root,e){
 const u=root.userData,distance=Math.hypot(e.x-game.player.x,e.y-game.player.y);
 // Both LODs share the same rig, silhouette, materials, and eye meshes.
 const quality=delve3D?.gpuQuality??2,limit=Math.min(game.enemies.length>18?120:215,[100,160,215][quality]),far=u.far.length&&(distance>limit+(u.lod==='near'?8:-8)||game.enemies.length>30&&distance>75),lod=far?'far':'near';
 if(u.lod!==lod){u.lod=lod;for(const o of u.near)o.visible=!far;for(const o of u.far)o.visible=!!far;}
 return lod;
}
function d3SculptureEquip(root,weapon,tier=1){
 const u=root.userData,key=weapon+':'+tier;if(key===u.weapon)return;
 u.weapon=key;const selection={sword:'longsword',shield:'longsword',polearm:'glaive',greatsword:'greatsword',staff:'staff',bow:'bow'}[weapon];
 for(const o of u.slots)if(o.userData.asset_set==='weapons'){
  o.visible=o.userData.equip_slot===selection||(weapon==='shield'&&o.userData.equip_slot==='shield');
  if(o.visible)o.traverse(m=>{const mat=m.material;if(!mat?.userData.sculptureRest)return;mat.color.fromArray(mat.userData.sculptureRest);if(/iron|silver/.test(mat.name.toLowerCase()))d3SculptureTint(mat,D3_WEAPON_MATERIALS[Math.max(0,Math.min(2,tier-1))][0],D3_WEAPON_MATERIALS[0][0],.7);});
 }
 u.bow.visible=weapon==='bow'&&!u.slots.some(o=>o.userData.asset_set==='weapons'&&o.userData.equip_slot==='bow');
 if(u.bow.visible)d3EquipHero(u.bowFixture,'bow',tier);
}
function d3SculpturePose(root,name,phase,loop=true){
 d3TravelWindClear(root);
 const u=root.userData,action=u.clips.get(name)||u.clips.values().next().value;if(!action)return;
 // Explicit pose sampling (tests, pause and reduced motion) always snaps to
 // the requested deterministic frame and releases any visual transition.
 if(u.motionWeights){for(const a of u.motionWeights.keys())if(a!==action)a.stop();u.motionWeights=null;u.motionBlend=null;}
 if(u.action!==action){u.action?.stop();u.action=action;u.animation=name;action.reset().play();action.paused=true;}
 action.setEffectiveWeight(1);
 const duration=action.getClip().duration;
 action.time=loop?((phase%duration)+duration)%duration:Math.max(0,Math.min(.999,phase))*duration;
 u.mixer.update(0);
}
function d3SculptureMotion(root,name,phase,loop,t,transition=.14){
 d3TravelWindClear(root);
 const u=root.userData,action=u.clips.get(name)||u.clips.values().next().value;if(!action)return;
 // The simulation's clock drives pose selection; blending merely interpolates
 // the actual skinned joints/cloth between sampled actions. Damage, contact
 // time, projectiles and input never wait on this presentation transition.
 if(!u.action||!Number.isFinite(t)||t<(u.motionTime??-Infinity)){
  d3SculpturePose(root,name,phase,loop);u.motionTime=t;return;
 }
 if(!u.motionWeights)u.motionWeights=new Map([[u.action,1]]);
 if(u.action!==action){
  const weights=new Map(u.motionWeights);
  if(!weights.has(action)){action.reset().play();action.paused=true;action.setEffectiveWeight(0);}
  u.motionBlend={weights,start:t,duration:Math.max(.025,transition)};
  u.action=action;u.animation=name;
 }
 const duration=action.getClip().duration;
 action.time=loop?((phase%duration)+duration)%duration:Math.max(0,Math.min(.999,phase))*duration;
 if(u.motionBlend){
  const b=u.motionBlend,a=Math.max(0,Math.min(1,(t-b.start)/b.duration)),f=a*a*(3-2*a),weights=new Map();
  for(const [old,w] of b.weights)if(old!==action){const x=w*(1-f);if(x>.0001){old.setEffectiveWeight(x);weights.set(old,x);}else old.stop();}
  const next=(b.weights.get(action)||0)*(1-f)+f;action.setEffectiveWeight(next);weights.set(action,next);
  u.motionWeights=weights;if(a===1)u.motionBlend=null;
 }
 u.motionTime=t;u.mixer.update(0);
}
const D3_HERO_WEAPON_CLIPS={
 bow:['bow stance','bow advance','bow draw'],staff:['staff stance','staff advance','staff cast'],
 polearm:['glaive stance','glaive advance','glaive thrust'],greatsword:['greatsword stance','greatsword advance','greatsword cleave'],
 shield:['shield stance','shield advance','shield riposte'],sword:['drawn weapon','forward','crescent slash']
};
function d3HeroMotion(g,weapon,mode){
 const motion=D3_HERO_WEAPON_CLIPS[weapon]||D3_HERO_WEAPON_CLIPS.sword,wanted=motion[mode];
 return g.userData.clips.has(wanted)?wanted:(weapon==='shield'&&mode!==1?'brace':D3_HERO_WEAPON_CLIPS.sword[mode]);
}
// Eight weighted facial controls use existing skeletal uploads rather than
// extra facial draw calls. Blink timing is visual only, deterministic and reduced-motion aware.
function d3FacePose(g,t,effort=0,wince=0,still=false,dead=false){
 const face=g.userData.face;if(!face?.size)return;
 const style=dead?0:g.userData.eyeStyle||0;
 const scale=[1,.79,1.16,.92][style]||1,tilt=[0,-.0023,.0017,-.0044][style]||0;
 const phase=((t+.73)%4.17+4.17)%4.17,blink=still?0:Math.max(0,1-Math.abs(phase-3.91)/.115);
 for(const side of ['L','R']){
  const get=name=>face.get('face'+name+side);
  const move=(name,y,z=0)=>{const a=get(name);if(!a)return;a.bone.position.copy(a.rest);a.bone.position.y+=y;a.bone.position.z+=z;};
  const eye=get('eye');if(eye){eye.bone.scale.copy(eye.scale);eye.bone.scale.y*=dead?.025:Math.max(.025,scale*(1-blink*.975)*(1-effort*.30-wince*(side==='L'?.87:.66)));move('eye',-.0005*blink);}
  move('browinner',tilt-effort*.004+wince*.003);move('browouter',-tilt*.36+effort*.0009-wince*.0025);
  move('mouth',-effort*.0015+wince*(side==='L'?-.001:.003),wince*.001);
 }
}
// Forward travel measured from exported GLTF foot-bone matrices at 49
// evenly spaced samples, including the exporter's leading duplicate frame. Invert planted-foot travel instead
// of playing a time-driven loop; the naturally eased foot stays on the ground.
const D3_HERO_STEP_TRAVEL={"forward":[[0,0,0.000715,0.009772,0.021225,0.044678,0.073261,0.116303,0.163508,0.218967,0.276827,0.338338,0.402568,0.470068,0.536898,0.604027,0.668598,0.732193,0.788685,0.842592,0.886305,0.927311,0.956318,0.982961,0.992127,1],[0,0.009489,0.020677,0.043513,0.070937,0.11414,0.160984,0.216505,0.274128,0.335658,0.399632,0.467194,0.534075,0.601223,0.665965,0.729518,0.786448,0.840397,0.884784,0.925986,0.955076,0.981169,0.991408,1]],"advance":[[0,0,0.001239,0.017017,0.033302,0.050033,0.074779,0.124065,0.173492,0.22274,0.27829,0.343533,0.40816,0.471925,0.535483,0.600202,0.66569,0.731702,0.784194,0.831677,0.879249,0.926707,0.94857,0.966535,0.98398,1],[0,0.015678,0.031872,0.04852,0.071956,0.12135,0.170893,0.220265,0.275232,0.340512,0.405186,0.469007,0.532542,0.597242,0.662718,0.728731,0.782068,0.829664,0.877361,0.92495,0.947931,0.965837,0.983227,1]]};
const D3_HERO_STRIDE=1.159;
function d3HeroTravelPhase(travel,table){
 const cycle=travel-Math.floor(travel),half=Math.floor(cycle*2),p=cycle*2-half,q=table[half],offset=half?25:0;
 if(p<.0000001)return offset/48;
 let i=1;while(i<q.length-1&&p>q[i])i++;
 const f=(p-q[i-1])/Math.max(.000001,q[i]-q[i-1]);
 return (offset+i-1+f)/48;
}
function d3HeroFacing(u,desired,t,immediate){
 const dt=t-u.lastFacingAt,from=u.body.rotation.y;
 if(immediate||!(dt>=0&&dt<.18))return desired;
 if(!dt)return from;
 // Ordinary steering can change sides in one tick. Follow the short arc
 // with the same brief response at half speed and on manual takeover.
 const delta=Math.atan2(Math.sin(desired-from),Math.cos(desired-from));
 const rate=game.autoBattleDriving?autoBattleRate():1;
 return from+delta*(1-Math.exp(-24*dt/rate));
}
function d3HeroGroundedGait(g,e,t,hold,yaw,clip){
 const u=g.userData,old=u.heroGait,dt=old?t-old.time:0;
 const stride=D3_HERO_STRIDE* Math.abs(g.scale.x*u.rig.scale.x);
 const table=clip==='forward'?D3_HERO_STEP_TRAVEL.forward:D3_HERO_STEP_TRAVEL.advance;
 const duration=u.clips.get(clip)?.getClip().duration||1;
 const dx=old?e.x-old.x:0,dz=old?(e.y-old.y)*DELVE_3D_Z:0,dist=Math.hypot(dx,dz);
 if(!old||hold||dt<0||dt>=.4||!Number.isFinite(dist)||dist>Math.max(60,dt*500)){
  u.heroGait={x:e.x,y:e.y,time:t,travel:old?.travel||0,phase:d3HeroTravelPhase(old?.travel||0,table)*duration,moving:false,speed:0};
  return u.heroGait;
 }
 if(dt===0)return old;
 const raw=dist/dt;
 old.time=t;old.x=e.x;old.y=e.y;old.speed+=(raw-old.speed)*(1-Math.exp(-dt*19));
 old.moving=raw>2||old.speed>7;
 if(dist>.0001){
  // Backpedalling plays the same planted-foot curve backwards. When aiming
  // across the direction of travel, short steps retain the upper-body aim.
  const projected=dx*Math.sin(yaw)+dz*Math.cos(yaw);
  const signed=projected<0?-dist:dist;
  old.travel+=signed/Math.max(.001,stride);
 }
 old.phase=d3HeroTravelPhase(old.travel,table)*duration;
 return old;
}
/* Motion presentation uses actual world displacement, not a free-running
   walk cycle. This state belongs to the render-only clone, never to a save,
   encounter, attack timer, hitbox or movement controller. */
function d3CreatureGait(u,e,t,still,nominal=75,physical=false){
 const previous=u.gait,dt=previous?t-previous.time:0;
 if(previous&&dt===0&&!still){previous.x=e.x;previous.y=e.y;return previous;}
 const valid=previous&&dt>0&&dt<.4&&Number.isFinite(e.x)&&Number.isFinite(e.y);
 const distance=valid?Math.hypot(e.x-previous.x,(e.y-previous.y)*(physical?DELVE_3D_Z:1)):0;
 if(!previous||!valid||distance>Math.max(80,dt*400)||still){
  const phase=still?0:previous?.phase||0;
  u.gait={time:t,x:e.x,y:e.y,phase,speed:0,moving:false};
  return u.gait;
 }
 if(dt>0){
  const raw=Math.min(280,distance/dt),alpha=1-Math.exp(-dt*17);
  previous.speed+=(raw-previous.speed)*alpha;
  // Start promptly, but settle over a short bounded interval when blocked.
  previous.moving=raw>4||previous.speed>8;
  if(distance>.0001)previous.phase+=distance/nominal;
  previous.time=t;previous.x=e.x;previous.y=e.y;
 }
 return previous;
}
function d3CreatureFacing(u,desired,t,immediate){
 const previous=u.turn,dt=previous?t-previous.time:0;
 if(previous&&dt===0&&!immediate){u.body.rotation.y=previous.yaw;return;}
 if(!previous||!(dt>0&&dt<.4)||immediate){
  u.turn={time:t,yaw:desired};u.body.rotation.y=desired;return;
 }
 const delta=Math.atan2(Math.sin(desired-previous.yaw),Math.cos(desired-previous.yaw));
 previous.yaw+=delta*(1-Math.exp(-dt*20));previous.time=t;
 u.body.rotation.y=previous.yaw;
}
function d3CreaturePose(root,name,phase,loop,t,immediate,transition=.105){
 if(immediate)d3SculpturePose(root,name,phase,loop);
 else d3SculptureMotion(root,name,phase,loop,t,transition);
}
// A sweep commits to its warning on the ground. Convert the cast bearing
// to world space once per pose, including the camera's depth compensation.
// The crest is the authored impact frame, measured separately for each rig.
// Keep the short follow-through on the model only. A cancelled warning,
// a stagger or a replacement cast must not manufacture another stroke.
function d3GuardianSweep(u,e,t,still){
 const cast=e.cast,bearing=d3SweepBearing(cast);
 if(still||e.stagger>0||!Number.isFinite(t)){u.sweep=null;return null;}
 if(bearing!==null){
  const left=Math.max(0,cast.windup),duration=Math.max(.01,cast.total);
  u.sweep={cast,at:t+left,face:bearing};
  return {face:u.sweep.face,phase:u.strike*clamp(1-left/duration,0,1)};
 }
 const last=u.sweep,release=.33;
 if(cast||!last?.cast.resolved||t<last.at-.002||t-last.at>=release){u.sweep=null;return null;}
 return {face:last.face,phase:u.strike+(1-u.strike)*Math.max(0,(t-last.at)/release)};
}
function d3CreatureImpact(u,e,t,still){
 // A short, bounded bodily response after the actual hit. Large guardians
 // have more mass, and all retain unchanged foot positions and strike zones.
 const hit=still?0:Math.max(0,Math.min(1,(e.hitPose||0)/.15));
 const dir=Math.sin((e.wobble||0)*7+.7)<0?-1:1;
 const f=hit*hit,large=u.large;
 u.body.rotation.z=dir*f*(large?.045:.12);
 u.body.rotation.x=-f*(large?.025:.060);
}
// The Wayfarer's silhouette through the combat camera. Apply the fit to
// each actor's own bind matrices. Shared geometry, motion data, worn kits,
// the studio portrait, bench poses and combat contacts remain unchanged.
function d3FieldFit(root){
 const u=root.userData;
 if(u.fieldFit!==undefined)return u.fieldFit;
 if(u.sculpture!=='hero'||u.geometryTier!=='combat'||u.kit||u.wardrobe!=='wayfarer'||u.labor)return null;
 const head=u.rig.getObjectByName('head');
 if(!head?.isBone)return null;
 // Rest-space anchors under the collar, scarf, and the two sleeve openings.
 const fits={
  'shoulders.R':[-.171,1.423,0,1.25,1.18,1.31],
  'shoulders.L':[.157,1.414,0,1.16,1.08,1.21],
  neck:[0,1.482,0,1.135,1.03,1.18],
  cloak:[0,1.47,-.1,1.19,1.10,1.09]
 };
 const dye={
  Wine:new THREE.Color(1.34,.54,.54),
  Darkleather:new THREE.Color(.55,.58,.68),
  Leather:new THREE.Color(1.17,.87,.79),
  Cloth:new THREE.Color(.43,.54,.72),
  Brass:new THREE.Color(1.18,.92,.70)
 };
 const pigments=new Set();
 for(const slot of u.slots){
  if(!slot.visible||slot.userData.asset_set!=='wayfarer')continue;
  const shell=fits[slot.userData.equip_slot];
  slot.traverseVisible(m=>{
   if(!m.isSkinnedMesh)return;
   if(shell){
    const [x,y,z,sx,sy,sz]=shell;
    const cut=new THREE.Matrix4().makeScale(sx,sy,sz).setPosition(x*(1-sx),y*(1-sy),z*(1-sz));
    m.bindMatrix.premultiply(cut);
   }
   const mat=m.material;
   if(!mat?.color||mat.userData.dye||pigments.has(mat)||!dye[mat.name]||!u.ownedMaterials.has(mat))return;
   mat.color.multiply(dye[mat.name]);
   pigments.add(mat);
  });
 }
 return u.fieldFit={
  head,baseQ:head.quaternion.clone(),baseS:head.scale.clone(),
  finalQ:head.quaternion.clone(),finalS:head.scale.clone(),
  cut:new THREE.Vector3(1.235,1.17,1.225),active:false
 };
}
// Undo the last optical correction before the next mixer sample. Repeated
// paused keys can skip writes, so clear only values still owned by this pass.
function d3FieldClear(root){
 const row=root.userData.fieldFit;
 if(!row?.active)return;
 if(row.head.quaternion.equals(row.finalQ))row.head.quaternion.copy(row.baseQ);
 if(row.head.scale.equals(row.finalS))row.head.scale.copy(row.baseS);
 row.active=false;
}
function d3FieldHead(root){
 const row=d3FieldFit(root);
 if(!row)return;
 if(row.active)d3FieldClear(root);
 const h=row.head;
 row.baseQ.copy(h.quaternion);row.baseS.copy(h.scale);
 h.scale.multiply(row.cut);
 h.rotateX(-.165);
 row.finalQ.copy(h.quaternion);row.finalS.copy(h.scale);
 row.active=true;
}

function d3SculpturePosition(g,e,isPlayer){
 const u=g.userData,body=u.body,t=game.frame,still=reducedMotion();
 if(isPlayer){
  d3FieldClear(g);
  const artTier=typeof weaponArtTier==='function'?weaponArtTier():1;
  d3SculptureEquip(g,data.weaponType,artTier);
  d3InlayShow(g,d3InlayRank(data.weaponType,artTier),still||e.hp<=0||game.status==='dead'?0:d3InlayReturn(e.parry,t));
  // Resting adventurers present their face and kit at a slight three-quarter angle.
  // Real movement, dash and target/strike bearing always supersede presentation.
  const move=Math.hypot(e.vx||0,e.vy||0)>.08,attack=e.attackPose>0,dash=e.dashTime>0,dead=e.hp<=0||game.status==='dead';
  const cut=u.swordCut&&data.weaponType==='sword'&&typeof d3SwordCue==='function';
  const cue=cut?d3SwordCue(e):null;
  const committed=cut&&e.swordStrike&&attack;
  const aimed=cue?cue.angle:attack&&Number.isFinite(e.attackAimAngle)?e.attackAimAngle:e.aimTarget||attack?e.aimAngle:move?Math.atan2(e.vy,e.vx):e.facing<0?Math.PI:0;
  const aim=dash&&Math.hypot(e.dashDX||0,e.dashDY||0)>.001?Math.atan2(e.dashDY,e.dashDX):aimed;
  const rest=!cue&&!e.aimTarget&&!attack&&!dash&&!move&&!dead;
  // The high guard already turns the wrist forward. Keep its edge clear
  // of the chest at the opening camera without steering a live attack.
  const bearing=u.swordWatch&&data.weaponType==='sword'?(e.facing<0?-.28:-.15):(e.facing<0?-.90:.90);
  let direction=rest?bearing:Math.atan2(Math.cos(aim),Math.sin(aim)*DELVE_3D_Z);
  const defense=e.parry,turning=defense&&Number.isFinite(defense.bearing)&&!still&&!dead&&!dash&&!move&&
   t>=defense.opened&&t<=(defense.caught>=0?defense.caught+1.08:defense.until+.46);
  if(turning&&!attack&&(!cue||cue.seconds>.03)){
   // Turn the guard toward the incoming blow. Keep some of the open stance
   // until the counter starts, then settle the blade on its actual ray.
   const a=defense.bearing,angle=Math.atan2(Math.cos(a),Math.sin(a)*DELVE_3D_Z);
   const delta=x=>Math.atan2(Math.sin(x),Math.cos(x));
   if(rest&&!cue){
    const until=defense.caught>=0?defense.caught+.55:defense.until;
    direction=bearing+delta(angle-bearing)*.62*clamp(1-(t-until)/.24,0,1);
   }
   const dt=t-(u.lastFacingAt??t);
   if(dt>=0&&dt<.18){
    const prev=body.rotation.y;
    direction=prev+clamp(delta(direction-prev),-12*dt,12*dt);
   }
  }
  const paused=game.menuPaused||game.manualPaused||game.status!=='running',walk=d3HeroMotion(g,data.weaponType,1);
  const guard=e.parry,raised=guard&&guard.caught<0&&t>=guard.opened&&t<=guard.until;
  const warded=guard&&guard.caught>=0&&t-guard.caught<=.165;
  body.rotation.y=d3HeroFacing(u,direction,t,still||paused||dead||dash||attack||cue||e.aimTarget||turning||raised||warded);
  u.lastFacingAt=t;
  // Judge the signed step against the requested facing. Using the lagging
  // pose here would briefly play the stride backwards on a sharp reversal.
  const gait=d3HeroGroundedGait(g,e,t,still||paused||dead||dash||(attack&&!committed&&!cue),direction,walk);
  const pose=(name,phase,loop=true,duration=.14)=>{
   if(still||game.menuPaused||game.manualPaused||game.status!=='running')d3SculpturePose(g,name,phase,loop);
   else d3SculptureMotion(g,name,phase,loop,t,duration);
  };
  const guardLight=raised?.52:guard&&guard.caught>=0?Math.max(0,1-(t-guard.caught)/.25):0;
  if(still)pose(d3HeroMotion(g,data.weaponType,0),0);
  else if(e.hp<=0||game.status==='dead')pose('collapse',.99,false,.08);
  else if(e.dashTime>0)pose('sidestep',t*1.8,true,.075);
  else if(e.attackPose>0&&!committed&&!cue)pose(d3HeroMotion(g,data.weaponType,2),1-clamp(e.attackPose/.38,0,1),false,.075);
  else if(paused&&move)pose(walk,gait.phase,true,.14);
  else if(gait.moving)pose(walk,gait.phase,true,.12);
  // Keep both planted feet through the bind. The actual attack, cue, stride
  // and evade keep priority over the follow-through, including fast swords.
  else if(!attack&&!cue&&(raised||warded)&&data.weaponType==='sword'&&typeof d3SwordWard==='function'&&d3SwordWard(g)){
   const inward=Math.min(.54,Math.max(0,t-guard.opened)/.34+.09);
   const give=warded?clamp((t-guard.caught)/.165,0,1):0;
   pose('sword ward',inward+(1-inward)*give,false,.04);
  }
  else if(raised&&!attack&&!cue&&u.clips.has('brace'))pose('brace',.16+.56*clamp((t-guard.opened)/.30,0,1),false,.068);
  else pose(d3HeroMotion(g,data.weaponType,0),t,true,.16);
  const struck=u.swordCut&&typeof d3ApplySwordCue==='function'&&d3ApplySwordCue(g,cue,e,gait.moving||paused&&move);
  u.swordCue=struck?cue:null;
  const effort=still?0:Math.max((e.attackPose>0||cue?.seconds<.08)?.85:0,e.dashTime>0?.55:guardLight),wince=still?0:Math.min(.55,(e.hitPose||0)*2.2);
  const fallen=e.hp<=0||game.status==='dead',won=game.status==='clear';
  // Reset the weighted face each frame before applying one expression.
  // A flinch retains its own asymmetric eye closure, even during a cut.
  d3FacePose(g,t,effort*.48,wince,still,fallen);
  d3VigilMood(g,fallen?'defeated':won?'victory':effort>0?'focus':'idle',fallen||won?1:effort||1);
  d3TravelWind(g,t,paused,still||fallen);
  d3FieldHead(g);
  // Never blink the whole actor away during a hit, dodge or guard.
  // The damage and evasion envelopes come from different simulation timers.
  u.response?.value.set(still||dead?0:clamp((e.hitPose||0)/.26,0,1),
   still||dead?0:clamp(Math.max((e.dashTime||0)/.22,guardLight),0,1));
  g.visible=true;
 }else if(u.sculpture==='forest'||u.sculpture==='cryptCreature'||u.sculpture==='emberCreature'||u.sculpture==='riftCreature'){
  const cast=e.cast,progress=cast?1-clamp((cast.windup||0)/Math.max(.01,cast.total||1),0,1):0;
  const phase=t+(e.wobble||0)*.18,lod=d3SculptureForestLOD(g,e),paused=game.menuPaused||game.manualPaused||game.status!=='running';
  const far=lod==='far'||(delve3D?.gpuQuality??2)===0,immediate=still||paused||far,charge=e.charge?.remaining>0;
  const nativePhysical=u.sculpture==='emberCreature'||u.sculpture==='riftCreature',size=Math.max(.9,(e.rad||13)/13)*1.08;
  const nominal=nativePhysical?Math.max(6,u.nativeGaitStride*size):u.species==='bramble_hound'?92:u.species==='root_crawler'?67:u.species==='bone_thrall'?73:u.hover?63:72;
  const prev=u.gait,dx=prev?e.x-prev.x:0,dz=prev?(e.y-prev.y)*DELVE_3D_Z:0;
  const gait=d3CreatureGait(u,e,t,still||paused,nominal,nativePhysical);
  // The original simulation stays untouched. New native creatures turn to
  // actual projected travel when moving, and to the target when striking.
  const travel=nativePhysical&&gait.moving&&Math.hypot(dx,dz)>.04&&!cast&&!charge&&!(e.contact>0);
  const aim=travel?Math.atan2(dx,dz):Math.atan2(game.player.x-e.x,(game.player.y-e.y)*(nativePhysical?DELVE_3D_Z:1));
  d3CreatureFacing(u,aim,t,immediate||!!cast||charge);
  const pose=(name,frame,loop=true,snap=false,speed=.105)=>d3CreaturePose(g,name,frame,loop,t,immediate||snap,speed);
  if(u.hover)u.rig.position.y=u.restY+(still?0:Math.sin(phase*3.2)*Math.min(3,u.hover*.25));
  if(still)pose('idle',0);
  else if(cast)pose('attack',progress,false,progress>.82,.075);
  else if(charge)pose('attack',phase*1.6,true,false,.07);
  else if(e.stagger>0||paused)pose('idle',phase*.65);
  else {
   const contact=e.contact>0&&Math.hypot(game.player.x-e.x,game.player.y-e.y)<(e.rad||13)+20;
   if(contact)pose('attack',clamp(1-e.contact/.60,0,.99),false,e.contact<.08,.065);
   else if(!gait.moving)pose('idle',phase*.75);
   else if(!far||u.animation!=='travel'||Math.abs(gait.phase-(u.lastPosePhase||0))>.065){pose('travel',gait.phase);u.lastPosePhase=gait.phase;}
  }
  d3CreatureImpact(u,e,t,still||paused);
  g.scale.setScalar(Math.max(.9,(e.rad||13)/13)*1.08);
 }else if(u.sculpture==='guardian'){
  const cast=e.cast,progress=cast?1-clamp((cast.windup||0)/Math.max(.01,cast.total||1),0,1):0,phase=t+(e.wobble||0)*.18,paused=game.menuPaused||game.manualPaused||game.status!=='running';
  const gait=d3CreatureGait(u,e,t,still||paused,92),immediate=still||paused||!e.boss&&(delve3D?.gpuQuality??2)<2;
  const sweep=d3GuardianSweep(u,e,t,still);
  const face=sweep?.face??d3SweepBearing(cast)??Math.atan2(game.player.x-e.x,(game.player.y-e.y)*DELVE_3D_Z);
  d3CreatureFacing(u,face,t,immediate||!!sweep||!!cast||e.charge?.remaining>0);
  const pose=(name,frame,loop=true,snap=false,speed=.13)=>d3CreaturePose(g,name,frame,loop,t,immediate||snap,speed);
  if(still)pose('idle',0);
  else if(sweep)pose('attack',sweep.phase,false,sweep.phase>=u.strike*.9,.10);
  else if(cast)pose('invocation',progress,false,progress>.84,.09);
  else if(e.charge?.remaining>0)pose('attack',phase*1.2,true,false,.09);
  else if(e.stagger>0)pose('stagger',clamp(1-e.stagger/.65,0,.99),false,false,.075);
  else if(e.contact>0&&Math.hypot(game.player.x-e.x,game.player.y-e.y)<(e.rad||32)+25)pose('attack',clamp(1-e.contact/.60,0,.99),false,e.contact<.08,.08);
  else if(paused||!gait.moving)pose('idle',phase*.85);
  else pose('travel',gait.phase);
  d3CreatureImpact(u,e,t,still||paused);
  g.scale.setScalar(e.boss?1.18+(e.bossIndex||0)*.20:.85);
 }else{
  const cast=e.cast,progress=cast?1-clamp((cast.windup||0)/Math.max(.01,cast.total||1),0,1):0,paused=game.menuPaused||game.manualPaused||game.status!=='running';
  const immediate=still||paused;
  const sweep=d3GuardianSweep(u,e,t,still);
  const face=sweep?.face??d3SweepBearing(cast)??Math.atan2(game.player.x-e.x,(game.player.y-e.y)*DELVE_3D_Z);
  d3CreatureFacing(u,face,t,immediate||!!sweep||!!cast||e.charge?.remaining>0);
  if(still)d3CreaturePose(g,'float',0,true,t,true);
  else if(sweep)d3CreaturePose(g,'oath cleave',sweep.phase,false,t,immediate||sweep.phase>=u.strike*.9,.10);
  else if(cast)d3CreaturePose(g,'invocation',progress,false,t,immediate||progress>.84,.09);
  else if(e.charge?.remaining>0||e.hitPose>0)d3CreaturePose(g,'oath cleave',t*1.4,true,t,immediate,.085);
  else d3CreaturePose(g,'float',t,true,t,immediate,.16);
  d3CreatureImpact(u,e,t,still||paused);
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
/* A static contact patch projected from the lowest actual native triangles.
   The broad overhead silhouette is handled by the directional shadow map.
   This small cached patch anchors individual stone feet, roots and plinths
   on all GPU tiers in the same single draw as the legacy radial shadow. */
function d3NativeContactPatch(mod,detail,far,width,height,depth){
 if(mod.nativeContact!==undefined)return mod.nativeContact;
 const meshes=[],seen=new Set(),roots=far.length?far:[detail];
 for(const root of roots)root.traverse(q=>{if(q.isMesh&&q.geometry?.attributes.position&&!seen.has(q)){seen.add(q);meshes.push(q);}});
 const tris=meshes.reduce((n,q)=>n+Math.floor((q.geometry.index?.count||q.geometry.attributes.position.count)/3),0);
 // Deliberately bound the one-time work per native catalog component.
 if(!tris||tris>24000)return mod.nativeContact=null;
 const size=64,pad=1.26,cut=Math.min(height*.155,16),seed=new Float32Array(size*size),point=new THREE.Vector3();
 let contributing=0;
 for(const mesh of meshes){
  const pos=mesh.geometry.attributes.position,index=mesh.geometry.index,v=new Float32Array(pos.count*3);
  for(let i=0;i<pos.count;i++){
   point.fromBufferAttribute(pos,i).applyMatrix4(mesh.matrixWorld);
   v[i*3]=(point.x/(width*pad)+.5)*size;v[i*3+1]=(.5-point.z/(depth*pad))*size;v[i*3+2]=point.y;
  }
  for(let j=0,end=index?.count||pos.count;j+2<end;j+=3){
   const a=(index?index.getX(j):j)*3,b=(index?index.getX(j+1):j+1)*3,c=(index?index.getX(j+2):j+2)*3;
   const ha=v[a+2],hb=v[b+2],hc=v[c+2];if(Math.min(ha,hb,hc)>cut)continue;
   const ax=v[a],ay=v[a+1],bx=v[b],by=v[b+1],cx=v[c],cy=v[c+1],den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
   if(Math.abs(den)<.0001)continue;
   const x0=Math.max(0,Math.floor(Math.min(ax,bx,cx))),x1=Math.min(size-1,Math.floor(Math.max(ax,bx,cx))),y0=Math.max(0,Math.floor(Math.min(ay,by,cy))),y1=Math.min(size-1,Math.floor(Math.max(ay,by,cy)));let struck=false;
   for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
    const rx=x+.5,ry=y+.5,wa=((by-cy)*(rx-cx)+(cx-bx)*(ry-cy))/den,wb=((cy-ay)*(rx-cx)+(ax-cx)*(ry-cy))/den,wc=1-wa-wb;
    if(wa<-.015||wb<-.015||wc<-.015)continue;
    const h=wa*ha+wb*hb+wc*hc;if(h>cut)continue;
    const a=.86-.48*THREE.MathUtils.clamp(h/cut,0,1),i=y*size+x;seed[i]=Math.max(seed[i],a);struck=true;
   }
   if(struck)contributing++;
  }
 }
 if(!contributing)return mod.nativeContact=null;
 const kernel=[1,3,6,8,6,3,1],blur=(src,horizontal)=>{
  const dst=new Float32Array(src.length);
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
   let sum=0;for(let k=-3;k<=3;k++){const xi=x+(horizontal?k:0),yi=y+(horizontal?0:k);if(xi>=0&&xi<size&&yi>=0&&yi<size)sum+=src[yi*size+xi]*kernel[k+3];}
   dst[y*size+x]=sum/28;
  }
  return dst;
 },soft=blur(blur(seed,true),false),spread=blur(blur(soft,true),false),bytes=new Uint8Array(size*size*4);
 let minx=size,maxx=-1,miny=size,maxy=-1,occupied=0,peak=0,sum=0;
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){
  const i=y*size+x,alpha=Math.min(.68,soft[i]*.57+spread[i]*.31+seed[i]*.16),q=Math.round(alpha*255);
  bytes[i*4+3]=q;peak=Math.max(peak,q);sum+=q;if(q>28){occupied++;minx=Math.min(minx,x);maxx=Math.max(maxx,x);miny=Math.min(miny,y);maxy=Math.max(maxy,y);}
 }
 if(!occupied)return mod.nativeContact=null;
 const tex=new THREE.DataTexture(bytes,size,size,THREE.RGBAFormat);tex.minFilter=tex.magFilter=THREE.LinearFilter;tex.needsUpdate=true;
 const material=new THREE.MeshBasicMaterial({map:tex,transparent:true,depthWrite:false,depthTest:true,toneMapped:false});
 return mod.nativeContact={material,pad,size,triangles:tris,contributing,occupied,peak,sum,bounds:[minx,miny,maxx,maxy],pixels:bytes};
}
function d3SculptureContact(root,mod,detail,far,w,h,d){
 const q=d3NativeContactPatch(mod,detail,far,w,h,d);if(!q)return false;
 const m=new THREE.Mesh(delve3D.geo.plane,q.material);m.rotation.x=-Math.PI/2;m.position.y=.17;m.scale.set(w*q.pad,d*q.pad,1);m.userData.nativeContact=true;root.add(m);return true;
}

function d3SculptureScenery(kind,o){
 const legacy=d3CachedScenery(kind,o),name=d3SculptureLandmarkName(kind,o.index);
 const mod=D3_SCULPTURE_ASSETS[kind===0?'grove':kind===1?'foundry':kind===3?'rift':'landmarks'].modules?.get(name);
 if(!mod)return legacy;
 const root=new THREE.Group(),detail=mod.object.clone(true),meta=legacy.userData;
 // Authored vertical hierarchy: monumental objects are not all normalized
 // to the same generic prop height. Keep old collision positions and
 // footprint metadata; only the visible sculpture and its occlusion bound
 // change. Raised crowns and broad arch shoulders overhang walkable ground.
 const hierarchy={
  ancient_oak:[1.79,1.15,1.10],twisted_oak:[1.65,1.10,1.08],weathered_shrine:[1.48,1.09,1.04],rooted_menhir:[1.49,1.04,1.02],
  iron_furnace:[1.53,1.06,1.06],foundry_arch:[1.66,1.12,1.05],smelting_furnace:[1.58,1.08,1.06],chimney:[1.65,1.03,1.02],ember_monolith:[1.43,1.04,1.02],
  mausoleum:[1.54,1.09,1.07],arch:[1.69,1.11,1.06],column:[1.58,1.03,1.03],dead_tree:[1.48,1.04,1.04],
  crystal_pinnacle:[1.61,1.08,1.06],astral_gateway:[1.72,1.12,1.05],crystal_arch:[1.61,1.09,1.05],astral_obelisk:[1.58,1.06,1.04],split_spire:[1.48,1.06,1.04]
 },form=hierarchy[name]||[meta.height>65?1.30:1.02,1,1];
 const visualHeight=meta.height*form[0],nativeTree=name==='ancient_oak'||name==='twisted_oak';
 // Keep the sculptor's broad crown rather than stretching an oak into a
 // narrow spire to match its old collision footprint. The actual trunk
 // still occupies the original obstacle; the crown is visual overhang.
 const oldWidth=meta.width*form[1],oldDepth=meta.depth*form[2],
       nativeWidth=visualHeight*mod.size.x/Math.max(.001,mod.size.y),nativeDepth=visualHeight*mod.size.z/Math.max(.001,mod.size.y),
       opticalArch=['foundry_arch','arch','astral_gateway','crystal_arch'].includes(name);
 // All other sculpted fixtures now retain most of their original aspect,
 // instead of stretching the art into a legacy cylinder or box. Blend in
 // scale-space, not world position, with a bounded visible overhang.
 const nativeWeight=opticalArch?.92:visualHeight>85?.83:.68,limit=opticalArch?1.85:visualHeight>85?1.72:1.48,
       nativeAspect=(old,native)=>old*THREE.MathUtils.clamp(Math.pow(Math.max(.05,native/Math.max(.001,old)),nativeWeight),.65,limit);
 const visualWidth=nativeTree?Math.max(oldWidth,nativeWidth*.90):nativeAspect(oldWidth,nativeWidth),
       visualDepth=nativeTree?Math.max(oldDepth,nativeDepth*.87):nativeAspect(oldDepth,nativeDepth);
 const sx=visualWidth/Math.max(.001,mod.size.x),sy=visualHeight/Math.max(.001,mod.size.y),sz=visualDepth/Math.max(.001,mod.size.z);
 detail.scale.set(sx,sy,sz);detail.position.set(-(mod.box.min.x+mod.box.max.x)*.5*sx,-mod.box.min.y*sy,-(mod.box.min.z+mod.box.max.z)*.5*sz);
 const shadowMeshes=[],near=[],far=[];detail.traverse(o=>{if(o.isMesh){o.receiveShadow=true;d3SculptureEnvironmentLight(o.material);shadowMeshes.push(o);}const lod=o.userData.sculpture_lod;if(lod==='near')near.push(o);else if(lod==='far'){far.push(o);o.visible=false;}});root.add(detail);
 // The native materials identify actual luminous surfaces, so the glow and
 // bounce light follow the sculpture instead of guessed bounding-box centers.
 root.updateMatrixWorld(true);const luminous=new THREE.Box3();
 detail.traverseVisible(q=>{if(q.isMesh&&q.material.emissive?.getHex()&&q.material.emissiveIntensity>.08){if(!q.geometry.boundingBox)q.geometry.computeBoundingBox();if(q.geometry.boundingBox)luminous.union(q.geometry.boundingBox.clone().applyMatrix4(q.matrixWorld));}});
 const emitter=luminous.isEmpty()?null:luminous.getCenter(new THREE.Vector3());
 if(!d3SculptureContact(root,mod,detail,far,visualWidth,visualHeight,visualDepth))d3Shadow(root,nativeTree?91:THREE.MathUtils.clamp(visualWidth*.70,55,139),nativeTree?63:THREE.MathUtils.clamp(visualDepth*.76,38,106));root.userData={...meta,visualHeight,visualWidth,visualDepth,nativeTree,opticalArch,sculptureLandmark:name,shadowMeshes,near,far,lod:'near',emitter};root.rotation.copy(legacy.rotation);root.scale.copy(legacy.scale);d3LandmarkPool(root,kind,o.index);return root;
}
const D3_UNDERSTORY=['fern_patch','fungal_patch','mossy_shards','exposed_roots','fallen_bark','ruined_fragment'];
const D3_UNDERSTORY_SIZES=[[53,23,45],[30,19,26],[26,8,17],[41,8,29],[36,7,18],[30,8,22]];
function d3SculptureUnderstory(variant){
 const name=D3_UNDERSTORY[variant],mod=D3_SCULPTURE_ASSETS.understory.modules?.get(name);if(!mod)return null;
 const root=new THREE.Group(),detail=mod.object.clone(true),[w,h,d]=D3_UNDERSTORY_SIZES[variant];
 const sx=w/Math.max(.001,mod.size.x),sy=h/Math.max(.001,mod.size.y),sz=d/Math.max(.001,mod.size.z);
 detail.scale.set(sx,sy,sz);detail.position.set(-(mod.box.min.x+mod.box.max.x)*.5*sx,-mod.box.min.y*sy,-(mod.box.min.z+mod.box.max.z)*.5*sz);
 detail.traverse(m=>{if(m.isMesh&&m.material?.color){m.material=m.material.clone();m.material.color.multiplyScalar(1.24);m.material.envMapIntensity=.88;}});
 root.add(detail);root.userData={understory:name,height:h,width:w,depth:d};
 // A small soft contact patch is instanced along with the real geometry.
 d3Shadow(root,w*.94,d*.78);return root;
}
const D3_CRYPT_COVER_SIZES=[[32,16,24],[30,5,27],[34,6,25],[23,14,20],[29,9,21],[23,13,21]];
function d3SculptureCryptCover(variant){
 const name='crypt_cover_'+variant,mod=D3_SCULPTURE_ASSETS.landmarks.modules?.get(name);if(!mod)return null;
 const root=new THREE.Group(),detail=mod.object.clone(true),[w,h,d]=D3_CRYPT_COVER_SIZES[variant];
 const sx=w/Math.max(.001,mod.size.x),sy=h/Math.max(.001,mod.size.y),sz=d/Math.max(.001,mod.size.z);
 detail.scale.set(sx,sy,sz);detail.position.set(-(mod.box.min.x+mod.box.max.x)*.5*sx,-mod.box.min.y*sy,-(mod.box.min.z+mod.box.max.z)*.5*sz);
 root.add(detail);root.userData={cryptCover:name,height:h,width:w,depth:d};d3Shadow(root,w*.86,d*.78);return root;
}
const D3_FOUNDRY_COVER_SIZES=[[32,9,27],[32,5,21],[25,11,23],[27,7,22],[24,13,21],[30,9,21]];
function d3SculptureFoundryCover(variant){
 const name='foundry_cover_'+variant,mod=D3_SCULPTURE_ASSETS.foundry.modules?.get(name);if(!mod)return null;
 const root=new THREE.Group(),detail=mod.object.clone(true),[w,h,d]=D3_FOUNDRY_COVER_SIZES[variant];
 const sx=w/Math.max(.001,mod.size.x),sy=h/Math.max(.001,mod.size.y),sz=d/Math.max(.001,mod.size.z);
 detail.scale.set(sx,sy,sz);detail.position.set(-(mod.box.min.x+mod.box.max.x)*.5*sx,-mod.box.min.y*sy,-(mod.box.min.z+mod.box.max.z)*.5*sz);
 root.add(detail);root.userData={foundryCover:name,height:h,width:w,depth:d};d3Shadow(root,w*.92,d*.76);return root;
}
const D3_RIFT_COVER_SIZES=[[32,8,26],[27,13,23],[26,7,23],[28,6,22],[33,6,24],[25,10,21]];
function d3SculptureRiftCover(variant){
 const name='rift_cover_'+variant,mod=D3_SCULPTURE_ASSETS.rift.modules?.get(name);if(!mod)return null;
 const root=new THREE.Group(),detail=mod.object.clone(true),[w,h,d]=D3_RIFT_COVER_SIZES[variant];
 const sx=w/Math.max(.001,mod.size.x),sy=h/Math.max(.001,mod.size.y),sz=d/Math.max(.001,mod.size.z);
 detail.scale.set(sx,sy,sz);detail.position.set(-(mod.box.min.x+mod.box.max.x)*.5*sx,-mod.box.min.y*sy,-(mod.box.min.z+mod.box.max.z)*.5*sz);
 root.add(detail);root.userData={riftCover:name,height:h,width:w,depth:d};d3Shadow(root,w*.89,d*.76);return root;
}
function d3SculptureSceneryLOD(model,o,d){
 const u=model.userData;if(!u.far?.length)return;
 const distance=Math.hypot(o.x-game.player.x,o.y-game.player.y),limit=[120,190,290][d.gpuQuality??2],far=distance>limit+(u.lod==='near'?22:-22),lod=far?'far':'near';
 if(u.lod!==lod){u.lod=lod;for(const q of u.near)q.visible=!far;for(const q of u.far)q.visible=far;}
}
function d3SculptureRegent(e,kind){return (e.biome??kind)===2&&e.boss===true&&(e.bossIndex||0)===2;}

function d3SculptureRequestFloor(kind=2){
 const a=D3_SCULPTURE_FLOORS,property=kind===0?'groveState':kind===1?'foundryState':kind===3?'riftState':'state';if(a[property]!=='idle')return;
 a[property]='loading';
 const keys=kind===0?['grove-earth','grove-stone','grove-moss','grove-autumn','grove-earth-normal','grove-stone-normal','grove-moss-normal','grove-autumn-normal']:kind===1?['foundry-basalt','foundry-brick','foundry-slag','foundry-iron','foundry-basalt-normal','foundry-brick-normal','foundry-slag-normal','foundry-iron-normal']:kind===3?['rift-slate','rift-observatory','rift-shards','rift-inlay','rift-slate-normal','rift-observatory-normal','rift-shards-normal','rift-inlay-normal']:['crypt-stone','crypt-court','crypt-debris','crypt-trim','crypt-stone-normal','crypt-court-normal','crypt-debris-normal','crypt-trim-normal'];
 Promise.all(keys.map(async key=>{
  const tex=await new THREE.TextureLoader().loadAsync('data:image/jpeg;base64,'+d3SculptureEncoded(key));
  tex.wrapS=tex.wrapT=THREE.RepeatWrapping;if(key.startsWith('crypt-trim'))tex.wrapT=THREE.ClampToEdgeWrapping;tex.colorSpace=key.endsWith('-normal')?THREE.NoColorSpace:THREE.SRGBColorSpace;tex.anisotropy=2;a.textures[key]=tex;d3SculptureRelease(key);
 })).then(()=>a[property]='ready').catch(()=>a[property]='failed');
}
function d3SculptureGroveFloorName(stage){return 'grove-earth';}
function d3SculptureFloor(stage,kind=2){
 const a=D3_SCULPTURE_FLOORS;
 return kind===0?(a.groveState==='ready'?a.textures[d3SculptureGroveFloorName(stage)]:null):kind===1?(a.foundryState==='ready'?a.textures['foundry-basalt']:null):kind===3?(a.riftState==='ready'?a.textures['rift-slate']:null):a.state==='ready'?a.textures[stage===3?'crypt-court':'crypt-stone']:null;
}
function d3SculptureFloorNormal(stage,kind=2){const a=D3_SCULPTURE_FLOORS;return kind===0?(a.groveState==='ready'?a.textures[d3SculptureGroveFloorName(stage)+'-normal']:null):kind===1?(a.foundryState==='ready'?a.textures['foundry-basalt-normal']:null):kind===3?(a.riftState==='ready'?a.textures['rift-slate-normal']:null):a.state==='ready'?a.textures[(stage===3?'crypt-court':'crypt-stone')+'-normal']:null;}

// A bounded directional shadow map. Real silhouettes anchor the new scenery
// and actors; only the nearest visible casters participate in the shadow pass.
function d3SculptureShadowPass(d,w,h,active){
 const on=!!active;
 if(d.sculptureShadows!==on){
  d.sculptureShadows=on;d.renderer.shadowMap.enabled=on;d.renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  d.sun.castShadow=on;d.floor.receiveShadow=on;d.floor.material.needsUpdate=true;
  if(on){d.renderer.shadowMap.autoUpdate=false;d.renderer.shadowMap.needsUpdate=true;d.sun.shadow.mapSize.set(1024,1024);d.sun.shadow.bias=-.0004;d.sun.shadow.normalBias=.54;d.sun.shadow.radius=1.7;d.scene.add(d.sun.target);}
  else {d.renderer.shadowMap.autoUpdate=true;d.sun.position.set(-360,600,-250);d.sun.target.position.set(0,0,0);}
 }
 if(!on)return;
 const budget=D3_RENDER_BUDGETS[d.gpuQuality??2],mapSize=d.gpuQuality===0?512:1024;
 if(d.sun.shadow.mapSize.x!==mapSize){d.sun.shadow.map?.dispose();d.sun.shadow.map=null;d.sun.shadow.mapSize.set(mapSize,mapSize);d.renderer.shadowMap.needsUpdate=true;}
 if(d.staticTag||d.renderSerial%budget.shadowEvery===0)d.renderer.shadowMap.needsUpdate=true;
 const z=game.camY*DELVE_3D_Z,span=Math.max(w,h*DELVE_3D_Z)*.66+115,cam=d.sun.shadow.camera;
 d.sun.position.set(game.camX-410,470,z+(d.zone===0?74:315));d.sun.target.position.set(game.camX,0,z);d.sun.target.updateMatrixWorld();
 if(cam.left!==-span){cam.left=-span;cam.right=span;cam.top=span;cam.bottom=-span;cam.near=20;cam.far=1250;cam.updateProjectionMatrix();}
 const shadowDistance=m=>Math.max(0,m.position.distanceTo(d.player.position)-Math.max(m.userData.visualWidth||0,m.userData.visualDepth||0)*.32*m.scale.x);
 const closest=(models,n)=>new Set([...models].filter(m=>m.userData.shadowMeshes?.length&&!m.userData.occluding).sort((a,b)=>shadowDistance(a)-shadowDistance(b)).slice(0,n));
 const actors=closest(d.actorMap.values(),budget.shadows),props=closest(d.propMap.values(),budget.propShadows);
 for(const m of [d.player,...d.actorMap.values(),...d.propMap.values()]){
  if(!m)continue;const cast=m===d.player||actors.has(m)||props.has(m);
  for(const o of m.userData.shadowMeshes||[])o.castShadow=cast;
 }
}

// Equipment inspection renders the actual equipped, rigged character with the
// same WebGL context as combat. Cache the result until gear, size or orbit changes.
// No extra continuously rendering GPU context is created on phones.
let d3Inspect=null;
// Choose the starting showcase bearing from actual skinned equipment
// geometry. A greatsword or staff can otherwise obscure the face in the
// exact default stance. This is a static, once-per-loadout assessment;
// subsequent manual rotation is relative to that bearing and unrestricted.
function d3InspectOrbitChoice(q,head){
 const fallback={angle:.28,blocked:0,baseline:0};
 if(!head||!q.bounds)return fallback;
 try{
  const weapon=[];
  for(const o of q.actor.userData.slots||[]){
   if(o.visible&&o.userData.asset_set==='weapons')o.traverseVisible(m=>{if(m.isMesh)weapon.push(m);});
  }
  if(!weapon.length)return fallback;
  const originHead=head.getWorldPosition(new THREE.Vector3()),headBox=new THREE.Box3();
  for(const o of q.actor.userData.slots||[]){
   if(o.visible&&o.userData.asset_set==='base'&&o.userData.equip_slot==='head')o.traverseVisible(m=>{
    if(!m.isMesh)return;const b=m.isSkinnedMesh?m.boundingBox:m.geometry.boundingBox;
    if(b&&!b.isEmpty())headBox.union(b.clone().applyMatrix4(m.matrixWorld));
   });
  }
  const face=headBox.isEmpty()?originHead.clone().add(new THREE.Vector3(0,5,0)):headBox.getCenter(new THREE.Vector3()),sz=headBox.isEmpty()?new THREE.Vector3(12,17,10):headBox.getSize(new THREE.Vector3());
  const center=q.bounds.getCenter(new THREE.Vector3()),ray=new THREE.Raycaster(),angles=[.28,-.17,.65,-.62,.98,-.94],samples=[[-.24,-.18],[.24,-.18],[0,0],[-.21,.22],[.21,.22],[0,.35]];
  let best=null,base=0;
  for(const a of angles){
   const eye=new THREE.Vector3(center.x+Math.sin(a)*190,center.y+12,center.z+Math.cos(a)*190);
   const horizontal=new THREE.Vector3(Math.cos(a),0,-Math.sin(a));let blocked=0;
   for(const [x,y] of samples){
    const target=face.clone().addScaledVector(horizontal,x*sz.x);target.y+=y*sz.y;
    const dir=target.clone().sub(eye);ray.near=0;ray.far=Math.max(1,dir.length()-2.5);ray.set(eye,dir.normalize());
    if(ray.intersectObjects(weapon,false).length)blocked++;
   }
   if(a===.28)base=blocked;
   const score=blocked*20+Math.abs(a-.28)*1.4+Math.max(0,Math.abs(a)-.78)*3;
   if(!best||score<best.score)best={angle:a,blocked,score};
   if(a===.28&&blocked===0)break;
  }
  return {angle:best.angle,blocked:best.blocked,baseline:base};
 }catch(_){return fallback;}
}
function d3InspectPortrait(canvas,angle=.28,close=false,detailView=false){
 if(data.combatView3D===false||data.sculptureDetail===false||delve3DFailed||typeof THREE==='undefined'||delve3D?.sculptureFailed)return false;
 const d=initDelve3D();if(!d)return false;
 const rect=canvas.getBoundingClientRect();if(rect.width<8||rect.height<8)return false;
 d3SculptureRequest('hero');if(!d3SculptureReady('hero'))return false;
 // Static equipment views may use more pixels than the continuously rendered arena.
 const cap=close?(d.gpuQuality===0?820:1100):560,dpr=Math.min(close?2.2:1.6,Math.max(close?1.65:1,window.devicePixelRatio||1),cap/Math.max(rect.width,rect.height)),w=Math.max(1,Math.round(rect.width*dpr)),h=Math.max(1,Math.round(rect.height*dpr));
 const spec=d3HeroSpec(data),tier=typeof weaponArtTier==='function'?weaponArtTier():1,gear=spec.key+':'+data.weaponType+':'+tier;
 const rank=d3InlayRank(data.weaponType,tier);
 const key=[gear,w,h,angle.toFixed(3),close,detailView,rank].join(':');
 if(canvas.dataset.sculpturePortrait===key&&canvas.width===w&&canvas.height===h)return true;
 try{
  if(!d3Inspect||d3Inspect.context!==d){
   if(d3Inspect?.actor)d3SculptureDispose(d3Inspect.actor);d3Inspect?.target?.dispose();d3Inspect?.sun?.shadow.dispose();
   const scene=new THREE.Scene(),camera=new THREE.OrthographicCamera(-1,1,1,-1,.5,800);
   const sky=new THREE.HemisphereLight(0xe2e9ed,0x5f5660,.83),sun=new THREE.DirectionalLight(0xffe0b5,3.15),fill=new THREE.DirectionalLight(0xbcd6f0,.56),rim=new THREE.DirectionalLight(0x92bcea,2.0);
   sun.position.set(-90,140,110);sun.target.position.set(0,48,0);fill.position.set(115,72,85);rim.position.set(72,102,-106);
   sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.bias=-.00012;sun.shadow.normalBias=.18;sun.shadow.radius=1.2;sun.shadow.autoUpdate=false;
   const sc=sun.shadow.camera;sc.left=sc.bottom=-78;sc.right=sc.top=78;sc.near=12;sc.far=340;sc.updateProjectionMatrix();
   scene.add(sky,sun,sun.target,fill,rim);scene.environmentIntensity=.75;
   if(!d.sculptureLighting)d3SculptureLighting(d);scene.environment=d.sculptureLighting.texture;
   d3Inspect={context:d,scene,camera,sun,actor:null,gear:'',target:null,shadowDirty:true};
  }
  const q=d3Inspect;if(q.failed)return false;
  if(q.gear!==gear||!q.actor){
   if(q.actor){d3SculptureDispose(q.actor);q.scene.remove(q.actor);}
   q.actor=d3SculptureHero(spec);q.gear=gear;
   d3SculptureEquip(q.actor,data.weaponType,tier);
   d3SculpturePose(q.actor,d3HeroMotion(q.actor,data.weaponType,0),.48,false);
   q.scene.add(q.actor);q.actor.updateMatrixWorld(true);q.actor.userData.rig.traverseVisible(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});q.shadowDirty=true;
   // Compute exact visible posed bounds once per gear change. Invisible modular
   // variants must not affect the portrait framing; the actual weapon may.
   const b=new THREE.Box3();q.actor.userData.rig.traverseVisible(o=>{
    if(!o.isMesh)return;if(o.isSkinnedMesh)o.computeBoundingBox();
    else if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
    const bounds=o.isSkinnedMesh?o.boundingBox:o.geometry.boundingBox;
    if(bounds&&!bounds.isEmpty())b.union(bounds.clone().applyMatrix4(o.matrixWorld));
   });
   q.bounds=b;
   let head=null;q.actor.userData.rig.traverse(o=>{if(o.isBone&&o.name==='head')head=o;});
   q.headHeight=head?head.getWorldPosition(new THREE.Vector3()).y:77;
   q.orbitChoice=d3InspectOrbitChoice(q,head);
  }
  d3InlayShow(q.actor,rank);
  const center=q.bounds.getCenter(new THREE.Vector3()),size=q.bounds.getSize(new THREE.Vector3()),aspect=w/h;
  angle+=((q.orbitChoice?.angle??.28)-.28);
  // Frame the actual posed weapon and selected gear, not the union of every
  // invisible variant or an arbitrary orbit radius. The detail view centers
  // the head and chest, whereas the full view uses the real posed bounds.
  const focus=detailView||!close,projectedWidth=Math.abs(Math.cos(angle))*size.x+Math.abs(Math.sin(angle))*size.z;
  const targetY=detailView?q.headHeight-4:close?center.y:q.headHeight-13;
  const vh=detailView?Math.max(41,32/aspect):close?Math.max(size.y*1.13,projectedWidth*1.12/aspect,76):Math.max(48,50/aspect);
  d3FacePose(q.actor,0,0,0,true);
  d3VigilMood(q.actor,detailView?'focus':'idle',detailView?.34:1);
  const camera=q.camera;camera.left=-vh*aspect*.5;camera.right=-camera.left;camera.top=vh*.5;camera.bottom=-camera.top;camera.updateProjectionMatrix();
  const targetX=focus?0:center.x,targetZ=focus?0:center.z;
  camera.position.set(targetX+Math.sin(angle)*190,targetY+(close?12:8),targetZ+Math.cos(angle)*190);camera.lookAt(targetX,targetY,targetZ);
  if(!q.target||q.target.width!==w||q.target.height!==h){q.target?.dispose();q.target=new THREE.WebGLRenderTarget(w,h,{format:THREE.RGBAFormat,type:THREE.UnsignedByteType,depthBuffer:true});q.target.texture.colorSpace=THREE.SRGBColorSpace;q.target.texture.generateMipmaps=false;}
  const renderer=d.renderer,previous=renderer.getRenderTarget(),clear=renderer.getClearColor(new THREE.Color()),alpha=renderer.getClearAlpha();
  const pixels=new Uint8Array(w*h*4),shadows=renderer.shadowMap,shadowState={enabled:shadows.enabled,type:shadows.type,autoUpdate:shadows.autoUpdate,needsUpdate:shadows.needsUpdate};
  // Static inspection has its own shadow map and does not alter the combat
  // map's scheduling; re-bake only on a posed equipment/detail change.
  if(q.detailView!==detailView){q.detailView=detailView;q.shadowDirty=true;}
  try{shadows.enabled=true;shadows.type=THREE.PCFSoftShadowMap;shadows.autoUpdate=false;shadows.needsUpdate=q.shadowDirty;q.sun.shadow.needsUpdate=q.shadowDirty;
   renderer.setRenderTarget(q.target);renderer.setClearColor(0x000000,0);renderer.clear(true,true,true);renderer.render(q.scene,camera);renderer.readRenderTargetPixels(q.target,0,0,w,h,pixels);q.shadowDirty=false;}
  finally{Object.assign(shadows,shadowState);renderer.setRenderTarget(previous);renderer.setClearColor(clear,alpha);}
  // Empty frames (unsupported target/readback) gracefully retain original art.
  if(!pixels.some((v,i)=>i%4===3&&v>8)){q.failed=true;return false;}
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
  const ctx=canvas.getContext('2d'),img=ctx.createImageData(w,h);
  for(let y=0;y<h;y++)img.data.set(pixels.subarray((h-y-1)*w*4,(h-y)*w*4),y*w*4);
  ctx.putImageData(img,0,0);canvas.dataset.sculpturePortrait=key;canvas.dataset.renderMode='sculpture';return true;
 }catch(_){if(d3Inspect)d3Inspect.failed=true;delete canvas.dataset.sculpturePortrait;return false;}
}
let d3InspectAngle=.28,d3InspectDrag=null,d3InspectDetail=false;
function d3InspectFrame(){
 const dlg=$('gearInspect');if(!dlg?.open)return;
 const c=$('gearInspectCanvas'),ok=d3InspectPortrait(c,d3InspectAngle,true,d3InspectDetail);
 const toggle=$('gearInspectHelmet');toggle.parentElement.hidden=!d3HeroSpec(data).kit;
 toggle.disabled=!ok;toggle.checked=data.hideDelveHelmet!==true;
 const status=$('gearInspectStatus'),message=ok?'Drag or use the arrows to rotate.':D3_SCULPTURE_ASSETS.hero.state==='failed'||d3Inspect?.failed?'Detailed model unavailable on this device.':'Preparing equipped model…';if(status.textContent!==message)status.textContent=message;
 $('gearInspectLeft').disabled=$('gearInspectRight').disabled=$('gearInspectZoom').disabled=!ok;
 $('gearInspectZoom').textContent=d3InspectDetail?'Full view':'Detail view';$('gearInspectZoom').setAttribute('aria-pressed',String(d3InspectDetail));
 if(!ok){const rect=c.getBoundingClientRect(),w=Math.max(1,Math.round(rect.width)),h=Math.max(1,Math.round(rect.height));if(c.width!==w||c.height!==h){c.width=w;c.height=h;}const g=c.getContext('2d');g.clearRect(0,0,w,h);DeepwellAvatar.render(g,{x:w/2,y:h*.90,scale:Math.min(w,h)*.0048,time:0,pose:'idle',data});c.dataset.renderMode='classic';}
}
function d3InstallInspector(){
 if($('gearInspect'))return;
 const button=document.createElement('button');button.id='gearInspectOpen';button.className='gear-inspect-open';button.type='button';button.textContent='Inspect';button.hidden=true;$('loadoutAvatar').append(button);
 const dlg=document.createElement('dialog');dlg.id='gearInspect';dlg.className='gear-inspection';dlg.setAttribute('aria-labelledby','gearInspectTitle');
 dlg.innerHTML='<header><h2 id="gearInspectTitle">Equipment inspection</h2><button type="button" id="gearInspectClose" aria-label="Close equipment inspection">×</button></header><canvas id="gearInspectCanvas" aria-label="Your equipped adventurer, rotatable three-dimensional model"></canvas><div class="gear-inspection-controls"><button id="gearInspectLeft" type="button" aria-label="Rotate left">←</button><button id="gearInspectZoom" type="button" aria-pressed="false">Detail view</button><button id="gearInspectRight" type="button" aria-label="Rotate right">→</button></div><div class="gear-inspection-caption"><p id="gearInspectStatus" role="status">Preparing equipped model…</p><label hidden><input type="checkbox" id="gearInspectHelmet">Show helmet</label></div>';
 document.body.append(dlg);const c=$('gearInspectCanvas');
 button.onclick=()=>{if(!button.hidden&&!dlg.open){d3InspectAngle=.28;d3InspectDetail=false;dlg.showModal();d3InspectFrame();$('gearInspectClose').focus();}};
 $('gearInspectHelmet').onchange=event=>{
  data.hideDelveHelmet=!event.target.checked;
  save();d3InspectFrame();render();
 };
 $('gearInspectClose').onclick=()=>dlg.close();$('gearInspectZoom').onclick=()=>{d3InspectDetail=!d3InspectDetail;d3InspectFrame();};
 $('gearInspectLeft').onclick=()=>{d3InspectAngle-=Math.PI/6;d3InspectFrame();};$('gearInspectRight').onclick=()=>{d3InspectAngle+=Math.PI/6;d3InspectFrame();};
 dlg.addEventListener('close',()=>{d3InspectDrag=null;if(button.isConnected)button.focus({preventScroll:true});});
 document.addEventListener('keydown',e=>{if(!dlg.open||e.key==='Tab')return;if(['Escape','ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();e.stopImmediatePropagation();if(e.key==='Escape')dlg.close();else if(c.dataset.renderMode==='sculpture'){d3InspectAngle+=(e.key==='ArrowLeft'?-1:1)*Math.PI/6;d3InspectFrame();}}},true);
 c.addEventListener('pointerdown',e=>{if(c.dataset.renderMode!=='sculpture')return;d3InspectDrag={id:e.pointerId,x:e.clientX,angle:d3InspectAngle};c.setPointerCapture(e.pointerId);});
 c.addEventListener('pointermove',e=>{if(d3InspectDrag?.id===e.pointerId)d3InspectAngle=d3InspectDrag.angle+(e.clientX-d3InspectDrag.x)*.013;});
 c.addEventListener('pointerup',()=>d3InspectDrag=null);c.addEventListener('pointercancel',()=>d3InspectDrag=null);
}

/* Bestiary inspection uses the actual near-detail rig and its original clips.
   The existing WebGL context only redraws on interaction or explicit playback. */
function d3BestiarySpec(entry){
 if(!entry||entry.cat!=='Enemies')return null;
 const b=/^boss_(\d+)_(\d+)$/.exec(entry.id);
 if(b){const biome=Number(b[1]),index=Number(b[2]);if(D3_WARDENS[biome]?.species[index])return {catalog:D3_WARDENS[biome].catalog,biome,index,boss:true};if(biome===2&&index===2)return {catalog:'regent',biome,index,boss:true};return null;}
 const creature=/^creature_(\d+)_(\d+)$/.exec(entry.id);
 if(creature){const biome=Number(creature[1]),index=Number(creature[2]);if([0,1,2,3].includes(biome)&&index>=0&&index<6)return {catalog:biome===0?'forest':biome===1?'emberCreatures':biome===2?'cryptCreatures':'riftCreatures',biome,index,boss:false};}
 return null;
}
let d3Bestiary=null,d3BestiarySerial=0;
function d3DisposeBestiary(){
 const q=d3Bestiary;d3Bestiary=null;if(!q)return;
 if(q.raf)cancelAnimationFrame(q.raf);
 if(q.actor){d3SculptureDispose(q.actor);q.scene?.remove(q.actor);}
 q.target?.dispose();q.sun?.shadow.dispose();
}
function d3BestiaryActor(spec){
 const sample={biome:spec.biome,visualType:spec.index,bossIndex:spec.index,boss:spec.boss,elite:false,champion:false};
 const actor=d3GuardianCatalog(spec.catalog)?d3SculptureGuardian(sample):spec.catalog==='regent'?d3SculptureActor('regent'):d3SculptureCreature(sample,spec.catalog);
 const u=actor.userData,materials=new Map();
 // The combat floor shadow cannot follow a raised or zoomed camera.
 // A single contact ellipse stays on the painted pedestal instead.
 for(const o of actor.children)if(o.material===delve3D.shadowMat)o.visible=false;
 // Studio lighting must never mutate the shared combat materials. Retain
 // the authored maps and vertex colors, but give this clone its own shader.
 u.rig.traverse(o=>{
  if(!o.isMesh)return;
  const copy=m=>{
   if(!materials.has(m)){const mat=m.clone();delete mat.userData.actorLighting;d3SculptureActorLight(mat,false);materials.set(m,mat);}return materials.get(m);
  };
  o.material=Array.isArray(o.material)?o.material.map(copy):copy(o.material);
  o.castShadow=true;o.receiveShadow=true;
 });
 u.ownedMaterials=[...materials.values()];
 (u.near||[]).forEach(o=>o.visible=true);(u.far||[]).forEach(o=>o.visible=false);
 return actor;
}
// Project a second box at 45 degrees while skinning each vertex once.
// The corners of an ordinary box overestimate the swept width of curved
// wings and round bodies. Neither measurement repeats during playback.
function d3BestiaryBounds(actor,box){
 const v=new THREE.Vector3(),rotated=new THREE.Vector3();
 actor.updateMatrixWorld(true);
 actor.userData.rig.traverseVisible(o=>{
  if(!o.isMesh)return;
  for(let i=0,n=o.geometry.attributes.position.count;i<n;i++){
   o.getVertexPosition(i,v).applyMatrix4(o.matrixWorld);
   box.expandByPoint(v);
   box.diagonal.expandByPoint(rotated.set((v.x-v.z)*Math.SQRT1_2,v.y,(v.x+v.z)*Math.SQRT1_2));
  }
 });
}
function d3BestiaryFrame(){
 const q=d3Bestiary,c=$('bestiaryInspectCanvas');if(!q?.actor||!c||!$('bestiaryInspect')?.open)return false;
 const rect=c.getBoundingClientRect();if(rect.width<8||rect.height<8)return false;
 const d=q.context,cap=d.gpuQuality===0?650:970,dpr=Math.min(2,Math.max(1.5,window.devicePixelRatio||1),cap/Math.max(rect.width,rect.height));
 const w=Math.max(1,Math.round(rect.width*dpr)),h=Math.max(1,Math.round(rect.height*dpr)),aspect=w/h;
 const key=[w,h,q.angle.toFixed(3),q.pose,q.phase.toFixed(3),q.zoom].join(':');if(q.key===key)return true;
 if(q.poseKey!==q.pose+':'+q.phase){
  q.bounds=d3BestiaryClip(q);d3SculpturePose(q.actor,q.pose,q.phase,false);q.poseKey=q.pose+':'+q.phase;q.shadowDirty=true;
 }
 const box=q.bounds;if(!box||box.isEmpty())return false;
 const center=box.getCenter(new THREE.Vector3()),size=box.getSize(new THREE.Vector3());
 const diag=box.diagonal.getSize(new THREE.Vector3()),bias=box.diagonal.getCenter(new THREE.Vector3());
 bias.x-=(center.x-center.z)*Math.SQRT1_2;bias.z-=(center.x+center.z)*Math.SQRT1_2;
 const span=(v,a)=>Math.abs(Math.cos(a))*v.x+Math.abs(Math.sin(a))*v.z;
 const extent=a=>{
  const t=a-Math.PI/4;
  return Math.min(span(size,a),span(diag,t)+2*Math.abs(bias.x*Math.cos(t)-bias.z*Math.sin(t)));
 };
 const projected=extent(q.angle),depth=extent(q.angle-Math.PI/2);
 // Look down on very low creatures to reveal the shape of their backs.
 // Keep feet on the painted dais and center winged actors in open air.
 const tilt=q.floating ? .09 : .095+.29*clamp(1.75-2.5*size.y/projected,0,1);
 const full=Math.max((size.y+.38*tilt*depth)/.70,projected/(q.floating ? .91 : .857)/aspect,1),vh=q.zoom?full*.55:full;
 const lift=q.floating?Math.min(.306,.477*size.y/full):.347-.255*depth*tilt/full;
 const targetY=q.zoom?box.min.y+size.y*.635:box.min.y+lift*vh;
 const cam=q.camera;cam.left=-vh*aspect/2;cam.right=-cam.left;cam.top=vh/2;cam.bottom=-cam.top;
 cam.updateProjectionMatrix();const radius=Math.max(190,full*2.4);cam.position.set(center.x+Math.sin(q.angle)*radius,targetY+radius*tilt,center.z+Math.cos(q.angle)*radius);cam.lookAt(center.x,targetY,center.z);
 if(!q.target||q.target.width!==w||q.target.height!==h){q.target?.dispose();q.target=new THREE.WebGLRenderTarget(w,h,{format:THREE.RGBAFormat,type:THREE.UnsignedByteType,depthBuffer:true});q.target.texture.colorSpace=THREE.SRGBColorSpace;q.target.texture.generateMipmaps=false;}
 if(q.shadowDirty){
  const span=Math.max(size.x,size.y,size.z)*.83+14;
  q.sun.target.position.copy(center);q.sun.position.copy(center).add(new THREE.Vector3(-1.04,1.45,1.12).multiplyScalar(span*2));
  const sc=q.sun.shadow.camera;sc.left=sc.bottom=-span;sc.right=sc.top=span;sc.near=1;sc.far=span*8;sc.updateProjectionMatrix();q.sun.target.updateMatrixWorld();
 }
 const renderer=d.renderer,previous=renderer.getRenderTarget(),clear=renderer.getClearColor(new THREE.Color()),alpha=renderer.getClearAlpha();
 const ctx=c.getContext('2d');
 if(!q.buffer||q.buffer.width!==w||q.buffer.height!==h){
  q.buffer=ctx.createImageData(w,h);q.pixels=new Uint8Array(w*h*4);
 }
 const pixels=q.pixels,shadows=renderer.shadowMap,oldShadow={enabled:shadows.enabled,type:shadows.type,autoUpdate:shadows.autoUpdate,needsUpdate:shadows.needsUpdate};
 try{
  shadows.enabled=true;shadows.type=THREE.PCFSoftShadowMap;shadows.autoUpdate=false;shadows.needsUpdate=q.shadowDirty;q.sun.shadow.needsUpdate=q.shadowDirty;
  renderer.setRenderTarget(q.target);renderer.setClearColor(0x000000,0);renderer.clear(true,true,true);renderer.render(q.scene,cam);renderer.readRenderTargetPixels(q.target,0,0,w,h,pixels);q.shadowDirty=false;
 }finally{Object.assign(shadows,oldShadow);renderer.setRenderTarget(previous);renderer.setClearColor(clear,alpha);}
 if(!pixels.some((v,i)=>i%4===3&&v>8))return false;
 if(c.width!==w||c.height!==h){c.width=w;c.height=h;}
 const img=q.buffer;
 for(let y=0;y<h;y++)img.data.set(pixels.subarray((h-y-1)*w*4,(h-y)*w*4),y*w*4);
 ctx.putImageData(img,0,0);q.key=key;c.dataset.renderMode='sculpture';return true;
}
// Keep one view across a full action. Individual pose bounds make a creature
// appear to shrink as it winds up, and reskin every vertex on every frame.
function d3BestiaryClip(q){
 const actor=q.actor;
 q.frames??=new Map();
 if(!q.frames.has(q.pose)){
  const box=new THREE.Box3();box.diagonal=new THREE.Box3();
  for(const t of [0,.15,.33,.49,.62,.76,.89,1]){
   d3SculpturePose(actor,q.pose,t,false);
   d3BestiaryBounds(actor,box);
  }
  q.frames.set(q.pose,box);
 }
 return q.frames.get(q.pose);
}
function d3BestiaryGlyph(action){
 const paths={
  play:'<path fill="currentColor" stroke="none" d="M6 3.5 20.5 12 6 20.5Z"/>',
  pause:'<path stroke-width="4" d="M8 5V19 M16 5V19"/>',
  left:'<path d="M8 6 3 11l5 5 M4 11Q8 5 16 8C22 10 22 17 13 18.5"/>',
  right:'<path d="m16 6 5 5-5 5 M20 11Q16 5 8 8C2 10 2 17 11 18.5"/>',
  close:'<path d="m6 6 12 12M18 6 6 18"/>'
 };
 return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+paths[action]+'</svg>';
}
function d3BestiaryPlayback(q,playing){
 const button=$('bestiaryInspectPlay');
 q.playing=playing;q.tick=0;
 button.innerHTML=d3BestiaryGlyph(playing?'pause':'play');
 button.setAttribute('aria-pressed',String(playing));
 button.setAttribute('aria-label',playing?'Pause animation':'Play animation');
 if(playing)d3BestiarySchedule();
}
function d3BestiarySchedule(){
 const q=d3Bestiary;if(!q||q.raf)return;
 q.raf=requestAnimationFrame(now=>{
  if(d3Bestiary!==q)return;
  q.raf=0;
  if(!$('bestiaryInspect')?.open||document.hidden)return;
  if(q.playing){
   const interval=q.context.gpuQuality===0?1000/15:1000/24;
   if(q.tick&&now-q.tick<interval-1){d3BestiarySchedule();return;}
   const seconds=q.actor.userData.clips.get(q.pose).getClip().duration;
   const step=q.tick?Math.min(.125,(now-q.tick)*.001):0;
   q.tick=now;
   q.phase=(q.phase+step/Math.max(.16,seconds))%1;
   $('bestiaryInspectPhase').value=Math.round(q.phase*100);
  }
  try{
   if(!d3BestiaryFrame())throw Error('Empty model');
   if(q.playing)d3BestiarySchedule();
  }catch(_){
   d3BestiaryPlayback(q,false);$('bestiaryInspectStatus').textContent='Model view is unavailable on this device.';
  }
 });
}
function d3InstallBestiaryInspector(){
 if($('bestiaryInspect'))return $('bestiaryInspect');
 const dlg=document.createElement('dialog');dlg.id='bestiaryInspect';dlg.className='gear-inspection';dlg.setAttribute('aria-labelledby','bestiaryInspectTitle');
 dlg.innerHTML='<header><div><small id="bestiaryInspectRegion"></small><h2 id="bestiaryInspectTitle">Creature inspection</h2></div>'+
  '<button id="bestiaryInspectClose" type="button" aria-label="Close creature inspection">'+d3BestiaryGlyph('close')+'</button></header>'+
  '<div class="folio-stage"><canvas id="bestiaryInspectCanvas" aria-label="Rotatable creature model" aria-describedby="bestiaryInspectStatus"></canvas></div>'+
  '<div class="gear-inspection-controls"><button id="bestiaryInspectLeft" type="button" aria-label="Rotate left">'+d3BestiaryGlyph('left')+'</button>'+
  '<button id="bestiaryInspectZoom" type="button" aria-pressed="false">Detail view</button>'+
  '<button id="bestiaryInspectRight" type="button" aria-label="Rotate right">'+d3BestiaryGlyph('right')+'</button></div>'+
  '<div class="folio-motion"><label class="folio-pose"><span class="sr-only">Animation</span><select id="bestiaryInspectPose"></select></label>'+
  '<button id="bestiaryInspectPlay" type="button" aria-label="Play animation" aria-pressed="false">'+d3BestiaryGlyph('play')+'</button>'+
  '<input id="bestiaryInspectPhase" aria-label="Animation frame" type="range" min="0" max="100" value="40"></div>'+
  '<p id="bestiaryInspectStatus" role="status"></p>';
 document.body.append(dlg);const c=$('bestiaryInspectCanvas');
 $('bestiaryInspectClose').onclick=()=>dlg.close();
 $('bestiaryInspectLeft').onclick=()=>{if(d3Bestiary?.actor){d3Bestiary.angle-=Math.PI/6;d3BestiarySchedule();}};
 $('bestiaryInspectRight').onclick=()=>{if(d3Bestiary?.actor){d3Bestiary.angle+=Math.PI/6;d3BestiarySchedule();}};
 $('bestiaryInspectZoom').onclick=()=>{
  const q=d3Bestiary;if(!q?.actor)return;
  q.zoom=!q.zoom;$('bestiaryInspectZoom').textContent=q.zoom?'Full view':'Detail view';
  $('bestiaryInspectZoom').setAttribute('aria-pressed',String(q.zoom));d3BestiarySchedule();
 };
 $('bestiaryInspectPlay').onclick=()=>{
  const q=d3Bestiary;if(q?.actor)d3BestiaryPlayback(q,!q.playing);
 };
 $('bestiaryInspectPose').onchange=e=>{
  const q=d3Bestiary;if(!q?.actor)return;
  q.pose=e.target.value;q.tick=0;
  if(q.playing)q.phase=0;
  d3BestiarySchedule();
 };
 // Stop on contact, even if the thumb is already over the requested
 // frame. A native range emits no input event on Home at zero or End
 // at one hundred, and playback can otherwise run past that frame.
 const track=$('bestiaryInspectPhase');
 const scrub=()=>{
  const q=d3Bestiary;if(!q?.actor)return;
  if(q.playing)d3BestiaryPlayback(q,false);
  q.phase=Number(track.value)/100;d3BestiarySchedule();
 };
 track.oninput=scrub;
 track.onpointerdown=e=>{if(e.isPrimary&&e.button===0)scrub();};
 track.onkeydown=e=>{
  if(['Home','End','ArrowLeft','ArrowRight','ArrowUp','ArrowDown','PageUp','PageDown'].includes(e.key))scrub();
 };
 document.addEventListener('visibilitychange',()=>{
  if(!dlg.open)return;
  if(document.hidden&&d3Bestiary?.playing)d3BestiaryPlayback(d3Bestiary,false);
  if(!document.hidden)d3BestiarySchedule();
 });
 c.addEventListener('pointerdown',e=>{const q=d3Bestiary;if(!q?.actor)return;q.drag={id:e.pointerId,x:e.clientX,angle:q.angle};c.setPointerCapture(e.pointerId);});
 c.addEventListener('pointermove',e=>{const q=d3Bestiary;if(q?.drag?.id===e.pointerId){q.angle=q.drag.angle+(e.clientX-q.drag.x)*.012;d3BestiarySchedule();}});
 for(const ev of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(ev,()=>{if(d3Bestiary)d3Bestiary.drag=null;});
 dlg.addEventListener('close',()=>{const button=d3Bestiary?.button;d3BestiarySerial++;d3DisposeBestiary();if(button?.isConnected)button.focus({preventScroll:true});});
 // Handle the topmost surface before the underlying Codex's capture
 // listener. Esc should return to this creature, not exit both screens.
 window.addEventListener('keydown',e=>{
  if(!dlg.open)return;
  if(e.key==='Escape'){
   e.preventDefault();e.stopPropagation();dlg.close();
  }else if(e.target===c&&['ArrowLeft','ArrowRight'].includes(e.key)){
   e.preventDefault();e.stopPropagation();
   if(d3Bestiary?.actor){
    d3Bestiary.angle+=(e.key==='ArrowLeft'?-1:1)*Math.PI/6;
    d3BestiarySchedule();
   }
  }
 },true);
 window.addEventListener('resize',()=>{if(dlg.open)d3BestiarySchedule();},{passive:true});
 return dlg;
}
async function d3OpenBestiaryInspector(entry,button){
 const spec=d3BestiarySpec(entry);if(!spec||!codexCanRead(entry))return false;
 if(data.combatView3D===false||data.sculptureDetail===false||delve3DFailed||typeof THREE==='undefined')return false;
 const d=initDelve3D();if(!d||d.sculptureFailed)return false;
 const dlg=d3InstallBestiaryInspector();if(dlg.open)return false;
 const serial=++d3BestiarySerial;d3Bestiary={context:d,button,angle:.30,phase:.40,pose:'idle',zoom:false};
 dlg.dataset.region=String(spec.biome);
 $('bestiaryInspectRegion').textContent=['The Overgrowth','Embervault','Hollow Crypt','Astral Rift'][spec.biome]+(spec.boss?'  ·  Guardian':'');
 d3Bestiary.floating=spec.boss&&(spec.biome===3||spec.catalog==='regent');
 d3BestiaryPlayback(d3Bestiary,false);
 $('bestiaryInspectTitle').textContent=entry.name;
 const c=$('bestiaryInspectCanvas');c.width=1;c.height=1;delete c.dataset.renderMode;c.tabIndex=0;
 $('bestiaryInspectStatus').textContent='Preparing model…';$('bestiaryInspectPose').replaceChildren();$('bestiaryInspectPhase').value='40';$('bestiaryInspectZoom').textContent='Detail view';$('bestiaryInspectZoom').setAttribute('aria-pressed','false');
 const controls=['bestiaryInspectPlay','bestiaryInspectLeft','bestiaryInspectRight','bestiaryInspectZoom','bestiaryInspectPose','bestiaryInspectPhase'];controls.forEach(k=>$(k).disabled=true);
 dlg.showModal();$('bestiaryInspectClose').focus();
 await d3SculptureRequest(spec.catalog);
 if(serial!==d3BestiarySerial||!dlg.open)return false;
 try{
  if(!d3SculptureReady(spec.catalog))throw Error('Model unavailable');
  const q=d3Bestiary;q.scene=new THREE.Scene();q.camera=new THREE.OrthographicCamera(-1,1,1,-1,.5,1200);
  if(!d.sculptureLighting)d3SculptureLighting(d);q.scene.environment=d.sculptureLighting.texture;q.scene.environmentIntensity=.82;
  const sky=new THREE.HemisphereLight(0xe3e8ec,0x4e5758,.97);
  const sun=new THREE.DirectionalLight([0xffdfa8,0xffdcac,0xffedce,0xffe3c9][spec.biome],3.1);
  const fill=new THREE.DirectionalLight(0xadc9dc,.68);
  const rim=new THREE.DirectionalLight([0x97dcff,0xff8f48,0x7afee9,0xc396ff][spec.biome],2.18);
  fill.position.set(120,90,100);rim.position.set(80,120,-150);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.bias=-.00012;sun.shadow.normalBias=.12;sun.shadow.autoUpdate=false;
  q.sun=sun;q.scene.add(sky,sun,sun.target,fill,rim);q.actor=d3BestiaryActor(spec);q.floating||=q.actor.userData.hover>0||q.actor.userData.species==='crypt_keeper';q.scene.add(q.actor);
  const poses=[...q.actor.userData.clips.keys()];q.pose=poses.includes('idle')?'idle':poses[0];
  for(const name of poses){const opt=document.createElement('option');opt.value=name;opt.textContent=(name[0].toUpperCase()+name.slice(1)).replace(/_/g,' ');$('bestiaryInspectPose').append(opt);}
  $('bestiaryInspectPose').value=q.pose;
  if(!d3BestiaryFrame())throw Error('Empty model');
  controls.forEach(k=>$(k).disabled=false);$('bestiaryInspectStatus').textContent='Drag to turn  ·  Scrub to pause';
  return true;
 }catch(_){$('bestiaryInspectStatus').textContent='Detailed model unavailable on this device.';return false;}
}
