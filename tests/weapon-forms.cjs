const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realUpdate=update;update=()=>{};
 window.__forms={
  seed(cleared=5){
   closeDrawer(false);hideOverlay(true);data=defaults();data.floor=cleared+1;data.cleared=cleared;data.gold=100;data.onboardingDone=data.tutorialSeen=data.firstWeaponCrafted=data.skillsNudgeSeen=true;data.equipmentVersion=data.tierProgressionVersion=1;
   data.unlockedWeapons=Object.keys(WEAPON_TYPES);data.arrows=100;data.runes=100;
   normalizeProgression();normalizeZone();ensureJobs();resetRun();game.scene='combat';game.status='ready';game.phase=-1;game.manualPaused=game.menuPaused=true;game.enemies=[];game.player.x=game.player.y=0;game.player.aimTarget=null;game.attackTimer=0;refreshUI();
  },
  open(){openDrawer('gear');},
  weapon(id){game.status='ready';game.phase=-1;return chooseWeapon(id);},
  select(key){return selectWeaponForm(key);},
  state(){const f=weaponForm(),p=zoneCombatProfile(),id=data.weaponType;return {id,key:weaponFormId(),f:{...f},damage:attackDamage(),interval:attackCooldown(),reach:attackReach(),dps:p.dps,profile:p,forms:{...data.weaponForms},gold:data.gold,attackTimer:game.attackTimer,auto:reachForAuto(),hp:game.player.hp};},
  lock(){game.status='running';game.phase=0;refreshUI();},
  unlock(){game.status='ready';game.phase=-1;refreshUI();},
  matrix(){
   const result=[];for(const [id,opts] of Object.entries(WEAPON_FORMS)){
    this.weapon(id);this.select('');const base=this.state();
    for(const key of Object.keys(opts)){this.select(key);result.push({id,key,base,modified:this.state()});}
   }return result;
  },
  strike(key){
   this.weapon('sword');this.select(key);game.status='running';game.phase=0;game.enemies=[];game.swings=[];game.player.x=game.player.y=0;game.player.aimTarget=null;game.player.attackPose=0;
   const points=[[35,0],[36,14],[39,-16]];
   for(const pt of points){const e=spawnEnemy();if(!game.enemies.includes(e))game.enemies.push(e);e.x=pt[0];e.y=pt[1];e.hp=e.maxHp=100000;e.elite=e.boss=false;e.guardIds=[];e.shieldLink=null;e.lastHitAt=-20;}
   const accepted=attack();return {accepted,hitCount:game.enemies.filter(e=>e.hp<100000).length,cone:game.swings[0]?.cone,reach:game.swings[0]?.reach};
  },
  shot(key){
   this.weapon('bow');this.select(key);game.status='running';game.phase=0;game.enemies=[];game.shots=[];game.player.x=game.player.y=0;game.player.aimTarget=null;data.arrows=100;data.ammoCharges.arrows=0;
   const e=spawnEnemy();if(!game.enemies.includes(e))game.enemies.push(e);e.x=50;e.y=0;e.hp=e.maxHp=100000;e.elite=e.boss=false;e.guardIds=[];e.shieldLink=null;
   const accepted=attack();return {accepted,shots:game.shots.length,damage:game.shots[0]?.damage,arrows:data.arrows,charges:data.ammoCharges.arrows,interval:attackCooldown()};
  },
  save(){save();},
  old(){delete data.weaponForms;normalizeWeaponForms();return this.state();},
  malformed(){data.weaponForms={sword:'__proto__',polearm:'reap',staff:7,invalid:'test'};normalizeWeaponForms();return this.state();}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const text=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(text.split(seam).length,2);rt.serveHTML(text.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:320,height:844},isMobile:true,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__forms&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__forms[name](...args),{name,args}),near=(a,b,tol=1e-7)=>assert(Math.abs(a-b)<tol,JSON.stringify({a,b,tol}));
 await call('seed',0);assert.equal(await call('select','sweep'),false);await call('open');await p.locator('#weaponFormChoice summary').tap();assert.match(await p.locator('#weaponFormBody').innerText(),/Clear Floor 5/);assert.equal(await p.locator('[data-weapon-form]').count(),0);
 await call('seed',5);await call('open');if(!await p.locator('#weaponFormChoice details').evaluate(e=>e.open))await p.locator('#weaponFormChoice summary').tap();assert.equal(await p.locator('[data-weapon-form]').count(),3);await p.locator('[data-weapon-form="sweep"]').tap();let state=await call('state');assert.equal(state.key,'sweep');assert.equal(state.gold,100);assert.equal(await p.locator('[data-weapon-form="sweep"]').getAttribute('aria-pressed'),'true');assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1),false);
 await p.screenshot({path:rt.resultsDir+'/weapon-forms-320.png'});
 await call('lock');assert.equal(await call('select','lunge'),false);assert.equal(await p.locator('[data-weapon-form="lunge"]').isDisabled(),true);await call('unlock');
 const matrix=await call('matrix');assert.equal(matrix.length,12);
 for(const {id,key,base,modified:m} of matrix){near(m.interval/base.interval,m.f.interval);near(m.reach/base.reach,m.f.reach);assert(m.dps<=base.dps+1e-5,id+' '+key+' is a permanent DPS upgrade');assert(m.dps>=base.dps*.9,id+' '+key+' is too punitive');assert(m.auto>=m.reach+100);assert.equal(m.gold,base.gold);console.log('WEAPON FORM',id,key,'damage ratio',m.damage/base.damage,'DPS ratio',m.dps/base.dps,'reach',m.reach/base.reach,'interval',m.interval/base.interval);}
 const standard=await call('strike',''),sweep=await call('strike','sweep'),lunge=await call('strike','lunge');assert(standard.accepted&&sweep.accepted&&lunge.accepted);assert.equal(standard.hitCount,1);assert.equal(sweep.hitCount,2);assert.equal(lunge.hitCount,1);assert(sweep.cone>standard.cone&&lunge.cone<standard.cone&&lunge.reach>standard.reach);
 const bow=await call('shot',''),long=await call('shot','longshot'),quick=await call('shot','quickdraw');assert(bow.accepted&&long.accepted&&quick.accepted);assert.equal(bow.shots,long.shots);assert.equal(bow.shots,quick.shots);assert.equal(bow.arrows,long.arrows);assert.equal(bow.arrows,quick.arrows);assert(long.damage>bow.damage&&quick.damage<bow.damage);assert(long.interval>bow.interval&&quick.interval<bow.interval);
 await call('weapon','sword');await call('select','lunge');await call('save');await p.reload({timeout:120000});await p.waitForFunction(()=>window.__forms&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});state=await call('state');assert.equal(state.key,'lunge');assert.equal(state.forms.bow,'quickdraw');
 assert.equal((await call('old')).key,'');const malformed=await call('malformed');assert.equal(malformed.forms.sword,'');assert.equal(malformed.forms.polearm,'reap');assert.equal(malformed.forms.staff,'');assert.equal(Object.hasOwn(malformed.forms,'invalid'),false);assert.deepEqual(errors,[]);
 console.log('Twelve lateral choices, real melee targets and ranged projectile/ammo behavior, mobile UI, combat lock and save migration verified');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
