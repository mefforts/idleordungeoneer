// Regression checks against the built game. Time, encounters and stock are
// deterministic fixtures. All controls, recipes, shots and costs are real.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const check=(ok,msg)=>{if(!ok)throw Error(msg)};
 const close=(a,b)=>Math.abs(a-b)<1e-6;
 function state(){
  const key=ammunitionResource(),plan=data.craftGoal&&preparationPlan();
  return {key,weapon:data.weaponType,arrows:data.arrows,runes:data.runes,ammo:ammunitionCharge(),basic:basicShotOnly(),
   gold:data.gold,logs:data.logs,bars:data.bars,craftGoal:data.craftGoal||'',order:data.ironOrder?.goal,
   next:plan?preparationNext(plan)?.activity:'',scene:game.scene,frame:game.frame,drawer:drawerKind,
   notice:$('ammoNotice').innerText,label:$('ammoNotice').getAttribute('aria-label'),clock:delvingTimeMultiplier()};
 }
 function draw(){refreshUI();render();return state()}
 function fresh(weapon='bow',auto=false,fields={}){
  closeDrawer(false);hideOverlay(true);resetArenaTouch(true);resetSkillHold();clearSkillBonuses();localStorage.removeItem(KEY);
  data=Object.assign(defaults(),{unlockedWeapons:['sword','staff','bow'],onboardingDone:true,tutorialSeen:true,
   weaponType:weapon,autoBattle:auto,arrows:0,runes:0,firstWeaponCrafted:true},fields);
  normalizeProgression();normalizeZone();ensureJobs();resetRun();
  Object.assign(game,{status:'running',scene:'combat',manualPaused:false,menuPaused:false,autoManualUntil:0,autoDecision:null,
   phase:0,phaseTarget:999,phaseSpawned:1,spawnTimer:99999,keys:{},transition:0,lastJobsAt:Date.now(),activeClockMs:0,
   activeHits:0,lastActiveAt:{},waveRevision:0,restoringSave:false,saveTimer:0,frame:0,enemies:[],shots:[],attackTimer:0});
  const e=spawnEnemy();Object.assign(e,{x:0,y:120,speed:0,hp:1e7,maxHp:1e7,contact:1e7});
  game.player.invuln=1e7;setScene('combat',false);game.autoBattleDriving=autoBattleEngaged();
  return e;
 }
 function sequence(id,auto,rank){
  const e=fresh(id,auto);const key=ammunitionResource(),before=data.gold;
  check(game.autoBattleDriving===auto,'wrong mode');
  data.styles[combatStyle()].weapon=rank;data.styles[combatStyle()].speed=rank;
  const cadence=attackCooldown(),reach=attackReach(),full=weaponHitDamage(attackDamage());
  const shot=()=>{game.shots=[];check(attack(),'no shot');return game.shots[0]};
  const weak=shot();
  check(close(weak.damage,full*.5)&&!data[key]&&!ammunitionCharge(),'empty shot cost or power');
  data[key]=1;e.x=1500;
  check(!attack()&&data[key]===1&&!ammunitionCharge(),'no target consumed stock');e.x=0;
  const loaded=shot();
  check(close(loaded.damage,2*weak.damage)&&!data[key]&&ammunitionCharge()===10,'no automatic refill');
  check(close(weak.vx,loaded.vx)&&close(weak.vy,loaded.vy)&&close(weak.life,loaded.life),'different projectile');
  check(close(attackCooldown(),cadence)&&close(attackReach(),reach),'changed cadence or reach');
  tickAmmunition(9.99);check(close(shot().damage,full)&&ammunitionCharge()>0,'early loss');
  tickAmmunition(.01);check(close(shot().damage,weak.damage)&&basicShotOnly(),'expiry');
  check(data.gold===before&&data.weaponType===id,'wallet or weapon changed');
  game.shots=[];game.attackTimer=0;tickAttackClock(.02);
  const timer=game.attackTimer;check(timer>0&&game.shots.length===1,'dry clock');
  data[key]=1;tickAttackClock(timer*.5);
  check(game.shots.length===1&&data[key]===1,'refill bypassed cooldown');tickAttackClock(timer*.5+.001);
  check(game.shots.length===2&&close(game.shots[1].damage,full)&&!data[key],'next normal attack');
 }
 function checks(){
  for(const id of ['bow','staff'])for(const auto of [false,true])for(const rank of [0,1,3])sequence(id,auto,rank);
  for(const id of ['bow','staff']){
   fresh(id,true);game.autoBattleDriving=true;die();check(game.autoInterlude?.kind==='retry','retry missing');
   game.autoInterlude.left=.01;update(.04);check(game.status==='running'&&!game.autoInterlude,'dry retry blocked');
   game.autoBattleDriving=true;clearFloor();check(game.autoInterlude?.kind==='advance','advance missing');
   game.autoInterlude.left=.01;update(.04);check(game.status==='running'&&!game.autoInterlude&&data.floor===2,'dry advance blocked');
  }
  function route(weapon,levels,fields,expected){
   fresh(weapon,false,{floor:zoneEnd(2)+1,cleared:zoneEnd(2),...fields});
   for(const [key,lv]of Object.entries(levels))data[DISCIPLINES[key].xp]=skillXpThreshold(lv);
   const goal='ammo:'+ammunitionResource()+':48',old=JSON.stringify(data),plan=preparationPlan(goal);
   check(!plan.steps.some(s=>s.blocked)&&plan.steps.at(-1).activity===expected,'bad recipe '+JSON.stringify(plan.steps));
   check(old===JSON.stringify(data),'planner changed stock');
  }
  route('staff',{warding:10,scavenging:5},{cloth:591},'rune');
  route('staff',{warding:10,scavenging:5},{runicCloth:10,ancientFragments:10},'greaterRune');
  route('bow',{woodworking:10},{},'fletch');
  route('bow',{woodworking:20,blacksmithing:10},{},'steelFletch');
  route('bow',{woodworking:20,blacksmithing:20},{},'mithrilFletch');
  route('staff',{warding:20,woodworking:10,scavenging:10},{},'greaterRune');
  route('staff',{warding:20,woodworking:20,scavenging:20},{},'verdantRune');
 }
 window.basicTest={state,draw,checks,save,
  seed(weapon='bow',auto=false,fields={}){fresh(weapon,auto,fields);return draw()},
  order(){fresh('staff',false,{floor:2,cleared:1,craftGoal:'upgrade:magic:weapon'});check(startIronOrder(data.craftGoal),'order');return draw()},
  side(side){data.hudLayout.side=side;applyHudLayout();resize();return draw()},
  step(n){for(let i=0;i<n;i++)update(.04);return draw()}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(source.includes(seam));rt.serveHTML(source.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:320,height:568},hasTouch:true,isMobile:true,reducedMotion:'reduce'});
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(12000);
  const call=(k,...args)=>p.evaluate(([k,...v])=>basicTest[k](...v),[k,...args]);
  const shot=async name=>{
   if(!process.env.BASIC_SHOTS)return;
   for(let i=0;i<4;i++){await call('draw');await p.waitForTimeout(130)}
   await p.screenshot({path:path.join(rt.resultsDir,'basic-'+name+'.jpg'),quality:93});
  };
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});await call('checks');
  for(const [width,height,side]of [[320,568,'right'],[390,844,'left'],[760,360,'right'],[1280,720,'left']]){
   await p.setViewportSize({width,height});await call('seed','bow',true,{bars:1,logs:2});await call('side',side);
   const s=await call('step',15);assert.ok(s.frame>0&&s.clock===.5&&s.basic);assert.match(s.notice,/50% power/);
   const layout=await p.locator('#ammoNotice').evaluate(el=>{
    const r=el.getBoundingClientRect(),a=document.getElementById('zoneCurrencyHud').getBoundingClientRect();
    return {hit:el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),inside:r.x>=0&&r.right<=innerWidth+1,
     overflow:el.scrollWidth-el.clientWidth,separate:r.left>=a.right||r.right<=a.left||r.top>=a.bottom||r.bottom<=a.top};
   });
   assert.ok(layout.hit&&layout.inside&&layout.separate&&layout.overflow<=1,JSON.stringify({width,layout}));await shot('auto-'+width);
  }
  await p.setViewportSize({width:320,height:568});await call('side','right');await p.tap('#ammoNotice');
  const target=await call('state');assert.equal(target.craftGoal,'ammo:arrows:48');assert.equal(target.gold,45);assert.equal(target.bars,1);
  assert.match(await p.locator('#gameDrawer').innerText(),/8 min supply/);await shot('plan');await p.tap('[data-enter-activity="fletch"]');await p.tap('#skillHold');
  const crafted=await call('state');assert.equal(crafted.arrows,8);assert.equal(crafted.bars,0);assert.equal(crafted.logs,0);
  await p.tap('#delveNav');await call('step',100);
  const loaded=await call('state');assert.equal(loaded.weapon,'bow');assert.equal(loaded.arrows,7);assert.ok(loaded.ammo>0&&!loaded.basic);
  await shot('reloaded');
  await call('order');await p.tap('#ammoNotice');const order=await call('state');
  assert.equal(order.order,'upgrade:magic:weapon');assert.equal(order.craftGoal,order.order);assert.equal(order.gold,45);
  const preview=p.locator('[data-prepare-ammo="runes"]');assert.match(await preview.innerText(),/View supplies/);await preview.tap();
  const viewed=await call('state');assert.equal(viewed.order,order.order);assert.equal(viewed.craftGoal,order.order);assert.equal(viewed.gold,45);
  await p.tap('#drawerClose');
  await call('seed','staff',false,{craftGoal:'ammo:runes:30',floor:6,cleared:5,wardingSkillXp:1710,cloth:591,scraps:10});
  await call('save');await p.reload({timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  assert.equal((await call('state')).craftGoal,'ammo:runes:30');await p.tap('#introDelve');await call('draw');await p.tap('#ammoNotice');
  const kept=await call('state');assert.equal(kept.craftGoal,'ammo:runes:30');assert.equal(kept.next,'rune');
  assert.match(await p.locator('#gameDrawer').innerText(),/5 min supply/);await shot('legacy');assert.deepEqual(errors,[]);
  console.log('Basic shots passed. Twelve manual and Auto power comparisons, cooldown, reload, dry retry and advance, seven tier routes, paid touch refill, safe tracking, four layouts.');
 }finally{if(errors.length)console.error(errors.slice(0,4));await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
