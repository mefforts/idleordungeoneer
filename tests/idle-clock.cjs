// Controlled wall time, genuine game jobs, storage, lifecycle listeners and
// second tabs. No frame is allowed between a resume and its first interaction.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
const HALF_HOUR=1800000,HOUR=3600000;
function fixture(){
 const tick=ms=>sessionStorage.at=String(Date.now()+ms);
 function state(){
  const disk=JSON.parse(localStorage.getItem(KEY)||'{}');
  return {ore:data.ore,bars:data.bars,logs:data.logs,arrows:data.arrows,runes:data.runes,xp:data.blacksmithXp,
   money:data.gold,level:disciplineLevel('blacksmithing'),material:data.zoneMaterials,roster:idleRoster(),timer:data.jobTimers,
   summary:offlineEarned,active:!!data.ironOrder,trip:data.awaySupplies.trips.length,revision:data.autoWaveRevision||0,
   persisted:{ore:disk.ore,bars:disk.bars,logs:disk.logs,at:disk.savedAt},now:Date.now(),stale:!!game.restoringSave};
 }
 function seed({jobs=['mine'],clear=1,auto=false,bank=false,order=false,double=false,goods={}}={}){
  closeDrawer(false);hideOverlay(true);resetArenaTouch(true);localStorage.removeItem(KEY);offlineEarned=null;
  data=defaults();Object.assign(data,{combatView3D:false,autoBattle:auto,cleared:clear,floor:clear+1,onboardingDone:true,tutorialSeen:true,...goods});
  normalizeProgression();normalizeZone();ensureJobs();resetRun();
  Object.assign(game,{waveRevision:0,keys:{},autoManualUntil:0,restoringSave:false,lastJobsAt:Date.now(),saveTimer:0});
  if(bank)data.awaySupplies={version:1,active:true,through:Date.now(),leftAt:0,trips:[{floor:1,elapsed:0}]};
  if(double&&!buyTimeUpgrade('skilling'))throw Error('No earned speed point');
  if(order){
   data.craftGoal='upgrade:melee:weapon';data.styles.melee.weapon=1;data.ore=6;
   if(!startIronOrder(data.craftGoal))throw Error('Order not started');
  }
  for(const [i,key] of jobs.entries())if(!setIdleJob(i,key))throw Error('Job not assigned');
  save();return state();
 }
 function events(...steps){
  for(const step of steps){
   if(typeof step==='number'){tick(step);continue;}
   if(step==='frame'){settleIdleTime();continue;}
   if(step==='save'){save();continue;}
   if(step==='hide'||step==='show'){
    Object.defineProperty(document,'hidden',{configurable:true,value:step==='hide'});
    document.dispatchEvent(new Event('visibilitychange'));
   }else window.dispatchEvent(new Event(step));
  }
  return state();
 }
 window.idleClock={state,events,seed,save,
  reassign(key,ms=0){tick(ms);setIdleJob(0,key);return state()},
  cold(ms){sessionStorage.next=String(Date.now()+ms)},
  legacy(){const prior=JSON.parse(localStorage.getItem(KEY));delete prior.autoWaveRevision;sessionStorage.old=JSON.stringify([KEY,prior])},
  missStorage(){window.addEventListener('storage',e=>e.stopImmediatePropagation(),true)}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const ctx=await rt.browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  await ctx.addInitScript(()=>{
   sessionStorage.at=sessionStorage.next||sessionStorage.at||'1764500000000';delete sessionStorage.next;
   Date.now=()=>Number(sessionStorage.at);
   if(sessionStorage.old){const [key,prior]=JSON.parse(sessionStorage.old);localStorage.setItem(key,JSON.stringify(prior));delete sessionStorage.old}
  });
  async function open(now){
   const p=await ctx.newPage();if(now)await p.addInitScript(at=>{sessionStorage.at=String(at)},now);
   p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.text().includes('Save not available'))errors.push(m.text())});
   await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve');
   const call=(k,...v)=>p.evaluate(([k,...args])=>idleClock[k](...args),[k,...v]);
   return {p,call};
  }
  const {p,call}=await open(),events=(...steps)=>call('events',...steps),seed=opts=>call('seed',opts);
  const cold=async ms=>{await call('cold',ms);await p.reload({timeout:120000});await p.waitForSelector('#introDelve');return call('state')};
  const partial=(n,want)=>assert.ok(Math.abs(n-want)<1e-6,JSON.stringify({n,want}));
  // A suspended frame cannot advance the cap, and event permutations must
  // retain the first timestamp until the tab actually becomes visible.
  for(const [out,back] of [
   [['hide'],['show']],[['pagehide'],['pageshow']],
   [['hide','pagehide'],['show','pageshow']],[['pagehide','hide'],['pageshow','show']],
   [['hide','hide','pagehide'],['pageshow','pageshow','show','show']]
  ]){
   const start=await seed();
   const pending=await events(...out,HALF_HOUR,'frame','pagehide','save');
   assert.equal(pending.ore,0);assert.equal(pending.persisted.at,start.now);
   const result=await events(...back);assert.equal(result.ore,374);assert.equal(result.persisted.ore,374);
   partial(result.timer.mine,4.8);assert.equal(result.level,9);
   assert.equal((await events('show','pageshow','frame')).ore,374);
  }
  await seed();await events('hide',HALF_HOUR,'show');
  const swap=await call('reassign','wood');assert.equal(swap.ore,374);assert.equal(swap.logs,0);
  assert.equal((await events(9600,'frame')).logs,2);
  assert.equal((await call('reassign','',9600)).logs,4);
  assert.equal((await call('reassign','mine',HOUR)).ore,374);
  assert.equal((await events(4800,'frame')).ore,376);
  await seed({jobs:[]});assert.equal((await call('reassign','mine',HALF_HOUR)).ore,0);
  assert.equal((await call('reassign','wood',9600)).ore,2);

  // Delayed pagehide followed by a process restart. The first title must
  // persist the reward before a second cold launch or opening another tab.
  const before=await seed({auto:true});await events('hide',HALF_HOUR,'pagehide');
  const paid=await cold(0);assert.equal(paid.ore,374);assert.equal(paid.persisted.ore,374);
  assert.equal(paid.persisted.at,before.now+HALF_HOUR);assert.equal(paid.summary.seconds,1800);
  const once=await cold(0);assert.equal(once.ore,374);assert.equal(once.summary,null);
  assert.equal((await cold(4800)).ore,376);
  await seed();await call('legacy');const short=await cold(6000);partial(short.timer.mine,6);
  assert.equal((await cold(3600)).ore,2);
  await seed();const stamp=await events(4800,'frame','save');
  const back=await events(-HOUR,'frame','save');assert.equal(back.persisted.at,stamp.now);
  await cold(0);assert.equal((await events(HOUR,'frame')).ore,0);
  assert.equal((await events(4800,'frame')).ore,2);

  await seed();const capped=await events('pagehide',5*HOUR,'frame',5*HOUR,'frame','pageshow');
  assert.equal(capped.ore,6000);assert.equal((await events('pageshow','frame')).ore,6000);
  await seed({clear:5,double:true});const fast=await cold(10*HOUR);
  assert.equal(fast.ore,12000);assert.equal(fast.summary.seconds,28800);
  await seed({clear:5,jobs:['mine','forge']});const both=await cold(2*HOUR);
  assert.equal(both.bars,642);assert.equal(both.ore,216);
  await seed({jobs:['fletch'],goods:{logs:2,bars:1}});const arrows=await cold(60000);
  assert.equal(arrows.arrows,8);assert.deepEqual(arrows.summary.resources.map(r=>r.quantity),[8]);
  await seed({jobs:['rune'],goods:{cloth:2,scraps:2}});const runes=await cold(60000);
  assert.equal(runes.runes,6);assert.deepEqual(runes.summary.resources.map(r=>r.quantity),[6]);

  await seed({bank:true});const busy=await events('hide',HALF_HOUR,'pagehide','show');
  assert.equal(busy.ore,374);assert.equal(busy.trip,1);assert.equal(busy.material,0);
  await call('reassign','');const trip=await events('pagehide',HALF_HOUR,'pageshow');
  assert.equal(trip.material,1);assert.equal(trip.trip,0);assert.equal(trip.ore,374);
  await seed({clear:5,order:true,bank:true,jobs:[]});
  const finished=await cold(HALF_HOUR);
  assert.equal(finished.material,1);assert.equal(finished.bars,16);assert.equal(finished.ore,0);
  assert.equal(finished.active,false);assert.deepEqual(finished.roster,['','']);
  assert.equal((await cold(HALF_HOUR)).bars,16);

  // Sleep through the storage event. A second tab takes the receipt and
  // changes the job. Neither stale visibility nor pagehide may overwrite it.
  const from=await seed();assert.ok(from.revision>0);await call('missStorage');
  await events('hide',HALF_HOUR);const other=await open(from.now+HALF_HOUR);
  const next=await other.call('reassign','wood');assert.equal(next.ore,374);
  const stale=await events('show','pageshow','pagehide');
  assert.ok(stale.stale);assert.equal(stale.ore,0);assert.equal(await call('save'),false);
  assert.equal((await other.call('events',9600,'frame','save')).persisted.logs,2);
  await other.p.close();assert.deepEqual(errors,[]);
  console.log('Idle clock passed lifecycle permutations, swaps, cold and stale tabs, caps, speed, short reconnects, rollback, receipts, slots and finite orders.');
 }finally{if(errors.length)console.error(errors.slice(0,3));await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1;});
