/* Auto-delving: the same simulator, gear, hazards and loot as manual combat.
   The controller never changes health, damage, hit tests or drops. */
const AUTO_BATTLE_MILESTONES=Object.freeze([
 {floor:0,rate:.50},{floor:1,rate:.55},{floor:5,rate:.60},{floor:15,rate:.65},
 {floor:35,rate:.70},{floor:75,rate:.75},{floor:155,rate:.80},{floor:315,rate:.85}
]);
const AUTO_BATTLE_RETRY=4;
function autoBattleRate(cleared=data.cleared){return AUTO_BATTLE_MILESTONES.filter(t=>cleared>=t.floor).at(-1)?.rate||.5;}
function autoBattleNext(){return AUTO_BATTLE_MILESTONES.find(t=>t.floor>data.cleared);}
function autoBattleManualInput(){
 return !!(game.joystick.pointer!==null||game.mouseMove.active||
 ['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight','Space'].some(k=>game.keys[k])||
 performance.now()<(game.autoManualUntil||0));
}
function autoBattleEngaged(){
 return data.autoBattle===true&&game.scene==='combat'&&game.status==='running'&&!game.manualPaused&&!game.menuPaused&&!game.customizing&&!drawerKind&&!document.hidden&&$('overlay').classList.contains('hidden')&&tourIndex<0&&!autoBattleManualInput();
}
function autoBattleOutOfAmmo(){const key=ammunitionResource();return !!key&&ammunitionCharge(key)<=0&&(data[key]||0)<1;}
function autoBattleClock(){return autoBattleEngaged()?autoBattleRate():1;}
function autoBattleInput(){game.autoManualUntil=performance.now()+450;}
function autoBattleRetryPhase(){
 // Only a fully finished encounter counts. Required surviving summons and
 // released attacks must be faced again if they defeated the player.
 return Math.min(6,Math.max(0,game.phase+(game.transition>0?1:0)));
}
function scheduleAutoInterlude(kind,phase=0){
 game.autoInterlude={kind,phase,left:AUTO_BATTLE_RETRY,floor:data.floor,rareCount:game.rareEliteCount||0};
 game.autoBattleDriving=false;
}
function cancelAutoInterlude(){
 const pending=game.autoInterlude;game.autoInterlude=null;
 if(!pending)return;
 if(game.status==='dead')showDeathAgain();else if(game.status==='clear')showClearAgain();
}
function updateAutoBattleInterlude(dt){
 const a=game.autoInterlude;if(!a)return;
 if(!data.autoBattle){cancelAutoInterlude();return;}
 if(game.scene!=='combat'||drawerKind||game.manualPaused||game.customizing||document.hidden||!$('overlay').classList.contains('hidden'))return;
 if(a.floor!==data.floor){game.autoInterlude=null;return;}
 a.left=Math.max(0,a.left-dt);
 if(a.left>0||autoBattleOutOfAmmo())return;
 game.autoInterlude=null;
 if(a.kind==='advance'){startFloor();return;}
 // Bank earned items in their original floor cache; retain the rare quota.
 resetRun();game.rareEliteCount=a.rareCount;game.rareEliteSpawned=a.rareCount>=rareEliteQuota();
 game.status='running';game.phase=a.phase-1;game.autoBattleDriving=true;nextPhase();save();refreshUI();
}
function autoBattleThreats(){
 const shapes=[];
 const add=(f,weight)=>{if(f?.shape)shapes.push({f,weight});};
 for(const e of game.enemies){
  const c=e.cast;if(e.charge){const a={x:e.x,y:e.y},length=Math.min(180,e.charge.remaining||180);add({shape:'segment',a,b:{x:a.x+Math.cos(e.charge.angle)*length,y:a.y+Math.sin(e.charge.angle)*length},width:60},85);}
  if(!c||isReflectCast(c))continue;
  const urgent=c.windup<.45?95:45;
  for(const f of c.shapes||[])add(f,urgent);
  if(c.type==='ground')for(const t of c.targets||[])add({...t,shape:'circle'},urgent);
  if(c.type==='beam'&&c.origin)add({shape:'segment',a:c.origin,b:{x:c.origin.x+Math.cos(c.angle)*540,y:c.origin.y+Math.sin(c.angle)*540},width:c.beamWidth||40},urgent);
  if(c.type==='cleave'&&c.origin)add({...c,shape:'cone'},urgent);
  if(c.themed)for(const f of themedFields(c.themed,0))if(f.start<=.65)add(f,urgent);
 }
 for(const h of game.hazards||[]){
  if(h.delay>.8||h.playerHit&&!h.lingering)continue;
  const weight=h.delay>0?55:110;
  if(h.wave)add({...h,shape:'ring',inner:Math.max(0,h.inner-15),r:h.r+20},weight);
  else if(h.shape)add(h,weight);
  else if(h.type==='ground')add({...h,shape:'circle'},weight);
  else if(Number.isFinite(h.angle))add({shape:'segment',a:h,b:{x:h.x+Math.cos(h.angle)*h.length,y:h.y+Math.sin(h.angle)*h.length},width:h.width},weight);
 }
 for(const event of game.themedEvents||[])if(!event.done)for(const f of themedFields(event,event.age+.22))if(f.start<=event.age+.65&&f.end>=event.age)add(f,90);
 for(const s of (game.hostileShots||[]).slice(0,60)){
  if(Math.hypot(s.x-game.player.x,s.y-game.player.y)>230)continue;
  add({shape:'segment',a:s,b:{x:s.x+(s.vx||0)*.42,y:s.y+(s.vy||0)*.42},width:Math.max(12,(s.rad||5)*2)},58);
 }
 return shapes;
}
function autoBattleGoal(){
 const p=game.player,reach=attackReach(),ranged=isRanged();
 // Gold mechanics use their real ground entry locations, including jaw openings.
 const reflect=game.enemies.map(e=>e.cast).find(isReflectCast)||(game.releasedWards||[]).map(w=>w.cast).find(isReflectCast);
 if(reflect?.point&&!reflect.resolved){
  const q=reflect.point,d=Math.hypot(p.x-q.x,p.y+13-q.y),angle=d>2?Math.atan2(p.y+13-q.y,p.x-q.x):q.gapAngle||0;
  if(!q.armed)return {x:q.x+Math.cos(angle)*(q.inner+30),y:q.y+Math.sin(angle)*(q.inner+30)-13,range:5,label:'Counter rune'};
  if(q.variant==='jaw'&&d>q.inner+9&&!hitboxAngleContains(angle,q.gapAngle,q.gapHalf*.55))return {x:q.x+Math.cos(q.gapAngle)*(q.r+24),y:q.y+Math.sin(q.gapAngle)*(q.r+24)-13,range:5,label:'Counter rune'};
  return {x:q.x,y:q.y-13,range:3,label:'Counter rune'};
 }
 // Spires must actually be bumped. Approach, step clear, then re-enter.
 const spire=(game.totems||[]).filter(t=>t.destructible&&t.hp>0).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];
 if(spire){const d=Math.hypot(p.x-spire.x,p.y+13-spire.y)||1;
  return spire.bumpContact?{x:spire.x+(p.x-spire.x||1)/d*65,y:spire.y+(p.y+13-spire.y)/d*65-13,range:4,label:'Break spire'}:{x:spire.x,y:spire.y-13,range:1,label:'Break spire'};
 }
 const health=(game.healthDrops||[]).filter(m=>p.hp<p.maxHp*.75&&Math.hypot(m.x-p.x,m.y-p.y)<230).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];
 if(health)return {...health,range:8,label:'Recover'};
 const spoils=(data.eliteSpoils||[]).find(d=>d.zone===zoneNumber()&&Math.hypot(d.x-p.x,d.y-p.y)<175);
 if(spoils)return {...spoils,range:4,label:'Blessing'};
 const nearby=combatTargets().sort((a,b)=>bodyDistance(a,p.x,p.y)-bodyDistance(b,p.x,p.y));
 const target=nearby.find(e=>(e.eliteTask?.interruptible||e.charge)&&bodyDistance(e,p.x,p.y)<185)||nearby[0];
 const loot=(game.groundLoot||[]).filter(d=>d.age>.35).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];
 if(loot&&(!target||Math.hypot(loot.x-p.x,loot.y-p.y)<95&&bodyDistance(target,p.x,p.y)>reach))return {...loot,range:10,label:'Collect loot'};
 if(target){const point=bodyPoint(target,p.x,p.y);return {...point,target,range:Math.max(12,reach*(ranged?.72:.70)+point.r),label:ranged?'Keep range':'Engage'};}
 return {x:p.x,y:p.y,range:0,label:'Await enemies'};
}
function autoBattleSteering(dt){
 const p=game.player;
 // Re-plan at a bounded frequency rather than evaluating every projectile every render.
 if(!game.autoDecision||game.frame>=game.autoDecision.until){
  const goal=autoBattleGoal(),shapes=autoBattleThreats(),speed=playerMoveSpeed(),distance=Math.hypot(p.x-goal.x,p.y-goal.y);
  const enemies=game.enemies.filter(e=>Math.hypot(e.x-p.x,e.y-p.y)<reachForAuto()).slice(0,24);
  const candidates=[{x:0,y:0},...Array.from({length:16},(_,i)=>({x:Math.cos(i*Math.PI/8),y:Math.sin(i*Math.PI/8)}))];
  if(distance>1)candidates.push({x:(goal.x-p.x)/distance,y:(goal.y-p.y)/distance});
  const look=Math.min(78,speed*.38);
  function score(v,travel=look){
   const q={x:p.x+v.x*travel,y:p.y+v.y*travel};const original={...q};resolveWorldCollisions(q);
   let value=-Math.abs(Math.hypot(q.x-goal.x,q.y-goal.y)-goal.range)*.43-Math.hypot(original.x-q.x,original.y-q.y)*1.7;
   const halfway={x:(p.x+q.x)/2,y:(p.y+q.y)/2};
   for(const {f,weight} of shapes){if(playerShapeContains(f,q))value-=weight;if(playerShapeContains(f,halfway))value-=weight*.36;}
   for(const e of enemies){const d=Math.hypot(e.x-q.x,e.y-q.y);if(d<e.rad+34)value-=(e.rad+34-d)*1.7;}
   // Don't endlessly oscillate near the ideal distance.
   if(v.x===0&&v.y===0)value+=distance<goal.range+8&&distance>goal.range-8?10:0;
   if(game.autoDecision)value+=(v.x*game.autoDecision.x+v.y*game.autoDecision.y)*2;
   return value;
  }
  let best=candidates[0],bestScore=-Infinity;
  for(const v of candidates){const s=score(v);if(s>bestScore){bestScore=s;best=v;}}
  const imminent=shapes.some(o=>o.weight>=80&&playerShapeContains(o.f,p));
  const dashVector=best.x||best.y?best:null;
  if(imminent&&dashVector&&p.dashCooldown<=0&&p.dashTime<=0&&score(best,130)>bestScore-12){
   p.vx=best.x;p.vy=best.y;dash();
  }
  game.autoDecision={...best,until:game.frame+.12,label:imminent?'Evade':goal.label};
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
 const stage=$('stageWrap');if($('autoBattleControls'))return;
 stage.insertAdjacentHTML('beforeend','<div id="autoBattleControls" class="auto-battle-controls hidden"><button type="button" id="autoBattleToggle" aria-pressed="false"><span class="auto-orbit" aria-hidden="true">◉</span><span><b>Auto delve</b><small id="autoBattleRate">0.5×</small></span></button><div class="auto-battle-info"><b id="autoBattleStatus">Manual</b><small id="autoBattleNext"></small></div><button type="button" id="combatViewToggle" aria-label="Toggle 3D combat view" aria-pressed="true">3D</button><button type="button" id="sculptureViewToggle" aria-label="Toggle detailed 3D character models" aria-pressed="true">HD</button></div>');
 $('autoBattleToggle').onclick=()=>{data.autoBattle=data.autoBattle!==true;game.autoDecision=null;if(!data.autoBattle)cancelAutoInterlude();else{game.autoManualUntil=0;toast('Auto delve enabled','Move or dash to take over. Idle combat uses '+autoBattleRate()+'× speed.');}save();refreshAutoBattleUI();};
 $('combatViewToggle').onclick=()=>{data.combatView3D=data.combatView3D===false;save();refreshAutoBattleUI();};
 $('sculptureViewToggle').onclick=()=>{data.sculptureDetail=data.sculptureDetail===false;save();refreshAutoBattleUI();};
 for(const id of ['autoBattleToggle','combatViewToggle','sculptureViewToggle'])bindTouchNavigation($(id));
 for(const id of ['dashButton','gameCanvas','joystickZone'])$(id)?.addEventListener('pointerdown',autoBattleInput,true);
 document.addEventListener('keydown',e=>{if(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Space'].includes(e.code))autoBattleInput();},true);
}
function refreshAutoBattleUI(){
 const host=$('autoBattleControls');if(!host)return;
 const visible=game.scene==='combat'&&(game.status==='running'||!!game.autoInterlude)&&!drawerKind&&$('overlay').classList.contains('hidden')&&!game.customizing&&tourIndex<0;
 host.classList.toggle('hidden',!visible);
 const active=data.autoBattle===true,manual=active&&autoBattleManualInput(),engaged=autoBattleEngaged(),pending=game.autoInterlude,next=autoBattleNext();
 $('autoBattleToggle').setAttribute('aria-pressed',String(active));host.classList.toggle('auto-enabled',active);
 $('autoBattleRate').textContent=autoBattleRate()+'×';
 const status=game.manualPaused?'Paused':pending?(pending.kind==='retry'?'Retry wave '+(pending.phase+1):'Next floor')+' · '+Math.ceil(pending.left)+'s':engaged&&autoBattleOutOfAmmo()?'Waiting for ammo':engaged?(game.autoDecision?.label||'Auto battling'):manual?'Manual control':active?'Standby':'Manual combat';
 $('autoBattleStatus').textContent=status;
 $('autoBattleNext').textContent=next?'Next: '+next.rate+'× after floor '+next.floor:'Max auto speed';
 const view=$('combatViewToggle');view.textContent=data.combatView3D===false||delve3DFailed?'2D':'3D';view.setAttribute('aria-pressed',String(data.combatView3D!==false&&!delve3DFailed));const quality=$('sculptureViewToggle'),failed=!!delve3D?.sculptureFailed||D3_SCULPTURE_ASSETS.hero.state==='failed',hd=data.sculptureDetail!==false&&!failed;quality.disabled=failed;quality.classList.toggle('hidden',data.combatView3D===false||delve3DFailed);quality.textContent=hd?'HD':'Lite';quality.setAttribute('aria-pressed',String(hd));quality.title=failed?'Detailed models unavailable on this device; classic 3D remains active':hd?'Detailed 3D models; switch to lightweight classic 3D':'Classic 3D models; switch to detailed sculpture';view.title=delve3DFailed?'3D unavailable on this device; classic renderer is active':'Switch between new 3D and classic 2D combat';
}
