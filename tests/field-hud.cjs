// The full game HUD including the currency and ammo row, the active equipment
// hint, a mirrored action rail and all seven default commands. Check real hit
// targets as well as layout boxes at a range of phone and tablet proportions.
const {createRuntime}=require('./runtime.cjs'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function fixture(){
 window.__fieldLayout=({key,side,advanced})=>{
  data=defaults();data.combatView3D=false;data.sculptureDetail=false;data.tutorialSeen=true;
  if(advanced){data.cleared=75;data.floor=76;data.gold=654132987;data.essence=47895423;}
  normalizeProgression();normalizeZone();resetRun();game.status='running';game.scene=key;
  closeDrawer(false);hideOverlay(true);setScene(key,false);data.hudLayout.side=side;applyHudLayout();
  game.scene=key;game.holdSkill=null;game.phase=0;game.phaseTarget=14;game.phaseKills=8;
  data.weaponType=advanced?'bow':'sword';
  $('toastStack').replaceChildren();refreshUI();render();
  const rows=[],issues=[];
  for(const el of document.querySelectorAll('.hud-actions.icon-rail button:not(#speedOptions *),#hudWeapon,#hudEssence,#firstWeaponHint,#zoneCurrencyHud,#dashButton,#parryButton,#autoBattleToggle,#combatViewToggle,#sculptureViewToggle,#skillHold,#skillCraft,#skillGather,#activeIdleButton')){
   if(!el.getClientRects().length)continue;
   const r=el.getBoundingClientRect();
   const hit=document.elementFromPoint(r.x+r.width*.5,r.y+r.height*.5);
   if(!el.disabled&&!el.contains(hit))issues.push(el.id+' center obscured by '+(hit?.id||hit?.className));
   if(r.left<-.5||r.top<-.5||r.right>innerWidth+.5||r.bottom>innerHeight+.5)issues.push(el.id+' offscreen');
   if(Math.min(r.width,r.height)<31)issues.push(el.id+' undersized');
   for(const [id,q] of rows){
    const w=Math.min(q.right,r.right)-Math.max(q.left,r.left),h=Math.min(q.bottom,r.bottom)-Math.max(q.top,r.top);
    if(w>1&&h>1)issues.push(el.id+'/'+id+' overlap '+Math.round(w)+'x'+Math.round(h));
   }
   rows.push([el.id,r]);
  }
  const count=rows.length;
  if(key==='combat'&&!$('phaseBadge').textContent.includes('Wave 1'))issues.push('wave number missing');
  for(const sel of ['.hud-brand','#quickLocation']){
   const e=document.querySelector(sel);
   if(e.scrollWidth>e.clientWidth+1)issues.push(sel+' text clipped');
  }
  if(key==='combat'){
   const bar=document.querySelector('.auto-battle-info');
   const label=bar.getBoundingClientRect();
   for(const [id,r] of rows){
    if(!$(id)?.closest('.hud-actions'))continue;
    if(Math.min(r.right,label.right)-Math.max(r.left,label.left)>1&&
       Math.min(r.bottom,label.bottom)-Math.max(r.top,label.top)>1)issues.push('Auto readout over '+id);
   }
  }
  if(count<9)issues.push('controls missing');
  return {count,issues};
 };
}
(async()=>{
 const r=await createRuntime(),errors=[];
 try{
  const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(src.split(seam).length,2);
  r.serveHTML(src.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await r.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(r.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const problems=[];let counts=0,layouts=0;
  for(const [width,height] of [[320,480],[320,568],[320,640],[360,640],[375,667],[390,844],[430,932],[480,320],[568,320],[599,371],[640,360],[667,375],[844,390],[932,430],[768,1024],[1280,800]]){
   await p.setViewportSize({width,height});
   for(const side of ['right','left'])for(const [key,advanced] of [['combat',false],['combat',true],['mine',false]]){
    const tag=[width,height,key,side,+advanced].join('-'),q=await p.evaluate(opts=>__fieldLayout(opts),{key,side,advanced});
    layouts++;counts+=q.count;
    if(q.issues.length)problems.push([tag,...q.issues]);
    if(q.issues.length||process.env.REVIEW_FIELD&&[320,390,568,844,1280].includes(width))await p.screenshot({path:path.join(r.resultsDir,'hud-'+tag+'.jpg'),quality:92});
   }
  }
  fs.writeFileSync(path.join(r.resultsDir,'hud-issues.json'),JSON.stringify(problems));
  console.log({counts,layouts,failures:problems.length});
  assert.deepEqual(errors,[]);assert.deepEqual(problems,[]);
 }finally{await r.close();}
})().catch(e=>{console.error(e);process.exit(1)});
