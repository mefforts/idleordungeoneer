// Real HUD and input surfaces with a deterministic stationary camera.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function install(){
 const ui=()=>({
  signal:$('parryButton').dataset.signal,next:$('autoBattleNext').textContent,
  status:$('autoBattleStatus').textContent,tip:$('idleWarning').textContent,
  left:data.ironOrder?.left,key:data.ironOrder?.key,bars:data.bars,gold:data.gold,
  overflow:$('autoBattleNext').scrollWidth-$('autoBattleNext').clientWidth,
  rate:autoBattleClock(),hp:game.player.hp,controlled:autoBattleEngaged()
 });
 window.__smithHud={
  setup(native){
   const p=game.player;
   Object.assign(data,{combatView3D:native,autoBattle:true});
   Object.assign(game,{autoBattleDriving:true,manualPaused:false,menuPaused:false,autoManualUntil:0,
    keys:{},autoDecision:{label:'Engage',x:0,y:0,until:game.frame+.1},spawnTimer:999,attackTimer:99});
   Object.assign(p,{invuln:0,hitInvuln:0,vx:0,vy:0,dashTime:0,dashGuard:0,parry:null});
   const e=game.enemies.find(q=>q.visualType===3);game.enemies=[e,...game.enemies.filter(q=>q!==e)];
   for(const q of game.enemies)Object.assign(q,{contact:2,speed:0,cast:null,charge:null,stagger:0});
   Object.assign(e,{x:p.x+26,y:p.y+4,contact:.22,rad:13});
   game.hostileShots=[];$('toastStack').replaceChildren();refreshUI();render();return ui();
  },
  cue(){
   const a=parryFrame();render();return {...ui(),subject:a?.kind||'',bright:a?.timing===true,hit:a?.source===game.enemies[0]};
  },
  moving(){
   const p=game.player,e=game.enemies[0];p.vx=1;e.x=p.x+46;e.contact=0;
   const a=parryFrame();
   return {moving:!!parryForecast(.3),planted:!!parryForecast(.3,true),cue:!!a,signal:ui().signal};
  },
  crossing(){
   const p=game.player,e=game.enemies[0];e.x=p.x+35;
   const s={x:p.x+56,y:p.y-6,rad:4,vx:-175,vy:0,owner:e,life:2,damage:12};
   game.hostileShots=[s];
   const a=parryFrame(),moving=parryForecast(.3);
   game.hostileShots=[];p.vx=0;
   return {subject:a?.kind,planted:a?.source===s,moving:moving?.kind,signal:ui().signal};
  },
  order(){
   for(const e of game.enemies)e.contact=2;
   Object.assign(data,{cleared:4,floor:5,gold:285,zoneMaterials:7,ore:0,bars:0,idleJobs:[],idleFirstAssigned:true,craftGoal:'upgrade:melee:weapon'});
   data.styles.melee.weapon=1;ensureJobs();data.idleNoticeSlots=idleSlotsUnlocked();
   game.restoringSave=false;game.idleSuspended=false;game.lastJobsAt=Date.now();
   if(!startIronOrder(data.craftGoal))throw Error('Could not begin a normal Iron order');
   refreshUI();render();return ui();
  },
  tick(ms){sessionStorage.clock=String(Date.now()+ms);settleIdleTime();refreshUI();render();return ui();},
  pause(){game.manualPaused=true;refreshUI();return ui();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const script=fs.readFileSync(path.join(__dirname,'scene-direction.cjs'),'utf8');
  const fixture=script.slice(script.indexOf('function fixture()'),script.indexOf('(async()=>'));
  assert(fixture.includes('window.__stageReview'));
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,()=>'('+fixture+')();('+install.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
  p.setDefaultTimeout(120000);p.on('pageerror',e=>errors.push(e.message.slice(0,150)));
  await p.addInitScript(()=>{sessionStorage.clock=String(Date.now());Date.now=()=>Number(sessionStorage.clock)});
  await p.goto(rt.baseURL);await p.tap('#introDelve');
  const run=(fn,...args)=>p.evaluate(([fn,...args])=>__smithHud[fn](...args),[fn,...args]);
  const shoot=name=>p.screenshot({path:path.join(rt.resultsDir,'orders-'+name+'.jpg'),type:'jpeg',quality:95,animations:'disabled'});
  for(const native of [true,false]){
   await p.evaluate(()=>__stageReview.set(0,'','sword',1));
   if(native)await p.waitForFunction(()=>!!__stageReview.ready());
   const start=await run('setup',native),cue=await run('cue');
   assert(start.controlled&&cue.rate===.5&&start.hp===cue.hp);
   assert(cue.hit&&cue.bright&&cue.subject==='body'&&cue.signal==='timing');
   assert.match(cue.tip,/Idle slot after Floor\s1/);
   await shoot(native?'guard':'classic');
   assert.deepEqual(await run('moving'),{moving:true,planted:false,cue:false,signal:'ready'});
   assert.deepEqual(await run('crossing'),{moving:'body',subject:'shot',planted:true,signal:'timing'});
   await run('setup',native);
   await p.tap('#parryButton');
   const shield=await run('cue');
   assert(shield.controlled&&shield.signal==='raised'&&!shield.bright&&shield.rate===.5);
   await run('setup',native);
   const mine=await run('order');
   assert(mine.controlled&&mine.key==='mine'&&mine.left>0);
   assert.match(mine.next,/^Mining · \d+ bars left$/);
   await shoot(native?'mine':'mine-flat');
   const forge=await run('tick',9600);
   assert.equal(forge.key,'forge');assert.match(forge.next,/^Forging · \d+ bars left$/);
   for(const [width,height] of [[844,390],[320,568],[390,844]]){
    await p.setViewportSize({width,height});await p.waitForTimeout(150);
    const s=await run('tick',0);assert(s.overflow<=1&&s.gold===mine.gold);
    if(native)await shoot('forge-'+width);
   }
   const done=await run('tick',3600000);
   assert.equal(done.key,undefined);assert.equal(done.gold,mine.gold);
   assert(done.bars>0&&!/bars? left/.test(done.next));
   const paused=await run('pause');assert(!paused.controlled);
  }
  assert.deepEqual(errors,[]);console.log('Auto guard, two crossing threats, Iron order and phone widths verified in both views.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
