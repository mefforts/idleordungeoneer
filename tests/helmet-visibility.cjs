// Exercise actual inspection controls and the placed skinned meshes. Hiding a
// helmet is cosmetic and follows the same character into combat and mining.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const slots=m=>{
  const entries=m.userData.slots.filter(o=>o.visible);
  return {kit:m.userData.kit,hair:entries.some(o=>o.userData.equip_slot==='hair'),helmet:entries.some(o=>o.userData.equip_slot==='headgear')};
 };
 window.__looks={
  setup(){
   closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=data.sculptureDetail=true;
   data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
   data.equipmentVersion=data.tierProgressionVersion=1;normalizeProgression();normalizeZone();resetRun();
   game.status='running';game.manualPaused=game.menuPaused=true;game.enemies=[];setScene('combat',false);render();
   return Object.keys(D3_KITS);
  },
  equip(kit){
   closeDrawer(false);data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;
   data.weaponType=kit.startsWith('magic')?'staff':kit.startsWith('ranged')?'bow':'sword';
   refreshUI();render();openDrawer('gear');render();
  },
  ready(){return D3_SCULPTURE_ASSETS.hero.state==='ready'&&D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&$('avatarPreview').dataset.renderMode==='sculpture';},
  view(){
   const e=$('gearInspectHelmet'),r=e.parentElement.getBoundingClientRect();
   return {inspect:slots(d3Inspect.actor),combat:slots(delve3D.player),
    stats:armorStats(),equipped:data.equippedArmor,checked:e.checked,stored:JSON.parse(localStorage.getItem(KEY)||'{}').hideDelveHelmet,
    fits:r.top>=0&&r.bottom<=innerHeight+1&&r.right<=innerWidth+1&&r.left>=0&&r.height>=43};
  },
  work(){closeDrawer(false);setScene('mine');hideOverlay(true);refreshUI();render();return slots(delve3D.labor.hero);},
  pref(){return data.hideDelveHelmet;}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),s='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(html.split(s).length,2);rt.serveHTML(html.replace(s,'('+fixture.toString()+')();'+s));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader|WebGL|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const kits=await p.evaluate(()=>__looks.setup());assert.equal(kits.length,9);
  const read=()=>p.evaluate(()=>__looks.view());
  const check=(v,kit,helmet)=>{
   for(const actor of [v.inspect,v.combat])assert.deepEqual(actor,{kit,helmet,hair:!helmet});
   assert.equal(v.equipped,kit);assert.equal(v.checked,helmet);assert(v.fits,JSON.stringify(v));
  };
  for(const kit of ['',...kits]){
   await p.evaluate(k=>__looks.equip(k),kit);
   await p.waitForFunction(()=>__looks.ready(),null,{timeout:120000});
   await p.tap('#gearInspectOpen');await p.waitForSelector('#gearInspectCanvas[data-render-mode="sculpture"]');
   if(!kit){assert(!(await p.isVisible('#gearInspectHelmet')));await p.tap('#gearInspectClose');continue;}
   const initial=await read();check(initial,kit,true);
   if(kit.endsWith('_1'))await p.screenshot({path:path.join(rt.resultsDir,kit+'-helmet.jpg'),quality:95});
   await p.tap('#gearInspectHelmet');const hidden=await read();check(hidden,kit,false);
   assert.equal(hidden.stored,true);assert.deepEqual(hidden.stats,initial.stats);
   if(kit.endsWith('_1'))await p.screenshot({path:path.join(rt.resultsDir,kit+'-hair.jpg'),quality:95});
   if(kit!==kits.at(-1)){
    await p.tap('#gearInspectHelmet');const restored=await read();check(restored,kit,true);
    assert.equal(restored.stored,false);assert.deepEqual(restored.stats,initial.stats);
   }
   await p.tap('#gearInspectClose');console.log(kit,'equipment and combat OK');
  }
  assert.deepEqual(await p.evaluate(()=>__looks.work()),{kit:kits.at(-1),helmet:false,hair:true});
  await p.reload({timeout:120000});await p.waitForFunction(()=>!!window.__looks,null,{timeout:120000});
  assert(await p.evaluate(()=>__looks.pref()));assert.deepEqual(errors,[]);
  console.log('Appearance persisted through mining and reload');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
