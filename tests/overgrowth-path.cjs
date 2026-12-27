// Capture the physical gate and approach with the actual mobile camera.
// The floor detail cannot contribute to collision or to combat warnings.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=3281;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 let quality=2;
 d3UpdateBudget=d=>{d.gpuQuality=quality;};
 function start(){
  closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(0,1);data.cleared=data.floor-1;
  Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
   onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true,combatLanguageTipSeen:true});
  normalizeProgression();normalizeZone();data.zone=emptyZone();startFloor();
  game.enemies=[];game.particles=[];game.shake=0;game.camX=game.camY=0;
  game.frame=1.6;game.player.facing=-1;delveCameraState=null;
  setScene('combat',false);$('toastStack').replaceChildren();d3SculptureRequest('guardians');refreshUI();render();
 }
 function show(state,tier){
  renderState(tier);
  seed=3277;
  game.enemies=[];game.particles=[];game.hazards=[];game.boss=null;
  game.player.x=game.camX=game.player.y=game.camY=0;
  if(state==='crowd'||state==='single'){
   const ring=state==='single'?[[-49,-101]]:[[0,-127],[-81,-70],[83,-64],[-77,49],[76,51],[12,127]];
   for(const [i,[x,y]] of ring.entries()){
    const e=spawnEnemy();
    Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,visualType:i,
     rad:13,x,y,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:.05,hitPose:0});
   }
  }else if(state==='ground'||state==='beam'){
   const e=spawnEnemy(true,0);
   Object.assign(e,{x:state==='beam'?-84:21,y:-105,boss:true,elite:false,hp:1000,maxHp:1000,speed:0,phaseQueue:[state]});
   game.boss=e;
   if(!beginBossCast(e)||e.cast?.type!==state)throw Error('Missing '+state+' warning');
   e.cast.windup=e.cast.total*.35;
  }
  const sites=()=>JSON.stringify(worldScenery(0,0,0,430,932).map(q=>[q.x,q.y,q.index,q.s,q.angle]));
  const before=sites();
  refreshUI();render();
  const d=delve3D,road=d.grovePath;
  const q={state,hero:d.player.userData.geometryTier,webgl:!d.renderer.domElement.classList.contains('hidden'),
   sites:before===sites(),quality:d.gpuQuality,calls:d.renderer.info.render.calls,road:!!road?.visible,
   actors:game.enemies.length,warning:game.boss?.cast?.type||null};
  if(q.warning){
   q.guardian=d.actorMap.get(game.boss)?.userData.sculpture;
   // Compare the actual warning contours independently of the WebGL
   // color buffer, then restore the full HUD for the mobile screenshot.
   const w=canvas.width,h=canvas.height,overlay=ctx.getImageData(0,0,w,h);
   ctx.save();ctx.setTransform(1,0,0,1,w/2,h/2);ctx.clearRect(-w/2,-h/2,w,h);
   paintThreatTelegraphs();const px=ctx.getImageData(0,0,w,h).data;
   ctx.restore();ctx.putImageData(overlay,0,0);
   q.ink=0;q.outline=2166136261;
   for(let i=3;i<px.length;i+=4){if(px[i]>128)q.ink++;q.outline=Math.imul(q.outline^px[i],16777619)>>>0;}
  }
  if(road){
   const geometry=road.geometry,p=geometry.attributes.position;
   Object.assign(q,{triangles:geometry.index.count/3,count:d.scene.children.filter(o=>o===road).length,
    map:road.material.map===d.groundUniforms.groveStone.value,
    finite:p.array.every(Number.isFinite)&&geometry.attributes.color.array.every(Number.isFinite),
    y:geometry.boundingSphere.center.y,unique:road.uuid});
  }
  return q;
 }
 function renderState(tier){quality=tier;resize();delveCameraState=null;delve3D.staticTag='';}
 function visibility(){
  const d=delve3D,p=d.grovePath;
  const set=(k,band,enabled,x)=>{
   game.camX=x;d3WorldDressing(d,k,band,390,844,enabled);
   return [p.visible,d.grovePath===p];
  };
  return [set(0,1,true,1000),set(0,2,true,0),set(0,1,false,0),set(0,1,true,0)];
 }
 window.__path={start,show,visibility,ready:()=>['heroCombat','grove','forest','understory','guardians'].every(k=>d3SculptureReady(k))
  &&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed};
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.PATH_BASE?'before':'after';
  const raw=fs.readFileSync(process.env.PATH_BASE||process.env.PATH_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const out=path.join(rt.resultsDir,'overgrowth-path');fs.mkdirSync(out,{recursive:true});
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__path.start());await p.waitForFunction(()=>__path.ready(),null,{timeout:120000});
  let id;
  for(const [width,height,tier] of [[390,844,2],[320,640,0],[430,932,2]]){
   await p.setViewportSize({width,height});
   for(const state of ['single','crowd','ground','beam']){
    const q=await p.evaluate(a=>__path.show(...a),[state,tier]);
    assert(q.sites&&q.webgl&&q.calls<640&&q.hero==='combat');assert.equal(q.quality,tier);
    assert.equal(q.actors,state==='crowd'?6:1);
    assert.equal(q.warning,['ground','beam'].includes(state)?state:null);
    if(variant==='after'){
     assert(q.road&&q.count===1&&q.finite&&q.map);
     assert(q.triangles<7400&&q.triangles>500);
     id??=q.unique;assert.equal(id,q.unique);
    }
    console.log(variant,width,state,q.calls,q.triangles,q.guardian,q.ink,q.outline);
    if(q.warning)assert(q.ink>250&&q.guardian==='guardian');
    await p.screenshot({path:path.join(out,[variant,width,state].join('-')+'.jpg'),type:'jpeg',quality:96});
    assert.deepEqual(errors,[]);
   }
  }
  if(variant==='after')
   assert.deepEqual(await p.evaluate(()=>__path.visibility()),[[false,true],[false,true],[false,true],[true,true]]);
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1);});
