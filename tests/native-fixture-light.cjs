const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realRender=render,ids=[null,['foundry'],['landmarks','cryptCreatures'],['rift']],names=['weathered_shrine','iron_furnace','votive_candles','crystal_pinnacle'],index=[1,0,9,0];
 window.__fixtureBounce={
  seed(kind){render=realRender;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(kind,sampleFloorStage(kind,2));data.cleared=data.floor-1;data.combatView3D=data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;data.combatFraming='cinematic';normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.frame=4.2;game.camX=game.camY=0;game.player.x=0;game.player.y=16;game.player.invuln=0;game.enemies=[];setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();},
  ready(kind){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&(kind===0?D3_SCULPTURE_ASSETS.grove.state==='ready':ids[kind].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready'))&&D3_SCULPTURE_FLOORS[['groveState','foundryState','state','riftState'][kind]]==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  capture(kind,pan=0){
   render=realRender;delveCameraState=null;
   const props=worldScenery(kind,0,0,2200,2200).filter(o=>!o.decal&&o.index===index[kind]).sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y)),o=props[0];
   if(!o)throw Error('Original luminous source not found');
   game.player.x=game.camX=(o?.x||0)+72+pan;game.player.y=(o?.y||0)+16;game.camY=game.player.y-13;
   realRender();render=()=>{};const d=delve3D,u=d.groundUniforms,g=kind===1?d.foundryLamps:kind===2?d.cryptLamps:kind===3?d.riftLamps:d.groveLamps,m=o?[...d.propMap.values()].find(m=>m.userData.sculptureLandmark===names[kind]&&Math.abs(m.position.x-o.x)<.01&&Math.abs(m.position.z-o.y*DELVE_3D_Z)<.01):null;
   const lights=(g?.visible?g.children:[]).filter(l=>l.intensity>0&&l.userData.authoredEmitter).map(l=>({position:l.position.toArray(),intensity:l.intensity,distance:l.distance,color:l.color.toArray()}));
   const slots=u.fixtureCount?.value??0,lamps=u.fixtureLamps?.value.slice(0,slots).map(q=>q.toArray())||[],tints=u.fixtureTints?.value.slice(0,slots).map(q=>q.toArray())||[];
   const count=d.scene.children.length;if(typeof d3UpdateFixtureBounce==='function'){d3UpdateFixtureBounce(d,kind,true);d3UpdateFixtureBounce(d,kind,true);}
   return {kind,name:m?.userData?.sculptureLandmark||null,source:o?[o.x,o.y,o.s]:null,world:[game.player.x,game.player.y],foot:[d.player.position.x,d.player.position.z],expected:[game.player.x,(game.player.y+13)*DELVE_3D_Z],lights,slots,lamps,tints,sceneNodesStable:count===d.scene.children.length,calls:d.renderer.info.render.calls,tris:d.renderer.info.render.triangles,renderMode:d.renderer.domElement.classList.contains('hidden')?'2d':'3d'};
  }
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const raw=fs.readFileSync(process.env.FIXTURE_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(seam).length,2);rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__fixtureBounce&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});const call=(name,...args)=>p.evaluate(({name,args})=>__fixtureBounce[name](...args),{name,args}),variant=process.env.FIXTURE_REVIEW_VARIANT||'after',reports=[];
 function check(q){assert.equal(q.renderMode,'3d');assert.deepEqual(q.foot,q.expected);assert(q.calls<1100&&q.sceneNodesStable);if(variant!=='before'){assert.equal(q.slots,q.lights.length);assert(q.slots<=3);for(let i=0;i<q.slots;i++){const l=q.lights[i],v=q.lamps[i],c=q.tints[i];assert(Math.abs(v[0]-l.position[0])<.001&&Math.abs(v[1]-l.position[2])<.001&&Math.abs(v[2]-Math.max(4,l.position[1]))<.001&&v[3]>l.distance);assert(c.every(Number.isFinite)&&c.some(v=>v>.20));}}}
 for(const k of [1,2,3,0]){
  await call('seed',k);await p.waitForFunction(k=>__fixtureBounce.ready(k),k,{timeout:120000});const near=await call('capture',k,0);check(near);if(k||variant!=='before'){assert.equal(near.name,['weathered_shrine','iron_furnace','votive_candles','crystal_pinnacle'][k]);assert(near.lights.length>0,JSON.stringify(near));if(process.env.FIXTURE_REVIEW==='1')await p.screenshot({path:rt.resultsDir+'/'+variant+'-'+k+'-bounce.jpg',type:'jpeg',quality:94});}
  const pan=await call('capture',k,72);check(pan);assert.deepEqual(pan.source,near.source);if(k===0&&variant!=='before')assert.ok(near.slots>0);
  reports.push({near,pan});console.log('ORIGINAL FIXTURE LIGHT',variant,k,JSON.stringify({near,pan}));
 }
 assert.deepEqual(errors,[]);fs.writeFileSync(path.join(rt.resultsDir,variant+'-fixture-light.json'),JSON.stringify(reports,null,2));
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
