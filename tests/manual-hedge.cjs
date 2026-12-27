// Real moving fronts, keyboard / touch controls and the game's combat clock.
// Only setup and frame advancement are scripted, in this test response.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const scenery=worldScenery;
 let event,owner;
 function read(){
  const p=game.player,status=$('autoBattleStatus'),next=$('autoBattleNext');
  return {hud:status.textContent,note:next.textContent,hp:p.hp,cooldown:p.dashCooldown,spent:event.playerHits.has('hedge0'),
   armed:hedgeStrikeReady(),serial:p.dashSerial,manual:p.manualDashSerial,guard:p.dashGuard,parry:p.parry,
   velocity:[p.vx,p.vy],remaining:p.dashTime,live:!event.done,driven:autoBattleEngaged(),
   overflow:[status,next].some(e=>e.scrollWidth>e.clientWidth+1)};
 }
 function ui(){refreshAutoBattleUI();return read();}
 function prep({horizontal=true,distance=138,offset=0,auto=false,side='right',native=false,terrain=false}={}){
  hideOverlay(true);closeDrawer(false);resetArenaTouch(true);data=defaults();
  Object.assign(data,{combatView3D:native,autoBattle:auto,floor:5,cleared:4,onboardingDone:true,tutorialSeen:true,firstWeaponCrafted:true});
  normalizeProgression();normalizeZone();resetRun();data.hudLayout.side=side;applyHudLayout();
  Object.assign(game,{scene:'combat',status:'running',phase:5,frame:10,phaseTime:1,phaseTarget:1,phaseKills:0,
   keys:{},attackTimer:10,autoManualUntil:0,autoBattleDriving:false,menuPaused:false,manualPaused:false,
   enemies:[],boss:null,camX:0,camY:0,themedEvents:[],hostileShots:[],hazards:[],floaters:[]});
  const p=game.player;
  Object.assign(p,{x:0,y:0,vx:horizontal?0:-1,vy:horizontal?-1:0,dashCooldown:0,dashTime:0,dashGuard:0,invuln:0,parry:null});
  worldScenery=terrain?scenery:()=>[];
  owner=spawnEnemy(true,2);game.boss=owner;
  Object.assign(owner,{name:'THE ELDER GROVE',x:190,y:80,hp:1e5,maxHp:1e5,contact:100,castCooldown:100,speed:0,stagger:0});
  event={owner,type:'walkingHedge',arena:{top:-400,bottom:400,left:-320,right:320},serial:horizontal?0:1,
   damage:30,age:0,total:4.4,kind:0,enemyHits:new Set(),state:{},points:[],path:[],origin:{x:190,y:80},target:{x:0,y:0},playerHits:new Map()};
  if(!setupWalkingHedge(event))throw Error('Invalid test setup');
  const wave=event.hedge.waves[0];event.age=(-distance-wave.start)/wave.speed;
  p[horizontal?'x':'y']+=offset;game.themedEvents=[event];
  $('toastStack').replaceChildren();setScene('combat',false);refreshUI();return ui();
 }
 window.hedgeTest={
  prep,read,ui,
  step(time,dt=.02){
   while(time>1e-8){const d=Math.min(time,dt);tickCombat(d);time-=d;}
   return ui();
  },
  draw(){refreshUI();render();return ui();},
  strike(base=10){
   const old=Math.random,before=owner.hp;
   try{Math.random=()=>.99;dealDamage(owner,base,game.player.x,game.player.y);}finally{Math.random=old;}
   ui();return before-owner.hp;
  },
  auto(){dash('auto');return ui();},
  guard(){pressParry();return ui();},
  block(){parryImpact('shot');return ui();},
  cooldown(){game.player.dashCooldown=1.8;return ui();},
  stop(){game.player.dashTime=0;},
  direction(x,y){game.player.vx=x;game.player.vy=y;},
  reset(){const phase=game.phase;resetRun();game.phase=phase;return hedgeStrikeReady()||game.player.manualDashSerial!==null;},
  next(){game.phase++;return hedgeStrikeReady();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const page=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  page.on('pageerror',e=>errors.push(e.message));await page.goto(rt.baseURL,{timeout:120000});await page.waitForSelector('#introDelve');await page.tap('#introDelve');
  const run=(method,...args)=>page.evaluate(([name,...args])=>hedgeTest[name](...args),[method,...args]);
  const prep=opts=>run('prep',opts),dash=()=>page.keyboard.press('Space');
  const step=(seconds=.25,dt=.02)=>run('step',seconds,dt);
  for(const horizontal of [true,false])for(const dt of [1/60,.04,.08]){
   const init=await prep({horizontal});
   assert.match(init.hud,/Teal gap/);assert.match(init.note,/60%/);
   const key=horizontal?'w':'a';
   await page.keyboard.down(key);await step(.01);await dash();await page.keyboard.up(key);
   const s=await step(.26,dt);assert.equal(s.hp,init.hp);assert.ok(s.armed&&s.live&&!s.spent);
   assert.ok(s.cooldown>2.8&&s.cooldown<3);assert.equal(s.note,'Next hit +60%');
   assert.equal(await run('strike',0),0);assert.equal(await run('strike'),16);assert.equal(await run('strike'),10);
  }
  for(const config of [{distance:220},{distance:18},{offset:76},{offset:-75}]){
   await prep(config);await dash();const result=await step(.38);assert.equal(result.armed,false);
   if(config.offset)assert.ok(result.spent,'guarded thorn contact cannot earn a clean crossing');
  }
  await prep();await run('direction',.707,-.707);await dash();assert.ok(!(await step()).armed);
  await prep();await run('direction',0,1);await dash();assert.ok(!(await step()).armed);
  await prep();await run('auto');await page.keyboard.down('w');assert.ok(!(await step()).armed);await page.keyboard.up('w');
  await prep();await dash();await step(.04);await run('stop');assert.ok(!(await step(.85)).armed);
  await prep();assert.match((await run('cooldown')).note,/Dash in 1\.8s/);assert.ok(!(await step(.88)).armed);
  await prep();await dash();await step();await step(2.3);assert.equal(await run('strike'),10);
  for(const end of ['reset','next']){await prep();await dash();assert.ok((await step()).armed);assert.equal(await run(end),false);}
  await prep();const raised=await run('guard');assert.doesNotMatch(raised.hud,/Teal gap/);
  const parry=await run('block');await dash();const both=await step();assert.equal(both.hud,'Riposte');assert.equal(both.parry.readyAt,parry.parry.readyAt);
  assert.ok(both.armed);assert.equal(await run('strike'),16);assert.equal(await run('strike'),10);
  await page.emulateMedia({reducedMotion:'reduce'});
  for(const width of [320,390])for(const side of ['right','left']){
   await page.setViewportSize({width,height:700});const state=await prep({side});
   assert.ok(!state.overflow);assert.ok(!(await run('cooldown')).overflow);
  }
  await page.setViewportSize({width:390,height:844});await prep({auto:true});
  const client=await page.context().newCDPSession(page),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  const move={id:1,x:108,y:510};
  await touch('touchStart',[{id:1,x:108,y:560}]);await touch('touchMove',[move]);await page.waitForTimeout(80);
  const walking=await step(.02);assert.ok(walking.velocity[1]<-.9&&!walking.driven);
  const box=await page.locator('#dashButton').boundingBox();
  await touch('touchStart',[move,{id:2,x:box.x+box.width/2,y:box.y+box.height/2}]);
  await touch('touchEnd',[]);await page.waitForTimeout(80);
  const crossed=await step();assert.ok(crossed.armed);assert.ok(crossed.serial===crossed.manual);
  assert.deepEqual(errors,[]);console.log('Clean hedge crossings, misses, manual priority, cooldowns, parry, reduced motion and phone controls passed.');
 }finally{if(errors.length)console.log(errors);await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
