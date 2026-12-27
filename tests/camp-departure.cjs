// Opening Skills suspends a wave. The first explicit Delve action starts it
// without requiring an additional Play tap. An ordinary manual pause lasts.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function testHooks(){
 window.__campReturn={
  read:()=>({scene:game.scene,status:game.status,manual:game.manualPaused,menu:game.menuPaused,
   parked:game.campEntryPause,phase:game.phase,frame:game.frame,hp:game.player.hp}),
  visit:()=>setScene('mine',false)
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync('index.html','utf8'),start='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(start).length,2);
  rt.serveHTML(raw.replace(start,()=> '('+testHooks.toString()+')();'+start));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introSkills',{timeout:90000});
  const read=()=>p.evaluate(()=>__campReturn.read());
  const camp=await read();assert.notEqual(camp.scene,'combat');assert(camp.manual&&camp.menu&&camp.parked);
  await p.waitForTimeout(250);assert.deepEqual(await read(),camp);
  await p.tap('#delveNav');
  await p.waitForFunction(frame=>__campReturn.read().frame>frame,camp.frame);
  const field=await read();assert.equal(field.scene,'combat');assert.equal(field.status,'running');
  assert(!field.parked&&!field.manual&&!field.menu);assert.equal(field.phase,camp.phase);
  assert.equal(await p.locator('#quickPause').getAttribute('aria-pressed'),'false');
  await p.tap('#quickPause');const stopped=await read();assert(stopped.manual&&stopped.menu);
  await p.evaluate(()=>__campReturn.visit());await p.tap('#delveNav');await p.waitForTimeout(240);
  assert.deepEqual(await read(),stopped);
  await p.tap('#quickPause');await p.waitForFunction(t=>__campReturn.read().frame>t,stopped.frame);
  assert.deepEqual(errors,[]);
  console.log('Title to Skills to Delve preserves the wave, and explicit pauses survive subsequent visits.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
