// A locked fan must agree with the posed actor at 0.5x and at full speed.
// Exercise the real heading/clip resolver, including canceled telegraphs.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const env=vm.createContext({Math,clamp:(v,min,max)=>Math.max(min,Math.min(v,max))});
for(const filename of ['combat-3d','combat-sculpture'])vm.runInContext(fs.readFileSync('src/'+filename+'.js','utf8'),env);
const {rows,depth}=vm.runInContext('({rows:D3_WARDENS,depth:DELVE_3D_Z})',env);
const sample=env.d3GuardianSweep;
const near=(a,b)=>assert(Math.abs(a-b)<1e-6,JSON.stringify({a,b}));
let count=0;
for(const row of rows)for(const [i,species] of row.species.entries()){
 const strike=row.strike[i];
 for(const angle of [0,.82,Math.PI/2,Math.PI,-2.43,-Math.PI/2]){
  for(const speed of [.5,.7,1]){
   const u={strike},total=1.1;
   const hit=Object.freeze({angle,type:'cleave',total,windup:0,resolved:true});
   const cast={...hit,windup:total,resolved:false};
   const e={cast},snapshot=JSON.stringify(e);
   let prev=0;
   for(let frame=0;frame<=66;frame++){
    const now=frame/60*speed;
    cast.windup=total-now;
    const m=sample(u,e,now,false);
    near(Math.sin(m.face)/Math.hypot(Math.sin(m.face),Math.cos(m.face)/depth),Math.cos(angle));
    near(Math.cos(m.face)/depth/Math.hypot(Math.sin(m.face),Math.cos(m.face)/depth),Math.sin(angle));
    near(m.phase,strike*now/total);
    assert(m.phase>=prev&&m.phase<=strike+1e-6,species);
    prev=m.phase;
   }
   cast.windup=total;assert.equal(JSON.stringify(e),snapshot);
   cast.resolved=true;e.cast=null;
   near(sample(u,e,total,false).phase,strike);
   assert(sample(u,e,total+.15,false).phase>strike);
   assert.equal(sample(u,e,total+.34,false),null);
   for(const reason of ['stagger','cancel','replaced','reduced','rewind']){
    const fresh={strike},enemy={cast:{...hit,windup:.01,resolved:false}};
    sample(fresh,enemy,2,false);
    enemy.cast.resolved=reason!=='cancel';
    enemy.cast=reason==='replaced'?{type:'volley'}:null;
    enemy.stagger=reason==='stagger'?.5:0;
    assert.equal(sample(fresh,enemy,reason==='rewind'?1:2.015,reason==='reduced'),null,reason);
    assert.equal(fresh.sweep,null);
   }
   count++;
  }
 }
}
assert.equal(count,198);
console.log(count,'guardian sweeps agree with projected fan centers, contact, follow-through and interrupts');
