/* Real phone/keyboard controls after the first refinement and an earned slot. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const state=()=>({goal:data.craftGoal,order:data.ironOrder?.key||'',slot:idleRoster(),ore:data.ore,bars:data.bars,
  rank:data.styles[combatStyle()].weapon,gold:data.gold,materials:data.zoneMaterials});
 window.__ironUI={
  state,
  prepare(jobs=[],ore=6,cleared=4,style='melee'){
   closeDrawer(false);hideOverlay();data=defaults();data.cleared=cleared;data.floor=cleared+1;
   normalizeProgression();normalizeZone();data.idleJobs=jobs;ensureJobs();
   data.gold=285;data.zoneMaterials=7;data.ore=ore;data.bars=0;
   data.styles[style].weapon=1;
   if(style!=='melee'){
    data.weaponType=STYLE_DEFS[style].weapon;data.unlockedWeapons.push(data.weaponType);
    const material=SKILLS[jobs[0]].resource;
    data[material]=styleUpgradeCost(style,'weapon')[material]-skillYield(jobs[0]);
   }
   data.firstWeaponCrafted=true;data.idleNoticeSlots=idleSlotsUnlocked();
   projectCombatStyle();resetRun();game.lastJobsAt=Date.now();game.saveTimer=0;game.pendingIdleSkill='';
   refreshUI();openWorkshop(STYLE_DEFS[style].group,'equipment');render();
  },
  clearWithMiner(floor){
   closeDrawer(false);hideOverlay(true);resetArenaTouch(true);resetSkillHold();localStorage.removeItem(KEY);
   game.restoringSave=false;game.waveRevision=0;$('toastStack').replaceChildren();
   data=Object.assign(defaults(),{floor,cleared:floor-1,gold:285,zoneMaterials:7,ore:0,bars:0,
    onboardingDone:true,firstWeaponCrafted:true,tutorialSeen:true,autoBattle:true,skillsNudgeSeen:true});
   normalizeProgression();normalizeZone();ensureJobs();data.styles.melee.weapon=1;projectCombatStyle();resetRun();
   Object.assign(game,{lastJobsAt:Date.now(),lastActiveAt:{},activeClockMs:0,saveTimer:0,manualPaused:false,menuPaused:false,
    status:'running',scene:'mine',autoManualUntil:0,autoDecision:null,phase:6,enemies:[],shots:[],autoBattleDriving:true});
   for(let i=0;i<12;i++){game.activeClockMs+=5000;if(!activeSkill('mine',true))throw Error('hand mining');}
   if(!assignIdleSkill('mine'))throw Error('miner');
   setScene('combat',false);game.autoBattleDriving=true;clearFloor();if(game.autoInterlude)updateAutoBattleInterlude(8);
   refreshUI();render();
   // Capture the actual message before a slow screenshot can outlast it.
   return {state:state(),notice:$('toastStack').innerText};
  },
  speed(){return buyTimeUpgrade('skilling')},
  elapse(ms){sessionStorage.clock=String(Date.now()+ms);settleIdleTime();refreshUI();render();return state();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(html.includes(seam));rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});p.setDefaultTimeout(7000);
  await p.addInitScript(()=>{sessionStorage.clock=String(Date.now());Date.now=()=>Number(sessionStorage.clock)});
  await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introDelve');
  const call=(name,...args)=>p.evaluate(([name,...args])=>__ironUI[name](...args),[name,...args]);
  const snap=tag=>p.screenshot({path:rt.resultsDir+'/iron-'+tag+'.png',timeout:45000});
  const plan=p.locator('.preparation-plan'),slot=p.locator('#idleManager'),choice=p.locator('.smith-plans [data-track-goal="upgrade:melee:weapon"]');
  const start=plan.locator('[data-iron-order="start"]'),stop=plan.locator('[data-iron-order="stop"]');
  const change=plan.locator('[data-iron-order="switch"]'),prompt=p.locator('#idleNudgeOpen');
  async function reachable(button){
   const issue=await button.evaluate(el=>{
    const r=el.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
    if(!el.contains(hit)||r.width<44||r.height<44||r.left<0||r.right>innerWidth+1||r.top<0||r.bottom>innerHeight+1)return [r.toJSON(),hit?.className];
   });
   assert.ok(!issue,JSON.stringify(issue));
  }
  for(const [width,height] of [[390,844],[320,568],[375,600],[1280,800]]){
   await p.setViewportSize({width,height});await call('prepare');
   await choice.tap();await snap(width+'-ready');await reachable(start);
   assert.match(await plan.innerText(),/16 Iron bars · 1 slot/);assert.match(await plan.innerText(),/6 held, 26 to mine.*No Gold spent/);
   assert.equal((await call('state')).order,'');
   if(width>800)await start.press('Enter');else await start.tap();
   await snap(width+'-running');await reachable(stop);
   assert.equal((await call('state')).order,'forge');assert.match(await slot.innerText(),/Iron order/);
   assert.equal((await call('elapse',33600)).order,'mine');assert.match(await plan.innerText(),/Mining.*13 bars left/);
   if(width===390){await slot.scrollIntoViewIfNeeded();await snap('slots');await reachable(slot.locator('[data-stop-idle]'));await slot.locator('[data-stop-idle]').tap();}
   else await stop.tap();
   const halted=await call('state');assert.equal(halted.order,'');assert.equal(halted.ore,0);assert.equal(halted.bars,3);
   assert.deepEqual(await call('elapse',600000),halted);await start.tap();
   const done=await call('elapse',900000);
   assert.deepEqual([done.order,done.rank,done.gold,done.materials,done.bars],['',1,285,7,16]);
   assert.equal(await plan.locator('[data-iron-order]').count(),0);
   await plan.locator('[data-preparation-next]').tap();await p.locator('[data-style-upgrade="melee:weapon"]').tap();
   const bought=await call('state');assert.deepEqual([bought.rank,bought.bars,bought.gold,bought.materials],[2,0,258,6]);
   await call('prepare',['mine'],82,1);await choice.tap();
   await snap(width+'-switch');await reachable(change);
   assert.match(await plan.innerText(),/Switch to order/);assert.match(await plan.innerText(),/Replaces Mining.*32 Ore.*then stops.*No Gold spent/);
   const preview=await call('state');assert.deepEqual([preview.order,preview.slot,preview.ore,preview.bars],['',['mine'],82,0]);
   if(width>800)await change.press('Enter');else await change.tap();
   assert.deepEqual(await call('state'),{...preview,order:'forge',slot:['forge']});await reachable(stop);
   const full=await call('elapse',179200);assert.deepEqual(full,{...preview,slot:[''],ore:50,bars:16});
   const {state:zone}=await call('clearWithMiner',5);
   assert.deepEqual(zone.slot,['mine','']);await snap(width+'-second');
   assert.match(await p.locator('#idleUnlockNudge').innerText(),/Second idle slot/);assert.match(await prompt.innerText(),/Add another job/);
   await reachable(prompt);await reachable(p.locator('#idleNudgeDismiss'));
   await prompt.tap();assert.equal(await prompt.isVisible(),false);assert.deepEqual(await call('state'),zone);
   assert.equal(await p.evaluate(()=>document.activeElement.dataset.idleSkill),'wood');
   const oak=p.locator('[data-idle-skill="wood"]').first();await snap(width+'-add');await reachable(oak);
   await slot.scrollIntoViewIfNeeded();await snap(width+'-two-jobs');
   assert.match(await slot.innerText(),/Choose second job/);assert.match(await slot.innerText(),/2 \/ 9\.6s/);
   assert.equal(await call('speed'),true);assert.match(await slot.innerText(),/2 \/ 4\.8s/);
   await slot.locator('[data-choose-idle]').tap();await reachable(oak);
   if(width>800)await oak.press('Enter');else await oak.tap();
   assert.deepEqual((await call('state')).slot,['mine','wood']);
  }
  for(const [style,key,name] of [['ranged','wood','Woodcutting'],['magic','ward','Warding']]){
   for(const [width,height] of [[320,568],[1280,800]]){
    await p.setViewportSize({width,height});await call('prepare',[key],6,1,style);
    await p.locator('.recipe-actions [data-track-goal="upgrade:'+style+':weapon"]').tap();
    assert.equal(await change.count(),0);
    const before=await call('elapse',9600);assert.deepEqual(before.slot,[key]);
    await change.scrollIntoViewIfNeeded();await reachable(change);
    const detail=await plan.locator('#ironOrderDetail').innerText();
    assert.ok(detail.includes('Replaces '+name+'.'));assert.match(detail,/32 Ore.*then stops.*No Gold spent/);
    await snap(width+'-'+key+'-switch');
    if(width>800)await change.press('Enter');else await change.tap();
    assert.deepEqual(await call('state'),{...before,order:'forge',slot:['forge']});
    const finished=await call('elapse',600000);
    assert.deepEqual(finished,{...before,slot:[''],ore:0,bars:16});
    await plan.locator('[data-preparation-next]').tap();
    await p.locator('[data-style-upgrade="'+style+':weapon"]').tap();
    const crafted=await call('state');
    assert.deepEqual([crafted.rank,crafted.bars,crafted.gold,crafted.materials],[2,0,258,6]);
   }
  }
  await p.setViewportSize({width:390,height:844});await call('prepare',['forge'],0);await choice.tap();
  await snap('blocked');assert.equal(await start.count(),0);assert.match(await plan.innerText(),/Stop Smithing/);
  assert.match(await slot.innerText(),/Needs Iron Ore/);await plan.locator('[data-iron-order="release"]').tap();
  assert.deepEqual((await call('state')).slot,['']);assert.equal((await call('state')).order,'');
  await start.tap();await plan.locator('[data-track-goal]').tap();assert.equal((await call('state')).order,'');
  assert.equal((await call('elapse',900000)).bars,0);
  await call('prepare',['mine','forge'],6,5);await choice.tap();
  assert.equal(await change.count(),0);assert.match(await plan.innerText(),/Stop Smithing/);
  await plan.locator('[data-iron-order="release"]').tap();assert.deepEqual((await call('state')).slot,['mine','']);
  await change.tap();assert.deepEqual((await call('state')).slot,['forge','']);
  await call('prepare',['mine'],0,1);await choice.tap();await change.tap();
  assert.equal((await call('state')).order,'mine');assert.equal((await call('elapse',9600)).order,'forge');
  await stop.tap();assert.deepEqual((await call('state')).slot,['']);assert.equal((await call('elapse',900000)).ore,2);
  const first=await call('clearWithMiner',1);assert.deepEqual(first.state.slot,['mine']);
  assert.match(first.notice,/Track gear to order Iron bars/);await snap('first-promoted');
  await p.locator('#quickSkills').tap();await p.locator('[data-workshop-view="equipment"]').tap();await choice.tap();
  await snap('first-clear');await reachable(change);await change.tap();assert.equal((await call('state')).order,'forge');
  await call('clearWithMiner',5);await p.locator('#idleNudgeDismiss').tap();await call('elapse',60000);
  assert.deepEqual((await call('state')).slot,['mine','']);assert.equal(await prompt.isVisible(),false);
  await call('prepare',['wood']);await choice.tap();await plan.locator('[data-iron-order="slots"]').tap();
  await reachable(slot.locator('[data-stop-idle]'));assert.deepEqual((await call('state')).slot,['wood']);
  await call('prepare',['wood',''],6,5);await choice.tap();await start.tap();await slot.scrollIntoViewIfNeeded();
  await snap('two-slots');assert.equal((await call('state')).order,'forge');
  assert.deepEqual((await call('state')).slot,['wood','forge']);assert.deepEqual(errors,[]);
  console.log('Iron order controls passed: track, switch miner, second slot, promotion, stop, resume, confirm, conflicts and unpin across four layouts.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
