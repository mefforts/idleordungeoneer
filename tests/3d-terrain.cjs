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
 ({totals,viewProjection:DELVE_3D_Z*Math.sin(DELVE_3D_ELEVATION)})
`,env);
assert.ok(Math.abs(result.viewProjection-1)<1e-12);
for(const s of result.totals){assert.ok(s.path>250&&s.bank>400);assert.ok(s.placement>450&&s.placement<1800);assert.ok(s.trailPlacement<s.placement*.12);assert.ok(s.fern>100&&s.types.length>=5);}
assert.ok(result.totals[2].stone>result.totals[1].stone&&result.totals[1].stone>result.totals[0].stone);
console.log('World-locked painterly trail partition, three depths, deterministic bank patches, open spawn and compensated projection passed.',JSON.stringify(result));
