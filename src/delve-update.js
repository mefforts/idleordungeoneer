/* Delve preparation, readable blessing stacks and regional incoming damage. */
const ZONE_TWO_DAMAGE=1.25;
const SHIELD_DAMAGE_SCALE=.72;
function incomingDamageScale(){return zoneNumber()>=2?ZONE_THREE_DAMAGE:zoneNumber()===1?ZONE_TWO_DAMAGE:1;}
function reportHealthLoss(amount,color){
 const p=game.player;
 floater(p.x,p.y-31,'-'+Math.ceil(amount),color);
 const report=game.floaters.at(-1);
 if(data.combatView3D!==false&&report)report.impact={incoming:true,head:41};
}
function hurt(amount,options={}){
 const p=game.player,dashProtected=p.dashTime>0||p.dashGuard>0||p.dashCooldown>2.85&&p.invuln>0,ownHitWindow=options.eliteHit&&p.invuln<=(p.hitInvuln||0)+1e-8;
 if(game.status!=='running'||dashProtected||p.invuln>0&&!options.dot&&!ownHitWindow)return false;
 if(options.eliteHit&&(options.eliteHit.playerHurtUntil??-Infinity)>game.frame)return false;
 if(options.eliteHit)options.eliteHit.playerHurtUntil=game.frame+ENCOUNTER_DAMAGE.hitWindow;
 // Counter only a hit which would otherwise connect. Mark it as handled
 // for single-impact effects without triggering damage, invulnerability,
 // a dash refund or any extra source of damage or experience.
 if(amount>0&&options.parryKind&&!options.dot&&parryImpact(options.parryKind))return true;
 const defense=Math.max(0,1-styleStats().guardPercent/100)*Math.max(0,1-trinketBonus('guard'))*Math.max(0,1-vigorDamageReduction())*Math.max(0,1-.02*waveRank('ward'))*(data.weaponType==='shield'?SHIELD_DAMAGE_SCALE:1)*eliteBoonValue('protection'),damage=amount*incomingDamageScale()*Math.max(1-BALANCE_CONFIG.combat.maximumDamageReduction,defense);
 noteDelveVowDamage(damage);autoBattleNoteDamage(damage,options.autoKind);p.hp-=damage;if(!options.dot){p.hitPose=.26;p.invuln=Math.max(p.invuln,ENCOUNTER_DAMAGE.hitWindow);p.hitInvuln=ENCOUNTER_DAMAGE.hitWindow;game.shake=6;reportHealthLoss(damage,'#ffb5a5');burst(p.x,p.y,5,'#fa8b87');}else{p.dotDamage=(p.dotDamage||0)+damage;if(game.frame>=(p.dotDisplayAt||0)){reportHealthLoss(p.dotDamage,'#ffc184');p.dotDamage=0;p.dotDisplayAt=game.frame+.6;burst(p.x,p.y,2,'#e79762');}}if(p.hp<=0){p.hp=0;die();}return true;
}
function dash(source){
 const p=game.player;if(game.status!=='running'||p.dashCooldown>0)return;let x=p.vx,y=p.vy;if(!x&&!y){x=1;y=0;}
 noteDelveVowDash();p.dashSerial=(p.dashSerial||0)+1;
 p.manualDashSerial=source==='auto'?null:p.dashSerial;
 p.dashTime=.22;p.dashCooldown=3.2;p.dashGuard=DASH_COUNTERS.guard;p.invuln=Math.max(p.invuln,DASH_COUNTERS.guard);p.dashDX=x;p.dashDY=y;burst(p.x,p.y,12,'#a6dfbf');
}
function skillAfterDefeat(){
 if(game.status!=='dead')return false;hideOverlay(true);game.manualPaused=game.menuPaused=true;
 const key=SKILLS[data.lastSkill]&&canUseSkill(data.lastSkill)?data.lastSkill:'mine';setScene(key,false);openWorkshop(disciplineFor(key),SKILLS[key].cost?'refine':'gather');return true;
}
function blessingStackEffect(id,count){
 const b=ELITE_BOONS[id];if(!b||!count)return '';const percent=value=>Number(((value-1)*100).toFixed(1)),effects=[];
 for(const [key,label]of [['damage','hit damage'],['attackSpeed','attack speed'],['movement','movement'],['eliteDamage','elite/guardian damage'],['range','reach']])if(b[key])effects.push('+'+percent(b[key]**count)+'% '+label);
 if(b.enemyMovement)effects.push(Number((b.enemyMovement**count*100).toFixed(1))+'% enemy movement');
 if(b.goldPerKill)effects.push('+'+b.goldPerKill*count+' gold per kill');
 if(b.resourceLuck)effects.push('+'+b.resourceLuck*count*50+'% material chance · caps apply');
 if(b.chainChance)effects.push(Number((Math.min(.85,b.chainChance*count)*100).toFixed(1))+'% chain chance');
 if(b.disableTotems)effects.push('Totems disabled while any stack remains');return effects.join(' · ');
}
