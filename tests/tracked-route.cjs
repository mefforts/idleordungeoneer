/* Exercise the first refinement using actual workshop controls and phone input. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__routeCheck={
  state(){
   return {scene:game.scene,ore:data.ore,bars:data.bars,gold:data.gold,rank:data.styles.melee.weapon,goal:data.craftGoal,
    next:$('trackedNextStep').innerText,locked:!idleSlotsUnlocked()};
  },
  layout(side){
   data.hudLayout.side=side;applyHudLayout();resize();refreshUI();render();
  },
  step(seconds){for(let i=0;i<Math.round(seconds/.04);i++)update(.04);refreshUI();render();return this.state();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(html.includes(seam));rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.tap('#introDelve');
  const state=()=>p.evaluate(()=>__routeCheck.state()),snap=name=>p.screenshot({path:path.join(rt.resultsDir,'tracked-'+name+'.png')});
  async function reachable(loc){
   const box=await loc.evaluate(el=>{
    const {x,y,width,height}=el.getBoundingClientRect();
    return {x,y,width,height,hit:el.contains(document.elementFromPoint(x+width/2,y+height/2))};
   });
   const viewport=p.viewportSize();
   assert.ok(box.hit&&box.height>=43.9&&box.x>=0&&box.y>=0&&box.x+box.width<=viewport.width+1&&box.y+box.height<=viewport.height+1,loc+' '+JSON.stringify(box));
  }
  const key='upgrade:melee:weapon',pin=p.locator('article [data-track-goal="'+key+'"]').first();
  // Dismissing the optional first recipe leaves the regular bookmark route.
  await p.tap('#dismissFirstRefinement');await p.tap('#quickSkills');await p.tap('[data-workshop-view="equipment"]');
  await pin.evaluate(b=>b.closest('article').scrollIntoView({block:'center'}));await reachable(pin);
  assert.match(await pin.evaluate(el=>getComputedStyle(el,'::after').content),/Track/);
  await snap('refinement');
  await pin.tap();
  const next=p.locator('[data-preparation-next]').first();await reachable(next);
  assert.equal((await state()).goal,key);assert.equal(await pin.getAttribute('aria-pressed'),'true');
  await p.locator('.preparation-title .track-button').press('Enter');
  assert.ok(!(await state()).goal);await pin.press('Enter');
  assert.equal(await next.evaluate(el=>el===document.activeElement),true);
  await snap('recipe');await next.tap();
  assert.equal((await state()).scene,'mine');assert.match((await state()).next,/Mining.*8/);
  const collisions=[];
  for(const [width,height] of [[320,640],[390,844],[844,390],[1280,800]]){
   await p.setViewportSize({width,height});
   await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
   for(const side of ['left','right']){
    await p.evaluate(side=>__routeCheck.layout(side),side);
    const tag=width+'-'+side;
    await snap(tag);
    const issues=await p.evaluate(()=>{
     const selectors=['#trackedRecipe','#trackedNextStep','#idleWarning','.hud-resources','.hud-brand','#quickLocation','.hud-actions','#skillActionBar'];
     const bounds=selectors.map(q=>document.querySelector(q).getBoundingClientRect()),issues=[];
     for(let i=0;i<3;i++){
      const a=bounds[i];
      if(!a.width||!a.height||a.x<0||a.right>innerWidth+1)issues.push(selectors[i]+' hidden/clipped');
      for(let j=i+1;j<selectors.length;j++){
       const b=bounds[j],dx=Math.min(a.right,b.right)-Math.max(a.left,b.left),dy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
       if(dx>1&&dy>1)issues.push(selectors[i]+' overlaps '+selectors[j]+' by '+Math.round(dx)+'x'+Math.round(dy));
      }
     }
     return issues;
    });
    if(issues.length)collisions.push(tag+' '+issues);
    else {await reachable(p.locator('#trackedRecipe'));await reachable(p.locator('#trackedNextStep'));}
   }
  }
  assert.deepEqual(collisions,[]);
  await p.setViewportSize({width:390,height:844});await p.evaluate(()=>__routeCheck.layout('right'));
  // Tapping an active step observes exactly the usual work cooldown.
  await p.tap('#trackedNextStep');await p.tap('#trackedNextStep');
  assert.equal((await state()).ore,2);assert.match((await state()).next,/7 batches/);
  const client=await p.context().newCDPSession(p),touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  async function hold(seconds){
   const b=await p.locator('#skillHold').boundingBox();
   await touch('touchStart',[{id:1,x:b.x+b.width/2,y:b.y+b.height/2}]);
   const s=await p.evaluate(n=>__routeCheck.step(n),seconds);await touch('touchEnd',[]);return s;
  }
  const ore=await hold(17.4);
  assert.equal(ore.ore,16);assert.match(ore.next,/Smithing.*8/);
  await snap('ore');await p.tap('#trackedNextStep');
  assert.equal((await state()).scene,'forge');
  const bars=await hold(20);
  assert.equal(bars.ore,0);assert.equal(bars.bars,8);assert.match(bars.next,/Return to refinement/);
  await snap('bars');await p.tap('#trackedNextStep');
  const upgrade=p.locator('[data-style-upgrade="melee:weapon"]').first();
  await reachable(upgrade);await snap('ready');await upgrade.tap();
  const done=await state();assert.equal(done.rank,1);assert.equal(done.bars,0);assert.equal(done.gold,27);assert.ok(!done.goal);
  await p.tap('#drawerClose');await p.evaluate(()=>__routeCheck.step(.2));
  assert.ok(await p.locator('#trackedRecipe').isHidden()&&await p.locator('#trackedNextStep').isHidden());
  assert.ok(await p.locator('#idleWarning').isVisible());
  assert.deepEqual(errors,[]);
  console.log('Eight tracked-route layouts, visible bookmarks, active work cadence and real first refinement passed.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
