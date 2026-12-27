// Real waves, saved pages, ability damage, purchases and touch input. The
// fixture shortcuts fighting through every prior monster with the real onKill.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 let roll=42;Math.random=()=>((roll=roll*16807%2147483647)/2147483647);
 const state=()=>({wave:game.phase+1,floor:data.floor,mode:game.status,auto:autoBattleEngaged(),menu:game.menuPaused,
  cue:$('zoneCurrencyHud').dataset.lesson||'',visible:!!guardianLesson(),record:data.guardianLesson||null,active:currentGuardianPractice(),
  ranks:GUARDIAN_LESSONS.map(id=>waveRank(id)),wallet:dungeonShopFor().currency,paid:{...dungeonShopFor().ranks},
  inventory:[data.gold,data.ore,data.bars,data.essence,data.zoneMaterials],checkpoint:data.autoWave||null,
  revision:data.autoWaveRevision||0,blocked:!!game.restoringSave});
 function fresh(auto=false,legacy=false){
  closeDrawer(false);hideOverlay(true);resetArenaTouch(true);localStorage.clear();
  data=defaults();Object.assign(data,{combatView3D:false,autoBattle:auto,cleared:legacy?1:0,onboardingDone:true,tutorialSeen:true});
  normalizeProgression();normalizeZone();ensureJobs();Object.assign(game,{waveRevision:0,keys:{},autoManualUntil:0});
  dungeonShopView='abilities';startFloor();save();refreshUI();return state();
 }
 function kill(e){e.hp=0;onKill(e);collectAllGroundLoot();}
 function endPack(){
  while(game.phaseKills<game.phaseTarget){const e=spawnEnemy();game.phaseSpawned++;kill(e);}
  if(!(game.transition>0))throw Error('Pack has not cleared');
  nextPhase();save();refreshUI();return state();
 }
 function boss(){kill(game.boss);save();refreshUI();return state();}
 function escorts(pending=false){
  if(pending)game.hostileShots.push({x:450,y:0,vx:5,vy:0,life:2,rad:3});
  for(const e of [...game.enemies])kill(e);
  save();refreshUI();return state();
 }
 function advance(){
  game.hostileShots=[];completeSummonCleanup();if(!(game.transition>0))throw Error('Encounter not complete');
  nextPhase();save();refreshUI();return state();
 }
 function reach(auto){fresh(auto);endPack();boss();escorts();return advance();}
 window.__lesson={state,fresh,endPack,boss,escorts,advance,reach,
  quit(){save();return state();},
  funds(n){grantZoneCurrency(n);refreshUI();return state();},
  hit(){
   const e=spawnEnemy(),p=game.player;
   Object.assign(e,{x:24,y:0,hp:200,maxHp:200,elite:false,champion:false,boss:false});
   const r=Math.random;try{Math.random=()=>.99;dealDamage(e,10,p.x,p.y);}finally{Math.random=r;}
   game.enemies.splice(game.enemies.indexOf(e),1);
   p.hp=120;p.invuln=p.dashTime=p.dashGuard=0;hurt(10);
   return {burn:e.burnDps||0,chill:e.frostRank||0,damage:120-p.hp};
  },
  style(id){data.unlockedWeapons=Object.keys(WEAPON_TYPES);data.weaponType=id;projectCombatStyle();refreshUI();return state();},
  retry(){game.autoBattleDriving=true;game.player.hp=0;die();updateAutoBattleInterlude(4.1);return state();},
  restart(){startFloor();return state();},
  challenge(){game.delveVow={floor:data.floor,mask:1};refreshUI();return state();},
  tamper(s){data.guardianLesson=s;normalizeZone();return state();},
  ranks(ids){for(const id of ids)dungeonShopFor().ranks[id]=1;normalizeZone();refreshUI();return state();},
  interrupted(){data.guardianLesson={version:1,earned:true,goal:'ward',used:true,hidden:false};
   restoreGuardianPractice({...data.autoWave,practice:'fire'});return state();}
 };
}
(async()=>{
 const runtime=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));runtime.serveHTML(raw.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const ctx=await runtime.browser.newContext({viewport:{width:320,height:568},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  const open=async()=>{
   const p=await ctx.newPage();p.setDefaultTimeout(9000);p.on('pageerror',e=>errors.push(e.message));
   await p.goto(runtime.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});return p;
  };
  const p=await open(),call=(key,...args)=>p.evaluate(([key,...args])=>__lesson[key](...args),[key,...args]),read=()=>call('state');
  const reset=async()=>{await p.reload({timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});};
  const action=id=>p.tap('[data-lesson-action="'+id+'"]'),shop=()=>p.tap('#zoneCurrencyHud'),close=()=>p.tap('#drawerClose');
  const snap=async name=>{if(process.env.LESSON_SHOTS)await p.screenshot({path:path.join(runtime.resultsDir,'lesson-'+name+'.jpg'),quality:94});};
  await p.tap('#introDelve');
  const fresh=await call('fresh');assert.equal(fresh.revision,0);assert.equal(fresh.record,null);
  assert.equal((await call('tamper',{version:1,earned:true,goal:'fire',used:false})).record,null);
  await call('fresh',true);assert.ok(!(await call('endPack')).visible);
  assert.ok(!(await call('boss')).visible,'the guardian alone is not the encounter');
  assert.ok(!(await call('escorts',true)).visible,'let released attacks finish');
  const ready=await call('advance');assert.ok(ready.auto&&ready.visible&&!ready.active&&!ready.menu&&ready.cue);
  assert.equal(ready.wave,3);await shop();
  for(const [width,height] of [[320,568],[390,844],[568,320],[844,390],[1280,720]]){
   await p.setViewportSize({width,height});await p.waitForTimeout(160);
   const choices=await p.locator('.lesson-picks button').evaluateAll(items=>items.map(e=>{
    const q=e.getBoundingClientRect();return {top:q.top,bottom:q.bottom,left:q.left,right:q.right,h:q.height,clip:e.scrollWidth-e.clientWidth};
   }));
   assert.equal(choices.length,3);assert.ok(choices.every(q=>q.h>=44&&q.top>=0&&q.bottom<=height+1&&q.left>=0&&q.right<=width+1&&q.clip<=1),JSON.stringify({width,choices}));
   await snap(width);
  }
  await p.setViewportSize({width:320,height:568});
  await action('hide');assert.ok((await read()).record.hidden);await close();
  await reset();await p.tap('#introDelve');assert.equal((await read()).cue,'');await shop();
  await action('show');await action('frost');const chosen=await read();
  assert.equal(chosen.active,'frost');assert.equal(chosen.checkpoint.practice,'frost');
  assert.deepEqual(chosen.inventory,ready.inventory);assert.equal(chosen.wallet,ready.wallet);
  assert.deepEqual(chosen.paid,{});assert.deepEqual(chosen.ranks,[0,1,0]);await snap('tracking');
  await p.tap('[data-lesson-review]');assert.equal((await read()).wallet,ready.wallet);
  assert.ok(await p.locator('[data-buy-zone=frost]').isDisabled());await close();
  await reset();assert.equal((await read()).active,'');await p.tap('#introDelve');
  const resumed=await read();assert.equal(resumed.active,'frost');assert.deepEqual(resumed.ranks,[0,1,0]);
  for(const weapon of ['sword','staff','bow']){
   await call('style',weapon);assert.equal((await call('hit')).chill,1);
  }
  await call('style','sword');const done=await call('endPack');
  assert.ok(done.auto&&!done.active&&!done.menu&&done.record.goal==='frost'&&!done.checkpoint.practice);
  assert.deepEqual(done.ranks,[0,0,0]);assert.equal(done.cue,'');await call('boss');await call('escorts');await call('advance');
  assert.equal((await read()).active,'','one wave only');
  const funded=await call('funds',9);assert.equal(funded.cue,'Review');await shop();
  await p.tap('[data-lesson-review]');await snap('review');assert.equal((await read()).wallet,funded.wallet);
  await p.keyboard.press('Enter');const purchased=await read();
  assert.equal(purchased.wallet,funded.wallet-6);assert.equal(purchased.paid.frost,1);assert.equal(purchased.record.goal,'');
  await close();await reset();await p.tap('#introDelve');assert.equal((await read()).paid.frost,1);

  await call('reach',true);await shop();await action('fire');await close();
  assert.ok(Math.abs((await call('hit')).burn-.2)<1e-9);
  const retry=await call('retry');assert.ok(retry.auto&&!retry.active&&retry.record.goal==='fire'&&retry.record.used);
  assert.equal((await call('hit')).burn,0);assert.ok(!(await call('restart')).active);

  await call('reach',true);await call('endPack');await shop();await action('ward');
  assert.ok(!(await read()).active&&!(await read()).record.used);await action('stop');await action('show');
  await action('ward');await close();await call('boss');await call('escorts');
  assert.equal((await call('advance')).active,'ward');assert.ok(Math.abs((await call('hit')).damage-9.8)<1e-8);
  const available=await call('funds',8);await shop();await p.tap('[data-lesson-review]');await p.tap('[data-buy-zone=ward]');
  const kept=await read();assert.equal(kept.wallet,available.wallet-8);assert.ok(!kept.active&&kept.ranks[2]===1&&kept.paid.ward===1);
  await close();assert.ok(Math.abs((await call('hit')).damage-9.8)<1e-8);
  await call('reach',true);assert.ok(!(await call('interrupted')).active);
  const old=await call('fresh',false,true);assert.ok(old.visible&&!old.cue&&!old.record);
  await call('ranks',['fire']);await shop();await action('show');
  assert.equal(await p.locator('[data-lesson-action=fire]').count(),0);
  await action('ward');await close();await call('restart');assert.equal((await read()).active,'');
  assert.ok(!(await call('ranks',['ward','frost'])).visible);

  await call('fresh',true,true);await shop();await action('show');await action('fire');
  assert.equal((await read()).checkpoint.index,0,'preserve a selected wave-one trial');
  await close();await reset();await p.tap('#introDelve');assert.equal((await read()).active,'fire');
  await shop();await action('stop');await action('show');await action('frost');
  assert.equal((await read()).active,'','changing the goal cannot restart practice');
  await close();await call('reach',true);await call('challenge');await shop();await action('fire');
  assert.ok(!(await read()).active&&!(await read()).record.used,'vows cannot use temporary ranks');

  const first=await call('reach',false);assert.ok(first.revision>0&&!first.checkpoint);
  const second=await open();assert.ok(!(await read()).blocked);await shop();await action('fire');
  await second.waitForSelector('#newerDelveSave');
  assert.ok((await second.evaluate(()=>__lesson.quit())).blocked);assert.equal((await read()).record.goal,'fire');
  await second.close();await reset();await p.tap('#introDelve');
  const manual=await read();assert.ok(!manual.active&&manual.record.used&&manual.record.goal==='fire');
  assert.deepEqual(errors,[]);console.log('First guardian credit, cleanup, 5 layouts, one swarm, 3 live effects, paid ranks, 3 styles, Auto, old and stale saves passed.');
 }finally{if(errors.length)console.log(errors.slice(0,3));await runtime.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
