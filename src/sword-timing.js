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
 const step=Math.min(.09,game.attackStepEstimate||0);
 const reach=attackReach(),targets=rankAttackTargets(p,reach);
 const first=targets[0];
 if(first){
  const a=Math.atan2(first.point.y-p.y,first.point.x-p.x);
  // A new arrival is already in reach but the weapon has not fired.
  // Reserve the last fraction of the cut for the next attack tick.
  return {...d3SwordTarget(first.e,a),seconds:game.attackTimer>0?game.attackTimer:step*.75};
 }
 // When the sword is ready before anything is in range, anticipate only
 // a closing, ordinary pursuer. This does not start an attack, spend
 // resources, or change the simulation's target. A missed approach can
 // return to the guard without a damage flash.
 let best=null,until=D3_CUT_LEAD,velocity;
 for(const e of game.enemies){
  if(!(e.hp>0)||e.elite||e.boss||e.uncommon||e.totem||e.cast||e.charge)continue;
  const gap=meleeDistance(e,p.x,p.y)-reach;
  if(!(gap>0&&gap<80))continue;
  // Solve the first crossing in floor coordinates. A glancing pass can miss.
  const reachRadius=reach+e.rad,dx=e.x-p.x,dy=(meleeCenterY(e)-p.y)*MELEE_DEPTH;
  const approach=e.stagger>0?0:(e.speed||0)*enemyMovementFactor()/(Math.hypot(dx,e.y-p.y)||1);
  velocity??=Math.hypot(p.vx,p.vy)>.08?playerMoveSpeed():0;
  const vx=approach*dx+velocity*p.vx,vy=(approach*(e.y-p.y)+velocity*p.vy)*MELEE_DEPTH;
  // Enemy movement follows the attack clock. At the next strike test
  // only the hero has advanced, so delay the pursuer by one step.
  const rx=dx+approach*dx*step,ry=dy+approach*(e.y-p.y)*MELEE_DEPTH*step;
  const v2=vx*vx+vy*vy,inward=rx*vx+ry*vy;
  const disc=inward*inward-v2*(rx*rx+ry*ry-reachRadius*reachRadius);
  if(!(inward>0&&disc>=0))continue;
  const seconds=Math.max(game.attackTimer,step,(inward-Math.sqrt(disc))/v2);
  if(seconds>=until)continue;
  best={...d3SwordTarget(e,Math.atan2(e.y-p.y,dx)),seconds};until=seconds;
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
