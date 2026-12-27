// Exercise the compiled presentation with real buttons and inlined images.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function shell(){
 window.__chapters={
  async start(hd){
   closeDrawer(false);hideOverlay(true);data=defaults();
   data.tutorialSeen=data.masteryIntroSeen=data.onboardingDone=data.skillsNudgeSeen=true;
   data.combatView3D=data.sculptureDetail=hd;
   normalizeProgression();normalizeZone();ensureJobs();resetRun();
   game.status='running';game.scene='combat';game.menuPaused=game.manualPaused=false;
   setScene('combat',false);resize();
   if(hd)await Promise.all(['hero','heroCombat','forest','grove'].map(k=>D3_SCULPTURE_ASSETS[k]?d3SculptureRequest(k):null));
   refreshUI();render();
  },
  async icons(){
   const keys=Object.keys(WEAPON_LEVELS).map(k=>[weaponArt(k),'codex-weapon_'+k,144])
    .concat(Object.values(ARMOR_SETS).map(a=>[a.art,'codex-armor_set_'+a.id,192]));
   const sources=new Set();
   for(const [key,codex,side] of keys){
    const src=iconAsset(key);
    if(!src.startsWith('data:image/webp;')||src!==iconAsset(codex))throw Error('Missing illustration for '+key);
    const img=new Image();img.src=src;await img.decode();
    if(img.naturalWidth!==side||img.naturalHeight!==side)throw Error('Wrong size for '+key);
    sources.add(src);
   }
   return sources.size;
  },
  open(id){
   closeDrawer(false);hideOverlay(true);resize();refreshUI();
   if(id==='smith')openWorkshop('blacksmithing','equipment');else $(id).click();
   refreshUI();if(id==='quickGear')drawAvatarPreview();$('gameDrawer').scrollTop=0;
  },
  unlock(){
   closeDrawer(false);data.cleared=zoneEnd(2);normalizeProgression();normalizeZone();refreshUI();openDelveTravel();
  }
 };
}
function panel(){
 const host=document.getElementById('gameDrawer'),title=document.getElementById('drawerTitle'),
  close=document.getElementById('drawerClose'),heading=host.querySelector('.drawer-heading'),
  image=getComputedStyle(heading,'::before'),r=close.getBoundingClientRect(),h=host.getBoundingClientRect();
 return {kind:host.dataset.chapter,heading:title.textContent,inline:image.backgroundImage.includes('data:image/webp'),
  strip:image.backgroundPosition,region:host.dataset.region,
  within:h.left>=-1&&h.right<=innerWidth+1&&host.scrollWidth<=host.clientWidth+1,
  legible:title.getBoundingClientRect().right<=r.left+1,
  dismiss:r.width>=44&&r.height>=44&&close.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))};
}
(async()=>{
 const runtime=await createRuntime(),errors=[],hd=!!process.env.REVIEW_HD;
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const entry='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert(source.includes(entry));
  runtime.serveHTML(source.replace(entry,()=> '('+shell.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await runtime.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(runtime.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(use=>__chapters.start(use),hd);
  assert.equal(await p.evaluate(()=>__chapters.icons()),15);
  const cases={quickGear:'gear',quickSkills:'skills',smith:'skills',quickSettings:'settings',quickShop:'shop',delveNav:'delve'};
  for(const [width,height] of [[390,844],[320,568],[844,390],[1280,820]]){
   await p.setViewportSize({width,height});
   for(const [id,expected] of Object.entries(cases)){
    await p.evaluate(k=>__chapters.open(k),id);
    await p.waitForSelector('#gameDrawer[aria-hidden="false"]');
    await p.evaluate(async()=>{await document.fonts.ready;await Promise.all(document.getAnimations().filter(a=>a.effect.getTiming().iterations===1).map(a=>a.finished.catch(()=>{})))});
    const state=await p.evaluate(panel);
    assert.equal(state.kind,expected);assert(state.heading&&state.inline&&state.within&&state.legible&&state.dismiss,JSON.stringify({width,id,state}));
    if(id==='quickGear')assert(await p.locator('#avatarPreview').evaluate(c=>c.width>8&&c.getContext('2d').getImageData(0,0,c.width,c.height).data.some((v,i)=>i%4===3&&v>128)));
    if(hd&&id==='quickGear')assert(await p.locator('#gearInspectOpen').isVisible(),'HD preview missing');
    if(width===390||id==='delveNav')await p.screenshot({path:path.join(runtime.resultsDir,'chapter-'+width+'-'+id+'.jpg'),quality:94});
    if(id==='quickShop'){
     const summary=p.locator('.time-preview summary');
     assert(await summary.isVisible());assert.equal(await p.locator('.time-preview[open]').count(),0);
     await summary.tap();assert.equal(await p.locator('.time-preview[open] [data-buy-time]:disabled').count(),2);
     await summary.tap();
    }
    if(id==='delveNav'){
     const rows=await p.locator('.grove-route .delve-floor').evaluateAll(list=>list.map(el=>{
      const b=el.getBoundingClientRect();
      return [b.height>=44,b.width>=216,el.disabled,el.dataset.journey,el.getAttribute('aria-label')];
     }));
     assert.equal(rows.length,5);
     rows.forEach(([heightOK,widthOK,disabled,journey,label],i)=>{
      assert(heightOK&&widthOK);assert.equal(disabled,i>0);assert.equal(journey,i?'locked':'next');
      assert(label.includes('Zone 1 Floor '+(i+1)));
     });
    }
   }
  }
  await p.evaluate(()=>__chapters.open('hudEssence'));
  assert(await p.locator('.time-preview[open] .game-time-choices').isVisible());
  await p.evaluate(()=>__chapters.unlock());
  const regions=new Set();
  for(let i=0;i<4;i++){
   await p.locator('[data-delve-zone="'+i+'"]').tap();
   const state=await p.evaluate(panel);
   assert.equal(state.region,String(i));assert(state.inline);regions.add(state.strip);
   assert.equal(await p.locator('.grove-route').count(),i?0:1);
   if(i)await p.screenshot({path:path.join(runtime.resultsDir,'chapter-zone-'+(i+1)+'.jpg'),quality:93});
  }
  assert.equal(regions.size,4);
  await p.evaluate(()=>__chapters.open('quickShop'));
  assert.equal(await p.locator('.time-preview').count(),0);
  assert.equal(await p.locator('[data-buy-time]:enabled').count(),2);
  assert.deepEqual(errors,[]);
  console.log('Verified 24 drawer layouts, 4 regions, 15 original equipment icons, route locks and mastery access.');
 }finally{await runtime.close()}
})().catch(e=>{console.error(e);process.exit(1)});
