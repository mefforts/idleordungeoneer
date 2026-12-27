// A hand-timed response to one connecting attack. All timestamps use the
// simulation clock, including the earned follow-up. No progress under menus.
const LANTERN_PARRY=Object.freeze({window:.30,recovery:3.6,success:1.8,returnTime:2.2,bonus:.6});
function readyParry(){
 const p=game.player;
 return movementDashAllowed()&&!game.autoInterlude&&!document.hidden&&p.hp>0&&
  !(p.dashTime>0||p.dashGuard>0||p.invuln>0||p.parry?.readyAt>game.frame);
}
function pressParry(){
 if(!readyParry())return false;
 autoBattleInput();
 const t=game.frame,at=game.player,threat=parryWarning();
 const bearing=threat&&Number.isFinite(threat.vx+threat.vy)&&game.hostileShots.includes(threat)?
  Math.atan2(-threat.vy,-threat.vx):threat?Math.atan2(threat.y-at.y,threat.x-at.x):null;
 game.player.parry={bearing,opened:t,until:t+LANTERN_PARRY.window,readyAt:t+LANTERN_PARRY.recovery,
  caught:-1,chargedUntil:-1,spent:-1};
 refreshParry();return true;
}
function parryImpact(kind){
 const p=game.player,w=p.parry,t=game.frame;
 if(!w||w.caught>=0||t<w.opened||t>w.until+1e-9||!['body','shot','charge','cleave'].includes(kind))return false;
 w.caught=t;w.readyAt=t+LANTERN_PARRY.success;w.chargedUntil=t+LANTERN_PARRY.returnTime;
 floater(p.x,p.y-90,'Parried','#bdfff3');
 return true;
}
function parryReturn(){
 const w=game.player.parry,t=game.frame;
 if(!w||w.caught<0||w.spent>=0||t<w.caught||t>w.chargedUntil)return 1;
 w.spent=t;return 1+LANTERN_PARRY.bonus;
}
// This predicts an opportunity, not a hit. Decoration, persistent hazards
// and encounter objectives are never candidates. Real contact decides it.
function parryWarning(){
 const p=game.player,lead=LANTERN_PARRY.window;
 for(const shot of game.hostileShots){
  const dt=Math.min(lead,shot.life);
  const end={x:shot.x+shot.vx*dt,y:shot.y+shot.vy*dt};
  if(dt>0&&Number.isFinite(end.x+end.y)&&playerProjectileContains(shot,end,shot.rad))return shot;
 }
 const speed=enemyMovementFactor();
 for(const e of game.enemies){
  if(!(e.hp>0)||e.stagger>lead)continue;
  if(e.charge&&!e.charge.hitPlayer){
   const a=e.charge.angle,d=Math.min(e.charge.remaining,lead*460*speed);
   if(playerProjectileContains(e,{x:e.x+Math.cos(a)*d,y:e.y+Math.sin(a)*d},enemyChargeHalfWidth(e)))return e;
  }
  if(e.cast?.type==='cleave'&&e.cast.windup<=lead&&cleaveContains(p,e.cast))return e;
  if(e.contact>lead)continue;
  const distance=e.cast||e.charge?0:Math.max(0,e.speed||0)*speed*Math.max(0,lead-Math.max(0,e.stagger||0));
  if(playerCircleContains(e.x,e.y,e.rad+5+distance,p))return e;
 }
 return false;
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
 if((armed||signal==='timing')&&!activeDelveVow()&&!game.manualPaused&&!game.menuPaused&&!autoBattleEngaged()){
  const status=$('autoBattleStatus');
  if(!status.querySelector('svg')&&status.textContent!=='Counter'){
   status.textContent=armed?'Riposte':navigator.maxTouchPoints?'Parry now':'Parry · F';
   $('autoBattleNext').textContent=armed?'Next hit +60%':'Block one hit';
  }
 }
}
// Two overlapping leaves open above the cheek line. Their tips close
// under the boots, leaving the face, incoming strike and ground legible.
let parryPaths;
function drawParry(p){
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
