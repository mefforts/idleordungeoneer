const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
const fixture=()=>{
 window.__autoBattleTest={
  state(){return {x:game.player.x,y:game.player.y,mode:game.autoBattleDriving,clock:delvingTimeMultiplier(),phase:game.phase,status:game.status,kills:game.runKills,pending:game.autoInterlude,ammo:ammunitionCharge(),using3D:!!delve3D&&!delve3DFailed&&data.combatView3D!==false,rate:autoBattleRate(),position3D:delve3D?{x:delve3D.player.position.x,z:delve3D.player.position.z}:null};},
  quiet(){game.enemies=[];game.spawnTimer=999;game.phaseTarget=999;game.player.x=game.player.y=0;game.camX=game.camY=0;game.autoDecision=null;},
  spawn(){game.enemies=[];const e=spawnEnemy();e.x=0;e.y=-135;e.hp=e.maxHp=22;e.speed=0;game.attackTimer=0;return e;},
  pause(){game.manualPaused=game.menuPaused=true;},resume(){game.manualPaused=game.menuPaused=false;},
  autoStep(seconds){const initial=game.frame;for(let i=0;i<Math.round(seconds/.03);i++)update(.03);return game.frame-initial;},
  killAtWave(phase){game.phase=phase;game.transition=0;game.autoBattleDriving=true;die();},
  complete(){game.autoBattleDriving=true;clearFloor();},
  jumpWait(){if(game.autoInterlude)game.autoInterlude.left=0;updateAutoBattleInterlude(.1);},
  milestone(n){data.cleared=n;return autoBattleRate();},
  setAmmoEmpty(){data.weaponType='bow';data.arrows=0;data.ammoCharges.arrows=0;},
  ammoAvailable(){data.arrows=1;},
  doctrine(n,key){data.cleared=n;data.autoBattleProfile=key;normalizeAutoBattle();return autoBattleProfile().name;},
  hazard(){game.enemies=[];game.player.x=game.player.y=0;game.player.invuln=0;game.player.dashCooldown=0;game.player.dashTime=0;game.player.hp=game.player.maxHp;game.autoDecision=null;game.hazards=[{shape:'circle',type:'ground',x:0,y:0,r:75,life:2,total:2,age:0,delay:.22,singleHit:true,damage:30}];},
  health(){return {hp:game.player.hp,max:game.player.maxHp,dash:game.player.dashCooldown,rad:Math.hypot(game.player.x,game.player.y)};},
  projection(){if(!delve3D)return null;render();const d=delve3D,x=game.camX+73,y=game.camY-91,z=new THREE.Vector3(x,0,y*DELVE_3D_Z).project(d.camera);return {x:(z.x+1)*game.viewWidth/2-game.viewWidth/2,y:(1-z.y)*game.viewHeight/2-game.viewHeight/2,zoom:delveCameraState?.zoom||1};}
 };
};
(async()=>{const rt=await createRuntime();try{
 const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();\nresize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,deviceScaleFactor:1}),errors=[];
 p.on('pageerror',e=>errors.push(e.message));rt.serveHTML(html);await p.goto(rt.baseURL);await p.click('#introDelve');
 await p.waitForTimeout(400);
 const state=()=>p.evaluate(()=>__autoBattleTest.state());
 let s=await state();assert.equal(s.clock,1);assert.equal(s.mode,false);
 assert.ok(await p.locator('#autoBattleControls').isVisible());
 // Coordinate alignment on supported WebGL devices.
 const projection=await p.evaluate(()=>__autoBattleTest.projection());if(projection){assert.ok(Math.abs(projection.x-73*projection.zoom)<.01);assert.ok(Math.abs(projection.y+91*projection.zoom)<.01);await p.screenshot({path:rt.resultsDir+'/auto-battle-3d-mobile.png'});}
 // The classic mode stays available; run simulation probes there for speed.
 await p.click('#quickSettings');
 await p.click('#combatViewToggle');assert.equal(await p.locator('#combatViewToggle').innerText(),'2D');
 assert.ok(await p.locator('#sculptureViewToggle').isHidden());
 await p.click('#drawerClose');
 await p.evaluate(()=>{__autoBattleTest.quiet();__autoBattleTest.spawn()});
 await p.click('#autoBattleToggle');
 assert.equal((await state()).clock,.5);await p.evaluate(()=>__autoBattleTest.autoStep(10));s=await state();
 assert.ok(s.kills>0||s.y<-10,'Controller should pursue or kill its target');
 await p.keyboard.down('d');await p.waitForTimeout(180);assert.equal((await state()).clock,1);
 await p.keyboard.up('d');await p.waitForTimeout(600);assert.equal((await state()).clock,.5);
 await p.click('#quickGear');const paused=await state();await p.waitForTimeout(200);const pausedLater=await state();assert.equal(pausedLater.x,paused.x);assert.equal(pausedLater.y,paused.y);await p.click('#drawerClose');
 await p.evaluate(()=>{__autoBattleTest.killAtWave(2)});s=await state();assert.equal(s.status,'dead');assert.equal(s.pending.phase,2);
 await p.evaluate(()=>__autoBattleTest.jumpWait());s=await state();assert.equal(s.status,'running');assert.equal(s.phase,2);
 await p.evaluate(()=>__autoBattleTest.complete());assert.equal((await state()).pending.kind,'advance');await p.evaluate(()=>__autoBattleTest.jumpWait());assert.equal((await state()).phase,0);assert.equal((await state()).status,'running');
 assert.deepEqual(await p.evaluate(()=>[0,1,5,15,315].map(n=>__autoBattleTest.milestone(n))),[.5,.55,.60,.65,.85]);
 // Earned profiles can be selected without giving stats and are persisted in Settings.
 assert.equal(await p.evaluate(()=>__autoBattleTest.doctrine(0,'reaver')),'Wayfarer');
 assert.equal(await p.evaluate(()=>__autoBattleTest.doctrine(15,'reaver')),'Reaver');
 await p.click('#quickSettings');assert.equal(await p.locator('#autoDoctrine').inputValue(),'reaver');
 assert.equal(await p.locator('#autoDoctrine option[value="salvager"]').isDisabled(),true);
 await p.locator('#autoDoctrine').selectOption('sentinel');assert.match(await p.locator('#autoDoctrineDescription').innerText(),/survival/);
 await p.click('#drawerClose');assert.equal(await p.evaluate(()=>__autoBattleTest.doctrine(15,'sentinel')),'Sentinel');
 // Actual simulation, not just planner scoring: do not remain in a marked area.
 await p.evaluate(()=>{__autoBattleTest.quiet();__autoBattleTest.hazard();__autoBattleTest.autoStep(1.3);});
 const dodged=await p.evaluate(()=>__autoBattleTest.health());assert.ok(dodged.rad>75&&dodged.hp===dodged.max&&dodged.dash>0,'automatic dash did not leave a real hazard '+JSON.stringify(dodged));
 await p.evaluate(()=>{__autoBattleTest.quiet();__autoBattleTest.setAmmoEmpty()});let frame=await p.evaluate(()=>__autoBattleTest.autoStep(1));assert.ok(frame<.05,'Empty ammunition waits rather than dying');await p.evaluate(()=>__autoBattleTest.ammoAvailable());frame=await p.evaluate(()=>__autoBattleTest.autoStep(1));assert.ok(frame>.1);
 await p.click('#autoBattleToggle');assert.equal((await state()).clock,1);
 for(const size of [{width:320,height:844},{width:844,height:390}]){await p.setViewportSize(size);await p.waitForTimeout(100);const b=await p.locator('#autoBattleControls').boundingBox();assert.ok(b.x>=0&&b.y>=0&&b.x+b.width<=size.width+1&&b.y+b.height<=size.height+1);const dash=await p.locator('#dashButton').boundingBox();if(dash)assert.ok(b.x+b.width<=dash.x+1||b.y+b.height<=dash.y||dash.x+dash.width<=b.x||dash.y+dash.height<=b.y,'Auto controls must not overlap dash');}
 assert.deepEqual(errors,[]);console.log('Auto battle: manual handoff, clock milestones, combat pursuit, retry/advance, ammunition, menu pause, 3D projection and mobile layout passed');
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
