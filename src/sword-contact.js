// Ash Fall contact layer. The ordinary mixer owns the gait, dash and workshop.
// This layer reads a short-lived visual cue; it never chooses a hit or target.
const D3_ASH_FALL_CENTER=.16625,D3_ASH_FALL_RECOVERY=.21375;
const d3SwordLayers=new WeakMap();
function d3SwordLayer(root){
  const u=root.userData,clip=u.clips?.get('crescent slash')?.getClip();
  if(!u.swordCut||!clip)return null;
  const bones=new Map(),clean=s=>s.replace(/[^a-zA-Z0-9_]/g,'');
  u.rig.traverse(o=>{if(o.isBone)bones.set(clean(o.name),o);});
  const pelvis=bones.get('pelvis'),spine=bones.get('spine'),arm=bones.get('upper_armR'),weapon=bones.get('weaponR');
  if(!pelvis||!spine||!arm||!weapon)return null;
  const slots=[],frame=pelvis.parent;
  let spineQ,pelvisQ,pelvisP,handQ,weaponQ;
  for(const track of clip.tracks){
    const i=track.name.lastIndexOf('.'),bone=bones.get(clean(track.name.slice(0,i)));
    if(!bone)return null;
    const attr=track.name.slice(i+1),q=attr==='quaternion',at=bone[attr];
    let upper=false;
    for(let b=bone;b&&b!==pelvis;b=b.parent)if(b===spine){upper=true;break;}
    const row={at,q,upper,sample:track.createInterpolant(),saved:at.clone(),last:at.clone(),target:at.clone()};
    if(q&&/^hand[LR]$/.test(clean(bone.name)))row.anchor=at.clone().fromArray(row.sample.evaluate(0));
    if(q&&clean(bone.name)==='handR')handQ=row;
    if(q&&bone===weapon)weaponQ=row;
    slots.push(row);
    if(bone===spine&&q)spineQ=row;
    if(bone===pelvis){if(q)pelvisQ=row;else pelvisP=row;}
  }
  if(!spineQ||!pelvisQ||!pelvisP)return null;
  // Measure the four contact landmarks once, in the common armature frame.
  // The shoulder correction will rotate the *whole* chain, preserving grip.
  for(const r of slots)r.at.fromArray(r.sample.evaluate(D3_ASH_FALL_CENTER));
  const marker=(b,y=0)=>frame.worldToLocal(b.localToWorld(new THREE.Vector3(0,y,0)));
  const shoulder=marker(arm),grip=marker(weapon),tip=marker(weapon,.958);
  const pivot=marker(spine),forearm=bones.get('forearmR'),elbow=marker(forearm);
  const reference=new THREE.Quaternion();
  for(let b=arm.parent;b&&b!==frame;b=b.parent)reference.premultiply(b.quaternion);
  const elbowParent=reference.clone().multiply(arm.quaternion);
  for(const r of slots)r.at.copy(r.saved);
  const legs=['L','R'].map(side=>['thigh','shin','foot'].map(key=>bones.get(key+side)));
  // Save the affected walking joints too. A mixer may leave an identical
  // sample untouched on the following frame.
  for(const chain of legs)for(const joint of chain){
    const slot=slots.find(r=>r.at===joint.quaternion);
    if(slot)slot.stride=true;
  }
  pelvisP.stride=true;
  const state={legs,slots,frame,arm,spine,handQ,weaponQ,spineQ,pelvisQ,pelvisP,shoulder,grip,tip,reference,pivot,forearm,elbow,elbowParent,live:false};
  d3SwordLayers.set(root,state);
  return state;
}
// Reach from the hips without changing either sole's current position.
// Retain the original knee plane and counter-rotate each boot.
function d3SwordPlant(s,offset){
  const inv=s.pelvisQ.at.clone().invert(),dir=offset.clone().normalize().applyQuaternion(inv);
  const legs=s.legs.map(([hip,knee,boot])=>{
    const thigh=hip.quaternion.clone(),shin=thigh.clone().multiply(knee.quaternion);
    const u=knee.position.clone().applyQuaternion(thigh),v=boot.position.clone().applyQuaternion(shin);
    const end=u.clone().add(v),max=u.length()+v.length()-.004,d=end.dot(dir);
    const room=Math.max(0,d+Math.sqrt(Math.max(0,d*d+max*max-end.lengthSq())));
    return {hip,knee,boot,thigh,shin,u,v,end,room};
  });
  const amount=Math.min(offset.length(),legs[0].room,legs[1].room);
  if(amount<.0001)return offset.set(0,0,0);
  offset.setLength(amount);
  s.pelvisP.at.add(offset);
  for(const {hip,knee,boot,thigh,shin,u,v,end} of legs){
    const goal=end.addScaledVector(dir,-amount),d=goal.length(),axis=goal.clone().normalize();
    const x=(d*d+u.lengthSq()-v.lengthSq())/(2*d),y=Math.sqrt(Math.max(0,u.lengthSq()-x*x));
    const upper=u.clone().addScaledVector(axis,-u.dot(axis)).setLength(y).addScaledVector(axis,x);
    const lower=goal.sub(upper);
    const a=new THREE.Quaternion().setFromUnitVectors(u.normalize(),upper.normalize());
    const b=new THREE.Quaternion().setFromUnitVectors(v.normalize(),lower.normalize());
    hip.quaternion.premultiply(a);
    knee.quaternion.premultiply(thigh.clone().invert().multiply(a.clone().invert()).multiply(b).multiply(thigh));
    boot.quaternion.premultiply(shin.clone().invert().multiply(b.invert()).multiply(shin));
  }
  return offset;
}
function d3SwordReach(s,cue,player,moving,weight){
  if(weight<=0||!Number.isFinite(cue.x)||!Number.isFinite(cue.y))return;
  const {frame,arm,shoulder,reference,pivot,forearm,elbow,elbowParent}=s;
  const radius=Math.max(3,cue.radius||13),h=cue.height||radius*3;
  const goal=new THREE.Vector3(cue.x,Math.max(8,Math.min(62,h*.52)),(cue.y+.65*radius)*DELVE_3D_Z);
  const shift=moving?s.spine.position.clone().applyQuaternion(s.pelvisQ.at).add(s.pelvisP.at).sub(pivot):new THREE.Vector3();
  const local=frame.worldToLocal(goal).sub(shift);
  const step=Math.min(.16,(local.distanceTo(shoulder)-s.tip.distanceTo(shoulder)-.09)*(.68+.16*moving));
  if(step>.0001){
    const forward=new THREE.Vector3(cue.x-player.x,0,(cue.y-player.y)*DELVE_3D_Z);
    // Lower the hips into a long stride so the trailing leg can extend.
    // The existing two-link solve preserves both animated foot positions.
    forward.y=-forward.length()*.58*moving;
    const dir=frame.worldToLocal(frame.getWorldPosition(new THREE.Vector3()).add(forward)).normalize();
    const extra=d3SwordPlant(s,dir.multiplyScalar(step*weight));
    shift.add(extra);local.sub(extra);
  }
  const rotation=(from,to,cap)=>{
    const q=new THREE.Quaternion().setFromUnitVectors(from.normalize(),to.normalize());
    const a=2*Math.acos(Math.min(1,Math.abs(q.w)));
    return a>cap?new THREE.Quaternion().slerp(q,cap/a):q;
  };
  const adjust=(bone,q,parent)=>{
    const turn=new THREE.Quaternion().slerp(q,weight);
    bone.premultiply(parent.clone().invert().multiply(turn).multiply(parent));
  };
  const excess=local.distanceTo(shoulder)-s.tip.distanceTo(shoulder);
  const lean=rotation(shoulder.clone().sub(pivot),local.clone().sub(pivot),Math.min(.26+.1*moving,Math.abs(excess)*(excess>0?1.4:.79)));
  if(excess<0)lean.invert();
  const want=local.sub(pivot).applyQuaternion(lean.clone().invert()).add(pivot).sub(shoulder);
  if(want.lengthSq()<.0001)return;
  const near=Math.max(0,want.length()-s.tip.distanceTo(shoulder));
  const open=rotation(s.tip.clone().sub(elbow),elbow.clone().sub(shoulder),Math.min(.58,near*4.5));
  const grip=s.grip.clone().sub(elbow).applyQuaternion(open).add(elbow);
  const tip=s.tip.clone().sub(elbow).applyQuaternion(open).add(elbow);
  // The edge lies on a family of spheres about the shoulder. Solve for
  // the part of the sword that actually reaches the target's body.
  const edge=tip.clone().sub(grip),from=grip.clone().sub(shoulder);
  const a=edge.lengthSq(),b=from.dot(edge),c=from.lengthSq()-want.lengthSq();
  const along=Math.max(.13,Math.min(1,(Math.sqrt(Math.max(0,b*b-a*c))-b)/a));
  const q=new THREE.Quaternion().setFromUnitVectors(from.addScaledVector(edge,along).normalize(),want.normalize());
  const identity=new THREE.Quaternion(),angle=q.angleTo(identity);
  const cap=angle>.83 ? .83/angle : 1;
  // Do not rotate the steel through the floor for a very close target.
  const point=tip.clone().sub(shoulder),qTest=new THREE.Quaternion();
  const height=f=>frame.localToWorld(point.clone().applyQuaternion(qTest.slerpQuaternions(identity,q,f)).add(shoulder).sub(pivot).applyQuaternion(lean).add(pivot).add(shift)).y;
  let limit=cap;
  if(height(cap)<3.5){
    let lo=0,hi=cap;
    for(let j=0;j<7;j++){const mid=(lo+hi)*.5;if(height(mid)<3.5)hi=mid;else lo=mid;}
    limit=lo;
  }
  qTest.slerpQuaternions(identity,q,weight*limit);
  const turn=reference.clone().invert().multiply(qTest).multiply(reference);
  arm.quaternion.premultiply(turn);
  adjust(s.spineQ.at,lean,s.pelvisQ.at);
  adjust(forearm.quaternion,open,elbowParent);
}
// Release the previous correction before the mixer samples the next gait.
// It can skip writes for identical keys, including the hips. Keep the time
// and walking blend until the next cut sample decides whether to continue.
function d3SwordRestore(root){
  const s=d3SwordLayers.get(root);
  if(!s?.live||s.released)return;
  for(const r of s.slots)if(r.applied&&r.at.equals(r.last))r.at.copy(r.saved);
  s.released=true;
}
function d3SwordContact(root,cue,player,moving=false){
  let s=d3SwordLayers.get(root);
  const active=s?.live;
  if(active){d3SwordRestore(root);s.live=false;}
  if(!cue||!player||!Number.isFinite(cue.seconds)||cue.seconds>D3_ASH_FALL_CENTER||cue.seconds< -D3_ASH_FALL_RECOVERY||root?.userData?.labor)return false;
  if(!s)s=d3SwordLayer(root);
  if(!s)return false;
  const t=D3_ASH_FALL_CENTER-cue.seconds;
  // A player can start running halfway through a thrust. Trade the planted
  // pose for the gait over two or three frames without a pelvis snap.
  const dt=active?t-s.time:Infinity,walk=moving?1:0;
  s.walk=dt>=0&&dt<.07?s.walk+Math.max(-dt/.07,Math.min(dt/.07,walk-s.walk)):walk;
  s.time=t;
  const smooth=x=>{x=Math.min(1,Math.max(0,x));return x*x*(3-2*x);};
  const blend=smooth(Math.min(t/.064,(.38-t)/.070));
  for(const r of s.slots){
    r.applied=s.walk<1||r.upper||r.stride;
    if(r.applied)r.saved.copy(r.at);
    if(r.applied||r===s.pelvisQ)r.target.fromArray(r.sample.evaluate(t));
  }
  if(s.walk>0){
    // Retain the planted walking legs without adding their hip yaw to the cut.
    const gait=s.pelvisQ.at.clone().slerp(s.pelvisQ.target,1-s.walk);
    s.spineQ.target.premultiply(s.pelvisQ.target).premultiply(gait.invert());
  }
  for(const r of s.slots)if(r.applied){
    const w=blend*(r.upper?1:1-s.walk);
    if(r.anchor){
      // Bind-pose wrists are almost 180 degrees from the fitted grasp.
      // Stay on a single quaternion hemisphere over the entire entry/exit.
      const sign=r.saved.dot(r.anchor)<0?-1:1;
      const a=Math.acos(Math.max(-1,Math.min(1,r.saved.dot(r.target)*sign)));
      if(a<.01||a>3.13)r.at.slerp(r.target,blend);
      else{
        const p=Math.sin((1-blend)*a)/Math.sin(a),q=sign*Math.sin(blend*a)/Math.sin(a);
        const x=r.saved,y=r.target;
        r.at.set(p*x.x+q*y.x,p*x.y+q*y.y,p*x.z+q*y.z,p*x.w+q*y.w).normalize();
      }
    }else if(r.q)r.at.slerp(r.target,w);
    else r.at.lerp(r.target,w);
  }
  if(blend>0&&blend<1&&s.handQ&&s.weaponQ){
    const h=s.handQ,w=s.weaponQ;
    const here=h.saved.clone().multiply(w.saved),there=h.target.clone().multiply(w.target);
    w.at.copy(here.slerp(there,blend)).premultiply(h.at.clone().invert());
  }
  d3SwordReach(s,cue,player,s.walk,smooth(1-Math.abs(cue.seconds)/.11));
  for(const r of s.slots)if(r.applied)r.last.copy(r.at);
  s.live=true;s.released=false;
  return true;
}
