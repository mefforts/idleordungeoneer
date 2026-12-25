/* Original, low-poly 3D dungeon art. Simulation coordinates remain the authority.
   A tilted orthographic camera compensates for foreshortening on the ground,
   so the existing 2D mechanic footprints, enemy anchors and touch controls align. */
let delve3D=null,delve3DFailed=false;
const DELVE_3D_ELEVATION=Math.PI*.245,DELVE_3D_Z=1/Math.sin(DELVE_3D_ELEVATION);
const DELVE_3D_PALETTES=[
 {floor:'#465649',stone:'#738365',accent:'#b6d27e',dark:'#344738',trim:'#879574',light:0xf9dfb2,enemy:'#94ac5b',secondary:'#5d6440'},
 {floor:'#493b3d',stone:'#74554c',accent:'#ffc369',dark:'#382b2e',trim:'#94745b',light:0xffce9a,enemy:'#b96d47',secondary:'#603b32'},
 {floor:'#444356',stone:'#797786',accent:'#b7a3e3',dark:'#303040',trim:'#9f91b1',light:0xd9d3fd,enemy:'#aca2a3',secondary:'#575473'},
 {floor:'#34495b',stone:'#65768f',accent:'#79e5dc',dark:'#273543',trim:'#789aa2',light:0xc8f2ff,enemy:'#75adc9',secondary:'#425378'}
];
function initDelve3D(){
 if(delve3D||delve3DFailed||typeof THREE==='undefined')return delve3D;
 try{
  const renderer=new THREE.WebGLRenderer({alpha:false,antialias:true,powerPreference:'low-power',preserveDrawingBuffer:false});
  renderer.domElement.id='delveWorld3D';renderer.domElement.setAttribute('aria-hidden','true');renderer.domElement.classList.add('hidden');canvas.before(renderer.domElement);renderer.setPixelRatio(1);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;renderer.toneMappingExposure=1;
  const scene=new THREE.Scene(),camera=new THREE.OrthographicCamera(-1,1,1,-1,.5,3000);
  const hemi=new THREE.HemisphereLight(0xd1e3ff,0x59445c,1.35),sun=new THREE.DirectionalLight(0xffe1bc,1.65),rim=new THREE.DirectionalLight(0x85c5d9,.70);
  sun.position.set(-360,600,-250);rim.position.set(180,150,500);scene.add(hemi,sun,rim);
  const floor=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshStandardMaterial({color:0xffffff,roughness:1}));floor.rotation.x=-Math.PI/2;scene.add(floor);
  const actors=new THREE.Group(),props=new THREE.Group();scene.add(actors,props);
  const shadowCanvas=document.createElement('canvas');shadowCanvas.width=shadowCanvas.height=64;const sc=shadowCanvas.getContext('2d');const gradient=sc.createRadialGradient(32,32,4,32,32,31);gradient.addColorStop(0,'rgba(0,0,0,.58)');gradient.addColorStop(.45,'rgba(0,0,0,.32)');gradient.addColorStop(1,'rgba(0,0,0,0)');sc.fillStyle=gradient;sc.fillRect(0,0,64,64);
  const shadowTex=new THREE.CanvasTexture(shadowCanvas),shadowMat=new THREE.MeshBasicMaterial({map:shadowTex,transparent:true,depthWrite:false});
  const geo=d3Geometries();
  delve3D={renderer,scene,camera,hemi,sun,rim,floor,actors,props,shadowMat,geo,mats:new Map(),models:new Map(),actorMap:new Map(),propMap:new Map(),textures:new Map(),zone:-1,view:'',player:null,size:''};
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
 const m=new THREE.Mesh(delve3D.geo[geo],d3Material(color,glow,geo==='leaf'));m.position.set(x,y,z);m.scale.set(sx,sy,sz);m.rotation.z=rot;parent.add(m);return m;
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
 if(!!model.userData.occluding===fade)return;model.userData.occluding=fade;
 if(fade&&!model.userData.faded){const list=[];model.traverse(o=>{if(!o.isMesh||o.material===delve3D.shadowMat)return;const original=o.material,m=original.clone();m.transparent=true;m.opacity=.35;m.depthWrite=false;list.push({o,original,fade:m});});model.userData.faded=list;}
 for(const q of model.userData.faded||[])q.o.material=fade?q.fade:q.original;
}
function d3GroundTexture(kind,stage){
 const d=delve3D,key=kind+':'+stage;if(d.textures.has(key))return d.textures.get(key);
 const pal=DELVE_3D_PALETTES[kind],c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');
 const seed=(x,y)=>{const n=Math.sin(x*71.17+y*137.9+kind*8.1+stage*6.9)*43758.5453;return n-Math.floor(n);};
 g.fillStyle=pal.floor;g.fillRect(0,0,512,512);
 // Periodic noise makes mineral/moss patches continuous at texture seams.
 const color=hex=>[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)),low=color(pal.dark),mid=color(pal.floor),high=color(pal.stone);
 const noise=(x,y,period)=>{const a=Math.floor(x),b=Math.floor(y),u=x-a,v=y-b,smooth=t=>t*t*(3-2*t),f=(i,j)=>seed((i%period+period)%period,(j%period+period)%period);return (1-smooth(v))*(f(a,b)*(1-smooth(u))+f(a+1,b)*smooth(u))+smooth(v)*(f(a,b+1)*(1-smooth(u))+f(a+1,b+1)*smooth(u));};
 const image=g.createImageData(512,512);
 for(let y=0;y<512;y++)for(let x=0;x<512;x++){
  const n=noise(x/64,y/64,8)*.50+noise(x/16,y/16,32)*.22+noise(x/4,y/4,128)*.17+seed(x,y)*.11;
  const v=Math.max(0,Math.min(1,(n-.20)/.64)),a=v<.5?low:mid,b=v<.5?mid:high,t=v<.5?v*2:(v-.5)*2;
  const index=(y*512+x)*4;for(let k=0;k<3;k++)image.data[index+k]=a[k]+(b[k]-a[k])*t;image.data[index+3]=255;
 }
 g.putImageData(image,0,0);
 if(kind!==0||stage===3){
  // Broken masonry, not a high-contrast checkerboard.
  for(let y=0;y<6;y++)for(let x=-1;x<7;x++){
   const px=x*85+(y%2)*42,py=y*85,rand=seed(x,y);if(rand<.22)continue;
   g.globalAlpha=.22+rand*.10;g.fillStyle=pal.stone;g.beginPath();g.moveTo(px+5,py+12);g.lineTo(px+72,py+6);g.lineTo(px+81,py+66);g.lineTo(px+63,py+79);g.lineTo(px+7,py+74);g.closePath();g.fill();
   g.strokeStyle=pal.dark;g.globalAlpha=.33;g.lineWidth=2;g.stroke();g.strokeStyle=pal.trim;g.globalAlpha=.16;g.beginPath();g.moveTo(px+9,py+71);g.lineTo(px+7,py+14);g.lineTo(px+70,py+8);g.stroke();
   g.globalAlpha=.32;g.strokeStyle=pal.dark;g.beginPath();g.moveTo(px+14,py+12);g.lineTo(px+26+rand*12,py+34);g.lineTo(px+54,py+37);g.stroke();
  }
 }
 if(kind===0){for(let i=0;i<145;i++){const x=seed(i,63)*512,y=seed(i,64)*512,a=seed(i,65)*6.28;g.save();g.translate(x,y);g.rotate(a);g.globalAlpha=.25;g.fillStyle=i%3===0?'#b09459':'#789354';g.beginPath();g.moveTo(-2,0);g.quadraticCurveTo(2,-5,9,0);g.quadraticCurveTo(2,5,-2,0);g.fill();g.globalAlpha=.22;g.strokeStyle='#344c35';g.lineWidth=.6;g.beginPath();g.moveTo(-1,0);g.lineTo(7,0);g.stroke();g.restore();}}
 if(kind===3){for(let y=0;y<4;y++)for(let x=0;x<4;x++){const px=x*128+64,py=y*128+64;if(seed(x,y)>.6)continue;g.strokeStyle='#97b9c0';g.globalAlpha=.16;g.lineWidth=1.3;g.beginPath();g.moveTo(px,py-33);g.lineTo(px+29,py);g.lineTo(px,py+33);g.lineTo(px-29,py);g.closePath();g.stroke();g.globalAlpha=.14;g.beginPath();g.arc(px,py,22,0,Math.PI*2);g.stroke();}}
 for(let i=0;i<2700;i++){const x=seed(i,3)*512,y=seed(i,5)*512;g.globalAlpha=.08+seed(i,8)*.10;g.fillStyle=i%5?pal.trim:pal.accent;g.fillRect(x,y,1+seed(i,9)*3,1+seed(i,7)*2);}
 for(let i=0;i<140;i++){const x=seed(i,51)*512,y=seed(i,18)*512;g.globalAlpha=.12;g.fillStyle=pal.accent;g.beginPath();g.ellipse(x,y,2+seed(i,24)*4,1+seed(i,22)*2,seed(i,31)*3,0,Math.PI*2);g.fill();}
 g.globalAlpha=1;const tex=new THREE.CanvasTexture(c);tex.wrapS=tex.wrapT=THREE.RepeatWrapping;tex.colorSpace=THREE.SRGBColorSpace;tex.anisotropy=2;d.textures.set(key,tex);return tex;
}
function d3SetPosition(g,x,y){g.position.set(x,0,y*DELVE_3D_Z);}
function d3ActorPosition(g,e,isPlayer=false){
 const foot=isPlayer?e.y+13:e.y+(e.rad||12)*.65;d3SetPosition(g,e.x,foot);
 const u=g.userData,body=u.body,still=reducedMotion(),t=game.frame,walking=isPlayer?Math.hypot(e.vx,e.vy)>.1:!e.cast&&!e.stagger;
 if(isPlayer){
  d3EquipHero(g,data.weaponType);const moving=Math.hypot(e.vx,e.vy)>.08,attack=clamp(e.attackPose/.38,0,1);
  const aim=e.aimTarget?e.aimAngle: moving?Math.atan2(e.vy,e.vx):e.facing<0?Math.PI:0;
  body.rotation.y=Math.atan2(Math.cos(aim),Math.sin(aim));
  body.position.y=still?0:Math.abs(Math.sin(t*10))*(moving?2:0);
  u.legs.forEach((l,i)=>l.rotation.x=still?0:Math.sin(t*11+i*Math.PI)*(moving?.49:.02));
  u.arms.forEach((a,i)=>{a.rotation.x=(still?0:Math.sin(t*11+i*Math.PI)*.3*(moving?1:0))+(i===1?-Math.sin(attack*Math.PI)*1.45:0);a.rotation.z=i===0?-.12:.23+attack*.9;});
  u.cloak.rotation.x=-.26-(moving?.15:0);
  g.visible=!(e.invuln>0&&!still&&!game.menuPaused&&Math.sin(t*38)>0);
 }else{
  const p=game.player,angle=Math.atan2(p.y-e.y,p.x-e.x);body.rotation.y=Math.atan2(Math.cos(angle),Math.sin(angle));
  body.position.y=still?0:Math.abs(Math.sin(t*(u.large?5:8)+(e.wobble||0)))*(u.motion==='float'?5:walking?(u.large?2:2.4):.5);
  body.rotation.z=still?0:Math.sin(t*5+(e.wobble||0))*.025;
  for(let i=0;i<u.limbs.length;i++){const l=u.limbs[i],s=i%2?1:-1;if(u.motion==='wing')l.rotation.y=still?0:s*Math.sin(t*15)*.40;else l.rotation.x=still?0:Math.sin(t*9+i*Math.PI)*.26*(walking?1:0);}
  if(e.hitPose>0)body.rotation.z=.15;
  const scale=u.large?(e.boss?1.18+(e.bossIndex||0)*.20:.85):Math.max(.9,(e.rad||13)/13)*1.08;
  g.scale.setScalar(scale);
 }
}
function renderDelve3D(w,h){
 if(data.combatView3D===false||delve3DFailed){hideDelve3D();return false;}
 const d=initDelve3D();if(!d)return false;
 try{
  const kind=biomeIndex(),stage=zoneVisualBand(),pal=DELVE_3D_PALETTES[kind],camera=d.camera,scene=d.scene;
  const pixel=Math.min(1.5,window.devicePixelRatio||1),width=Math.max(1,Math.round(canvas.clientWidth*pixel)),height=Math.max(1,Math.round(canvas.clientHeight*pixel)),size=width+'x'+height;
  if(d.size!==size){d.renderer.setSize(width,height,false);d.size=size;}
  camera.left=-w/2;camera.right=w/2;camera.top=h/2;camera.bottom=-h/2;camera.updateProjectionMatrix();
  const z=game.camY*DELVE_3D_Z,elevation=DELVE_3D_ELEVATION,D=900;camera.position.set(game.camX,Math.sin(elevation)*D,z+Math.cos(elevation)*D);camera.lookAt(game.camX,0,z);
  if(d.zone!==kind||d.view!==kind+':'+stage){
   d.zone=kind;d.view=kind+':'+stage;scene.background=new THREE.Color(pal.floor);d.hemi.color.set(pal.light);d.sun.color.set(pal.light);d.floor.material.map=d3GroundTexture(kind,stage);d.floor.material.needsUpdate=true;
   for(const m of d.propMap.values())for(const q of m.userData.faded||[])q.fade.dispose();d.props.clear();d.propMap.clear();
  }
  // World-locked pattern; compensating z-axis keeps pavers and arrows aligned.
  const span=Math.max(w,h*DELVE_3D_Z)+600,tex=d.floor.material.map;
  d.floor.scale.set(span,span,1);d.floor.position.set(game.camX,-.5,z);
  tex.repeat.set(span/450,span/450);tex.offset.set((game.camX-span/2)/450,-(z+span/2)/450);
  const visibleProps=worldScenery(kind,game.camX,game.camY,w,h).filter(o=>Math.abs(o.x-game.camX)<w/2+115&&Math.abs(o.y-game.camY)<h/2+160);
  const present=new Set();
  for(const o of visibleProps){const key=kind+':'+o.x+':'+o.y+':'+o.index+':'+!!o.decal;present.add(key);let model=d.propMap.get(key);if(!model){model=o.decal?d3Decal(kind,o):d3CachedScenery(kind,o);d3SetPosition(model,o.x,o.y);d.propMap.set(key,model);d.props.add(model);}model.visible=true;d3FadeScenery(model,!o.decal&&o.y>game.player.y+10&&o.y-game.player.y<100*o.s&&Math.abs(o.x-game.player.x)<48*o.s);}
  for(const [key,m] of d.propMap)if(!present.has(key)){for(const q of m.userData.faded||[])q.fade.dispose();d.props.remove(m);d.propMap.delete(key);}
  if(!d.player){d.player=d3Hero();d.actors.add(d.player);}d3ActorPosition(d.player,game.player,true);
  const live=new Set();
  for(const e of game.enemies){
   if(Math.abs(e.x-game.camX)>w/2+140||Math.abs(e.y-game.camY)>h/2+140)continue;
   live.add(e);const identity=[e.biome??kind,e.visualType||0,e.boss||e.bossElite||e.elite&&!e.champion?(e.bossIndex||0)+1:0,!!e.champion].join(':');let model=d.actorMap.get(e);
   if(!model||model.userData.identity!==identity){if(model)d.actors.remove(model);model=d3CachedCreature(e.biome??kind,e.visualType||0,e.boss||e.bossElite||e.elite&&!e.champion?(e.bossIndex||0)+1:0,!!e.champion);model.userData.identity=identity;d.actorMap.set(e,model);d.actors.add(model);}
   d3ActorPosition(model,e);
  }
  for(const [e,m] of d.actorMap)if(!live.has(e)){d.actors.remove(m);d.actorMap.delete(e);}
  d.renderer.domElement.classList.remove('hidden');canvas.classList.add('delve-3d-overlay');d.renderer.render(scene,camera);return true;
 }catch(_){delve3DFailed=true;hideDelve3D();return false;}
}
function hideDelve3D(){delve3D?.renderer.domElement.classList.add('hidden');canvas.classList.remove('delve-3d-overlay');}
function paint3DCombatLabels(e){
 if(e.hp>=e.maxHp&&!e.elite&&!e.boss)return;
 const model=delve3D?.actorMap.get(e),height=model?(model.userData.height||50)*model.scale.x*Math.cos(DELVE_3D_ELEVATION)+12:e.boss?95+(e.bossIndex||0)*14:e.elite?78:48,y=e.y-height;
 quad(e.x-20,y,40,4,'#111c22db');quad(e.x-20,y,40*clamp(e.hp/e.maxHp,0,1),4,e.elite?'#f1ce83':'#f2877b');
 if(e.elite&&!e.boss)textAt(e.champion?'RARE':'ELITE',e.x,y-5,'bold 9px system-ui','#ffe2a0');
}
