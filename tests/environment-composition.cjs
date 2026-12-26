/* Authored landmark sites: deterministic composition, physical collision
   parity, open central approach and no camera-dependent landmarks. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8');
const rngSource=html.match(/const rng=\([^\n]+?\)=>\{[^\n]*?\};/)?.[0];
if(!rngSource)throw Error('Existing deterministic world seed function not found');
const env={Math};vm.createContext(env);
vm.runInContext("let activeKind=0,band=1,stage=1;const zoneVisualBand=()=>band,zoneNumber=()=>activeKind,zoneStage=()=>stage,biomeIndex=()=>activeKind;"+rngSource,env);
for(const n of ['environment-composition','environments'])vm.runInContext(fs.readFileSync('src/'+n+'.js','utf8'),env);
const review=vm.runInContext(`
 const results=[],fail=m=>{throw Error(m)},sig=o=>[o.x,o.y,o.index,o.s,o.composition||false].join(':');
 for(activeKind=0;activeKind<4;activeKind++)for(band=1;band<=3;band++){
  stage=band*4;const kind=activeKind,site=environmentCompositionSite(kind,band,0,0,activeKind*17+stage*41);
  if(site.length!==5||site.some(o=>Math.hypot(o.x,o.y)<165||o.kind!==kind||o.index<0||o.index>=12))fail('bad entry composition');
  // At the default cinematic width (490/1.54), each existing authored
  // landmark center is inside the frame rather than hidden at its edge.
  if(site.some(o=>Math.abs(o.x)>140))fail('composed landmark is outside phone composition');
  const scene=worldScenery(kind,0,0,390,844),other=worldScenery(kind,44,-36,550,940);
  const visible=a=>a.filter(o=>!o.decal&&Math.abs(o.x)<160&&Math.abs(o.y)<350).map(sig).sort().join('|');
  if(visible(scene)!==visible(other))fail('camera-dependent visible landscape '+kind+':'+band);
  const again=worldScenery(kind,0,0,390,844);if(scene.map(sig).join('|')!==again.map(sig).join('|'))fail('non deterministic site');
  for(const o of site)if(!scene.some(a=>sig(a)===sig(o)))fail('missing composed anchor');
  // A broad center is accessible even with the full collision function.
  for(let x=-50;x<=50;x+=10)for(let y=-125;y<=125;y+=10){
   const q={x,y};resolveWorldCollisions(q);if(Math.hypot(q.x-x,q.y-y)>.001)fail('entry collision '+kind+':'+band+':'+x+':'+y);
  }
  // Every composed collidable object must be actually included in the same
  // foot collision query as the rest of the environment.
  const physical=site.filter(o=>environmentProp(kind,o.index).rx>0);
  for(const o of physical){
   const q={x:o.x,y:o.y-4*o.s-13};resolveWorldCollisions(q);
   const d=environmentProp(kind,o.index),rx=d.rx*o.s+9,ry=d.ry*o.s+7;
   if(Math.hypot((q.x-o.x)/rx,(q.y+13-o.y+4*o.s)/ry)<.999999)fail('composition absent from collision');
  }
  // The physical bodies never form overlapping sealed scenery. Each
  // collidable landmark is within a distinct shared center/foot ellipse.
  for(let i=0;i<physical.length;i++)for(let j=i+1;j<physical.length;j++){
   const a=physical[i],b=physical[j],p=environmentProp(kind,a.index),q=environmentProp(kind,b.index),rx=p.rx*a.s+q.rx*b.s+18,ry=p.ry*a.s+q.ry*b.s+14;
   if(Math.hypot((a.x-b.x)/rx,(a.y-b.y-4*a.s+4*b.s)/ry)<.97)fail('overlapping landmark collision volumes '+kind+':'+band);
  }
  // Route availability: path from the entrance to each cardinal boundary
  // on a 20-unit grid with the real collision resolver. No sealed spawn.
  const queue=[[0,0]],seen=new Set(['0:0']),edges=new Set();
  for(let at=0;at<queue.length;at++){
   const [x,y]=queue[at];if(x===-340)edges.add('west');if(x===340)edges.add('east');if(y===-340)edges.add('north');if(y===340)edges.add('south');
   for(const [dx,dy] of [[20,0],[-20,0],[0,20],[0,-20]]){
    const a=x+dx,b=y+dy,key=a+':'+b;if(Math.abs(a)>340||Math.abs(b)>340||seen.has(key))continue;seen.add(key);
    const p={x:a,y:b},half={x:(a+x)/2,y:(b+y)/2};resolveWorldCollisions(p);resolveWorldCollisions(half);
    if(Math.hypot(p.x-a,p.y-b)<.001&&Math.hypot(half.x-(a+x)/2,half.y-(b+y)/2)<.001)queue.push([a,b]);
   }
  }
  if(edges.size!==4)fail('site seals a cardinal exit '+kind+':'+band);
  results.push({kind,band,props:scene.filter(o=>!o.decal).length,composition:site.map(o=>o.index),physical:physical.length,reachable:queue.length});
 }
 results
`,env);
assert.equal(review.length,12);console.log('Twelve composed approaches, stable camera-independent landmarks, matching physical collisions, open combat space and all four cardinal routes passed.',JSON.stringify(review));
