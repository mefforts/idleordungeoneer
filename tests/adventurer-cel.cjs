const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realRender=render;let originalMaterials=[],overlayVisible='',frozen=false;
 function set(kind=1,kit=false){
  render=realRender;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(kind,sampleFloorStage(kind,2));data.cleared=data.floor-1;data.combatView3D=true;data.sculptureDetail=true;data.combatFraming='detail';data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=data.skillsNudgeSeen=true;data.equipmentVersion=1;data.tierProgressionVersion=1;
  if(kit){data.ownedArmor=['melee_1'];data.equippedArmor='melee_1';}
  normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.player.invuln=0;game.player.x=0;game.player.y=30;game.camX=game.camY=0;game.enemies=[];game.frame=4.2;setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();
 }
 function visible(o){for(let q=o;q&&q!==delve3D.player.parent;q=q.parent)if(!q.visible)return false;return true;}
 function collect(){
  const d=delve3D,mat=new Map();d.player.traverse(o=>{if(!o.isMesh||!visible(o))return;for(const m of Array.isArray(o.material)?o.material:[o.material]){if(!mat.has(m.uuid))mat.set(m.uuid,{name:m.name,type:m.type,opacity:m.opacity,transparent:m.transparent,depthWrite:m.depthWrite,depthTest:m.depthTest,alphaTest:m.alphaTest,blending:m.blending,color:m.color?.toArray(),map:!!m.map,vertexColors:m.vertexColors,alphaMap:!!m.alphaMap,meshes:0});mat.get(m.uuid).meshes++;}});
  const b=new THREE.Box3().setFromObject(d.player),style=el=>({opacity:getComputedStyle(el).opacity,filter:getComputedStyle(el).filter,mixBlendMode:getComputedStyle(el).mixBlendMode,background:getComputedStyle(el).backgroundColor,zIndex:getComputedStyle(el).zIndex});
  return {kit:d.player.userData.kit,geometry:d.player.userData.geometryTier,rootVisible:d.player.visible,scale:d.player.scale.toArray(),bounds:[b.min.toArray(),b.max.toArray()],mats:[...mat.values()],threeCanvas:style(d.renderer.domElement),overlayCanvas:style(canvas),lights:[d.hemi,d.sun,d.rim].map(l=>({type:l.type,intensity:l.intensity,color:l.color.toArray(),position:l.position.toArray()})),toneMapping:d.renderer.toneMapping,exposure:d.renderer.toneMappingExposure,source:drawCombat.toString().split('\n').filter(line=>/renderDelve3D|drawPlayer|globalAlpha|d3d|three|alpha/i.test(line)).slice(0,24)};
 }
 function draw(){delve3D.renderer.render(delve3D.scene,delve3D.camera);}
 window.__actorAudit={
  set,ready(){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.player?.userData.geometryTier==='combat'&&!delve3DFailed&&!delve3D.sculptureFailed;},
  freeze(){realRender();render=()=>{};frozen=true;overlayVisible=canvas.style.visibility;return collect();},
  original(){canvas.style.visibility=overlayVisible;delve3D.player.visible=true;for(const q of originalMaterials){Object.assign(q.m,q.old);q.m.needsUpdate=true;}originalMaterials=[];draw();},
  noOverlay(){canvas.style.visibility='hidden';draw();},
  opaque(){canvas.style.visibility=overlayVisible;const seen=new Set();delve3D.player.traverse(o=>{if(!o.isMesh||!visible(o))return;for(const m of Array.isArray(o.material)?o.material:[o.material])if(!seen.has(m.uuid)&&m.isMeshStandardMaterial){seen.add(m.uuid);originalMaterials.push({m,old:{opacity:m.opacity,transparent:m.transparent,depthWrite:m.depthWrite,blending:m.blending}});m.opacity=1;m.transparent=false;m.depthWrite=true;m.blending=THREE.NormalBlending;m.needsUpdate=true;}});draw();},
  noPlayer(){this.original();delve3D.player.visible=false;draw();},
  bearing(){
   const p=game.player,root=delve3D.player,original={...p},result={};
   const sample=(name,fields)=>{Object.assign(p,{vx:0,vy:0,dashTime:0,attackPose:0,attackAimAngle:undefined,aimTarget:null,aimAngle:0,facing:1,hp:100},fields);d3SculpturePosition(root,p,true);result[name]=root.userData.body.rotation.y;};
   sample('restRight',{});sample('restLeft',{facing:-1});sample('moveNorth',{vx:0,vy:-10});sample('moveEast',{vx:10,vy:0});
   sample('aim',{aimTarget:{},aimAngle:-.7});sample('strikeAfterClear',{attackPose:.24,attackAimAngle:1.12,aimAngle:0});sample('dash',{dashTime:.1,dashDX:-.6,dashDY:.8,aimTarget:{},aimAngle:0});
   Object.assign(p,original);d3SculpturePosition(root,p,true);draw();result.projectionZ=DELVE_3D_Z;return result;
  },
  facingFront(){delve3D.player.userData.body.rotation.y=.48;draw();},
  subjectCount(){const m=new Set();delve3D.player.traverse(o=>{if(o.isMesh&&visible(o)&&o.material?.userData?.actorSubject&&o.material.isMeshStandardMaterial)m.add(o.material.uuid);});return m.size;},
  restore(){this.original();render=realRender;frozen=false;},
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const src=fs.readFileSync(process.env.ACTOR_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);',variant=process.env.ACTOR_REVIEW_VARIANT||'after';
 assert.equal(src.split(seam).length,2);rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__actorAudit&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__actorAudit[name](...args),{name,args});
 for(const [kind,kit,label] of [[1,false,'foundry'],[2,true,'crypt'],[0,false,'grove']]){
   await call('set',kind,kit);await p.waitForFunction(()=>__actorAudit.ready(),null,{timeout:120000});await p.waitForTimeout(1500);
   const stats=await call('freeze');assert.equal(stats.geometry,'combat');assert(stats.mats.filter(m=>m.type!=='MeshBasicMaterial').every(m=>m.opacity===1&&!m.transparent&&m.depthWrite));
   if(variant!=='before'){const a=await call('bearing'),near=(x,y)=>assert(Math.abs(x-y)<.00001,JSON.stringify(a));near(a.restRight,.9);near(a.restLeft,-.9);near(a.moveNorth,Math.PI);near(a.moveEast,Math.PI/2);const z=a.projectionZ;near(a.aim,Math.atan2(Math.cos(-.7),Math.sin(-.7)*z));near(a.strikeAfterClear,Math.atan2(Math.cos(1.12),Math.sin(1.12)*z));near(a.dash,Math.atan2(-.6,.8*z));console.log('ACTUAL PLAYER BEARINGS',JSON.stringify(a));} const subject=await call('subjectCount');assert(variant==='before'?subject===0:subject>20);console.log('HERO CEL',variant,label,'subject materials',subject);
   await p.screenshot({path:process.env.ACTOR_REVIEW_DIR+'/'+variant+'-'+label+'-profile.png'});
   await call('facingFront');await p.waitForTimeout(180);await p.screenshot({path:process.env.ACTOR_REVIEW_DIR+'/'+variant+'-'+label+'-front.png'});
   await call('noPlayer');await p.screenshot({path:process.env.ACTOR_REVIEW_DIR+'/'+variant+'-'+label+'-empty.png'});
   await call('restore');
 }
 assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
