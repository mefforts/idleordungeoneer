// The space between the two groups of field controls is part of the arena.
// Check real hit tests, the saved order, and a drag that starts on that edge.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=704;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 window.__fieldPins=({side,mode,inset})=>{
  seed=704;
  for(const [i,key] of ['top','bottom'].entries()){
   document.documentElement.style.setProperty('--fixture-'+key,inset[i]+'px');
  }
  const boss=mode==='cast';
  closeSpeedChoices();closeDrawer(false);hideOverlay(true);data=defaults();
  Object.assign(data,{combatView3D:false,sculptureDetail:false,tutorialSeen:true,onboardingDone:true,
   masteryIntroSeen:true,firstWeaponCrafted:mode!=='entry',skillsNudgeSeen:true,autoBattle:mode==='auto'});
  normalizeProgression();normalizeZone();ensureJobs();resetRun();tourIndex=-1;
  Object.assign(game,{scene:'combat',status:'running',manualPaused:mode==='paused',menuPaused:false,
   keys:{},phase:boss?1:0,phaseTime:1,phaseTarget:boss?1:11,phaseKills:0,frame:1.42,shake:0});
  data.hudLayout.side=side;
  if(boss){
   data.hudLayout.order=['speed','settings','gear','shop','delve','skills','pause'];
   data.unlockedWeapons=['sword','bow'];data.weaponType='bow';data.arrows=200;
   game.player.y=62;
   const enemy=spawnEnemy(true,0);
   Object.assign(enemy,{x:0,y:-46,boss:true,elite:false,biome:0,bossIndex:0,name:biome().boss[0],
    hp:1000,maxHp:1000,speed:0,cast:null,contact:0,stagger:0,phaseQueue:['cleave']});
   game.boss=enemy;
   if(!beginBossCast(enemy))throw Error('No boss cast');
   enemy.cast.windup=enemy.cast.total*.37;
  }
  setScene('combat',false);applyHudLayout();resize();refreshUI();render();
  $('toastStack').replaceChildren();
  const pins=data.hudLayout.order.map(key=>$(key==='speed'?'speedToggle':ARENA_PINS.find(p=>p.id===key).element));
  const rail=document.querySelector('.hud-actions.icon-rail'),boxes=pins.map(el=>el.getBoundingClientRect());
  const issues=[],visible=el=>el&&el.getClientRects().length;
  if(!visible($('parryButton'))||!visible($('dashButton')))issues.push('missing actions');
  if(boss&&(!visible($('bossCast'))||!visible($('ammoNotice'))))issues.push('missing cast or ammo');
  if(mode==='entry'&&!visible($('firstWeaponHint')))issues.push('missing upgrade hint');
  if(mode==='auto'&&$('autoBattleToggle').getAttribute('aria-pressed')!=='true')issues.push('auto disabled');
  if(mode==='paused'&&!$('quickPause').classList.contains('paused'))issues.push('not paused');
  const protectedControls=['bossHud','autoBattleControls','dashButton','parryButton','zoneCurrencyHud',
   'ammoNotice','hudWeapon','hudEssence','firstWeaponHint','dismissFirstRefinement'].map(id=>$(id)).filter(visible);
  const overlap=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;
  const spaces=[],wrapped=innerHeight<=712;
  if(boss){
   const hud=$('bossHud').getBoundingClientRect();
   const stops=[document.querySelector('.meters'),$('hudWeapon'),$('hudEssence')];
   if(hud.top<inset[0]||hud.bottom>inset[0]+64||stops.some(el=>overlap(hud,el.getBoundingClientRect())))issues.push('boss plate overlaps resources '+hud.bottom);
  }
  for(const [i,el] of pins.entries()){
   const b=boxes[i],label=el.querySelector('.nav-arc text');
   if(b.width<44||b.height<44||b.top<inset[0]||b.bottom>innerHeight-inset[1]||b.left<0||b.right>innerWidth)issues.push(el.id+' target');
   const edge=wrapped&&[3,5].includes(i)?72:20;
   if(side==='left'?b.left>edge:b.right<innerWidth-edge)issues.push(el.id+' edge');
   if(!label||!visible(label.closest('svg'))||!label.textContent||parseFloat(getComputedStyle(label).fontSize)<10)issues.push(el.id+' label');
   for(const [u,v] of [[.5,.5],[.15,.5],[.85,.5],[.5,.15],[.5,.85]]){
    const hit=document.elementFromPoint(b.x+b.width*u,b.y+b.height*v);
    if(!el.contains(hit))issues.push(el.id+' blocked by '+(hit?.id||hit?.tagName));
   }
   for(const other of protectedControls)if(overlap(b,other.getBoundingClientRect()))issues.push(el.id+' on '+other.id);
   if(wrapped&&[4,6].includes(i)){
    const q=boxes[i-1];
    if(Math.abs(q.top-b.top)>.5||(side==='left'?q.left-b.right:b.left-q.right)<7)issues.push('folded row spacing');
   }else if(i)spaces.push(b.top-boxes[i-1].bottom);
  }
  if(Math.min(...spaces)<3.9)issues.push('pin order or spacing');
  const split=spaces.indexOf(Math.max(...spaces)),a=boxes[split].bottom,b=boxes[split+1].top;
  if(!(a<innerHeight/2&&b>innerHeight/2))issues.push('midpoint covered');
  const r=rail.getBoundingClientRect();
  // The short layout must leave its inner column clear above the bottom two rows.
  if(wrapped){
   const hit=document.elementFromPoint(side==='left'?r.right-16:r.left+16,boxes[0].y+20);
   if(hit!==canvas&&!protectedControls.some(el=>el.contains(hit)))issues.push('inner corner blocked by '+(hit?.id||hit?.tagName));
  }
  for(const x of [r.left+5,r.left+r.width/2,r.right-5])for(const y of [a+9,(a+b)/2,innerHeight/2,b-9]){
   if(document.elementFromPoint(x,y)!==canvas)issues.push('dead arena at '+Math.round(x)+','+Math.round(y));
  }
  return {issues,split:split+1,top:a,bottom:b,x:r.left+r.width/2,y:innerHeight/2};
 };
 window.__pinGesture=()=>({touch:!!arenaTouch,x:game.joystick.x});
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  assert.equal(raw.split(seam).length,2);
  // Substitute just the two platform measurements in the actual stylesheet.
  rt.serveHTML(raw.replace(/<style id="gameStyles">[\s\S]*?<\/style>/,css=>
   css.replace(/env\(safe-area-inset-(top|bottom)(?:,\s*0px)?\)/g,(s,edge)=>'var(--fixture-'+edge+','+s+')')
  ).replace(seam,()=>'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const client=await p.context().newCDPSession(p);
  const touch=(type,touchPoints)=>client.send('Input.dispatchTouchEvent',{type,touchPoints});
  let count=0;const problems=[];
  for(const [width,height,minGap,inset=[0,0]] of [
   [320,640,178],[375,667,207],[390,712,247],[390,713,140],[360,740,100,[59,34]],[390,760,200],[390,761,168],
   [390,789,190],[390,790,190],[390,844,245],[390,844,160,[59,34]],[430,932,240,[59,34]]
  ]){
   await p.setViewportSize({width,height});
   for(const side of ['right','left'])for(const mode of ['entry','auto','paused','cast']){
    const q=await p.evaluate(o=>__fieldPins(o),{side,mode,inset});
    const name=[width,height,...inset,side,mode].join('-');
    const review=[640,844].includes(height)&&!inset[0]&&['entry','cast'].includes(mode);
    if(review||q.issues.length)await p.screenshot({path:path.join(rt.resultsDir,'field-aperture-'+name+'.jpg'),quality:94,animations:'disabled'});
    if(q.issues.length){problems.push([name,q.issues]);continue;}
    assert.equal(q.split,height<790?3:2,name+' split');
    assert(q.bottom-q.top>=minGap,name+' narrow opening '+(q.bottom-q.top));
    if(review){
     if(mode==='entry'){
      const dir=side==='right'?-1:1;
      await touch('touchStart',[{x:q.x,y:q.y,id:1}]);
      await touch('touchMove',[{x:q.x+dir*39,y:q.y,id:1}]);
      await p.waitForFunction(d=>__pinGesture().touch&&__pinGesture().x*d>.8,dir,{timeout:3000});
      await touch('touchEnd',[]);
      await p.waitForFunction(()=>!__pinGesture().touch&&!__pinGesture().x,null,{timeout:3000});
     }
     // The speed sheet must remain interactive at either end of the column.
     await p.tap('#speedToggle');await p.waitForSelector('#speedOptions:not(.hidden)',{timeout:3000});
     assert(await p.locator('#speedOptions').evaluate(el=>{
      const b=el.getBoundingClientRect();
      for(const y of [b.top+14,b.bottom-14])for(const x of [b.left+14,b.right-14]){
       if(!el.contains(document.elementFromPoint(x,y)))return false;
      }
      return true;
     }),name+' speed sheet blocked');
     await p.keyboard.press('Escape');
     assert.equal(await p.evaluate(()=>document.activeElement.id),'speedToggle');
    }
    count++;
   }
  }
  assert.deepEqual(errors,[]);assert.deepEqual(problems,[]);assert.equal(count,96);
  console.log(count,'open field layouts, both drag directions and both speed positions passed');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
