const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 // Freeze the animation/game loop for deterministic trial tests, but call the actual game actions.
 update=()=>{};
 window.__vowTest={
  seed(cleared){closeDrawer(false);hideOverlay(true);data=defaults();data.cleared=cleared;data.floor=Math.max(1,cleared);data.combatView3D=false;data.autoBattle=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=data.skillsNudgeSeen=true;data.idleNoticeSlots=2;normalizeProgression();normalizeAutoBattle();normalizeZone();resetRun();game.delveVow=null;game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=false;game.autoInterlude=null;game.enemies=[];setScene('combat',false);refreshUI();},
  open(){openDelveTravel();},
  state(){return {floor:data.floor,cleared:data.cleared,records:JSON.parse(JSON.stringify(data.oathRecords||{})),vow:game.delveVow?{...game.delveVow}:null,status:game.status,auto:!!data.autoBattle,engaged:autoBattleEngaged(),rate:autoBattleRate(),gold:data.gold,essence:data.essence,pending:game.autoInterlude};},
  dash(count,clearCooldown=true){const p=game.player;for(let i=0;i<count;i++){if(clearCooldown)p.dashCooldown=0;dash();}refreshUI();return game.delveVow?.dashes;},
  hit(blocked){const p=game.player;p.dashTime=p.dashGuard=p.dashCooldown=p.invuln=0;p.hitInvuln=0;p.hp=p.maxHp||120;if(blocked)p.dashTime=.2;return hurt(1);},
  complete(seconds){game.frame=game.delveVow.startFrame+seconds;clearFloor();},
  dead(){die();},
  replay(floor){return beginDelveVow(floor,3);},
  normal(floor){return startDelveFloor(floor);},
  verifyCap(){data.cleared=zoneEnd(5);data.oathRecords={};for(let zone=0;zone<6;zone++)data.oathRecords[zoneEnd(zone)]={unbroken:20,measured:20,crown:20};data.oathRecords.bad={crown:1};data.oathRecords['2']={unbroken:2,measured:2,crown:2};data.oathRecords[zoneEnd(7)]={unbroken:2,measured:2,crown:2};normalizeAutoBattle();return {bonus:delveVowBonus(),records:Object.keys(data.oathRecords),rate:autoBattleRate(),early:autoBattleRate(5)};}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const original=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 assert.equal(original.split(seam).length,2);rt.serveHTML(original.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});p.on('pageerror',e=>errors.push(e.message));
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__vowTest&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__vowTest[name](...args),{name,args}),state=()=>call('state');
 await call('seed',0);await call('open');assert.equal(await p.locator('#beginDelveVow').count(),0);assert.equal(await call('replay',5),false);
 await call('seed',5);await call('open');assert.ok(await p.locator('#beginDelveVow').isVisible());assert.equal(await p.locator('[data-vow-bit="1"]').getAttribute('aria-pressed'),'true');
 await p.screenshot({path:rt.resultsDir+'/guardian-oaths-mobile.png'});await p.click('#beginDelveVow');
 let s=await state();assert.equal(s.floor,5);assert.equal(s.cleared,5);assert.equal(s.vow.mask,3);assert.equal(s.auto,true);assert.equal(s.engaged,false);assert.equal(await p.locator('#autoBattleToggle').isDisabled(),true);assert.equal(await p.locator('#autoBattleModeLabel').innerText(),'Crown Trial');assert.equal(await p.locator('#autoBattleRate').innerText(),'Manual only');assert.equal(await p.locator('#autoBattleStatus').innerText(),'Unbroken intact');assert.equal(await p.locator('#autoBattleNext').innerText(),'Dashes 0/12');await p.screenshot({path:rt.resultsDir+'/guardian-oaths-active.png'});
 assert.equal(await call('hit',true),false);assert.equal((await state()).vow.damage,0);
 assert.equal(await call('dash',1),1);assert.equal(await call('dash',2,false),1);
 assert.equal(await call('hit',false),true);assert.equal((await state()).vow.damageBroken,true);
 const before=await state();await call('complete',42);s=await state();assert.equal(s.cleared,5);assert.equal(s.floor,5);assert.equal(s.essence>before.essence,true);assert.equal(s.records['5'].measured,42);assert.equal(s.records['5'].unbroken,undefined);assert.equal(s.rate,.60);assert.equal(s.pending,null);
 await p.click('#vowRetry');s=await state();assert.equal(s.vow.damage,0);assert.equal(s.vow.dashes,0);assert.equal(await call('dash',13),13);assert.equal((await state()).vow.dashBroken,true);
 await call('complete',50);s=await state();assert.equal(s.records['5'].unbroken,50);assert.equal(s.records['5'].measured,42);assert.equal(s.records['5'].crown,undefined);assert.equal(s.rate,.60);
 await p.click('#vowRetry');await call('complete',38);s=await state();assert.equal(s.rate,.61);assert.equal(s.records['5'].crown,38);assert.equal(s.records['5'].unbroken,38);assert.equal(s.records['5'].measured,38);await p.screenshot({path:rt.resultsDir+'/guardian-oaths-crown.png'});
 await p.click('#vowRetry');await call('complete',31);s=await state();assert.equal(s.rate,.61);assert.equal(s.records['5'].crown,31);
 await p.click('#vowReturn');s=await state();assert.equal(s.floor,6);assert.equal(s.cleared,5);assert.equal(s.vow,null);assert.equal(s.auto,true);assert.equal(s.engaged,true);
 assert.equal(await call('replay',5),true);await call('dead');s=await state();assert.equal(s.status,'dead');assert.equal(s.pending,null);assert.equal(s.rate,.61);await p.click('#retryFloor');s=await state();assert.equal(s.vow.mask,3);assert.equal(s.vow.dashes,0);assert.equal(s.vow.damage,0);
 assert.equal(await call('normal',5),true);s=await state();assert.equal(s.vow,null);assert.equal(s.engaged,true);
 // The actual localStorage record is saved and reloads; a partial attempt is not serialized.
 assert.equal(await call('replay',5),true);await p.reload({timeout:120000});await p.waitForFunction(()=>window.__vowTest&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});s=await state();assert.equal(s.records['5'].crown,31);assert.equal(s.vow,null);assert.equal(s.rate,.61);
 const cap=await call('verifyCap');assert.equal(cap.bonus,.05);assert.equal(cap.records.length,6);assert.equal(cap.early,.61);
 assert.deepEqual(errors,[]);console.log('Guardian Oaths: actual manual replay, accepted damage/dashes, separate vs simultaneous merits, replay reward, retry, save reload and capped auto speed all passed',cap);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
