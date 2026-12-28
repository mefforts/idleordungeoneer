const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const originalRender=render;
 window.__haze={
  show(kind){render=originalRender;if(delve3D)delve3D.gpuQuality=2;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(kind,sampleFloorStage(kind,2));data.cleared=data.floor-1;data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=data.skillsNudgeSeen=true;data.idleNoticeSlots=2;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.frame=4.2;game.camX=game.camY=0;game.player.x=0;game.player.y=30;game.enemies=[];setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();},
  restore(){render=originalRender;},
  readiness(kind){return {catalog:Object.fromEntries(Object.entries(D3_SCULPTURE_ASSETS).map(([k,v])=>[k,v.state])),floor:D3_SCULPTURE_FLOORS[['groveState','foundryState','state','riftState'][kind]],renderFailure:delve3DFailed,sculptureFailure:delve3D?.sculptureFailed,scene:game.scene,quality:delve3D?.gpuQuality};},
  ready(kind){const catalog=[['grove','understory'],['foundry'],['landmarks','cryptCreatures'],['rift']][kind];return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&catalog.every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&D3_SCULPTURE_FLOORS[['groveState','foundryState','state','riftState'][kind]]==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  state(){const d=delve3D,h=d.volumeHaze;return {kind:h?.userData.kind,visible:h?.visible,count:h?.count,keys:h?.userData.keys,world:h?.userData.world,depth:h?.material.depthTest,write:h?.material.depthWrite,geometry:h?.geometry.type,time:h?.material.uniforms.hazeTime.value,calls:d.renderer.info.render.calls,quality:d.gpuQuality,player:[game.player.x,game.player.y,game.player.hp],scene:game.scene,renderMode:d.renderer.domElement.classList.contains('hidden')?'2d':'3d'};},
  compare(kind){const d=delve3D;d.gpuQuality=2;originalRender();render=()=>{};d.renderer.shadowMap.needsUpdate=false;const before=this.render(kind,false);const after=this.render(kind,true);console.log('HAZE DRAW COUNTS',kind,before.calls,after.calls,after.count);return {before,after};},
  render(kind,enabled,quality=2){const d=delve3D;d.gpuQuality=quality;d3UpdateHazeVolumes(d,kind,zoneVisualBand(),game.viewWidth,game.viewHeight,enabled);d.renderer.info.reset();d.renderer.render(d.scene,d.camera);return this.state();},
  pan(kind){
   // Freeze the actors and compare only the shafts. One world unit per
   // pixel makes the matching camera translation an exact integer offset.
   const d=delve3D,r=d.renderer,prev=r.getRenderTarget(),scene=new THREE.Scene();
   const camera=d.camera.clone(),mesh=d.volumeHaze.clone(),w=512,h=768,shift=64;
   const target=new THREE.WebGLRenderTarget(w,h);
   scene.background=new THREE.Color(0);scene.add(mesh);
   Object.assign(camera,{left:-w/2,right:w/2,top:h/2,bottom:-h/2});
   camera.updateProjectionMatrix();
   function pixels(offset){
    const buf=new Uint8Array(w*h*4);
    camera.position.x=d.camera.position.x+offset;
    r.setRenderTarget(target);r.render(scene,camera);
    r.readRenderTargetPixels(target,0,0,w,h,buf);
    return buf;
   }
   try{
    const a=pixels(-shift/2),b=pixels(shift/2);
    let lit=0,error=0,changed=0;
    for(let y=0;y<h;y++)for(let x=0;x<w-shift;x++){
     const k=(y*w+x)*4;
     const i=a[k+shift*4],j=b[k];
     if(i<2&&j<2)continue;
     lit++;
     const diff=Math.abs(i-j);
     error+=diff;
     if(diff>1)changed++;
    }
    return {lit,mean:error/Math.max(1,lit),changed};
   }finally{r.setRenderTarget(prev);target.dispose();mesh.dispose();}
  },
  tip(kind){
   // At this crop the raised end is still in frame even though the
   // midpoint on the ground is well behind the camera's bottom edge.
   const {camX,camY}=game;
   try{
    game.camX=-125;game.camY=-385;
    return d3HazeCandidates(delve3D,kind,zoneVisualBand(),226,240).some(q=>q.key==='0:0:0');
   }finally{game.camX=camX;game.camY=camY;}
  },
  move(kind){game.camX=19;game.camY=14;originalRender();return this.state();},
  reduce(kind){const orig=reducedMotion;reducedMotion=()=>true;try{d3UpdateHazeVolumes(delve3D,kind,zoneVisualBand(),game.viewWidth,game.viewHeight,true);return this.state().time;}finally{reducedMotion=orig;}},
  resetCamera(){game.camX=game.camY=0;originalRender();}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(src.split(seam).length,2);rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.text().startsWith('HAZE DRAW COUNTS'))console.log(m.text());if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__haze&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__haze[name](...args),{name,args}),stats=[];
 for(let k=0;k<4;k++){
  console.log('HAZE BIOME',k);await call('show',k);try{await p.waitForFunction(k=>__haze.ready(k),k,{timeout:120000});}catch(e){console.error('HAZE READY FAILED',k,await call('readiness',k),errors);throw e;}
  const {before,after}=await call('compare',k);assert.equal(before.renderMode,'3d');
  if(k===0||k===2){await call('render',k,false);await p.screenshot({path:rt.resultsDir+'/haze-before-'+k+'.png'});await call('render',k,true);}
  assert.equal(after.kind,k);assert.ok(after.count<=3&&after.count>0,'Expected actual scene haze for biome '+k);
  assert.equal(after.depth,true);assert.equal(after.write,false);assert.equal(after.geometry,'CylinderGeometry');
  assert.deepEqual(after.player,before.player);assert.ok(after.calls-before.calls<=1&&after.calls-before.calls>=0,'Haze may add at most one draw: '+JSON.stringify({k,before:before.calls,after:after.calls,count:after.count}));
  await p.screenshot({path:rt.resultsDir+'/haze-after-'+k+'.png'});
  if(k===0||k===2){
   const pan=await call('pan',k);
   console.log('Frozen shaft pan',k,pan);
   assert.ok(pan.lit>1200&&pan.mean<.09&&pan.changed<pan.lit*.01,'Visible shaft changed brightness on pan');
   assert.ok(await call('tip',k),'Visible upper shaft was clipped by the ground cutoff');
  }
  if(k===0||k===2){const moved=await call('move',k),known=new Map(after.keys.map((x,i)=>[x,after.world[i]]));for(let i=0;i<moved.keys.length;i++)if(known.has(moved.keys[i]))assert.deepEqual(moved.world[i],known.get(moved.keys[i]));await call('resetCamera');}
  assert.equal(await call('reduce',k),0);const mid=await call('render',k,true,1);assert.ok(mid.count<=2);const low=await call('render',k,true,0);assert.equal(low.count,0);assert.equal(low.visible,false);stats.push({k,before:before.calls,after:after.calls,count:after.count});await call('restore');
 }
 assert.deepEqual(errors,[]);console.log('Actual world-anchored atmosphere volume pass, one draw max, quality budgets and reduced motion verified',stats);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
