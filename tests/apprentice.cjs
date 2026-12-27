// Check finite shifts against the game's production loop, clock, storage
// and real reloads. The page uses the normal save format and import path.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const tick=ms=>sessionStorage.clock=String(Date.now()+ms),state=()=>({
  ore:data.ore,bars:data.bars,logs:data.logs,gold:data.gold,xp:data.blacksmithXp,roster:idleRoster(),slots:data.idleJobs,
  shift:data.apprentice?.shift,ready:data.apprentice?.ready,summary:offlineEarned,stale:!!game.restoringSave,clock:data.jobTimers
 });
 function seed(extra={}){
  localStorage.removeItem(KEY);data=Object.assign(defaults(),extra);
  normalizeProgression();normalizeZone();ensureJobs();
  Object.assign(game,{restoringSave:false,waveRevision:0,saveTimer:0,lastJobsAt:Date.now(),lastActiveAt:{},activeClockMs:0});
 }
 const check=(ok,why)=>{if(!ok)throw Error(why+' '+JSON.stringify(state()))};
 const start=(key='mine')=>assignIdleSkill(key),run=(seconds,speed=1)=>{advanceProduction(seconds,speed);return state()};
 const practice=(key='mine')=>{game.activeClockMs+=5000;return activeSkill(key)};
 const pause=()=>stopApprentice();
 function trials(){
  seed();check(!start()&&!setIdleJob(0,'mine')&&!idleSlotsUnlocked(),'no practice');
  check(!practice('forge')&&!start('forge'),'no free smelt');
  produce('mine');check(!start(),'idle production is not practice');
  seed();practice();check(run(4000).ore===2&&!data.idleFirstAssigned&&!data.autoWaveRevision,'declined');
  check(start()&&!assignApprentice('mine')&&!start('wood')&&!setIdleJob(0,'forge'),'single shift');
  check(run(38.39).ore===8&&run(.01).ore===10&&!data.apprentice.shift,'first shift');
  check(!start()&&run(28800).ore===10&&data.blacksmithXp===45,'no self-renewal');
  check(practice('forge')&&start('forge')&&data.apprentice.shift.left===4,'only stocked ore');
  data.ore+=10;check(run(3000).bars===5&&data.ore===10&&data.gold===45,'new inputs do not expand');
  for(const key of ['mine','wood','ward','forge','fletch','rune']){
   seed({ore:50,cloth:50,logs:50,bars:50,scraps:50});
   check(practice(key)&&start(key),'cannot start '+key);
   const sk=SKILLS[key],before=data[sk.resource],amount=skillYield(key);
   run(28801);check(data[sk.resource]===before+4*amount&&data.gold===45&&!data.apprentice.shift,'limit '+key);
  }
  seed();practice('scavenge');const gold=data.gold;check(!start('scavenge')&&!start('polish')&&!start('silverMine')&&run(1e6).gold===gold,'scavenging');
  seed();practice();practice('wood');check(start()&&run(3).ore===2&&pause()&&!start(),'cancel');
  check(start('wood')&&run(60).logs===10&&data.ore===2,'banked lesson');
  practice();check(start()&&run(6.59).ore===4&&run(.01).ore===6,'resume fractional work');
  for(let i=0;i<20;i++){pause();check(!start(),'toggle replenished');}
  seed({ore:10});practice('forge');start('forge');data.ore=3;
  check(run(11.2).bars===2&&data.ore===1&&!data.apprentice.shift,'running out');
  data.ore+=10;check(run(9999).bars===2,'no automatic restart');
  seed();practice();start();practice();check(data.apprentice.shift.left===4,'manual cannot refill');
  check(run(1e6).ore===12&&start()&&data.apprentice.shift.left===8,'new earned shift');
  seed({craftGoal:'upgrade:melee:weapon'});for(let i=0;i<8;i++)practice();
  check(practice('forge')&&start('forge')&&data.apprentice.shift.left===7,'tracked stock');
  check(run(78.39).bars===7&&run(.01).bars===8&&data.ore===0&&data.gold===45&&data.styles.melee.weapon===0,'no purchase');
  seed({craftGoal:'upgrade:melee:weapon'});for(let i=0;i<6;i++)practice();
  check(start()&&data.apprentice.shift.left===2,'tracked shortfall');
  practice();check(run(9600).ore===16,'manual credit');
  seed({craftGoal:'upgrade:melee:weapon'});practice();start();data.craftGoal='';save();
  check(!data.apprentice.shift&&run(1e6).ore===2,'goal lost');
  seed({ore:20});practice('forge');start('forge');run(5.6);data.tools.pickaxe=true;
  check(run(2.79,2).bars===1&&run(.01,2).bars===2,'speed');
  seed({ore:15});data.stationLevels.blacksmithing=5;data.stationCredits.blacksmithing.ore=.85;practice('forge');
  check(start('forge')&&run(120).bars===5&&data.stationSaved.blacksmithing>0,'conservation');
  seed();practice();start();data.cleared=1;data.floor=2;ensureJobs();data.craftGoal='upgrade:melee:weapon';
  check(!expeditionSlotFree()&&!startIronOrder(data.craftGoal)&&!start('wood')&&!setIdleJob(0,'scavenge'),'first clear stayed bounded');
  check(run(28800).ore===10&&expeditionSlotFree()&&start('wood')&&run(96).logs===20,'permanent slot');
  seed();practice();start();data.cleared=1;ensureJobs();
  check(setIdleJob(0,'')&&setIdleJob(0,'mine')&&run(96).ore===22,'explicit reassignment');
  seed();practice();start();tick(-100000);settleIdleTime();tick(101000);settleIdleTime();
  check(data.ore===2&&Math.abs(data.jobTimers.mine-1)<1e-6,'clock rollback');
  seed();practice();start();data.ore=1e12-1;check(run(99).ore===1e12-1&&!data.apprentice.shift,'storage cap');
  for(const patch of [{left:5},{left:1.1},{through:0},{cost:[]},{key:'constructor'},{key:'scavenge'},{key:'wood'},{goal:42},{target:1e14}]){
   seed();practice();start();Object.assign(data.apprentice.shift,patch);normalizeApprentice();
   check(!data.apprentice?.shift&&run(1e9).ore===2&&data.gold===45,'malformed shift '+JSON.stringify(patch));
  }
  for(const bad of [true,[],{version:2,ready:['mine']},{version:1,ready:['mine','constructor','scavenge']}]){seed({apprentice:bad});check(!start()&&!data.apprentice,'bad lesson');}
  seed({blacksmithXp:80,miningXp:80});check(!start(),'no legacy grant');practice();
  const setItem=Storage.prototype.setItem;
  try{Storage.prototype.setItem=function(){throw Error('full')};check(!start()&&data.apprentice.ready.includes('mine')&&!data.apprentice.shift,'write failure');}
  finally{Storage.prototype.setItem=setItem;}
 }
 window.study={state,trials,save,pause,start,prepare(){seed();practice();check(start(),'ready');return state()},
  raw(){return JSON.parse(localStorage.getItem(KEY))},offline(ms){sessionStorage.next=String(Date.now()+ms)},
  advance(ms){tick(ms);settleIdleTime();return state()},away(ms){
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
  assert.ok(html.includes(seam));rt.serveHTML(html.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const ctx=await rt.browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  await ctx.addInitScript(()=>{sessionStorage.clock=sessionStorage.next||sessionStorage.clock||String(Date.now());delete sessionStorage.next;Date.now=()=>Number(sessionStorage.clock);});
  function bind(p){p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.text().includes('Save not available'))errors.push(m.text())});
   return (key,...args)=>p.evaluate(([key,...args])=>study[key](...args),[key,...args]);}
  const p=await ctx.newPage(),call=bind(p);await p.goto(rt.baseURL,{timeout:120000});
  await call('trials');await call('prepare');const raw=await call('raw');assert.deepEqual(raw.idleJobs,[]);assert.ok(raw.autoWaveRevision>0);
  await call('advance',4000);await call('save');
  await call('offline',5700);await p.reload();const one=await call('state');assert.equal(one.ore,4);assert.equal(one.shift.left,3);
  assert.equal((await call('advance',9500)).ore,6);await call('save');
  await call('offline',28801e3);await p.reload();const open=await call('state');
  assert.equal(open.ore,10);assert.equal(open.gold,45);assert.ok(!open.shift);
  assert.ok(open.summary.resources.some(r=>r.quantity===4&&r.name.includes('Ore')));
  await call('prepare');assert.equal((await call('away',19200)).ore,6);assert.equal((await call('away',1800000)).ore,10);
  await call('prepare');const other=await ctx.newPage(),second=bind(other);await other.goto(rt.baseURL,{timeout:120000});
  await call('pause');await other.waitForFunction(()=>study.state().stale);
  assert.equal(await second('save'),false);assert.ok(!(await call('raw')).apprentice.shift);
  assert.deepEqual(errors,[]);console.log('Apprentice shifts passed: earned lessons, finite input and time, progression, offline, cancel, stale tabs.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
