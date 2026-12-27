// Run the introduction, preparation and 90 minutes on the foreground clock.
// Only UI refreshes and optional skill bonuses are suppressed during the run.
// No awards, targets, hit points, enemy behavior or route logic are mocked.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__rangedJourney=weapon=>{
  let time=0,seed=42,produced=0;
  Math.random=()=>{seed=seed*16807%2147483647;return seed/2147483647};
  Date.now=()=>1700000100000+Math.round(1000*time);
  Object.defineProperty(performance,'now',{value:()=>1000*time,configurable:true});
  refreshUI=refreshProgressionGuide=rememberNotice=updatePauseHud=renderIdleJobs=refreshArenaUI=tickSkillBonuses=()=>{};
  closeDrawer(false);hideOverlay();clearSkillBonuses();resetSkillHold();activeBonusState=null;
  data=defaults();normalizeProgression();normalizeZone();ensureJobs();resetRun();
  Object.assign(game,{activeClockMs:0,activeHits:0,lastActiveAt:{},lastJobsAt:Date.now(),keys:{},autoDecision:null,autoManualUntil:0});
  beginFromIntro('skills');Object.assign(game,{frame:0,movementTap:null,holdSkill:null});
  const original=produce;
  produce=(key,hand=false)=>{
   const result=original(key,hand);
   if(result&&hand)produced++;
   return result;
  };
  const step=()=>{time+=.04;update(.04)};
  function hold(key,batches){
   if(!enterActivity(key))throw Error('Unavailable '+key);
   for(let i=0;i<38;i++)step();
   const start=produced;
   game.holdSkill=key;game.holdAccum=0;activeSkill(key);
   while(produced-start<batches){
    if(!hasIngredients(skillCost(key)))break;
    step();if(time>350)throw Error('Preparation timed out at '+key);
   }
   resetSkillHold();return produced-start;
  }
  function prepare(goal){
   let plan=preparationPlan(goal);
   if(!plan)return;
   data.craftGoal=goal;save();
   let cycles=0;
   while((plan=preparationPlan(goal))?.steps.length){
    const task=plan.steps[0];
    if(++cycles>48||task.blocked||!hold(task.activity,task.batches))throw Error(goal);
   }
   if(goal.startsWith('ammo:')){data.craftGoal='';save();}
  }
  prepare('weapon:'+weapon);
  while(weaponCraftLevel(weapon)<WEAPON_LEVELS[weapon]){
   if(!hold(weapon==='bow'?'wood':'ward',1))throw Error('Skill practice stopped');
  }
  if(!chooseWeapon(weapon))throw Error('Cannot equip '+weapon);
  prepare('ammo:'+ammunitionResource()+':48');
  game.manualPaused=game.menuPaused=false;setScene('combat',false);
  game.autoManualUntil=0;data.autoBattle=true;game.autoDecision=null;save();
  const ready=time,log=[];
  let longest=0,since=time,last='',dry=0,approached=0,firstClear=0,bestHp=Infinity,started=time,longestWave=0;
  while(time<5400-.0001){
   step();
   if(!dry&&basicShotOnly())dry=time;
   if(!firstClear&&data.cleared>0)firstClear=time;
   const key=[data.floor,game.phase+1,game.phaseKills].join('/');
   if(key!==last){last=key;since=started=time;bestHp=Infinity;}
   // Kill counts stand still for the entire guardian fight. Only a new
   // low counts, so repeated healing or a fresh attempt cannot mask a stall.
   const boss=game.enemies.find(e=>e.boss&&e.hp>0);
   if(boss&&Math.ceil(boss.hp)<bestHp){bestHp=Math.ceil(boss.hp);since=time;}
   longestWave=Math.max(longestWave,time-started);
   const seconds=time-since;
   longest=Math.max(longest,seconds);
   if(game.phaseSpawned===game.phaseTarget&&game.phaseKills+1<game.phaseTarget&&
      game.autoDecision?.target?.eliteTask?.kind==='conduit')approached++;
   if(Math.round(time*25)%7500===0)log.push([Math.round(time),key,Math.round(seconds),Math.round(game.player.hp),boss?Math.ceil(boss.hp):null]);
  }
  return {weapon,ready,dry,firstClear,approached,longest,longestWave,log};
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));
  rt.serveHTML(raw.replace(seam,()=> '('+fixture.toString()+')();resize();resetRun();refreshUI();intro();'));
  for(const weapon of ['bow','staff']){
   const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
   p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL,{timeout:120000});
   const result=await p.evaluate(id=>__rangedJourney(id),weapon);
   console.log('Ranged journey',JSON.stringify(result));
   assert.ok(result.ready>0&&result.dry>result.ready&&result.log.length===18);
   assert.ok(result.firstClear>result.dry,'Did not finish the first floor after supplies ran out');
   assert.ok(result.longest<900,'Fifteen minutes without a kill, wave change or new guardian HP low');
   await p.close();
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
