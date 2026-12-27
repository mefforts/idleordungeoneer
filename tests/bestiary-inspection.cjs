const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),{createRuntime}=require('./runtime.cjs');
function fixture(){window.__bestiaryTest={
 setup(){closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.enemies=[];setScene('combat',false);render();ensureCreatureCodexEntries();return CODEX_ITEMS.filter(e=>d3BestiarySpec(e)).map(e=>({id:e.id,name:e.name,...d3BestiarySpec(e)}));},
 open(id,discovered){if(codexSession)closeCodex();data.discovered=data.discovered||{};data.discovered[id]=discovered;showCodex(id);return !!$('codexInspectModel');},
 state(){return {id:d3Bestiary?.actor?.userData.species||d3Bestiary?.actor?.userData.sculpture,pose:d3Bestiary?.pose,phase:d3Bestiary?.phase,key:d3Bestiary?.key,target:!!d3Bestiary?.target,renderer:!!delve3D?.renderer,failed:!!delve3DFailed||!!delve3D?.sculptureFailed,open:!!$('bestiaryInspect')?.open,live:!!d3Bestiary};},
 encounter(){const e={biome:0,boss:false,elite:false,x:47,y:-90,wobble:.2};assignEnemyAppearance(e);return {key:'creature_0_'+e.visualType,known:!!data.discovered['creature_0_'+e.visualType],entries:CODEX_ITEMS.filter(x=>x.id.startsWith('creature_')).length,expected:ENVIRONMENT_ZONES.reduce((n,z)=>n+z.monsters.length,0)};},
 snapshot(){const c=$('bestiaryInspectCanvas'),g=c.getContext('2d'),p=g.getImageData(0,0,c.width,c.height).data;let opaque=0,weighted=0;for(let i=0;i<p.length;i+=4){if(p[i+3]>8)opaque++;weighted=(weighted+p[i]*31+p[i+1]*13+p[i+2]*7+p[i+3])>>>0;}return {opaque,total:c.width*c.height,weighted};},
 closeCodex(){closeCodex();render();return !!delve3D?.renderer&&!delve3DFailed&&!delve3D.sculptureFailed;}
};}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 rt.serveHTML(html);const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');
 const catalog=await p.evaluate(()=>__bestiaryTest.setup());assert.equal(catalog.length,36,JSON.stringify(catalog));const encountered=await p.evaluate(()=>__bestiaryTest.encounter());console.log('Encounter discovery',JSON.stringify(encountered));assert.equal(encountered.known,true,JSON.stringify(encountered));assert.ok(encountered.expected>=24,JSON.stringify(encountered));assert.equal(encountered.entries,encountered.expected,JSON.stringify(encountered));
 const ids=[catalog.find(e=>e.catalog==='guardians'&&e.index===1),catalog.find(e=>e.catalog==='forest'&&e.index===3),catalog.find(e=>e.catalog==='cryptCreatures'&&e.index===2),catalog.find(e=>e.catalog==='emberCreatures'&&e.index===4),catalog.find(e=>e.catalog==='riftCreatures'&&e.index===3),catalog.find(e=>e.catalog==='regent'),catalog.find(e=>e.catalog==='emberGuardians'&&e.index===2),catalog.find(e=>e.catalog==='cryptGuardians'&&e.index===0),catalog.find(e=>e.catalog==='riftGuardians'&&e.index===1)];assert.ok(ids.every(Boolean));
 assert.equal(await p.evaluate(id=>__bestiaryTest.open(id,false),ids[0].id),false,'undiscovered model leaked');
 for(const meta of ids){
  assert.equal(await p.evaluate(id=>__bestiaryTest.open(id,true),meta.id),true);
  await p.click('#codexInspectModel');
  await p.waitForFunction(()=>document.getElementById('bestiaryInspectCanvas')?.dataset.renderMode==='sculpture',null,{timeout:120000});
  const a=await p.evaluate(()=>__bestiaryTest.snapshot());assert.ok(a.opaque>a.total*.012,a);
  const state=await p.evaluate(()=>__bestiaryTest.state());assert.ok(state.target&&state.renderer&&state.open&&!state.failed);
  await p.screenshot({path:rt.resultsDir+'/bestiary-'+meta.catalog+'.png'});
  await p.click('#bestiaryInspectRight');await p.waitForFunction(k=>__bestiaryTest.state().key!==k,state.key);
  const b=await p.evaluate(()=>__bestiaryTest.snapshot());assert.notEqual(a.weighted,b.weighted,'rotation did not change image');
  const labels=await p.locator('#bestiaryInspectPose option').evaluateAll(a=>a.map(x=>x.value));
  assert.ok(labels.length>=3,labels);await p.selectOption('#bestiaryInspectPose',labels.find(x=>x!=='idle')||labels[0]);
  await p.waitForFunction(()=>__bestiaryTest.state().pose!=='idle');
  await p.click('#bestiaryInspectZoom');await p.waitForTimeout(200);
  await p.click('#bestiaryInspectClose');await p.waitForFunction(()=>!__bestiaryTest.state().open&&!__bestiaryTest.state().live);
 }
 assert.equal(await p.evaluate(()=>__bestiaryTest.closeCodex()),true);assert.deepEqual(errors,[]);console.log('Verified discovery for 36 native entries and inspected each family, including real orbit, clip poses, and context disposal',JSON.stringify(ids));
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
