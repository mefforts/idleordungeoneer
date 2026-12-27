// Review the game's own surfaces from the first unarmored encounter onwards.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const step=update,draw=render,camera=delveCameraZoom;
 update=()=>{};let clock=0;
 // Observe decoded samples including JPEG artifacts. The last -> first
 // transitions should resemble ordinary neighboring texels in both axes.
 function material(key){
  const t=D3_SCULPTURE_FLOORS.textures['grove-'+key],canvas=document.createElement('canvas');
  canvas.width=t.image.width;canvas.height=t.image.height;
  const ctx=canvas.getContext('2d');ctx.drawImage(t.image,0,0);
  const w=canvas.width,h=canvas.height,px=ctx.getImageData(0,0,w,h).data;
  let sx=0,sy=0,s=0,blue=0,green=0,red=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const k=(x+y*w)*4,j=(((x+1)%w)+y*w)*4,l=(x+((y+1)%h)*w)*4;
   for(let c=0;c<3;c++){
    const a=Math.abs(px[k+c]-px[j+c]),b=Math.abs(px[k+c]-px[l+c]);
    if(x===w-1)sx+=a;if(y===h-1)sy+=b;
    s+=a+b;
   }
   red+=px[k];green+=px[k+1];blue+=px[k+2];
  }
  const normal=key.endsWith('-normal'),gradient=s/(6*w*h);
  return {key,w,h,normal,gradient,seams:[sx/(3*h*gradient),sy/(3*w*gradient)],
   mean:[red,green,blue].map(x=>x/(w*h)),wrap:t.wrapS===THREE.RepeatWrapping&&t.wrapT===THREE.RepeatWrapping,
   encoding:t.colorSpace===(normal?THREE.NoColorSpace:THREE.SRGBColorSpace)};
 }
 window.__groveFloor={
  seed(band){
   render=draw;let n=42864;Math.random=()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296);
   closeDrawer(false);hideOverlay(true);data=defaults();
   data.floor=floorAtZone(0,sampleFloorStage(0,band));data.cleared=data.floor-1;
   Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
    onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();resetRun();
   game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=false;
   game.frame=2.15;game.spawnTimer=99;game.enemies=[];game.particles=[];game.shake=0;
   let x=game.player.x,y=game.player.y;
   if(band===2){
    const site=worldScenery(0,0,0,2200,2200).filter(o=>!o.decal&&o.index===1)
     .sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y))[0];
    x=site.x+22;y=site.y+85;
   }
   game.player.x=game.camX=x;game.player.y=y;game.camY=band===2?y-13:y;
   game.player.invuln=game.player.attackPose=0;game.player.facing=-1;
   const e=spawnEnemy();Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,
    visualType:band===2?2:0,rad:14,x:x+(band===2?85:-49),y:y-(band===2?52:101),
    hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:0});
   setScene('combat',false);$('toastStack').replaceChildren();refreshUI();delveCameraState=null;draw();
  },
  ready(){
   return ['heroCombat','grove','understory','forest'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')
    &&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;
  },
  surfaces(){return ['earth','stone','moss','autumn'].flatMap(k=>[material(k),material(k+'-normal')]);},
  capture(){
   draw();render=()=>{};
   const d=delve3D,u=d.groundUniforms,t=D3_SCULPTURE_FLOORS.textures;
   const linked=[['Stone','stone'],['Moss','moss'],['Leaf','autumn']].every(([label,key])=>
    u['grove'+label].value===t['grove-'+key]&&u['grove'+label+'Normal'].value===t['grove-'+key+'-normal']);
   return {zone:zoneNumber(),floor:zoneStage(),band:u.groveStage.value,kit:data.equippedArmor||'',
    linked:linked&&d.floor.material.map===t['grove-earth']&&d.floor.material.normalMap===t['grove-earth-normal'],
    actors:game.enemies.filter(e=>d.actorMap.get(e)?.userData.sculpture==='forest').length,
    hero:d.player.userData.geometryTier,world:[game.player.x,game.player.y],calls:d.renderer.info.render.calls,
    triangles:d.renderer.info.render.triangles,webgl:!d.renderer.domElement.classList.contains('hidden')};
  },
  roll(){
   data.autoBattle=true;game.autoManualUntil=0;game.autoDecision=null;d3UpdateBudget=()=>{};
   clock=performance.now();delveCameraZoom=(w,h)=>camera(w,h,clock);
   refreshUI();return autoBattleEngaged();
  },
  motion(){
   for(let j=0;j<5;j++)step(1/60);
   clock+=1000/12;draw();
   return {x:game.player.x,y:game.player.y,time:game.frame,hp:game.player.hp,alive:game.enemies.length,mode:game.status};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.FLOOR_ART_VARIANT||'after';
  assert(['before','after'].includes(variant));
  const raw=fs.readFileSync(process.env.FLOOR_ART_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForFunction(()=>window.__groveFloor&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  const call=(op,...args)=>p.evaluate(({op,args})=>__groveFloor[op](...args),{op,args});
  const out=path.join(rt.resultsDir,'grove-materials');fs.mkdirSync(out,{recursive:true});
  const views=[],motion=[];let textures;
  for(const [id,band] of [['entry',1],['gate',2],['paving',3]]){
   await call('seed',band);await p.waitForFunction(()=>__groveFloor.ready(),null,{timeout:120000});
   const q=await call('capture');console.log(id,q);views.push({id,...q});
   assert(q.webgl&&q.linked&&q.actors===1&&q.zone===0&&!q.kit&&q.hero==='combat'&&q.calls<1100);
   assert.equal(q.band,band);
   await p.screenshot({path:path.join(out,variant+'-'+id+'.jpg'),type:'jpeg',quality:95});
   if(band===1){
    assert.equal(q.floor,1);textures=await call('surfaces');
    for(const t of textures)console.log(t.key,t.gradient,t.seams,t.mean);
    for(const t of textures){
     assert(t.w===640&&t.h===640&&t.wrap&&t.encoding&&t.gradient>.25);
     if(t.normal)assert(t.mean[2]>240&&Math.abs(t.mean[0]-127)<3&&Math.abs(t.mean[1]-127)<3);
     if(variant==='after')assert(Math.max(...t.seams)<2.4,JSON.stringify(t));
    }
   }
  }
  if(process.env.FLOOR_ART_FILM==='1'){
   await call('seed',2);await call('capture');assert(await call('roll'));
   const frames=path.join(out,variant+'-frames');fs.mkdirSync(frames,{recursive:true});
   for(let i=0;i<36;i++){
    const state=await call('motion');motion.push(state);
    await p.screenshot({path:path.join(frames,String(i).padStart(3,'0')+'.jpg'),type:'jpeg',quality:95});
   }
   assert(motion.at(-1).time>motion[0].time&&motion.every(q=>q.mode==='running'));
  }
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,variant+'-materials.json'),JSON.stringify({textures,views,motion},null,2)+'\n');
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
