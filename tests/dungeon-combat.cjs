const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs'),{dungeonCombatFixture}=require('./dungeon-combat-fixture.cjs');
(async()=>{
 const runtime=await createRuntime(),errors=[],passed=[];
 try{
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+dungeonCombatFixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
  const p=await runtime.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});p.on('pageerror',e=>errors.push(e.message));
  runtime.serveHTML(html);
  await p.goto(runtime.baseURL,{timeout:120000});
  await p.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  for(const weapon of ['sword','shield','polearm','greatsword','staff','bow']){
   const far=await p.evaluate(weapon=>__dungeonTest.reach(weapon),weapon);
   const ranged=weapon==='staff'||weapon==='bow';
   assert.equal(far.hit,ranged,weapon+' against the upper body from beyond melee range');
   if(ranged)assert.ok(far.after<far.before);
   else{
    assert.equal(far.after,far.before);
    const near=await p.evaluate(weapon=>__dungeonTest.reach(weapon,-50),weapon);
    assert.ok(near.hit&&near.after<near.before,weapon+' against the same boss within reach');
    assert.deepEqual(near.targets,[false]);
   }
   assert.deepEqual(far.targets,[false]);assert.equal(far.swept,true);
  }
  passed.push('Melee follows the floor while shots can strike the upper body of a large boss beside an interceptable totem. Swept shots cannot skip the body.');
  for(const elite of [false,true]){const r=await p.evaluate(elite=>__dungeonTest.summoner(elite),elite);assert.ok(r.count>0&&r.count<=8);assert.equal(r.elites,elite?r.count:0);if(elite)assert.ok(r.elites<=3);assert.deepEqual(r.after,r.before,'Summons have no loot, XP, Mastery or wave progress');assert.equal(r.nodes,0);assert.equal(r.remaining,0);assert.equal(r.owner,true);}
  const silenced=await p.evaluate(()=>__dungeonTest.summoner(true,true));assert.equal(silenced.count,0);const guards=await p.evaluate(()=>__dungeonTest.guards());assert.equal(guards.count,2);assert.equal(guards.shield,.24);assert.equal(guards.exposed,1);assert.deepEqual(guards.after,guards.before);assert.deepEqual(await p.evaluate(()=>__dungeonTest.cleanup()),{shots:12,nodes:1,minions:1,bursts:2,hazards:1});
  passed.push('Permanent, destructible spires replenish bounded ordinary or elite reinforcements; silence stops them; guards and their 20% shared Resolve protect the boss until defeated; source defeat preserves released attacks, delayed bursts, spires and their minions');
  const shots=await p.evaluate(()=>__dungeonTest.projectiles());assert.deepEqual([shots.first,shots.second,shots.third],[12,24,36]);assert.ok(shots.bounced.vx<0);assert.equal(shots.bounced.left,1);assert.equal(shots.bounced.language,'friendly');assert.ok(shots.growth.after>shots.growth.before);assert.equal(shots.return.returning,true);assert.ok(shots.return.vx<0&&shots.return.x>shots.return.owner);
  const safe=await p.evaluate(()=>__dungeonTest.arena(true)),danger=await p.evaluate(()=>__dungeonTest.arena(false));assert.equal(safe.after,safe.before);assert.ok(danger.after<danger.before);assert.equal(danger.first,danger.after,'A single arena detonation hits once');assert.equal(danger.normal,100,'Red arena warnings cannot hurt monsters');assert.ok(safe.total>=2.4);const friendly=await p.evaluate(()=>__dungeonTest.friendly());assert.deepEqual(friendly,{normal:65,elite:88.8,boss:96.4,owner:1000});
  assert.deepEqual(await p.evaluate(()=>__dungeonTest.reflects(false)),{hp:550,again:550,stagger:0});const reflected=await p.evaluate(()=>__dungeonTest.reflects(true));assert.equal(reflected.hp,380);assert.equal(reflected.again,380);assert.equal(reflected.stagger,1.6);assert.deepEqual((await p.evaluate(()=>__dungeonTest.phases())).map(r=>[r.phase,r.cast]),[[1,'sunder'],[2,'bastion']]);
  const patterns=await p.evaluate(()=>__dungeonTest.patterns());assert.equal(patterns.length,76);assert.ok(patterns.every(r=>r.used&&r.warning>=1.1));
  passed.push('Three rebounding rings, expanding shots, returning blades, safe-quarter attacks, shield phases and failed-reflect healing resolve once; all 19 expanded patterns render in all four environments and purple attacks hit enemies once');
  for(const style of ['melee','magic','ranged']){const r=await p.evaluate(style=>__dungeonTest.perks(style),style);assert.ok(r.hurt.some(n=>n>0));if(style==='melee')assert.ok(Math.abs(r.reach/r.baseReach-1.24)<1e-8);else if(style==='magic'){assert.equal(r.eliteAim,true);assert.equal(r.shots[0].homing,2);assert.equal(r.shots[0].ricochet,2);}else{assert.equal(r.shots.length,3);assert.ok(r.shots.every(s=>s.pierce===2));assert.ok(r.hurt.filter(n=>n>0).length>=2);}assert.equal(r.disabled,true);assert.equal(r.expired,true);assert.equal(r.returning,true);assert.equal(r.returnStyle,style);}
  const budget=await p.evaluate(()=>__dungeonTest.healingBudget());assert.ok(Math.abs(budget.hp-250)<1e-6);assert.ok(budget.reserve<1e-6);assert.equal(budget.blocked,true);assert.equal(budget.owner,500);passed.push('All three styles receive real adaptive combat effects, totem disruption and returning attacks; an intercepted healing stream exhausts its 15% reserve and still blocks the caster');
  let state=await p.evaluate(()=>__dungeonTest.pickup());assert.equal(state.open,true);assert.equal(state.paused,true);assert.equal(await p.locator('[data-elite-choice]').count(),3);assert.equal(await p.locator('#eliteSpoilsButton').isVisible(),false);const before=state;await p.keyboard.press('a');await p.keyboard.press('b');await p.keyboard.press('c');await p.keyboard.press('Escape');await p.keyboard.press('ArrowDown');await p.waitForTimeout(300);state=await p.evaluate(()=>__dungeonTest.state());assert.equal(state.open,true);assert.equal(state.time,before.time);assert.deepEqual(state.player,before.player);assert.equal(state.boons.length,0);assert.deepEqual(await p.evaluate(()=>__dungeonTest.pinned()),{open:true,scene:'combat',drawer:''});
  await p.keyboard.press('1');state=await p.evaluate(()=>__dungeonTest.state());assert.equal(state.open,false);assert.equal(state.boons.length,1);assert.equal(state.boons[0].id,'fervor');assert.equal(state.paused,false);await p.evaluate(()=>__dungeonTest.another());await p.tap('[data-elite-choice="fervor"]');state=await p.evaluate(()=>__dungeonTest.state());assert.equal(state.boons.length,2);assert.ok(Math.abs(state.damage-1.18**2)<1e-10);
  await p.evaluate(()=>__dungeonTest.another());await p.tap('#eliteRewardLater');state=await p.evaluate(()=>__dungeonTest.state());assert.equal(state.boons.length,2);assert.equal(state.drops.length,0);
  for(const context of ['pause','menu','skill']){const before=await p.evaluate(()=>__dungeonTest.freeze());state=await p.evaluate(context=>__dungeonTest.run(3,context),context);assert.deepEqual(state.boons,before.boons);}
  await p.evaluate(()=>__dungeonTest.stacking());state=await p.evaluate(()=>__dungeonTest.run(2,'combat',2));assert.equal(state.boons.length,3);assert.ok(state.boons.every(b=>Math.abs(b.remaining-(b.id==='windstep'?36:41))<1e-7));await p.evaluate(()=>__dungeonTest.save());await p.reload();await p.waitForFunction(()=>typeof __dungeonTest!=='undefined');state=await p.evaluate(()=>__dungeonTest.state());assert.equal(state.boons.length,3);state=await p.evaluate(()=>__dungeonTest.travel(1));assert.equal(state.boons.length,3);assert.equal(state.dungeon,'deepwell');
  const utilities=await p.evaluate(()=>__dungeonTest.utilities());assert.deepEqual(utilities,{gold:2,materials:1,chance:.0225,movement:.5,disabled:true,summons:0});
  passed.push('Walking over rare spoils pauses combat; movement and Escape cannot choose/dismiss; numeric and touch selection, explicit Skip, repeated stacks, independent clocks, utility effects, travel and reload work');
  for(const viewport of [{width:320,height:844},{width:390,height:844},{width:844,height:390},{width:1440,height:900}]){
   await p.setViewportSize(viewport);await p.evaluate(()=>__dungeonTest.pickup());assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
   for(const box of await p.locator('[data-elite-choice],#eliteRewardLater').evaluateAll(buttons=>buttons.map(b=>{const r=b.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,height:r.height};}))){assert.ok(box.x>=0&&box.right<=viewport.width+1&&box.y>=0&&box.bottom<=viewport.height+1&&box.height>=44,JSON.stringify({viewport,box}));}
   await p.screenshot({path:path.join(runtime.resultsDir,'dungeon-blessings-'+viewport.width+'.png')});await p.tap('#eliteRewardLater');
  }
  passed.push('Three clear choices plus Skip remain usable at 320px, phone portrait/landscape and desktop');assert.deepEqual(errors,[]);console.log(JSON.stringify({passed,patterns:patterns.length,errors},null,2));
 }finally{await runtime.close();}
})().catch(e=>{console.error(e);process.exit(1)});
