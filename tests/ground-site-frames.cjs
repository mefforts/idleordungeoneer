const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),THREE=require('three');
const html=fs.readFileSync('index.html','utf8'),rngSource=html.match(/const rng=\([^\n]+?\)=>\{[^\n]*?\};/)?.[0];assert.ok(rngSource);
const env={THREE,Math,DELVE_3D_Z:1.866,game:{camX:0,camY:0}};
vm.createContext(env);
vm.runInContext('let activeKind=0,band=1,stage=1;const zoneVisualBand=()=>band,zoneNumber=()=>activeKind,zoneStage=()=>stage;'+rngSource,env);
for(const n of ['environment-composition','combat-environment-3d'])vm.runInContext(fs.readFileSync('src/'+n+'.js','utf8'),env);
const result=vm.runInContext(`
 let checked=0,rotations=new Set();
 for(let kind=0;kind<4;kind++)for(let b=1;b<=3;b++)for(let gx=-3;gx<=3;gx++)for(let gy=-3;gy<=3;gy++){
  const seed=kind*17+b*41,f=environmentCompositionFrame(kind,b,gx,gy,seed),sites=environmentCompositionSite(kind,b,gx,gy,seed);
  if(!f){if(sites.length)throw Error('frame exists for absent district');continue;}
  if(sites.length!==5)throw Error('lost landmark');
  rotations.add(f.rot);checked++;
  for(let i=0;i<sites.length;i++){
   let [x,y]=ENV_COMPOSITION_MOTIFS[kind][b-1][i];x*=f.flip;
   const r=sites[i],xx=Math.round(f.cx+x*Math.cos(f.rot)-y*Math.sin(f.rot)),yy=Math.round(f.cy+x*Math.sin(f.rot)+y*Math.cos(f.rot));
   if(xx!==r.x||yy!==r.y)throw Error('Ground frame differs from real landmarks');
  }
  const visible=environmentGroundFrames(kind,b,seed,f.cx,f.cy,390,844);
  if(visible.length>4||!visible.some(v=>v.gx===gx&&v.gy===gy))throw Error('Site absent from visible ground');
 }
 const d={groundUniforms:d3GroveGroundUniforms()};
 d3UpdateGroundSites(d,0,1,390,844,true);const start=d.groundUniforms.siteCount.value;
 if(start<1||start>4)throw Error('Ground frame budget');
 const before=d.groundUniforms.siteFrames.value.map(v=>v.toArray());
 game.camX=23;game.camY=19;d3UpdateGroundSites(d,0,1,390,844,true);
 if(JSON.stringify(before)!==JSON.stringify(d.groundUniforms.siteFrames.value.map(v=>v.toArray())))throw Error('Camera moved the material');
 d3UpdateGroundSites(d,0,1,390,844,false);
 if(d.groundUniforms.siteCount.value!==0)throw Error('Classic renderer retained site uniforms');
 ({checked,rotations:rotations.size})
`,env);
assert.ok(result.checked>200&&result.rotations===4);console.log('Ground material frames match authored landmark positions in all four rotations and remain bounded across mobile views',result);
