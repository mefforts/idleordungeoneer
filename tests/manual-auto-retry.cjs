/* Real pointer and key events. Advance only the game's ordinary update clock. */
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 function state(){
  return {status:game.status,phase:game.phase,auto:data.autoBattle,engaged:autoBattleEngaged(),pending:game.autoInterlude?.kind||null,
   rate:autoBattleClock(),left:game.autoInterlude?.left,label:$('autoDefeatStatus')?.innerText,scene:game.scene,
   overlay:!$('overlay').classList.contains('hidden'),drawer:drawerKind,lesson:!!game.autoRetryLesson,repair:!!game.restoringSave,
   gold:data.gold,sigils:dungeonShopFor().currency,xp:data.dungeoneeringXp,hasFocus:document.hasFocus(),vow:activeDelveVow()?.mask};
 }
 window.__manual={
  state,
  step(n){for(let i=0;i<n;i++)update(.04);refreshUI();render();return state();},
  wave(){
   while(game.phaseKills<game.phaseTarget){const e=spawnEnemy();game.phaseSpawned++;e.hp=0;onKill(e);}
   if(!(game.transition>0))throw Error('Encounter was not complete');
   nextPhase();collectAllGroundLoot();save();refreshUI();return state();
  },
  die(){game.autoBattleDriving=autoBattleEngaged();game.player.hp=0;die();return state();},
  pause(active){game.manualPaused=game.menuPaused=active;},
  ammo(empty){data.weaponType=empty?'bow':'sword';data.ammoCharges.arrows=0;data.arrows=0;},
  attention(kind,on){
   if(on)Object.defineProperty(document,kind,{configurable:true,value:kind==='hidden'?true:()=>false});else delete document[kind];
   if(kind==='hidden')document.dispatchEvent(new Event('visibilitychange'));
   else window.dispatchEvent(new Event(on?'blur':'focus'));
  },
  drawer(open){if(open)openDrawer('gear');else closeDrawer(false);},
  back(){closeDrawer(false);setScene('combat',true);},
  vow(){data.cleared=5;return beginDelveVow(5,1);}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(7000);
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const call=(key,...args)=>p.evaluate(([key,...args])=>__manual[key](...args),[key,...args]);
  const step=n=>call('step',n),read=()=>call('state'),press=async()=>{await p.keyboard.down('d');const result=await call('die');await p.keyboard.up('d');return result;};
  const saved=state=>[state.gold,state.sigils,state.xp];
  const title=await step(151);assert.equal(title.status,'ready');
  await p.tap('#introDelve');assert.equal((await press()).pending,null);
  assert.equal((await step(160)).status,'dead');assert.equal(await p.locator('#stayDefeated').count(),0);
  await p.tap('#retryFloor');await p.tap('#autoBattleToggle');
  assert.equal((await call('wave')).phase,1);
  await p.keyboard.down('d');const death=await call('die');
  assert.equal(death.pending,'manual');assert.match(death.label,/wave 2 in 4s/);assert.equal(death.hasFocus,true);
  assert.equal((await step(140)).left,4,'a held movement key must pause takeover');
  await p.keyboard.up('d');assert.equal((await step(74)).status,'dead');
  await p.keyboard.press('Tab');assert.equal((await step(50)).status,'dead');
  assert.match((await read()).label,/2s/);
  await p.keyboard.press('Shift+Tab');
  for(const [width,height] of [[320,640],[390,844],[568,320],[844,390],[1280,800]]){
   await p.setViewportSize({width,height});
   await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
   const clipped=await p.evaluate(()=>{
    const bounds=document.getElementById('overlayCard').getBoundingClientRect();
    const buttons=['stayDefeated','resumeDefeat','retryFloor','deathSkills'];
    return buttons.filter(id=>{
     const b=document.getElementById(id),{x,y,width:w,height:h}=b.getBoundingClientRect();
     return h<43.9||y<bounds.y-1||y+h>bounds.bottom+1||y<0||x<0||y+h>innerHeight+1||x+w>innerWidth+1||!b.contains(document.elementFromPoint(x+w/2,y+h/2));
    });
   });
   if(process.env.RETRY_REVIEW)await p.screenshot({path:path.join(rt.resultsDir,'auto-manual-'+width+'.png')});
   assert.deepEqual(clipped,[],width+'px defeat controls');
  }
  await p.setViewportSize({width:390,height:844});
  const client=await p.context().newCDPSession(p),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  const r=await p.locator('#stayDefeated').boundingBox();
  await touch('touchStart',[{id:1,x:r.x+r.width/2,y:r.y+r.height/2}]);
  assert.equal((await step(140)).left,4);await touch('touchCancel',[]);
  for(const kind of ['hidden','hasFocus']){
   await call('attention',kind,true);assert.equal((await step(160)).left,4);
   await call('attention',kind,false);assert.equal((await step(99)).status,'dead');
  }
  await call('pause',true);assert.equal((await step(150)).left,4);await call('pause',false);
  await call('ammo',true);assert.match((await step(160)).label,/ammo/);
  await call('ammo',false);assert.equal((await step(99)).status,'dead');
  const recovered=await step(2);
  assert.equal(recovered.phase,1);assert.equal(recovered.pending,null);assert.equal(recovered.status,'running');
  assert.equal(recovered.engaged,true);assert.equal(recovered.rate,.5);assert.equal(recovered.lesson,false);
  assert.deepEqual(saved(recovered),saved(death));
  await press();await p.tap('#stayDefeated');
  const stay=await step(175);assert.equal(stay.status,'dead');assert.equal(stay.auto,true);assert.equal(stay.pending,null);
  await p.locator('#resumeDefeat').press('Enter');assert.equal((await read()).phase,1);
  await press();await p.tap('#deathSkills');const working=await step(175);
  assert.equal(working.pending,null);assert.equal(working.scene,'mine');assert.equal(working.drawer,'skills');
  await call('back');assert.equal((await step(175)).status,'dead');await p.tap('#resumeDefeat');
  await press();await call('drawer',true);assert.equal((await step(160)).status,'dead');
  await call('drawer',false);const paused=await step(160);assert.equal(paused.overlay,true);assert.equal(paused.pending,null);
  await p.tap('#resumeDefeat');await press();await p.tap('#retryFloor');assert.equal((await read()).phase,0);
  const first=await press();assert.match(first.label,/wave 1/);assert.equal((await step(105)).phase,0);assert.equal((await read()).engaged,true);
  await call('wave');await press();await p.reload({timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const waiting=await step(160);assert.equal(waiting.status,'ready');assert.equal(waiting.pending,null);
  await p.tap('#introDelve');assert.equal((await read()).phase,1);
  assert.equal(await call('vow'),true);const vowed=await press();assert.equal(vowed.pending,null);
  assert.equal((await step(160)).status,'dead');await p.tap('#retryFloor');assert.equal((await read()).vow,1);
  assert.deepEqual(errors,[]);
  console.log('Manual Auto retries passed: first wave, reached boss, held touch and keyboard, pauses, focus, ammo, Stay, Skills, drawer, direct choices, reload, Vow and Auto off.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
