/* Real phone/keyboard controls after the first refinement and an earned slot. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const state=()=>({goal:data.craftGoal,order:data.ironOrder?.key||'',slot:idleRoster(),ore:data.ore,bars:data.bars,
  rank:data.styles.melee.weapon,gold:data.gold,materials:data.zoneMaterials});
 window.__ironUI={
  state,
  prepare(jobs=[],ore=6,cleared=4){
   closeDrawer(false);hideOverlay();data=defaults();data.cleared=cleared;data.floor=cleared+1;
   normalizeProgression();normalizeZone();data.idleJobs=jobs;ensureJobs();
   data.gold=285;data.zoneMaterials=7;data.ore=ore;data.bars=0;
   data.styles.melee.weapon=1;data.firstWeaponCrafted=true;data.idleNoticeSlots=idleSlotsUnlocked();
   projectCombatStyle();resetRun();game.lastJobsAt=Date.now();game.saveTimer=0;game.pendingIdleSkill='';
   refreshUI();openWorkshop('blacksmithing','equipment');render();
  },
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
  const snap=tag=>p.screenshot({path:rt.resultsDir+'/iron-'+tag+'.png'});
  const plan=p.locator('.preparation-plan'),slot=p.locator('#idleManager'),choice=p.locator('.smith-plans [data-track-goal="upgrade:melee:weapon"]');
  const start=plan.locator('[data-iron-order="start"]'),stop=plan.locator('[data-iron-order="stop"]');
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
  }
  await p.setViewportSize({width:390,height:844});await call('prepare',['forge'],0);await choice.tap();
  await snap('blocked');assert.equal(await start.count(),0);assert.match(await plan.innerText(),/Stop Smithing/);
  assert.match(await slot.innerText(),/Needs Iron Ore/);await plan.locator('[data-iron-order="release"]').tap();
  assert.deepEqual((await call('state')).slot,['']);assert.equal((await call('state')).order,'');
  await start.tap();await plan.locator('[data-track-goal]').tap();assert.equal((await call('state')).order,'');
  assert.equal((await call('elapse',900000)).bars,0);
  await call('prepare',['wood']);await choice.tap();await plan.locator('[data-iron-order="slots"]').tap();
  await reachable(slot.locator('[data-stop-idle]'));assert.deepEqual((await call('state')).slot,['wood']);
  await call('prepare',['wood',''],6,5);await choice.tap();await start.tap();await slot.scrollIntoViewIfNeeded();
  await snap('two-slots');assert.equal((await call('state')).order,'forge');
  assert.deepEqual((await call('state')).slot,['wood','forge']);assert.deepEqual(errors,[]);
  console.log('Iron order controls passed: track, start, stop in both places, resume, confirm, conflicts and unpin across four layouts.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
