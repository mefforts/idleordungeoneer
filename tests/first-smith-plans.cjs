/* Normal recipe tracking, touch work, navigation and confirmed crafting only. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const state=()=>({gold:data.gold,bars:data.bars,ore:data.ore,zone:data.zoneMaterials,rank:data.styles.melee.weapon,speed:data.styles.melee.speed,
  weapon:data.weaponType,goal:data.craftGoal,dps:weaponDps().toFixed(1),scene:game.scene,hidden:!!data.firstSmithPlansHidden});
 window.__smith={
  state,
  fresh(){closeDrawer(false);hideOverlay();resetSkillHold();clearSkillBonuses();activeBonusState=null;
   data=defaults();normalizeProgression();normalizeZone();ensureJobs();resetRun();game.activeClockMs=0;game.lastActiveAt={};
   game.activeHits=0;beginFromIntro('delve');refreshUI();render();},
  step(t){for(let i=0;i<Math.round(t/.04);i++)update(.04);refreshUI();render();return state();},
  materials(n){data.zoneMaterials=n;refreshUI();return state();},
  bench(rank){data.stationLevels.blacksmithing=rank;data.stationCredits.blacksmithing.bars=rank ? .99 : 0;refreshUI();},
  pin(action){data.craftGoal=action;refreshUI();},open(){openWorkshop('blacksmithing','equipment');}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(8000);
  const call=(name,...args)=>p.evaluate(([name,...args])=>__smith[name](...args),[name,...args]),state=()=>call('state');
  const client=await p.context().newCDPSession(p),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  const plans=p.locator('.smith-plans'),hide=plans.locator('[data-hide-smith-plans]'),choice=k=>plans.locator('[data-track-goal="'+k+'"]');
  const refine='upgrade:melee:weapon',fast='upgrade:melee:speed',guard='weapon:shield';
  const upgrade=p.locator('[data-style-upgrade="melee:weapon"]'),next=p.locator('[data-preparation-next]');
  const snap=tag=>p.screenshot({path:rt.resultsDir+'/smith-'+tag+'.png'});
  async function hold(seconds){
   const b=await p.locator('#skillHold').boundingBox();await touch('touchStart',[{id:1,x:b.x+b.width/2,y:b.y+b.height/2}]);
   const s=await call('step',seconds);await touch('touchEnd',[]);return s;
  }
  async function makeBars(n){
   assert.equal((await state()).scene,'mine');
   assert.equal((await hold((n-1)*2.4+.04)).ore,n*2);
   await p.tap('#trackedNextStep');assert.equal((await state()).scene,'forge');
   assert.equal((await hold((n-1)*2.8+.04)).bars,n);
   await p.tap('#trackedNextStep');
  }
  async function first(){
   await p.tap('#firstWeaponHint');assert.equal(await plans.count(),0);await p.tap('.first-refinement-route');
   await makeBars(8);await upgrade.tap();const s=await state();
   assert.equal(s.rank,1);assert.equal(s.gold,27);assert.equal(s.bars,0);assert.ok(!s.goal);
   assert.match(await plans.innerText(),/\+1 carries over/);
   assert.equal(await plans.locator('[data-track-goal]').count(),3);
  }
  async function reachable(b){
   const issue=await b.evaluate(e=>{
    const r=e.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
    if(!e.contains(hit)||r.width<44||r.height<44||r.left<0||r.right>innerWidth+1||[e,...e.children].some(el=>el.clientWidth&&el.scrollWidth>el.clientWidth+1))
      return [e.innerText,r.toJSON(),hit?.className];
   });
   assert.ok(!issue,JSON.stringify(issue));
  }
  async function track(k,key=false){
   const before=await state(),label=await choice(k).innerText();
   if(key)await choice(k).press('Enter');else await choice(k).tap();
   assert.deepEqual(await state(),{...before,goal:k});assert.equal(await plans.count(),0);
   await reachable(next);return label;
  }
  async function confirm(button,label,kind,gold){
   const before=await state();assert.equal(before.goal,kind);assert.equal(before.gold,27);
   await button.tap();const result=await state();
   assert.ok(!result.goal);assert.equal(result.gold,gold);assert.equal(result.bars+result.ore,0);
   assert.ok(label.includes(result.dps+' DPS'),label+' vs '+result.dps);assert.equal(await plans.count(),0);
   return result;
  }
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.tap('#introDelve');await first();await snap('after-upgrade');
  assert.match(await choice(fast).innerText(),/2% attack speed.*5 bars \+ 20 Gold/s);
  assert.match(await choice(guard).innerText(),/28% less damage taken while equipped.*5 bars \+ 24 Gold/s);
  assert.match(await choice(refine).innerText(),/Zone material 0\/1.*16 bars \+ 27 Gold/s);
  await call('bench',5);assert.match(await choice(fast).innerText(),/4 bars/);await call('bench',0);
  await call('pin','upgrade:melee:reach');assert.equal(await plans.count(),0);await call('pin','');
  for(const [width,height] of [[320,568],[568,320],[1280,800],[390,844]]){
   await p.setViewportSize({width,height});await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   await plans.evaluate(e=>e.scrollIntoView({block:'center'}));await snap(width);
   for(const b of [hide,choice(fast),choice(guard),choice(refine)]){
    await b.evaluate(e=>e.scrollIntoView({block:'center'}));await reachable(b);
   }
  }
  const speed=await track(fast);await next.tap();await makeBars(5);
  const accelerated=await confirm(p.locator('[data-style-upgrade="melee:speed"]'),speed,fast,7);
  assert.equal(accelerated.speed,1);assert.equal(accelerated.weapon,'sword');
  await call('fresh');await first();const shield=await track(guard);await next.tap();await makeBars(5);
  const protectedHero=await confirm(p.locator('[data-recipe-weapon="shield"]'),shield,guard,3);
  assert.equal(protectedHero.weapon,'shield');assert.equal(protectedHero.rank,1);
  await call('fresh');await first();
  // Simulate having earned the material in combat. Mining, smithing and the
  // final upgrade still run through normal touch controls and station costs.
  await call('materials',1);assert.match(await choice(refine).innerText(),/Zone material 1\/1/);
  const plus=await track(refine);await next.tap();await makeBars(16);
  const upgraded=await confirm(upgrade,plus,refine,0);assert.equal(upgraded.rank,2);assert.equal(upgraded.zone,0);
  await call('fresh');await first();await track(guard,true);await p.tap('.preparation-plan [data-track-goal]');
  const before=await state();await hide.tap();
  assert.deepEqual(await state(),{...before,hidden:true});assert.equal(await plans.count(),0);
  assert.equal(await p.locator('article [data-track-goal="'+fast+'"]').count(),1);
  await p.reload({timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});await p.tap('#introDelve');await call('open');
  assert.ok((await state()).hidden);assert.equal(await plans.count(),0);assert.deepEqual(errors,[]);
  console.log('Smithing paths passed: 4 layouts, tracking, work, live costs, speed, shield, +2, dismissal, reload');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
