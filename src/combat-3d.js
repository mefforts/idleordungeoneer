/* Original, low-poly 3D dungeon art. Simulation coordinates remain the authority.
   A tilted orthographic camera compensates for foreshortening on the ground,
   so the existing 2D mechanic footprints, enemy anchors and touch controls align. */
let delve3D=null,delve3DFailed=false;
const DELVE_3D_ELEVATION=Math.PI*.18,DELVE_3D_Z=1/Math.sin(DELVE_3D_ELEVATION);
const DELVE_3D_PALETTES=[
 {floor:'#465649',stone:'#738365',accent:'#b6d27e',dark:'#344738',trim:'#879574',light:0xf9dfb2,enemy:'#94ac5b',secondary:'#5d6440'},
 {floor:'#493b3d',stone:'#74554c',accent:'#ffc369',dark:'#382b2e',trim:'#94745b',light:0xffce9a,enemy:'#b96d47',secondary:'#603b32'},
 {floor:'#444356',stone:'#797786',accent:'#b7a3e3',dark:'#303040',trim:'#9f91b1',light:0xd9d3fd,enemy:'#aca2a3',secondary:'#575473'},
 {floor:'#34495b',stone:'#65768f',accent:'#79e5dc',dark:'#273543',trim:'#789aa2',light:0xc8f2ff,enemy:'#75adc9',secondary:'#425378'}
];
function initDelve3D(){
 if(delve3D||delve3DFailed||typeof THREE==='undefined')return delve3D;
 try{
  const renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power',preserveDrawingBuffer:false});
  renderer.domElement.id='delveWorld3D';renderer.domElement.setAttribute('aria-hidden','true');renderer.domElement.classList.add('hidden');canvas.before(renderer.domElement);renderer.setPixelRatio(1);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;renderer.toneMappingExposure=1;
  const scene=new THREE.Scene(),camera=new THREE.OrthographicCamera(-1,1,1,-1,.5,3000);
  const hemi=new THREE.HemisphereLight(0xd1e3ff,0x59445c,1.35),sun=new THREE.DirectionalLight(0xffe1bc,1.65),rim=new THREE.DirectionalLight(0x85c5d9,.70);
  sun.position.set(-360,600,-250);rim.position.set(180,150,500);scene.add(hemi,sun,rim);
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(1,1,64,64),new THREE.MeshStandardMaterial({color:0xffffff,roughness:1}));floor.rotation.x=-Math.PI/2;scene.add(floor);
  // Gentle depth/edge shading for the ground only. Actor and 2D combat cues are not darkened.
  const groundUniforms=d3GroveGroundUniforms(),groundViewport=groundUniforms.groundViewport;d3PaintGroveFloor(floor.material,groundUniforms);
  const actors=new THREE.Group(),props=new THREE.Group(),dressing=new THREE.Group();scene.add(actors,props,dressing);
  const shadowCanvas=document.createElement('canvas');shadowCanvas.width=shadowCanvas.height=64;const sc=shadowCanvas.getContext('2d');const gradient=sc.createRadialGradient(32,32,4,32,32,31);gradient.addColorStop(0,'rgba(0,0,0,.71)');gradient.addColorStop(.45,'rgba(0,0,0,.39)');gradient.addColorStop(1,'rgba(0,0,0,0)');sc.fillStyle=gradient;sc.fillRect(0,0,64,64);
  const shadowTex=new THREE.CanvasTexture(shadowCanvas),shadowMat=new THREE.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false});
  const geo=d3Geometries();
  delve3D={renderer,scene,camera,hemi,sun,rim,floor,groundViewport,groundUniforms,actors,props,dressing,shadowMat,geo,mats:new Map(),models:new Map(),actorMap:new Map(),propMap:new Map(),dressingMap:new Map(),textures:new Map(),zone:-1,view:'',player:null,size:'',gpuQuality:2,gpuFrameMs:16.7,gpuSlowSince:0,gpuFastSince:0,lastFrameTime:0,lastRenderAt:0,renderSerial:0,staticTag:''};
  renderer.domElement.addEventListener('webglcontextlost',()=>{delve3DFailed=true;renderer.domElement.remove();delve3D=null;});
  return delve3D;
 }catch(_){delve3DFailed=true;return null;}
}
function d3Material(color,emissive=false,double=false){
 const d=delve3D,key=color+':'+emissive+':'+double;
 if(!d.gradient){d.gradient=new THREE.DataTexture(new Uint8Array([68,137,215,255]),4,1,THREE.RedFormat);d.gradient.minFilter=d.gradient.magFilter=THREE.NearestFilter;d.gradient.needsUpdate=true;}
 if(!d.mats.has(key))d.mats.set(key,new THREE.MeshToonMaterial({color,side:double?THREE.DoubleSide:THREE.FrontSide,gradientMap:d.gradient,emissive:emissive?color:0x000000,emissiveIntensity:emissive?.6:0}));
 return d.mats.get(key);
}
function d3Part(parent,geo,color,x,y,z,sx,sy,sz,rot=0,glow=false){
 const m=new THREE.Mesh(delve3D.geo[geo],d3Material(color,glow,geo==='leaf'||geo==='blade'||geo==='cape'||geo==='capeBorder'));m.position.set(x,y,z);m.scale.set(sx,sy,sz);m.rotation.z=rot;parent.add(m);return m;
}
function d3Shadow(parent,w=46,h=34){
 const shadow=new THREE.Mesh(delve3D.geo.plane,delve3D.shadowMat);shadow.rotation.x=-Math.PI/2;shadow.position.y=.17;shadow.scale.set(w,h,1);parent.add(shadow);
}
function d3Bone(parent,color,a,b,r){
 const delta=new THREE.Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]),mesh=d3Part(parent,'taper',color,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,r,delta.length(),r);
 mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),delta.normalize());return mesh;
}
function d3Body(parent){const g=new THREE.Group();parent.add(g);return g;}
function d3FadeScenery(model,fade){
 const nativeTree=model.userData.nativeTree,mode=fade?(nativeTree&&!model.userData.occlusionTrunk?'canopy':'all'):'none';
 if(model.userData.occlusionMode===mode)return;model.userData.occlusionMode=mode;model.userData.occluding=fade;
 if(fade&&!model.userData.faded){
  const architecture=model.userData.sculptureLandmark&&!nativeTree;
  const list=[];model.traverse(o=>{
   if(!o.isMesh||o.material===delve3D.shadowMat||o.userData.nativeContact||o.material.blending===THREE.AdditiveBlending)return;
   let canopy=false;for(let q=o;q&&q!==model;q=q.parent)if((q.name||'').toLowerCase().includes('canopy'))canopy=true;
   const original=o.material,m=original.clone();/* Keep the authored light field and program key during native occlusion. */m.onBeforeCompile=original.onBeforeCompile;m.customProgramCacheKey=original.customProgramCacheKey;m.transparent=true;
   // Closed architecture can stack six or more shells over one actor.
   // Fade front faces only so their combined opacity stays readable.
   m.opacity=nativeTree?(canopy?.076:.105):architecture?.09:.32;m.depthWrite=false;
   if(architecture&&m.side===THREE.DoubleSide)m.side=THREE.FrontSide;
   list.push({o,original,fade:m,canopy});
  });model.userData.faded=list;
 }
 const layers=model.userData.faded||[],hasCanopy=layers.some(q=>q.canopy);
 for(const q of layers)q.o.material=mode==='all'||(mode==='canopy'&&(q.canopy||!hasCanopy))?q.fade:q.original;
}
function d3SetPosition(g,x,y){g.position.set(x,0,y*DELVE_3D_Z);}
// Once a sweep is painted, the warning fixes the bearing even on a
// reduced-motion device or while the regional model is still loading.
function d3SweepBearing(cast){
 if(cast?.type!=='cleave'||!Number.isFinite(cast.angle))return null;
 return Math.atan2(Math.cos(cast.angle),Math.sin(cast.angle)*DELVE_3D_Z);
}
function d3ActorPosition(g,e,isPlayer=false){
 const foot=isPlayer?e.y+13:e.y+(e.rad||12)*.65;d3SetPosition(g,e.x,foot);
 if(g.userData.sculpture){d3SculpturePosition(g,e,isPlayer);return;}
 const u=g.userData,body=u.body,still=reducedMotion(),t=game.frame,walking=isPlayer?Math.hypot(e.vx,e.vy)>.1:!e.cast&&!e.stagger;
 if(isPlayer){
  d3EquipHero(g,data.weaponType,typeof weaponArtTier==='function'?weaponArtTier():1);const moving=Math.hypot(e.vx,e.vy)>.08,attack=clamp(e.attackPose/.38,0,1);
  const aim=e.aimTarget?e.aimAngle: moving?Math.atan2(e.vy,e.vx):e.facing<0?Math.PI:0;
  body.rotation.y=Math.atan2(Math.cos(aim),Math.sin(aim));
  body.position.y=still?0:Math.abs(Math.sin(t*10))*(moving?2:0);
  u.legs.forEach((l,i)=>l.rotation.x=still?0:Math.sin(t*11+i*Math.PI)*(moving?.49:.02));
  const swing=still?0:Math.sin(attack*Math.PI),ranged=data.weaponType==='bow',staff=data.weaponType==='staff',heavy=['greatsword','polearm'].includes(data.weaponType);
  u.arms.forEach((a,i)=>{const right=i===1;a.rotation.x=(still?0:Math.sin(t*11+i*Math.PI)*.26*(moving?1:0))+(right?(ranged?-1.2:staff?-.24:0)-swing*(staff?.68:1.22):ranged?-1.03:heavy?-swing*.75:data.weaponType==='shield'?-.7:0);a.rotation.z=right?(ranged?.85:.27+swing*(staff?.32:.9)):(ranged?-.55:heavy?.18+swing*.3:-.16);});
  body.rotation.x=still?0:(moving?.04:0)+(e.dashTime>0?.10:0);u.head.rotation.x=still?0:Math.sin(t*2.2)*.018;
  u.cloak.rotation.x=-.26-(moving?.18:0)+(still?0:Math.sin(t*(moving?10:3))*(moving?.06:.025));u.cloak.rotation.z=still?0:Math.sin(t*5)*.04;
  if(!still&&e.hitPose>0)body.rotation.x-=.12*Math.min(1,e.hitPose/.26);
  g.visible=true;
 }else{
  const p=game.player,angle=Math.atan2(p.y-e.y,p.x-e.x);body.rotation.y=d3SweepBearing(e.cast)??Math.atan2(Math.cos(angle),Math.sin(angle));
  const phase=e.wobble||0,cast=e.cast,windup=cast?Math.max(0,Math.min(1,1-(cast.windup||0)/Math.max(.01,cast.total||1))):0,tense=still?0:Math.sin(windup*Math.PI),float=u.motion==='float'||u.motion==='orbit';
  body.position.y=still?0:float?2.5+Math.sin(t*3+phase)*3.3:Math.abs(Math.sin(t*(u.large?5:8)+phase))*(walking?(u.large?2:2.4):.5);
  body.rotation.z=still?0:Math.sin(t*5+phase)*.025;body.rotation.x=still?0:(e.charge?.remaining>0?.09:0)-tense*.06;
  for(let i=0;i<u.limbs.length;i++){const l=u.limbs[i],s=i%2?1:-1;if(!l.userData.rest)l.userData.rest=l.rotation.clone();const r=l.userData.rest;l.rotation.copy(r);if(still)continue;if(u.motion==='wing')l.rotation.y+=s*Math.sin(t*15+phase)*.45;else if(u.motion==='orbit'&&i<6){l.rotation.y+=Math.sin(t*1.8+i)*.24;l.rotation.z+=Math.sin(t*2.3+i)*.14;}else if(float)l.rotation.x+=Math.sin(t*3+i*.7)*.08+tense*.09;else l.rotation.x+=Math.sin(t*(u.large?5:9)+i*Math.PI+phase)*.24*(walking?1:0)-tense*.18;}
  if(e.hitPose>0)body.rotation.z=.15;
  const scale=u.large?(e.boss?1.18+(e.bossIndex||0)*.20:.85):Math.max(.9,(e.rad||13)/13)*1.08;
  g.scale.setScalar(scale);
 }
}
// Rendering alone adapts to sustained device load. Simulation time, input,
// hazard positions and the 2D combat cue canvas never change with this budget.
const D3_RENDER_BUDGETS=[
 {pixels:320000,dpr:1,shadows:2,propShadows:2,shadowEvery:3},
 {pixels:530000,dpr:1.25,shadows:4,propShadows:4,shadowEvery:2},
 {pixels:850000,dpr:1.6,shadows:7,propShadows:7,shadowEvery:1}
];
function d3UpdateBudget(d,now,paused){
 const dt=now-d.lastFrameTime;d.lastFrameTime=now;
 if(paused||!(dt>0)||dt>2500||document.hidden){
  d.gpuSlowSince=d.gpuFastSince=d.slowSamples=0;
  return;
 }
 d.gpuFrameMs=d.gpuFrameMs*.90+Math.min(250,dt)*.10;
 if(d.gpuFrameMs>38){
  d.gpuFastSince=0;d.gpuSlowSince||=now;
  // A single long compile or tab switch must not decide the next six
  // seconds of resolution. Count actual missed frame deadlines as well.
  if(dt>35)d.slowSamples=(d.slowSamples||0)+1;
  if(now-d.gpuSlowSince>850&&d.slowSamples>=6){
   if(d.gpuQuality>0)d.gpuQuality--;
   else d.reserveScale=true;
   d.gpuSlowSince=now;d.slowSamples=0;
  }
 }else{
  d.gpuSlowSince=d.slowSamples=0;
  if(d.gpuFrameMs<(d.reserveScale?26:22)){
   d.gpuFastSince||=now;
   if(now-d.gpuFastSince>(d.reserveScale?1700:6000)){
    if(d.reserveScale)d.reserveScale=false;
    else if(d.gpuQuality<2)d.gpuQuality++;
    d.gpuFastSince=now;
   }
  }else d.gpuFastSince=0;
 }
}
function d3RenderSize(clientW,clientH,dpr,quality,reserve=false){
 const b=D3_RENDER_BUDGETS[quality]||D3_RENDER_BUDGETS[2];
 const limit=reserve&&quality===0?.82:b.dpr;
 const p=Math.min(limit,dpr||1,Math.sqrt(b.pixels/Math.max(1,clientW*clientH)),2048/Math.max(1,clientW,clientH));
 return [Math.max(1,Math.floor(clientW*p)),Math.max(1,Math.floor(clientH*p))];
}
function d3StaticRenderTag(d,kind,stage,w,h,ready,spec){
 const p=game.player,tier=typeof weaponArtTier==='function'?weaponArtTier():1;
 const enemies=game.enemies.map(e=>[e.id,e.x,e.y,e.rad,e.hp,e.visualType,e.biome,e.boss,e.bossElite,e.elite,e.champion,e.bossIndex,e.cast?.windup,e.cast?.total,e.charge?.remaining,e.stagger,e.hitPose,e.contact,e.wobble]);
 return JSON.stringify([kind,stage,w,h,canvas.clientWidth,canvas.clientHeight,window.devicePixelRatio||1,ready,spec.key,data.weaponType,tier,d3InlayRank(data.weaponType,tier),p.parry?.spent,game.status,game.scene,game.status==='running'?game.frame:0,reducedMotion(),d.gpuQuality,!!d.reserveScale,game.camX,game.camY,p.x,p.y,p.hp,p.vx,p.vy,p.facing,p.aimAngle,!!p.aimTarget,p.attackPose,p.hitPose,p.dashTime,p.invuln,enemies]);
}
// At most three small, depth-tested additive halos, positioned on genuine
// emissive surfaces. They are atmospheric light, never a ground cue.
function d3EmitterPosition(model,fallback){
 model.updateMatrixWorld(true);return model.localToWorld(model.userData.emitter?.clone()||fallback);
}
// Reuse the three existing native emitter lights. The same coordinates
// and actual authored colors illuminate ground, sculpted scenery and actors;
// no new scene nodes, shadows, transparent pools or draw submissions.
function d3UpdateFixtureBounce(d,kind,enabled){
 const u=d.groundUniforms;if(!u?.fixtureCount)return;
 u.fixtureCount.value=0;if(!enabled)return;
 const group=kind===1?d.foundryLamps:kind===2?d.cryptLamps:kind===3?d.riftLamps:d.groveLamps;
 if(!group?.visible)return;
 for(const light of group.children){
  if(!light.userData.authoredEmitter||light.intensity<=0||u.fixtureCount.value>=3)continue;
  const i=u.fixtureCount.value++,p=light.position,range=Math.max(72,light.distance||128);
  const value=(kind===0?2.08:kind===1?1.72:kind===2?1.35:1.45)*Math.min(1,light.intensity/3000);
  u.fixtureLamps.value[i].set(p.x,p.z,Math.max(4,p.y),range*1.10);
  u.fixtureTints.value[i].set(light.color.r*value,light.color.g*value,light.color.b*value);
 }
}
function d3FixtureHalos(d,lamps,kind){
 if(!lamps?.visible){if(d.fixtureHalos)d.fixtureHalos.visible=false;return;}
 if(!d.fixtureHalos){
  const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,31);
  r.addColorStop(0,'rgba(255,255,255,.78)');r.addColorStop(.14,'rgba(255,255,255,.45)');r.addColorStop(.47,'rgba(255,255,255,.13)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,64,64);
  const map=new THREE.CanvasTexture(c),group=new THREE.Group();
  for(let i=0;i<3;i++){const sprite=new THREE.Sprite(new THREE.SpriteMaterial({map,color:0xffffff,transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending,opacity:.40}));group.add(sprite);}
  d.fixtureHalos=group;d.scene.add(group);
 }
 const group=d.fixtureHalos;group.visible=true;
 for(let i=0;i<3;i++){
  const light=lamps.children[i],halo=group.children[i];halo.visible=light.intensity>0&&!!light.userData.authoredEmitter&&d.gpuQuality>0;
  if(!halo.visible)continue;
  halo.position.copy(light.position);halo.position.y+=5;halo.position.z+=7;halo.material.color.copy(light.color);
  halo.material.opacity=kind===0?.67:kind===1?.42:.36;const size=kind===0?51:kind===1?39:31;halo.scale.set(size,size,1);
 }
}
// The opening shrine's lamp hangs between the two bent stone ribs.
// Its emitted light comes from the glass surface extracted from the GLB.
// Occluding and non-emissive ruins cannot cast a phantom pool of light.
function d3GroveFixtureLights(d,enabled){
 if(!enabled){if(d.groveLamps)d.groveLamps.visible=false;return;}
 const sources=[...d.propMap.values()].filter(m=>m.userData.sculptureLandmark==='weathered_shrine'&&m.userData.emitter&&!m.userData.occluding);
 if(!d.groveLamps){
  if(!sources.length)return;
  const group=new THREE.Group();
  for(let i=0;i<3;i++)group.add(new THREE.PointLight(0xffb55d,0,205,2));
  d.groveLamps=group;d.scene.add(group);
 }
 const group=d.groveLamps;group.visible=true;
 sources.sort((a,b)=>a.position.distanceToSquared(d.player.position)-b.position.distanceToSquared(d.player.position));
 const count=[1,2,3][d.gpuQuality??2];
 for(let i=0;i<group.children.length;i++){
  const light=group.children[i],m=i<count?sources[i]:null;
  light.intensity=0;light.userData.authoredEmitter=!!m;
  if(!m)continue;
  light.position.copy(d3EmitterPosition(m));
  light.intensity=3700;
 }
}
function d3CryptFixtureLights(d,enabled){
 if(!enabled){if(d.cryptLamps)d.cryptLamps.visible=false;return;}
 if(!d.cryptLamps){
  const group=new THREE.Group();
  for(let i=0;i<3;i++){const light=new THREE.PointLight(0x94e9ff,0,190,2);light.castShadow=false;group.add(light);}
  d.cryptLamps=group;d.scene.add(group);
 }
 const group=d.cryptLamps;group.visible=true;
 const sources=[...d.propMap.values()].filter(o=>['brazier','votive_candles'].includes(o.userData.sculptureLandmark)&&!o.userData.occluding);
 sources.sort((a,b)=>Math.hypot(a.position.x-game.player.x,a.position.z-game.player.y*DELVE_3D_Z)-Math.hypot(b.position.x-game.player.x,b.position.z-game.player.y*DELVE_3D_Z));
 const count=[1,2,3][d.gpuQuality??2];
 for(let i=0;i<group.children.length;i++){
  const light=group.children[i],m=i<count?sources[i]:null;
  if(m){light.position.copy(d3EmitterPosition(m,new THREE.Vector3(0,(m.userData.visualHeight||m.userData.height||55)*.85,0)));light.userData.authoredEmitter=!!m.userData.emitter;const candles=m.userData.sculptureLandmark==='votive_candles';light.color.set(candles?0xffb779:0x94e9ff);light.intensity=candles?2150:4350;light.distance=candles?141:202;}
  else light.intensity=0;
 }
}
function d3FoundryFixtureLights(d,enabled){
 if(!enabled){if(d.foundryLamps)d.foundryLamps.visible=false;return;}
 if(!d.foundryLamps){
  const group=new THREE.Group();for(let i=0;i<3;i++){const light=new THREE.PointLight(0xff973f,0,155,2);light.castShadow=false;group.add(light);}d.foundryLamps=group;d.scene.add(group);
 }
 const group=d.foundryLamps;group.visible=true;
 const sources=[...d.propMap.values()].filter(o=>['iron_furnace','smelting_furnace','chimney','ember_monolith'].includes(o.userData.sculptureLandmark)&&!o.userData.occluding);
 sources.sort((a,b)=>a.position.distanceToSquared(d.player.position)-b.position.distanceToSquared(d.player.position));
 const count=[1,2,3][d.gpuQuality??2];
 for(let i=0;i<group.children.length;i++){
  const light=group.children[i],m=i<count?sources[i]:null;
  if(m){const name=m.userData.sculptureLandmark,height=m.userData.visualHeight||m.userData.height||80,depth=m.userData.depth||45;const local=new THREE.Vector3(0,height*(name==='ember_monolith'?.52:.29),depth*.28);light.position.copy(d3EmitterPosition(m,local));light.userData.authoredEmitter=!!m.userData.emitter;light.intensity=name==='iron_furnace'?5350:name==='smelting_furnace'?4100:2450;light.distance=name==='iron_furnace'?194:149;}
  else light.intensity=0;
 }
}
function d3RiftFixtureLights(d,enabled){
 if(!enabled){if(d.riftLamps)d.riftLamps.visible=false;return;}
 if(!d.riftLamps){
  const group=new THREE.Group();for(let i=0;i<3;i++){const light=new THREE.PointLight(0x9ac5e5,0,153,2);light.castShadow=false;group.add(light);}d.riftLamps=group;d.scene.add(group);
 }
 const group=d.riftLamps;group.visible=true;
 // Account for the camera's stretched Z axis when selecting the nearest visible lamps.
 const sources=[...d.propMap.values()].filter(o=>['crystal_pinnacle','armillary','star_dais','moon_marker'].includes(o.userData.sculptureLandmark)&&!o.userData.occluding&&o.position.distanceToSquared(d.player.position)<380*380);
 sources.sort((a,b)=>a.position.distanceToSquared(d.player.position)-b.position.distanceToSquared(d.player.position));
 const count=[1,2,3][d.gpuQuality??2];
 for(let i=0;i<group.children.length;i++){
  const light=group.children[i],m=i<count?sources[i]:null;
  if(m){const height=m.userData.visualHeight||m.userData.height||65;light.position.copy(d3EmitterPosition(m,new THREE.Vector3(0,height*.46,0)));light.userData.authoredEmitter=!!m.userData.emitter;light.color.set(m.userData.sculptureLandmark==='moon_marker'?0xbaa3e4:0x9fcde7);light.intensity=m.userData.sculptureLandmark==='armillary'?3300:2550;}
  else light.intensity=0;
 }
}
// A single full-screen triangle traces a fine line behind silhouettes and
// between overlapping forms. Derive it from the already rendered scene depth.
// It never sees type, ground telegraphs, damage numbers or touch controls.
function d3InkTarget(d,w,h){
 const target=new THREE.WebGLRenderTarget(w,h,{
  type:THREE.UnsignedByteType,colorSpace:THREE.SRGBColorSpace,
  magFilter:THREE.NearestFilter,minFilter:THREE.NearestFilter,
  depthTexture:new THREE.DepthTexture(w,h,THREE.UnsignedIntType),
  stencilBuffer:false,samples:4
 });
 const scene=new THREE.Scene(),camera=new THREE.Camera();
 const geo=new THREE.BufferGeometry();
 geo.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));
 const mat=new THREE.ShaderMaterial({
  depthTest:false,depthWrite:false,toneMapped:false,
  uniforms:{paint:{value:target.texture},depths:{value:target.depthTexture},
   texel:{value:new THREE.Vector2(1/w,1/h)},viewScale:{value:new THREE.Vector2()},
   inkHeight:{value:new THREE.Vector3()}},
  vertexShader:`
varying vec2 screen;
void main(){
 screen=position.xy*.5+.5;
 gl_Position=vec4(position.xy,0.,1.);
}`,
  fragmentShader:`
varying vec2 screen;
uniform sampler2D paint,depths;
uniform vec2 texel,viewScale;
uniform vec3 inkHeight;
void main(){
 vec3 color=texture2D(paint,screen).rgb;
 float middle=texture2D(depths,screen).x;
 vec4 adjacent=vec4(texture2D(depths,screen-vec2(texel.x,0.)).x,
                    texture2D(depths,screen+vec2(texel.x,0.)).x,
                    texture2D(depths,screen-vec2(0.,texel.y)).x,
                    texture2D(depths,screen+vec2(0.,texel.y)).x);
 // Ortho distances are linear. A continuous ground slope has essentially
 // zero second difference, even when the player zooms out to see a boss.
 vec4 gaps=(middle-adjacent)*viewScale.x;
 float jump=max(max(gaps.x,gaps.y),max(gaps.z,gaps.w));
 float bend=max(abs(gaps.x+gaps.y),abs(gaps.z+gaps.w));
 float width=max(.78,viewScale.y);
 float line=smoothstep(2.5*width,8.*width,jump)*smoothstep(2.*width,5.*width,bend);
 // A 5-unit tuft can cross 9 units of view depth against the path.
 // Recover the height of the foreground edge from the same four taps.
 // Low foliage gets a wash of ink, raised figures keep the fine line.
 vec4 edgeY=vec4(inkHeight.x+(screen.y-.5)*inkHeight.y)+adjacent*inkHeight.z;
 edgeY.zw+=vec2(-1.,1.)*(texel.y*inkHeight.y);
 float elevation=max(max(edgeY.x,edgeY.y),max(edgeY.z,edgeY.w));
 line*=mix(.15,1.,smoothstep(2.,23.,elevation));
 // Keep outer silhouettes dark, but use a lighter enamel contour on
 // very thin internal details where opposing depth jumps compete.
 float split=min(min(gaps.x,gaps.y),min(gaps.z,gaps.w));
 float internal=smoothstep(1.5*width,7.*width,-split);
 // A single sparkling texel at the edge of a fine lock or a bright
 // pauldron is unstable in motion. Retain lines and larger color shapes
 // by comparing along both axes, using the closer pair of neighbors.
 vec3 west=texture2D(paint,screen-vec2(texel.x,0.)).rgb;
 vec3 east=texture2D(paint,screen+vec2(texel.x,0.)).rgb;
 vec3 south=texture2D(paint,screen-vec2(0.,texel.y)).rgb;
 vec3 north=texture2D(paint,screen+vec2(0.,texel.y)).rgb;
 vec3 lum=vec3(.242,.660,.098);
 vec4 delta=vec4(dot(color-west,lum),dot(color-east,lum),dot(color-south,lum),dot(color-north,lum));
 float axis=smoothstep(-.06,.06,abs(delta.x)+abs(delta.y)-abs(delta.z)-abs(delta.w));
 vec3 along=.5*mix(west+east,south+north,axis);
 float crest=min(min(delta.x,delta.y),min(delta.z,delta.w));
 float glint=smoothstep(.06,.36,crest);
 color=mix(color,along,.42*glint+.13*smoothstep(.07,.26,abs(dot(color-along,lum))));
 // Depth resolves to one MSAA sample on some mobile drivers. Soften
 // interior creases where that sample can alternate between two planes.
 color=mix(color,vec3(.0025,.0047,.011),line*(.72-.49*internal));
 gl_FragColor=vec4(color,1.);
 #include <colorspace_fragment>
}`
 });
 const mesh=new THREE.Mesh(geo,mat);mesh.frustumCulled=false;scene.add(mesh);
 return {scene,camera,target,geo,mat,verified:false};
}
function d3ReleaseInk(d){
 if(!d.ink)return;
 d.ink.target.dispose();d.ink.geo.dispose();d.ink.mat.dispose();d.ink=null;
}
function d3RenderPaint(d,active){
 d3UpdateWalkingHedge(d);
 d3UpdateCoolingPlate(d);
 const r=d.renderer,cam=d.camera;
 // Stay inside the top quality resolution budget. Devices under load drop
 // back to the painted material with no offscreen scene allocation.
 if(!active||d.gpuQuality!==2||d.inkFailed||!r.capabilities.isWebGL2||r.capabilities.maxSamples<4){
  d3ReleaseInk(d);
  // In three r160, shadow submission runs *after* render.frame increments.
  // On a single-pass draw that frame id gets reused for the next main pass.
  // Keep the shadow cache key separate so skipping the next shadow update
  // cannot reuse the preceding frame's skeleton or instance matrices. The ink pass
  // already advances the key on high quality. No extra GPU work is issued.
  const shadowFrame=THREE.REVISION==='160'&&r.shadowMap.enabled&&(r.shadowMap.autoUpdate||r.shadowMap.needsUpdate);
  r.render(d.scene,cam);
  if(shadowFrame)r.info.render.frame++;
  return;
 }
 const w=r.domElement.width,h=r.domElement.height;
 const previous=r.getRenderTarget(),autoReset=r.info.autoReset;
 try{
  if(d.ink&&(d.ink.target.width!==w||d.ink.target.height!==h))d3ReleaseInk(d);
  const ink=d.ink??=d3InkTarget(d,w,h);
  ink.mat.uniforms.viewScale.value.set(cam.far-cam.near,(cam.top-cam.bottom)/h);
  // The centered orthographic camera changes its span as the view zooms.
  const rise=Math.sin(DELVE_3D_ELEVATION),span=(cam.top-cam.bottom)*Math.cos(DELVE_3D_ELEVATION);
  ink.mat.uniforms.inkHeight.value.set(cam.position.y-cam.near*rise,span,(cam.near-cam.far)*rise);
  r.setRenderTarget(ink.target);
  if(!ink.verified){
   const gl=r.getContext();
   if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw new Error('Unsupported scene depth');
   ink.verified=true;
  }
  r.render(d.scene,cam);r.setRenderTarget(previous);
  r.info.autoReset=false;r.render(ink.scene,ink.camera);
 }catch(_){
  r.setRenderTarget(previous);d.inkFailed=true;d3ReleaseInk(d);r.render(d.scene,cam);
 }finally{r.info.autoReset=autoReset;}
}
// The title is an opaque painting. Decode the relevant equipment, cast and
// ground once behind it, after the title is interactive. Do not assemble,
// shade and discard a partial arena for each asset that finishes loading.
let d3TitleRegion=-1;
function d3PrepareTitle(){
 if(document.hidden||document.documentElement.classList.contains('game-loading')||
    data.combatView3D===false||!d3SculptureEnabled()||delve3DFailed||typeof THREE==='undefined')return;
 const kind=biomeIndex();
 if(d3TitleRegion===kind||!initDelve3D())return;
 d3TitleRegion=kind;
 d3RequestStage(kind,false);
}
function d3RequestStage(kind,field){
 d3SculptureRequest('heroCombat');
 if(D3_SCULPTURE_ASSETS.heroCombat.state==='failed')d3SculptureRequest('hero');
 if(kind===0){d3SculptureRequest('grove');d3SculptureRequest('understory');d3SculptureRequest('forest');}
 if(kind===1){d3SculptureRequest('foundry');d3SculptureRequest('emberCreatures');}
 if(kind===2){d3SculptureRequest('landmarks');d3SculptureRequest('cryptCreatures');}
 if(kind===3){d3SculptureRequest('rift');d3SculptureRequest('riftCreatures');}
 d3SculptureRequestFloor(kind);
 if(!field)return;
 // The first and third guardian waves follow ordinary packs. A real kill
 // starts the next download, never a title visit or an unrelated region.
 const underway=game.status==='running'&&game.phaseKills>0;
 const catalog=D3_WARDENS[kind]?.catalog;
 if(catalog&&D3_SCULPTURE_ASSETS[catalog].state==='idle'&&
    (underway||game.enemies.some(e=>d3SculptureGuardianEligible(e,kind))))d3SculptureRequest(catalog);
 if(kind===2&&D3_SCULPTURE_ASSETS.regent.state==='idle'&&
    ((game.phase===4&&underway)||game.enemies.some(e=>d3SculptureRegent(e,kind))))d3SculptureRequest('regent');
}
function renderDelve3D(w,h){
 if(data.combatView3D===false||delve3DFailed){hideDelve3D();return false;}
 const d=initDelve3D();if(!d)return false;
 try{
  const kind=biomeIndex(),stage=zoneVisualBand(),pal=D3_ENV_PALETTES[kind][stage-1],camera=d.camera,scene=d.scene;
  const detail=d3SculptureEnabled();if(detail)d3RequestStage(kind,true);
  const heroGeometry=detail?(d3SculptureReady('heroCombat')?'combat':d3SculptureReady('hero')?'inspection':''):'',sculptHero=!!heroGeometry,sculptLandmarks=detail&&d3SculptureReady('landmarks'),sculptFoundry=detail&&d3SculptureReady('foundry'),sculptRift=detail&&d3SculptureReady('rift'),sculptRegent=detail&&d3SculptureReady('regent'),sculptForest=detail&&d3SculptureReady('forest'),sculptCrypt=detail&&d3SculptureReady('cryptCreatures'),sculptEmber=detail&&d3SculptureReady('emberCreatures'),sculptRiftCreatures=detail&&d3SculptureReady('riftCreatures'),sculptGrove=detail&&d3SculptureReady('grove'),sculptGuardians=detail&&!!D3_WARDENS[kind]&&d3SculptureReady(D3_WARDENS[kind].catalog),sculptUnderstory=detail&&d3SculptureReady('understory');
  if((sculptHero||sculptLandmarks||sculptFoundry||sculptRift||sculptRegent||sculptForest||sculptCrypt||sculptEmber||sculptRiftCreatures||sculptGrove||sculptGuardians)&&!d.sculptureLighting)d3SculptureLighting(d);
  scene.environment=detail&&d.sculptureLighting?d.sculptureLighting.texture:null;
  const now=performance.now(),paused=game.menuPaused||game.manualPaused||game.customizing||game.status!=='running'||game.scene!=='combat'||!$('overlay').classList.contains('hidden');
  d3UpdateBudget(d,now,paused);
  const heroSpec=d3HeroSpec(data),floorArt=detail?d3SculptureFloor(stage,kind):null;
  const staticTag=paused?d3StaticRenderTag(d,kind,stage,w,h,[heroGeometry,sculptLandmarks,sculptFoundry,sculptRift,sculptRegent,sculptForest,sculptCrypt,sculptEmber,sculptRiftCreatures,sculptGrove,sculptGuardians,sculptUnderstory,!!floorArt],heroSpec):'';
  // The intro, equipment drawers and paused game keep their already-rendered
  // backdrop. Asset readiness, camera, viewport, gear and pose changes invalidate
  // it immediately. No GPU work is needed until the paused scene changes.
  if(paused&&d.staticTag===staticTag&&!d.renderer.domElement.classList.contains('hidden'))return true;
  d.staticTag=staticTag;
  const [width,height]=d3RenderSize(canvas.clientWidth,canvas.clientHeight,window.devicePixelRatio,d.gpuQuality,d.reserveScale),size=width+'x'+height;
  if(d.size!==size){d.renderer.setSize(width,height,false);d.groundViewport.value.set(width,height);d.size=size;}
  camera.left=-w/2;camera.right=w/2;camera.top=h/2;camera.bottom=-h/2;camera.updateProjectionMatrix();
  const z=game.camY*DELVE_3D_Z,elevation=DELVE_3D_ELEVATION,D=900;camera.position.set(game.camX,Math.sin(elevation)*D,z+Math.cos(elevation)*D);camera.lookAt(game.camX,0,z);
  if(d.zone!==kind||d.view!==kind+':'+stage){
   d.zone=kind;d.view=kind+':'+stage;scene.background=new THREE.Color(pal.floor);d.hemi.color.set(pal.sky);d.hemi.groundColor.set(pal.shade);d.hemi.intensity=[.86,.91,.79,.87][kind];d.sun.color.set(pal.light);d.sun.intensity=[2.16,2.09,2.22,2.04][kind];d.rim.color.set(pal.rim);d.rim.intensity=.64;d.groundTag='';
   for(const m of [...d.dressing.children])if(m.isInstancedMesh)m.dispose();d.dressing.clear();d.dressingMap.clear();d3SetupAtmosphere(d,kind,stage);
   for(const m of d.propMap.values())for(const q of m.userData.faded||[])q.fade.dispose();d.props.clear();d.propMap.clear();
  }
  d3UpdateGroundSites(d,kind,stage,w,h,!!floorArt);
  const groundTag=kind+':'+stage+':'+!!floorArt;
  if(d.groundTag!==groundTag){
   d.groundTag=groundTag;d.floor.material.map=floorArt||d3GroundTexture(kind,stage);
   d.floor.material.color.set(floorArt?(kind===0?[0xe8e6db,0xdbe3d8,0xd3dedb][stage-1]:kind===1?[0xfff6ec,0xf6f1e9,0xffede0][stage-1]:kind===3?[0xdce5fa,0xe2e0f7,0xd9e0fa][stage-1]:[0xe0e1e8,0xd9dce4,0xe3e0e4][stage-1]):0xffffff);
   d.floor.material.normalMap=floorArt?d3SculptureFloorNormal(stage,kind):null;d.floor.material.normalScale.setScalar([.61,.78,.84,.77][kind]);
   const u=d.groundUniforms;u.groveStage.value=kind===0&&floorArt?stage:0;u.cryptStage.value=kind===2&&floorArt?stage:0;u.foundryStage.value=kind===1&&floorArt?stage:0;u.riftStage.value=kind===3&&floorArt?stage:0;
   for(const [label,texture] of [['Stone','grove-stone'],['Moss','grove-moss'],['Leaf','grove-autumn']]){
    const key=kind===0?texture:kind===1?({Stone:'foundry-brick',Moss:'foundry-slag',Leaf:'foundry-iron'})[label]:kind===2?({Stone:stage===3?'crypt-stone':'crypt-court',Moss:'crypt-debris',Leaf:'crypt-trim'})[label]:kind===3?({Stone:'rift-observatory',Moss:'rift-shards',Leaf:'rift-inlay'})[label]:null;
    u['grove'+label].value=key&&floorArt?D3_SCULPTURE_FLOORS.textures[key]:d.floor.material.map;
    u['grove'+label+'Normal'].value=key&&floorArt?D3_SCULPTURE_FLOORS.textures[key+'-normal']:d.floor.material.normalMap;
   }
   d.floor.material.roughness=floorArt?(kind===2?.77:kind===1?.82:kind===3?.80:.94):1;d.floor.material.needsUpdate=true;
  }
  // World-locked pattern; compensating z-axis keeps pavers and arrows aligned.
  const span=Math.max(w,h*DELVE_3D_Z)+600,tex=d.floor.material.map;
  d.floor.scale.set(span,span,1);d.floor.position.set(game.camX,-.5,z);
  const period=kind===0&&floorArt?170:kind===2&&floorArt?174:kind===1&&floorArt?178:kind===3&&floorArt?181:D3_GROUND_PERIOD;tex.repeat.set(span/period,span/period);tex.offset.set((game.camX-span/2)/period,-(z+span/2)/period);
  if(d.floor.material.normalMap){d.floor.material.normalMap.repeat.copy(tex.repeat);d.floor.material.normalMap.offset.copy(tex.offset);}
  d3WorldDressing(d,kind,stage,w,h,kind===0&&sculptUnderstory&&!!floorArt,kind===2&&sculptLandmarks&&!!floorArt,kind===1&&sculptFoundry&&!!floorArt,kind===3&&sculptRift&&!!floorArt);d3UpdateAtmosphere(d,w,h);
  const visibleProps=worldScenery(kind,game.camX,game.camY,w,h).filter(o=>Math.abs(o.x-game.camX)<w/2+115&&Math.abs(o.y-game.camY)<h/2+160);
  const present=new Set();
  for(const o of visibleProps){const hd=(kind===0?sculptGrove:kind===1?sculptFoundry:kind===3?sculptRift:sculptLandmarks)&&!o.decal&&!!d3SculptureLandmarkName(kind,o.index),key=kind+':'+o.x+':'+o.y+':'+o.index+':'+!!o.decal+':'+hd;present.add(key);let model=d.propMap.get(key);if(!model){model=o.decal?d3CachedDecal(kind,o):hd?d3SculptureScenery(kind,o):d3CachedScenery(kind,o);d3SetPosition(model,o.x,o.y);d.propMap.set(key,model);d.props.add(model);}model.visible=true;d3SculptureSceneryLOD(model,o,d);d3FadeScenery(model,!o.decal&&d3SceneryOccludes(model,o,game.player,game.enemies));}
  for(const [key,m] of d.propMap)if(!present.has(key)){for(const q of m.userData.faded||[])q.fade.dispose();d.props.remove(m);d.propMap.delete(key);}
  const heroTag=heroSpec.key+":"+heroGeometry;if(!d.player||d.player.userData.renderTag!==heroTag){if(d.player){d3SculptureDispose(d.player);d.actors.remove(d.player);}d.player=sculptHero?d3SculptureHero(heroSpec,heroGeometry==='combat'):d3Hero(data);d.player.userData.renderTag=heroTag;
   // Sample the new face before its first live pose and before the arena
   // is painted. No simulation state, second actor or WebGL context.
   d3FieldCameo(d,d.player,sculptHero);
   d.actors.add(d.player);}d3ActorPosition(d.player,game.player,true);
  const live=new Set();
  for(const e of game.enemies){
   if(Math.abs(e.x-game.camX)>w/2+140||Math.abs(e.y-game.camY)>h/2+140)continue;
   live.add(e);const identity=[e.biome??kind,e.visualType||0,e.boss||e.bossElite||e.elite&&!e.champion?(e.bossIndex||0)+1:0,!!e.champion,!!e.boss].join(':'),hd=sculptRegent&&d3SculptureRegent(e,kind)?'regent':sculptGuardians&&d3SculptureGuardianEligible(e,kind)?'guardian':sculptForest&&d3SculptureForestEligible(e,kind)?'forest':sculptCrypt&&d3SculptureCryptEligible(e,kind)?'cryptCreature':sculptEmber&&d3SculptureEmberEligible(e,kind)?'emberCreature':sculptRiftCreatures&&d3SculptureRiftEligible(e,kind)?'riftCreature':'',tag=identity+':'+hd;let model=d.actorMap.get(e);
   if(!model||model.userData.renderTag!==tag){if(model){d3SculptureDispose(model);d.actors.remove(model);}model=hd==='regent'?d3SculptureActor('regent'):hd==='guardian'?d3SculptureGuardian(e,kind):hd==='forest'?d3SculptureForest(e):hd==='cryptCreature'?d3SculptureCryptCreature(e):hd==='emberCreature'?d3SculptureEmberCreature(e):hd==='riftCreature'?d3SculptureRiftCreature(e):d3CachedCreature(e.biome??kind,e.visualType||0,e.boss||e.bossElite||e.elite&&!e.champion?(e.bossIndex||0)+1:0,!!e.champion);model.userData.identity=identity;model.userData.renderTag=tag;d.actorMap.set(e,model);d.actors.add(model);}
   d3ActorPosition(model,e);
  }
  for(const [e,m] of d.actorMap)if(!live.has(e)){d3SculptureDispose(m);d.actors.remove(m);d.actorMap.delete(e);}
  const groveLighting=kind===0&&detail&&!!floorArt;
  const foundryLighting=kind===1&&detail&&!!floorArt,riftLighting=kind===3&&detail&&!!floorArt,cryptLighting=kind===2&&detail&&!!floorArt;
  const authoredLighting=groveLighting||foundryLighting||riftLighting||cryptLighting,lightingTag=kind+':'+stage+':'+authoredLighting;
  if(d.lightingTag!==lightingTag){
   d.lightingTag=lightingTag;
   if(authoredLighting){
    // Distinct cinematic color temperatures; the hero and bright combat cues
    // remain readable against directional, cool-toned environmental shadows.
    const light=[
      [0xbad9dd,0x465b52,0xffe1a6,0x90c5db,.89,2.54,1.13],
      [0xb8c6d9,0x3d3947,0xffd3a8,0x8baecb,.84,2.40,.82],
      [0xb9cae4,0x423f55,0xffe4d2,0x8cb9ec,.85,2.43,.94],
      [0xb5c8e8,0x363d62,0xe2efff,0xb6c9f0,.87,2.46,1.04]
    ][kind];
    d.hemi.color.set(light[0]);d.hemi.groundColor.set(light[1]);d.sun.color.set(light[2]);d.rim.color.set(light[3]);
    d.hemi.intensity=light[4];d.sun.intensity=light[5];d.rim.intensity=light[6];
   }else {d.hemi.color.set(pal.sky);d.hemi.groundColor.set(pal.shade);d.sun.color.set(pal.light);d.rim.color.set(pal.rim);d.hemi.intensity=1.28;d.sun.intensity=1.75;d.rim.intensity=.94;}
  }
  d3GroveFixtureLights(d,groveLighting&&sculptGrove);
  d3CryptFixtureLights(d,kind===2&&detail&&sculptLandmarks&&!!floorArt);d3FoundryFixtureLights(d,kind===1&&detail&&sculptFoundry&&!!floorArt);d3RiftFixtureLights(d,kind===3&&detail&&sculptRift&&!!floorArt);
  d3UpdateFixtureBounce(d,kind,detail&&!!floorArt);
  d3FixtureHalos(d,kind===2?d.cryptLamps:kind===1?d.foundryLamps:kind===3?d.riftLamps:d.groveLamps,kind);
  d3UpdateHazeVolumes(d,kind,stage,w,h,detail&&!!floorArt);
   d3SculptureShadowPass(d,w,h,sculptHero&&(groveLighting&&sculptGrove||kind===2&&detail&&!!floorArt&&sculptLandmarks||foundryLighting&&sculptFoundry||riftLighting&&sculptRift));
  d3UpdateBladeTrail(d,paused);
  d3UpdateNativeImpacts(d,paused);
  d.renderer.domElement.classList.remove('hidden');canvas.classList.add('delve-3d-overlay');d3RenderPaint(d,authoredLighting&&sculptHero);d.lastRenderAt=performance.now();d.renderSerial++;return true;
 }catch(_){if(d3SculptureEnabled()){d.sculptureFailed=true;return renderDelve3D(w,h);}delve3DFailed=true;hideDelve3D();return false;}
}
function hideDelve3D(){if(delve3D){if(delve3D.walkingHedge)delve3D.walkingHedge.visible=false;if(delve3D.coolingPlate)delve3D.coolingPlate.visible=false;d3ReleaseInk(delve3D);d3ClearBladeTrail(delve3D);d3ClearNativeImpacts(delve3D);delve3D.staticTag='';delve3D.lastFrameTime=0;delve3D.renderer.domElement.classList.add('hidden');}canvas.classList.remove('delve-3d-overlay');}
// Reserve the faces as well as the bars. Keep the same side while actors
// move together. Re-evaluate when a cue would cover a face or another cue.
function d3HealthLayout(actors,player,cache){
 const occupied=[],faces=[player],layout=new Map(),pending=[];
 for(const a of actors){
  faces.push(a);
  if(a.hp<a.maxHp||a.major)pending.push(a);
 }
 pending.sort((a,b)=>Number(b.major)-Number(a.major)||a.y-b.y);
 for(const a of pending){
  const width=a.major?38:25,half=width*.5,tag=a.title?11:0;
  const prior=cache.get(a.enemy);
  let best=Infinity,slot=0,x=a.x,y=a.y-10;
  // Prefer raising a crowded bar. Use short lateral stems for the rest.
  for(let i=0;i<15;i++){
   const side=i<3?0:i%2?1:-1,dx=i<3?0:side*(i>=9?29:16);
   const dy=i%3*(8+tag*.5),px=a.x+dx,py=a.y-a.r-6-dy;
   let cost=Math.abs(dx)*.89+dy+(prior!==undefined&&i!==prior?5:0);
   for(const q of occupied){
    if(Math.abs(px-q.x)<half+q.half+2&&py+5>q.y-q.tag&&py-tag<q.y+5)cost+=200;
   }
   for(const q of faces){
    if(a===q)continue;
    const ex=Math.max(0,Math.abs(px-q.x)-half),ey=Math.max(0,py-tag-q.y,q.y-py-3);
    if(ex*ex+ey*ey<q.r*q.r)cost+=q===player?350:72;
   }
   if(cost<best){slot=i;best=cost;x=px;y=py;}
   if(!cost)break;
  }
  const box={x,y,width,half,tag,slot,title:a.title,source:a,priority:a.major};
  cache.set(a.enemy,slot);layout.set(a.enemy,box);occupied.push(box);
 }
 return layout;
}
function d3PrepareHealth(){
 const d=delve3D,projection=Math.cos(DELVE_3D_ELEVATION);
 const actors=[];
 for(const enemy of game.enemies){
  if(enemy.hp<=0)continue;
  const model=d.actorMap.get(enemy);if(!model)continue;
  const h=(model.userData.height||50)*model.scale.y*projection;
  const major=!!(enemy.boss||enemy.elite);
  actors.push({enemy,x:enemy.x,y:enemy.y-h*.77,r:clamp(h*.29,10,major?23:17),
   hp:enemy.hp,maxHp:enemy.maxHp,major,title:enemy.elite&&!enemy.boss?(enemy.champion?'RARE':'ELITE'):''});
 }
 const height=d.player?(d.player.userData.height||78)*d.player.scale.y*projection:72;
 // The player can lunge an entire head-width from the ground anchor.
 // Reserve the center of the animated eyes in the same orthographic plane.
 const face=d.player?.userData.face,l=face?.get('faceeyeL')?.bone,r=face?.get('faceeyeR')?.bone;
 const point=d.headAnchor??=new THREE.Vector3();
 if(l&&r){
  point.setFromMatrixPosition(l.matrixWorld);
  point.lerp((d.otherEye??=new THREE.Vector3()).setFromMatrixPosition(r.matrixWorld),.5);
  d.facePosition={x:point.x,y:point.z/DELVE_3D_Z-point.y*projection,r:16};
 }else d.facePosition={x:game.player.x,y:game.player.y-.8*height,r:15};
 d.actorFaces=actors;
 d.healthLayout=d3HealthLayout(actors,d.facePosition,d.healthCache??=new WeakMap());
}
function paint3DCombatLabels(e){
 const box=delve3D.healthLayout.get(e);if(!box)return;
 const {x,y,width,half,source,priority,title}=box,pct=clamp(e.hp/e.maxHp,0,1),height=priority?4:3;
 ctx.save();
 if(box.slot!==0){
  ctx.beginPath();ctx.moveTo(x,y+height);ctx.lineTo(source.x,source.y-source.r-1);
  ctx.strokeStyle=priority?'#f5cd87a6':'#f0c6ada0';ctx.lineWidth=.85;ctx.stroke();
 }
 quad(x-half-1,y-1,width+2,height+2,'#091422e8');
 quad(x-half,y,width,height,'#452b33');quad(x-half,y,width*pct,height,priority?'#e9ac55':'#d3655a');
 quad(x-half,y,width*pct,.84,priority?'#ffedb8':'#ffab83');
 if(title)textAt(title,x,y-4,'bold 9px system-ui','#ffe2a0');
 ctx.restore();
}

// Preserve damage figures in lightweight and native 3D without writing
// positions back into the simulation or carrying a slain enemy reference.
const d3DamageOwners=new WeakMap();
function d3MarkDamage(receipt,enemy,critical,returned=false){
 const model=typeof delve3D!=='undefined'&&delve3D?.actorMap?.get(enemy);
 const h=(model?.userData?.height||Math.max(44,(enemy.rad||13)*3))*(model?.scale?.y||1)*Math.cos(DELVE_3D_ELEVATION);
 receipt.impact={critical,returned,head:Math.max(40,h*.8+clamp(h*.29,10,23)+(enemy.elite?35:23))};
 if(enemy.hp>0){
  let owner=d3DamageOwners.get(enemy);
  if(!owner){owner={};d3DamageOwners.set(enemy,owner);}
  receipt.impact.owner=owner;
 }
}
function d3CombatWindows(){
 // Only collect actual occupied rectangles. The gap in a two-column
 // shortcut group belongs to the player. Keep these in screen coordinates
 // so the camera and individual combat frames never trigger layout reads.
 if(typeof document==='undefined'||!canvas.getBoundingClientRect)return null;
 const side=data.hudLayout?.side,width=canvas.clientWidth,height=canvas.clientHeight;
 let cache=d3CombatWindows.cache;
 if(!cache){
  const elements=Array.from(document.querySelectorAll('#stageWrap .icon-rail>*,#bossHud,#stageWrap .hud-center,#stageWrap .meters,#stageWrap .hud-resources,#resourceHud,#noticeColumn>*,#parryButton,#dashButton,#autoBattleControls'));
  if(!elements.length)return null;
  cache=d3CombatWindows.cache={elements};
  if(typeof ResizeObserver!=='undefined'){
   cache.observer=new ResizeObserver(()=>{cache.rects=null;});
   for(const element of [canvas,...elements])cache.observer.observe(element);
  }
 }
 if(cache.rects&&cache.width===width&&cache.height===height&&cache.side===side)return cache.rects;
 const rects=[],frame=canvas.getBoundingClientRect();
 for(const element of cache.elements){
  const b=element.getBoundingClientRect();
  if(!b.width||!b.height||getComputedStyle(element).visibility==='hidden')continue;
  rects.push({x:b.left-frame.left+b.width*.5,y:b.top-frame.top+b.height*.5,half:b.width*.5+3,h:b.height*.5+3});
 }
 Object.assign(cache,{width,height,side,rects:cache.observer?rects:null});
 return rects;
}
function d3CombatFrame(reserved){
 const left=game.camX-game.viewWidth*.5,top=game.camY-game.viewHeight*.5;
 const scale=game.viewWidth/Math.max(1,canvas.clientWidth),windows=d3CombatWindows();
 if(windows){
  for(const r of windows)reserved.push({x:left+r.x*scale,y:top+r.y*scale,half:r.half*scale,h:r.h*scale,weight:360,hud:true});
 }else{
  const edge=data.hudLayout?.side==='left'?-1:1;
  reserved.push({x:game.camX+edge*(game.viewWidth*.5-27*scale),y:game.camY,
   half:30*scale,h:Math.min(game.viewHeight*.5,225*scale),weight:120});
 }
 return {reserved,unit:clamp(scale,.56,1.26),scale,left,right:left+game.viewWidth,top,bottom:top+game.viewHeight};
}
function d3DamagePlaces(cue){
 if(!cue&&!game.floaters.some(o=>o.impact))return null;
 const reserved=[],owners=new Map();
 const p=delve3D.facePosition,feet=game.player;
 // Reserve the moving head, chest and scarf, including a lunging pose.
 if(p)reserved.push({x:(p.x+feet.x)*.5,y:(p.y+feet.y)*.5,
  half:16+Math.abs(p.x-feet.x)*.5,h:14+Math.abs(feet.y-p.y)*.5,weight:150});
 for(const q of delve3D.healthLayout.values()){
  const owner=d3DamageOwners.get(q.source?.enemy);if(owner)owners.set(owner,q);
  reserved.push({x:q.x,y:q.y-q.tag*.5,half:q.half+3,h:5+q.tag*.5,weight:40});
 }
 for(const a of delve3D.actorFaces){
  reserved.push({x:a.x,y:a.y,half:a.r,h:a.r,weight:18,face:a});
 }
 const field=d3CombatFrame(reserved);field.owners=owners;return field;
}
// Place the shield outside the attacker's silhouette. The tip must point
// back at that enemy or missile even when the clearest side is oblique.
function d3ShieldPlace(field,cue,x,y,bearing,lift){
 const {scale:unit=field.unit,reserved,left,right,top,bottom}=field;
 const face=delve3D?.actorFaces?.find(a=>a.enemy===cue.source);
 const radius=face?Math.max(lift,face.r+21*unit):lift;
 let best=Infinity,spot=null;
 // Prefer the closest ring. If a strike comes through the header or
 // action belt, step the sign inward before giving up its direction.
 for(let i=0;i<60;i++){
  const row=Math.floor(i/12),turn=Math.ceil(i%12/2),angle=bearing+(i%2?-1:1)*turn*Math.PI/6;
  const reach=radius+row*24*unit,cs=Math.cos(angle),sn=Math.sin(angle);
  const px=x+reach*cs,py=y+reach*sn,tipX=px-19*unit*cs,tipY=py-19*unit*sn;
  let cost=turn*4+row*32;
  if(px<left+18*unit||px>right-18*unit||py<top+18*unit||py>bottom-18*unit)cost+=850;
  for(const b of reserved){
   if(Math.abs(b.x-px)<b.half+15*unit&&Math.abs(b.y-py)<b.h+15*unit)cost+=b.weight;
   else if(b.hud&&Math.abs(b.x-tipX)<b.half+3*unit&&Math.abs(b.y-tipY)<b.h+3*unit)cost+=130;
  }
  if(cost<best){best=cost;spot={x:px,y:py,angle};}
  if(!cost||(i%12===11&&best<(row+1)*32))break;
 }
 reserved.push({x:spot.x,y:spot.y,half:17*unit,h:17*unit,weight:240});
 return spot;
}
function d3DamageLane(field,x,y,half,h,incoming,still){
 const {reserved,unit,left,right,top,bottom}=field;
 const outside=x<game.player.x?-1:1;
 let best=Infinity,at=null;
 // Try the attacker's side first for outgoing hits, the free shoulder
 // for a lost heart. Reserve the short remaining rise as well.
 const rise=still?0:7*unit;
 for(let i=0;i<25;i++){
  const row=Math.floor(i/5),column=i%5,side=!column?0:column%2?outside:-outside;
  const offset=(incoming?24:11)+half+(column>2?22*unit:0);
  const px=x+side*offset,py=y-row*17*unit;
  let cost=row*2+(side?1:0)+(incoming&&!side?6:0)+(column>2?5:0);
  if(px-half<left+5*unit||px+half>right-5*unit||py-h-rise<top+30*unit||py+h>bottom-53*unit)cost+=85;
  for(const b of reserved){
   if(Math.abs(px-b.x)<half+b.half&&Math.abs(py-rise*.5-b.y)<h+b.h+rise*.5)cost+=b.weight;
  }
  if(cost<best){best=cost;at={x:px,y:py};}
  if(cost===0)break;
 }
 return at;
}
// The slot is chosen near the same bar that lost health. The actor itself
// stays in the current frame. Keep only numeric samples in the receipt.
function d3FollowDamage(field,hit,age,half,h,still){
 const box=field.owners?.get(hit.owner),old=hit.position,u=field.unit;
 if(!box||old?.released!==undefined){
  if(!old)return null;
  old.released??=age;
  old.alpha=Math.min(old.alpha,clamp(1-(age-old.released)/.18,0,1));
  return old;
 }
 const source=box.source,dt=old?Math.max(0,age-old.age):0;
 // Hold for .34 combat seconds, ease the motion out by .68. With reduced
 // motion this stays an ordinary attached readout, without an extra rise.
 const t=still?0:clamp((age-.34)/.34,0,1),follow=1-t*t*(3-2*t);
 const lift=still?0:Math.min(age/.45,1)*6*u;
 const home=box.y-box.tag-5-h-2*u-lift;
 // Keep a stable lane in a crossing pack. Both shoulders are available
 // when a centered number would cover a face, another bar or the HUD.
 const outside=old?.outside??(box.x<game.player.x?-1:1);
 let x=box.x,y=home,cost=Infinity,slot=0;
 // A large burst can leave dozens of receipts in flight. Reuse their
 // local lanes while the same bar arrangement and camera scale hold.
 const cached=old&&game.floaters.length>10&&old.barSlot===box.slot&&Math.abs(old.unit-u)<.06;
 if(cached){x=box.x+old.laneX;y=home+old.laneY;slot=old.slot;}
 for(let i=0;!cached&&i<12;i++){
  const row=Math.floor(i/3),side=i%3===0?0:i%3===1?outside:-outside;
  if(!side&&row===2)continue;
  const dx=side*(row===0?box.half*.76:box.half+half+4*u);
  const dy=row===1?(side?h+6*u+lift:-10*u):row===3?-14*u:0;
  const px=box.x+dx,py=home+dy;
  const dist=Math.hypot(dx,py-box.y);
  const base=dist*.48/u;
  let score=base+(old&&i!==old.slot?4+Math.hypot(px-old.x,py-old.y)*.29/u:0);
  if(px-half<field.left+5*u||px+half>field.right-5*u||py-h<field.top+30*u||py+h>field.bottom-53*u)score+=600;
  for(const b of field.reserved){
   if(Math.abs(px-b.x)<half+b.half&&Math.abs(py-b.y)<h+b.h)score+=b.weight;
   if(b.face&&b.face!==source){
    const margin=dist+4*u;
    if((px-b.x)**2+(py-b.y)**2<margin*margin)score+=12;
   }
  }
  if(score<cost){cost=score;x=px;y=py;slot=i;}
  if(!i&&score===base)break;
 }
 if(!cached&&cost>=120){
  const free=d3DamageLane(field,box.x,home,half,h,false,still);
  x=free.x;y=free.y;
 }
 let laneX=x-box.x,laneY=y-home;
 if(old){
  // Let the number coast as it fades. Smooth any change of lane
  // independently of the target's own motion.
  const dx=source.x-old.ox,dy=source.y-old.oy;
  const px=old.x+dx*follow,py=old.y+dy*follow;
  const adjust=Math.min(1-Math.exp(-dt*55*follow),dt*260*u/(Math.hypot(x-px,y-py)||1));
  const nx=px+(x-px)*adjust;
  const roof=Math.abs(nx-box.x)<box.half+3+half?box.y-box.tag-5-h-u:Infinity;
  const ny=Math.min(roof,py+(y-py)*adjust);
  if(nx-half>field.left&&nx+half<field.right&&ny-h>field.top&&ny+h<field.bottom&&
     !field.reserved.some(b=>b.weight>=120&&Math.abs(nx-b.x)<half+b.half&&Math.abs(ny-b.y)<h+b.h)){
   x=nx;y=ny;
  }else if(cached){
   const free=d3DamageLane(field,box.x,home,half,h,false,still);
   x=free.x;y=free.y;laneX=x-box.x;laneY=y-home;
  }
 }
 const fade=follow<.9?clamp((62-Math.hypot(x-box.x,y-home)/u)/24,0,1):1;
 const alpha=Math.min(old?.alpha??1,fade);
 return hit.position={x,y,age,slot,outside,barSlot:box.slot,unit:u,laneX,laneY,ox:source.x,oy:source.y,alpha};
}
function d3DrawDamage(field,o){
 const hit=o.impact,age=clamp(.8-o.life,0,.8),crit=hit.critical,still=reducedMotion(),loss=hit.incoming;
 const kick=still?0:Math.max(0,1-age/.15)**2;
 const size=(crit?19:hit.parry?14:loss?15:16)*field.unit*(1+kick*(crit?.27:.15));
 const text=loss?'−'+String(o.text).slice(1):String(o.text);
 ctx.save();ctx.font='800 '+size.toFixed(1)+'px system-ui';
 const half=ctx.measureText(text).width*.5+field.unit*2,h=size*.58;
 const live=hit.owner&&d3FollowDamage(field,hit,age,half,h,still);
 if(!hit.position){
  // Recover the original contact for a fallen target or a missing model.
  delete hit.owner;
  const ground=o.y+age*32+(hit.parry?90:loss?31:15);
  hit.position=d3DamageLane(field,o.x,ground-hit.head,half,h,loss,still);
  hit.unit=field.unit;
 }
 const x=hit.position.x,y=hit.position.y-(still||live?0:age*(loss||hit.parry?25:8)*hit.unit);
 ctx.globalAlpha=clamp(o.life/.29,0,1)*(live?.alpha??1);
 if(ctx.globalAlpha>.08)field.reserved.push({x,y,half,h,weight:70});
 const box=live&&live.released===undefined&&field.owners.get(hit.owner);
 if(box&&Math.abs(x-box.x)>box.half*.55){
  // Echo the short stems used by displaced health bars.
  const bx=box.x+clamp(x-box.x,1-box.half,box.half-1),by=box.y-box.tag-1;
  ctx.beginPath();ctx.moveTo(bx,by);
  ctx.lineTo(x+clamp(bx-x,-half,half),y+clamp(by-y,-h,h));
  ctx.strokeStyle=crit?'#f5cd87b0':'#f0c6ada0';ctx.lineWidth=field.unit;ctx.stroke();
 }
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';
 ctx.strokeStyle=loss?'#341221':crit?'#451f0c':'#0c1424';
 ctx.lineWidth=field.unit*(crit?4.5:3.6);
 ctx.strokeText(text,x,y);
 ctx.fillStyle=loss?'#ff9079':hit.parry||hit.returned?'#96fff1':crit?'#ffce55':'#fff4d7';
 ctx.fillText(text,x,y);
 ctx.restore();
}
