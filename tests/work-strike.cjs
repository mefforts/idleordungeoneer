/* Real input with deterministic work time. No timing or reward hooks in production. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const wall=Date.now();Date.now=()=>wall;
 let seed=42;Math.random=()=>{seed=seed*16807%2147483647;return seed/2147483647;};
 rollSkillBonusRarity=()=>SKILL_BONUS_RARITIES[0];
 const state=()=>{
  const key=game.scene,b=bonusState(),node=b.nodes[0],buff=skillBuffs(key)[0];
  return {key,hits:game.activeHits,held:game.holdSkill,ore:data.ore,bars:data.bars,xp:data.blacksmithXp,
   primed:b.primed||'',timing:node?.el.dataset.timing,id:node?.id,label:node?.el.getAttribute('aria-label'),
   speed:skillingTimeMultiplier(),buff:buff?.left,elapsed:Math.round(game.activeClockMs-(game.lastActiveAt?.[key]||0)),
   notice:$('skillBonusStatus').textContent,saved:/primed/.test(JSON.stringify(data))};
 };
 window.__strikeTest={
  state,
  fresh(key='mine',rate=1,stock=40){
   closeDrawer();hideOverlay();resetSkillHold();clearSkillBonuses();activeBonusState=null;
   data=defaults();data.floor=6;data.cleared=5;normalizeProgression();normalizeZone();ensureJobs();resetRun();
   game.activeClockMs=game.activeHits=game.holdAccum=game.saveTimer=0;game.lastActiveAt={};game.lastJobsAt=Date.now();
   data.ore=key==='forge'?stock:0;data.bars=0;seed=42;enterActivity(key);
   if(rate===2&&!buyTimeUpgrade('skilling'))throw Error('Missing earned speed');
   refreshUI();render();return state();
  },
  step(seconds){
   const steps=Math.round(seconds*50);for(let i=0;i<steps;i++)update(.02);
   refreshUI();render();return state();
  },
  claim(id){return claimSkillBonus(id);},
  switch(){enterActivity('forge');return state();},
  idle(key,seconds){setIdleJob(0,key);advanceProduction(seconds);setIdleJob(0,'');return state();},
  fail(){return activeSkill('forge');},
  stronger(){grantSkillBuff(game.scene,SKILL_BONUS_RARITIES[3]);refreshUI();return state();},
  layout(){
   const node=bonusState().nodes[0],el=node.el,b=el.getBoundingClientRect(),target=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);
   return {x:b.x,y:b.y,w:b.width,h:b.height,tappable:el.contains(target),animation:getComputedStyle(el).animationName,
    cue:getComputedStyle(el,'::after').content,still:el.hasAttribute('data-still')};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  p.on('pageerror',err=>errors.push(err.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introDelve');
  const call=(key,...args)=>p.evaluate(([key,...args])=>__strikeTest[key](...args),[key,...args]);
  const step=seconds=>call('step',seconds),state=()=>call('state'),fresh=(...args)=>call('fresh',...args);
  const snap=async name=>{if(process.env.STRIKE_REVIEW)await p.screenshot({path:path.join(rt.resultsDir,'strike-'+name+'.png')})};
  const point=async selector=>{const b=await p.locator(selector).first().boundingBox();assert.ok(b,selector);return {id:1,x:b.x+b.width/2,y:b.y+b.height/2};};
  const hit=async selector=>{const q=await point(selector);await p.touchscreen.tap(q.x,q.y);};
  const hold='#skillHold',orb='[data-skill-bonus]';
  const client=await p.context().newCDPSession(p),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});

  // The ordinary early and late rewards both remain available.
  for(const seconds of [1.64,3.24]){
   await fresh();await hit(hold);const before=await step(seconds);assert.notEqual(before.timing,'strike');
   await hit(orb);const after=await state();assert.equal(after.ore,3);assert.equal(after.primed,'');assert.equal(after.buff,6);
   assert.equal(await call('claim',before.id),false);
  }
  await fresh();await hit(hold);const aimed=await step(1.58);assert.equal(aimed.timing,'aim');
  await p.waitForTimeout(260);await snap('aim');
  const open=await step(.58);assert.equal(open.timing,'strike');assert.match(open.label,/Strike now/);
  await snap('mine');await hit(orb);const claimed=await state();
  assert.equal(claimed.ore,3);assert.equal(claimed.primed,'mine');assert.equal(claimed.saved,false);
  assert.match(claimed.notice,/25%/);assert.equal(await call('claim',open.id),false);
  await snap('reward');
  const receipt=await p.locator('.skill-bonus-pop.timed').boundingBox();
  assert.ok(receipt&&receipt.x>=0&&receipt.x+receipt.width<=390&&receipt.y>=0);
  await hit(hold);assert.equal((await state()).primed,'mine','a rejected hit cannot spend the start');
  await step(.24);await hit(hold);const paid=await state();
  assert.equal(paid.ore,5);assert.equal(paid.primed,'');assert.equal(paid.elapsed,600);assert.equal(paid.buff,6);
  await step(1.78);await hit(hold);assert.equal((await state()).ore,5);
  await step(.02);await hit(hold);const early=await state();assert.equal(early.ore,7);assert.equal(early.elapsed,0);
  await step(1.8);await hit(hold);assert.equal((await state()).ore,7,'normal cooldown returns');

  // Keyboard activation gives the same one-cycle head start with paid inputs.
  await fresh('forge');await p.focus(hold);await p.keyboard.press('Enter');await step(2.16);
  await p.focus(orb);await p.keyboard.press('Enter');assert.equal((await state()).primed,'forge');
  assert.equal(await p.evaluate(()=>document.activeElement.id),'skillHold');
  await step(.64);await p.keyboard.press('Space');const made=await state();
  assert.deepEqual([made.ore,made.bars,made.elapsed],[36,2,700]);
  await step(2.1);await p.keyboard.press('Space');const extra=await state();assert.deepEqual([extra.ore,extra.bars,extra.elapsed],[34,3,0]);

  // Hold alone remains productive. Sweeping a live pickup never resets it.
  await fresh('forge');await touch('touchStart',[await point(hold)]);
  await step(2.16);await p.waitForTimeout(250);await snap('forge');await touch('touchMove',[await point(orb)]);
  const swept=await state();assert.equal(swept.held,'forge');assert.equal(swept.primed,'forge');assert.equal(swept.bars,1);
  const continued=await step(2.1);assert.equal(continued.bars,3);assert.equal(continued.ore,34);await touch('touchEnd',[]);
  await fresh('forge');await touch('touchStart',[await point(hold)]);const normal=await step(5.6);await touch('touchEnd',[]);
  assert.deepEqual([normal.bars,normal.ore,normal.primed],[3,34,'']);

  // Independent clocks and stock rules, with hidden, switched and instant cases.
  await fresh('forge');await hit(hold);await step(2.16);await hit(orb);
  const next=await step(4.2);assert.ok(next.id);assert.equal(next.timing,'','a queued strike cannot stack');
  await hit(orb);await hit(hold);assert.equal((await state()).elapsed,700);
  await step(2.1);await hit(hold);assert.equal((await state()).elapsed,0);
  await fresh('forge',1,4);await hit(hold);await step(2.16);await hit(orb);
  const idle=await call('idle','forge',11.2);assert.deepEqual([idle.ore,idle.bars,idle.primed],[0,2,'forge']);
  await step(1);assert.equal(await call('fail'),false);assert.equal((await state()).bars,2);
  await p.evaluate(()=>window.dispatchEvent(new Event('blur')));assert.equal((await state()).primed,'');
  await fresh();await hit(hold);await step(2.16);await hit(orb);assert.equal((await call('switch')).primed,'');
  await fresh();await hit(hold);await step(2.16);await hit(orb);
  await p.evaluate(()=>{Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'));delete document.hidden;});
  assert.equal((await state()).primed,'');
  await fresh('forge');await hit(hold);await step(2.16);assert.equal((await call('stronger')).timing,'');
  await hit(orb);const instant=await state();assert.equal(instant.primed,'');assert.ok(instant.bars>=2);assert.equal(instant.ore,40-2*instant.bars);
  await fresh('wood');await hit(hold);assert.equal((await step(2.16)).timing,'');

  await p.emulateMedia({reducedMotion:'reduce'});
  for(const [width,height] of [[320,568],[390,844],[844,390],[1280,720]]){
   await p.setViewportSize({width,height});await p.waitForTimeout(140);
   const start=await fresh('mine',2);assert.equal(start.speed,2);await hit(hold);
   const timed=await step(2.16);assert.equal(timed.timing,'strike');
   const b=await call('layout');
   assert.ok(b.tappable&&b.still&&b.animation==='none'&&b.cue.includes('Strike')&&b.w>=44&&b.h>=44&&b.x>=0&&b.y>=0&&b.x+b.w<=width+1&&b.y+b.h<=height+1,JSON.stringify(b));
   await snap('still-'+width);
  }
  assert.deepEqual(errors,[]);console.log('Timed outcrop and forge pickups, keyboard, drag, taps, uninterrupted holding, ingredients, idle clocks and four reduced-motion layouts passed.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
