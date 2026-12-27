// The combat clock owns the hit. Sample the sword around that instant even
// on first contact, when there was no preceding cooldown to telegraph it.
const D3_CUT_LEAD=.16625,D3_CUT_RETURN=.38-D3_CUT_LEAD;
function d3SwordTarget(e,angle){
 const m=typeof delve3D!=='undefined'&&delve3D?.actorMap?.get(e);
 const radius=Math.max(8,e.rad||13);
 const height=clamp((m?.userData?.height||radius*3)*clamp(m?.scale.x||1,.5,2),15,140);
 return {angle,x:e.x,y:e.y,radius,height};
}
function d3SwordCue(p){
 if(data.weaponType!=='sword'||game.scene!=='combat'||game.status==='dead'||p.hp<=0||p.dashTime>0||reducedMotion())return null;
 if(p.swordStrike&&p.attackPose>=D3_CUT_LEAD){
  return {...p.swordStrike,seconds:p.attackPose-.38};
 }
 if(!(game.attackTimer<=D3_CUT_LEAD)||game.status!=='running')return null;
 const reach=attackReach(),targets=rankAttackTargets(p,reach);
 const first=targets[0];
 if(first){
  const a=Math.atan2(first.point.y-p.y,first.point.x-p.x);
  return {...d3SwordTarget(first.e,a),seconds:Math.max(0,game.attackTimer)};
 }
 // When the sword is ready before anything is in range, anticipate only
 // a closing, ordinary pursuer. This does not start an attack, spend
 // resources, or change the simulation's target. A missed approach can
 // return to the guard without a damage flash.
 let best=null,until=D3_CUT_LEAD,velocity;
 for(const e of game.enemies){
  if(!(e.hp>0)||e.elite||e.boss||e.uncommon||e.totem||e.cast||e.charge)continue;
  const gap=bodyDistance(e,p.x,p.y)-reach;
  if(!(gap>0&&gap<80))continue;
  const point=bodyPoint(e,p.x,p.y),a=Math.atan2(point.y-p.y,point.x-p.x);
  const approach=e.stagger>0?0:(e.speed||0)*enemyMovementFactor();
  velocity??=Math.hypot(p.vx,p.vy)>.08?playerMoveSpeed():0;
  const speed=approach+velocity*(p.vx*Math.cos(a)+p.vy*Math.sin(a));
  if(!(speed>0))continue;
  const seconds=Math.max(game.attackTimer,gap/speed);
  if(seconds>=until)continue;
  best={...d3SwordTarget(e,a),seconds};until=seconds;
 }
 return best;
}
// The base pose remains a walk or guard under the authored upper body.
// The clip alone can also drive a build without the custom reach pass.
function d3ApplySwordCue(root,cue,p,moving){
 if(typeof d3SwordContact==='function')return d3SwordContact(root,cue,p,moving);
 if(!cue)return false;
 d3SculpturePose(root,'crescent slash',(D3_CUT_LEAD-cue.seconds)/.38,false);
 return true;
}
