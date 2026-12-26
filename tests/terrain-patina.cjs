const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const original=render;
 window.__terrainPatina={
  seed(kind){render=original;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(kind,sampleFloorStage(kind,2));data.cleared=data.floor-1;data.combatView3D=data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;data.combatFraming='tactical';normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.frame=4.2;game.camX=0;game.camY=0;game.player.x=0;game.player.y=16;game.player.invuln=0;game.enemies=[];setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();},
  ready(kind){const ids=[['grove','understory'],['foundry'],['landmarks','cryptCreatures'],['rift']][kind];return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&ids.every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&D3_SCULPTURE_FLOORS[['groveState','foundryState','state','riftState'][kind]]==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  capture(kind,local=false,pan=0){
   render=original;
   if(local){const seed=zoneNumber()*17+zoneStage()*41,stage=zoneVisualBand(),frames=environmentGroundFrames(kind,stage,seed,0,0,1200,1200);
    const f=frames.find(q=>Math.abs(Math.sin(q.rot))>.8)||frames[0];
    if(f){game.player.x=game.camX=f.cx+pan;game.player.y=game.camY=f.cy+pan*.57;}
   }
   original();render=()=>{};const d=delve3D,u=d.groundUniforms;
   return {kind,view:d.view,calls:d.renderer.info.render.calls,tris:d.renderer.info.render.triangles,quality:d.gpuQuality,programs:d.renderer.info.programs?.length,world:[game.player.x,game.player.y],frames:u.siteFrames.value.slice(0,u.siteCount.value).map(a=>a.toArray()),count:u.siteCount.value,renderMode:d.renderer.domElement.classList.contains('hidden')?'2d':'3d'};
  }
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const text=fs.readFileSync(process.env.TERRAIN_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(text.split(seam).length,2);rt.serveHTML(text.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|GL_INVALID|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__terrainPatina&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__terrainPatina[name](...args),{name,args}),out=process.env.TERRAIN_REVIEW_DIR||rt.resultsDir,variant=process.env.TERRAIN_REVIEW_VARIANT||'after',stats=[];
 for(let k=0;k<4;k++){
  await call('seed',k);await p.waitForFunction(k=>__terrainPatina.ready(k),k,{timeout:120000});await p.waitForTimeout(1200);
  const a=await call('capture',k,false);assert.equal(a.renderMode,'3d');assert(a.calls<1100);await p.waitForTimeout(200);await p.screenshot({path:out+'/'+variant+'-'+k+'-open.png'});
  const b=await call('capture',k,true);assert.equal(b.renderMode,'3d');assert(b.count<=4&&b.count>0);await p.waitForTimeout(200);await p.screenshot({path:out+'/'+variant+'-'+k+'-site.png'});
  if(k===2){assert(b.frames.some(f=>Math.abs(f[3])>.8),'Use actual rotated Crypt chapel');const m=await call('capture',k,true,21);assert.deepEqual(m.world,[b.world[0]+21,b.world[1]+21*.57]);assert(b.frames.some(f=>m.frames.some(q=>JSON.stringify(q)===JSON.stringify(f))));}
  stats.push({open:a,site:b});console.log('TERRAIN PATINA',variant,k,JSON.stringify({open:a,site:b})); 
 }
 assert.deepEqual(errors,[]);
 fs.writeFileSync(out+'/'+variant+'-stats.json',JSON.stringify(stats,null,2));
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
