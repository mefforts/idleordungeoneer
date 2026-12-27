/* Review is navigation only. The ordinary paid craft remains a separate tap. */
const {createRuntime}=require('./runtime.cjs'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function fixture(){
 const action='upgrade:melee:weapon';
 const state=()=>({rank:data.styles.melee.weapon,bars:data.bars,gold:data.gold,ore:data.ore,zone:data.zoneMaterials,goal:data.craftGoal,order:!!data.ironOrder});
 function show(){
  $('toastStack').replaceChildren();refreshUI();render();
  return !!$('firstWeaponHint').dataset.review;
 }
 window.__review={
  state,
  receipt(){
   const raw=JSON.parse(localStorage.getItem(KEY));
   return {rank:raw.styles.melee.weapon,goal:raw.craftGoal,order:!!raw.ironOrder};
  },
  spend(voucher){
   const saves=[],write=Storage.prototype.setItem;
   Storage.prototype.setItem=function(key,value){
    if(key===KEY){const raw=JSON.parse(value);saves.push({rank:raw.styles.melee.weapon,goal:raw.craftGoal,order:!!raw.ironOrder});}
    return write.apply(this,arguments);
   };
   try{
    if(voucher)data.specificVouchers.iron_weapon=1;
    const ok=voucher?redeemWorkshopVoucher(action,'iron'):craftStyleUpgrade('melee','weapon');
    return {ok,saves,state:state()};
   }finally{Storage.prototype.setItem=write;}
  },
  seed(){
   closeDrawer(false);hideOverlay(true);data=defaults();data.cleared=4;data.floor=5;
   normalizeProgression();normalizeZone();ensureJobs();data.idleNoticeSlots=1;data.autoBattle=true;data.tutorialSeen=data.onboardingDone=true;
   data.firstMasteryTipSeen=true;data.firstWeaponCrafted=true;data.styles.melee.weapon=1;projectCombatStyle();
   resetRun();game.status='running';game.scene='combat';setScene('combat',false);game.phase=0;game.phaseTarget=14;
   game.lastJobsAt=Date.now();data.gold=285;data.zoneMaterials=7;data.ore=6;data.bars=0;data.craftGoal=action;
   if(!startIronOrder(action))throw Error('Order refused');return show();
  },
  pass(ms){sessionStorage.clock=String(Date.now()+ms);settleIdleTime();return show()},
  set(values,refresh=true){
   if('boss' in values)game.boss=values.boss?{hp:5,maxHp:10}:null;
   if('vow' in values)game.delveVow=values.vow?{floor:5,mask:1}:null;
   if(values.scene)setScene(values.scene,false);
   if('xp' in values)data[DISCIPLINES.blacksmithing.xp]=values.xp;
   if('owned' in values)data.unlockedWeapons=values.owned?['sword','shield']:['sword'];
   if('rank' in values)data.styles.melee.weapon=values.rank;
   if('scene' in values)game.scene=values.scene;
   if('armor' in values)data.ownedArmor=values.armor;
   if('station' in values){data.stationLevels.blacksmithing=values.station;data.stationCredits.blacksmithing.bars=.99;}
   for(const k of ['craftGoal','bars','gold','zoneMaterials','autoBattle'])if(k in values)data[k]=values[k];
   if(refresh){$('toastStack').replaceChildren();refreshUI();return !!$('firstWeaponHint').dataset.review;}
  },
  layout(side){
   data.hudLayout.side=side;applyHudLayout();show();const issues=[];
   for(const id of ['firstWeaponHint','dismissFirstRefinement']){
    const el=$(id),r=el.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
    if(!el.contains(hit)||Math.min(r.width,r.height)<44||r.left<0||r.right>innerWidth+.5||r.bottom>innerHeight+.5||
     [...el.children].some(child=>child.scrollWidth>child.clientWidth+1))issues.push(id+' clipped or blocked by '+(hit?.id||hit?.className));
    for(const other of document.querySelectorAll('#autoBattleControls,#parryButton,#dashButton,#hudWeapon,#hudEssence,#zoneCurrencyHud,.hud-actions.icon-rail button:not(#speedOptions *),#trackedNextStep,#idleUnlockNudge,#progressionGuide')){
     if(!other.getClientRects().length)continue;
     const q=other.getBoundingClientRect();
     if(Math.min(r.right,q.right)>Math.max(r.left,q.left)+1&&Math.min(r.bottom,q.bottom)>Math.max(r.top,q.top)+1)issues.push(id+'/'+other.id);
    }
   }
   return issues;
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});p.setDefaultTimeout(6000);
  await p.addInitScript(()=>{sessionStorage.clock||=String(Date.now());Date.now=()=>Number(sessionStorage.clock)});
  const call=(k,...args)=>p.evaluate(([k,...args])=>__review[k](...args),[k,...args]),set=(...args)=>call('set',...args),state=()=>call('state');
  const review=p.locator('#firstWeaponHint[data-review]'),dismiss=p.locator('#dismissFirstRefinement'),craft=p.locator('[data-style-upgrade="melee:weapon"]');
  const snap=tag=>p.screenshot({path:rt.resultsDir+'/review-'+tag+'.png'});
  const goal='upgrade:melee:weapon',speed='upgrade:melee:speed';
  await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introDelve');
  assert.equal(await call('seed'),false);assert.equal(await call('pass',303999),false);assert.equal(await call('pass',1),true);
  assert.match(await review.innerText(),/Sword \+2.*Review/s);
  const issues=[];let screens=0;
  for(const [width,height] of [[320,568],[375,600],[480,320],[568,320],[640,360],[844,390],[1280,800],[390,844]]){
   await p.setViewportSize({width,height});
   for(const side of ['left','right']){
    const faults=await call('layout',side);screens++;
    if(faults.length)issues.push([width,side,faults]);
    if(faults.length||[320,390,568].includes(width))await snap(width+'-'+side);
   }
  }
  assert.deepEqual(issues,[]);assert.ok(await p.locator('#autoBattleControls').isVisible());
  const before=await state();await review.tap();await snap('recipe');assert.deepEqual(await state(),before);
  assert.ok(await craft.isEnabled());assert.ok(await craft.evaluate(e=>e.matches(':focus')));
  await craft.tap();assert.deepEqual(await state(),{...before,bars:0,rank:2,goal:'',gold:258,zone:6});await p.tap('#drawerClose');
  assert.deepEqual(await call('receipt'),{rank:2,goal:'',order:false});
  await call('seed');
  const failed=await call('spend',false);
  assert.equal(failed.ok,false);assert.equal(failed.state.goal,goal);assert.equal(failed.state.order,true);
  const voucher=await call('spend',true);assert.equal(voucher.ok,true);assert.ok(voucher.saves.length);
  for(const save of voucher.saves)assert.deepEqual(save,{rank:2,goal:'',order:false});
  assert.equal(voucher.state.gold,285);assert.equal(voucher.state.ore,6);
  for(const useVoucher of [false,true]){
   await call('seed');await call('pass',304000);await set({craftGoal:speed});
   const other=await call('spend',useVoucher);assert.equal(other.ok,true);assert.equal(other.state.goal,speed);
   assert.ok(other.saves.length);
   for(const save of other.saves)assert.deepEqual(save,{rank:2,goal:speed,order:false});
  }
  await call('seed');await call('pass',304000);
  for(const [missing,ready] of [[{gold:26},{gold:27}],[{zoneMaterials:0},{zoneMaterials:1}],[{bars:15},{bars:16}],[{vow:true},{vow:false}],[{boss:true},{boss:false}],[{scene:'forge'},{scene:'combat'}]]){
   assert.equal(await set(missing),false,JSON.stringify(missing));assert.equal(await set(ready),true);
  }
  assert.equal(await set({station:5,bars:14}),true);assert.equal(await set({station:0}),false);
  assert.equal(await set({bars:99,rank:3}),false);assert.equal(await set({rank:1}),true);
  assert.equal(await set({craftGoal:'upgrade:melee:armor',armor:[]}),false);
  assert.equal(await set({craftGoal:'weapon:shield',xp:0}),false);assert.equal(await set({xp:500}),true);
  assert.equal(await set({owned:true}),false);assert.equal(await set({craftGoal:goal}),true);
  await set({gold:0},false);await review.tap();assert.ok(await craft.isHidden());assert.ok(await review.isHidden());
  assert.equal(await set({gold:500,autoBattle:false}),true);
  const muted=await state();await dismiss.tap();assert.deepEqual(await state(),muted);assert.ok(await review.isHidden());
  await p.reload({timeout:120000});await p.tap('#introDelve');assert.ok(await review.isHidden());
  assert.equal(await set({craftGoal:speed}),true);assert.match(await review.innerText(),/Speed \+1/);
  await dismiss.press('Enter');assert.equal(await set({craftGoal:goal}),false);
  assert.equal(await set({rank:2}),true);assert.match(await review.innerText(),/Sword \+3/);
  const next=await state();await review.press('Enter');assert.deepEqual(await state(),next);assert.ok(await craft.isEnabled());
  assert.deepEqual(errors,[]);console.log('Tracked Review passed '+screens+' layouts, paid order, Review before spend, eligibility, stale taps and saved dismissal.');
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
