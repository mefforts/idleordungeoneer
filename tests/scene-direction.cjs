/* Review lighting as a whole composition. Exercise the actual combat renderer,
   not editor lighting, and leave the HUD in the frame for mobile legibility. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=3471;
 function reseed(){seed=3471;Math.random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);}
 const zones=['grove','foundry','landmarks','rift'],casts=['forest','emberCreatures','cryptCreatures','riftCreatures'];
 let kind=0;

 const updateGame=update,draw=render,budget=d3UpdateBudget,cameraZoom=delveCameraZoom;update=()=>{};
 let clock=0;
 window.__stageReview={
  set(k,kit='',weapon='sword',band=1){
   reseed();closeDrawer(false);hideOverlay(true);data=defaults();kind=k;data.floor=floorAtZone(k,sampleFloorStage(k,band));data.cleared=data.floor-1;
   Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.camX=0;game.camY=0;
   if(kit){data.ownedArmor=[kit];data.equippedArmor=kit;}data.weaponType=weapon;
   game.frame=2.15;game.enemies=[];game.particles=[];game.shake=0;game.player.x=-8;game.player.y=64;game.player.vx=game.player.vy=0;game.player.invuln=0;game.player.facing=-1;game.player.attackPose=0;game.player.aimTarget=null;
   for(const [i,x,y] of [[0,-61,-109],[1,38,-67],[4,-66,4],[3,50,61],[2,12,-143]]){
    const e=spawnEnemy();Object.assign(e,{biome:k,boss:false,elite:false,champion:false,bossElite:false,visualType:i,rad:14,x,y,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:i*.4});
   }
   setScene('combat',false);delveCameraState=null;refreshUI();render();
  },
  ready(){
   const d=delve3D;
   return d&&!delve3DFailed&&!d.sculptureFailed&&D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&D3_SCULPTURE_ASSETS[casts[kind]].state==='ready'&&D3_SCULPTURE_ASSETS[zones[kind]].state==='ready'&&
    (!kind?D3_SCULPTURE_ASSETS.understory.state==='ready':true)&&game.enemies.every(e=>d.actorMap.get(e)?.userData.sculpture)&&d.floor.material.normalMap&&d.player?.userData.sculpture==='hero';
  },
  stats(quality){
   const d=delve3D;
   if(quality!==null)d.gpuQuality=quality;
   d.staticTag='';render();
   const boxes={};
   for(const name of ['#autoBattleControls','#autoBattleToggle','#parryButton','#dashButton','#autoBattleNext','#autoBattleStatus','.hud-actions','#quickSettings','#quickGear','#quickPause','#hpLabel','#phaseBadge']){
    const n=document.querySelector(name);if(!n)continue;const {x,y,width,height}=n.getBoundingClientRect();boxes[name]={x,y,width,height,scroll:n.scrollWidth,client:n.clientWidth,text:n.textContent.slice(0,100)};
   }
   return {kind,ink:!!d.ink,inkFailed:!!d.inkFailed,quality:d.gpuQuality,mode:d.player.userData.geometryTier,count:game.enemies.length,backing:[d.renderer.domElement.width,d.renderer.domElement.height],calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,actors:[...d.actorMap.values()].map(m=>m.userData.species),stage:[...d.propMap.values()].map(m=>m.userData.sculptureLandmark).filter(Boolean),lights:d.groundUniforms.fixtureCount.value,boxes};
  },
  verifyInk(){
   const d=delve3D,r=d.renderer,quality=d.gpuQuality;
   const eligible=r.capabilities.isWebGL2&&r.capabilities.maxSamples>=4;
   const sample=(q,active)=>{
    d.gpuQuality=q;d3RenderPaint(d,active);
    return {ink:!!d.ink,calls:r.info.render.calls,triangles:r.info.render.triangles,restored:r.getRenderTarget()===null};
   };
   try{
    const base=sample(2,false),high=sample(2,true),target=d.ink?.target;
    const again=sample(2,true),reused=target===d.ink?.target;
    const medium=sample(1,true);
    return {base,high,again,medium,reused,eligible};
   }finally{d.gpuQuality=quality;d.staticTag='';draw();}
  },
  startMotion(){
   // Advance the real simulation in fixed increments. Wall time spent
   // recording frames on a software renderer mustn't advance the game.
   game.manualPaused=game.menuPaused=false;data.autoBattle=true;
   game.autoManualUntil=0;game.autoDecision=null;render=()=>{};d3UpdateBudget=()=>{};
   clock=performance.now();
   delveCameraZoom=(w,h)=>cameraZoom(w,h,clock);
   $('toastStack').replaceChildren();refreshUI();return autoBattleEngaged();
  },
  animate(n){
   const p=game.player;
   for(let j=0;j<n;j++)updateGame(1/60);
   clock+=n*1000/60;draw();
   return {x:p.x,y:p.y,clock:game.frame,mode:game.status,attacking:p.attackPose,hp:p.hp,alive:game.enemies.length,
    shown:delve3D.player.visible,decision:game.autoDecision?.label,heading:delve3D.player.userData.body.rotation.y};
  },
  endMotion(){game.manualPaused=game.menuPaused=true;render=draw;d3UpdateBudget=budget;delveCameraZoom=cameraZoom;},
  quiet(){game.enemies=[];game.player.x=game.player.y=0;delve3D.staticTag='';render();},
  lite(){data.sculptureDetail=false;render();return !delve3D.player.userData.sculpture;},
  flat(){data.combatView3D=false;render();return delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{const rt=await createRuntime(),out=process.env.SCENE_REVIEW_DIR||rt.resultsDir+'/stage',errors=[];fs.mkdirSync(out,{recursive:true});
try{
 const src=fs.readFileSync(process.env.SCENE_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 assert.equal(src.split(seam).length,2);rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:+process.env.SCENE_WIDTH||390,height:+process.env.SCENE_HEIGHT||844},deviceScaleFactor:+process.env.SCENE_DPR||2,isMobile:true,hasTouch:true});
 p.on('pageerror',e=>{errors.push(e.message);console.error(e.message.slice(0,300));});p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text())){errors.push(m.text());console.error(m.text().slice(0,1400));}});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve');await p.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'));await p.waitForTimeout(350);
 const shot=name=>p.screenshot({path:path.join(out,name+'.jpg'),type:'jpeg',quality:94,animations:'disabled',timeout:30000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__stageReview[name](...args),{name,args});
 await shot('intro');await p.click('#introDelve');const results=[];
 for(const kind of (process.env.SCENE_ZONES||'0,1,2,3').split(',').map(Number)){
  await call('set',kind,...([['melee_1','sword'],['','sword'],['ranged_2','bow'],['magic_2','staff']][kind]),kind===0?1:2);
  await p.waitForFunction(()=>__stageReview.ready()!==false&&!!__stageReview.ready(),null,{timeout:90000});await p.waitForTimeout(250);
  const row=await call('stats',process.env.SCENE_QUALITY===undefined?null:+process.env.SCENE_QUALITY);assert.equal(row.kind,kind);assert.equal(row.mode,'combat');assert.equal(row.actors.length,5);results.push(row);await shot('scene-'+kind);
  console.log(kind,row.backing,row.calls,row.triangles,row.actors);fs.writeFileSync(path.join(out,'stats.json'),JSON.stringify(results,null,2));
  if(kind===0){
   await call('stats',1);await shot('melee-1');
   await call('set',0,'','sword',1);
   await p.waitForFunction(()=>!!__stageReview.ready(),null,{timeout:90000});
   await call('stats',1);await shot('starter-1');
   await call('stats',2);await shot('starter-2');
   const {base,high,again,medium,reused,eligible}=await call('verifyInk');
   assert.equal(base.ink,false);assert.equal(high.ink,eligible);
   assert.equal(high.calls-base.calls,Number(eligible));assert.equal(high.triangles-base.triangles,Number(eligible));
   assert.ok(reused&&base.restored&&high.restored);assert.deepEqual(again,high);assert.deepEqual(medium,base);
  }
  if(process.env.SCENE_MOVEMENT==='1'&&kind===0){
   assert.ok(await call('startMotion'));const samples=[];
   for(let i=0;i<(+process.env.SCENE_FRAMES||36);i++){
    samples.push(await call('animate',+process.env.SCENE_STEPS||5));await shot('motion-'+String(i).padStart(3,'0'));
    fs.writeFileSync(path.join(out,'motion.json'),JSON.stringify(samples,null,2));
   }
   await call('endMotion');
   assert.ok(samples.at(-1).clock>samples[0].clock&&samples.some(s=>s.decision));
   assert.ok(samples.every(s=>s.hp<=0||s.shown),'Living hero blinked out of the scene');
  }
  if(!process.env.SCENE_FAST){await call('quiet');await shot('quiet-'+kind);}
 }
 assert.ok(await call('lite'));assert.ok(await call('flat'));assert.deepEqual(errors,[]);
}finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
