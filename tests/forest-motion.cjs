// Paired actual combat / bestiary views for an original forest creature and
// deterministic sampling of all three clips on its real skeleton.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
// Index from the original forest catalog and maximum combined triangles
// including the permanent face on each active level of detail.
const studies={
 bramble_hound:{index:4,near:15900,far:9800,mat:'Midnight'},
 capling:{index:3,near:13000,far:8400,mat:'Carmine'},
 root_crawler:{index:5,near:15000,far:9300,mat:'Russet'}
};
const species=process.env.FOREST_NAME||'bramble_hound';
assert(Object.hasOwn(studies,species));
const study=studies[species];
function fixture(config){
 const draw=render;update=()=>{};d3UpdateBudget=()=>{};
 let e;
 window.__study={
  seed(){
   let n=42864;Math.random=()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296);
   closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(0,1);data.cleared=data.floor-1;
   Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
    onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';
   game.manualPaused=game.menuPaused=false;game.frame=2.15;game.enemies=[];game.particles=[];game.shake=0;
   game.player.facing=-1;
   e=spawnEnemy();Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,
    visualType:config.index,rad:14,x:-49,y:-101,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:0});
   setScene('combat',false);$('toastStack').replaceChildren();refreshUI();draw();
  },
  ready(){return ['heroCombat','grove','understory','forest'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')
    &&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  capture(){
   draw();render=()=>{};
   const d=delve3D,m=d.actorMap.get(e),u=m.userData;
   const count=nodes=>{
    let tris=0;
    for(const n of nodes)n.traverse(q=>{if(q.isMesh)tris+=(q.geometry.index?.count??q.geometry.attributes.position.count)/3;});
    return tris;
   };
   let total=0,bones=0,painted=0;
   u.rig.traverse(q=>{
    if(q.isBone)bones++;
    if(q.isMesh){
     total+=count([q]);if(q.material.name.includes(config.mat))painted++;
    }
   });
   const near=count(u.near),far=count(u.far);
   return {id:u.species,clips:[...u.clips.keys()].sort(),bones,near,far,face:total-near-far,
    calls:d.renderer.info.render.calls,webgl:!d.renderer.domElement.classList.contains('hidden'),painted,
    skin:d.player.userData.geometryTier,collision:[e.x,e.y,e.rad]};
  },
  inspect(){
   ensureCreatureCodexEntries();
   const item=CODEX_ITEMS.find(e=>{const q=d3BestiarySpec(e);return q?.catalog==='forest'&&q.index===config.index;});
   data.discovered=data.discovered||{};data.discovered[item.id]=true;showCodex(item.id);
   return !!$('codexInspectModel');
  },
  pose(name,t,angle,zoom=false){
   const q=d3Bestiary;q.pose=name;q.phase=t;q.angle=angle;q.zoom=zoom;
   $('bestiaryInspectPose').value=name;$('bestiaryInspectPhase').value=Math.round(100*t);
   $('bestiaryInspectZoom').textContent=zoom?'Full view':'Detail view';
   if(!d3BestiaryFrame())throw Error('Empty inspection render');
   const c=$('bestiaryInspectCanvas'),ctx=c.getContext('2d'),px=ctx.getImageData(0,0,c.width,c.height).data;
   let color=0,opaque=0;
   for(let i=0;i<px.length;i+=4)if(px[i+3]>12){
    color=(Math.imul(color,31)+px[i]+5*px[i+1]+3*px[i+2])>>>0;opaque++;
   }
   return {color,opaque,fraction:opaque/(c.width*c.height),name,t,angle,species:q.actor.userData.species};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.FOREST_VARIANT||'after';assert(['before','after'].includes(variant));
  const raw=fs.readFileSync(process.env.FOREST_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')('+JSON.stringify(study)+');'+seam));
  const out=path.join(rt.resultsDir,'forest-motion',species);fs.mkdirSync(out,{recursive:true});
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForFunction(()=>window.__study&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  const call=(op,...args)=>p.evaluate(({op,args})=>__study[op](...args),{op,args});
  const shot=name=>p.screenshot({path:path.join(out,variant+'-'+name+'.jpg'),type:'jpeg',quality:96});
  await call('seed');await p.waitForFunction(()=>__study.ready(),null,{timeout:120000});
  const q=await call('capture');console.log(variant,q);await shot('combat');
  assert(q.webgl&&q.calls<1100&&q.skin==='combat'&&q.id===species&&q.bones>=8);
  assert.deepEqual(q.clips,['attack','idle','travel']);assert.deepEqual(q.collision,[-49,-101,14]);
  assert(q.near>q.far&&q.far>0&&q.near+q.face<=study.near&&q.far+q.face<=study.far);
  if(variant==='after')assert(q.painted>=2);
  assert(await call('inspect'));await p.click('#codexInspectModel');
  await p.waitForFunction(()=>document.getElementById('bestiaryInspectCanvas')?.dataset.renderMode==='sculpture',null,{timeout:120000});
  const poses=[];
  for(const [name,pose,t,angle,zoom] of [
    ['portrait','idle',.21,-.40,false],['face','idle',.38,.06,true],
    ['attack','attack',.54,-.48,false],['travel','travel',.25,.73,false]]){
   const s=await call('pose',pose,t,angle,zoom);assert(s.fraction>.032&&s.species===species);poses.push(s);
   await shot(name);
  }
  assert.equal(new Set(poses.map(s=>s.color)).size,4);
  const motion=[];
  if(process.env.FOREST_FILM==='1'){
   const frames=path.join(out,variant+'-frames');fs.mkdirSync(frames,{recursive:true});
   for(const [i,clip] of ['idle','travel','attack'].entries())for(let j=0;j<12;j++){
    const t=j/12,angle=-.45+.4*Math.sin((i+t)*Math.PI*.66);
    const s=await call('pose',clip,t,angle);assert(s.fraction>.032);motion.push(s);
    await p.screenshot({path:path.join(frames,String(i*12+j).padStart(3,'0')+'.jpg'),type:'jpeg',quality:95});
   }
   assert(new Set(motion.map(s=>s.color)).size>30);
  }
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,variant+'.json'),JSON.stringify({q,poses,motion},null,2)+'\n');
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
