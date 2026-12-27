/* Opt-in first upgrade. The normal planner and the ordinary paid work controls
   must handle every step, leaving existing tracked recipes and saves intact. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const snapshot=()=>({gold:data.gold,bars:data.bars,ore:data.ore,rank:data.styles.melee.weapon,scene:game.scene,goal:data.craftGoal,
  crafted:!!data.firstWeaponCrafted,dismissed:!!data.firstRefinementDismissed,current:weaponDps(data.weaponType,{equipmentOnly:true}).toFixed(1),
  next:weaponDps(data.weaponType,{equipmentOnly:true,next:true}).toFixed(1),cost:styleUpgradeCost(combatStyle(),'weapon')});
 window.__first={
  snapshot,
  set(v){Object.assign(data,v);projectCombatStyle();refreshUI();render();return snapshot();},
  step(t){for(let i=0;i<Math.round(t/.04);i++)update(.04);refreshUI();render();return snapshot();},
  side(s){data.hudLayout.side=s;applyHudLayout();resize();refreshUI();render();},
  fresh(scene){
   closeDrawer(false);hideOverlay();data=defaults();normalizeProgression();normalizeZone();ensureJobs();
   resetRun();game.activeClockMs=0;game.lastActiveAt={};game.activeHits=0;beginFromIntro(scene);refreshUI();render();return snapshot();
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true,deviceScaleFactor:1});
  p.on('pageerror',e=>{errors.push(e.message);console.log('pageerror',e.message);});p.setDefaultTimeout(7500);
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const call=(key,...args)=>p.evaluate(([key,...args])=>__first[key](...args),[key,...args]),read=()=>call('snapshot');
  const snap=async name=>{if(process.env.FIRST_REVIEW)await p.screenshot({path:path.join(rt.resultsDir,'first-'+name+'.png')});};
  const hint=p.locator('#firstWeaponHint'),dismiss=p.locator('#dismissFirstRefinement'),route=p.locator('.first-refinement-route'),upgrade=p.locator('[data-style-upgrade="melee:weapon"]').first();
  async function check(button){
   const issue=await button.evaluate(el=>{
    const {x,y,width:w,height:h}=el.getBoundingClientRect();
    return h<43.9||w<43.9||x<0||y<0||x+w>innerWidth+1||y+h>innerHeight+1||!el.contains(document.elementFromPoint(x+w/2,y+h/2))||
     [el,...el.children].some(t=>!t.matches('.sr-only')&&t.scrollWidth>t.clientWidth+1&&t.clientWidth)?{id:el.id,class:el.className,x,y,w,h,hw:el.scrollWidth,tw:el.clientWidth,text:el.innerText}:null;
   });
   assert.equal(issue,null,button+' '+JSON.stringify(issue));
  }
  await p.tap('#introDelve');const start=await read();
  assert.deepEqual(start.cost,{bars:8,gold:18});assert.equal(start.gold,45);
  assert.match(await hint.innerText(),/Sword \+1.*0\/8 bars/);
  assert.ok((await hint.innerText()).includes(start.current+' → '+start.next+' DPS'));
  const resize=async(width,height)=>{await p.setViewportSize({width,height});await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));};
  for(const [w,h] of [[320,640],[390,844],[568,320],[844,390],[1280,800]]){
   await resize(w,h);
   for(const side of ['right','left']){
    await call('side',side);await snap(w+'-'+side);await check(hint);await check(dismiss);
    const overlaps=await p.evaluate(()=>{
     const row=document.querySelector('#firstRefinementHint').getBoundingClientRect();
     return ['#idleWarning','.hud-actions','.hud-resources','#dashButton','#autoBattleToggle'].filter(q=>{
      const b=document.querySelector(q).getBoundingClientRect();return Math.min(row.right,b.right)-Math.max(row.left,b.left)>1&&Math.min(row.bottom,b.bottom)-Math.max(row.top,b.top)>1;
     });
    });
    assert.deepEqual(overlaps,[],w+' '+side);
   }
   await hint.tap();await snap(w+'-plan');await check(route);await check(upgrade);
   const tile=route.locator('xpath=ancestor::article');
   assert.equal(await tile.locator('[data-track-goal]').count(),0,'only one guided tracking action');
   for(const control of await tile.locator('.codex-link,.cost-chip').all())await check(control);
   const controls=await tile.evaluate(e=>({
    opacity:getComputedStyle(e).opacity,book:e.querySelector('.codex-link svg').getBoundingClientRect().width,
    cost:e.querySelector('.cost-chip img').getBoundingClientRect().width,
    amount:parseFloat(getComputedStyle(e.querySelector('.cost-amount')).fontSize)
   }));
   assert.ok(controls.opacity==='1'&&controls.book>=20&&controls.cost>=24&&controls.amount>=12,JSON.stringify(controls));
   const overflow=await p.locator('#consolidatedSkills article:is(.compact-recipe,.compact-armor) button').evaluateAll(buttons=>buttons.filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>b.innerText));
   assert.deepEqual(overflow,[],w+'px recipe controls');
   assert.match(await route.innerText(),/Track \+1.*8 bars.*18 Gold/s);
   assert.match(await route.getAttribute('aria-label'),/Track \+1 and open Mining/);
   assert.match(await route.innerText(),/Mine ×8 → Smith ×8.*36s/);
   assert.equal((await read()).goal,start.goal);await p.tap('#drawerClose');
  }
  await resize(390,844);await call('side','right');
  await call('set',{bars:3,ore:4});assert.match(await hint.innerText(),/3\/8/);
  await hint.tap();assert.match(await route.innerText(),/Mine ×3 → Smith ×5/);await snap('partial');await p.tap('#drawerClose');
  await call('set',{bars:8,ore:0,gold:0});await hint.tap();
  assert.match(await route.innerText(),/Scavenge/);await p.tap('#drawerClose');
  await call('set',{craftGoal:'upgrade:melee:speed'});assert.ok(await hint.isHidden());assert.equal((await read()).goal,'upgrade:melee:speed');
  await call('set',{craftGoal:'',gold:45,bars:8});
  assert.match(await hint.innerText(),/Ready/);await hint.tap();assert.equal(await route.count(),0);await check(upgrade);
  await p.tap('#drawerClose');await call('set',{bars:0});await dismiss.tap();assert.ok(await hint.isHidden());
  const skipped=await read();assert.ok(skipped.dismissed&&!skipped.crafted&&!skipped.goal);
  await p.reload({timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});await p.tap('#introDelve');assert.ok(await hint.isHidden());
  await call('fresh','skills');assert.equal((await read()).scene,'mine');await snap('skills');
  await check(hint);await hint.press('Enter');await route.press('Enter');
  const pinned=await read();assert.equal(pinned.goal,'upgrade:melee:weapon');assert.equal(pinned.scene,'mine');
  assert.equal(pinned.gold,45);assert.equal(pinned.ore+pinned.bars,0);assert.ok(await hint.isHidden());await call('step',0);await snap('pinned');
  assert.match(await p.locator('#trackedNextStep').innerText(),/Mining.*8/);
  const client=await p.context().newCDPSession(p),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  async function hold(seconds){
   const b=await p.locator('#skillHold').boundingBox();await touch('touchStart',[{id:1,x:b.x+b.width/2,y:b.y+b.height/2}]);
   const s=await call('step',seconds);await touch('touchEnd',[]);return s;
  }
  assert.equal((await hold(16.84)).ore,16);
  await p.tap('#trackedNextStep');assert.equal((await read()).scene,'forge');
  const forged=await hold(19.64);assert.equal(forged.bars,8);assert.equal(forged.ore,0);
  await p.tap('#trackedNextStep');assert.equal(await route.count(),0);await check(upgrade);
  assert.equal(await p.locator('article [data-track-goal="upgrade:melee:weapon"][aria-pressed="true"]').count(),1);
  assert.equal((await read()).gold,45);await snap('ready');await upgrade.tap();
  const done=await read();assert.equal(done.gold,27);assert.equal(done.bars,0);assert.equal(done.rank,1);assert.equal(done.current,start.next);
  await p.tap('#drawerClose');await call('step',.2);assert.ok(done.crafted&&!done.goal);assert.ok(await hint.isHidden());
  await call('fresh','delve');await hint.tap();await route.tap();const tapped=await read();
  assert.equal(tapped.goal,'upgrade:melee:weapon');assert.equal(tapped.scene,'mine');
  assert.equal(tapped.gold,45);assert.equal(tapped.ore+tapped.bars,0);
  await call('fresh','delve');await call('set',{unlockedWeapons:['sword','shield'],weaponType:'shield'});
  assert.ok(await hint.isHidden());assert.deepEqual(errors,[]);
  console.log('First refinement passed: 10 HUD layouts, cost, timing, reduced stock, existing pins, dismissal, reload, Skills start, keyboard and paid touch route.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
