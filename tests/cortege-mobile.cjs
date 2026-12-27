// node tests/cortege-mobile.cjs PRIOR.glb.gz [--all]
// Run after npm run build. The old catalog must use the same shared dictionary.
// Each pair uses the same game, camera and synthetic encounter state.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
function cryptFixture(){
 let seed=111,clock=0,tier=2;
 const zoom=delveCameraZoom;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 d3UpdateBudget=d=>{d.gpuQuality=tier;};
 delveCameraZoom=(w,h)=>zoom(w,h,clock);
 function boot(band){
  closeDrawer(false);hideOverlay(true);data=defaults();
  data.floor=floorAtZone(2,sampleFloorStage(2,band));data.cleared=data.floor-1;
  Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
   onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,
   firstMasteryTipSeen:true,combatLanguageTipSeen:true});
  normalizeProgression();normalizeZone();data.zone=emptyZone();resetRun();
  startFloor();clock=performance.now();delveCameraState=null;setScene('combat',false);
  $('toastStack').replaceChildren();d3SculptureRequest('cryptGuardians');refreshUI();render();
 }
 function ready(){
  return ['heroCombat','landmarks','cryptCreatures','cryptGuardians'].every(k=>d3SculptureReady(k))
   &&D3_SCULPTURE_FLOORS.state==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;
 }
 function pose(which,quality){
  tier=quality;seed=3277;resize();delveCameraState=null;game.frame=1.6;
  game.enemies=[];game.particles=[];game.hazards=[];game.floaters=[];game.boss=null;game.shake=0;
  Object.assign(game.joystick,{pointer:null,x:0,y:0});
  data.combatFraming=which==='wide'?'wide':'cinematic';
  const [px,py]=({keeper:[-22,214],knight:[10,228],crowd:[-3,236],wide:[0,184],
   candles:[-21,211],effigy:[23,230],arrival:[0,0]})[which];
  game.player.x=game.camX=px;game.player.y=game.camY=py;game.player.facing=-1;
  game.player.attackPose=game.player.hitPose=game.player.invuln=0;
  if(which==='crowd'){
   const mobs=[[0,-129],[-91,-76],[89,-54],[-78,35],[73,64],[14,112]];
   for(const [i,[x,y]] of mobs.entries()){
    const e=spawnEnemy();
    Object.assign(e,{biome:2,boss:false,elite:false,champion:false,bossElite:false,visualType:i,
     rad:13,x:px+x,y:py+y,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:.05,hitPose:0});
   }
  }else if(which==='keeper'||which==='knight'){
   const index=which==='knight'?1:0,warning=index?'ground':'beam',e=spawnEnemy(true,index);
   Object.assign(e,{x:px+13,y:py-109,boss:true,biome:2,bossIndex:index,
    name:index?'Spectral Knight':'Crypt Keeper',elite:false,hp:1000,maxHp:1000,speed:0,phaseQueue:[warning]});
   game.boss=e;
   if(!beginBossCast(e)||e.cast?.type!==warning)throw Error('Missing '+warning+' warning');
   e.cast.windup=e.cast.total*.35;
  }
  refreshUI();delve3D.staticTag='';render();
 }
 function shot(){
  const prevSeed=seed,d=delve3D,paint=paintThreatTelegraphs;
  let pixels;
  d.staticTag='';
  if(game.boss)paintThreatTelegraphs=()=>{
   // Sample the warning in its actual projected frame, including lift and
   // tactical framing. Restore the live layers before taking a screenshot.
   const w=canvas.width,h=canvas.height,bg=ctx.getImageData(0,0,w,h);
   ctx.save();ctx.resetTransform();ctx.clearRect(0,0,w,h);ctx.restore();
   paint();pixels=ctx.getImageData(0,0,w,h).data;
   ctx.putImageData(bg,0,0);paint();
  };
  try{render();}finally{paintThreatTelegraphs=paint;seed=prevSeed;}
  let ink=0,outline=2166136261;
  if(game.boss&&!pixels)throw Error('No warning layer');
  if(pixels)for(let i=3;i<pixels.length;i+=4){
   if(pixels[i]>128)ink++;
   outline=Math.imul(outline^pixels[i],16777619)>>>0;
  }
  const r=d.renderer,actors=[...d.actorMap.values()].map(o=>o.userData.species||'proxy');
  const sites=worldScenery(2,game.camX,game.camY,430,932).map(q=>[q.x,q.y,q.index,q.s,q.angle]);
  const gallery=D3_SCULPTURE_ASSETS.landmarks.modules;
  const names=['fallen_effigy','votive_candles'];
  const native=names.map(name=>gallery.get(name)?.object?.userData?.procession||0);
  const relics=[...d.propMap.values()].filter(o=>names.includes(o.userData.sculptureLandmark))
   .map(o=>[o.userData.sculptureLandmark,o.userData.lod]);
  return {native,relics,hero:d.player.userData.geometryTier,webgl:!r.domElement.classList.contains('hidden'),tier:d.gpuQuality,
   xy:[game.player.x,game.player.y],hp:game.player.hp,actors,sites,calls:r.info.render.calls,tris:r.info.render.triangles,
   warning:game.boss?.cast?.type||null,ink,outline};
 }
 window.__procession={boot,ready,pose,shot};
}

async function review(){
 const {createRuntime}=require('./runtime.cjs');
 const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
 assert.equal(html.split(seam).length,2);
 const fixture=html.replace(seam,'('+cryptFixture.toString()+')();resize();resetRun();refreshUI();intro();render();');
 const current=fs.readFileSync(path.join(__dirname,'../assets/sculpture/landmarks.glb.gz')).toString('base64');
 const prior=fs.readFileSync(process.argv[2]).toString('base64');
 assert.notEqual(prior,current);
 const anchor=fixture.indexOf(current);assert(anchor>0,'Rebuild the offline game first');
 const rt=await createRuntime(),errors=[],rows=[],before=new Map(),failures=[];
 const out=path.join(rt.resultsDir,'cortege');fs.mkdirSync(out,{recursive:true});
 const views=[[390,844,2]];
 if(process.argv.includes('--all'))views.push([320,640,0],[430,932,1]);
 const checked=(label,fn)=>{try{fn();}catch(e){failures.push(label+' '+e.message);}};
 try{
  for(const band of [2,3])for(const version of ['before','after']){
   rt.serveHTML(version==='after'?fixture:fixture.slice(0,anchor)+prior+fixture.slice(anchor+current.length));
   const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
   p.on('pageerror',e=>errors.push(e.message));
   p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
   await p.goto(rt.baseURL,{timeout:120000});
   await p.waitForSelector('#introDelve',{timeout:120000});
   await p.evaluate(b=>__procession.boot(b),band);
   await p.waitForFunction(()=>__procession.ready(),null,{timeout:150000});
   for(const [width,height,tier] of views){
    await p.setViewportSize({width,height});
    const states=band===2?['candles','keeper']:['effigy','knight'];
    if(width===390)states.push('wide','crowd');
    for(const state of states){
     await p.evaluate(([pose,q])=>__procession.pose(pose,q),[state,tier]);
     const q=await p.evaluate(()=>__procession.shot());
     const key=[width,band,state].join('-'),label=key+'-'+version;
     await p.screenshot({path:path.join(out,label+'.jpg'),type:'jpeg',quality:96,scale:'device'});
     assert.deepEqual(errors,[]);
     const {calls,tris,native,...stable}=q;
     if(version==='before')before.set(key,stable);
     console.log(label,calls,tris,JSON.stringify(q.relics),q.ink);
     rows.push({label,calls,tris,native,relics:q.relics,warning:q.warning,ink:q.ink});
     checked(label,()=>{
      assert(q.webgl&&q.hero==='combat'&&!q.actors.includes('proxy'));
      assert.equal(q.tier,tier);
      assert(q.native.every(n=>version==='after'?n>=50:n===0));
      assert(q.relics.some(([name])=>name===(band===2?'votive_candles':'fallen_effigy')));
      if(state==='crowd')assert.equal(q.actors.length,6);
      if(state==='keeper'||state==='knight'){
       assert(q.ink>250&&q.actors.includes(state==='keeper'?'crypt_keeper':'spectral_knight'));
       assert.equal(q.warning,state==='keeper'?'beam':'ground');
      }
      assert.deepEqual(stable,before.get(key),'play state, placement or warning changed');
     });
    }
   }
   await p.close();
  }
  fs.writeFileSync(path.join(out,'measurements.json'),JSON.stringify(rows,null,2)+'\n');
  assert.deepEqual(failures,[]);
 }finally{await rt.close();}
}
review().catch(e=>{console.error(e);process.exitCode=1;});
