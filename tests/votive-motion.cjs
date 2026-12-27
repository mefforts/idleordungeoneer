// Sample the shipped native brazier from the mobile camera. The body must
// stay in place as the spirit fire moves, including in the distant mesh.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function install(){
 window.__vigil={
  start(){
   closeDrawer(false);hideOverlay(true);data=defaults();
   data.floor=floorAtZone(2,sampleFloorStage(2,1));data.cleared=data.floor-1;
   Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',
     tutorialSeen:true,onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true});
   normalizeProgression();normalizeZone();data.zone=emptyZone();startFloor();
   game.enemies=[];game.shake=0;game.camX=game.camY=0;delveCameraState=null;
   setScene('combat',false);refreshUI();render();
  },
  ready(){return d3SculptureReady('landmarks')&&d3SculptureReady('heroCombat')&&!delve3DFailed;},
  assemble(){render();},
  sample(lod,still){
   data.reducedMotion=still;
   const d=delve3D,r=d.renderer;
   const o=[...d.propMap.values()].find(o=>o.visible&&o.userData.sculptureLandmark==='brazier');
   const s=new THREE.Scene(),native=o.children[0].clone(true),pivot=new THREE.Group();
   s.add(pivot);pivot.add(native);pivot.rotation.copy(o.rotation);pivot.scale.copy(o.scale);
   native.traverse(a=>{if(a.userData.sculpture_lod)a.visible=a.userData.sculpture_lod===lod;});
   for(const lamp of [d.hemi,d.sun,d.rim]){const l=lamp.clone();l.castShadow=false;s.add(l);}
   const w=192,h=256,H=o.userData.visualHeight*o.scale.y,a=.18*Math.PI;
   const cam=new THREE.OrthographicCamera(-H*.45,H*.45,H*.6,-H*.6,.5,3000);
   cam.position.set(0,H*.49+Math.sin(a)*900,Math.cos(a)*900);cam.lookAt(0,H*.49,0);
   const rt=new THREE.WebGLRenderTarget(w,h),prev=r.getRenderTarget();
   const draw=()=>{
    d3UpdateAtmosphere({air:null},w,h);
    const px=new Uint8Array(w*h*4);
    r.setRenderTarget(rt);r.render(s,cam);r.readRenderTargetPixels(rt,0,0,w,h,px);
    return px;
   };
   function compare(p,q){
    let count=0,first=h;
    for(let i=0;i<p.length;i+=4){
     if(Math.max(...[0,1,2].map(c=>Math.abs(p[i+c]-q[i+c])))<=3)continue;
     count++;first=Math.min(first,Math.floor(i/(4*w)));
    }
    return {count,first};
   }
   const old=game.menuPaused;
   try{
    game.runSeconds=.21;const one=draw();
    game.runSeconds=.69;const two=draw();
    game.menuPaused=true;update(.11);const paused=draw();
    return {lod,calls:r.info.render.calls,clock:D3_VIGIL_CLOCK.value,
      moving:compare(one,two),paused:compare(two,paused)};
   }finally{
    game.menuPaused=old;r.setRenderTarget(prev);rt.dispose();
   }
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(process.env.VIGIL_HTML||path.join(__dirname,'../index.html'),'utf8');
  const start='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(start).length,2);
  rt.serveHTML(raw.replace(start,'('+install.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true,reducedMotion:'no-preference'});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__vigil.start());
  await p.waitForFunction(()=>__vigil.ready(),null,{timeout:120000});
  await p.evaluate(()=>__vigil.assemble());
  for(const setting of ['on','game','system']){
   if(setting==='system'){
    await p.emulateMedia({reducedMotion:'reduce'});
    await p.waitForFunction(()=>matchMedia('(prefers-reduced-motion: reduce)').matches);
   }
   for(const lod of ['near','far']){
    const q=await p.evaluate(a=>__vigil.sample(...a),[lod,setting==='game']);
    console.log(setting,q);
    assert.deepEqual(errors,[]);assert.equal(q.calls,5);assert.equal(q.paused.count,0);
    assert.equal(q.clock,setting==='on'?.69:-1);
    if(setting==='on')assert(q.moving.count>=20&&q.moving.first>128,'only the flame should move');
    else assert.equal(q.moving.count,0);
   }
  }
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1);});
