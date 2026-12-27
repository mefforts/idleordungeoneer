// First-floor camera and placement regression. Keep the real HUD, default kit,
// deterministic world props, and one nearby enemy at the reset position.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const draw=render;
 update=()=>{}; // Match the exact same combat instant across viewport changes.
 window.__arrival={
  open(){
   let n=42864;Math.random=()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296);
   closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(0,1);data.cleared=data.floor-1;
   Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
    onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();resetRun();
   game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=false;
   game.frame=2.15;game.enemies=[];game.particles=[];game.shake=0;game.player.facing=-1;
   const e=spawnEnemy();Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,
    visualType:0,rad:14,x:-49,y:-101,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:0});
   setScene('combat',false);$('toastStack').replaceChildren();refreshUI();draw();
  },
  ready(){
   return ['heroCombat','grove','understory','forest'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')
    &&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;
  },
  inspect(quality){
   render=draw;resize();delveCameraState=null;
   // Pin quality rather than benchmarking the computer recording the frames.
   d3UpdateBudget=()=>{};const d=delve3D;d.gpuQuality=quality;d.staticTag='';draw();render=()=>{};
   const site=worldScenery(0,0,0,390,844).filter(o=>o.composition&&o.site==='0:0');
   const arch=site.find(o=>o.index===1);
   const model=[...d.propMap.values()].find(o=>o.userData.sculptureLandmark==='weathered_shrine'
    &&Math.abs(o.position.x-arch.x)<.01&&Math.abs(o.position.z-arch.y*DELVE_3D_Z)<.01);
   if(!model?.visible)throw Error('No physical shrine in the initial camera');
   const screen=v=>{const p=v.clone().project(d.camera);return [(1+p.x)*.5,(1-p.y)*.5];};
   const emitter=model.userData.emitter,point=emitter?screen(model.localToWorld(emitter.clone())):null;
   const player=game.player,enemy=game.enemies[0];
   return {phase:game.phase,zoom:delveCameraState.zoom,names:site.map(q=>D3_SCULPTURE_LANDMARKS[0][q.index]),positions:site.map(q=>[q.x,q.y,q.s]),
    foot:screen(model.position),lamp:point,occluded:!!model.userData.occluding,
    actor:d.actorMap.get(enemy)?.userData.sculpture,hero:d.player.userData.geometryTier,spawn:[player.x,player.y],
    webgl:!d.renderer.domElement.classList.contains('hidden'),quality:d.gpuQuality,calls:d.renderer.info.render.calls};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.ARRIVAL_VARIANT||'after';assert(['before','after'].includes(variant));
  const raw=fs.readFileSync(process.env.ARRIVAL_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
  const out=path.join(rt.resultsDir,'grove-arrival');fs.mkdirSync(out,{recursive:true});
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForFunction(()=>window.__arrival&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  await p.evaluate(()=>__arrival.open());await p.waitForFunction(()=>__arrival.ready(),null,{timeout:120000});
  const shots=[];
  for(const [width,height,quality] of [[390,844,2],[320,568,0],[320,640,0],[375,667,1],[430,932,2],[1100,710,1]]){
   await p.setViewportSize({width,height});
   const q=await p.evaluate(quality=>__arrival.inspect(quality),quality);
   console.log(variant,width,q);shots.push({width,height,...q});
   assert.deepEqual(q.spawn,[0,0]);assert.equal(q.hero,'combat');assert.equal(q.actor,'forest');
   assert(q.webgl&&q.calls<1100);assert.equal(q.quality,quality);
   assert.deepEqual(q.names,['weathered_shrine','ancient_oak','fallen_log','twisted_oak','woodland_ferns']);
   assert.deepEqual(q.positions,shots[0].positions);
   if(variant==='after'){
    assert(q.positions.every(([x,y])=>Math.hypot(x,y)>=165));
    assert(!q.occluded&&Math.abs(q.foot[0]-.5)<.05&&q.foot[1]>.12&&q.foot[1]<.36);
    if(q.lamp&&height>width)assert(q.lamp[1]*height>80,'Acorn lamp obscured by wave label');
    if(q.lamp)assert(Math.abs(q.lamp[0]-.5)<.05&&q.lamp[1]>.055&&q.lamp[1]<q.foot[1]);
   }
   await p.screenshot({path:path.join(out,variant+'-'+width+'x'+height+'.jpg'),type:'jpeg',quality:94});
  }
  assert.deepEqual(errors,[]);fs.writeFileSync(path.join(out,variant+'.json'),JSON.stringify(shots,null,2)+'\n');
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
