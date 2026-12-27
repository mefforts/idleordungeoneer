// Inspect the real gallery controls and skinned readback with the main game paused.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function controls(){
 window.__chamber={
  ready(){
   closeDrawer();hideOverlay();data=defaults();
   data.combatView3D=data.sculptureDetail=true;
   data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;
   normalizeProgression();normalizeZone();resetRun();game.scene='combat';
   game.status='running';game.menuPaused=game.manualPaused=true;game.enemies=[];
   setScene('combat',false);render();ensureCreatureCodexEntries();
  },
  find(id){
   if(codexSession)closeCodex();
   data.discovered[id]=true;showCodex(id);
   return !!$('codexInspectModel');
  },
  edge(){
   // Begin scrubbing when playback rounds to an endpoint. No input
   // event will arrive from a real range if its value does not change.
   const q=d3Bestiary,track=$('bestiaryInspectPhase');
   const result=[];
   for(const [key,value] of [['Home',0],['End',100],['touch',38]]){
    q.phase=value/100+(value===100?-.002:.002);
    track.value=value;d3BestiaryPlayback(q,true);
    track.dispatchEvent(key==='touch'
     ?new PointerEvent('pointerdown',{isPrimary:true,pointerType:'touch',button:0})
     :new KeyboardEvent('keydown',{key}));
    result.push([q.playing,q.phase]);
   }
   return result;
  },
  status(){
   const q=d3Bestiary;
   if(!q)return null;
   return {playing:q.playing,phase:q.phase,frame:q.poseKey,angle:q.angle,pose:q.pose,zoom:q.zoom,
    pending:!!q.raf,span:q.camera?.top,view:q.key,failed:!!(delve3DFailed||delve3D?.sculptureFailed)};
  },
  sample(){
   const c=$('bestiaryInspectCanvas'),w=c.width,h=c.height;
   const pixels=c.getContext('2d').getImageData(0,0,w,h).data;
   let x=w,r=-1,y=h,b=-1,hash=0;
   for(let i=0;i<pixels.length;i+=4){
    if(pixels[i+3]<56)continue;
    hash=(Math.imul(hash,31)+pixels[i]+7*pixels[i+1])>>>0;
    const u=i/4%w,v=Math.floor(i/4/w);
    x=Math.min(x,u);r=Math.max(r,u);y=Math.min(y,v);b=Math.max(b,v);
   }
   return {left:x/w,right:r/w,top:y/h,bottom:b/h,hash};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const src=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  assert.ok(src.includes(seam));
  rt.serveHTML(src.replace(seam,()=>'('+controls.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1,reducedMotion:'reduce'});
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(120000);
  await p.goto(rt.baseURL);await p.waitForSelector('#introDelve');
  await p.evaluate(()=>__chamber.ready());
  const state=()=>p.evaluate(()=>__chamber.status()),sample=()=>p.evaluate(()=>__chamber.sample());
  const settle=()=>p.waitForFunction(()=>{const q=__chamber.status();return !!q?.frame&&!q.pending});
  const ui=id=>p.locator('#bestiaryInspect'+id);
  for(const [id,width,height,region] of [
   ['creature_2_2',390,844,2],['boss_2_2',320,568,2],['creature_0_5',568,320,0],
   ['boss_1_2',844,390,1],['boss_3_2',1366,768,3]
  ]){
   await p.setViewportSize({width,height});
   assert.ok(await p.evaluate(i=>__chamber.find(i),id));
   await p.tap('#codexInspectModel');await settle();
   const init=await state();
   assert.ok(!init.failed&&!init.playing&&!init.zoom);
   assert.equal(await ui('').getAttribute('data-region'),String(region));
   const layout=await ui('').evaluate(d=>{
    const w=innerWidth,h=innerHeight,c=d.querySelector('.folio-stage');
    const violations=[...d.querySelectorAll('button,select,input')].filter(o=>{
     const b=o.getBoundingClientRect();
     return b.width<43.9||b.height<43.9||b.left<0||b.right>w+.1||b.top<0||b.bottom>h+.1;
    }).map(o=>o.id);
    return {violations,overflow:[d.scrollWidth-d.clientWidth,d.scrollHeight-d.clientHeight],
     painted:getComputedStyle(c).backgroundImage!=='none'};
   });
   await p.screenshot({path:path.join(rt.resultsDir,'chamber-'+id+'.png')});
   console.log(id,width,height,JSON.stringify(layout));
   assert.ok(layout.painted);assert.deepEqual(layout.violations,[]);assert.deepEqual(layout.overflow,[0,0]);
   const a=await sample();
   assert.ok(a.left>.01&&a.right<.99&&a.top>.01&&a.bottom<.99&&a.right-a.left>.32,JSON.stringify(a));
   if(id==='creature_2_2'){
    assert.ok(a.right-a.left>.58&&Math.abs(a.top+a.bottom-1)<.18,JSON.stringify(a));
    await ui('Canvas').focus();await p.keyboard.press('ArrowRight');await settle();
    assert.ok((await state()).angle>init.angle);assert.notEqual((await sample()).hash,a.hash);
    await ui('Left').tap();await settle();assert.ok(Math.abs((await state()).angle-init.angle)<.001);
    await ui('Pose').selectOption('attack');await settle();
    assert.equal((await state()).pose,'attack');
    const first=await state(),hash=(await sample()).hash;
    await ui('Play').tap();
    await p.waitForFunction(k=>{const q=__chamber.status();return q.playing&&q.frame!==k;},first.frame);
    assert.equal(await ui('Play').getAttribute('aria-label'),'Pause animation');
    assert.equal((await state()).span,first.span,'view should hold through a wingbeat');
    assert.notEqual((await sample()).hash,hash);
    await ui('Phase').focus();await p.keyboard.press('Home');await p.keyboard.press('ArrowRight');
    await settle();const paused=await state();
    assert.ok(!paused.playing);assert.equal(paused.phase,.01);assert.equal(await ui('Play').getAttribute('aria-pressed'),'false');
    await p.waitForTimeout(200);assert.deepEqual(await state(),paused);
    assert.deepEqual(await p.evaluate(()=>__chamber.edge()),[[false,0],[false,1],[false,.38]]);
    await settle();
    await ui('Zoom').tap();await settle();
    assert.ok((await state()).span<paused.span);
    await ui('Play').tap();await p.waitForFunction(()=>__chamber.status().playing);
    await ui('Play').tap();await settle();assert.ok(!(await state()).playing);
   }
   if(id==='boss_3_2')await ui('Play').tap();
   await p.keyboard.press('Escape');
   await p.waitForFunction(()=>!__chamber.status()&&document.activeElement?.id==='codexInspectModel');
  }
  assert.deepEqual(errors,[]);
  console.log('Five chamber layouts, paused entry, real clip, orbit, zoom, scrub, playback disposal and return focus passed.');
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
