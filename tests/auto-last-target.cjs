/* Seed 42, Floor 2 Wave 5, at 48 minutes of hands-off play. The HUD read
   33/34 but a Living Conduit was replacing its uncounted escorts. Start at
   their recorded positions to replay the problem without a 48-minute warmup. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const swarm=[
  [1007.15,-9709.25,14.04,59.39,85.59],[986.59,-9361.89,12.58,55.39,91.37],
  [918.42,-8072.10,13.41,55.55,93.33],[882.75,-7057.23,13.13,61.47,94.45],
  [864.67,-6339.23,14.23,63.08,93.23],[903.31,-6051.74,15.98,57.66,109.29],
  [824.99,-5308.51,14.23,57.63,93.49]
 ];
 let owner,startXp;
 window.__conduit={
  setup(){
   let r=42;Math.random=()=>{r=r*16807%2147483647;return r/2147483647;};
   data.floor=2;data.cleared=1;data.autoBattle=true;data.combatView3D=false;startFloor();
   game.phase=4;game.phaseTarget=game.phaseSpawned=34;game.phaseKills=33;game.spawnTimer=999;game.transition=0;
   game.frame=1509.82;game.phaseTime=208.1;game.enemies=[];game.autoDecision=null;game.autoManualUntil=0;game.attackTimer=.53;beginWaveCredits();
   Object.assign(game.player,{x:1059.92,y:-10597.78,hp:101.84});
   owner=spawnBaseEnemy();
   Object.assign(owner,{biome:0,x:849.59,y:-5296.63,rad:23,hp:322.81,maxHp:322.81,speed:82.13,bossIndex:1,
    elite:true,bossElite:true,name:'BRAMBLE WARDEN Echo',castCooldown:.342,mechanicIndex:3,mechanicsUsed:[]});
   initializeEliteBehavior(owner);initializeEnemyPosition(owner);
   owner.eliteTask={kind:'conduit',phase:'channel',age:100,total:0,hits:0,pressure:0,lastHit:-Infinity,
    spawnClock:ELITE_TASKS.conduit.first,point:{x:owner.x,y:owner.y}};
   for(const [x,y,rad,hp,speed] of swarm){
    const mob=spawnSummonedEnemy(owner,{x,y});Object.assign(mob,{x,y,rad,hp,maxHp:hp,speed});
   }
   startXp=data.styles.melee.xp;
   const focus=()=>autoBattleGoal().target===owner;
   const choices={last:focus()};
   game.phaseKills--;choices.earlier=focus();game.phaseKills++;
   owner.eliteTask.phase='travel';choices.travelling=focus();owner.eliteTask.phase='channel';
   owner.eliteTask.kind='ascend';choices.otherTask=focus();owner.eliteTask.kind='conduit';
   game.enemies[1].summoned=false;choices.otherEnemy=focus();game.enemies[1].summoned=true;
   const p=game.player;game.healthDrops=[{x:p.x+60,y:p.y}];p.hp=20;choices.recover=autoBattleGoal().label;
   game.healthDrops=[];p.hp=101.84;return choices;
  },
  // The second incident had a distant Echo as well as the caster. Use
  // the measured bearings and separate movement from weapon selection.
  pair(weapon){
   this.setup();
   data.floor=1;data.cleared=0;
   if(!data.unlockedWeapons.includes(weapon))data.unlockedWeapons.push(weapon);
   data.weaponType=weapon;projectCombatStyle();
   game.phaseKills=32;game.boss=null;game.autoBattleDriving=true;
   const p=game.player;
   Object.assign(p,{x:4608.58,y:3119.44,hp:13,aimTarget:null});
   Object.assign(owner,{x:-825.51,y:-12.99,rad:16.19,hp:210.65,maxHp:319.29});
   const escort=game.enemies[1];
   Object.assign(escort,{x:4039.72,y:2537.57});
   const echo=spawnBaseEnemy();
   Object.assign(echo,{elite:true,x:165.78,y:1830.43,rad:23,hp:98.71,maxHp:302.34});
   const focus=()=>autoBattleGoal().target===owner;
   const outcomes={channel:focus()};
   game.phaseSpawned--;outcomes.spawning=focus();game.phaseSpawned++;
   owner.eliteTask.phase='travel';outcomes.travel=focus();owner.eliteTask.phase='channel';
   escort.summonedBy=echo;outcomes.unrelated=focus();escort.summonedBy=owner;
   game.phase=3;game.phaseTarget=game.phaseSpawned=4;game.phaseKills=2;
   game.boss=echo;echo.boss=true;outcomes.boss=focus();
   owner.interludeEscort=true;outcomes.pack=focus();
   echo.x=p.x+80;echo.y=p.y;outcomes.bossInReach=focus();
   echo.x=165.78;echo.y=1830.43;game.boss=null;echo.boss=false;owner.interludeEscort=false;
   escort.x=p.x+40;escort.y=p.y;
   outcomes.kite=focus()&&rankAttackTargets(p,attackReach())[0]?.e===escort;
   echo.x=p.x+80;echo.y=p.y;outcomes.inReach=focus();
   game.healthDrops=[{x:p.x+60,y:p.y}];outcomes.recovery=autoBattleGoal().label;
   return outcomes;
  },
  move(){update(.04);return [game.autoBattleDriving,game.player.vx];},
  play(seconds){
   game.autoManualUntil=0;let interrupted=0,hits=0,extra=0,invalid=0,elapsed=0;
   const strike=attack;
   attack=()=>{
    const list=rankAttackTargets(game.player,attackReach()),target=list[0]?.e,distance=list[0]?.d;
    const ok=strike();if(ok){
     if(!target||distance>=attackReach())invalid++;
     if(target===owner)hits++;else extra++;
    }
    return ok;
   };
   try{
    for(let i=0;i<seconds*25&&game.status==='running'&&game.enemies.includes(owner);i++){
     elapsed=(i+1)/25;update(.04);if(!owner.eliteTask&&!interrupted)interrupted=elapsed;
    }
   }finally{attack=strike;}
   return {elapsed,interrupted,hits,extra,invalid,alive:game.enemies.includes(owner),wave:game.phase+1,kills:game.phaseKills,
    xp:data.styles.melee.xp-startXp,credits:game.waveCredits.paid.elite,rate:autoBattleRate(),reach:attackReach()};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introDelve');
  const choices=await p.evaluate(()=>__conduit.setup());
  await p.keyboard.down('d');assert.deepEqual(await p.evaluate(()=>__conduit.move()),[false,1]);await p.keyboard.up('d');
  const result=await p.evaluate(()=>__conduit.play(210));
  console.log(JSON.stringify({choices,result,errors}));
  assert.deepEqual(choices,{last:true,earlier:false,travelling:false,otherTask:false,otherEnemy:false,recover:'Recover'});
  assert.ok(result.interrupted>0&&result.interrupted<100);assert.ok(result.hits>0&&result.extra>0);
  assert.equal(result.invalid,0);assert.equal(result.alive,false);assert.equal(result.kills,34);assert.equal(result.wave,5);
  assert.equal(result.xp,4);assert.equal(result.credits,1);assert.equal(result.rate,.55);assert.equal(result.reach,62);
  for(const weapon of ['bow','staff']){
   const choices=await p.evaluate(id=>__conduit.pair(id),weapon);
   assert.deepEqual(choices,{channel:true,spawning:false,travel:false,unrelated:false,boss:false,pack:true,bossInReach:false,kite:true,inReach:false,recovery:'Recover'});
   console.log(weapon,JSON.stringify(choices));
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
