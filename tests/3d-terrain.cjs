/* Deterministic painterly terrain and actual 3D cover; no gameplay coordinates
   or collision functions are modified by the presentation field. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const env={Math};vm.createContext(env);
for(const n of ['combat-3d','combat-environment-3d'])vm.runInContext(fs.readFileSync('src/'+n+'.js','utf8'),env);
const result=vm.runInContext(`
 const totals=[],samples=[];
 for(let stage=1;stage<=3;stage++){
  const count={path:0,bank:0,placement:0,trailPlacement:0,fern:0,types:new Set(),stone:0,leaf:0,moss:0};
  for(let x=-24;x<=24;x++)for(let y=-24;y<=24;y++){
   const p=d3GroveTerrain(x*32,y*32,stage),vals=[p.earth,p.stone,p.moss,p.leaf];
   if(vals.some(a=>a<0||a>1)||Math.abs(vals.reduce((a,b)=>a+b,0)-1)>1e-9)throw Error('bad material partition');
   if(p.trail>.8)count.path++;if(p.trail<.2)count.bank++;count.stone+=p.stone;count.leaf+=p.leaf;count.moss+=p.moss;
   const a=d3UnderstoryPatch(x,y,stage),b=d3UnderstoryPatch(x,y,stage);
   if(JSON.stringify(a)!==JSON.stringify(b))throw Error('cover changes positions');
   if(a){
    count.placement++;count.types.add(a.variant);if(a.variant===0)count.fern++;
    if(a.bank<.35){count.trailPlacement++;if(a.variant!==2&&a.variant!==5)throw Error('tall cover in navigable trail');}
    if(Math.hypot(a.wx*.93,a.wy*1.08)<112)throw Error('spawn vegetation');
   }
  }
  for(let y=-100;y<=100;y+=20)for(let x=-40;x<=40;x+=10)if(d3GroveTerrain(x,y,stage).trail<.90)throw Error('spawn not open');
  totals.push({...count,types:[...count.types]});
 }
 const crypt=[];
 for(let stage=1;stage<=3;stage++){
  const tally={base:0,alternate:0,trim:0,rubble:0,placements:0,nave:0,variants:new Set()};
  for(let x=-20;x<=20;x++)for(let y=-20;y<=20;y++){
   const f=d3CryptTerrain(x*13,y*31,stage),sum=f.base+f.alternate+f.rubble+f.trim;
   if(Math.abs(sum-1)>1e-9||[f.base,f.alternate,f.rubble,f.trim].some(v=>v<0||v>1))throw Error('crypt material partition');
   for(const key of ['base','alternate','trim','rubble'])tally[key]+=f[key];
   const a=d3CryptCoverPatch(x,y,stage),b=d3CryptCoverPatch(x,y,stage);
   if(JSON.stringify(a)!==JSON.stringify(b))throw Error('unstable crypt cover');
   if(a){tally.placements++;tally.variants.add(a.variant);if(a.side<.35){tally.nave++;if(a.variant!==1&&a.variant!==2)throw Error('tall nave cover');}if(Math.hypot(a.wx,a.wy)<110)throw Error('blocked spawn');}
  }
  if(tally.variants.size!==6||tally.nave>tally.placements*.25)throw Error('crypt side-bay distribution');
  crypt.push({...tally,variants:[...tally.variants]});
 }
 if(crypt[1].alternate<=crypt[0].alternate||crypt[2].rubble>=crypt[0].rubble)throw Error('crypt depth differentiation');
 const foundry=[];
 for(let stage=1;stage<=3;stage++){
  const tally={basalt:0,brick:0,slag:0,iron:0,placements:0,aisle:0,variants:new Set()};
  for(let x=-20;x<=20;x++)for(let y=-20;y<=20;y++){
   const f=d3FoundryTerrain(x*17,y*23,stage),sum=f.basalt+f.brick+f.slag+f.iron;
   if(Math.abs(sum-1)>1e-9||[f.basalt,f.brick,f.slag,f.iron].some(v=>v<0||v>1))throw Error('foundry material partition');
   for(const key of ['basalt','brick','slag','iron'])tally[key]+=f[key];
   const a=d3FoundryCoverPatch(x,y,stage),b=d3FoundryCoverPatch(x,y,stage);
   if(JSON.stringify(a)!==JSON.stringify(b))throw Error('unstable foundry cover');
   if(a){tally.placements++;tally.variants.add(a.variant);if(a.bay<.35){tally.aisle++;if(a.variant!==0&&a.variant!==1)throw Error('tall foundry aisle cover');}if(Math.hypot(a.wx,a.wy)<111)throw Error('blocked foundry spawn');}
  }
  if(tally.variants.size!==6||tally.aisle>tally.placements*.30)throw Error('foundry work bay cover distribution');
  foundry.push({...tally,variants:[...tally.variants]});
 }
 if(foundry[2].iron<=foundry[1].iron||foundry[1].iron<=foundry[0].iron)throw Error('foundry depth differentiation');
 const rift=[];
 for(let stage=1;stage<=3;stage++){
  const tally={slate:0,paved:0,shards:0,inlay:0,placements:0,gallery:0,variants:new Set()};
  for(let x=-20;x<=20;x++)for(let y=-20;y<=20;y++){
   const f=d3RiftTerrain(x*17,y*23,stage),keys=['slate','paved','shards','inlay'];
   if(Math.abs(keys.reduce((sum,key)=>sum+f[key],0)-1)>1e-9||keys.some(key=>f[key]<0||f[key]>1))throw Error('rift material partition');
   for(const key of keys)tally[key]+=f[key];
   const a=d3RiftCoverPatch(x,y,stage),b=d3RiftCoverPatch(x,y,stage);
   if(JSON.stringify(a)!==JSON.stringify(b))throw Error('unstable rift cover');
   if(a){tally.placements++;tally.variants.add(a.variant);if(a.edge<.35){tally.gallery++;if(a.variant!==0&&a.variant!==4)throw Error('tall rift gallery cover');}if(Math.hypot(a.wx,a.wy)<111)throw Error('blocked rift spawn');}
  }
  if(tally.variants.size!==6||tally.gallery>tally.placements*.28)throw Error('rift side field cover distribution');
  rift.push({...tally,variants:[...tally.variants]});
 }
 if(rift[2].paved<=rift[1].paved||rift[1].paved<=rift[0].paved||rift[2].inlay<=rift[0].inlay)throw Error('rift depth differentiation');
 const clusters=[];
 for(let k=0;k<4;k++)for(let stage=1;stage<=3;stage++){
  let roots=0,extra=0;
  for(let x=-16;x<=16;x++)for(let y=-16;y<=16;y++){
   const p=[d3UnderstoryPatch,d3FoundryCoverPatch,d3CryptCoverPatch,d3RiftCoverPatch][k](x,y,stage);
   if(!p)continue;roots++;
   const children=d3DressingSatellites(x,y,p,k,stage);
   if(JSON.stringify(children)!==JSON.stringify(d3DressingSatellites(x,y,p,k,stage)))throw Error('unstable material clusters');
   for(const v of children){
    if(Math.hypot(v.wx,v.wy)<119||Math.hypot(v.wx-p.wx,v.wy-p.wy)>27||v.scale>.79)throw Error('bad cover cluster');
    extra++;
   }
  }
  if(extra<roots*.12||extra>roots*1.5)throw Error('cluster coverage');
  clusters.push({k,stage,roots,extra});
 }
 ({clusters,totals,crypt,foundry,rift,viewProjection:DELVE_3D_Z*Math.sin(DELVE_3D_ELEVATION)})
`,env);
assert.ok(Math.abs(result.viewProjection-1)<1e-12);
for(const s of result.totals){assert.ok(s.path>250&&s.bank>400);assert.ok(s.placement>450&&s.placement<1800);assert.ok(s.trailPlacement<s.placement*.12);assert.ok(s.fern>100&&s.types.length>=5);}
assert.ok(result.totals[2].stone>result.totals[1].stone&&result.totals[1].stone>result.totals[0].stone);
console.log('World-locked painterly trail partition, three depths, deterministic bank patches, open spawn and compensated projection passed.',JSON.stringify(result));
