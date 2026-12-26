const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const original=render;
 window.__nativeProportions={
  seed(){render=original;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(0,sampleFloorStage(0,2));data.cleared=data.floor-1;data.combatView3D=data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;data.combatFraming='wide';normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.frame=4.2;game.camX=game.camY=0;game.player.x=0;game.player.y=16;game.player.invuln=0;game.enemies=[];setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();},
  ready(){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&D3_SCULPTURE_ASSETS.grove.state==='ready'&&D3_SCULPTURE_ASSETS.understory.state==='ready'&&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  probe(){
   const d=delve3D,ids=['ancient_oak','twisted_oak'];return ids.map(name=>{
    const index=Number(Object.keys(D3_SCULPTURE_LANDMARKS[0]).find(i=>D3_SCULPTURE_LANDMARKS[0][i]===name)),o={index,x:0,y:0,s:1},m=d3SculptureScenery(0,o),u=m.userData,mod=D3_SCULPTURE_ASSETS.grove.modules.get(name),w=Math.max(u.visualWidth,u.visualDepth),height=u.visualHeight*Math.cos(DELVE_3D_ELEVATION);
    const crown={x:w*.34,y:-height*.76-13};let covered=d3SceneryOccludes(m,o,crown,[]);d3FadeScenery(m,covered);
    const crownOnly={covered,mode:u.occlusionMode||'legacy',canopyFaded:(u.faded||[]).filter(q=>q.canopy&&q.o.material===q.fade).length,contoursSolid:(u.faded||[]).filter(q=>!q.canopy&&q.o.material===q.original).length,coherent:(u.faded||[]).every(q=>q.fade.onBeforeCompile===q.original.onBeforeCompile&&q.fade.customProgramCacheKey()===q.original.customProgramCacheKey())};
    covered=d3SceneryOccludes(m,o,{x:0,y:-height*.30-13},[]);d3FadeScenery(m,covered);
    const trunk={covered,mode:u.occlusionMode||'legacy',allFaded:(u.faded||[]).every(q=>q.o.material===q.fade)};
    covered=d3SceneryOccludes(m,o,{x:10000,y:10000},[]);d3FadeScenery(m,covered);
    const clear={covered,allSolid:(u.faded||[]).every(q=>q.o.material===q.original)};
    return {name,visual:[u.visualWidth,u.visualHeight,u.visualDepth],collision:[u.width,u.height,u.depth],native:[mod.size.x,mod.size.y,mod.size.z],crownOnly,trunk,clear};
   });
  },
  capture(mode){
   render=original;data.combatFraming=mode;delveCameraState=null;
   if(!this.tree){
    const trees=[...delve3D.propMap.values()].filter(m=>/^(ancient_oak|twisted_oak)$/.test(m.userData.sculptureLandmark||'')).sort((a,b)=>Math.abs(a.position.x)+Math.abs(a.position.z)*.5-Math.abs(b.position.x)-Math.abs(b.position.z)*.5);
    if(trees.length){const t=trees[0];this.tree=[t.position.x,t.position.z/DELVE_3D_Z];}
    else{const seed=zoneNumber()*17+zoneStage()*41,stage=zoneVisualBand(),frame=environmentGroundFrames(0,stage,seed,0,0,1200,1200)[0];this.tree=[frame.cx-55,frame.cy];}
   }
   game.player.x=game.camX=this.tree[0]+77;game.player.y=this.tree[1]+10;game.camY=game.player.y-13;original();render=()=>{};
   const d=delve3D,u=delveCameraState;return {zoom:u.zoom,player:[game.player.x,game.player.y,game.player.hp],foot:[d.player.position.x,d.player.position.z],expected:[game.player.x,(game.player.y+13)*DELVE_3D_Z],tree:this.tree,view:[game.viewWidth,game.viewHeight],calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,renderMode:d.renderer.domElement.classList.contains('hidden')?'2d':'3d'};
  }
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const raw=fs.readFileSync(process.env.PROPORTION_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 assert.equal(raw.split(seam).length,2);rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|GL_INVALID|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__nativeProportions&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__nativeProportions[name](...args),{name,args}),variant=process.env.PROPORTION_REVIEW_VARIANT||'after';
 await call('seed');await p.waitForFunction(()=>__nativeProportions.ready(),null,{timeout:120000});
 const props=await call('probe');for(const q of props){
  assert.ok(q.clear.allSolid&&!q.clear.covered);
  if(variant!=='before'){
   assert.ok(q.visual[0]/q.visual[1]>=q.native[0]/q.native[1]*.899,JSON.stringify(q));
   assert.equal(q.crownOnly.mode,'canopy');assert.ok(q.crownOnly.canopyFaded>0&&q.crownOnly.contoursSolid>0&&q.crownOnly.coherent,JSON.stringify(q));
   assert.equal(q.trunk.mode,'all');assert.ok(q.trunk.allFaded);
  }
 }
 const wide=await call('capture','wide');assert.equal(wide.renderMode,'3d');assert.equal(wide.zoom,1);assert.deepEqual(wide.foot,wide.expected);await p.screenshot({path:rt.resultsDir+'/'+variant+'-wide.jpg',type:'jpeg',quality:94});
 const cine=await call('capture','cinematic');assert.equal(cine.renderMode,'3d');assert.deepEqual(cine.player,wide.player);assert.deepEqual(cine.foot,wide.foot);assert.deepEqual(cine.view,wide.view);assert.ok(cine.calls<1100);
 if(variant!=='before')assert.ok(cine.zoom>=1.79&&cine.zoom<=1.801,JSON.stringify(cine));await p.screenshot({path:rt.resultsDir+'/'+variant+'-cinematic.jpg',type:'jpeg',quality:94});
 await p.setViewportSize({width:320,height:720});await p.waitForTimeout(200);const small=await call('capture','cinematic');assert.deepEqual(small.foot,small.expected);await p.screenshot({path:rt.resultsDir+'/'+variant+'-cinematic-320.jpg',type:'jpeg',quality:93});
 assert.deepEqual(errors,[]);fs.writeFileSync(rt.resultsDir+'/'+variant+'-proportions.json',JSON.stringify({props,wide,cine,small},null,2));console.log('Actual original tree aspect, selective native canopy occlusion and closer cinematic portrait without changing simulation alignment',JSON.stringify({props,wide,cine,small}));
}finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
