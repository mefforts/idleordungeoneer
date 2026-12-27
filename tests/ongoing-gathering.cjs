// Exercise both real hand input and deterministic production. No generated
// page hooks are installed outside this browser response.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=42;Math.random=()=>(seed=seed*16807%2147483647)/2147483647;
 const tick=ms=>sessionStorage.clock=String(Date.now()+ms);
 function state(){
  return {ore:data.ore,bars:data.bars,logs:data.logs,cloth:data.cloth,level:disciplineLevel('blacksmithing'),gold:data.gold,
   xp:data.blacksmithXp,slots:idleSlotsUnlocked(),jobs:data.idleJobs,roster:idleRoster(),shift:data.apprentice?.shift,
   ready:data.apprentice?.ready,practiced:data.apprentice?.practiced,summary:offlineEarned,stale:!!game.restoringSave,
   label:$('activeIdleButton').innerText.trim(),line:$('idleWarning').innerText,scene:game.scene,clock:data.jobTimers,paused:game.manualPaused};
 }
 const check=(ok,why)=>{if(!ok)throw Error(why+' '+JSON.stringify(state()))};
 function fresh(overrides={}){
  closeDrawer(false);hideOverlay(true);resetArenaTouch(true);resetSkillHold();localStorage.removeItem(KEY);
  data=Object.assign(defaults(),overrides);normalizeProgression();normalizeZone();ensureJobs();resetRun();
  Object.assign(game,{restoringSave:false,waveRevision:0,saveTimer:0,activeClockMs:0,lastActiveAt:{},lastJobsAt:Date.now(),activeHits:0});
  game.scene='mine';offlineEarned=null;
 }
 function hand(key='mine',n=1){
  for(let i=0;i<n;i++){game.activeClockMs+=5000;check(activeSkill(key,true),'hand '+key)}
 }
 const start=(k='mine')=>assignIdleSkill(k),work=(seconds,speed=1)=>advanceProduction(seconds,speed);
 const goal='upgrade:melee:weapon';
 function checks(){
  fresh();
  check(codexSkillDetails('mine').includes('19.20s at Blacksmithing 3')&&!codexSkillDetails('scavenge').includes('19.20s at'),'Codex');
  hand();check(start(),'first shift');work(38.4);hand();check(start(),'second shift');
  work(57.6);check(idleSkillControl('mine').line.includes('Ongoing unlocked'),'visible unlock');
  work(19.2);check(data.ore===28&&disciplineLevel('blacksmithing')===3&&!data.apprentice.shift,'no automatic start');
  check(start()&&data.apprentice.shift.ongoing,'earned by practice');check(!assignApprentice('mine'),'double assignment');
  work(19.19);check(data.ore===28,'early');work(.01);check(data.ore===30,'first tick');
  work(9.6);stopApprentice();work(100);check(data.ore===30&&start(),'resume');
  work(9.6);check(data.ore===32,'partial progress');
  for(const key of ['mine','wood','ward']){
   fresh();hand(key,12);check(start(key)&&!data.idleJobs.length&&!idleSlotsUnlocked(),'seat '+key);
   work(7200);check(data[SKILLS[key].resource]===774&&data.gold===45,'2h '+key);
   check(!startIronOrder(goal)&&!setIdleJob(0,'scavenge')&&!expeditionSlotFree(),'no extra worker');
   work(9.6,2);check(data[SKILLS[key].resource]===776,'earned time multiplier '+key);
  }
  fresh();hand('mine',40);data.workshopPaths.blacksmithing='industry';check(start(),'Industry');work(3600);
  check(data.ore===500,'Industry scales half idle rate');
  fresh();hand('mine',12);check(start(),'active and idle');hand();work(19.2);
  check(data.ore===28&&data.blacksmithXp===126,'two hands, one idle batch');hand('wood',12);
  check(start('wood')&&idleRoster()[0]==='wood'&&idleRoster().length===1,'switch');work(19.2);
  check(data.ore===28&&data.logs===26,'old job stopped');
  fresh({blacksmithXp:100,miningXp:100});check(!start(),'XP cannot prove practice');hand();check(start(),'new practice');
  for(const key of ['scavenge','silverMine','forge','fletch','rune','polish','__proto__'])check(!gatheringOffer(key),'forbidden '+key);
  fresh({blacksmithXp:100,miningXp:100,apprentice:{version:1,ready:['mine'],shift:null}});
  check(start()&&data.apprentice.shift.ongoing,'legacy lesson');
  data.ore=1e12-2;work(3600);check(data.ore===1e12&&!data.apprentice.shift&&!start(),'stock cap');
  fresh({blacksmithXp:100,miningXp:100,craftGoal:goal});hand();check(start(),'recipe');
  check(data.apprentice.shift.left===7&&!data.apprentice.shift.ongoing,'bounded recipe kept');work(3600);
  check(data.ore===16&&!data.apprentice.shift,'finite cap');
  fresh({blacksmithXp:100,miningXp:100});hand();start();data.craftGoal=goal;save();
  check(data.apprentice.shift.target===16,'goal binds');hand();work(3600);
  check(data.ore===16&&!data.apprentice.shift&&data.gold===45&&!data.bars,'goal completion');
  fresh({blacksmithXp:100,miningXp:100});hand();start();data.craftGoal=goal;save();data.craftGoal='upgrade:melee:speed';save();
  work(500);check(data.ore===2&&!data.apprentice.shift,'goal swap stops');
  fresh({blacksmithXp:100,miningXp:100,ore:42});hand('forge');check(start('forge'),'finite stock');
  work(7200);check(data.bars===9&&data.ore===24&&!data.apprentice.shift,'no ongoing consumer');
  for(const patch of [{ongoing:'true'},{key:'scavenge'},{key:'forge'},{key:'wood'},{key:'constructor'},{target:4},{left:1},{cost:{}},{through:0}]){
   fresh();hand('mine',12);start();Object.assign(data.apprentice.shift,patch);normalizeApprentice();work(14400);
   check(!data.apprentice?.shift&&data.ore===24&&data.gold===45,'malformed '+JSON.stringify(patch));
  }
  fresh();hand('mine',12);start();hand('wood',12);
  const write=Storage.prototype.setItem;
  try{Storage.prototype.setItem=()=>{throw Error('storage full')};check(!start('wood')&&idleRoster()[0]==='mine','failed switch keeps old job')}
  finally{Storage.prototype.setItem=write}
  fresh();hand('mine',12);start();game.status='running';game.phase=6;tick(9600);clearFloor();
  check(data.cleared===1&&data.idleJobs[0]==='mine'&&!data.apprentice?.shift&&data.ore===24,'promoted');
  work(4.8);check(data.ore===26,'preserved half batch');work(9.6);check(data.ore===28,'full speed');
  const saved=data.gold;check(setIdleJob(0,'scavenge'),'first regular job');work(14);check(data.gold===saved+3,'scavenge after clear');
  fresh({blacksmithXp:100,miningXp:100});hand();start();data.craftGoal=goal;save();
  game.status='running';game.phase=6;game.autoBattleDriving=data.autoBattle=true;clearFloor();
  check(!data.idleJobs[0]&&data.apprentice.shift?.target===16,'promotion respects tracked goal');
  work(9.6);check(data.ore===4,'bounded full rate');work(2000);
  check(data.ore===16&&!data.apprentice.shift&&!data.idleJobs[0],'bounded job yields seat');
 }
 function draw(){refreshUI();render();return state()}
 window.gather={state,checks,draw,save,
  bind(){fresh({blacksmithXp:100,miningXp:100});hand();start();data.craftGoal=goal;save()},
  otherGoal(){fresh({craftGoal:goal});hand('wood',12);start('wood');save()},
  hand(key,n){hand(key,n);return draw()},
  frames(n){for(let i=0;i<n;i++){tick(40);update(.04)}return draw()},
  layout(side){data.hudLayout.side=side;applyHudLayout();resize();return draw()},
  next(ms){sessionStorage.next=String(Date.now()+ms)},
  wait(ms){tick(ms);settleIdleTime();return draw()},
  reset(){fresh();game.restoringSave=true}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(source.includes(seam));rt.serveHTML(source.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const ctx=await rt.browser.newContext({viewport:{width:320,height:568},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
  await ctx.addInitScript(()=>{sessionStorage.clock=sessionStorage.next||sessionStorage.clock||String(Date.now());delete sessionStorage.next;Date.now=()=>Number(sessionStorage.clock);});
  async function open(){
   const p=await ctx.newPage();p.setDefaultTimeout(12000);
   p.on('pageerror',e=>{console.error(e.message);errors.push(e.message)});p.on('console',m=>{if(m.text().includes('Save not available'))errors.push(m.text())});
   await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introSkills',{timeout:120000});
   return {p,call:(k,...v)=>p.evaluate(([k,...args])=>gather[k](...args),[k,...v])};
  }
  const {p,call}=await open(),idle=p.locator('#activeIdleButton');
  const shot=async name=>{
   const s=await call('draw');
   if(process.env.GATHER_SHOTS){
    await p.waitForTimeout(380);await call('draw');await p.waitForTimeout(200);
    if(['initial','switch'].includes(name))for(let i=0;i<6;i++){await call('draw');await p.waitForTimeout(110)}
    await p.screenshot({path:path.join(rt.resultsDir,'gather-'+name+'.jpg'),quality:94});
   }
   return s;
  };
  const cold=async ms=>{await call('next',ms);await p.reload({timeout:120000});await p.waitForSelector('#introSkills',{timeout:120000});return call('state')};
  await call('checks');await call('bind');
  const bounded=await cold(3600000);assert.equal(bounded.ore,16);assert.equal(bounded.gold,45);assert.ok(!bounded.shift);
  await call('otherGoal');const otherGoal=await cold(3600000);
  assert.equal(otherGoal.logs,398);assert.ok(otherGoal.shift?.ongoing);assert.equal(otherGoal.ore,0);
  await call('reset');await cold(0);
  await p.tap('#introSkills');const initial=await shot('initial');assert.match(initial.line,/Blacksmithing 1\/3/);
  const hold=await p.locator('#skillHold').boundingBox(),touch=await ctx.newCDPSession(p);
  await touch.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{id:1,x:hold.x+hold.width/2,y:hold.y+hold.height/2}]});
  await call('frames',185);const middle=await shot('progress');assert.match(middle.line,/Blacksmithing 2\/3/);
  await call('frames',477);await touch.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  const unlocked=await shot('unlocked');assert.equal(unlocked.level,3);assert.equal(unlocked.ore,24);
  assert.equal(unlocked.label,'Start idle');assert.ok(!unlocked.shift);
  for(const [width,height,side] of [[320,568,'left'],[480,320,'right'],[760,360,'right'],[390,844,'right'],[1280,720,'left']]){
   await p.setViewportSize({width,height});await p.waitForTimeout(160);await call('layout',side);
   const layout=await idle.evaluate(el=>{
    const b=el.getBoundingClientRect(),w=document.querySelector('#idleWarning'),q=w.getBoundingClientRect();
    return {tap:el.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)),h:b.height,overflow:el.scrollWidth-el.clientWidth,
     x:q.x,right:q.right,lower:q.bottom,clip:w.scrollWidth-w.clientWidth};
   });
   await shot('offer-'+width);assert.ok(layout.tap&&layout.h>=43&&layout.overflow<=1&&layout.x>=0&&layout.right<=width+1&&layout.lower<height&&layout.clip<=1,JSON.stringify({width,layout}));
  }
  await p.setViewportSize({width:320,height:568});await call('layout','right');
  await p.tap('#quickSkills');const card=p.locator('.work-card [data-idle-skill="mine"]').first();
  await card.scrollIntoViewIfNeeded();await shot('card');
  assert.match(await card.innerText(),/Start idle\s+Ongoing · \+2\/19.2s/);assert.ok(await card.evaluate(el=>el.scrollWidth<=el.clientWidth+1&&el.offsetHeight>=44&&parseFloat(getComputedStyle(el).fontSize)>=11));
  await p.tap('#drawerClose');await idle.tap();
  const started=await shot('started');assert.equal(started.label,'Stop');assert.ok(started.shift.ongoing);assert.deepEqual(started.jobs,[]);
  await p.tap('#delveNav');if((await call('state')).paused)await p.tap('#quickPause');
  await p.tap('#autoBattleToggle');const combat=await call('frames',480);assert.equal(combat.ore,26);await shot('delve');
  await p.tap('#quickSkills');await p.tap('[data-workshop-group="woodworking"]');await p.tap('[data-workshop-view="gather"]');await p.tap('[data-enter-activity="wood"]');
  await call('hand','wood',12);const swap=await shot('switch');assert.equal(swap.label,'Switch');assert.match(swap.line,/Replaces Mining/);
  assert.ok(await p.locator('#idleWarning').evaluate(el=>el.offsetHeight<=42));await idle.press('Enter');
  assert.deepEqual((await call('wait',19200)).roster,['wood']);assert.equal((await call('state')).logs,26);
  await p.tap('#quickSkills');const stop=p.locator('[data-stop-idle="0"]');await stop.scrollIntoViewIfNeeded();
  await shot('roster');await stop.tap();assert.ok(!(await call('state')).shift);
  await p.tap('#drawerClose');await idle.tap();await call('save');
  const away=await cold(9*3600000);assert.equal(away.logs,3026);assert.equal(away.ore,26);assert.equal(away.gold,combat.gold);assert.equal(away.summary.seconds,28800);
  await p.tap('.offline-summary summary');await shot('away');
  const once=await cold(0);assert.equal(once.logs,3026);assert.equal(once.summary,null);
  await p.tap('#introSkills');const other=await open();await idle.tap();
  await other.p.waitForSelector('#newerDelveSave');assert.equal(await other.call('save'),false);
  await other.p.close();assert.deepEqual(errors,[]);
  console.log('Ongoing gathering passed hands-on unlock, five layouts, one seat, switching, bounded recipes, 8-hour cap, promotion, malformed and stale saves.');
 }finally{if(errors.length)console.error(errors.slice(0,3));await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
