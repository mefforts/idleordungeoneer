const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realProduction=advanceProduction,realActive=advanceActiveWork;let productionFrozen=true;
 // Hold both real work clocks while tapping through the choice UI. Explicit
 // production and interval checks call the actual routines below.
 advanceActiveWork=(...args)=>productionFrozen?undefined:realActive(...args);
 advanceProduction=(...args)=>productionFrozen?{mined:0,smelted:0}:realProduction(...args);
 window.__paths={
  fresh(level=1,gold=100){closeDrawer(false);hideOverlay(true);data=defaults();data.floor=6;data.cleared=5;data.gold=gold;data.blacksmithXp=skillXpThreshold(level);data.skillXpCurveVersion=1;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=data.skillsNudgeSeen=true;normalizeProgression();normalizeZone();ensureJobs();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.enemies=[];setScene('combat',false);refreshUI();},
  open(){openWorkshop('blacksmithing','gather');},
  state(){return {path:workshopPath('blacksmithing'),rank:workshopPathRank('blacksmithing'),gold:data.gold,idle:skillInterval('mine',false),active:skillInterval('mine',true),idleFraction:(data.jobTimers.mine||0)/skillInterval('mine',false),activeFraction:(game.activeClockMs-game.lastActiveAt?.mine)/(1000*skillInterval('mine',true)),ore:data.ore,xp:data.blacksmithXp,other:workshopPath('woodworking'),wood:skillInterval('wood',false)};},
  seedPartial(){data.jobTimers.mine=skillInterval('mine',false)*.64;game.lastActiveAt={...(game.lastActiveAt||{}),mine:game.activeClockMs-skillInterval('mine',true)*1000*.39};return this.state();},
  select(id){return chooseWorkshopPath('blacksmithing',id);},
  production(seconds){data.idleJobs=['mine',''];ensureJobs();data.jobTimers.mine=0;data.ore=0;return {...realProduction(seconds,1),state:this.state()};},
  training(id){data.blacksmithXp=skillXpThreshold(8);data.workshopPaths.blacksmithing=id;const preview=workTrainingXp('mine');const gained=awardDisciplineXp('blacksmithing',SKILLS.mine.gain,1,SKILLS.mine.xp);return {preview,gained};},
  old(){delete data.workshopPaths;normalizeWorkshopPaths();return this.state();},
  malformed(){data.workshopPaths={blacksmithing:'__proto__',woodworking:'industry',unknown:'craft'};normalizeWorkshopPaths();return {...data.workshopPaths};},
  save(){save();}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(html.split(seam).length,2);rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});p.on('pageerror',e=>errors.push(e.message));
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__paths&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__paths[name](...args),{name,args}),near=(x,y,eps=1e-6)=>assert.ok(Math.abs(x-y)<eps,JSON.stringify({actual:x,expected:y}));
 await call('fresh');assert.equal(await call('select','industry'),false);await call('open');await p.locator('.workshop-paths summary').tap();assert.match(await p.locator('.workshop-paths').innerText(),/Reach level 5/);assert.equal(await p.locator('[data-workshop-path]').count(),0);
 await call('fresh',5);await call('open');const base=await call('seedPartial');
 if(!await p.locator('.workshop-paths').evaluate(e=>e.open))await p.locator('.workshop-paths summary').tap();
 await p.locator('[data-workshop-path="industry"]').tap();let state=await call('state');assert.equal(state.path,'industry');assert.equal(state.gold,100);near(base.idle/state.idle,1.12);near(base.active,state.active);near(state.idleFraction,base.idleFraction);near(state.activeFraction,base.activeFraction);near(state.wood,base.wood);assert.equal(state.other,'');
 const elapsed=base.idle*.95,prod=await call('production',elapsed);assert.ok(prod.mined>0,'Industry completes a real idle batch earlier than baseline');
 await call('seedPartial');const prior=await call('state');await p.locator('[data-workshop-path="craft"]').tap();state=await call('state');assert.equal(state.path,'craft');assert.equal(state.gold,75);near(base.active/state.active,1.12);near(state.idle,base.idle);near(prior.idleFraction,state.idleFraction);near(prior.activeFraction,state.activeFraction);
 await p.locator('[data-workshop-path="study"]').tap();state=await call('state');assert.equal(state.path,'study');assert.equal(state.gold,50);near(base.active,state.active);near(base.idle,state.idle);
 const normal=await call('training',''),study=await call('training','study');near(study.gained/normal.gained,1.15,.00001);near(study.preview,study.gained);
 await call('save');await p.reload({timeout:120000});await p.waitForFunction(()=>window.__paths&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});assert.equal((await call('state')).path,'study');
 await call('fresh',15,100);assert.equal(await call('select','industry'),true);state=await call('state');near(base.idle/state.idle,1.20);assert.equal(state.rank,2);assert.equal(await call('select','craft'),true);assert.equal((await call('state')).gold,25);assert.equal(await call('select','study'),false);assert.equal((await call('state')).path,'craft');
 assert.equal((await call('old')).path,'');const clean=await call('malformed');assert.deepEqual(clean,{blacksmithing:'',woodworking:'',warding:'',scavenging:'',artisan:''});
 await call('fresh',15,100);await call('open');if(!await p.locator('.workshop-paths').evaluate(e=>e.open))await p.locator('.workshop-paths summary').tap();
 for(const view of [{width:320,height:844},{width:390,height:844},{width:844,height:390}]){
  await p.setViewportSize(view);const r=await p.locator('.workshop-paths').evaluate(e=>{const q=e.getBoundingClientRect();return{x:q.x,right:q.right,width:document.documentElement.scrollWidth,inner:innerWidth,buttons:[...e.querySelectorAll('button')].map(b=>b.getBoundingClientRect().height)};});assert.ok(r.x>=0&&r.right<=view.width+1&&r.width<=r.inner+1,JSON.stringify(r));assert.ok(r.buttons.every(h=>h>=44));
 }
 await p.setViewportSize({width:390,height:844});await p.locator('.workshop-paths').scrollIntoViewIfNeeded();await p.screenshot({path:rt.resultsDir+'/workshop-paths-mobile.png'});assert.deepEqual(errors,[]);
 console.log('Actual workshop paths: unlock, free first focus, paid change, separate active and idle clocks, preserved partial cycles, actual production, XP preview/rewards, persistence, old and malformed saves, advanced rank and mobile layout passed.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
