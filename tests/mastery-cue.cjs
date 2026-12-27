// The live clock is stopped only in this response. The first point is
// earned by clearFloor, then reviewed using the actual HUD and shop.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 function state(){
  const m=masteryFor();
  return {points:m.points,earned:m.earned,seen:!!data.firstMasteryTipSeen,rank:timeRank('skilling'),
   gold:data.gold,cleared:data.cleared,scene:game.scene,drawer:drawerKind,automatic:autoBattleEngaged(),
   cue:$('hudEssence').classList.contains('mastery-ready'),guide:progressionGuide()?.id,
   visible:!!$('progressionGuide').offsetWidth,paused:!!game.manualPaused};
 }
 function draw(){refreshUI();render();return state()}
 function fresh(auto=true,side='right',seen=false){
  closeDrawer(false);hideOverlay(true);resetArenaTouch(true);resetSkillHold();clearSkillBonuses();localStorage.removeItem(KEY);
  game.waveRevision=0;game.restoringSave=false;
  data=Object.assign(defaults(),{floor:zoneEnd(0),cleared:zoneEnd(0)-1,combatView3D:false,onboardingDone:true,
   tutorialSeen:true,firstMasteryTipSeen:seen,autoBattle:auto,skillsNudgeSeen:true,essence:3});
  normalizeProgression();normalizeZone();ensureJobs();resetRun();data.hudLayout.side=side;applyHudLayout();
  Object.assign(game,{status:'running',scene:'combat',manualPaused:false,menuPaused:false,autoManualUntil:0,autoDecision:null,
   phase:0,phaseTarget:14,phaseSpawned:1,spawnTimer:999,keys:{},transition:0,lastJobsAt:Date.now(),activeClockMs:0,
   activeHits:0,lastActiveAt:{},saveTimer:0,frame:0,enemies:[],shots:[],attackTimer:0});
  data.idleNoticeSlots=2;setScene('combat',false);game.autoBattleDriving=autoBattleEngaged();
  hitTarget();return draw();
 }
 function hitTarget(){
  const e=spawnEnemy();Object.assign(e,{x:25,y:110,speed:0,hp:20000,maxHp:20000,contact:999});
  game.phaseSpawned=1;game.spawnTimer=999;
 }
 window.masteryCue={state,draw,fresh,save,
  earn(){
   game.enemies=[];clearFloor();
   if(game.autoInterlude){updateAutoBattleInterlude(8);hitTarget()}
   return draw();
  },
  threats(kind){
   if(kind==='boss')game.boss={...spawnEnemy(true,0),hp:500,maxHp:500};
   if(kind==='hazard'){game.enemies=[];game.hazards=[{age:0,life:5,shape:'circle',x:0,y:0,r:125}]}
   refreshUI();return state();
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const src=fs.readFileSync('index.html','utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(src.includes(seam));rt.serveHTML(src.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const page=await rt.browser.newPage({viewport:{width:320,height:568},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
  page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message));
  const call=(k,...args)=>page.evaluate(([k,...v])=>masteryCue[k](...v),[k,...args]);
  const shot=async name=>{
   if(!process.env.MASTERY_CUE)return;
   await page.waitForTimeout(130);
   await page.screenshot({path:rt.resultsDir+'/mastery-'+name+'.jpg',quality:93});
  };
  await page.goto(rt.baseURL,{timeout:120000});await page.waitForSelector('#introDelve',{timeout:120000});
  for(const [width,height,side]of [[320,568,'right'],[390,844,'left'],[760,360,'right'],[1280,720,'left']]){
   await page.setViewportSize({width,height});const early=await call('fresh',true,side);
   assert.equal(early.points,0);assert.equal(early.cue,false);assert.equal(early.visible,false);
   assert.equal(early.guide,'enchant');assert.equal(early.automatic,true);
   const coin=page.locator('#hudEssence'),before=await coin.boundingBox();
   const earned=await call('earn');assert.equal(earned.cleared,5);assert.equal(earned.points,1);
   assert.equal(earned.cue,true);assert.equal(earned.visible,false);assert.equal(earned.automatic,true);
   assert.equal(earned.drawer,'');assert.equal(earned.paused,false);
   assert.match(await coin.getAttribute('aria-label'),/Mastery point ready.*Delving.*Skilling/);
   const box=await coin.boundingBox();
   assert.ok(box.x>=0&&box.x+box.width<=width+1&&box.height>=30&&Math.abs(box.width-before.width)<2,JSON.stringify({before,box}));
   assert.ok(await coin.evaluate(el=>{const b=el.getBoundingClientRect();return el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2))}));
   await shot('earned-'+width);await coin.tap();
   const review=await call('state');assert.equal(review.drawer,'shop');assert.equal(review.points,1);assert.equal(review.gold,earned.gold);
   assert.equal(review.seen,true);assert.equal(review.cue,false);assert.equal(await page.evaluate(()=>document.activeElement.id),'gameTimeTitle');
   const title=await page.locator('#gameTimeTitle').boundingBox();
   const header=await page.locator('#gameDrawer .drawer-heading').boundingBox();
   assert.ok(title.y>=header.y+header.height&&title.y+title.height<height,JSON.stringify({title,header}));
   assert.equal(await page.locator('[data-buy-time]:enabled').count(),2);
   for(const option of await page.locator('[data-buy-time]').all()){
    const r=await option.boundingBox();assert.ok(r.height>=42&&r.y+r.height<=height+1,JSON.stringify({width,height,r}));
   }
   await shot('review-'+width);await page.tap('#drawerClose');assert.equal((await call('state')).automatic,true);
   assert.equal((await call('threats','hazard')).visible,false);assert.equal((await call('threats','boss')).visible,false);
  }
  await page.setViewportSize({width:320,height:568});await call('fresh',false);
  assert.equal((await call('earn')).points,1);await page.tap('#nextFloor');await call('draw');
  await page.locator('#hudEssence').focus();await page.keyboard.press('Enter');
  assert.equal((await call('state')).points,1);await page.tap('#drawerClose');await call('save');
  await page.reload({timeout:120000});await page.waitForSelector('#introDelve',{timeout:120000});await page.tap('#introDelve');
  const saved=await call('draw');assert.equal(saved.points,1);assert.equal(saved.seen,true);assert.equal(saved.cue,false);
  await page.tap('#hudEssence');await page.tap('[data-buy-time="skilling"]');
  const paid=await call('state');assert.equal(paid.points,0);assert.equal(paid.rank,1);assert.equal(paid.cue,false);
  await call('fresh',true,'right',true);const legacy=await call('earn');assert.equal(legacy.points,1);assert.equal(legacy.cue,false);
  assert.deepEqual(errors,[]);
  console.log('Mastery cue passed four layouts, live threats, Auto continuation, review without spending, keyboard, saved dismissal, explicit purchase and legacy saves.');
 }finally{if(errors.length)console.error(errors.slice(0,4));await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
