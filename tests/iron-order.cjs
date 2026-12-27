/* Exercise the actual scheduler at exact boundaries, through the normal load
   path and on a second tab. No alternate production or recipe implementation. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const tick=ms=>sessionStorage.clock=String(Date.now()+ms),state=()=>({
  rank:data.styles.melee.weapon,bars:data.bars,ore:data.ore,gold:data.gold,logs:data.logs,
  xp:data[DISCIPLINES.blacksmithing.xp],zone:data.zoneMaterials,slots:data.idleJobs,roster:idleRoster(),
  order:data.ironOrder||null,timer:{...data.jobTimers},bank:data.awaySupplies,summary:offlineEarned,stale:!!game.restoringSave,
  goal:data.craftGoal,prior:data.autoWaveRevision||0
 });
 function seed({cleared=4,goal='upgrade:melee:weapon',rank=1,ore=6,bars=0,slots=[],away=false,boost=false}={}){
  localStorage.removeItem(KEY);data=defaults();data.floor=cleared+1;data.cleared=cleared;
  normalizeProgression();normalizeZone();data.idleJobs=slots;ensureJobs();game.waveRevision=0;game.restoringSave=false;
  game.lastJobsAt=Date.now();game.saveTimer=0;data.jobTimers={};data.craftGoal=goal;
  data.styles.melee.weapon=rank;data.gold=285;data.logs=0;data.ore=ore;data.bars=bars;data.zoneMaterials=7;
  if(boost)data.skillBoosts.blacksmithing=1;
  if(away)data.awaySupplies={version:1,active:true,through:Date.now(),leftAt:0,trips:[{floor:1,elapsed:0}]};
  projectCombatStyle();return state();
 }
 function gatherer(key,slots=[key]){
  const id=key==='wood'?'ranged':'magic',material=SKILLS[key].resource,goal='upgrade:'+id+':weapon';
  seed({cleared:slots.length===2?5:1,slots,goal});data.weaponType=STYLE_DEFS[id].weapon;
  data.unlockedWeapons.push(data.weaponType);data.styles[id].weapon=1;projectCombatStyle();
  const needed=goalDetails(goal).cost[material];data[material]=needed;
  return {goal,id,material,needed};
 }
 const start=()=>startIronOrder(data.craftGoal),run=(s,n=1)=>{advanceProduction(s,n);return state()};
 const switchMine=(offer=ironOrderPlan(true))=>!!offer&&startIronOrder(offer.goal,offer);
 const check=(ok,why)=>{if(!ok)throw Error(why+' '+JSON.stringify(state()))};
 function trials(){
  const totals={};
  seed();check(start()&&!start(),'double start');check(!expeditionSlotFree(),'reserved slot');
  check(run(303.99).bars===15,'too early');const completed=run(.01);
  check(completed.bars===16&&completed.ore===0&&!completed.order&&completed.rank===1&&completed.gold===285&&completed.zone===7&&expeditionSlotFree(),'ordinary order');
  check(run(1e9).bars===16,'extra work');totals.order=completed;
  seed({slots:['mine']});run(13*9.6);data.idleJobs=['forge'];const manual=run(16*11.2);
  check(manual.bars===16&&manual.xp===completed.xp&&manual.ore===completed.ore,'manual parity');
  for(const key of ['mine','forge']){seed({slots:[key]});check(!start(),'silently replaced '+key);totals[key]=run(3600);}
  // Converting a normal miner is always explicit. Settle the old job
  // first, credit active work and never grant another batch on completion.
  seed({slots:['mine'],ore:82,cleared:1});const offer=ironOrderPlan(true);
  check(!offer.reason&&offer.left===16&&offer.ore===32&&data.idleJobs[0]==='mine'&&!data.ironOrder,'preview');
  tick(9600);check(switchMine(offer)&&!switchMine(offer)&&data.ore===84&&!data.bars&&data.ironOrder.slot===0,'miner handoff');
  check(run(179.19).bars===15&&run(.01).bars===16&&data.ore===52&&!data.ironOrder,'full stock switch');
  check(run(3500).ore===52&&!data.idleJobs[0]&&data.styles.melee.weapon===1&&data.gold===285&&data.zoneMaterials===7,'no purchase or restart');
  seed({slots:['mine'],ore:0});check(switchMine()&&run(332.79).bars===15&&run(.01).bars===16,'empty stock switch');
  seed({cleared:5,slots:['wood','mine']});check(switchMine()&&data.ironOrder.slot===1,'right seat');
  check(run(600).bars===16&&data.logs>0&&data.idleJobs[0]==='wood'&&data.idleJobs[1]==='','other worker');
  seed({cleared:5,slots:['','mine']});check(switchMine()&&data.ironOrder.slot===1,'second seat with first empty');
  for(const key of ['forge','fletch']){seed({cleared:5,slots:['mine',key]});check(!switchMine()&&data.idleJobs[1]===key,'rival '+key);}
  seed({away:true,slots:['mine']});check(!switchMine(),'expedition in only seat');
  seed({cleared:5,away:true,slots:['mine','']});check(switchMine()&&expeditionSlotFree(),'expedition still fits');
  for(const change of [()=>data.craftGoal='weapon:shield',()=>data.styles.melee.weapon++,()=>data.bars=2,
    ()=>data.bars=16,()=>data.ore=0,()=>data.idleJobs[0]='wood',()=>data.idleJobs.reverse(),()=>game.idleSuspended=true]){
   seed({cleared:5,slots:['mine',''],bars:12});const old=ironOrderPlan(true);change();
   const before=JSON.stringify(state());check(!switchMine(old)&&JSON.stringify(state())===before,'stale offer');game.idleSuspended=false;
  }
  seed({slots:['mine'],ore:82});const beforeWork=ironOrderPlan(true);
  game.lastActiveAt={};game.activeClockMs=5000;check(activeSkill('forge',true)&&switchMine(beforeWork)&&data.ironOrder.left===15,'hand work after preview');
  game.activeClockMs+=5000;check(activeSkill('forge',true)&&run(156.79).bars===15&&run(.01).bars===16&&data.ore===50&&!data.ironOrder,'concurrent hand work');
  seed({slots:['mine'],ore:82});data.stationLevels.blacksmithing=5;data.stationCredits.blacksmithing.ore=.91;
  const discounted=ironOrderPlan(true);check(switchMine(discounted)&&run(500).ore===82-discounted.ore,'discount parity');
  seed({slots:['mine'],ore:0});tick(4800);check(switchMine()&&run(4.8).ore===2,'partial mining retained');
  check(setIdleJob(0,'')&&!data.ironOrder&&!run(600).bars&&data.ore===2&&!data.idleJobs[0],'switch stopped');
  for(const key of ['wood','ward']){
   const {goal,id,material,needed}=gatherer(key),offer=ironOrderPlan(true);
   check(offer?.replacing===key&&!offer.reason&&!start()&&idleRoster()[0]===key,'gatherer preview');
   data[material]--;
   check(!ironOrderPlan(true)&&!startIronOrder(goal,offer)&&idleRoster()[0]===key,'material still needed');
   data[material]=1e12+1;check(!ironOrderPlan(true),'invalid material stock');
   data[material]=needed;data.idleJobs[0]='mine';
   check(!startIronOrder(goal,offer)&&idleRoster()[0]==='mine','job changed before accepting');
   data.idleJobs[0]=key;tick(14400);
   check(startIronOrder(goal,offer)&&!startIronOrder(goal,offer)&&data[material]===needed+2,'gathering time settled');
   const done=run(3600);
   check(!done.order&&!done.slots[0]&&done.bars===16&&data[material]===needed+2&&data.styles[id].weapon===1&&done.gold===285&&done.zone===7,'finite gatherer switch');
   check(setIdleJob(0,key)&&run(4.8).slots[0]===key&&data[material]===needed+4,'partial gather timer retained');
   gatherer(key,[key,'']);check(!ironOrderPlan(true)&&start()&&data.ironOrder.slot===1&&idleRoster()[0]===key,'prefer empty seat');
   gatherer(key,[key,'mine']);check(ironOrderPlan(true).replacing==='mine','miner takes precedence');
   gatherer(key,[key,'forge']);check(!ironOrderPlan(true)&&!start(),'competing Smithing');
   gatherer(key);data.awaySupplies.active=true;check(!startIronOrder(goal,ironOrderPlan(true))&&idleRoster()[0]===key,'expedition reserved');
  }
  gatherer('wood');data.stationLevels.woodworking=5;data.stationCredits.woodworking.logs=.9;data.logs=7;
  check(ironOrderPlan(true)?.replacing==='wood','current station discount');
  seed({slots:['wood']});data.logs=100;check(!ironOrderPlan(true)&&!start(),'unrelated to melee');
  gatherer('wood',['ward','wood']);data.craftGoal='armor:ranged_1';data.cloth=data.logs=20;
  check(!ironOrderPlan(true)&&!start(),'no arbitrary choice between workers');
  data.cloth=0;const matched=ironOrderPlan(true);
  check(matched?.slot===1&&matched.replacing==='wood'&&startIronOrder(data.craftGoal,matched)&&run(900).slots[0]==='ward'&&data.cloth>0,'keep needed worker');
  seed({ore:0});check(start()&&run(332.79).bars===15&&run(.01).bars===16,'empty stock');
  seed({bars:15});check(start()&&run(11.2).bars===16&&data.ore===4,'spare ore');
  seed({bars:16});check(!start(),'complete recipe');
  seed({boost:true,ore:2,bars:15});check(start()&&run(11.2).bars===17&&!data.ironOrder,'whole bonus batch');
  seed({ore:1e12});check(start()&&run(10000).ore===1e12-32,'full ore');
  seed({ore:1e12+1});check(!start(),'invalid inventory');
  seed({bars:1e12});check(!start(),'full bars');
  seed({cleared:0});check(!start(),'locked slot');
  seed({cleared:5,slots:['','fletch']});check(!start(),'bar conflict');
  seed({cleared:5,slots:['steelSmelt','']});check(!start(),'ore conflict');
  seed({cleared:5,slots:['wood','']});check(start()&&data.ironOrder.slot===1,'second slot');
  check(!setIdleJob(0,'forge')&&!setIdleJob(0,'mine')&&!setIdleJob(0,'fletch'),'collision');
  const both=run(1e9);seed({cleared:5,slots:['wood','']});const wood=run(28800);
  check(both.logs===wood.logs&&both.bars===16&&both.slots[0]==='wood','eight-hour cap');
  seed({away:true});check(!start(),'expedition occupied');
  seed({cleared:5,away:true});check(start()&&expeditionSlotFree()&&!setIdleJob(1,'wood'),'reserved expedition');
  seed();check(start(),'cancel');run(4);setIdleJob(0,'');check(!data.ironOrder&&run(900).bars===0,'cancelled');
  check(start()&&run(7.2).bars===1,'preserved timer');
  data.craftGoal='weapon:shield';save();check(!data.ironOrder&&run(1e6).bars===1,'changed recipe');
  seed();start();data.styles.melee.weapon++;save();check(!data.ironOrder,'changed rank');
  seed();start();data.craftGoal='';save();check(!data.ironOrder,'untracked');
  seed();start();data.bars=16;check(!run(1).order&&data.ore===6,'active completion');
  seed({bars:15,ore:0});start();run(9.6);data.ore=0;check(!run(300).order&&data.bars===15&&data.ore===0,'bounded ore');
  seed({bars:10});start();data.bars=0;check(run(3600).bars===6,'bounded bars');
  seed({bars:11});start();data.bars=14;run(1);data.bars=10;check(run(3600).bars===12,'credit active work');
  seed({bars:15});start();run(5.6);data.tools.pickaxe=true;check(run(2.79,2).bars===15&&run(.01,2).bars===16,'speed change');
  seed();data.stationLevels.blacksmithing=5;data.stationCredits.blacksmithing.bars=.99;data.stationCredits.blacksmithing.ore=.9;
  const price=styleUpgradeCost('melee','weapon').bars;check(start()&&run(1000).bars===price&&data.stationSaved.blacksmithing>0,'station conservation');
  seed();start();data.stationLevels.blacksmithing=5;data.stationCredits.blacksmithing.bars=.99;check(run(1000).bars===price,'cost decrease');
  seed({goal:'weapon:shield'});check(start()&&run(120).bars===5&&!data.unlockedWeapons.includes('shield'),'shield');
  seed({goal:'weapon:shield'});start();data.unlockedWeapons.push('shield');check(!run(90).order&&!data.bars,'crafted externally');
  for(const goal of ['upgrade:__proto__:weapon','weapon:constructor','tool:toString','upgrade:melee:bad','upgrade:melee:weapon:x','',null]){seed({goal});check(!start(),'invalid recipe');}
  for(const corrupt of [{version:2},{slot:2},{left:999},{left:1.3},{minesLeft:-1},{through:0},{goal:'tool:pickaxe'},{rank:0}]){
   seed();start();Object.assign(data.ironOrder,corrupt);normalizeIronOrder();check(!run(3600).order&&!data.bars,'invalid order');
  }
  seed();start();data.idleJobs[0]='wood';normalizeIronOrder();check(!run(120).order&&data.logs>0&&!data.bars,'ordinary job wins');
  seed();start();data.jobTimers={mine:-5,forge:Infinity};normalizeIronOrder();check(run(11.19).bars===0,'corrupt timer');
  seed();start();data.ironOrder.through+=1e9;normalizeIronOrder();
  check(data.ironOrder.through===data.savedAt,'imported clock');tick(11200);settleIdleTime();check(data.bars===1,'import resume');
  seed();tick(900000);start();settleIdleTime();check(data.bars===0,'banked start');
  tick(6000);settleIdleTime();tick(-60000);settleIdleTime();tick(60000);settleIdleTime();check(data.bars===0,'rollback');
  tick(5200);settleIdleTime();check(data.bars===1,'clock catchup');
  seed();const setItem=Storage.prototype.setItem;
  try{Storage.prototype.setItem=function(){throw Error('storage full')};check(!start()&&!data.ironOrder,'storage failure');
   data.idleJobs[0]='mine';check(!switchMine()&&!data.ironOrder&&data.idleJobs[0]==='mine'&&!data.idleFirstAssigned,'failed switch keeps miner');
   const {goal}=gatherer('wood');check(!startIronOrder(goal,ironOrderPlan(true))&&idleRoster()[0]==='wood'&&!data.ironOrder,'failed switch keeps gatherer');}
  finally{Storage.prototype.setItem=setItem;}
  return totals;
 }
 window.__iron={state,trials,start,switchMine,setupMiner(){seed({slots:['mine'],ore:82});return save()},seed,run,tick,save,offline(ms){sessionStorage.next=String(Date.now()+ms)},prepare(opts){seed(opts);check(start(),'prepare');return state();},
  startGathererOrder(key){const {goal}=gatherer(key);return startIronOrder(goal,ironOrderPlan(true));},
  raw(){return JSON.parse(localStorage.getItem(KEY))},settle(){settleIdleTime();return state()},
  untrack(){trackGoal(data.craftGoal);return state()},
  away(ms){
   for(const hidden of [true,false]){
    Object.defineProperty(document,'hidden',{configurable:true,value:hidden});
    document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event(hidden?'pagehide':'pageshow'));
    if(hidden)tick(ms);
   }
   settleIdleTime();return state();
  }};
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(html.includes(seam));rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const ctx=await rt.browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  await ctx.addInitScript(()=>{sessionStorage.clock=sessionStorage.next||sessionStorage.clock||String(Date.now());delete sessionStorage.next;Date.now=()=>Number(sessionStorage.clock);});
  function bind(p){p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.text().includes('Save not available'))errors.push(m.text())});
   return (key,...args)=>p.evaluate(([key,...args])=>__iron[key](...args),[key,...args]);}
  const p=await ctx.newPage(),call=bind(p);await p.goto(rt.baseURL,{timeout:120000});
  const t=await call('trials');assert.equal(t.mine.ore,756);assert.equal(t.forge.bars,3);
  await call('prepare',{});const raw=await call('raw');assert.deepEqual(raw.idleJobs,['']);assert.ok(raw.autoWaveRevision>0);
  await call('offline',28801e3);await p.reload({timeout:120000});const open=await call('state');
  assert.equal(open.bars,16);assert.equal(open.rank,1);assert.equal(open.order,null);assert.equal(open.gold,285);
  assert.ok(open.summary.resources.some(r=>r.quantity===16&&r.name.includes('Bar')));
  await call('prepare',{goal:'weapon:shield'});await call('offline',11200);await p.reload({timeout:120000});
  assert.equal((await call('state')).bars,1);await call('tick',500000);assert.equal((await call('settle')).bars,5);
  await call('prepare',{cleared:5,away:true});const away=await call('away',1800000);
  assert.equal(away.bars,16);assert.equal(away.bank.trips.length,0);assert.equal(away.zone,8);
  const twice=await call('away',1800000);assert.equal(twice.bars,16);assert.equal(twice.zone,8);
  assert.ok(await call('setupMiner'));const stale=await ctx.newPage(),staleCall=bind(stale);await stale.goto(rt.baseURL,{timeout:120000});
  assert.ok(await call('switchMine'));await stale.waitForFunction(()=>__iron.state().stale);
  assert.equal(await staleCall('switchMine'),false);assert.equal(await staleCall('save'),false);await stale.close();
  const switched=await call('raw');assert.deepEqual(switched.idleJobs,['']);assert.equal(switched.ironOrder.slot,0);
  await call('offline',5600);await p.reload({timeout:120000});assert.equal((await call('state')).bars,0);
  await call('tick',5600);assert.equal((await call('settle')).bars,1);
  await call('tick',900000);const done=await call('settle');assert.deepEqual([done.order,done.ore,done.bars,done.rank,done.gold],[null,50,16,1,285]);
  for(const [key,style,item,amount] of [['wood','ranged','logs',8],['ward','magic','cloth',12]]){
   assert.ok(await call('startGathererOrder',key));
   await call('offline',11200);await p.reload({timeout:120000});
   const partial=await call('raw');assert.equal(partial.bars,1);assert.deepEqual(partial.idleJobs,['']);
   const finished=await call('away',28801e3);
   assert.equal(finished.order,null);assert.equal(finished.bars,16);assert.deepEqual(finished.roster,['']);
   const saved=await call('raw');assert.equal(saved[item],amount);assert.equal(saved.styles[style].weapon,1);assert.equal(saved.gold,285);
   await call('offline',7200e3);await p.reload({timeout:120000});
   const reloaded=await call('raw');assert.equal(reloaded.bars,16);assert.equal(reloaded[item],amount);assert.equal(reloaded.ironOrder,null);
  }
  await call('prepare',{});const other=await ctx.newPage(),second=bind(other);await other.goto(rt.baseURL,{timeout:120000});
  await call('untrack');await other.waitForFunction(()=>__iron.state().stale);
  assert.equal(await second('save'),false);assert.equal((await call('raw')).ironOrder,null);
  assert.deepEqual(errors,[]);console.log('Iron order passed: 16 bars in 304s, explicit miner switch, shared work, no purchase, save/reload, away, stale tabs.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
