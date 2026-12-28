/* Auto-delving: the same simulator, gear, hazards and loot as manual combat.
   The controller never changes health, damage, hit tests or drops. */
const AUTO_BATTLE_MILESTONES=Object.freeze([
 {floor:0,rate:.50},{floor:1,rate:.55},{floor:5,rate:.60},{floor:15,rate:.65},
 {floor:35,rate:.70},{floor:75,rate:.75},{floor:155,rate:.80},{floor:315,rate:.85}
]);
const AUTO_BATTLE_RETRY=4;
// Earn alternate behavioral doctrines, never hidden attack/defense bonuses.
const AUTO_BATTLE_PROFILES=Object.freeze({
 balanced:{name:'Wayfarer',floor:0,caution:1.12,pursuit:.91,heal:.75,loot:95,desc:'Balanced pursuit, counters and recovery.'},
 sentinel:{name:'Sentinel',floor:5,caution:1.44,pursuit:.79,heal:.90,loot:75,desc:'Prioritize survival, separation and healing motes.'},
 reaver:{name:'Reaver',floor:15,caution:.94,pursuit:1.13,heal:.60,loot:75,desc:'Press vulnerable enemies and interrupt channels.'},
 salvager:{name:'Salvager',floor:35,caution:1.20,pursuit:.92,heal:.84,loot:180,desc:'Collect nearby drops when the route remains defensible.'}
});
function autoBattleProfile(){const key=data.autoBattleProfile,profile=Object.hasOwn(AUTO_BATTLE_PROFILES,key)?AUTO_BATTLE_PROFILES[key]:null;return profile&&data.cleared>=profile.floor?profile:AUTO_BATTLE_PROFILES.balanced;}
function normalizeAutoBattle(){normalizeDelveVows();data.autoBattle=data.autoBattle===true;const profile=Object.hasOwn(AUTO_BATTLE_PROFILES,data.autoBattleProfile)?AUTO_BATTLE_PROFILES[data.autoBattleProfile]:null;if(!profile||data.cleared<profile.floor)data.autoBattleProfile='balanced';}
function renderAutoBattleSettings(root){
 const section=document.createElement('section');section.className='settings-group auto-tactics-settings';
 const current=autoBattleProfile(),next=Object.values(AUTO_BATTLE_PROFILES).find(p=>p.floor>data.cleared);
 section.innerHTML='<div class="settings-item"><div><strong>Auto delve doctrine</strong><small id="autoDoctrineDescription">'+current.desc+'</small></div><select id="autoDoctrine" aria-label="Auto delve doctrine">'+Object.entries(AUTO_BATTLE_PROFILES).map(([id,p])=>'<option value="'+id+'" '+(p.floor>data.cleared?'disabled':'')+' '+(p===current?'selected':'')+'>'+p.name+(p.floor>data.cleared?' · floor '+p.floor:'')+'</option>').join('')+'</select></div><p class="auto-doctrine-note">'+(next?next.name+' unlocks after floor '+next.floor+'. ':'All doctrines unlocked. ')+'Doctrines change decisions, not combat stats. Guardian Oaths grant up to +5 percentage points of auto speed.</p>';
 root.append(section);const select=section.querySelector('#autoDoctrine');select.onchange=()=>{const next=AUTO_BATTLE_PROFILES[select.value];if(next&&next.floor<=data.cleared){data.autoBattleProfile=select.value;game.autoDecision=null;section.querySelector('#autoDoctrineDescription').textContent=next.desc;save();}};
}

// Bounded, session-only tactical learning from actual damage received while
// the autonomous controller was in control. No changes to the simulator's
// health, damage, rewards, speed, equipment, or authored enemy behavior.
function autoBattleActiveLesson(){
 const q=game.autoRetryLesson;
 return q&&q.floor===data.floor&&q.phase===game.phase?q:null;
}
function clearAutoBattleLesson(){game.autoRetryLesson=null;game.autoDamageTrace=null;}
function autoBattleNoteDamage(amount,kind){
 if(!game.autoBattleDriving||data.autoBattle!==true||autoBattleManualInput()||!(amount>0))return;
 const floor=data.floor,phase=game.phase,time=game.frame;
 let t=game.autoDamageTrace;
 if(!t||t.floor!==floor||t.phase!==phase||time<t.time)t=game.autoDamageTrace={floor,phase,time,hits:[]};
 t.time=time;t.hits=t.hits.filter(h=>time-h.time<=7);
 t.hits.push({time,amount:Math.min(amount,game.player.maxHp),kind:kind==='contact'?'contact':'hazard'});
 if(t.hits.length>36)t.hits.shift();
}
function autoBattleLearnRetry(phase){
 if(phase!==game.phase)return null;
 const old=autoBattleActiveLesson(),t=game.autoDamageTrace;
 if(!t||t.floor!==data.floor||t.phase!==phase||!t.hits.length)return old;
 let body=0,field=0;
 for(const hit of t.hits){
  const age=game.frame-hit.time;if(age<0||age>7)continue;
  const weight=hit.amount*(1-age/10);
  if(hit.kind==='contact')body+=weight;else field+=weight;
 }
 if(body+field<=0)return old;
 const q={floor:data.floor,phase,count:Math.min(9,(old?.count||0)+1),body:old?.body||0,field:old?.field||0};
 if(body>=field*.78)q.body=Math.min(3,q.body+1);
 if(field>=body*.78)q.field=Math.min(3,q.field+1);
 q.label=q.body>q.field?'Wider spacing':q.field>q.body?'Earlier evasions':'Balanced caution';
 return q;
}
function autoBattleLearnedProfile(base,lesson=autoBattleActiveLesson()){
 if(!lesson)return base;
 return {...base,caution:base.caution*(1+.095*lesson.field)};
}
function autoBattleBodyLearning(lesson=autoBattleActiveLesson()){
 const n=lesson?.body||0;return {margin:3*n,risk:1+.16*n};
}

function autoBattleRate(cleared=data.cleared){return Math.round(((AUTO_BATTLE_MILESTONES.filter(t=>cleared>=t.floor).at(-1)?.rate||.5)+delveVowBonus(cleared))*100)/100;}
function autoBattleNext(){return AUTO_BATTLE_MILESTONES.find(t=>t.floor>data.cleared);}
function autoBattleManualInput(){
 return !!(game.joystick.pointer!==null||game.mouseMove.active||
 ['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight','Space'].some(k=>game.keys[k])||
 performance.now()<(game.autoManualUntil||0));
}
function autoBattleEngaged(){
 return !activeDelveVow()&&data.autoBattle===true&&game.scene==='combat'&&game.status==='running'&&!game.manualPaused&&!game.menuPaused&&!game.customizing&&!drawerKind&&!document.hidden&&$('overlay').classList.contains('hidden')&&tourIndex<0&&!autoBattleManualInput();
}
function autoBattleClock(){return autoBattleEngaged()?autoBattleRate():1;}
function autoBattleInput(){game.autoManualUntil=performance.now()+450;game.autoDecision=null;game.autoDamageTrace=null;}
/* Auto checkpoints describe one reached wave. Inventory, ground loot, boons,
   experience and job timers always belong to the normal save, never a snapshot. */
function reachedAutoWave(){
 const c=data.autoWave;
 if(data.autoBattle!==true||c?.version!==1||c.floor!==data.floor||c.floor>data.cleared+1||
  c.zone!==zoneNumber()||c.stage!==zoneStage()||c.dungeon!==balanceDungeon().id||
  !Number.isInteger(c.index)||c.index<0||c.index>5)return null;
 if(![c.rare,c.promoted,c.paid?.boss,c.paid?.elite,c.paid?.champion].every(n=>Number.isInteger(n)&&n>=0&&n<=4096)||
  c.paid.boss>1||c.paid.boss&&!(c.index%2)||c.promoted>c.rare||c.rare>rareEliteQuota()+elitePromotionCap())return null;
 return c;
}
function beginWaveCredits(){
 game.waveCredits={floor:data.floor,index:game.phase,paid:{boss:0,elite:0,champion:0},repeat:{}};
}
function restoreWaveCredits(c){
 const wave=game.waveCredits;
 if(!wave||!c||c.index!==game.phase||c.floor!==data.floor)return;
 // prepareEliteWave resets these counters. Restore only after spawning the wave.
 game.rareEliteCount=c.rare;game.rareEliteSpawned=c.rare>=rareEliteQuota();game.elitePromotionCount=c.promoted;
 wave.paid={...c.paid};wave.repeat={...c.paid};
 restoreGuardianPractice(c);
}
function creditWaveDefeat(enemy){
 const wave=game.waveCredits;
 if(!wave||wave.floor!==data.floor||wave.index!==game.phase||(!enemy.boss&&!enemy.elite))return true;
 const key=enemy.boss?'boss':enemy.champion?'champion':'elite';
 // A restarted guardian and its escorts must be fought again, including their
 // cleanup. Only the previously unpaid special defeats can issue more loot.
 if(wave.repeat[key]>0){wave.repeat[key]--;return false;}
 wave.paid[key]++;return true;
}
function writeWaveCheckpoint(){
 const prior=reachedAutoWave(),wave=game.waveCredits;
 if(!data.autoBattle||game.delveVow||game.status==='clear'){delete data.autoWave;return;}
 // Intro, Codex and the character creator never start or consume a wave.
 if(game.status==='ready'){if(!prior)delete data.autoWave;return;}
 if(!wave||wave.floor!==data.floor||wave.index!==game.phase||game.phase<0||game.phase>5){delete data.autoWave;return;}
 // A finished encounter has a short transition. Pending summons and delayed
 // attacks must still be cleared, and only clearFloor may advance the floor.
 const complete=game.phase<5&&game.transition>0&&game.phaseKills>=game.phaseTarget&&!game.phaseCleanupPending&&!remainingSummonThreats()&&!remainingReleasedThreats();
 const index=game.phase+(complete?1:0),rare=complete?0:game.rareEliteCount||0,promoted=complete?0:game.elitePromotionCount||0;
 // A queued lesson can start on wave one, before any elite has spawned.
 if(!index&&!rare&&!wave.paid.elite&&!currentGuardianPractice()){delete data.autoWave;return;}
 const paid=complete?{boss:0,elite:0,champion:0}:{...wave.paid};
 data.autoWave={version:1,floor:data.floor,zone:zoneNumber(),stage:zoneStage(),dungeon:balanceDungeon().id,index,rare,promoted,paid};
 checkpointGuardianPractice();
}
function resumeAutoWave(){return startFloor({resumeWave:true});}
function autoWaveLabel(){
 const wave=reachedAutoWave();
 return wave?'Resume wave '+(wave.index+1):'';
}

// A hidden game may have missed a storage notification. Check the persisted
// sequence again before writing so an old pagehide cannot restore spent items.
function waveRevision(row){
 const n=row?.autoWaveRevision;
 return Number.isSafeInteger(n)&&n>0&&n<Number.MAX_SAFE_INTEGER?n:0;
}
function newerWaveSave(raw){
 if(!raw)return false;
 let latest;try{latest=JSON.parse(raw);}catch{return false;}
 if(waveRevision(latest)<=(game.waveRevision??waveRevision(data)))return false;
 game.restoringSave=true;game.menuPaused=true;game.manualPaused=true;
 if(!$('newerDelveSave')){
  const dialog=document.createElement('dialog');dialog.id='newerDelveSave';
  dialog.innerHTML='<h2>Newer save in another tab</h2><p>This tab is paused to protect your progress.</p><button type="button" class="primary-cta">Load latest save</button>';
  dialog.oncancel=e=>e.preventDefault();dialog.querySelector('button').onclick=()=>location.reload();
  document.body.append(dialog);if(dialog.showModal)dialog.showModal();else dialog.setAttribute('open','');
 }
 return true;
}
function guardWaveSave(){
 const prior=game.waveRevision??=waveRevision(data);
 const raw=localStorage.getItem(KEY);
 if(raw?.includes('"autoWaveRevision"')&&newerWaveSave(raw))return false;
 if(!data.autoBattle&&!prior&&!data.autoWave&&!hasIdleWork()&&!data.guardianLesson)return true;
 if(data.apprentice?.shift)syncApprentice();
 if(data.ironOrder)syncIronOrder();
 // A second tab sitting on the title should not claim the running tab's
 // checkpoint merely because the periodic save timer elapsed.
 if(game.status==='ready'&&game.saveTimer>=4&&!game.customizing)return false;
 writeWaveCheckpoint();
 data.autoWaveRevision=prior+1;
 return true;
}
function watchWaveSaves(){
 game.waveRevision??=waveRevision(data);
 window.addEventListener('storage',event=>{
  if(!game.restoringSave&&event.key===KEY&&event.newValue)newerWaveSave(event.newValue);
 });
}

function autoBattleRetryPhase(){
 // Only a fully finished encounter counts. Required surviving summons and
 // released attacks must be faced again if they defeated the player.
 return Math.min(6,Math.max(0,game.phase+(game.transition>0?1:0)));
}
function scheduleAutoInterlude(kind,phase=0){
 const lesson=kind==='retry'?autoBattleLearnRetry(phase):null;
 game.autoDamageTrace=null;
 game.autoInterlude={kind,phase,left:AUTO_BATTLE_RETRY,floor:data.floor,rareCount:game.rareEliteCount||0,lesson};
 game.autoBattleDriving=false;
}
function cancelAutoInterlude(){
 const pending=game.autoInterlude;game.autoInterlude=null;
 if(!pending)return;
 if(game.status==='dead')showDeathAgain();else if(game.status==='clear')showClearAgain();
}
// A manual defeat keeps all its ordinary choices. Only a fresh defeat can arm
// this countdown. Returning from Crafting, the title or a Vow never arms it.
function offerAutoDefeatRetry(){
 if(data.autoBattle!==true||game.delveVow||game.status!=='dead'||game.scene!=='combat'||game.restoringSave)return;
 const pending=game.autoInterlude={kind:'manual',floor:data.floor,phase:reachedAutoWave()?.index??0,left:AUTO_BATTLE_RETRY};
 const row=document.createElement('div');row.className='auto-defeat-offer';
 row.innerHTML='<span role="timer" id="autoDefeatStatus"></span><button type="button" id="stayDefeated" aria-label="Stay here and cancel this Auto retry">Stay here</button>';
 $('overlayCard').querySelector('.floor-result p').after(row);
 const stay=$('stayDefeated');
 function cancel(){
  if(game.autoInterlude===pending)game.autoInterlude=null;
  row.remove();
 }
 stay.onclick=()=>{cancel();$('overlayCard').focus({preventScroll:true});};
 bindTouchNavigation(stay);
 $('deathSkills').addEventListener('click',cancel,{capture:true,once:true});
 showAutoDefeatTime(pending);
}
function showAutoDefeatTime(a){
 const label=$('autoDefeatStatus');if(!label)return;
 const text='Auto · wave '+(a.phase+1)+' in '+Math.ceil(a.left)+'s';
 if(label.textContent!==text)label.textContent=text;
}
// showOverlay clears the movement model. Keep physical presses until release,
// including a finger or key that was still down when the last hit landed.
const autoRetryPresses=new Set();
function watchAutoDefeatInput(){
 function change(e){
  const key=e.code||e.pointerId;
  if(e.type==='blur'&&e.target!==window)return;
  if(e.type==='blur'||e.type==='visibilitychange')autoRetryPresses.clear();
  else if(e.type==='keydown'||e.type==='pointerdown')autoRetryPresses.add(key);
  else if(e.type==='keyup'||e.type==='pointerup'||e.type==='pointercancel')autoRetryPresses.delete(key);
  const a=game.autoInterlude;
  if(a?.kind==='manual'){a.left=AUTO_BATTLE_RETRY;showAutoDefeatTime(a);}
 }
 for(const type of ['keydown','keyup','pointerdown','pointerup','pointercancel','wheel','focusin','blur','visibilitychange'])
  window.addEventListener(type,change,{capture:true,passive:true});
}
function updateAutoDefeatRetry(a,dt){
 if(game.status!=='dead'||game.delveVow||game.restoringSave||a.floor!==data.floor||game.scene!=='combat'){
  game.autoInterlude=null;return;
 }
 if(drawerKind||game.customizing||tourIndex>=0||game.manualPaused||game.menuPaused||document.hidden||!document.hasFocus()||autoRetryPresses.size){
  a.left=AUTO_BATTLE_RETRY;showAutoDefeatTime(a);return;
 }
 if($('overlay').classList.contains('hidden')||!$('autoDefeatStatus')){
  game.autoInterlude=null;if($('overlay').classList.contains('hidden'))showDeathAgain();return;
 }
 a.left=Math.max(0,a.left-dt);
 if(a.left>0){showAutoDefeatTime(a);return;}
 game.autoManualUntil=0;resumeAutoWave();game.autoBattleDriving=autoBattleEngaged();
}
function updateAutoBattleInterlude(dt){
 const a=game.autoInterlude;if(!a)return;
 if(!data.autoBattle){cancelAutoInterlude();return;}
 if(a.kind==='manual'){updateAutoDefeatRetry(a,dt);return;}
 if(game.scene!=='combat'||drawerKind||game.manualPaused||game.customizing||document.hidden||!$('overlay').classList.contains('hidden'))return;
 if(a.floor!==data.floor){game.autoInterlude=null;return;}
 a.left=Math.max(0,a.left-dt);
 if(a.left>0)return;
 game.autoInterlude=null;
 if(a.kind==='advance'){clearAutoBattleLesson();startFloor();return;}
 // Bank earned items in their original floor cache; retain the rare quota.
 const restart=reachedAutoWave();resetRun();
 game.status='running';game.phase=a.phase-1;game.autoBattleDriving=true;nextPhase();
 if(restart?.index===a.phase)restoreWaveCredits(restart);
 else if(a.rareCount&&a.phase<6){game.rareEliteCount=a.rareCount;game.rareEliteSpawned=a.rareCount>=rareEliteQuota();}
 game.autoRetryLesson=a.lesson||null;game.autoDamageTrace=null;save();refreshUI();
}
// Evaluate the geometry at the intended movement time, rather than treating
// every windup, active effect and moving projectile as a permanent wall.
function autoBattleThreats(t=0,interval=.08){
 const shapes=[],p=game.player;
 const add=(f,weight)=>{if(f?.shape&&weight>0)shapes.push({f,weight});};
 const warning=(until,end=.24)=>until>1.05||until< -end?0:until<=.10?106:until<=.35?54:22;
 const eventFields=(event,age,preview=false)=>{
  for(const f of themedFields(event,Math.max(0,age))){
   if(f.reveal!==undefined&&event.age<f.reveal&&!preview)continue;
   if(f.end<age-interval)continue;
   const until=f.start-age,w=until<=.05?105:warning(until);
   if(f.dot||!event.playerHits?.has(f.key)||event.playerHits.get(f.key)<=age)add(f,w*(f.dot?.68:1));
  }
  if(age<0||preview)return;
  const before=themedProjectileShapes(event,Math.max(0,age-interval));
  for(const s of themedProjectileShapes(event,age)){
   if(event.playerHits?.get(s.key)>age)continue;
   const prior=before.find(q=>q.key===s.key&&q.portal===s.portal)||s;
   add({shape:'segment',a:prior,b:s,width:2*(s.r||10)},94);
  }
  if(event.type==='collapsingNova'&&age<2.5){const q=event.points[0],r=Math.max(30,180-age*62);add({...q,shape:'ring',r:r+24,inner:Math.max(0,r-24)},104);}
  if(event.type==='emberCatch'&&age>event.total-.4&&age<event.total+.12)add({...event.points[0],shape:'circle',r:MECHANIC_RULES.opportunity.emberFailRadius},100);
  if(event.type==='cinderStitch')for(let i=0;i<12;i++){if(i%4===3||age<i*.13+1||age>i*.13+3)continue;add({shape:'circle',x:event.origin.x+Math.cos(event.angle)*(i+1)*28,y:event.origin.y+Math.sin(event.angle)*(i+1)*28,r:18},68);}
 };
 for(const e of game.enemies){
  const c=e.cast;
  if(e.charge){const angle=e.charge.angle,length=Math.min(420,e.charge.remaining||180),speed=460*enemyMovementFactor(),advance=Math.min(length,speed*Math.max(0,t-interval)),end=Math.min(length,speed*t+30),a={x:e.x+Math.cos(angle)*advance,y:e.y+Math.sin(angle)*advance};add({shape:'segment',a,b:{x:e.x+Math.cos(angle)*end,y:e.y+Math.sin(angle)*end},width:enemyChargeHalfWidth(e)*2},96);}
  if(!c||isReflectCast(c)||c.siphon)continue;
  const until=(c.windup||0)-t,urgent=warning(until);
  // The lane is locked before the charge exists. Project only the part of
  // it the leading edge can actually reach during this sample.
  if((c.type==='charge'||c.type==='eruptionTrail')&&c.target&&c.origin&&until<=.12){
   const speed=460*enemyMovementFactor(),length=enemyChargeLength(c);
   const from=Math.max(0,(-until-interval)*speed),to=Math.min(length,Math.max(0,-until)*speed+30);
   const point=d=>({x:e.x+Math.cos(c.angle)*d,y:e.y+Math.sin(c.angle)*d});
   if(from<to)add({shape:'segment',a:point(from),b:point(to),width:enemyChargeHalfWidth(e)*2,windup:c},until>0?54:96);
  }
  if(c.themed&&until<=.9&&until>=-.7)eventFields(c.themed,-until,true);
  if(!urgent)continue;
  for(const f of c.shapes||[])add(f,urgent);
  if(c.type==='ground')for(const q of c.targets||[])add({...q,shape:'circle'},urgent);
  if(c.type==='beam'&&c.origin)add({shape:'segment',a:c.origin,b:{x:c.origin.x+Math.cos(c.angle)*540,y:c.origin.y+Math.sin(c.angle)*540},width:c.beamWidth||40},urgent);
  if(c.type==='cleave'&&c.origin)add({...c,shape:'cone'},urgent);
 }
 for(const h of game.hazards||[]){
  const delay=h.delay||0,age=Math.max(0,t-delay);
  if(delay-t>.75||h.playerHit&&!h.lingering||!h.wave&&h.life<age-interval)continue;
  const weight=delay>t?warning(delay-t)*.68:h.lingering?78:115;
  if(h.wave){
   let growth=(h.waveSpeed||0)*age;
   // Follow-up grave rims are limited by the preceding active rim.
   if(h.abilityType==='gravePulse'){
    const lead=game.hazards.find(q=>q.abilityType==='gravePulse'&&q.owner===h.owner&&q.sequenceIndex===h.sequenceIndex-1);
    growth=Math.min(growth,lead?Math.max(0,lead.inner+(lead.waveSpeed||0)*Math.max(0,t-(lead.delay||0))-h.inner-GRAVE_PULSE.minimumSpacing):Infinity);
   }
   add({...h,shape:'ring',inner:Math.max(0,h.inner+growth-(h.waveSpeed||0)*interval-8),r:h.r+growth+9},weight);
  }else if(h.shape)add(h,weight);
  else if(h.type==='ground')add({...h,shape:'circle'},weight);
  else if(Number.isFinite(h.angle))add({shape:'segment',a:h,b:{x:h.x+Math.cos(h.angle)*h.length,y:h.y+Math.sin(h.angle)*h.length},width:h.width},weight);
 }
 for(const event of game.themedEvents||[])if(!event.done)eventFields(event,event.age+t);
 // Closest approaching projectiles only. Predict current velocity, orbital
 // motion, growth and simple wall rebound without advancing the real shots.
 const shots=(game.hostileShots||[]).filter(s=>s.life>t-interval&&Math.hypot(s.x-p.x,s.y-p.y)<Math.max(250,Math.hypot(s.vx||0,s.vy||0)*.75+160)).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y)).slice(0,64);
 function shotPoint(s,time){
  time=Math.max(0,time);if(s.orbit){const u=Math.min(time,s.orbit.remaining),a=s.orbit.angle+u*1.8,x=s.owner.x+Math.cos(a)*s.orbit.radius,y=s.owner.y+Math.sin(a)*s.orbit.radius;return {x:x+Math.cos(a)*s.speed*(time-u),y:y+Math.sin(a)*s.speed*(time-u)};}
  let vx=s.vx||0,vy=s.vy||0;
  if(s.returning&&s.owner){const d=Math.hypot(s.owner.x-s.x,s.owner.y-s.y)||1;vx=(s.owner.x-s.x)/d*(s.speed||Math.hypot(vx,vy));vy=(s.owner.y-s.y)/d*(s.speed||Math.hypot(vx,vy));}
  let x=s.x+vx*time,y=s.y+vy*time;
  if(s.bounce>0&&s.bounds){const r=s.rad||6,b=s.bounds,reflect=(v,lo,hi)=>v<lo?2*lo-v:v>hi?2*hi-v:v;x=reflect(x,b.left+r,b.right-r);y=reflect(y,b.top+r,b.bottom-r);}
  return {x,y};
 }
 for(const s of shots){const r=s.growing?Math.min(23,(s.baseRad||6)+((s.age||0)+t)*4.5):(s.rad||6);add({shape:'segment',a:shotPoint(s,t-interval),b:shotPoint(s,t),width:r*2+4},94);}
 return shapes;
}
function autoBattleDashGoal(point,label,radius=28){
 return {...point,range:Math.min(16,radius*.55),label,interaction:true,dashPoint:point,dashRadius:radius};
}
function autoBattleMechanicGoal(){
 const p=game.player,dist=q=>Math.hypot(q.x-p.x,q.y-p.y),nearest=qs=>qs.filter(Boolean).sort((a,b)=>dist(a)-dist(b))[0];
 for(const owner of game.enemies){
  const s=owner.cast?.siphon;if(!s)continue;
  if(s.variant==='knot'&&s.cut)return autoBattleDashGoal(s.cut,'Cut siphon',SIPHON_TETHER.cutRadius);
  const d=Math.hypot(p.x-owner.x,p.y-owner.y)||1;return {x:p.x+(p.x-owner.x||1)/d*105,y:p.y+(p.y-owner.y)/d*105,range:5,label:'Break siphon',interaction:true,dashAway:owner};
 }
 const events=[...(game.themedEvents||[]),...game.enemies.map(e=>e.cast?.themed).filter(e=>e&&['briarLeash','rallyThread'].includes(e.type))].filter(e=>!e.done);
 for(const e of events){
  const st=e.state||{},q=e.points?.[0];
  if(e.type==='clingingSeeds'&&st.attachedAt!==null&&st.attachedAt!==undefined)return {x:p.x,y:p.y,range:1,label:'Shed seeds',interaction:true,dashAny:true};
  if(e.type==='returningSigil'){const i=st.stage||0,point=e.points[i];if(point&&(!i||e.age>=(st.stageAt||0)+.50))return {...point,range:11,label:'Return sigil',interaction:true};}
  if(e.type==='borrowedBreath'){const stone=nearest(e.points||[]);if(stone)return {...stone,range:9,label:'Reach breath stone',interaction:true};}
  if(e.type==='emberCatch'&&q)return {...q,range:8,label:'Catch ember',interaction:true};
  if(e.type==='collapsingNova'&&q&&e.age<2.5)return {...q,range:10,label:'Return nova',interaction:true};
  if(e.type==='slagAnchors'){const anchor=nearest((e.points||[]).filter((_,i)=>!st['anchor'+i]));if(anchor)return autoBattleDashGoal(anchor,'Break anchor',36);}
  if(e.type==='soulLantern'&&q)return autoBattleDashGoal(q,'Break lantern',37);
  if(['briarLeash','rallyThread'].includes(e.type)&&liveThemedLink(e)){
   const end=themedLinkEnd(e),a=e.owner,dx=end.x-a.x,dy=end.y-a.y,d=Math.hypot(dx,dy)||1,u=clamp(((p.x-a.x)*dx+(p.y-a.y)*dy)/(d*d),.20,.80);
   const cross={x:a.x+dx*u,y:a.y+dy*u},side=(p.x-cross.x)*(-dy)+(p.y-cross.y)*dx>=0?1:-1,point={x:cross.x-dy/d*45*side,y:cross.y+dx/d*45*side};
   return {...point,range:9,label:'Sever tether',interaction:true,dashLine:{a,b:end}};
  }
 }
 return null;
}
function autoBattleRefugeGoal(){
 const p=game.player,dist=q=>Math.hypot(q.x-p.x,q.y-p.y);
 for(const e of game.themedEvents||[]){
  if(e.done)continue;
  if(e.type==='walkingHedge'){
   const f=walkingHedgeOpening(e,AUTO_STEP*AUTO_STEPS)?.f;
   if(f)return {x:f.horizontal?f.gap:p.x,y:f.horizontal?p.y:f.gap,range:f.gapWidth/4,label:'Hedge gap',interaction:true};
  }
  if(e.type==='coolingIslands'){
   const field=themedFields(e,e.age+.52).find(f=>f.shape==='flood');
   if(field&&playerShapeContains(field,p)){const spot=[...field.refuges].sort((a,b)=>dist(a)-dist(b))[0];if(spot)return {...spot,range:Math.min(12,field.r*.25),label:'Cooling stone',interaction:true};}
  }
  if(e.type==='graveClock'){
   const f=themedFields(e,e.age+.35).find(q=>q.groundRefuge&&playerShapeContains(q,p));
   if(f){const r=f.groundRefuge,d=Math.hypot(p.x-r.x,p.y-r.y)||1,radius=(r.inner+r.r)/2;return {x:r.x+(p.x-r.x||1)/d*radius,y:r.y+(p.y-r.y)/d*radius,range:5,label:'Thread clock gap',interaction:true};}
  }
 }
 for(const e of game.enemies){
  const c=e.cast;if(!c||c.windup>1.3)continue;
  for(const f of c.shapes||[]){
   if(!playerShapeContains(f,p))continue;
   if(f.shape==='quarters'&&f.safe){const q=f.safe;return {x:clamp(p.x,q.left+16,q.right-16),y:clamp(p.y,q.top+16,q.bottom-16),range:4,label:'Enter open quarter',interaction:true};}
   if(f.shape==='ring'&&f.refuge&&f.inner>20){const d=dist(f);if(d-f.inner<f.r-d+18)return {x:f.x,y:f.y,range:Math.max(4,f.inner-24),label:'Reach inner refuge',interaction:true};}
  }
 }
 return null;
}
function autoBattleGoal(){
 const p=game.player,reach=attackReach(),ranged=isRanged(),profile=autoBattleProfile();
 // Gold mechanics use their real ground entry locations, including jaw openings.
 const reflect=game.enemies.map(e=>e.cast).find(isReflectCast)||(game.releasedWards||[]).map(w=>w.cast).find(isReflectCast);
 if(reflect?.point&&!reflect.resolved){
  const q=reflect.point,d=Math.hypot(p.x-q.x,p.y+13-q.y),angle=d>2?Math.atan2(p.y+13-q.y,p.x-q.x):q.gapAngle||0;
  if(!q.armed)return {x:q.x+Math.cos(angle)*(q.inner+30),y:q.y+Math.sin(angle)*(q.inner+30)-13,range:5,label:'Counter rune',interaction:true};
  if(q.variant==='jaw'&&d>q.inner+9&&!hitboxAngleContains(angle,q.gapAngle,q.gapHalf*.55))return {x:q.x+Math.cos(q.gapAngle)*(q.r+24),y:q.y+Math.sin(q.gapAngle)*(q.r+24)-13,range:5,label:'Counter rune',interaction:true};
  return {x:q.x,y:q.y-13,range:3,label:'Counter rune',interaction:true};
 }
 const mechanic=autoBattleMechanicGoal();if(mechanic)return mechanic;const refuge=autoBattleRefugeGoal();if(refuge)return refuge;
 // Spires must actually be bumped. Approach, step clear, then re-enter.
 const spire=(game.totems||[]).filter(t=>t.destructible&&t.hp>0).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];
 if(spire){const d=Math.hypot(p.x-spire.x,p.y+13-spire.y)||1;
  return spire.bumpContact?{x:spire.x+(p.x-spire.x||1)/d*65,y:spire.y+(p.y+13-spire.y)/d*65-13,range:4,label:'Break spire',interaction:true}:{x:spire.x,y:spire.y-13,range:1,label:'Break spire',interaction:true};
 }
 const health=(game.healthDrops||[]).filter(m=>p.hp<p.maxHp*profile.heal&&Math.hypot(m.x-p.x,m.y-p.y)<230).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];
 if(health)return {...health,range:8,label:'Recover',interaction:true};
 const spoils=(data.eliteSpoils||[]).find(d=>d.zone===zoneNumber()&&Math.hypot(d.x-p.x,d.y-p.y)<175);
 if(spoils)return {...spoils,range:4,label:'Blessing',interaction:true};
 const nearby=combatTargets(),previous=game.autoDecision?.target;
 const distance=ranged?bodyDistance:meleeDistance;
 const targetScore=e=>{const d=distance(e,p.x,p.y),interrupt=e.eliteTask&&d<200?58:e.charge&&d<185?38:0,guard=nearby.some(o=>o!==e&&(e.shieldLink?.target===o||o.guardIds?.includes(e)))&&d<reach+90?42:0;
  return d-interrupt-guard-(e===previous?22:0)-(1-e.hp/Math.max(e.maxHp||e.hp,1))*18+(e.stagger>0&&d>reach?8:0);};
 // Living Conduit can replace its escorts faster than starter gear can
 // clear them. Close on the last channel, still striking enemies in reach.
 const channel=game.phaseKills+1===game.phaseTarget&&nearby.find(e=>e.eliteTask?.kind==='conduit'&&e.eliteTask.phase==='channel');
 const finish=channel&&nearby.every(e=>e===channel||e.summoned&&e.summonedBy===channel);
 let target=finish?channel:nearby.map(e=>({e,score:targetScore(e)})).sort((a,b)=>a.score-b.score)[0]?.e;
 // A second survivor can be far behind the endless line of uncredited
 // escorts. Once the whole wave has spawned, close on their caster if
 // no other counted foe is in reach. Attacks still use actual distances.
 const owner=target?.summoned&&target.summonedBy,remaining=game.phaseTarget-game.phaseKills;
 if(remaining>1&&game.phaseSpawned===game.phaseTarget&&
    (!game.boss||owner?.interludeEscort===true)&&owner?.eliteTask?.kind==='conduit'&&
    owner.eliteTask.phase==='channel'&&nearby.includes(owner)){
  const wave=nearby.filter(e=>!e.summoned);
  if(wave.length===remaining&&wave.every(e=>e===owner||distance(e,p.x,p.y)>=reach))target=owner;
 }
 const loot=(game.groundLoot||[]).filter(d=>d.age>.35).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];
 if(loot&&(!target||Math.hypot(loot.x-p.x,loot.y-p.y)<profile.loot&&distance(target,p.x,p.y)>reach))return {...loot,range:10,label:'Collect loot',interaction:true};
 if(target){const point=ranged?bodyPoint(target,p.x,p.y):{x:target.x,y:meleeCenterY(target),r:target.rad};return {...point,target,melee:!ranged,range:Math.max(12,reach*(ranged?.83:.74)+point.r),label:ranged?'Keep range':'Engage'};}
 return {x:p.x,y:p.y,range:0,label:'Await enemies'};
}
// All candidate movement is read-only. Terrain collisions are evaluated at
// short swept intervals, and dose/landing risk is separately accumulated.
const AUTO_DIRECTIONS=Array.from({length:16},(_,i)=>({x:Math.cos(i*Math.PI/8),y:Math.sin(i*Math.PI/8)}));
const AUTO_STEP=.16,AUTO_STEPS=4;
function autoUnit(x,y){const n=Math.hypot(x,y);return n>1e-6?{x:x/n,y:y/n}:{x:0,y:0};}
function autoBattleMove(at,v,travel,collide){
 const q={x:at.x,y:at.y},n=Math.max(1,Math.ceil(travel/12));let bump=0;
 for(let i=0;i<n;i++){q.x+=v.x*travel/n;q.y+=v.y*travel/n;const x=q.x,y=q.y;collide(q);bump+=Math.hypot(q.x-x,q.y-y);}
 return {q,bump};
}
// Yellow brackets are an opportunity, never a free interrupt. Only offer a
// stroke that crosses the actual body before release, with clearance for
// the final movement tick. The ordinary dash and tickDashStuns own the hit.
function autoBattleInterrupt({manual=false,fields=null,collide=null}={}){
 const p=game.player;
 if(p.dashTime>0||p.dashCooldown>0)return null;
 const windows=[],rate=manual?delvingTimeMultiplier():1;
 for(const e of game.enemies){
  const c=e.cast,task=e.eliteTask,rush=c?.type==='charge'||c?.type==='eruptionTrail';
  if((!rush&&task?.phase!=='channel')||!resolveEnemy(e)||e.charge||e.stagger>0||c?.resolved)continue;
  // For continuous channels, respect the next committed volley or summon.
  const left=rush?c.windup:task.pending?task.warn:task.total>0?task.total-task.age:Infinity;
  // Skip sub-second flashes at accelerated playback and allow real reaction time.
  if(manual&&rush&&c.total<.6*rate)continue;
  const available=Math.min(.22,left-(manual?.24*rate:.045))*650;
  const body=enemyBody(e),point=bodyPoint(e,p.x,p.y),dx=point.x-p.x,dy=point.y-p.y,d=Math.hypot(dx,dy);
  if(!(available>0)||d>available+body.r+7)continue;
  windows.push({e,rush,body,available,angle:Math.atan2(dy,dx),left,d});
 }
 if(!windows.length)return null;
 windows.sort((a,b)=>Number(b.rush)-Number(a.rush)||a.left-b.left||a.d-b.d);
 if(!collide){
  const scenery=worldScenery(biomeIndex(),p.x,p.y,560,560).filter(o=>!o.decal);
  collide=q=>resolveWorldCollisions(q,scenery);
 }
 let landingFields=fields?.slice(4);
 for(const {e,rush,body,available,angle} of windows.slice(0,3)){
  // An eight-way hint must work with the indicated keyboard direction.
  const octant=(Math.round(angle/(Math.PI/4))+8)%8;
  const dirs=manual?[AUTO_DIRECTIONS[octant*2]]:[0,-1,1,-2,2].map(i=>({x:Math.cos(angle+i*Math.PI/16),y:Math.sin(angle+i*Math.PI/16)}));
  for(const dir of dirs){
   if(segmentsDistance(p.x,p.y,p.x+dir.x*available,p.y+dir.y*available,body.x,body.top,body.x,body.bottom)>body.r+7)continue;
   const end=autoBattleMove(p,dir,.22*650,collide);
   if(end.bump>.01)continue;
   const extra=autoBattleMove(end.q,dir,.09*650,collide);
   if(extra.bump>.01)continue;
   // Never assume released attacks vanish with the caster. Only the
   // matched, still-winding-up rush will be canceled by this counter.
   if(!landingFields)landingFields=Array.from({length:5},(_,i)=>autoBattleThreats((i+4)*.08,.08));
   const exposed=q=>landingFields.some(rows=>rows.some(({f,weight})=>weight>=54&&(!rush||f.windup!==e.cast)&&playerShapeContains(f,q)))||
    game.enemies.some(o=>o!==e&&o.hp>0&&!(o.stagger>.64||o.contact>.64)&&meleeContact(o,q,o.x,o.y,4));
   if(exposed(end.q)||exposed(extra.q)||exposed({x:(end.q.x+extra.q.x)/2,y:(end.q.y+extra.q.y)/2}))continue;
   return {dir,dash:true,interrupt:e,octant};
  }
 }
 return null;
}
// A bounded geometric route around the original scenery collision ellipses.
 // The short-horizon threat beam still makes every immediate movement
 // and dash decision. This supplies an intermediate waypoint only for a
 // blocked non-urgent pursuit or pickup; it never moves the player itself.
function autoBattleRouteEllipses(scenery){
 return scenery.filter(o=>!o.decal).map(o=>{
  const def=environmentProp(o.kind,o.index);return {x:o.x,y:o.y-4*o.s-13,rx:def.rx*o.s+9,ry:def.ry*o.s+7,solid:def.rx>0};
 }).filter(o=>o.solid&&o.rx>0&&o.ry>0);
}
function autoBattleRouteSegment(a,b,obstacles){
 for(const o of obstacles){
  const ax=(a.x-o.x)/o.rx,ay=(a.y-o.y)/o.ry,bx=(b.x-o.x)/o.rx,by=(b.y-o.y)/o.ry,dx=bx-ax,dy=by-ay;
  const t=clamp(-(ax*dx+ay*dy)/Math.max(1e-8,dx*dx+dy*dy),0,1);
  const near=Math.hypot(ax+dx*t,ay+dy*t);
  // A player already brushing the ellipse can route outward. Otherwise
  // demand a 2% clearance, not a chord through the physical boundary.
  if(near<1.02&&!(Math.hypot(ax,ay)<=1.02&&t<.002&&Math.hypot(bx,by)>1.02))return false;
 }
 return true;
}
function autoBattleTerrainRoute(start,goal,obstacles,previous=null){
 if(goal.dashAny||goal.dashAway||goal.dashPoint||goal.dashLine||goal.interaction&&!['Recover','Collect loot','Blessing'].includes(goal.label))return null;
 const dx=start.x-goal.x,dy=start.y-goal.y,d=Math.hypot(dx,dy);
 if(d<65||d<=goal.range+12)return null;
 const range=Math.max(0,goal.range-3),end={x:goal.x+dx/d*range,y:goal.y+dy/d*range};
 if(autoBattleRouteSegment(start,end,obstacles))return null;
 const handoff=20,near=previous&&Math.hypot(previous.point.x-start.x,previous.point.y-start.y)<=handoff;
 if(previous&&!near&&Math.hypot(previous.end.x-end.x,previous.end.y-end.y)<34&&autoBattleRouteSegment(start,previous.point,obstacles))return previous;
 // Limit the graph to six relevant ellipses, nearest to the direct segment
 // in physical world units. All collision ellipses still constrain edges.
 const around=obstacles.map((o,i)=>({o,i,dist:segmentDistance(o.x,o.y,start.x,start.y,end.x,end.y)-Math.max(o.rx,o.ry)}))
  .filter(x=>x.dist<112).sort((a,b)=>a.dist-b.dist||a.i-b.i).slice(0,6).map(x=>x.o);
 const nodes=[start,end];const margin=1.19;
 for(const o of around)for(let i=0;i<8;i++){
  const a=i*Math.PI/4,q={x:o.x+Math.cos(a)*o.rx*margin,y:o.y+Math.sin(a)*o.ry*margin};
  if(obstacles.every(k=>Math.hypot((q.x-k.x)/k.rx,(q.y-k.y)/k.ry)>=1.025))nodes.push(q);
 }
 const dist=nodes.map(()=>Infinity),prev=nodes.map(()=>-1),closed=nodes.map(()=>false);dist[0]=0;
 for(let loop=0;loop<nodes.length;loop++){
  let i=-1;for(let j=0;j<nodes.length;j++)if(!closed[j]&&(i<0||dist[j]<dist[i]))i=j;
  if(i<0||!Number.isFinite(dist[i])||i===1)break;
  closed[i]=true;
  for(let j=1;j<nodes.length;j++){
   if(closed[j]||j===i)continue;
   const a=nodes[i],b=nodes[j],cost=dist[i]+Math.hypot(a.x-b.x,a.y-b.y)+(j===1?0:3);
   if(cost>=dist[j]||!autoBattleRouteSegment(a,b,obstacles))continue;
   dist[j]=cost;prev[j]=i;
  }
 }
 if(prev[1]<0)return null;
 const path=[];for(let i=1;i>0;i=prev[i])path.unshift(nodes[i]);
 if(path.length<2||autoBattleRouteSegment(start,end,obstacles))return null;
 // A near corner chosen again can keep the planner holding or circling
 // inside one stride. Only then, look along the newly computed exit.
 // Angle outward if necessary. Both legs must clear the same obstacles.
 const [corner,next]=path;
 if(near&&corner.x===previous.point.x&&corner.y===previous.point.y){
  const exit=autoUnit(next.x-corner.x,next.y-corner.y),approach=autoUnit(corner.x-start.x,corner.y-start.y);
  // Between close obstacles a full 25px lead can cut both exits.
  // Try a shorter step only after every normal direction has failed.
  for(const span of [25,17,12])for(const bias of [0,.25,.5,1,2,3]){
   const dir=autoUnit(exit.x+approach.x*bias,exit.y+approach.y*bias);
   const lead={x:corner.x+dir.x*span,y:corner.y+dir.y*span};
   if(Math.hypot(lead.x-start.x,lead.y-start.y)<=Math.min(handoff,span)||!autoBattleRouteSegment(start,lead,obstacles)||!autoBattleRouteSegment(lead,next,obstacles))continue;
   path[0]=lead;return {point:lead,end,path};
  }
 }
 return {point:path[0],end,path};
}
function autoBattleGoalError(q,goal){
 if(goal.routePoint)return Math.max(0,Math.hypot(q.x-goal.routePoint.x,q.y-goal.routePoint.y)-5);
 const d=goal.target?(goal.melee?meleeDistance:bodyDistance)(goal.target,q.x,q.y)+(goal.targetRadius||0):Math.hypot(q.x-goal.x,q.y-goal.y);
 return goal.interaction?Math.max(0,d-goal.range):Math.max(0,Math.abs(d-goal.range)-9);
}
function autoBattlePlan({start,speed,goal,previous,fields,bodyRisk,collide,canDash,profile}){
 // Bounded beam: sixteen first directions, then the strongest five partial
 // routes get eight continuations plus the current direct approach and hold.
 const hold={x:0,y:0},priority=goal.interaction?1.05:profile.pursuit;
 const bounds=f=>{
  if(f.shape==='circle'||f.shape==='ring'||f.shape==='arc'){const r=f.r+(f.width||0)/2;return [f.x-r-12,f.x+r+12,f.y-r-15,f.y+r+42];}
  if(f.shape==='segment'){const r=f.width/2;return [Math.min(f.a.x,f.b.x)-r-12,Math.max(f.a.x,f.b.x)+r+12,Math.min(f.a.y,f.b.y)-r-15,Math.max(f.a.y,f.b.y)+r+42];}
  return null;
 };
 const indexed=fields.map(rows=>rows.map(({f,weight})=>({f,weight,b:bounds(f)})));
 const danger=(at,i)=>{let total=0;for(const {f,weight,b} of indexed[i]||[])if((!b||at.x>=b[0]&&at.x<=b[1]&&at.y>=b[2]&&at.y<=b[3])&&playerShapeContains(f,at))total+=weight;return total;};
 const utility=(q,risk,bump,continuity)=>-autoBattleGoalError(q,goal)*priority-risk*profile.caution-bump*2.1+continuity;
 const initial={q:start,risk:0,bump:0,continuity:0,dir:hold,last:previous||hold,peak:0};
 let beam=[initial];
 for(let depth=0;depth<AUTO_STEPS;depth++){
  const out=[],seen=new Set(),j=depth*2;
  for(const state of beam){
   const direct=autoUnit(goal.x-state.q.x,goal.y-state.q.y),directions=[hold,direct,...(depth?AUTO_DIRECTIONS.filter((_,i)=>i%2===0):AUTO_DIRECTIONS),state.last];
   for(const dir of directions){
    const mid=autoBattleMove(state.q,dir,speed*AUTO_STEP/2,collide),end=autoBattleMove(mid.q,dir,speed*AUTO_STEP/2,collide);
    const m=danger(mid.q,j+1),e=danger(end.q,j+2),peak=Math.max(m,e);
    const body=(bodyRisk(mid.q,(j+1)*AUTO_STEP/2)+bodyRisk(end.q,(j+2)*AUTO_STEP/2))*.50;
    const risk=state.risk+(m+e)*.24+body*.34,bumps=state.bump+mid.bump+end.bump;
    const stable=state.continuity+(dir.x*state.last.x+dir.y*state.last.y)*1.8+(dir===hold&&autoBattleGoalError(state.q,goal)<4?1.7:0);
    const first=depth?state.dir:dir,score=utility(end.q,risk+e*.32,bumps,stable);
    out.push({q:end.q,risk,bump:bumps,continuity:stable,dir:first,last:dir,peak:Math.max(state.peak,peak),score});
   }
  }
  out.sort((a,b)=>b.score-a.score);beam=[];
  for(const o of out){const key=Math.round(o.q.x/8)+':'+Math.round(o.q.y/8)+':'+Math.round(o.dir.x*2)+':'+Math.round(o.dir.y*2);if(seen.has(key))continue;seen.add(key);beam.push(o);if(beam.length===5)break;}
 }
 let best=beam[0],choice={...best,dash:false,imminent:best.peak>65};
 if(!canDash)return choice;
 const isCounter=goal.dashAny||goal.dashAway||goal.dashPoint||goal.dashLine;
 // Dash only for an imminent hit, a genuinely better landing, or an actual
 // visible dash-counter interaction. Don't spend it on routine pursuit.
 const current=danger(start,0),early=fields[1]?.some(({f,weight})=>weight>=78&&playerShapeContains(f,start));
 if(!isCounter&&current<65&&!early&&best.peak<75)return choice;
 const direct=autoUnit(goal.x-start.x,goal.y-start.y),dirs=[...AUTO_DIRECTIONS,direct].filter(v=>v.x||v.y);
 for(const dir of dirs){
  let q=start,bumps=0,counter=false,risk=0;
  // The actual guard expires at .35. Simulate the .22s dash in short
  // segments, then evaluate both holding and walking to a clear landing.
  for(let j=1;j<=3;j++){
   const t=j*.08,travel=650*Math.max(0,Math.min(t,.22)-(j-1)*.08),move=autoBattleMove(q,dir,travel,collide);
   if(goal.dashAny)counter=true;
   if(goal.dashPoint&&segmentDistance(goal.dashPoint.x,goal.dashPoint.y,q.x,q.y,move.q.x,move.q.y)<=goal.dashRadius)counter=true;
   if(goal.dashLine&&segmentsDistance(q.x,q.y,move.q.x,move.q.y,goal.dashLine.a.x,goal.dashLine.a.y,goal.dashLine.b.x,goal.dashLine.b.y)<17)counter=true;
   if(goal.dashAway&&Math.hypot(move.q.x-goal.dashAway.x,move.q.y-goal.dashAway.y)-Math.hypot(start.x-goal.dashAway.x,start.y-goal.dashAway.y)>=24)counter=true;
   q=move.q;bumps+=move.bump;risk+=(danger(q,j)*.48+bodyRisk(q,t)*.17)*.05;
  }
  if(bumps>30||isCounter&&!counter&&best.peak<75)continue;
  for(const after of [hold,dir,autoUnit(goal.x-q.x,goal.y-q.y),...AUTO_DIRECTIONS.filter((_,i)=>i%4===0)]){
   let point=q,spread=risk,blocked=bumps,peak=0;
   for(let j=4;j<=8;j++){
    const t=j*.08,move=autoBattleMove(point,after,speed*.08,collide);point=move.q;blocked+=move.bump;
    const hazard=danger(point,j),body=bodyRisk(point,t);spread+=(hazard*.48+body*.17)*(t<=.32?.05:1);if(t>.32)peak=Math.max(peak,hazard);if(j===8)spread+=hazard*.32;
   }
   if(blocked>35||peak>125)continue;
   const score=utility(point,spread,blocked,0)+(counter?125+autoBattleGoalError(point,goal)*priority:-28);
   if(score>choice.score+5&&(counter||spread+18<best.risk||peak<best.peak-60))choice={q:point,dir,score,risk:spread,bump:blocked,peak,dash:true,imminent:!counter,counter};
  }
 }
 return choice;
}
// Contact is measured against the same lower-body capsule as the real
// incoming hit. A point at the feet badly underestimates an approach from
// above. Cache the pursuing vectors once per decision, outside the beam.
function autoBattleContactForecast(p,foes,ranged,learned){
 const low=1-p.hp/Math.max(1,p.maxHp),space=(ranged?22:8)+learned.margin;
 const closing=foes.map(e=>{
  const dx=p.x-e.x,dy=p.y-e.y,distance=Math.hypot(dx,dy)||1;
  const pursuit=e.cast||e.charge?0:Math.max(0,e.speed||0)*.90;
  return {x:e.x,y:meleeCenterY(e),dx,dy,distance,pursuit,radius:meleeContactRadius(e),
   contact:e.contact,stagger:e.stagger,cost:(2.25+low*2)*(e.boss||e.elite?1.25:1)*learned.risk};
 });
 return function contactRisk(q,t){
  let risk=0;
  for(const e of closing){
   if(e.stagger>t||e.contact>t+.22)continue;
   const fraction=Math.min(e.distance,e.pursuit*t)/e.distance;
   const x=e.x+e.dx*fraction,y=e.y+e.dy*fraction;
   const dx=q.x-x,dy=(q.y-y)*MELEE_DEPTH,radius=e.radius;
   if(dx*dx+dy*dy>=(radius+space)*(radius+space))continue;
   const gap=Math.hypot(dx,dy)-radius;
   risk+=(space-gap)*e.cost;
   // Keep a distinct cost for crossing into contact, even at full health.
   if(gap<1)risk+=42;
  }
  return risk;
 };
}
function autoBattleSteering(dt){
 const p=game.player;if(p.dashTime>0)return {x:p.dashDX,y:p.dashDY,label:'Dashing'};
 if(!game.autoDecision||game.frame>=game.autoDecision.until){
  const lesson=autoBattleActiveLesson(),goal=autoBattleGoal(),speed=playerMoveSpeed(),profile=autoBattleLearnedProfile(autoBattleProfile(),lesson),bodyLearning=autoBattleBodyLearning(lesson),radius=Math.max(420,speed*.70+350);
  goal.targetRadius=goal.target?goal.r:0;
  const scenery=worldScenery(biomeIndex(),p.x,p.y,radius*2,radius*2).filter(o=>!o.decal&&environmentProp(o.kind,o.index).rx>0&&Math.hypot(o.x-p.x,o.y-p.y)<radius);
  const fields=Array.from({length:9},(_,i)=>autoBattleThreats(i*.08,.08));
  const foes=game.enemies.filter(e=>e.hp>0&&Math.hypot(e.x-p.x,e.y-p.y)<reachForAuto()+140).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y)).slice(0,30);
  const bodyRisk=autoBattleContactForecast(p,foes,isRanged(),bodyLearning);
  const start={x:p.x,y:p.y};
  const route=autoBattleTerrainRoute(start,goal,autoBattleRouteEllipses(scenery),game.autoDecision?.route||null);
  const navigation=route?{...goal,x:route.point.x,y:route.point.y,routePoint:route.point}:goal;
  const collide=q=>resolveWorldCollisions(q,scenery);
  const interrupt=!goal.interaction&&autoBattleInterrupt({fields,collide});
  const plan=interrupt||autoBattlePlan({start,goal:navigation,previous:game.autoDecision,speed,fields,bodyRisk,collide,canDash:p.dashCooldown<=0,profile});
  if(plan.dash){p.vx=plan.dir.x;p.vy=plan.dir.y;dash('auto');}
  game.autoDecision={...plan.dir,until:game.frame+.12,label:interrupt?'Counter':plan.counter?goal.label:plan.imminent?'Evade':goal.label,target:interrupt?.interrupt||goal.target||null,route:interrupt?null:route};
 }
 return game.autoDecision;
}
function reachForAuto(){return Math.max(240,attackReach()+100);}
function autoBattleChooseBoon(drop){
 const order=game.player.hp<game.player.maxHp*.45?['quagmire','windstep','stoneguard','momentum','fervor']:['momentum','fervor','cascade','stoneguard','windstep','longarm','quagmire','silence','bounty','harvest'];
 const id=order.find(id=>drop.choices.includes(id))||drop.choices[0];
 if(openEliteReward(drop.id)){chooseEliteBoon(id);return true;}return false;
}
function installAutoBattleUI(){
 const stage=$('stageWrap');if($('autoBattleControls'))return;watchWaveSaves();watchAutoDefeatInput();
 stage.insertAdjacentHTML('beforeend','<div id="autoBattleControls" class="auto-battle-controls hidden"><button type="button" id="autoBattleToggle" aria-pressed="false"><span class="auto-orbit" aria-hidden="true">◉</span><span><b id="autoBattleModeLabel">Auto delve</b><small id="autoBattleRate">0.5×</small></span></button><div class="auto-battle-info"><b id="autoBattleStatus">Manual</b><small id="autoBattleNext"></small></div></div>');
 $('autoBattleToggle').onclick=()=>{data.autoBattle=data.autoBattle!==true;game.autoDecision=null;if(!data.autoBattle){clearAutoBattleLesson();cancelAutoInterlude();}else{game.autoManualUntil=0;toast('Auto delve enabled','Move or dash to take over. Idle combat uses '+autoBattleRate()+'× speed.');}save();refreshAutoBattleUI();};
 bindTouchNavigation($('autoBattleToggle'));installParry();
 for(const id of ['dashButton','gameCanvas','joystickZone'])$(id)?.addEventListener('pointerdown',autoBattleInput,true);
 document.addEventListener('keydown',e=>{if(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Space'].includes(e.code))autoBattleInput();},true);
}
function refreshAutoBattleUI(){
 const host=$('autoBattleControls');if(!host)return;
 const visible=game.scene==='combat'&&(game.status==='running'||!!game.autoInterlude)&&!drawerKind&&$('overlay').classList.contains('hidden')&&!game.customizing&&tourIndex<0;
 host.classList.toggle('hidden',!visible);
 const vow=activeDelveVow(),active=data.autoBattle===true,manual=active&&autoBattleManualInput(),engaged=autoBattleEngaged(),pending=game.autoInterlude,next=autoBattleNext(),lesson=pending?.lesson||autoBattleActiveLesson();
 $('autoBattleToggle').disabled=!!vow;$('autoBattleToggle').setAttribute('aria-pressed',String(active&&!vow));host.classList.toggle('auto-enabled',active);
 $('autoBattleModeLabel').textContent=vow?delveVowName(vow.mask):'Auto delve';$('autoBattleRate').textContent=vow?'Manual only':autoBattleRate()+'×';
 const status=game.manualPaused?'Paused':pending?(pending.kind==='retry'?'Retry wave '+(pending.phase+1):'Next floor')+' · '+Math.ceil(pending.left)+'s':engaged?(game.autoDecision?.label||'Auto battling'):manual?'Manual control':active?'Standby':'Manual combat';
 $('autoBattleStatus').textContent=vow?(vow.mask&1?(vow.damageBroken?'Unbroken lost':'Unbroken intact'):(vow.dashBroken?'Measured lost':'Measured intact')):status;
 $('autoBattleNext').textContent=vow?(vow.mask&2?(vow.dashBroken?'Dash vow lost':'Dashes '+vow.dashes+'/'+DELVE_VOW_DASH_LIMIT):'Take no damage'):active&&lesson?'Retry '+lesson.count+' · '+lesson.label:next?'Next: '+Math.round((next.rate+delveVowBonus())*100)/100+'× after floor '+next.floor:'Max frontier speed'+(delveVowBonus()<.05?' · Oaths +'+Math.round(delveVowBonus()*100)+'%':'');
 if(visible&&!vow&&!pending&&!game.manualPaused&&!game.menuPaused&&!document.hidden){
  // Let a tracked bar order share the existing line during Auto.
  // Retries, mechanic hints and the return strike keep precedence.
  const order=engaged&&!lesson&&data.ironOrder;
  if(order&&order.left>0&&(order.key==='forge'||order.key==='mine')){
   const action=order.key==='mine'?'Mining':'Forging';
   $('autoBattleNext').textContent=action+' · '+order.left+(order.left===1?' bar left':' bars left');
  }
  const p=game.player,cue=!engaged&&autoBattleInterrupt({manual:true});
  if(cue){
   // Diagonal arrows are missing from some mobile system fonts.
   const direction=['right','down right','down','down left','left','up left','up','up right'][cue.octant];
   const compact=window.innerWidth<=360;
   $('autoBattleStatus').innerHTML=(compact?'Dash ':'Interrupt ')+'<svg width="1em" height="1em" viewBox="0 0 16 16" role="img" aria-label="'+direction+'" style="vertical-align:-.12em"><path transform="rotate('+cue.octant*45+' 8 8)" d="M2 8H14M9 3L14 8L9 13" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" fill="none"/></svg>';
   $('autoBattleNext').textContent=compact?'to interrupt':'Dash through';
  }else if(p.refundFlashUntil>game.frame&&p.refundedDashSerial===p.dashSerial&&p.dashCooldown<=0){
   // Match the existing confirmation ring. A planned dash alone never earns this.
   $('autoBattleStatus').textContent='Counter';$('autoBattleNext').textContent='Dash ready';
  }else if(engaged&&status==='Counter'){
   $('autoBattleNext').textContent='Dash through';
  }else if(!engaged)showWalkingHedgeHint();
 }
 refreshParry(visible);
 if(drawerKind==='settings')refreshDisplayModes();
}
function renderDisplayModes(root){
 const panel=document.createElement('section');panel.className='settings-group auto-tactics-settings';
 panel.innerHTML='<div class="settings-item"><div><strong>Dungeon graphics</strong><small>Choose 2D or 3D, then HD or Lite models.</small></div><button type="button" id="combatViewToggle" aria-label="Toggle 3D combat view" aria-pressed="true">3D</button><button type="button" id="sculptureViewToggle" aria-label="Toggle detailed 3D character models" aria-pressed="true">HD</button></div><div class="settings-item"><div><strong>Parry · F</strong><small>Tap as a foe reaches you. Block one body hit, projectile, charge or cleave in 0.3s. Your next hit gains 60% for 2.2s. Dodge floor hazards.</small></div></div>';
 root.append(panel);
 $('combatViewToggle').onclick=()=>{data.combatView3D=data.combatView3D===false;save();refreshAutoBattleUI();};
 $('sculptureViewToggle').onclick=()=>{data.sculptureDetail=data.sculptureDetail===false;save();refreshAutoBattleUI();};
 for(const id of ['combatViewToggle','sculptureViewToggle'])bindTouchNavigation($(id));
 refreshDisplayModes();
}
function refreshDisplayModes(){
 const view=$('combatViewToggle');if(!view)return;view.textContent=data.combatView3D===false||delve3DFailed?'2D':'3D';view.setAttribute('aria-pressed',String(data.combatView3D!==false&&!delve3DFailed));const quality=$('sculptureViewToggle'),failed=!!delve3D?.sculptureFailed||D3_SCULPTURE_ASSETS.hero.state==='failed',hd=data.sculptureDetail!==false&&!failed;quality.disabled=failed;quality.classList.toggle('hidden',data.combatView3D===false||delve3DFailed);quality.textContent=hd?'HD':'Lite';quality.setAttribute('aria-pressed',String(hd));quality.title=failed?'Detailed models unavailable on this device; classic 3D remains active':hd?'Detailed 3D models; switch to lightweight classic 3D':'Classic 3D models; switch to detailed sculpture';view.title=delve3DFailed?'3D unavailable on this device; classic renderer is active':'Switch between new 3D and classic 2D combat';
}
