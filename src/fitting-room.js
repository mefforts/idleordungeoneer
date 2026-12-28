// The wardrobe and dungeon share a single WebGL context. A separate rig
// protects combat equipment, gait and the workshop tool while posing.
let d3Fitting=null;
function d3FittingClose(){
 const q=d3Fitting;if(!q)return;
 if(q.actor){d3LaborDispose(q.actor);d3SculptureDispose(q.actor);}
 q.d.renderer.domElement.style.visibility=q.visibility;
 q.d.size='';q.d.staticTag='';q.d.lastRenderAt=0;
 if(q.d.labor)q.d.labor.size='';
 q.scene.clear();d3Fitting=null;
}
function d3FittingLightRig(d){
 const scene=new THREE.Scene(),camera=new THREE.OrthographicCamera(-1,1,1,-1,.1,800);
 const sky=new THREE.HemisphereLight(0xe4effa,0x7d4b50,.91);
 const key=new THREE.DirectionalLight(0xffd29a,3.4),rim=new THREE.DirectionalLight(0x9ad5ff,2.62);
 const fill=new THREE.DirectionalLight(0xd9e9ff,.66);
 for(const [sun,x,y,z] of [[key,-90,123,110],[rim,70,119,-107],[fill,119,64,95]]){
  sun.position.set(x,y,z);sun.target.position.set(0,50,0);scene.add(sun,sun.target);
 }
 if(!d.sculptureLighting)d3SculptureLighting(d);
 scene.environment=d.sculptureLighting.texture;scene.environmentIntensity=.72;
 scene.add(sky);
 return {d,scene,camera};
}
function d3FittingStart(d){
 const {scene,camera}=d3FittingLightRig(d);
 const visibility=d.renderer.domElement.style.visibility;
 d.renderer.domElement.style.visibility='hidden';
 return {d,visibility,scene,camera,actor:null,last:-1e4,t:0,model:'',pose:'',key:'',preset:0};
}
function d3FittingPose(actor,weapon,t,pose,still){
 const u=actor.userData;
 if(pose==='mine'||pose==='smith'){
  d3LaborPose(actor,pose==='smith'?'forge':'mine',still?.62:(t*.69)%1);
 }else{
  if(u.labor)d3LaborDispose(actor);
  const mode=pose==='walk'?1:pose==='attack'?2:0;
  const action=d3HeroMotion(actor,weapon,mode);
  const phase=still?(mode===2?.44:.21):mode===2?Math.min(.999,(t%1.6)/.9):mode===1?t*1.06:t+.44;
  d3SculpturePose(actor,action,phase,mode!==2);
 }
 const focus=pose==='attack'?1:pose==='idle'?0:.35;
 d3FacePose(actor,t,focus*.38,0,still);
 d3VigilMood(actor,focus?'focus':'idle',focus||1);
 d3TravelWind(actor,t,false,still);
 actor.updateMatrixWorld(true);
}
function d3FittingCapture(q,actor,canvas,w,h,angle,near,mini=false){
 const camera=q.camera,aspect=w/h;
 // Keep the standing soles on the slate. A wider vertical fit accommodates
 // lifted tools. The face view tracks the head on all moving clips.
 const vh=near?(q.cameo?25:Math.max(mini?32:38,31/aspect)):Math.max(q.pose==='attack'||q.pose==='mine'||q.pose==='smith'?150:126,103/aspect);
 const p=new THREE.Vector3(0,vh*.34,0);
 if(near){
  const eyes=actor.userData.face,left=eyes?.get('faceeyeL')?.bone,right=eyes?.get('faceeyeR')?.bone;
  if(left&&right){
   p.setFromMatrixPosition(left.matrixWorld).lerp(new THREE.Vector3().setFromMatrixPosition(right.matrixWorld),.5);
   p.y-=q.cameo?.65:mini?1.75:2;
  }else p.set(0,78,0);
 }
 camera.left=-vh*aspect*.5;camera.right=-camera.left;camera.top=vh*.5;camera.bottom=-camera.top;
 camera.position.set(p.x+Math.sin(angle)*190,p.y+(near?5:12),p.z+Math.cos(angle)*190);
 camera.lookAt(p);camera.updateProjectionMatrix();
 // The game behind the open wardrobe is paused. Borrow its antialiased
 // surface and copy it on the GPU, without a synchronous readPixels or
 // flipping a multi-megabyte array on every animation frame. Thumbnails
 // borrow a corner of that same surface and never resize it.
 const r=q.d.renderer,surface=r.domElement;
 const prior=r.getRenderTarget(),clear=r.getClearColor(new THREE.Color()),opacity=r.getClearAlpha();
 const shadows=r.shadowMap,was=shadows.enabled,auto=shadows.autoUpdate,dirty=shadows.needsUpdate;
 try{
  shadows.enabled=shadows.autoUpdate=shadows.needsUpdate=false;
  r.setRenderTarget(null);
  if((!mini&&(surface.width!==w||surface.height!==h))||surface.width<w||surface.height<h){
   r.setSize(Math.max(122,w),Math.max(122,h),false);q.d.size='';
  }
  r.setViewport(0,0,w,h);r.setClearColor(0x000000,0);r.clear(true,true,true);
  r.render(q.scene,camera);
  if(canvas.width!==w)canvas.width=w;
  if(canvas.height!==h)canvas.height=h;
  const ctx=canvas.getContext('2d');
  ctx.setTransform(1,0,0,1,0,0);
  ctx.globalCompositeOperation='copy';
  ctx.drawImage(surface,0,surface.height-h,w,h,0,0,w,h);
  ctx.globalCompositeOperation='source-over';
 }finally{
  r.setViewport(0,0,surface.width,surface.height);r.setRenderTarget(prior);r.setClearColor(clear,opacity);
  shadows.enabled=was;shadows.autoUpdate=auto;shadows.needsUpdate=dirty;
 }
 canvas.dataset.renderMode='sculpture';
}
function d3FittingThumbnail(q,preset,i){
 const c=document.querySelector('#wardrobePresets [data-preset="'+i+'"] canvas');
 if(!c||c.dataset.renderMode==='sculpture')return;
 const spec=d3HeroSpec({custom:DeepwellAvatar.normalizeCustom(preset.custom)});
 const model=d3SculptureHero(spec);
 q.actor.visible=false;
 try{
  q.scene.add(model);d3SculptureEquip(model,'none',1);
  d3FittingPose(model,'sword',0,'idle',true);
  d3FittingCapture(q,model,c,122,122,-.22,true,true);
 }finally{
  q.scene.remove(model);d3SculptureDispose(model);q.actor.visible=true;
 }
}
function d3FittingDraw(canvas,opts){
 if(data.combatView3D===false||data.sculptureDetail===false||delve3DFailed||typeof THREE==='undefined'||delve3D?.sculptureFailed)return 'classic';
 const d=initDelve3D();if(!d)return 'classic';
 d3SculptureRequest('hero');
 if(!d3SculptureReady('hero'))return D3_SCULPTURE_ASSETS.hero.state==='failed'?'classic':'loading';
 try{
  if(d3Fitting?.d!==d){d3FittingClose();d3Fitting=d3FittingStart(d);}
  const q=d3Fitting;
  if(q.failed)return 'classic';
  const {t,base,gear,angle,pose,near,presets}=opts;
  const spec=d3HeroSpec(base?{...gear,equippedArmor:''}:gear),tier=base?1:weaponArtTier();
  const weapon=gear.weaponType||'sword',identity=spec.key+':'+weapon+':'+tier;
  const box=canvas.getBoundingClientRect();
  const ratio=Math.min(2,Math.max(1.5,window.devicePixelRatio||1),830/Math.max(box.width,box.height));
  const w=Math.round(box.width*ratio),h=Math.round(box.height*ratio);
  if(w<4||h<4)return 'loading';
  const rank=d3InlayRank(weapon,tier,base);
  const frozen=reducedMotion(),key=[identity,pose,angle,near,w,h,frozen,rank].join('|');
  if(q.key===key&&(frozen||t-q.last<1000/(d.gpuQuality===0?15:26))){
   if(q.preset<presets.length&&t>q.last)d3FittingThumbnail(q,presets[q.preset],q.preset++);
   return 'sculpture';
  }
  if(q.model!==identity){
   if(q.actor){q.scene.remove(q.actor);d3LaborDispose(q.actor);d3SculptureDispose(q.actor);}
   q.actor=d3SculptureHero(spec);d3SculptureEquip(q.actor,weapon,tier);
   q.model=identity;q.scene.add(q.actor);q.preset=0;
  }
  q.t=q.pose!==pose?0:q.t+Math.max(0,Math.min(.085,(t-q.last)/1000));
  q.last=t;q.pose=pose;q.key=key;
  d3InlayShow(q.actor,rank);
  d3FittingPose(q.actor,weapon,q.t,pose,frozen);
  d3FittingCapture(q,q.actor,canvas,w,h,angle,near);
  canvas.dataset.clip=q.actor.userData.animation;
  canvas.dataset.fittingPose=pose;canvas.dataset.focus=near?'face':'full';
  canvas.dataset.outfit=spec.kit||'base';
  if(q.preset<presets.length)d3FittingThumbnail(q,presets[q.preset],q.preset++);
  return 'sculpture';
 }catch(error){
  if(d3Fitting)d3Fitting.failed=true;
  console.warn('Appearance preview fell back to classic',error);return 'classic';
 }
}
if(typeof window!=='undefined')window.DeepwellFitting=Object.freeze({draw:d3FittingDraw,close:d3FittingClose,get hair(){return typeof d3HairFit==='function';}});

// Capture just once per visible appearance, even while the camera, weapon
// and pose change. The same actor goes on to join the battlefield.
function d3FieldCameo(d,actor,detail){
 const c=$('fieldPortrait');if(!c)return;
 if(!detail){delete c.dataset.renderMode;return;}
 const key=actor.userData.renderTag;
 if(d.fieldLook===key&&c.dataset.renderMode==='sculpture')return;
 const q=d.fieldStudio??={...d3FittingLightRig(d),cameo:true};
 // The field actor keeps its combat shader in this studio. Capture the
 // cached face in neutral light, independent of the last room and lamps.
 const u=d.groundUniforms;
 const field=u?[u.groveStage,u.foundryStage,u.cryptStage,u.riftStage,u.fixtureCount].filter(Boolean):[];
 const prior=field.map(uniform=>uniform.value);
 try{
  if(d.renderer.domElement.width<122||d.renderer.domElement.height<122){
   delete c.dataset.renderMode;return;
  }
  q.scene.add(actor);actor.updateMatrixWorld(true);
  for(const uniform of field)uniform.value=0;
  d3FittingCapture(q,actor,c,122,122,-.23,true,true);
  d.fieldLook=key;
 }catch(error){
  delete c.dataset.renderMode;
  console.warn('Battle portrait unavailable',error);
 }finally{
  field.forEach((uniform,i)=>{uniform.value=prior[i];});
  q.scene.remove(actor);
 }
}
