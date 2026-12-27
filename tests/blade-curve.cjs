// Low refresh rates should change the number of measured samples, never
// blade length, the two real endpoints or the renderer's triangle budget.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm'),THREE=require('three');
const env={THREE};
vm.createContext(env);
vm.runInContext(fs.readFileSync('src/combat-blade-trail.js','utf8'),env);
const sample=(angle,time)=>{
 const grip=new THREE.Vector3(time*115,.5*Math.sin(angle),11);
 const point=new THREE.Vector3(56*Math.cos(angle),56*Math.sin(angle),0).add(grip);
 return {grip,point,base:grip.clone().lerp(point,.34),time};
};
for(const cap of [6,8,11])for(const hz of [15,24,30,60,120]){
 const length=Math.min(cap,Math.ceil(.135*hz));
 const poses=Array.from({length},(_,i)=>sample(i*13/hz,i/hz)),before=JSON.stringify(poses);
 const curve=env.d3BladeCurve(poses,cap,.34);
 assert.equal(JSON.stringify(poses),before);
 assert.equal(curve[0],poses[0]);assert.equal(curve.at(-1),poses.at(-1));
 assert(curve.length<=cap&&poses.every(v=>curve.includes(v)));
 if(hz<31)assert(curve.length>poses.length);
 for(let i=0;i<curve.length;i++){
  const v=curve[i],delta=v.point.clone().sub(v.grip);
  assert(Math.abs(delta.length()-56)<1e-6);
  assert(v.grip.clone().lerp(v.point,.34).distanceTo(v.base)<1e-6);
  if(!i)continue;
  const prior=curve[i-1];
  assert(v.time>prior.time);
  const last=prior.point.clone().sub(prior.grip);
  // At 24 Hz the smallest tier has three measured intervals and only
  // two extra vertices per side. An unsplit interval is 13 / 24 radians.
  const steps=Math.floor((cap-1)/(length-1));
  const limit=13/hz/Math.min(steps,hz>=30?1:2);
  assert(delta.angleTo(last)<=limit*1.12);
 }
}
const pair=[sample(0,0),sample(Math.PI,.07)];
for(const v of env.d3BladeCurve(pair,6,.34))assert(v.point.toArray().every(Number.isFinite));
console.log('Moving-grip curves preserve sampled poses, length, ordering and all three budgets at 15–120 Hz.');
