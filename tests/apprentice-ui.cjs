// Touch the same work controls a new player sees. Keep the measured clock
// independent of the time needed to render real frames on software WebGL.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 window.camp={
  discard(){game.restoringSave=true;localStorage.removeItem(KEY)},
  state(){return {scene:game.scene,paused:game.manualPaused,ore:data.ore,logs:data.logs,bars:data.bars,gold:data.gold,ready:data.apprentice?.ready,
   rank:data.styles.melee.weapon,shift:data.apprentice?.shift,label:$('activeIdleButton').innerText,warning:$('idleWarning').innerText};},
  layout(side){data.hudLayout.side=side;applyHudLayout();resize();this.draw();},
  draw(){refreshUI();render();return this.state()},
  work(seconds){for(let i=0;i<Math.round(seconds/.04);i++)update(.04);return this.draw();},
  tick(ms){sessionStorage.clock=String(Date.now()+ms);settleIdleTime();return this.draw();}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(15000);
  await p.addInitScript(()=>{sessionStorage.clock=String(Date.now());Date.now=()=>Number(sessionStorage.clock)});
  await p.goto(rt.baseURL,{timeout:120000});
  const call=(key,...args)=>p.evaluate(([key,...args])=>camp[key](...args),[key,...args]);
  const button=p.locator('#activeIdleButton');
  async function shot(name){
   const st=await call('draw');
   if(process.env.CAPTURE){
    await p.waitForTimeout(600);await call('draw');await p.waitForTimeout(300);
    await p.screenshot({path:path.join(rt.resultsDir,'apprentice-'+name+'.jpg'),quality:93});
   }
   return st;
  }
  async function fits(){
   const result=await button.evaluate(e=>{
    const b=e.getBoundingClientRect();
    return {tap:e.contains(document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)),x:b.x,y:b.y,w:b.width,h:b.height,excess:e.scrollWidth-e.clientWidth,overflow:e.scrollHeight-e.clientHeight};
   });
   assert.ok(result.tap&&result.h>=43&&result.x>=0&&result.excess<=1&&result.overflow<=1,JSON.stringify(result));
  }
  await p.tap('#introSkills');const intro=await shot('intro');assert.equal(intro.scene,'mine');
  assert.ok(await button.isDisabled());assert.match(intro.warning,/Mine once for 4 idle batches/);
  await p.tap('#skillHold');let ready=await shot('ready');
  assert.equal(ready.ore,2);assert.match(ready.label,/Idle ×4/);assert.match(ready.warning,/8 Iron Ore.*39s/);
  for(const [width,height,side] of [[320,568,'left'],[760,360,'right'],[390,844,'right']]){
   await p.setViewportSize({width,height});await p.waitForTimeout(170);await call('layout',side);
   await shot('ready-'+width);await fits();
  }
  await p.tap('#quickSkills');await shot('choice');
  const card=p.locator('.work-card [data-idle-skill="mine"]').first();
  assert.match(await card.innerText(),/Idle ×4/);
  assert.ok(await card.evaluate(el=>el.scrollWidth<=el.clientWidth+1));
  await p.tap('#drawerClose');
  await button.tap();const running=await shot('running');assert.equal(running.shift.left,4);assert.equal(running.label,'Stop');
  await p.tap('#delveNav');
  if((await call('state')).paused)await p.tap('#quickPause');
  assert.equal((await call('tick',9600)).ore,4);
  const fight=await shot('delve');assert.equal(fight.scene,'combat');assert.equal(fight.shift.left,3);assert.match(fight.warning,/3 batches left/);
  await p.tap('#quickSkills');const stop=p.locator('[data-stop-idle="0"]');await stop.scrollIntoViewIfNeeded();
  await shot('roster');assert.match(await p.locator('#idleManager').innerText(),/3 batches left/);await stop.tap();
  assert.ok(!(await call('tick',999999)).shift);assert.equal((await call('state')).ore,4);
  await p.tap('[data-workshop-group="woodworking"]');await p.tap('[data-workshop-view="gather"]');
  await p.tap('[data-enter-activity="wood"]');assert.ok(await button.isDisabled());
  await p.tap('#skillHold');await shot('wood');await button.press('Enter');
  const wood=await call('tick',38400);assert.equal(wood.logs,10);assert.equal(wood.ore,4);assert.ok(!wood.shift);
  await call('discard');await p.reload({timeout:120000});
  await p.tap('#introSkills');await p.tap('#firstWeaponHint');await p.tap('.first-refinement-route');
  const b=await p.locator('#skillHold').boundingBox(),client=await p.context().newCDPSession(p);
  await client.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{id:1,x:b.x+b.width/2,y:b.y+b.height/2}]});
  await call('work',16.84);await client.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  await p.tap('#trackedNextStep');await p.tap('#skillHold');
  const forge=await shot('forge');assert.equal(forge.ore,14);assert.equal(forge.bars,1);assert.match(forge.label,/Idle ×7/);
  assert.match(forge.warning,/14 Iron Ore.*7 Iron Bars.*79s/);
  await button.tap();await p.tap('#delveNav');
  if((await call('state')).paused)await p.tap('#quickPause');
  await call('tick',78400);
  const earned=await shot('earned');assert.ok(!earned.shift);assert.equal(earned.ore,0);assert.equal(earned.bars,8);
  assert.equal(earned.gold,45);assert.equal(earned.rank,0);
  assert.deepEqual(errors,[]);console.log('Apprentice controls passed: touch, keyboard, mining, wood, stop, combat and seven tracked smelts.');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
