const assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
(async()=>{const runtime=await createRuntime();const {browser:b,baseURL,resultsDir}=runtime;try{const seedPage=await b.newPage();await seedPage.goto(baseURL);const baseline=await seedPage.evaluate(()=>__deepwell.getState().data);baseline.styles=null;baseline.equipmentVersion=0;await seedPage.close();let results=[];
for(let i=0;i<4;i++){
 const c=await b.newContext({viewport:{width:1440,height:900}});const errors=[];await c.addInitScript(({d,i})=>{localStorage.setItem('deepwell-prototype-v1',JSON.stringify({...d,floor:[1,6,16,36][i],cleared:[0,5,15,35][i],armor:40,onboardingDone:true,tutorialSeen:true,savedAt:Date.now()}))},{d:baseline,i});const p=await c.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(baseURL);await p.click('#introDelve');await p.waitForTimeout(1000);
 const beforeMove=await p.evaluate(()=>__deepwell.getState().player.x);
 // The desktop WebGL fixture can take more than 400ms to render one frame
 // on software Chromium. Keep the actual movement threshold, not the
 // wall-clock frame-count assumption, and compare actual displacement.
 await p.keyboard.down('d');try{
  // Poll from the driver so the predicate does not compete for the same
  // page-side animation/timer callbacks as a software WebGL renderer.
  for(let attempt=0;attempt<24;attempt++){
   await p.waitForTimeout(450);
   if(await p.evaluate(x=>__deepwell.getState().player.x-x>20,beforeMove))break;
  }
 }finally{await p.keyboard.up('d');}
 const pos=await p.evaluate(()=>__deepwell.getState().player.x);assert.ok(pos-beforeMove>20,'Biome '+(i+1)+' manual movement '+(pos-beforeMove));await p.click('#quickGear');const paused=await p.evaluate(()=>__deepwell.getState());await p.waitForTimeout(2200);const pausedLater=await p.evaluate(()=>__deepwell.getState());assert.equal(paused.hp,pausedLater.hp);assert.equal(paused.phaseSpawned,pausedLater.phaseSpawned);assert.deepEqual(paused.player,pausedLater.player);await p.click('#drawerClose');await p.waitForTimeout(1200);await p.click('#quickPause');const stopped=await p.evaluate(()=>__deepwell.getState());await p.waitForTimeout(1000);assert.deepEqual((await p.evaluate(()=>__deepwell.getState())).player,stopped.player);await p.screenshot({path:resultsDir+'/polished-biome-'+i+'.png'});assert.deepEqual(errors,[]);results.push('Biome '+(i+1)+': movement, creatures, menu pause, manual pause verified');await c.close();
}
console.log(JSON.stringify(results,null,2));}finally{await runtime.close()}})().catch(e=>{console.error(e);process.exit(1)});
