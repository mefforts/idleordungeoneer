/* GPU/browser smoke test for the actual detailed and classic render paths. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__blackglassProbe={
  setup(){closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.frame=2;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;setScene('combat',false);render();},
  ready(){return D3_SCULPTURE_ASSETS.hero.state==='ready'&&delve3D?.player?.userData.sculpture==='hero'&&!delve3DFailed&&!delve3D.sculptureFailed;},
  status(){return {hero:D3_SCULPTURE_ASSETS.hero.state,regent:D3_SCULPTURE_ASSETS.regent.state,landmarks:D3_SCULPTURE_ASSETS.landmarks.state,floor:D3_SCULPTURE_FLOORS.state,failed:!!delve3DFailed||!!delve3D?.sculptureFailed};},
  details(){const d=delve3D,g=d.player;return {hd:g.userData.sculpture,weapon:g.userData.weapon,triangles:d.renderer.info.render.triangles,calls:d.renderer.info.render.calls,visible:!d.renderer.domElement.classList.contains('hidden'),foot:[g.position.x,g.position.z],expected:[game.player.x,(game.player.y+13)*DELVE_3D_Z]};},
  inspection(){openDrawer('gear');render();return $('avatarPreview').dataset.renderMode;},
  endInspection(){closeDrawer(false);game.menuPaused=game.manualPaused=true;render();},
  gear(kit,w){data.equippedArmor=kit;data.ownedArmor=[kit];data.weaponType=w;render();return this.details();},
  forest(){data.floor=floorAtZone(0,sampleFloorStage(0,1));data.cleared=data.floor-1;normalizeZone();game.enemies=[];for(let i=0;i<6;i++){const e=spawnEnemy();Object.assign(e,{biome:0,boss:false,elite:false,champion:false,bossElite:false,visualType:i,rad:13,x:(i%3-1)*93,y:Math.floor(i/3)*94-140,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:i*.4});}game.player.x=0;game.player.y=75;game.camX=game.camY=0;render();},
  forestReady(){return D3_SCULPTURE_ASSETS.forest.state==='ready'&&D3_SCULPTURE_ASSETS.grove.state==='ready'&&D3_SCULPTURE_FLOORS.groveState==='ready'&&game.enemies.every(e=>delve3D?.actorMap.get(e)?.userData.sculpture==='forest')&&!delve3D?.sculptureFailed;},
  forestDetails(){
   const d=delve3D,models=game.enemies.map(e=>{const g=d.actorMap.get(e),u=g.userData;return {species:u.species,foot:[g.position.x,g.position.z],expected:[e.x,(e.y+e.rad*.65)*DELVE_3D_Z],lod:u.lod,clips:[...u.clips.keys()]};});
   return {models,landmarks:[...d.propMap.values()].filter(m=>m.userData.sculptureLandmark).map(m=>m.userData.sculptureLandmark),floor:d.floor.material.map===d3SculptureFloor(1,0),normal:d.floor.material.normalMap===d3SculptureFloorNormal(1,0),shadow:d.renderer.shadowMap.enabled&&d.sun.castShadow,triangles:d.renderer.info.render.triangles,calls:d.renderer.info.render.calls,visible:!d.renderer.domElement.classList.contains('hidden')};
  },
  crowd(){for(let i=0;i<20;i++){const e=spawnEnemy();Object.assign(e,{biome:0,boss:false,elite:false,bossElite:false,champion:false,visualType:i%6,rad:13,x:i===19?30:(i%5-2)*64,y:i===19?40:-220+Math.floor(i/5)*54,cast:null,contact:0});}render();return [...delve3D.actorMap.values()].filter(m=>m.userData.sculpture==='forest').map(m=>m.userData.lod);},
  guardians(){game.enemies=[];for(let i=0;i<3;i++){const e=spawnEnemy();Object.assign(e,{biome:0,boss:i!==1,bossElite:i===1,elite:true,champion:false,bossIndex:i,visualType:0,rad:35,x:(i-1)*126,y:i===1?80:-65,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:i*.4});}game.player.x=0;game.player.y=160;game.camX=game.camY=0;render();},
  guardiansReady(){return D3_SCULPTURE_ASSETS.guardians.state==='ready'&&game.enemies.every(e=>delve3D?.actorMap.get(e)?.userData.sculpture==='guardian')&&!delve3D?.sculptureFailed;},
  guardianDetails(){const d=delve3D;return game.enemies.map(e=>{const g=d.actorMap.get(e),u=g.userData;return {species:u.species,foot:[g.position.x,g.position.z],expected:[e.x,(e.y+e.rad*.65)*DELVE_3D_Z],lod:u.lod,clips:[...u.clips.keys()]};});},
  crypt(){data.floor=floorAtZone(2,sampleFloorStage(2,3));data.cleared=data.floor-1;normalizeZone();game.enemies=[];const e=spawnEnemy();e.biome=2;e.boss=true;e.elite=true;e.bossIndex=2;e.rad=40;e.x=-60;e.y=-100;e.hp=e.maxHp=100;e.cast=null;game.enemies=[e];render();},
  cryptReady(){return D3_SCULPTURE_ASSETS.landmarks.state==='ready'&&D3_SCULPTURE_FLOORS.state==='ready'&&delve3D?.actorMap.get(game.enemies[0])?.userData.sculpture==='regent';},
  cryptDetails(){const d=delve3D,enemy=game.enemies[0],m=d.actorMap.get(enemy);return {boss:m.userData.sculpture,foot:[m.position.x,m.position.z],expected:[enemy.x,(enemy.y+enemy.rad*.65)*DELVE_3D_Z],calls:d.renderer.info.render.calls,floor:d.floor.material.map===d3SculptureFloor(3)};},
  classic(){data.sculptureDetail=false;render();return !delve3D.player.userData.sculpture&&!delve3D.renderer.domElement.classList.contains('hidden');},
  view2d(){data.combatView3D=false;render();return delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});await p.route(rt.baseURL+'/**',r=>r.fulfill({contentType:'text/html',body:html}));await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');await p.evaluate(()=>__blackglassProbe.setup());await p.waitForFunction(()=>__blackglassProbe.ready(),null,{timeout:120000});
 const hero=await p.evaluate(()=>__blackglassProbe.details());assert.deepEqual(hero.foot,hero.expected);assert.ok(hero.visible&&hero.triangles>80000&&hero.calls>0);
 for(const [kit,w] of [['melee_2','shield'],['ranged_3','bow'],['magic_2','staff']]){const q=await p.evaluate(([kit,w])=>__blackglassProbe.gear(kit,w),[kit,w]);assert.equal(q.hd,'hero');assert.match(q.weapon,new RegExp('^'+w+':'));assert.ok(q.visible);}
 await p.screenshot({path:rt.resultsDir+'/blackglass-adventurer.png'});
 await p.evaluate(()=>__blackglassProbe.inspection());await p.waitForFunction(()=>document.getElementById('avatarPreview').dataset.renderMode==='sculpture',null,{timeout:120000});
 await p.click('#gearInspectOpen');await p.waitForFunction(()=>document.getElementById('gearInspectCanvas').dataset.renderMode==='sculpture',null,{timeout:120000});
 const portrait=await p.evaluate(()=>{const c=document.getElementById('gearInspectCanvas'),pixels=c.getContext('2d').getImageData(0,0,c.width,c.height).data;return {key:c.dataset.sculpturePortrait,opaque:pixels.filter((v,i)=>i%4===3&&v>64).length,width:c.width,height:c.height};});
 assert.ok(portrait.opaque>portrait.width*portrait.height*.03,'empty equipment portrait');await p.screenshot({path:rt.resultsDir+'/blackglass-inspection.png'});
 await p.click('#gearInspectRight');await p.waitForFunction(k=>document.getElementById('gearInspectCanvas').dataset.sculpturePortrait!==k,portrait.key);await p.click('#gearInspectClose');assert.equal(await p.locator('#gearInspect').evaluate(e=>e.open),false);
 await p.evaluate(()=>__blackglassProbe.endInspection());

 await p.evaluate(()=>__blackglassProbe.forest());await p.waitForFunction(()=>__blackglassProbe.forestReady(),null,{timeout:120000});
 const forest=await p.evaluate(()=>__blackglassProbe.forestDetails());assert.equal(new Set(forest.models.map(m=>m.species)).size,6);for(const m of forest.models){assert.deepEqual(m.foot,m.expected);assert.equal(m.clips.length,3);}assert.ok(forest.floor&&forest.normal&&forest.shadow&&forest.visible&&forest.calls>0&&forest.landmarks.length>0);await p.screenshot({path:rt.resultsDir+'/blackglass-overgrowth.png'});
 const lods=await p.evaluate(()=>__blackglassProbe.crowd());assert.ok(lods.includes('far')&&lods.includes('near'));
 await p.evaluate(()=>__blackglassProbe.guardians());await p.waitForFunction(()=>__blackglassProbe.guardiansReady(),null,{timeout:120000});const guardians=await p.evaluate(()=>__blackglassProbe.guardianDetails());assert.deepEqual(guardians.map(m=>m.lod),['near','far','near']);assert.equal(new Set(guardians.map(m=>m.species)).size,3);for(const m of guardians){assert.deepEqual(m.foot,m.expected);assert.equal(m.clips.length,5);}await p.screenshot({path:rt.resultsDir+'/blackglass-guardians.png'});
 await p.evaluate(()=>__blackglassProbe.crypt());await p.waitForFunction(()=>__blackglassProbe.cryptReady(),null,{timeout:120000});const crypt=await p.evaluate(()=>__blackglassProbe.cryptDetails());assert.deepEqual(crypt.foot,crypt.expected);assert.ok(crypt.floor&&crypt.calls>0);await p.screenshot({path:rt.resultsDir+'/blackglass-crypt.png'});
 assert.ok(await p.evaluate(()=>__blackglassProbe.classic()));assert.ok(await p.evaluate(()=>__blackglassProbe.view2d()));assert.deepEqual(errors,[]);console.log('Detailed browser smoke passed',JSON.stringify({hero,forest,guardians,crypt}));
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
