/* A fresh save and a forged sword each face the same five enemy sequences.
   Drive the real update loop with fixed deltas, independent of render speed. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const reseed=seed=>{Math.random=()=>{seed=seed*16807%2147483647;return seed/2147483647;};};
 window.__openingPace=()=>{
  let clock=0;
  Object.defineProperty(performance,'now',{value:()=>clock,configurable:true});
  Date.now=()=>1700000100000+clock;
  // Always run after the ordinary tests. Suppress redraws and optional
  // work bonuses, keeping the real clocks, inputs, attacks and scheduler.
  refreshUI=refreshProgressionGuide=tickSkillBonuses=()=>{};
  closeDrawer(false);hideOverlay();resetSkillHold();clearSkillBonuses();
  data=defaults();normalizeProgression();normalizeZone();ensureJobs();resetRun();
  Object.assign(game,{activeClockMs:0,lastActiveAt:{},lastJobsAt:Date.now(),keys:{},autoManualUntil:0});
  reseed(42);beginFromIntro('skills');
  const tick=()=>{clock+=40;update(.04)};
  const goal='upgrade:melee:weapon',cost=styleUpgradeCost('melee','weapon');
  data.craftGoal=goal;
  for(const task of preparationPlan(goal).steps){
   const key=task.activity;
   if(!enterActivity(key))throw Error('Cannot start '+key);
   for(let i=0;i<38;i++)tick();
   game.holdSkill=key;game.holdAccum=0;
   const target=data[task.resource]+task.amount;
   if(!activeSkill(key))throw Error('First hold failed');
   while(data[task.resource]<target&&clock<60000)tick();
   resetSkillHold();
  }
  const held=[data.ore,data.bars,data.gold,clock];
  if(!craftStyleUpgrade('melee','weapon'))throw Error('Missing earned upgrade');
  const bought=[data.styles.melee.weapon,data.bars,data.gold,gatheringOffer('mine')];
  game.manualPaused=game.menuPaused=false;setScene('combat',false);
  data.autoBattle=true;
  const controls=[];
  function steer(held,frames){
   if(held)autoBattleInput();
   game.joystick.pointer=held?1:null;game.joystick.x=held?1:0;game.joystick.y=0;
   for(let i=0;i<frames;i++)tick();
   controls.push([game.autoBattleDriving,delvingTimeMultiplier(),encounterMobCap()]);
  }
  steer(true,4);steer(false,7);steer(false,1);
  const peak=[0,0,0],limits=[1,2,3],total=game.phaseTarget;
  while(game.phase===0&&clock<300000){
   const stage=game.phaseKills<3?0:game.phaseKills<8?1:2;
   const count=game.enemies.filter(e=>!e.summoned).length;
   peak[stage]=Math.max(peak[stage],count);
   if(encounterMobCap()!==limits[stage]||count>limits[stage])throw Error('Opening pressure at kill '+game.phaseKills);
   if(game.phaseSpawned!==game.phaseKills+count)throw Error('Unaccounted opponent');
   tick();
  }
  const reached=[game.phase,game.runKills,!!game.boss];
  const later=encounterMobCap()===activeMobCap();game.phase=2;
  const nextSwarm=encounterMobCap()===activeMobCap();game.phase=0;data.cleared=1;
  const replay=encounterMobCap()===activeMobCap();data.floor=2;
  return {cost,held,bought,controls,peak,total,reached,later,nextSwarm,replay,nextFloor:encounterMobCap()===activeMobCap()};
 };
 window.__tryOpening=({seed,rank})=>{
  closeDrawer(false);hideOverlay();data=defaults();normalizeProgression();normalizeZone();ensureJobs();resetRun();
  game.keys={};game.autoDecision=null;game.autoManualUntil=0;
  reseed(seed);beginFromIntro('delve');game.frame=0;game.movementTap=null;game.holdSkill=null;
  if(rank){
   const bars=styleUpgradeCost('melee','weapon').bars;
   for(let i=0;i<bars;i++)if(!produce('mine',true)||!produce('forge',true))throw Error('First refinement inputs unavailable');
   if(!craftStyleUpgrade('melee','weapon'))throw Error('First refinement unavailable');
  }
  data.autoBattle=true;startFloor();reseed(seed);game.autoManualUntil=0;
  const speed=delvingTimeMultiplier(),damage=weaponDamageBase();
  let nextWave=null,elapsed=0;
  for(let i=0;i<7500&&game.status==='running'&&game.phase<6;i++){
   update(.04);elapsed+=.04;
   if(game.phase>0&&nextWave===null)nextWave=+elapsed.toFixed(2);
  }
  return {seed,rank:data.styles.melee.weapon,speed,damage,nextWave,kills:game.runKills,wave:game.phase+1,status:game.status,health:Math.round(game.player.hp)};
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const samples=[];
  for(const rank of [0,1])for(const seed of [7,42,111,309,1717]){
   const s=await p.evaluate(o=>window.__tryOpening(o),{seed,rank});samples.push(s);console.log(s);
   assert.equal(s.rank,rank);assert.equal(s.speed,.5);
   assert.ok(s.nextWave!==null&&s.nextWave<=300,'Starter never reached wave two on seed '+seed);
  }
  const fresh=samples.slice(0,5),forged=samples.slice(5);
  const kills=group=>group.reduce((sum,t)=>sum+t.kills,0);
  assert.ok(forged.every((s,i)=>s.damage>fresh[i].damage));
  assert.ok(kills(forged)>kills(fresh),'Refinement should increase total kills across the same openings');
  const a=await p.evaluate(()=>__openingPace());
  assert.deepEqual(a.held.slice(0,3),[0,a.cost.bars,45]);
  assert.ok(a.held[3]>30000&&a.held[3]<45000);
  assert.deepEqual(a.bought,[1,0,45-a.cost.gold,true]);
  assert.deepEqual(a.controls,[[false,1,1],[false,1,1],[true,.5,1]]);
  assert.deepEqual(a.peak,[1,2,3]);assert.equal(a.total,14);
  assert.deepEqual(a.reached,[1,a.total,true]);
  assert.ok(a.later&&a.nextSwarm&&a.replay&&a.nextFloor);
  console.log('First hold, handoff and swarm',a);
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
