// Trigger real control events on the normal interface. Only the clock and
// encounter fixture are driven manually, so dropped frames cannot choose
// the verdict of a 300 ms timing check.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const p=()=>game.player;
 const read=()=>({parry:p().parry,hp:p().hp,frame:game.frame,signal:$('parryButton').dataset.signal,returnText:$('autoBattleNext').textContent,
  visible:!!$('parryButton').offsetWidth,move:[game.joystick.pointer,game.joystick.x,game.joystick.y],
  driven:autoBattleEngaged(),weapon:data.weaponType,enemy:game.enemies[0]?.hp,shots:game.hostileShots.length});
 const prep=(auto=false,native=false)=>{
  closeDrawer(false);hideOverlay(true);data=defaults();
  Object.assign(data,{combatView3D:native,sculptureDetail:true,autoBattle:auto,onboardingDone:true,tutorialSeen:true,firstWeaponCrafted:true,masteryIntroSeen:true,skillsNudgeSeen:true});
  normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=false;
  game.phase=0;game.phaseTime=.1;game.phaseTarget=14;game.phaseSpawned=1;game.autoManualUntil=0;game.frame=10;
  game.enemies.length=0;game.hostileShots.length=0;game.floaters.length=0;
  const e=spawnEnemy();
  Object.assign(e,{biome:0,x:55,y:-8,rad:13,elite:false,boss:false,uncommon:false,visualType:4,contact:0,stagger:0,speed:80,hp:1000,maxHp:1000});
  $('toastStack').replaceChildren();refreshUI();render();return read();
 };
 window.__lp={
  prep,read,
  advance(dt){game.frame+=dt;refreshAutoBattleUI();render();return read();},
  damage(kind){const e=game.enemies[0];hurtEncounter(e,kind==='body'?e:{},10,kind);refreshAutoBattleUI();render();return read();},
  suppress(key){game[key]=true;const ok=pressParry();game[key]=false;return ok;},
  swing(){
   const e=game.enemies[0],before=e.hp,rng=Math.random;
   try{Math.random=()=>.99;dealDamage(e,10,p().x,p().y);}finally{Math.random=rng;}
   refreshAutoBattleUI();render();return before-e.hp;
  },
  reset(){resetRun();return read();},
  step(dt){tickCombat(dt);refreshAutoBattleUI();render();return read();},
  shot(){
   const e=game.enemies[0];e.x=192;game.attackTimer=4;
   game.hostileShots.push({x:-44,y:0,rad:4,vx:185,vy:0,owner:e,life:2,damage:12});
   refreshAutoBattleUI();render();return read();
  },
  near(){const e=game.enemies[0];e.x=14;e.y=0;game.attackTimer=4;refreshAutoBattleUI();render();return read();},
  guard(){return pressParry();},
  dot(){hurt(10,{dot:true});refreshAutoBattleUI();return read();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.setDefaultTimeout(90000);
  p.on('pageerror',e=>{if(errors.length<5)errors.push(e.message);});
  await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introDelve');
  const test=(method,...args)=>p.evaluate(([m,...a])=>__lp[m](...a),[method,...args]),read=()=>test('read');
  const snap=async label=>{if(process.env.PARRY_SHOTS)await p.screenshot({path:path.join(rt.resultsDir,'parry-'+label+'.jpg'),type:'jpeg',quality:95});};
  const start=await test('prep',true);assert.ok(start.visible&&start.driven);
  await p.tap('#parryButton');assert.equal((await read()).signal,'raised');assert.equal((await read()).driven,false);
  await test('advance',.301);const late=await test('damage','shot');assert.ok(late.hp<start.hp&&late.parry.caught<0);
  for(const kind of ['body','shot','charge','cleave']){
   const a=await test('prep');await p.keyboard.press('f');await test('advance',.299);
   const ok=await test('damage',kind);assert.equal(a.hp,ok.hp);assert.equal(ok.signal,'caught');assert.match(ok.returnText,/60%/);
   assert.ok((await test('damage',kind)).hp<a.hp,'second hit still lands');
   assert.equal(await test('swing'),16);assert.equal(await test('swing'),10);
   assert.equal(await test('guard'),false);
  }
  await test('prep');await test('guard');assert.ok((await test('dot')).hp<start.hp);
  await test('prep');await test('guard');assert.ok((await test('damage','floor')).hp<start.hp);
  await test('prep');await test('guard');await test('damage','body');await test('advance',2.21);assert.equal(await test('swing'),10);
  await test('prep');for(const flag of ['manualPaused','menuPaused','customizing','autoInterlude'])assert.equal(await test('suppress',flag),false);
  await test('guard');assert.equal((await test('reset')).parry,null);
  await test('prep');const danger=await test('shot');assert.equal(danger.signal,'timing');await snap('timing');
  await p.tap('#parryButton');await test('step',.04);await snap('raised');
  const hit=await test('step',.16);assert.equal(hit.shots,0);assert.equal(hit.hp,danger.hp);assert.ok(hit.parry.caught>0);await snap('return');
  await test('prep');await test('near');await test('guard');const body=await test('step',.02);assert.equal(body.hp,start.hp);assert.ok(body.parry.caught>0);
  await test('prep');
  const client=await p.context().newCDPSession(p);
  const touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  const b=await p.locator('#parryButton').boundingBox(),move={id:1,x:157,y:570};
  await touch('touchStart',[{id:1,x:90,y:570}]);await touch('touchMove',[move]);await p.waitForTimeout(60);
  const walking=await read();assert.ok(walking.move[1]>.25);
  await touch('touchStart',[move,{id:2,x:b.x+b.width/2,y:b.y+b.height/2}]);
  const second=await read();assert.deepEqual(second.move,walking.move);assert.equal(second.signal,'raised');await touch('touchEnd',[]);
  await p.tap('#quickSettings');assert.ok(await p.locator('#combatViewToggle').isVisible());
  await p.tap('#combatViewToggle');
  if(await p.locator('#sculptureViewToggle').isVisible()){
   await p.tap('#sculptureViewToggle');assert.equal(await p.locator('#sculptureViewToggle').innerText(),'Lite');
  }
  await snap('settings');await p.tap('#drawerClose');
  assert.deepEqual(errors,[]);console.log('Direct hits, late input, recovery, one return, misses, damage over time, multi-touch, manual control and settings passed.');
 }finally{if(errors.length)console.log(errors);await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
