// Exercise actual input, combat stepping, HUD and collision tests in a phone viewport.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs'),{encounterFixture}=require('./encounter-fixture.cjs');
function fixture(){
 let e;
 function setup(kind='charge',auto=false,x=100,y=15){
  const test=window.__encounterTest;
  test.fresh();
  data.autoBattle=auto;
  Object.assign(game,{enemies:[],boss:null,autoBattleDriving:false,autoManualUntil:0,autoDecision:null,
   movementTap:null,phase:0,phaseTarget:zoneBalance().targets[0],spawnTimer:999,menuPaused:false,frame:2});
  const p=game.player;
  Object.assign(p,{x:0,y:35,invuln:0,dashTime:0,dashCooldown:0,dashSerial:0,refundedDashSerial:null});
  e=test.owner(0,true);e.x=x;e.y=p.y+y;
  if(kind==='siege')e.eliteTask={kind,phase:'channel',variant:'marks',age:0,total:0,spawnClock:4,pending:null};
  else test.cast(e,kind);
  refreshUI();
 }
 function state(){
  const p=game.player;
  refreshAutoBattleUI();
  return {x:p.x,hp:p.hp,driving:game.autoBattleDriving,rate:autoBattleClock(),dashes:p.dashSerial||0,
   cooldown:p.dashCooldown,guard:p.dashGuard,refund:p.refundedDashSerial,stagger:e.stagger||0,hpEnemy:e.hp,
   casting:!!(e.cast||e.charge||e.eliteTask),status:$('autoBattleStatus').textContent,next:$('autoBattleNext').textContent};
 }
 window.__interrupt={
  setup,state,step(n=1,dt=.02){for(let i=0;i<n;i++)update(dt);return state();},
  reshape(){resize();refreshAutoBattleUI();render();},
  draw(){
   render();
   return delve3DFailed||delve3D?.sculptureFailed||data.combatView3D===false||
    delve3D?.player?.userData.geometryTier==='combat'&&delve3D.actorMap.get(e)?.userData.sculpture==='guardian';
  },
  filters(){
   setup();
   const p=game.player,c=e.cast,accepted=()=>!!autoBattleInterrupt(),out={};
   out.before=state();out.open=accepted();out.after=state();
   p.dashCooldown=.1;out.cooldown=accepted();p.dashCooldown=0;
   p.dashTime=.1;out.busy=accepted();p.dashTime=0;
   e.uncommon=true;out.uncommon=accepted();e.uncommon=false;
   e.hp=0;out.dead=accepted();e.hp=1000;
   e.stagger=.2;out.staggered=accepted();e.stagger=0;
   e.x=280;out.far=accepted();e.x=100;
   c.type='cleave';out.cleave=accepted();c.type='charge';
   c.windup=.10;out.late=accepted();out.tooLateForHint=!!autoBattleInterrupt({manual:true});
   out.approaching=autoBattleThreats(.32).some(({f})=>f.windup===c&&playerShapeContains(f,p));
   out.early=autoBattleThreats(0).some(({f})=>f.windup===c&&playerShapeContains(f,p));
   c.windup=.5;
   out.wall=!!autoBattleInterrupt({collide:q=>q.x=Math.min(q.x,35)});
   game.hazards=[{owner:e,type:'ground',x:160,y:p.y,r:85,life:1,lingering:true}];
   out.released=accepted();game.hazards=[];
   game.delveVow={floor:data.floor,mask:3,dashes:0};out.vow=state().status;
   game.delveVow=null;game.menuPaused=game.manualPaused=true;out.paused=state().status;
   setup('siege');e.eliteTask.phase='travel';out.travelling=accepted();
   e.eliteTask.phase='channel';e.eliteTask.pending={x:145,y:p.y};e.eliteTask.warn=.03;
   out.releasing=accepted();
   setup('charge',true);p.hp=400;game.healthDrops.push({x:-30,y:35});
   out.healing=autoBattleSteering(.02).label;
   return out;
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  assert.ok(html.includes(seam));
  rt.serveHTML(html.replace(seam,'('+encounterFixture.toString()+')();('+fixture.toString()+')();resize();resetRun();refreshUI();intro();'));
  const page=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(rt.baseURL,{timeout:120000});await page.click('#introDelve');
  const start=(...args)=>page.evaluate(args=>{__interrupt.setup(...args);return __interrupt.state();},args);
  const step=(n,dt)=>page.evaluate(([n,dt])=>__interrupt.step(n,dt),[n,dt]);
  const snap=async name=>{
   await page.waitForFunction(()=>__interrupt.draw(),null,{timeout:90000});
   // The compositor can present the previous WebGL image beneath a new 2D HUD.
   await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>{
    __interrupt.draw();requestAnimationFrame(()=>requestAnimationFrame(()=>done()));
   })));
   await page.screenshot({path:path.join(rt.resultsDir,'interrupt-'+name+'.png')});
  };
  const {before,after,...filters}=await page.evaluate(()=>__interrupt.filters());
  assert.deepEqual(before,after,'planning never spends a dash, alters HP or cancels a cast');
  assert.deepEqual(filters,{open:true,cooldown:false,busy:false,uncommon:false,dead:false,staggered:false,far:false,
   cleave:false,late:false,tooLateForHint:false,approaching:true,early:false,wall:false,released:false,
   vow:'Unbroken intact',paused:'Paused',travelling:false,releasing:false,healing:'Recover'});
  const verifyCounter=s=>{
   assert.equal(s.dashes,1);assert.equal(s.refund,1);assert.equal(s.cooldown,0);
   assert.ok(!s.casting&&s.stagger>0&&s.guard>0&&Math.abs(s.x)>80);
   assert.equal(s.hp,1000);assert.equal(s.hpEnemy,1000);
   assert.equal(s.status,'Counter');assert.equal(s.next,'Dash ready');
  };
  const hint=await start('charge',false,-88,-64);
  assert.equal(hint.status.trim(),'Interrupt');assert.equal(hint.next,'Dash through');
  assert.equal(await page.locator('#autoBattleStatus svg').getAttribute('aria-label'),'up left');
  await snap('phone');
  await page.setViewportSize({width:320,height:640});await page.evaluate(()=>__interrupt.reshape());
  await snap('small');
  for(const id of ['autoBattleStatus','autoBattleNext']){
   const [width,actual]=await page.locator('#'+id).evaluate(el=>[el.clientWidth,el.scrollWidth]);
   assert.ok(width>0&&actual<=width+1,id+' must fit at 320px ('+actual+' / '+width+')');
  }
  await page.setViewportSize({width:390,height:844});await page.evaluate(()=>__interrupt.reshape());
  await page.keyboard.down('w');await page.keyboard.down('a');await step(1);
  await page.keyboard.press('Space');await page.keyboard.up('w');await page.keyboard.up('a');
  verifyCounter(await step(12));
  await snap('counter');
  assert.equal((await step(34)).status,'Manual combat','normal readout returns when refund ring fades');
  await start('charge',true);
  await page.keyboard.down('a');const manual=await step(3);await page.keyboard.up('a');
  assert.ok(!manual.driving&&manual.rate===1&&manual.x<0&&manual.casting&&manual.dashes===0,'actual input has priority over auto '+JSON.stringify(manual));
  await start('charge',true,-88,-64);
  const client=await page.context().newCDPSession(page),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  const drag={id:1,x:110,y:560},b=await page.locator('#dashButton').boundingBox(),button={id:2,x:b.x+b.width/2,y:b.y+b.height/2};
  await touch('touchStart',[{id:1,x:150,y:600}]);await touch('touchMove',[drag]);
  const held=await step(1);assert.ok(!held.driving&&held.rate===1&&held.x<0&&!held.dashes);
  await touch('touchStart',[drag,button]);await touch('touchEnd',[button]);
  verifyCounter(await step(12));await touch('touchEnd',[]);
  for(const kind of ['charge','eruptionTrail','siege']){
   await start(kind,true,-85,-74);
   const first=await step(1);
   assert.ok(first.driving&&first.rate===.5&&first.dashes===1&&first.casting&&first.cooldown>0);
   assert.equal(first.status,'Counter');assert.equal(first.next,'Dash through');
   // Capture the visible half of the normal invulnerability blink.
   await step(7);if(kind==='siege')await snap('auto');
   verifyCounter(await step(17));
  }
  assert.deepEqual(errors,[]);
  console.log('Phone cues, keyboard and touch priority, charge lanes, dash refunds and elite channel interrupts passed.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
