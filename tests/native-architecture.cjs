const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realRender=render,landmarkKeys=['grove','foundry','landmarks','rift'],focal=[1,1,1,1];
 window.__nativeArchitecture={
  seed(kind){render=realRender;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(kind,sampleFloorStage(kind,2));data.cleared=data.floor-1;data.combatView3D=data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;data.combatFraming='cinematic';normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.frame=4.2;game.camX=game.camY=0;game.player.x=0;game.player.y=16;game.player.invuln=0;game.enemies=[];setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();},
  ready(kind){const ids=[['grove','understory'],['foundry'],['landmarks','cryptCreatures'],['rift']][kind];return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&ids.every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&D3_SCULPTURE_FLOORS[['groveState','foundryState','state','riftState'][kind]]==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  probe(kind){
   return Object.entries(D3_SCULPTURE_LANDMARKS[kind]).map(([i,name])=>{
    const o={index:Number(i),x:0,y:0,s:1,composition:true,angle:0},m=d3SculptureScenery(kind,o),u=m.userData,mod=D3_SCULPTURE_ASSETS[landmarkKeys[kind]].modules.get(name),w=u.visualWidth,h=u.visualHeight,d=u.visualDepth,
     native=[mod.size.x,mod.size.y,mod.size.z],visual=[w,h,d],error=Math.abs(Math.log((w/h)/(native[0]/native[1])))+Math.abs(Math.log((d/h)/(native[2]/native[1])));
    let mask=null;if(u.opticalArch&&typeof d3NativeArchMask==='function'){
     const q=d3NativeArchMask(m);if(q){
      const filled=q.depth.filter(Number.isFinite).length,h2=h*Math.cos(DELVE_3D_ELEVATION),width=Math.max(w,d);let occupied=0,open=0;
      for(let x=-width*.36;x<=width*.36;x+=8)for(let y=-h2+10;y<=-10;y+=8){const p={x,y:y-13};if(d3SceneryOccludes(m,o,p,[]))occupied++;else open++;}
      mask={cols:q.cols,rows:q.rows,filled,triangles:q.triangles,occupied,open,stable:q===d3NativeArchMask(m)};
     }
    }
    return {name,visual,native,collision:[u.width,u.height,u.depth],error,mask};
   });
  },
  capture(kind,site){
   render=realRender;data.combatFraming='cinematic';delveCameraState=null;
   let selected=null;if(site){
    const all=worldScenery(kind,0,0,2200,2200).filter(o=>!o.decal&&o.index===focal[kind]).sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y));
    selected=all[0];assertSite(selected);
    game.player.x=game.camX=selected.x+70;game.player.y=selected.y+4;game.camY=game.player.y-13;
   }else{game.player.x=game.camX=0;game.player.y=16;game.camY=0;}
   realRender();render=()=>{};const d=delve3D,model=selected?[...d.propMap.values()].find(m=>m.userData.sculptureLandmark===D3_SCULPTURE_LANDMARKS[kind][focal[kind]]&&Math.abs(m.position.x-selected.x)<.01&&Math.abs(m.position.z-selected.y*DELVE_3D_Z)<.01):null;
   return {kind,world:[game.player.x,game.player.y],selected:selected?[selected.x,selected.y,selected.s]:null,landmark:model?.userData?.sculptureLandmark||null,visual:model?[model.userData.visualWidth,model.userData.visualHeight,model.userData.visualDepth]:null,zoom:delveCameraState.zoom,foot:[d.player.position.x,d.player.position.z],expected:[game.player.x,(game.player.y+13)*DELVE_3D_Z],calls:d.renderer.info.render.calls,tris:d.renderer.info.render.triangles,mode:d.renderer.domElement.classList.contains('hidden')?'2d':'3d'};
  }
 };
 function assertSite(s){if(!s)throw Error('No authored focal site');}
}
(async()=>{const rt=await createRuntime(),errs=[];try{
 const raw=fs.readFileSync(process.env.ARCH_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(seam).length,2);rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errs.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__nativeArchitecture&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});const call=(name,...args)=>p.evaluate(({name,args})=>__nativeArchitecture[name](...args),{name,args}),variant=process.env.ARCH_REVIEW_VARIANT||'after',reports=[];
 for(let k=0;k<4;k++){
  await call('seed',k);await p.waitForFunction(k=>__nativeArchitecture.ready(k),k,{timeout:120000});const props=await call('probe',k);assert.equal(props.length,12);for(const x of props)assert(x.error>=0&&x.visual.every(v=>v>0)&&x.native.every(v=>v>0));
  if(variant!=='before'){
   const arches=props.filter(q=>['foundry_arch','arch','astral_gateway','crystal_arch'].includes(q.name));
   for(const q of arches)assert(q.mask&&q.mask.stable&&q.mask.occupied&&q.mask.open&&q.mask.filled>0&&q.mask.filled<q.mask.cols*q.mask.rows&&q.mask.triangles<=12500,JSON.stringify(q));
  }
  const open=await call('capture',k,false);assert.equal(open.mode,'3d');assert.deepEqual(open.foot,open.expected);assert(open.calls<1100);
  if(process.env.ARCH_REVIEW==='1')await p.screenshot({path:rt.resultsDir+'/'+variant+'-'+k+'-open.jpg',type:'jpeg',quality:94});
  const site=await call('capture',k,true);assert.equal(site.mode,'3d');assert.equal(site.landmark,['weathered_shrine','foundry_arch','arch','astral_gateway'][k]);assert.deepEqual(site.foot,site.expected);assert(site.calls<1100);
  if(process.env.ARCH_REVIEW==='1')await p.screenshot({path:rt.resultsDir+'/'+variant+'-'+k+'-site.jpg',type:'jpeg',quality:94});
  reports.push({kind:k,props,open,site});console.log('NATIVE ARCHITECTURE',variant,k,JSON.stringify({props,open,site}));
 }
 assert.deepEqual(errs,[]);fs.writeFileSync(path.join(rt.resultsDir,variant+'-architecture.json'),JSON.stringify(reports,null,2));
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
