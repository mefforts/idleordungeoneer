// Run the normal title paint. The first tap uses the real entry handler,
// with the simulation frozen only for precise wave-boundary checks.
const {createRuntime}=require('./runtime.cjs');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function fixture(){
 let paints=0;
 const paint=renderDelve3D;
 renderDelve3D=(...args)=>{paints++;return paint(...args)};
 function state(){
  const c=D3_SCULPTURE_ASSETS;
  return {paints,loaded:['heroCombat','grove','understory','forest'].every(k=>c[k].state==='ready')&&D3_SCULPTURE_FLOORS.groveState==='ready',
   title:game.status==='ready',guardian:c.guardians.state,regent:c.regent.state,foundry:c.foundry.state,
   geometry:delve3D?.player?.userData.geometryTier,failed:!!delve3DFailed||!!delve3D?.sculptureFailed};
 }
 function freeze(){update=()=>{}}
 function milestone(){
  game.phase=0;game.phaseKills=1;game.manualPaused=true;
  render();
  return state();
 }
 function first(){
  nextPhase();
  game.manualPaused=true;refreshUI();render();
  return {type:delve3D?.actorMap.get(game.boss)?.userData.sculpture,boss:game.boss?.bossIndex};
 }
 window.__castEntry={state,freeze,milestone,first};
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert(src.includes(seam));
  rt.serveHTML(src.replace(seam,()=> '('+fixture.toString()+')();'+seam));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL,{timeout:120000});
  const call=k=>p.evaluate(k=>__castEntry[k](),k);
  await p.waitForFunction(()=>window.__castEntry?.state().loaded,null,{timeout:90000});
  const opening=await call('state');
  assert(opening.title&&opening.loaded&&!opening.failed,JSON.stringify(opening));
  assert.equal(opening.paints,0);
  for(const k of ['guardian','regent','foundry'])assert.equal(opening[k],'idle');
  await call('freeze');await p.tap('#introDelve');
  await p.waitForFunction(()=>__castEntry.state().geometry==='combat',null,{timeout:90000});
  const start=await call('state');assert(start.paints>0&&!start.failed);assert.equal(start.guardian,'idle');
  const progress=await call('milestone');assert.equal(progress.guardian,'loading');
  await p.waitForFunction(()=>__castEntry.state().guardian==='ready',null,{timeout:90000});
  assert.deepEqual(await call('first'),{type:'guardian',boss:0});
  const finish=await call('state');
  assert.equal(finish.regent,'idle');assert.equal(finish.foundry,'idle');assert.equal(finish.failed,false);
  assert.deepEqual(errors,[]);console.log('Title skipped all field draws. Region loaded independently and first guardian spawned with native geometry.');
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exit(1)});
