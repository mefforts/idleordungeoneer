// The two split scarf ends share the chest's cloth controls. Move only their
// free span. Both anchor rows stay on the artist's original curves.
function d3TravelWindClear(root){
 const state=root?.userData?.travelWind;
 if(!state?.written)return;
 for(const j of state.span){
  // A direct mixer sample may already have put a different position here.
  if(j.bone.position.equals(j.final))j.bone.position.copy(j.source);
 }
 state.written=false;
}
function d3TravelWind(root,t,paused=false,still=false){
 const u=root?.userData;
 let state=u?.travelWind;
 if(state?.written)d3TravelWindClear(root);
 if(!u?.rig||u.kit||u.wardrobe!=='wayfarer'||u.labor||still||!Number.isFinite(t)){
  if(state)state.active=false;
  return false;
 }
 const name=u.animation||'',moving=name==='forward'||name.endsWith(' advance');
 if(!moving&&name!=='drawn weapon'&&!name.endsWith(' stance')){
  if(state)state.active=false;
  return false;
 }
 if(!state){
  if(state===null||paused)return false;
  const span=[];
  u.rig.traverse(bone=>{
   if(!bone.isBone)return;
   const id=bone.name.replace(/[^A-Za-z0-9]/g,'').match(/^clothstreamL0([123])0([01])$/);
   if(!id||bone.parent?.name!=='chest')return;
   const row=+id[1]-1,edge=+id[2]*2-1;
   span.push({bone,row,edge,gain:[.23,.78,1.13][row],
    source:bone.position.clone(),final:bone.position.clone(),offset:new THREE.Vector3()});
  });
  if(span.length!==6){u.travelWind=null;return false;}
  state=u.travelWind={span,active:false,written:false};
 }
 if(paused&&(!state.active||state.name!==name))return false;
 if(!paused){
  // Use the same blend as the pose mixer, so the moving stride winds up
  // smoothly. The strike's own cloth simulation takes over on contact.
  let gait=+moving,weight=1;
  if(u.motionBlend&&u.motionWeights){
   gait=weight=0;
   for(const [action,w] of u.motionWeights){
    const label=action.getClip().name;
    if(label.endsWith('forward')||label.endsWith(' advance')){gait+=w;weight+=w;}
    else if(label.endsWith('drawn weapon')||label.endsWith(' stance'))weight+=w;
   }
   if(weight>0)gait/=weight;
  }
  if(u.swordCue){
   const s=u.swordCue.seconds;
   const x=Math.min(1,Math.max(0,s>0?(s-.065)/.10:(-s-.11)/.10));
   weight*=x*x*(3-2*x);
  }
  if(!(weight>.0001)){state.active=false;return false;}
  const breeze=t*2.87+.24*Math.sin(t*1.57);
  for(const j of state.span){
   // The chest bone is Y-up. The outer curl trails the first fold.
   const p=breeze-j.row*.83;
   const ripple=.73*Math.sin(p)+.27*Math.sin(p*1.73+.6);
   const roll=j.edge*Math.sin(p-.97);
   const stride=Math.sin(t*8.36-j.row*1.32);
   const lift=.082*ripple+.012*roll+gait*(.039+.031*stride);
   const back=.032*Math.sin(p-.62)-.009*roll-gait*(.065+.023*stride);
   const side=.33*lift+.74*back+.007*Math.sin(2*p-1.18);
   j.offset.set(side,lift,back).multiplyScalar(j.gain*weight);
  }
  state.name=name;state.active=true;
 }
 for(const j of state.span){
  j.source.copy(j.bone.position);
  j.final.copy(j.source).add(j.offset);
  j.bone.position.copy(j.final);
 }
 state.written=true;
 return true;
}
