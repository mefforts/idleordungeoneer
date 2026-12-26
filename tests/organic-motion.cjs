/* Real native rigs and simulation-independent motion checks at phone viewport. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){window.__organicMotion={
 async setup(){
  closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.reducedMotion=false;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=false;game.manualPaused=false;game.enemies=[];setScene('combat',false);render();
  await Promise.all(['forest','cryptCreatures','guardians','regent'].map(k=>d3SculptureRequest(k)));
  return ['forest','cryptCreatures','guardians','regent'].map(k=>D3_SCULPTURE_ASSETS[k].state);
 },
 check(){
  const test=(kind,model,e)=>{
   const u=model.userData,states=[],source=JSON.stringify(e);
   const run=(t,x,cast=null,hit=0,reduce=false,paused=false)=>{
    data.reducedMotion=reduce;game.menuPaused=paused;game.frame=t;e.x=x;e.cast=cast;e.hitPose=hit;
    const before=JSON.stringify(e);d3SculpturePosition(model,e,false);model.updateMatrixWorld(true);
    if(JSON.stringify(e)!==before)throw Error('presentation modified encounter');
    const bones=[];u.rig.traverse(o=>{if(o.isBone)bones.push(...o.quaternion.toArray());if(o.isSkinnedMesh){o.skeleton.update();const v=o.getVertexPosition(Math.floor(o.geometry.attributes.position.count/2),new THREE.Vector3());if(!v.toArray().every(Number.isFinite))throw Error('non-finite pose');}});
    const out={motion:u.animation,gait:u.gait?{phase:u.gait.phase,speed:u.gait.speed,moving:u.gait.moving}:null,weights:[...(u.motionWeights?.values()||[])],turn:u.body.rotation.y,impact:u.body.rotation.z,bones};
    states.push(out);return out;
   };
   const first=run(1,70),walk=run(1.08,76),steady=run(1.16,82),repeat=run(1.16,82);
   let blocked;for(let i=1;i<=8;i++)blocked=run(1.16+i*.08,82);
   const strike=run(1.88,82,{windup:.70,total:1}),nearEnd=run(1.96,82,{windup:.08,total:1});
   const impact=run(2.04,82,null,.12),calm=run(2.12,82,null,0);
   const rest=run(2.20,82,null,0,true),rest2=run(2.45,82,null,0,true);
   const reset=run(1.0,40,null,0,false);
   const summary={kind,first:first.motion,walk:walk.motion,steady:steady.motion,walkPhase:walk.gait?.phase,steadyPhase:steady.gait?.phase,
    repeatPhase:repeat.gait?.phase,blocked:blocked.motion,blockedMoving:blocked.gait?.moving,blockedPhase:blocked.gait?.phase,
    strike:strike.motion,nearEnd:nearEnd.motion,strikeWeights:strike.weights,impact:Math.abs(impact.impact),calm:Math.abs(calm.impact),
    stableReduced:JSON.stringify(rest.bones)===JSON.stringify(rest2.bones),reset:reset.motion,finite:states.every(s=>Number.isFinite(s.turn)&&s.weights.every(Number.isFinite))};
   d3SculptureDispose(model);data.reducedMotion=false;return summary;
  };
  game.player.x=0;game.player.y=0;game.enemies=[];delve3D.gpuQuality=2;
  let e={x:70,y:-70,rad:13,boss:false,visualType:0,biome:0,wobble:.1,stagger:0,contact:0,cast:null,hitPose:0,hp:100};
  const forest=test('forest',d3SculptureForest(e),e);
  e={...e,x:70,biome:2,visualType:0};const crypt=test('crypt',d3SculptureCryptCreature(e),e);
  e={...e,x:70,biome:0,boss:true,bossIndex:1,rad:40};const guardian=test('guardian',d3SculptureGuardian(e),e);
  e={...e,x:70,biome:2,boss:true,bossIndex:2,rad:40};const regent=test('regent',d3SculptureActor('regent'),e);
  return {forest,crypt,guardian,regent};
 }
};}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 rt.serveHTML(html);const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');assert.deepEqual(await p.evaluate(()=>__organicMotion.setup()),['ready','ready','ready','ready']);
 const r=await p.evaluate(()=>__organicMotion.check());
 for(const name of ['forest','crypt','guardian']){
  const a=r[name];assert.equal(a.first,'idle',JSON.stringify(a));assert.equal(a.walk,'travel');assert.equal(a.steady,'travel');assert.ok(a.steadyPhase>a.walkPhase);assert.equal(a.repeatPhase,a.steadyPhase);
  assert.equal(a.blocked,'idle',JSON.stringify(a));assert.equal(a.blockedMoving,false);assert.equal(a.blockedPhase,a.steadyPhase);
  assert.equal(a.strike,name==='guardian'?'invocation':'attack');assert.equal(a.nearEnd,a.strike);
  assert.ok(a.strikeWeights.length>=2,JSON.stringify(a));assert.ok(a.impact>0&&a.calm===0);assert.ok(a.stableReduced&&a.finite);
  assert.equal(a.reset,'idle');
 }
 assert.equal(r.regent.strike,'invocation');assert.ok(r.regent.stableReduced&&r.regent.finite);
 assert.deepEqual(errors,[]);console.log('Actual native walk cadence, stops, cast transition, hit response, rewind, reduced motion, independent game data',JSON.stringify(r));
}finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
