// The telegraph uses simulation time, the player's reaction uses wall time.
// Exercise the same drawing hook between combat steps as a real canvas frame.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const prepare=(speed=1)=>{
  closeDrawer(false);hideOverlay(true);data=defaults();
  Object.assign(data,{autoBattle:false,combatView3D:false,onboardingDone:true,tutorialSeen:true,firstWeaponCrafted:true});
  normalizeProgression();normalizeZone();resetRun();
  data.timeRates.delve=Math.min(speed,1);data.devSpeedUnlocked=speed>1;game.devSpeed=Math.max(1,speed);
  Object.assign(game,{scene:'combat',status:'running',manualPaused:false,menuPaused:false,keys:{},frame:1,
   phase:0,phaseTime:.1,phaseTarget:14,phaseSpawned:1,spawnTimer:999,attackTimer:999,autoManualUntil:0,
   enemies:[],hostileShots:[],floaters:[]});
  Object.assign(game.player,{dashGuard:0,hitInvuln:0});
  const e=spawnEnemy();
  Object.assign(e,{x:20,y:0,rad:13,speed:0,contact:.60,stagger:0,hp:1000,maxHp:1000,
   boss:false,elite:false,uncommon:false,champion:false,bossElite:false,cast:null,charge:null});
  refreshAutoBattleUI();return e;
 };
 const read=()=>{
  const p=game.player,e=game.enemies[0],q=parryFrame(),signal=$('parryButton').dataset.signal;
  return {x:p.x,y:p.y,hp:p.hp,move:game.joystick.x,hurt:p.invuln,enemy:e.hp,parry:p.parry,
   kind:q?.kind,bright:q?.timing,signal,status:$('autoBattleStatus').textContent};
 };
 window.__timing={
  read,
  trial(fps,speed,start,lag){
   const e=prepare(speed),p=game.player,scale=delvingTimeMultiplier();
   hurtEncounter(e,e,10,'body');
   const before=p.hp;
   let pale,now,at,guard,accepted,t=0;
   for(let frame=1;frame<=fps*3;frame++){
    t=frame/fps;
    tickCombat(scale/fps);
    const cue=parryFrame();
    if(cue&&!cue.timing)pale??=t;
    if(cue?.timing&&$('parryButton').dataset.signal==='timing')now??=t;
    at??=start==='pale'?pale:now;
    if(at&&guard===undefined&&t>=at+lag-1e-8){
     guard=t;accepted=pressParry();
    }
    if(p.hp<before||p.parry?.caught>=0)break;
   }
   return {fps,speed,scale,start,lag,guard,accepted,pale,now,t,before,...read()};
  },
  overlap(){
   const e=prepare(),p=game.player;
   p.invuln=p.hitInvuln=.181;const early=pressParry();
   p.hitInvuln=0;const protectedByOther=pressParry();
   p.invuln=p.hitInvuln=.18;p.dashGuard=.05;const dash=pressParry();p.dashGuard=0;
   const opened=pressParry(),w=p.parry,hp=p.hp;
   hurtEncounter(e,e,10,'body');
   const ignored=p.hp===hp&&w.caught<0;
   tickCombat(.17);tickCombat(.131);hurtEncounter(e,e,10,'body');
   return {early,protectedByOther,dash,opened,ignored,miss:p.hp<hp&&w.caught<0,lock:w.readyAt-w.opened};
  },
  threats(){
   const e=prepare(),p=game.player;
   const probe=()=>{const q=parryFrame();return q?[q.kind,game.enemies.indexOf(q.source),q.timing]:null;};
   Object.assign(e,{contact:0,x:56,speed:80});p.vx=-1;
   const retreat=probe();p.vx=1;const closing=probe();
   p.vx=0;e.x=20;e.speed=0;e.contact=.26;
   game.enemies.push(...[.44,.13,.21].map((contact,i)=>({...e,x:i*6-14,contact})));
   const pack=probe();game.enemies[2].hp=0;const second=probe();game.enemies=[e];
   e.x=160;e.contact=1;
   const s={x:90,y:0,vx:-180,vy:0,rad:4,life:.1,owner:e};
   game.hostileShots=[s];const spent=probe();s.life=1;const preShot=probe();p.vx=1;const shot=probe();
   game.hostileShots=[];p.vx=0;
   e.charge={angle:Math.PI,remaining:25};const short=probe();e.charge.remaining=240;const charge=probe();
   e.charge=null;e.cast={type:'cleave',origin:{x:160,y:0},windup:.22,angle:Math.PI,reach:180,halfAngle:.32};
   const cleave=probe();p.vx=-1;const outside=probe();p.vx=0;
   game.menuPaused=true;const menu=probe();game.menuPaused=false;
   data.autoBattle=true;const auto=probe();const driven=autoBattleEngaged();
   return {retreat,closing,pack,second,spent,preShot,shot,short,charge,cleave,outside,menu,auto,driven};
  },
  movement(){
   const e=prepare();e.x=85;e.contact=0;game.attackTimer=.35;
   refreshUI();render();return read();
  },
  step(n){while(n-->0){tickCombat(.02);parryFrame();}return read();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const page=await rt.browser.newPage({viewport:{width:320,height:568},hasTouch:true,isMobile:true});
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(rt.baseURL,{timeout:120000});await page.tap('#introDelve');
  const call=(key,...a)=>page.evaluate(([key,...a])=>__timing[key](...a),[key,...a]);
  const close=(actual,expected)=>assert.ok(Math.abs(actual-expected)<1e-7,actual+' vs '+expected);
  for(const fps of [25,60])for(const speed of [.5,1,2]){
   for(const [start,lag] of [['now',.2/speed],['pale',.28],['pale',.35]]){
    if(speed===2&&start==='pale')continue;
    const q=await call('trial',fps,speed,start,lag);
    assert.ok(q.pale<q.now&&q.now<q.guard&&q.guard<q.t&&q.accepted&&q.parry.caught>=0,JSON.stringify(q));
    assert.ok((q.t-q.now)*speed>=.30-speed/fps-1e-7,JSON.stringify(q));
    close(q.before,q.hp);close(q.scale,speed);close(q.parry.until-q.parry.opened,.30);
    close(q.parry.readyAt-q.parry.caught,1.8);
   }
  }
  const overlap=await call('overlap');close(overlap.lock,3.6);
  assert.ok(!overlap.early&&!overlap.protectedByOther&&!overlap.dash&&overlap.opened&&overlap.ignored&&overlap.miss);
  assert.deepEqual(await call('threats'),{retreat:null,closing:['body',0,true],pack:['body',2,true],second:['body',3,true],
   spent:null,preShot:['shot',-1,false],shot:['shot',-1,true],short:null,charge:['charge',0,true],
   cleave:['cleave',0,true],outside:null,menu:null,auto:null,driven:true});
  const initial=await call('movement');
  const cdp=await page.context().newCDPSession(page);
  const touch=(type,touchPoints)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints});
  const move={x:150,y:360,id:1},b=await page.locator('#parryButton').boundingBox();
  await touch('touchStart',[{x:80,y:360,id:1}]);await touch('touchMove',[move]);
  const walking=await call('step',2);assert.ok(walking.move>.25&&walking.x>0&&walking.bright,JSON.stringify(walking));
  await touch('touchStart',[move,{x:b.x+b.width/2,y:b.y+b.height/2,id:2}]);
  const raised=await call('read');assert.equal(raised.signal,'raised');assert.equal(raised.status,'Guard up');
  const caught=await call('step',14);assert.ok(caught.parry.caught>0&&caught.signal==='caught',JSON.stringify(caught));
  const hit=await call('step',2);assert.ok(hit.x>walking.x&&hit.move===walking.move&&hit.hp===initial.hp);
  assert.ok(hit.parry.spent>=hit.parry.caught&&hit.enemy<initial.enemy,JSON.stringify(hit));
  await touch('touchEnd',[]);
  await call('movement');await page.keyboard.down('d');await call('step',2);
  await page.keyboard.press('f');const keys=await call('step',16);await page.keyboard.up('d');
  assert.ok(keys.x>walking.x&&keys.parry.caught>0&&keys.enemy<initial.enemy);
  assert.deepEqual(errors,[]);console.log('25/60 Hz prelude, timing, 280/350 ms reactions, recovery, crowd, projectiles, Auto, keyboard and two-thumb running ripostes passed.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
