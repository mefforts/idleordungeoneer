// Project four views of the same creature at the actual first-floor zoom.
// The beetle uses an extra right approach to catch jaw or pincer occlusion.
// First capture the unmodified game. Then draw a temporary 3x depth mask
// of each skinned character in isolation, preserving camera and pose.
// Red = optical surface. Green = catchlights. Blue = lower limb weights,
// with the darkest blue reserved for shins. Pixel areas are CSS px².
// This measures self-occlusion only. Use the photos for scene occlusion.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=111;Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 d3UpdateBudget=()=>{};
 const draw=render,slots=[[0,-105],[-74,-61],[82,0],[-57,92]];
 const labels=['front','quarter','side','rear','otherQuarter'];
 function probe(g,far=false){
  const d=delve3D,u=g.userData,r=d.renderer,camera=d.camera,prior=r.getRenderTarget();
  const near=u.near.map(o=>o.visible),lo=u.far.map(o=>o.visible);
  u.near.forEach(o=>o.visible=!far);u.far.forEach(o=>o.visible=far);
  const us=new THREE.Scene(),parent=g.parent,save=[];
  us.add(g);
  const rig=new Set();u.rig.traverse(q=>rig.add(q));
  g.traverse(q=>{
   if(!q.isMesh)return;const old={q,material:q.material,geometry:q.geometry,visible:q.visible};save.push(old);
   if(!rig.has(q)){q.visible=false;return;}
   const mat=q.material,geo=q.geometry.clone(),n=geo.attributes.position.count;
   const colors=new Float32Array(n*3),bones=q.skeleton?.bones||[];
   const flag=/polished eyes/i.test(mat.name)?1:/eye catchlight/i.test(mat.name)?2:0;
   const code=bones.map(b=>/_(toe|foot|paw|tip)/.test(b.name)?1:/_(leg|thigh|shin)/.test(b.name) ? 0.50 : 0);
   for(let i=0;i<n;i++){
    if(flag)colors[i*3+flag-1]=1;
    else if(geo.attributes.skinIndex){
     const joints=geo.attributes.skinIndex.array,weight=geo.attributes.skinWeight;
     for(let j=0;j<4;j++)colors[i*3+2]+=code[joints[i*4+j]]*weight.getComponent(i,j);
    }
   }
   geo.setAttribute('color',new THREE.BufferAttribute(colors,3));q.geometry=geo;
   q.material=new THREE.MeshBasicMaterial({vertexColors:true,side:mat.side,toneMapped:false});
  });
  const ss=3,w=390*ss,h=844*ss;
  const rt=new THREE.WebGLRenderTarget(w,h,{depthBuffer:true});
  const clear=r.getClearColor(new THREE.Color()),alpha=r.getClearAlpha(),autoclear=r.autoClear,shadow=r.shadowMap.enabled;
  r.shadowMap.enabled=false;r.autoClear=true;r.setRenderTarget(rt);r.setClearColor(0,0);r.clear();r.render(us,camera);
  const c=g.getWorldPosition(new THREE.Vector3()).project(camera),x=Math.round((1+c.x)*w*.5),y=Math.round((1+c.y)*h*.5);
  const left=Math.max(0,x-120*ss),bottom=Math.max(0,y-96*ss),width=Math.min(w-left,240*ss),height=Math.min(h-bottom,204*ss);
  const b=new Uint8Array(width*height*4);r.readRenderTargetPixels(rt,left,bottom,width,height,b);
  let body=0,eye=0,glint=0,leg=0,toe=0;
  for(let i=0;i<b.length;i+=4)if(b[i+3]>100){
   body++;if(b[i]>127)eye++;if(b[i+1]>127)glint++;if(b[i+2]>62)leg++;if(b[i+2]>180)toe++;
  }
  r.setRenderTarget(prior);r.setClearColor(clear,alpha);r.autoClear=autoclear;r.shadowMap.enabled=shadow;rt.dispose();
  parent.add(g);
  for(const e of save){
   if(e.q.geometry!==e.geometry)e.q.geometry.dispose();if(e.q.material!==e.material)e.q.material.dispose();
   e.q.geometry=e.geometry;e.q.material=e.material;e.q.visible=e.visible;
  }
  u.near.forEach((o,i)=>o.visible=near[i]);u.far.forEach((o,i)=>o.visible=lo[i]);
  const px=n=>+(n/(ss*ss)).toFixed(2);
  return {name:u.species,pose:u.animation,yaw:+u.body.rotation.y.toFixed(2),body:px(body),eye:px(eye),glint:px(glint),leg:px(leg),toe:px(toe),px:[x/ss,h/ss-y/ss]};
 }
 window.__sight={
  ready(){return ['heroCombat','grove','forest','understory'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&
   D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  open(){draw();return game.status;},
  frame(i){
   game.enemies=[];game.frame=2.14;game.shake=0;delveCameraState=null;
   const positions=D3_FOREST_SPECIES[i]==='moss_beetle'?[...slots,[74,-61]]:slots;
   for(const [x,y] of positions){
    const e=spawnEnemy();
    Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,visualType:i,rad:13,x,y,hp:100,maxHp:100,
      cast:null,contact:0,stagger:0,wobble:.05,hitPose:0});
   }
   draw();delve3D.renderer.getContext().finish();
   return {name:D3_FOREST_SPECIES[i],zoom:delveCameraState.zoom,actorTypes:game.enemies.map(e=>delve3D.actorMap.get(e)?.userData.species)};
  },
  metrics(){
   return game.enemies.map((e,i)=>{const g=delve3D.actorMap.get(e);return {slot:labels[i],near:probe(g,false),far:probe(g,true)};});
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.READABILITY_VARIANT||'after';assert(['before','after'].includes(variant));
  const source=fs.readFileSync(process.env.READABILITY_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const out=path.join(rt.resultsDir,'forest-readability',variant);fs.mkdirSync(out,{recursive:true});
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.locator('#introDelve').tap();assert.equal(await p.evaluate(()=>__sight.open()),'running');
  await p.waitForFunction(()=>__sight.ready(),null,{timeout:120000});
  const results=[];
  for(let i=0;i<6;i++){
   const q=await p.evaluate(i=>__sight.frame(i),i);console.log(q.name,q.zoom,q.actorTypes.join(','));
   await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
   await p.screenshot({path:path.join(out,q.name+'.jpg'),type:'jpeg',quality:97});
   assert.equal(q.actorTypes.length,q.name==='moss_beetle'?5:4);assert(q.actorTypes.every(s=>s===q.name));
   const a=await p.evaluate(()=>__sight.metrics());q.metrics=a;
   for(const tier of ['near','far']){
    const angles=a.map(s=>s[tier]);
    const [front,quarter,side,,otherQuarter]=angles;
    for(const v of angles)assert(v.body>250&&v.leg>10,q.name+' '+tier+' missing limb silhouette');
    if(variant==='after'&&q.name==='root_crawler'){
     assert(front.eye>67&&front.glint>4&&front.leg>563);
     assert(quarter.eye>49&&quarter.glint>3&&side.eye>26&&side.glint>1);
    }
    if(variant==='after'&&q.name==='capling'){
     assert(front.eye>113&&front.glint>6&&front.toe>77);
     assert(quarter.eye>77&&quarter.glint>4&&side.eye>19);
    }
    if(variant==='after'&&q.name==='bramble_hound'){
     assert(front.eye>31&&front.glint>2&&front.toe>70);
     assert(quarter.eye>21&&quarter.glint>1.5&&side.eye>12);
    }
    if(variant==='after'&&q.name==='moss_beetle'){
     assert(front.eye>140&&front.glint>5&&front.leg>450);
     for(const approach of [quarter,otherQuarter])assert(approach.eye>107&&approach.glint>4);
     assert(side.eye>65&&side.glint>2);
    }
    if(variant==='after'&&q.name==='walking_sapling'){
     assert(front.eye>70&&front.glint>4&&front.toe>100);
     assert(quarter.eye>50&&quarter.glint>3);
     assert(side.eye>20&&side.glint>1);
    }
   }
   console.log(JSON.stringify(a.map(s=>[s.slot,s.near.eye,s.near.glint,s.near.leg,s.near.toe])));
   results.push(q);fs.writeFileSync(path.join(out,'visibility.json'),JSON.stringify(results,null,2));
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1);});
