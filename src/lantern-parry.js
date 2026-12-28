// A hand-timed response to one connecting attack. All timestamps use the
// simulation clock, including the earned follow-up. No progress under menus.
const LANTERN_PARRY=Object.freeze({window:.30,preview:.15,overlap:.18,recovery:3.6,success:1.8,returnTime:2.2,bonus:.6});
function readyParry(preview=false){
 const p=game.player;
 // Body contact repeats after .60s, just .13s after normal hit recovery.
 // A deliberate press can overlap the tail of that recovery. Its .30s starts
 // on press, and hurt() still ignores every protected hit before parryImpact.
 const overlap=p.hitInvuln>0&&p.invuln<=p.hitInvuln+1e-8&&(preview||p.invuln<=LANTERN_PARRY.overlap+1e-8);
 return movementDashAllowed()&&!game.autoInterlude&&!document.hidden&&p.hp>0&&
  !(p.dashTime>0||p.dashGuard>0||p.invuln>0&&!overlap||p.parry?.readyAt>game.frame);
}
function pressParry(){
 if(!readyParry())return false;
 const assisted=game.autoBattleDriving&&autoBattleEngaged();
 if(!assisted)autoBattleInput();
 const t=game.frame,at=game.player,threat=parryWarning();
 const bearing=threat&&Number.isFinite(threat.vx+threat.vy)&&game.hostileShots.includes(threat)?
  Math.atan2(-threat.vy,-threat.vx):threat?Math.atan2(threat.y-at.y,threat.x-at.x):null;
 game.player.parry={bearing,opened:t,until:t+LANTERN_PARRY.window,readyAt:t+LANTERN_PARRY.recovery,
  caught:-1,chargedUntil:-1,spent:-1};
 // A lone press during Auto plants the hero for this guard at Auto speed.
 // Steering and dash already cancel the current decision on input.
 if(assisted)game.autoDecision={x:0,y:0,until:at.parry.until+1e-9,label:'Guard up',guard:at.parry};
 refreshAutoBattleUI();return true;
}
function parryImpact(kind){
 const p=game.player,w=p.parry,t=game.frame;
 if(!w||w.caught>=0||t<w.opened||t>w.until+1e-9||!['body','shot','charge','cleave'].includes(kind))return false;
 w.caught=t;w.readyAt=t+LANTERN_PARRY.success;w.chargedUntil=t+LANTERN_PARRY.returnTime;
 if(game.autoDecision?.guard===w)game.autoDecision=null;
 floater(p.x,p.y-90,'Parried','#bdfff3');
 const note=game.floaters.at(-1);
 if(data.combatView3D!==false&&note)note.impact={parry:true,head:95};
 return true;
}
function parryReturn(){
 const w=game.player.parry,t=game.frame;
 if(!w||w.caught<0||w.spent>=0||t<w.caught||t>w.chargedUntil)return 1;
 w.spent=t;return 1+LANTERN_PARRY.bonus;
}
// Project the actual lower-body capsule in relative motion. This is an
// opportunity, not a promise: stepping away can still avoid the attack.
function parryForecast(lead,planted=false){
 const p=game.player,pace=planted?0:playerMoveSpeed(),vx=(p.vx||0)*pace,vy=(p.vy||0)*pace;
 const stride=Math.hypot(vx,vy);
 const playerAt=t=>({x:p.x+vx*t,y:p.y+vy*t});
 let next=null;
 function offer(source,kind,at){
  if(at>lead+1e-8||next&&at>=next.at||at+LANTERN_PARRY.overlap<p.invuln-1e-8)return;
  // hurtEncounter gives each elite attack its own hit timer.
  const owner=kind==='shot'?source.owner:source;
  if(owner&&!owner.uncommon&&(owner.boss||owner.elite||owner.bossElite||owner.champion)){
   const effect=kind==='shot'?source.attack||source.enemyHits||source:kind==='cleave'?source.cast:kind==='charge'?source.charge:source;
   if(effect.playerHurtUntil>game.frame+at)return;
  }else if(at<p.invuln-1e-8)return;
  next={source,kind,at};
 }
 // Use the normal swept hit check, including a moving defender and the
 // remaining lifetime of a projectile or a committed charge.
 function crossing(source,kind,sx,sy,duration,r){
  let end=Math.min(duration,next?.at??lead);if(!(end>0)||!Number.isFinite(sx+sy))return;
  const dx=source.x-p.x,dy=source.y-p.y;
  if(Math.abs(dx)>PLAYER_HURTBOX.radius+r+Math.abs(sx-vx)*end||
     Math.abs(dy)>-PLAYER_HURTBOX.top+r+Math.abs(sy-vy)*end)return;
  const hits=t=>playerProjectileContains(source,{x:source.x+sx*t,y:source.y+sy*t},r,p,playerAt(t));
  if(!hits(end))return;
  if(end>LANTERN_PARRY.window&&hits(LANTERN_PARRY.window))end=LANTERN_PARRY.window;
  let from=0;
  for(let i=0;i<6;i++){const mid=(from+end)/2;if(hits(mid))end=mid;else from=mid;}
  offer(source,kind,end);
 }
 for(const s of game.hostileShots)crossing(s,'shot',s.vx,s.vy,s.life,s.rad);
 const factor=enemyMovementFactor();
 for(const e of game.enemies){
  if(!(e.hp>0)||e.stagger>lead)continue;
  if(e.charge&&!e.charge.hitPlayer){
   const speed=460*factor,a=e.charge.angle;
   crossing(e,'charge',Math.cos(a)*speed,Math.sin(a)*speed,e.charge.remaining/speed,enemyChargeHalfWidth(e));
  }
  const cast=e.cast;
  if(cast?.type==='cleave'&&cast.windup<=lead&&playerSectorContains(cast.origin,0,cast.reach,cast.angle,cast.halfAngle,playerAt(cast.windup)))offer(e,'cleave',cast.windup);
  const start=Math.max(0,e.contact||0,e.stagger||0),until=next?.at??lead;
  if(start>until)continue;
  const dx=e.x-p.x,dy=e.y-p.y,d=Math.hypot(dx,dy)||1;
  const walk=cast&&!isReflectCast(cast)||e.charge?0:e.uncommon&&d<175?-.5:e.uncommon&&d<280?0:
   e.boss&&game.totems?.some(t=>t.owner===e)?.2:1;
  const speed=(e.speed||0)*factor*walk*(e.frozen>0?1-(.05+(e.frostRank||1)*.02):1);
  if(d>e.rad+5-PLAYER_HURTBOX.top+until*(stride+Math.abs(speed)))continue;
  // Respect the source's own recovery. A collision occurring while protected
  // is spent, so do not move its prediction to the end of invulnerability.
  for(let at=start;;){
   const left=Math.max(0,1-speed*Math.max(0,at-(e.stagger||0))/d);
   if(meleeContact(e,playerAt(at),p.x+dx*left,p.y+dy*left)){offer(e,'body',at);break;}
   if(at>=until||!speed&&!vx&&!vy)break;
   at=Math.min(until,at+.03,at<LANTERN_PARRY.window?LANTERN_PARRY.window:Infinity);
  }
 }
 return next;
}
function parryWarning(details=false){
 const next=parryForecast(LANTERN_PARRY.window);
 if(!next)return false;
 // Don't invite the player to stop for a hit that would then miss.
 const alert=game.autoBattleDriving&&autoBattleEngaged()?parryForecast(LANTERN_PARRY.window,true):next;
 return details?alert:alert?.source||false;
}

// Poll just the imminent threat on each drawn combat frame. The ordinary HUD
// refresh is slower than a parry, so update on entering or leaving its cue.
function parryFrame(){
 const button=$('parryButton');
 if(!button||button.classList.contains('hidden'))return null;
 if(autoBattleEngaged()){
  // Only signal a hit Auto is about to take that stopping to guard
  // can also catch. A different attacker may arrive first on planting.
  if(!game.autoBattleDriving)return null;
  const warning=readyParry()&&parryWarning(true);
  if((button.dataset.signal==='timing')!==!!warning)refreshAutoBattleUI();
  return warning?{...warning,timing:true}:null;
 }
 const w=game.player.parry;
 if(!readyParry(true)){
  if(button.dataset.signal==='timing'||button.dataset.signal==='raised'&&w&&(w.caught>=0||game.frame>w.until))refreshAutoBattleUI();
  return null;
 }
 const warning=parryForecast(LANTERN_PARRY.window+Math.min(.18,LANTERN_PARRY.preview*delvingTimeMultiplier()));
 const timing=!!warning&&warning.at<=LANTERN_PARRY.window+1e-8&&readyParry();
 if((button.dataset.signal==='timing')!==timing)refreshAutoBattleUI();
 if(!warning)return null;
 return {...warning,timing};
}
function drawParryCue(p,cue,field){
 const e=cue.source,shot=cue.kind==='shot',unit=game.viewWidth/Math.max(1,canvas.clientWidth);
 const body=shot?null:enemyBody(e),x=e.x,y=shot?e.y:e.boss||e.elite?(body.top+body.bottom)/2:e.y-e.rad*1.9;
 const dx=x-p.x,dy=y-p.y+27,d=Math.hypot(dx,dy),a=d?Math.atan2(dy,dx):-Math.PI/2;
 const lift=Math.max((shot?20:30)*unit,46*unit-d);
 const bright=cue.timing,edge=bright?'#8bffdf':'#ffedd0';
 if(!field&&typeof d3CombatFrame==="function")field=d3CombatFrame([]);
 const spot=field?d3ShieldPlace(field,cue,x,y,a,lift):{x:x+Math.cos(a)*lift,y:y+Math.sin(a)*lift,angle:a};
 ctx.save();ctx.translate(spot.x,spot.y);ctx.scale(unit,unit);
 ctx.lineJoin='round';ctx.lineCap='round';
 // The pointer identifies the source of the impending strike. Only the
 // earliest impact gets a shield, even in a crowd. No pulse or screen flash.
 ctx.save();ctx.rotate(spot.angle);ctx.beginPath();ctx.moveTo(-9,-5);ctx.lineTo(-19,0);ctx.lineTo(-9,5);
 ctx.fillStyle=edge;ctx.strokeStyle='#07111c';ctx.lineWidth=4;ctx.stroke();ctx.fill();ctx.restore();
 ctx.beginPath();ctx.moveTo(0,-11);ctx.lineTo(10,-7);ctx.lineTo(9,2);ctx.quadraticCurveTo(8,8,0,12);
 ctx.quadraticCurveTo(-8,8,-9,2);ctx.lineTo(-10,-7);ctx.closePath();
 ctx.strokeStyle='#07111c';ctx.lineWidth=5;ctx.stroke();
 ctx.fillStyle=bright?'#136464':'#171e28ed';ctx.fill();
 ctx.strokeStyle=edge;ctx.lineWidth=bright?2.5:1.5;ctx.stroke();
 if(bright){
  ctx.fillStyle='#effffb';ctx.beginPath();ctx.moveTo(1,-7);ctx.lineTo(-5,1);
  ctx.lineTo(-1,1);ctx.lineTo(-2,7);ctx.lineTo(5,-1);ctx.lineTo(1,-1);ctx.closePath();ctx.fill();
 }
 ctx.restore();
}
function installParry(){
 if($('parryButton'))return;
 $('dashButton').insertAdjacentHTML('beforebegin','<button type="button" class="hidden" id="parryButton" aria-keyshortcuts="F" aria-label="Parry" title="Parry (F) · Time a block against one hit to empower the next strike."><svg viewBox="0 0 40 36" aria-hidden="true"><path fill="#a8e7d7" d="M20 1l16 6-2 13-5 7-9 8-9-8-5-7L4 7z"/><path fill="#16414d" d="M20 4l13 5-2 10-4 6-7 6-7-6-4-6L7 9z"/><path fill="#296879" d="M20 4v27l-7-6-4-6L7 9z"/><path fill="#fce4ae" d="M23 6l2 1-3 4q5 1 6 5l-8-1-8 1q1-5 7-5zM13 18q7-3 14 0-1 6-7 9-6-3-7-9Z"/><path stroke="#fffbde" stroke-width="1.4" d="M7 9l13-5m13 6-2 9-4 6-7 6" fill="none"/></svg><small>Parry</small></button>');
 const button=$('parryButton');
 // Fire on press, including the second thumb while moving. A synthetic
 // keyboard/assistive click has no preceding pointerdown and detail zero.
 button.addEventListener('pointerdown',e=>{
  if(e.button!==0&&e.pointerType==='mouse')return;
  e.preventDefault();e.stopPropagation();pressParry();
 });
 button.addEventListener('click',e=>{if(!e.detail)pressParry();});
 document.addEventListener('keydown',e=>{
  if(e.code!=='KeyF'||e.defaultPrevented||e.repeat||e.ctrlKey||e.altKey||e.metaKey||e.target?.closest?.('input,select,textarea,[contenteditable]'))return;
  if(pressParry())e.preventDefault();
 });
}
function refreshParry(show){
 const button=$('parryButton');
 if(!button)return;
 if(show!==undefined)button.classList.toggle('hidden',!show||!!game.autoInterlude);
 if(button.classList.contains('hidden'))return;
 const w=game.player.parry,t=game.frame;
 const left=w?Math.max(0,w.readyAt-t):0;
 const raised=w&&w.caught<0&&t<=w.until,success=w&&w.caught>=0&&t-w.caught<.55;
 const armed=w&&w.caught>=0&&w.spent<0&&t<=w.chargedUntil;
 const ready=readyParry();
 const signal=raised?'raised':success?'caught':ready&&parryWarning()?'timing':left>0?'cooling':ready?'ready':'waiting';
 const text=raised?'Block':success?'Parried':left>0?Math.max(.1,left).toFixed(1):signal==='timing'?'Now':'Parry';
 if(button.dataset.signal!==signal){
  button.dataset.signal=signal;button.setAttribute('aria-disabled',String(!ready));
  button.setAttribute('aria-label',signal==='timing'?'Parry now':raised?'Guard raised':success?'Attack parried':ready?'Parry':'Parry recovering');
 }
 const label=button.lastElementChild;
 if(label.textContent!==text)label.textContent=text;
 if((armed||raised||signal==='timing')&&!activeDelveVow()&&!game.manualPaused&&!game.menuPaused){
  const status=$('autoBattleStatus');
  if(!status.querySelector('svg')&&status.textContent!=='Counter'){
   const auto=autoBattleEngaged();
   if(!auto)status.textContent=armed?'Riposte':raised?'Guard up':navigator.maxTouchPoints?'Parry now':'Parry · F';
   if(!auto||armed||raised)$('autoBattleNext').textContent=armed?'Next hit +60%':'Block one hit';
  }
 }
}
// Two overlapping leaves open above the cheek line. Their tips close
// under the boots, leaving the face, incoming strike and ground legible.
let parryPaths;
function drawParry(p,cue=parryFrame(),field=null){
 if(cue)drawParryCue(p,cue,field);
 const w=p.parry;if(!w)return;
 const t=game.frame,still=reducedMotion();
 const age=w.caught>=0?t-w.caught:Infinity,raised=w.caught<0&&t<=w.until;
 const armed=w.caught>=0&&w.spent<0&&t<w.chargedUntil;
 if(!raised&&age>.34&&!armed)return;
 const paths=parryPaths??={
  leaf:new Path2D('M0 8 Q31 -7 36 -45 L34 -59 Q29 -47 22 -44 Q29 -45 32 -49 Q30 -32 24 -24 L25 -35 Q17 -20 17 -13 Z'),
  edge:new Path2D('M0 8 Q31 -7 36 -45 L34 -59 Q29 -47 22 -44'),
  vein:new Path2D('M2 4 Q26 -14 29 -35 M20 -15 L19 -21 M24 -22 L30 -27'),
  crest:new Path2D('M0 -8 Q6 -6 6 -2 Q6 5 0 9 Q-6 5 -6 -2 Q-6 -6 0 -8Z'),
  glint:new Path2D('M0 -8 L1.5 -2 L5 0 L1.5 1 L0 7 L-1.5 1 L-5 0 L-1.5 -2Z')
 };
 const pulse=still?0:Math.min(1,age/.34);
 ctx.save();ctx.translate(p.x,p.y);ctx.lineJoin='round';ctx.lineCap='round';
 if(raised||age<=.34){
  const v=raised?0:pulse,f=still?1:raised?.76+.24*clamp((t-w.opened)/.055,0,1):1+.25*v;
  ctx.globalAlpha=raised||still?1:1-v*v;
  ctx.translate(0,-25);ctx.scale(f,1);ctx.translate(0,25);
  const glass=ctx.createLinearGradient(0,-59,0,7);
  glass.addColorStop(0,raised?'#cbffef':'#ffffdc');glass.addColorStop(.37,raised?'#177f89b0':'#f5ae40ae');glass.addColorStop(1,'#124257a6');
  for(const side of [1,-1]){
   ctx.save();ctx.scale(side,1);
   ctx.fillStyle=glass;ctx.fill(paths.leaf);
   ctx.strokeStyle='#0c2534';ctx.lineWidth=3;ctx.stroke(paths.edge);
   ctx.strokeStyle=raised?'#a8ffed':'#fff7c2';ctx.lineWidth=1.45;ctx.stroke(paths.edge);
   ctx.lineWidth=.87;ctx.strokeStyle='#ffe39e';ctx.stroke(paths.vein);
   ctx.translate(35,-43);ctx.scale(.68,.73);
   ctx.fillStyle='#fff8c7';ctx.fill(paths.glint);ctx.restore();
  }
  if(!raised&&!still){
   // Break the guard outward in bright splinters, away from the face.
   for(const side of [-1,1])for(let i=0;i<5;i++){
    ctx.save();ctx.translate(side*(30+v*(19+i%2*12)),-46+i*11+v*(i-2)*6);
    ctx.rotate(side*(.3+i*.34));ctx.scale(i%2?.37:.6,1-v*.4);
    ctx.fillStyle=i%2?'#aaffeb':'#fff1b9';ctx.fill(paths.glint);ctx.restore();
   }
  }
 }else if(armed){
  ctx.strokeStyle='#221c2a';ctx.lineWidth=3;ctx.stroke(paths.crest);
  ctx.strokeStyle='#ffe6a0';ctx.lineWidth=1;
  for(const side of [1,-1]){
   ctx.save();ctx.scale(side,1);ctx.beginPath();ctx.moveTo(3,4);ctx.quadraticCurveTo(13,3,21,-7);ctx.lineTo(14,-4);ctx.stroke();ctx.restore();
  }
 }
 ctx.strokeStyle='#442a23';ctx.lineWidth=2.5;ctx.stroke(paths.crest);
 ctx.fillStyle=raised?'#175266':'#7b4730';ctx.fill(paths.crest);
 ctx.strokeStyle='#ffd88e';ctx.lineWidth=1;ctx.stroke(paths.crest);ctx.scale(.61,.68);
 ctx.fillStyle=raised?'#abffed':'#fff8ce';ctx.fill(paths.glint);
 ctx.restore();
}
