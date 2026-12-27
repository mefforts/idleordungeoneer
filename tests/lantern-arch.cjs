// Render from the game's actual world placement and projection. Use the
// observable GLTF hierarchy so invisible or dropped lower LODs fail here.
const assert=require('node:assert/strict');
const path=require('node:path'),fs=require('node:fs');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const draw=render;
 let sites;
 function place(index,dx,dy){
  const s=sites.find(o=>o.index===index);
  if(!s)throw Error('Missing grove site '+index);
  game.player.x=game.camX=s.x+dx;game.player.y=s.y+dy;game.camY=game.player.y-13;
  return s;
 }
 window.__lantern={
  seed(){
   closeDrawer(false);hideOverlay(true);data=defaults();
   data.floor=floorAtZone(0,sampleFloorStage(0,2));data.cleared=data.floor-1;
   data.combatView3D=data.sculptureDetail=true;data.combatFraming='cinematic';
   data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
   normalizeProgression();normalizeZone();resetRun();
   game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;
   game.frame=4.2;game.player.invuln=0;game.enemies=[];
   setScene('combat',false);$('toastStack').replaceChildren();refreshUI();
   sites=worldScenery(0,0,0,2200,2200).filter(o=>!o.decal).sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y));
   place(1,70,4);draw();
  },
  ready(){
   return ['heroCombat','grove','understory','forest'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')
    &&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;
  },
  mesh(index){
   const m=d3SculptureScenery(0,{index,x:0,y:0,s:1,composition:true,angle:0}),u=m.userData;
   const stats=nodes=>{
    let tris=0,metal=0,amber=0,leaves=0;
    for(const n of nodes)n.traverse(o=>{
     if(!o.isMesh)return;
     const g=o.geometry,t=(g.index?.count??g.attributes.position.count)/3;
     tris+=t;
     if(/autumn and jade oak/i.test(o.material.name))leaves+=t;
     if(/vitreous/i.test(o.material.name))metal+=t;
     if(o.material.emissive?.getHex()&&o.material.emissiveIntensity>.08)amber+=t;
    });
    return {tris,metal,amber,leaves};
   };
   return {name:u.sculptureLandmark,near:stats(u.near),far:stats(u.far),emitter:u.emitter?.toArray()||null,
           contact:m.children.some(n=>n.userData.nativeContact),size:[u.visualWidth,u.visualHeight,u.visualDepth]};
  },
  look(index,dx,dy,encounter){
   game.enemies=[];delveCameraState=null;
   const s=place(index,dx,dy),name=D3_SCULPTURE_LANDMARKS[0][index];
   if(encounter)for(const [type,x,y] of [[0,-60,112],[2,111,0],[4,99,-108]]){
    const e=spawnEnemy();
    Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,visualType:type,rad:13,
     x:s.x+x,y:s.y+y,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:type*.4});
   }
   draw();render=()=>{};
   const d=delve3D,instance=[...d.propMap.values()].find(m=>m.userData.sculptureLandmark===name
    &&Math.abs(m.position.x-s.x)<.01&&Math.abs(m.position.z-s.y*DELVE_3D_Z)<.01);
   const beasts=[...d.actorMap.values()].filter(m=>m.visible&&m.userData.sculpture==='forest').length;
   return {index,site:[s.x,s.y,s.s],landmark:instance?.userData.sculptureLandmark,beasts,
           visible:instance?.visible,webgl:!d.renderer.domElement.classList.contains('hidden'),
           calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.GROVE_REVIEW_VARIANT||'after';
  assert(['before','after'].includes(variant));
  const raw=fs.readFileSync(process.env.GROVE_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForFunction(()=>window.__lantern&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  const call=(op,...args)=>p.evaluate(({op,args})=>__lantern[op](...args),{op,args});
  await call('seed');await p.waitForFunction(()=>__lantern.ready(),null,{timeout:120000});
  const meshes=[],views=[];
  for(const i of [1,0,4]){
   const m=await call('mesh',i);meshes.push(m);console.log(variant,m);
   assert(m.size.every(v=>v>0)&&m.near.tris>m.far.tris&&m.far.tris>0);
   if(i!==1&&variant==='after'){
    const groups=i===0?30:25;
    assert.equal(m.near.leaves,660*groups);assert.equal(m.far.leaves,312*groups);
   }
   if(i===1&&variant==='after'){
    assert(m.near.tris<=11050&&m.far.tris<4600);
    assert(m.near.metal>1000&&m.far.metal>100&&m.near.amber>20&&m.far.amber>4);
    assert(m.emitter&&m.emitter[1]>.35*m.size[1]&&m.emitter[1]<.85*m.size[1]);
   }
  }
  for(const [view,...args] of [['gate',1,70,4,false],['jade',0,42,37,false],['ember',4,-45,40,false],['encounter',1,22,85,true]]){
   const q=await call('look',...args);views.push({view,...q});console.log(variant,view,q);
   assert(q.landmark&&q.webgl&&q.visible&&q.calls<1100);
   if(view==='encounter')assert.equal(q.beasts,3);
   if(process.env.GROVE_REVIEW==='1')
    await p.screenshot({path:path.join(rt.resultsDir,variant+'-'+view+'.jpg'),type:'jpeg',quality:95});
  }
  // Inspect crown parallax and the fade as the hero walks under a bough.
  if(process.env.GROVE_PAN==='1'){
   const frames=path.join(rt.resultsDir,variant+'-pan');fs.mkdirSync(frames,{recursive:true});
   for(const [j,index] of [0,4].entries())for(let i=0;i<18;i++){
    const t=i/17,x=(j?-1:1)*(133-103*t),y=52-99*t;
    const q=await call('look',index,x,y,false);
    assert(q.landmark&&q.webgl&&q.visible&&q.calls<1100);
    await p.screenshot({path:path.join(frames,String(j*18+i).padStart(3,'0')+'.jpg'),type:'jpeg',quality:95});
   }
  }
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(rt.resultsDir,variant+'-lantern.json'),JSON.stringify({meshes,views},null,2)+'\n');
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
