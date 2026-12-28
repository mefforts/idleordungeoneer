// Deterministic gameplay checks plus optional visual comparisons.
// Use MELEE_SHOTS=1 to save phone views, optionally with MELEE_BEFORE
// pointing to an older standalone page for comparison only.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');

function floorFixture(){
 let seed=2739;Math.random=()=>{seed=seed*16807%2147483647;return seed/2147483647;};
 function prepare(native){
  closeDrawer(false);hideOverlay(true);data=defaults();
  Object.assign(data,{combatView3D:native,sculptureDetail:true,weaponType:'sword',autoBattle:false,
   tutorialSeen:true,onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true});
  normalizeProgression();normalizeZone();resetRun();setScene('combat',false);
  Object.assign(game,{scene:'combat',manualPaused:false,menuPaused:false,status:'running',keys:{},autoManualUntil:0,
   frame:10,attackTimer:0,spawnTimer:999,phase:0,phaseTarget:14,phaseSpawned:1,camX:0,camY:0,shake:0});
  Object.assign(game.player,{x:0,y:0,facing:1,vx:0,vy:0,dashTime:0,dashCooldown:0,dashGuard:0,hitInvuln:0,invuln:0});
  $('toastStack').replaceChildren();
 }
 function target(kind){
  game.enemies=[];game.totems=[];game.hostileShots=[];game.hazards=[];
  const boss=kind==='boss',elite=kind==='elite',totem=kind==='totem';
  const e=spawnEnemy(boss,boss?2:0);
  Object.assign(e,{x:0,y:0,speed:0,rad:totem?18:boss?36:elite?23:13,elite,boss,bossElite:elite,uncommon:false,
   champion:false,stagger:0,cast:null,charge:null,contact:0,hp:100000,maxHp:100000,biome:0,visualType:0,
   totem,destructible:totem,castCooldown:999,wobble:0});
  if(totem){game.enemies=[];e.type='summon';game.totems=[e];}
  return e;
 }
 function resetStrike(){
  game.attackTimer=0;game.swings=[];game.shots=[];game.floaters=[];game.particles=[];
  Object.assign(game.player,{x:0,y:0,vx:0,vy:0,attackPose:0,aimTarget:null,swordStrike:null,parry:null,
   dashTime:0,dashCooldown:0,dashGuard:0,hitInvuln:0,invuln:0,hp:120});
 }
 function check(ok,msg){if(!ok)throw Error(msg);}
 function trial(native){
  prepare(native);
  const p=game.player,entries=[],summary={attacks:0,projectiles:0,catches:0,dashes:0,maxTimingError:0};
  data.unlockedWeapons=Object.keys(WEAPON_TYPES);data.arrows=data.runes=10000;
  for(const weapon of ['sword','shield','polearm','greatsword','bow','staff']){
   data.weaponType=weapon;projectCombatStyle();const ranged=isRanged(),reach=attackReach();
   for(const kind of ['mob','elite','boss','totem']){
    const e=target(kind);
    for(let i=0;i<32;i++)for(const inside of [false,true]){
     resetStrike();
     const a=i*Math.PI/16,dx=Math.cos(a),dy=Math.sin(a);
     // Independent placement. The authored anchor is 13 below the hero,
     // 65% of a radius below a monster, and 18 below a totem.
     const place=d=>{e.x=dx*d;e.y=dy*d+13-(e.totem?18:e.rad*.65);};
     if(ranged){
      let lo=0,hi=600;
      for(let j=0;j<18;j++){const mid=(lo+hi)/2;place(mid);if(bodyDistance(e,0,0)<reach)lo=mid;else hi=mid;}
      place((lo+hi)/2+(inside?-.1:.1));
     }else place((reach+e.rad+(inside?-.1:.1))/Math.hypot(dx,1.5*dy));
     const key=[native,weapon,kind,i,inside].join('/'),expected=inside&&!e.totem;
     const before=e.hp,selected=rankAttackTargets(p,reach).some(o=>o.e===e);
     check(selected===expected,'target '+key);
     if(weapon==='sword')check(!!d3SwordCue(p)===expected,'steel '+key);
     check(!!attack()===expected,'attack '+key);
     check((ranged?!!game.shots.length:e.hp<before)===expected,'impact '+key);
     if(expected&&ranged)summary.projectiles++;
     if(expected&&!ranged)summary.attacks++;
     entries.push(selected);
    }
   }
  }
  data.weaponType='sword';projectCombatStyle();
  for(let i=0;i<32;i++){
   const a=i*Math.PI/16,dx=Math.cos(a),dy=Math.sin(a),scale=Math.hypot(dx,1.5*dy);
   resetStrike();const m=target('mob');m.x=dx*85/scale;m.y=dy*85/scale+13-m.rad*.65;m.speed=90;
   const cue=d3SwordCue(p);check(cue?.seconds>0,'closing wind-up '+i);
   p.vx=-dx;p.vy=-dy;check(!d3SwordCue(p),'retreat '+i);p.vx=p.vy=0;
   let elapsed=0;
   function pursue(e){
    const step=e.speed*enemyMovementFactor()/(60*Math.hypot(e.x,e.y));
    e.x*=1-step;e.y*=1-step;
   }
   while(elapsed<.25&&!rankAttackTargets(p,attackReach()).length){pursue(m);elapsed+=1/60;}
   check(attack()&&p.swordStrike,'closing strike '+i);
   summary.maxTimingError=Math.max(summary.maxTimingError,Math.abs(elapsed-cue.seconds));
   for(const kind of ['mob','elite','boss']){
    resetStrike();const e=target(kind),r=e.rad+17;
    const place=d=>{e.x=dx*d/scale;e.y=dy*d/scale+13-e.rad*.65;};
    for(const inside of [true,false]){
     place(r+(inside?-.1:.1));
     check(meleeContact(e,p)===inside&&!!parryWarning()===inside,'contact '+i+'/'+kind);
    }
    place(r+12);e.speed=80;
    check(parryWarning()&&pressParry(),'guard '+i+'/'+kind);
    const start=game.frame;
    while(game.frame-start<.30&&!meleeContact(e,p)){pursue(e);game.frame+=1/60;}
    check(meleeContact(e,p),'pursuit '+i+'/'+kind);
    hurtEncounter(e,e,10,'body');check(p.hp===120&&p.parry.caught>=start,'parry '+i+'/'+kind);
    summary.catches++;
    for(const charge of [false,true]){
     resetStrike();p.vx=dx;p.vy=dy;
     Object.assign(e,{x:dx*68,y:dy*68+13-e.rad*.65,stagger:0,charge:charge?{remaining:80,angle:0}:null});
     const hp=e.hp,from=encounterFoot(p);dash('manual');p.x=dx*130;p.y=dy*130;
     tickDashStuns(from,true);const valid=kind!=='mob';
     check(!!e.stagger===valid&&e.hp===hp,'dash '+i+'/'+kind);
     check((p.dashCooldown===0)===(valid&&charge),'refund '+i+'/'+kind);
     summary.dashes++;
    }
    game.frame+=4;
   }
  }
  return {entries,summary};
 }
 function approach(native){
  prepare(native);game.autoBattleDriving=false;
  const p=game.player;
  let contacts=0,maxLag=0;
  // Execute the real attack clock before the pursuer advances. On jittery
  // frames the wind-up must still run forward without a false impact.
  for(const fps of [30,60])for(const rate of [.5,1])for(const rush of [false,true])for(const variable of [false,true]){
   const dt=rate/fps,pattern=variable?[.5,1.5,.25,1.75]:[1];
   for(let i=0;i<32;i++){
    const a=i*Math.PI/16,dx=Math.cos(a),dy=Math.sin(a);
    resetStrike();
    const e=target('mob');Object.assign(e,{x:210*dx,y:210*dy,speed:90});
    Object.assign(game.joystick,{pointer:1,x:rush?dx:0,y:rush?dy:0});
    let t=0,forecast=0,previous=Infinity,landed=false;
    for(let k=0;t<3;k++){
     const step=dt*pattern[k%pattern.length];t+=step;tickCombat(step);
     const cue=d3SwordCue(p);
     if(e.hp<e.maxHp){
      check(cue?.seconds===0&&forecast>0,'strike must own contact '+i);
      if(!variable){
       const lag=t-forecast;
       check(Math.abs(lag)<=dt+.0001,'late wind-up '+i+' '+lag);
       maxLag=Math.max(maxLag,Math.abs(lag)/dt);
      }
      landed=true;contacts++;break;
     }
     if(!cue){check(!forecast,'lost wind-up '+i);continue;}
     check(cue.seconds>0&&cue.seconds<=previous+.0001,'early or reversing cut '+i);
     if(!forecast)forecast=t+cue.seconds;
     previous=cue.seconds;
    }
    check(landed,'no strike '+i);
   }
  }
  Object.assign(game.joystick,{pointer:null,x:0,y:0});
  return {contacts,maxLag};
 }
 function frontLine(native){
  prepare(native);
  const p=game.player;
  game.autoBattleDriving=false;
  game.mouseMove.active=false;
  Object.assign(game.joystick,{pointer:null,x:0,y:0});
  function first(fps,rad,partner,guard){
   resetStrike();game.attackTimer=99;
   const e=target('mob');Object.assign(e,{x:0,y:-100,speed:90,rad});
   if(partner)game.enemies.push({...e,x:1500,y:0});
   check(packPursuer(e),'expected ordinary pursuer');
   let announced=0;
   for(let frame=1;frame<=fps*2;frame++){
    const cue=parryForecast(.3);
    if(cue?.source===e){
     announced++;
     if(guard&&!p.parry&&cue.at<=.18)check(pressParry(),'guard unavailable');
    }
    tickCombat(1/fps);
    if(e.contact>0){
     check(meleeContact(e,p)&&announced>0&&announced<=Math.ceil(.3*fps)+1,'contact and shield timing');
     check(guard?p.hp===120&&p.parry?.caught>=0:p.hp<120,'body resolution');
     return [frame,announced];
    }
   }
   throw Error('pursuer stopped short '+[native,fps,rad,partner,guard]);
  }
  const rows=[];
  for(const fps of [25,60])for(const rad of [12,13,14,15,16,17])for(const guard of [false,true]){
   const solo=first(fps,rad,false,guard),paired=first(fps,rad,true,guard);
   check(solo[0]===paired[0]&&solo[1]===paired[1],'distant pursuer changed the front hit');
   rows.push([fps,rad,guard,...paired]);
  }
  return rows;
 }
 let actor;
 function arrange(native,x,y,kind){
  prepare(native);resetStrike();actor=target('mob');
  Object.assign(actor,{x,y,maxHp:500,hp:500});game.attackTimer=.10;
  if(kind!==undefined){
   actor.visualType=kind;
   const stride=Math.hypot(x,y)||1;
   game.manualPaused=true;Object.assign(game.player,{vx:x/stride,vy:y/stride});
  }
  refreshUI();render();
 }
 function stage(beat){
  if(beat==='impact'){
   game.frame+=.1;game.attackTimer=0;attack();
  }else if(beat==='release'){
   game.frame+=.1;game.player.attackPose=Math.max(0,game.player.attackPose-.1);
   game.attackTimer=Math.max(0,game.attackTimer-.1);
   for(const sw of game.swings)sw.life-=.1;
  }
  refreshAutoBattleUI();render();
  return {didHit:actor.hp<actor.maxHp,guard:!!parryWarning(),x:actor.x,y:actor.y};
 }
 window.__ground={
  trial,approach,arrange,stage,frontLine,
  async warm(){
   arrange(true,59,0);
   const ok=await Promise.all(['heroCombat','forest','grove','understory'].map(d3SculptureRequest));
   check(ok.every(Boolean),'Missing native assets');render();
  },
  ready(){
   render();
   return d3SculptureReady('heroCombat')&&d3SculptureReady('forest')&&D3_SCULPTURE_FLOORS.groveState==='ready'&&
    !delve3DFailed&&!delve3D?.sculptureFailed&&!!delve3D?.player?.userData?.swordCut;
  }
 };
}

(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const stride=process.env.MELEE_STRIDE_SHOTS;
  const old=process.env.MELEE_BEFORE,shots=process.env.MELEE_SHOTS||old||stride;
  const raw=fs.readFileSync(old||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,()=>'('+floorFixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:320,height:568},deviceScaleFactor:shots?2:1,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  if(!old){
   const classic=await p.evaluate(()=>__ground.trial(false)),native=await p.evaluate(()=>__ground.trial(true));
   assert.deepEqual(classic,native);
   assert.equal(classic.entries.length,1536);
   const {attacks,projectiles,catches,dashes,maxTimingError}=classic.summary;
   assert.equal(attacks,384);assert.equal(projectiles,192);assert.equal(catches,96);assert.equal(dashes,192);
   assert(maxTimingError<=1/60+1e-8);
   console.log('32 bearings in both views',classic.summary);
   const moving=await p.evaluate(()=>__ground.approach(true));
   assert.equal(moving.contacts,512);
   console.log('Moving contacts and peak forecast error in steps',moving);
   const press=await p.evaluate(()=>__ground.frontLine(true));
   assert.deepEqual(press,await p.evaluate(()=>__ground.frontLine(false)));
   assert.equal(press.length,24);
   console.log('Unobstructed group contact in both renderers',press.filter(row=>row[1]===13));
  }
  if(shots){
   const dir=path.join(rt.resultsDir,old?'melee-before':'melee-after');fs.mkdirSync(dir,{recursive:true});
   await p.evaluate(()=>__ground.warm());await p.waitForFunction(()=>__ground.ready(),null,{timeout:120000});
   const captures=[];
   // The optional stride study holds the walk clip at the range boundary.
   const places=stride?[['side',74.75,4.55,5],['upper',0,-45.28,2],['lower',0,54.38,5],['angled',41.46,46.01,5]]:
    [['side',73,4.55],['upper',0,-44],['lower',0,53],['beyond',0,70]];
   for(const native of stride?[true]:[true,false])for(const [label,x,y,kind] of places){
    await p.evaluate(a=>__ground.arrange(...a),[native,x,y,kind]);
    for(const beat of ['wind','impact','release']){
     const state=await p.evaluate(b=>__ground.stage(b),beat);
     const name=(native?'native':'classic')+'-'+label+'-'+beat;
     captures.push({name,...state});
     await p.screenshot({path:path.join(dir,name+'.jpg'),type:'jpeg',quality:95});
    }
   }
   fs.writeFileSync(path.join(dir,'results.json'),JSON.stringify(captures,null,2));
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
