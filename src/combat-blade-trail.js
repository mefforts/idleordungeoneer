/* Build an anime-styled thin swept surface from the actual skinned weapon
   vertex positions. No effect geometry influences hits, reach, aim or damage.
   A single persistent, depth-tested mesh has a bounded mobile vertex budget. */
const D3_BLADE_TRAIL_CAP=11,D3_BLADE_TRAIL_LIFE=.135;
const D3_BLADE_TRAIL_STYLE={
 sword:{slot:'longsword',base:.34,color:0xffbe6d,edge:0xfff2c8},
 shield:{slot:'longsword',base:.38,color:0xf7ac71,edge:0xffefd0},
 greatsword:{slot:'greatsword',base:.29,color:0xffba73,edge:0xfff5da},
 polearm:{slot:'glaive',base:.68,color:0x8cdacb,edge:0xe4fff3}
};
function d3BladeTrailMesh(d){
 if(d.bladeTrail)return d.bladeTrail;
 const n=(D3_BLADE_TRAIL_CAP-1)*6,g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3).setUsage(THREE.DynamicDrawUsage));
 g.setAttribute('trailUV',new THREE.BufferAttribute(new Float32Array(n*3),3).setUsage(THREE.DynamicDrawUsage));
 g.setDrawRange(0,0);
 const m=new THREE.ShaderMaterial({
  uniforms:{bodyColor:{value:new THREE.Color()},edgeColor:{value:new THREE.Color()}},
  vertexShader:`
 attribute vec3 trailUV;varying vec3 vTrail;
 void main(){vTrail=trailUV;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
`,
  fragmentShader:`
 uniform vec3 bodyColor,edgeColor;varying vec3 vTrail;
 void main(){
  float u=clamp(vTrail.x,0.,1.),age=clamp(vTrail.y,0.,1.);
  // A dry inner brush and an unbroken cutting edge. Width comes from
  // actual screen derivatives so the thin accent survives phone scaling.
  float rear=clamp(vTrail.z,0.,1.);
  float fade=(1.-smoothstep(.10,1.,age))*(1.-smoothstep(.74,1.,rear));
  float aa=clamp(fwidth(u)*.6,.012,.12);
  float spine=.88+.06*rear;
  float edge=1.-smoothstep(.044,.064+aa,abs(u-spine));
  float body=smoothstep(.05+.40*rear,.56+.20*rear,u)*(1.-smoothstep(.77,.97,u));
  float nick=abs(u-(.64+.21*rear));
  float second=(1.-smoothstep(.006,.029+aa,nick))*(1.-smoothstep(.34,.84,rear));
  float curl=abs(u-(.12+.55*rear*rear));
  float hair=(1.-smoothstep(.003,.022+aa,curl))*smoothstep(.02,.20,rear)*(1.-smoothstep(.52,.82,rear));
  float alpha=clamp(.57*body+.87*edge+.41*second+.38*hair,0.,.94)*fade;
  if(alpha<.007)discard;
  vec3 base=bodyColor*vec3(1.,.77,.63);
  vec3 fire=mix(base,edgeColor,clamp(edge+.75*second+.52*hair,0.,1.));
  gl_FragColor=vec4(fire,alpha);
  #include <colorspace_fragment>
 }
`,
 transparent:true,depthTest:true,depthWrite:false,side:THREE.DoubleSide,toneMapped:false
 });
 const mesh=new THREE.Mesh(g,m);mesh.name='native-blade-motion-ribbon';mesh.frustumCulled=false;mesh.renderOrder=4;mesh.visible=false;d.scene.add(mesh);
 d.bladeTrail={mesh,root:null,style:'',bone:null,tip:null,samples:[],lastAttack:0,lastTime:-1};return d.bladeTrail;
}
function d3ClearBladeTrail(d){
 const q=d.bladeTrail;if(!q)return;q.samples.length=0;q.mesh.visible=false;q.mesh.geometry.setDrawRange(0,0);q.lastAttack=0;q.lastTime=-1;
}
function d3ActualBladeTip(root,style){
 const u=root.userData,weapon=D3_BLADE_TRAIL_STYLE[style];
 if(!weapon||!u?.rig||u.sculpture!=='hero')return null;
 let bone=u.rig.getObjectByName('weapon.R');if(!bone)u.rig.traverse(o=>{if(o.isBone&&o.name.replace(/[^a-z]/gi,'').toLowerCase()==='weaponr')bone=o;});
 if(!bone?.isBone)return null;
 root.updateMatrixWorld(true);
 const grip=bone.getWorldPosition(new THREE.Vector3()),axis=bone.localToWorld(new THREE.Vector3(0,1,0)).sub(grip).normalize(),v=new THREE.Vector3(),seen=new Set();let best=null;
 // Sample the already authored visible slot, not a guessed shaft length.
 // The maximum positive projection is a real native blade vertex.
 for(const slot of u.slots||[]){
  if(!slot.visible||slot.userData.asset_set!=='weapons'||slot.userData.equip_slot!==weapon.slot)continue;
  slot.traverseVisible(m=>{
   if(!m.isSkinnedMesh||seen.has(m)||!m.geometry?.attributes.position)return;seen.add(m);
   const count=m.geometry.attributes.position.count,step=Math.max(1,Math.floor(count/600));
   for(let i=0;i<count;i+=step){
    m.getVertexPosition(i,v);m.localToWorld(v);
    const along=v.clone().sub(grip).dot(axis);
    if(!best||along>best.along)best={mesh:m,index:i,along};
   }
  });
 }
 if(!best||best.along<9||best.along>180)return null;
 return {bone,mesh:best.mesh,index:best.index,length:best.along};
}
function d3BladeSample(root,tip,style,time){
 root.updateMatrixWorld(true);
 const point=tip.mesh.getVertexPosition(tip.index,new THREE.Vector3());tip.mesh.localToWorld(point);
 const grip=tip.bone.getWorldPosition(new THREE.Vector3()),base=grip.clone().lerp(point,D3_BLADE_TRAIL_STYLE[style].base);
 return {base,point,grip,time};
}
// The hand continues through each sampled pose. Interpolate its path and
// the tip together, then restore blade length about the moving grip.
// This is visual history only. Collision always reads the measured poses.
function d3BladeArc(samples,i,t,baseFraction){
 const a=samples[i],b=samples[i+1],prev=samples[i-1],next=samples[i+2];
 const dt=b.time-a.time,t2=t*t,t3=t2*t;
 function at(key){
  const v=a[key].clone().lerp(b[key],t2*(3-2*t));
  const left=prev||a,right=next||b;
  const u=(t3-2*t2+t)*dt/(b.time-left.time);
  const w=(t3-t2)*dt/(right.time-a.time);
  return v.addScaledVector(b[key],u).addScaledVector(left[key],-u)
    .addScaledVector(right[key],w).addScaledVector(a[key],-w);
 }
 const grip=at('grip'),point=at('point').sub(grip);
 const radius=a.point.distanceTo(a.grip)*(1-t)+b.point.distanceTo(b.grip)*t;
 if(point.lengthSq()<radius*radius*.05)return null;
 point.setLength(radius).add(grip);
 return {grip,point,base:grip.clone().lerp(point,baseFraction),time:a.time+t*dt};
}
// Give sparse, fast arcs the unused vertices in the current render tier.
// Keep all measured poses at high frame rates and the same one draw call.
function d3BladeCurve(samples,cap,baseFraction){
 if(samples.length<2||samples.length>=cap)return samples;
 const lengths=[],parts=[];
 for(let i=0;i<samples.length-1;i++){
  lengths.push(samples[i].point.distanceTo(samples[i+1].point));parts.push(1);
 }
 for(let spare=cap-samples.length;spare>0;spare--){
  let best=-1,longest=8;
  for(let i=0;i<parts.length;i++){
   const size=lengths[i]/parts[i];
   if(size>longest){best=i;longest=size;}
  }
  if(best<0)break;
  parts[best]++;
 }
 const curve=[samples[0]];
 for(let i=0;i<parts.length;i++){
  for(let j=1;j<parts[i];j++){
   const v=d3BladeArc(samples,i,j/parts[i],baseFraction);
   if(v)curve.push(v);
  }
  curve.push(samples[i+1]);
 }
 return curve;
}
function d3UpdateBladeTrail(d,paused){
 const root=d.player,p=game.player,style=data.weaponType,config=D3_BLADE_TRAIL_STYLE[style],t=game.frame;
 // A decreasing time-to-rest keeps the ribbon continuous through the hit.
 const cut=style==='sword'&&root?.userData?.swordCut&&typeof D3_CUT_RETURN==='number';
 const cue=cut&&root.userData.swordCue;
 const attack=cue?Math.max(0,D3_CUT_RETURN+cue.seconds):cut&&p.swordStrike?0:p.attackPose||0;
 if(!config||!root?.userData?.rig||paused||reducedMotion()||p.hp<=0||p.dashTime>0||!Number.isFinite(t)){
  d3ClearBladeTrail(d);return;
 }
 if(!attack&&!d.bladeTrail)return;
 const q=d3BladeTrailMesh(d);
 if(q.root!==root||q.style!==style){
  d3ClearBladeTrail(d);q.root=root;q.style=style;q.tip=d3ActualBladeTip(root,style);q.mesh.material.uniforms.bodyColor.value.set(config.color);q.mesh.material.uniforms.edgeColor.value.set(config.edge);
 }
 if(!q.tip){d3ClearBladeTrail(d);return;}
 if(t<q.lastTime||t-q.lastTime>.25||attack>q.lastAttack+.035)q.samples.length=0;
 if(attack>0&&t!==q.lastTime){
  const a=d3BladeSample(root,q.tip,style,t),prev=q.samples.at(-1);
  if(prev&&a.point.distanceTo(prev.point)>105)q.samples.length=0;
  if(!prev||a.point.distanceTo(prev.point)>.40||a.base.distanceTo(prev.base)>.40)q.samples.push(a);
 }
 q.lastAttack=attack;q.lastTime=t;
 const cap=d.gpuQuality===0?6:d.gpuQuality===1?8:D3_BLADE_TRAIL_CAP;
 q.samples=q.samples.filter(s=>t-s.time<D3_BLADE_TRAIL_LIFE).slice(-cap);
 const g=q.mesh.geometry,pos=g.attributes.position,uv=g.attributes.trailUV;let n=0;
 const curve=d3BladeCurve(q.samples,cap,config.base);
 const latest=curve.at(-1)?.time??t;
 const span=Math.max(.001,latest-(curve[0]?.time??t));
 const put=(s,outer)=>{
  const age=Math.max(0,Math.min(1,(t-s.time)/D3_BLADE_TRAIL_LIFE));
  // The older strip narrows around the actual blade tip; no ground stamp.
  const rear=Math.min(1,(latest-s.time)/span);
  const v=outer?s.point:s.base.clone().lerp(s.point,.25*age+.65*rear*rear);
  pos.setXYZ(n,v.x,v.y,v.z);uv.setXYZ(n,outer?1:0,age,rear);n++;
 };
 for(let i=1;i<curve.length;i++){
  const a=curve[i-1],b=curve[i];
  if(a.point.distanceToSquared(b.point)<.04)continue;
  put(a,false);put(a,true);put(b,true);put(a,false);put(b,true);put(b,false);
 }
 g.setDrawRange(0,n);pos.needsUpdate=true;uv.needsUpdate=true;q.mesh.visible=n>0;
}

/* Native impact couture: confirmed weapon hits generate a short, world-space
   contact flash and physical tapered sparks. The queue is visual only,
   uses deterministic decoration rather than combat RNG, and never feeds
   damage, collisions, targets, progression or the auto-battle planner. */
const D3_IMPACT_CAP=12,D3_IMPACT_SPARKS=10,D3_IMPACT_LIFE=.245;
const D3_IMPACT_PALETTE={melee:[0xf6ad63,0xfff1c5],ranged:[0xebc275,0xfff7d8],magic:[0x75bded,0xe7faff]};
const d3ImpactQueue=[];let d3ImpactLastFrame=-Infinity,d3ImpactRayFrame=-Infinity,d3ImpactRayCount=0;
function d3ImpactNoise(n){const q=Math.sin(n*12.9898+78.233)*43758.5453;return q-Math.floor(q);}
function d3ClearNativeImpacts(d){
 d3ImpactQueue.length=0;d3ImpactLastFrame=-Infinity;d3ImpactRayFrame=-Infinity;d3ImpactRayCount=0;
 if(d?.nativeImpact){d.nativeImpact.mesh.visible=false;d.nativeImpact.mesh.geometry.setDrawRange(0,0);}
}
function d3RecordNativeImpact(enemy,fromX,fromY,style,critical){
 const d=delve3D,t=game.frame;
 if(!d?.renderer||data.combatView3D===false||!Number.isFinite(t)||reducedMotion()||!Number.isFinite(fromX)||!Number.isFinite(fromY))return;
 if(t<d3ImpactLastFrame)d3ClearNativeImpacts(d);
 d3ImpactLastFrame=t;const model=d.actorMap.get(enemy),radius=Math.max(8,enemy.rad||13),
  foot=new THREE.Vector3(enemy.x,0,(enemy.y+radius*.65)*DELVE_3D_Z),
  direction=new THREE.Vector3(enemy.x-fromX,0,(enemy.y-fromY)*DELVE_3D_Z);
 if(direction.lengthSq()<.001)direction.set(0,0,-1);direction.normalize();
 const height=Math.max(15,Math.min(140,(model?.userData?.height||radius*3)*Math.max(.5,Math.min(2,model?.scale.x||1))));
 const point=foot.clone().add(new THREE.Vector3(0,height*.48,0)).addScaledVector(direction,-radius*.55);
 let surface=false,bladeTarget=null;
 const strike=game.player?.swordStrike;
 // Test the true visible native skinned surfaces at the incoming bearing.
 // At most two contact queries per simulation frame; crowds and low quality
 // retain the same physical foot/height estimate, never an unbounded raycast.
 if(t!==d3ImpactRayFrame){d3ImpactRayFrame=t;d3ImpactRayCount=0;}
 if(model?.userData?.sculpture&&d.gpuQuality!==0&&d3ImpactRayCount<2&&model.position.distanceTo(foot)<radius*3){
  d3ImpactRayCount++;
  // Pose the attacker before measuring the blade. Other weapons and
  // secondary cleave targets keep the incoming contact ray below.
  if(style==='melee'&&data.weaponType==='sword'&&d.player?.userData?.swordCut&&
   game.player.attackPose===.38&&strike?.x===enemy.x&&strike?.y===enemy.y)bladeTarget=enemy;
  else{
   const meshes=[];model.traverseVisible(o=>{if(o.isSkinnedMesh&&o.geometry?.attributes.position)meshes.push(o);});
   if(meshes.length){
    model.updateMatrixWorld(true);const ray=new THREE.Raycaster();
    ray.near=0;ray.far=radius*6+40;
    for(const y of [.48,.33,.62]){
     const origin=foot.clone().add(new THREE.Vector3(0,height*y,0)).addScaledVector(direction,-radius*3-16);
     ray.set(origin,direction);
     const hit=ray.intersectObjects(meshes,false).find(h=>h.point.distanceTo(foot)<height+radius*2.5);
     if(hit){point.copy(hit.point).addScaledVector(direction,-.75);surface=true;break;}
    }
   }
  }
 }
 const seed=Math.round(t*1139)+Math.round(enemy.x*19)+Math.round(enemy.y*31)+d3ImpactQueue.length*53;
 d3ImpactQueue.push({point,direction,time:t,seed,style:D3_IMPACT_PALETTE[style]?style:'melee',critical:!!critical,surface,foot,bladeTarget,life:critical?.320:D3_IMPACT_LIFE});
 if(d3ImpactQueue.length>D3_IMPACT_CAP)d3ImpactQueue.splice(0,d3ImpactQueue.length-D3_IMPACT_CAP);
}
function d3NativeImpactMesh(d){
 if(d.nativeImpact)return d.nativeImpact;
 const max=D3_IMPACT_CAP*(D3_IMPACT_SPARKS+4)*6,g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(max*3),3).setUsage(THREE.DynamicDrawUsage));
 g.setAttribute('impactTint',new THREE.BufferAttribute(new Float32Array(max*3),3).setUsage(THREE.DynamicDrawUsage));
 g.setAttribute('impactAlpha',new THREE.BufferAttribute(new Float32Array(max),1).setUsage(THREE.DynamicDrawUsage));g.setDrawRange(0,0);
 const mat=new THREE.ShaderMaterial({
 vertexShader:`
 attribute vec3 impactTint;attribute float impactAlpha;varying vec3 vTint;varying float vAlpha;
 void main(){vTint=impactTint;vAlpha=impactAlpha;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
 `,
 fragmentShader:`
 varying vec3 vTint;varying float vAlpha;
 void main(){if(vAlpha<.007)discard;gl_FragColor=vec4(vTint,clamp(vAlpha,0.,1.));#include <colorspace_fragment> }
 `.replace(';#include',';\n #include').replace('<colorspace_fragment> }','<colorspace_fragment>\n }'),
 transparent:true,depthTest:true,depthWrite:false,side:THREE.DoubleSide,toneMapped:false,blending:THREE.NormalBlending
 });
 const mesh=new THREE.Mesh(g,mat);mesh.name='native-confirmed-contact-sparks';mesh.frustumCulled=false;mesh.visible=false;mesh.renderOrder=5;d.scene.add(mesh);
 d.nativeImpact={mesh};return d.nativeImpact;
}
// Use one of the two reserved contact queries to intersect the actual
// current blade segment and the target skin. A miss retains the normal
// height estimate. Skip the query if the target died or the frame advanced.
function d3SwordImpact(d,e,t){
 const actor=d.actorMap.get(e.bladeTarget);e.bladeTarget=null;
 const sample=d.bladeTrail?.samples.at(-1);
 if(!actor||t!==e.time||!d.player?.userData?.swordCue||sample?.time!==t)return;
 const meshes=[];actor.traverseVisible(o=>{if(o.isSkinnedMesh&&o.geometry?.attributes.position)meshes.push(o);});
 if(!meshes.length)return;
 actor.updateMatrixWorld(true);
 const grip=d.bladeTrail.tip.bone.getWorldPosition(new THREE.Vector3());
 const edge=sample.point.clone().sub(grip),length=edge.length();
 if(length<1)return;
 const ray=new THREE.Raycaster(grip,edge.normalize(),length*.14,length);
 const contact=ray.intersectObjects(meshes,false)[0];
 if(contact){
  e.point.copy(contact.point).addScaledVector(edge,-.65);
  e.surface=true;e.steel=true;
 }
}
function d3UpdateNativeImpacts(d,paused){
 const t=game.frame;
 if(paused||reducedMotion()||!Number.isFinite(t)||t<d3ImpactLastFrame){d3ClearNativeImpacts(d);return;}
 d3ImpactLastFrame=t;
 for(let i=d3ImpactQueue.length-1;i>=0;i--)if(t-d3ImpactQueue[i].time>=d3ImpactQueue[i].life)d3ImpactQueue.splice(i,1);
 if(!d3ImpactQueue.length){if(d.nativeImpact){d.nativeImpact.mesh.visible=false;d.nativeImpact.mesh.geometry.setDrawRange(0,0);}return;}
 const q=d3NativeImpactMesh(d),g=q.mesh.geometry,position=g.attributes.position,tint=g.attributes.impactTint,alpha=g.attributes.impactAlpha;
 const view=d.camera.getWorldDirection(new THREE.Vector3()).normalize(),right=new THREE.Vector3(1,0,0).applyQuaternion(d.camera.quaternion);
 let count=0;
 const put=(v,c,a)=>{position.setXYZ(count,v.x,v.y,v.z);tint.setXYZ(count,c.r,c.g,c.b);alpha.setX(count,a);count++;};
 function spark(center,axis,length,width,body,edge,opacity){
  const side=axis.clone().cross(view);
  if(side.lengthSq()<.00004)side.copy(right);side.normalize().multiplyScalar(width);
  const front=center.clone().addScaledVector(axis,length*.85),tail=center.clone().addScaledVector(axis,-length*.24),
   a=center.clone().add(side),b=center.clone().sub(side);
  put(tail,body,0);put(a,body,opacity*.55);put(front,edge,opacity);
  put(tail,body,0);put(front,edge,opacity);put(b,body,opacity*.55);
 }
 const quality=d.gpuQuality??2,eventCap=quality===0?5:quality===1?8:D3_IMPACT_CAP;
 for(const e of d3ImpactQueue.slice(-eventCap)){
  if(e.bladeTarget)d3SwordImpact(d,e,t);
  const dt=Math.max(0,t-e.time),f=dt/e.life,fade=Math.pow(Math.max(0,1-f),1.60),palette=D3_IMPACT_PALETTE[e.style],
   body=new THREE.Color(palette[0]),edge=new THREE.Color(palette[1]),bearing=Math.atan2(e.direction.z,e.direction.x);
  // A brief anisotropic contact flash tight to the actual impact location.
  // Four tapered blade-like rays make a physical star rather than drawing
  // a screen-space danger circle. Direction and magnitude follow the hit.
  if(dt<.072){
   const fadeCore=Math.pow(1-dt/.072,1.15),up=new THREE.Vector3(0,1,0);
   const flash=e.steel?e.point.clone().addScaledVector(view,-16):e.point;
   for(let j=0;j<4;j++){
    const a=bearing+j*piImpact()/2+.25;
    const axis=new THREE.Vector3(Math.cos(a),j%2?.48:.16,Math.sin(a)).normalize();
    // The blade can enter a sleeve or a leaf canopy. Bring only the
    // flash toward the lens along the view ray, leaving its screen-space
    // center fixed and the physical embers at the actual intersection.
    spark(flash,axis,(e.steel?18:e.critical?17:11)*(1+dt*4),e.steel?1.9:e.critical?1.7:1.0,body,edge,fadeCore*(e.steel?1:.79));
   }
  }
  const n=quality===0?3:quality===1?(e.critical?6:4):(e.critical?D3_IMPACT_SPARKS:6);
  for(let j=0;j<n;j++){
   const r0=d3ImpactNoise(e.seed+j*41),r1=d3ImpactNoise(e.seed+j*41+19),r2=d3ImpactNoise(e.seed+j*41+27),
    angle=bearing+(r0-.5)*(e.style==='magic'?5.2:3.8),speed=31+r1*(e.critical?91:62),
    vy=25+r2*96,axis=new THREE.Vector3(Math.cos(angle)*speed,vy-185*dt,Math.sin(angle)*speed).normalize();
   const loc=e.point.clone().add(new THREE.Vector3(Math.cos(angle)*speed*dt,vy*dt-92.5*dt*dt,Math.sin(angle)*speed*dt));
   loc.y=Math.max(.8,loc.y);
   spark(loc,axis,(5+r2*(e.critical?13:8))*(1-.53*f),(.55+r0*.72)*(1-.58*f),body,edge,fade*.85);
  }
 }
 g.setDrawRange(0,count);position.needsUpdate=true;tint.needsUpdate=true;alpha.needsUpdate=true;q.mesh.visible=count>0;
}
function piImpact(){return Math.PI;}
