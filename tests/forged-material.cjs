/* Real mobile inspection of six selected wardrobe kits, not a material mock.
   Compare exact user-selected base colors and native geometry across both builds. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__forgeColor={
  setup(){closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;data.equipmentVersion=data.tierProgressionVersion=1;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.frame=3;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;setScene('combat',false);render();},
  set(kit,weapon){data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;data.weaponType=weapon;data.custom=DeepwellAvatar.normalizeCustom({hair:4,eyes:2,skin:3,chest:1,legs:2,boots:1});refreshUI();render();openDrawer('gear');render();},
  ready(){return D3_SCULPTURE_ASSETS.hero.state==='ready'&&$('avatarPreview').dataset.renderMode==='sculpture'&&!delve3DFailed;},
  stats(){const materials=[],r=d3Inspect.actor,seen=new Set();r.userData.rig.traverseVisible(o=>{if(!o.isMesh)return;const m=o.material;if(!m.color||seen.has(m.uuid))return;seen.add(m.uuid);materials.push({name:m.name,color:m.color.toArray(),roughness:m.roughness,metalness:m.metalness,triangles:(o.geometry.index?.count||o.geometry.attributes.position.count)/3})});return {kit:r.userData.kit,geometry:r.userData.geometryTier,mats:materials.sort((a,b)=>a.name.localeCompare(b.name)||a.color.join().localeCompare(b.color.join()))};},
  close(){closeDrawer(false);game.menuPaused=game.manualPaused=true;render();}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(process.env.FORGE_REVIEW_HTML||path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(html.split(seam).length,2);rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__forgeColor&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 await p.evaluate(()=>__forgeColor.setup());const out=process.env.FORGE_REVIEW_DIR||rt.resultsDir,variant=process.env.FORGE_REVIEW_VARIANT||'after',stats={};
 for(const [kit,w] of [['','sword'],['melee_1','shield'],['melee_3','greatsword'],['ranged_2','bow'],['magic_1','staff'],['magic_3','staff']]){
  await p.evaluate(([k,w])=>__forgeColor.set(k,w),[kit,w]);await p.waitForFunction(()=>__forgeColor.ready(),null,{timeout:120000});
  await p.click('#gearInspectOpen');await p.waitForFunction(()=>document.getElementById('gearInspectCanvas').dataset.renderMode==='sculpture',null,{timeout:120000});
  const q=await p.evaluate(()=>__forgeColor.stats());assert.equal(q.kit,kit);assert.equal(q.geometry,'inspection');assert(q.mats.length>15);stats[kit||'base']=q;
  await p.screenshot({path:out+'/'+variant+'-'+(kit||'base')+'.png'});
  await p.click('#gearInspectClose');await p.evaluate(()=>__forgeColor.close());
 }
 fs.writeFileSync(out+'/'+variant+'-materials.json',JSON.stringify(stats,null,2));assert.deepEqual(errors,[]);
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
