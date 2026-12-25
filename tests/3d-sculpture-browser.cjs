/* GPU/browser smoke test for the actual detailed and classic render paths. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__blackglassProbe={
  setup(){closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.frame=2;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;setScene('combat',false);render();},
  ready(){return D3_SCULPTURE_ASSETS.hero.state==='ready'&&delve3D?.player?.userData.sculpture==='hero'&&!delve3DFailed&&!delve3D.sculptureFailed;},
  status(){return {hero:D3_SCULPTURE_ASSETS.hero.state,regent:D3_SCULPTURE_ASSETS.regent.state,landmarks:D3_SCULPTURE_ASSETS.landmarks.state,floor:D3_SCULPTURE_FLOORS.state,failed:!!delve3DFailed||!!delve3D?.sculptureFailed};},
  details(){const d=delve3D,g=d.player;return {hd:g.userData.sculpture,weapon:g.userData.weapon,triangles:d.renderer.info.render.triangles,calls:d.renderer.info.render.calls,visible:!d.renderer.domElement.classList.contains('hidden'),foot:[g.position.x,g.position.z],expected:[game.player.x,(game.player.y+13)*DELVE_3D_Z]};},
  gear(kit,w){data.equippedArmor=kit;data.ownedArmor=[kit];data.weaponType=w;render();return this.details();},
  crypt(){data.floor=floorAtZone(2,sampleFloorStage(2,3));data.cleared=data.floor-1;normalizeZone();game.enemies=[];const e=spawnEnemy();e.biome=2;e.boss=true;e.elite=true;e.bossIndex=2;e.rad=40;e.x=-60;e.y=-100;e.hp=e.maxHp=100;e.cast=null;game.enemies=[e];render();},
  cryptReady(){return D3_SCULPTURE_ASSETS.landmarks.state==='ready'&&D3_SCULPTURE_FLOORS.state==='ready'&&delve3D?.actorMap.get(game.enemies[0])?.userData.sculpture==='regent';},
  cryptDetails(){const d=delve3D,enemy=game.enemies[0],m=d.actorMap.get(enemy);return {boss:m.userData.sculpture,foot:[m.position.x,m.position.z],expected:[enemy.x,(enemy.y+enemy.rad*.65)*DELVE_3D_Z],calls:d.renderer.info.render.calls,floor:d.floor.material.map===d3SculptureFloor(3)};},
  classic(){data.sculptureDetail=false;render();return !delve3D.player.userData.sculpture&&!delve3D.renderer.domElement.classList.contains('hidden');},
  view2d(){data.combatView3D=false;render();return delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));await p.route(rt.baseURL+'/**',r=>r.fulfill({contentType:'text/html',body:html}));await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');await p.evaluate(()=>__blackglassProbe.setup());await p.waitForFunction(()=>__blackglassProbe.ready(),null,{timeout:120000});
 const hero=await p.evaluate(()=>__blackglassProbe.details());assert.deepEqual(hero.foot,hero.expected);assert.ok(hero.visible&&hero.triangles>80000&&hero.calls>0);
 for(const [kit,w] of [['melee_2','shield'],['ranged_3','bow'],['magic_2','staff']]){const q=await p.evaluate(([kit,w])=>__blackglassProbe.gear(kit,w),[kit,w]);assert.equal(q.hd,'hero');assert.match(q.weapon,new RegExp('^'+w+':'));assert.ok(q.visible);}
 await p.screenshot({path:rt.resultsDir+'/blackglass-adventurer.png'});
 await p.evaluate(()=>__blackglassProbe.crypt());await p.waitForFunction(()=>__blackglassProbe.cryptReady(),null,{timeout:120000});const crypt=await p.evaluate(()=>__blackglassProbe.cryptDetails());assert.deepEqual(crypt.foot,crypt.expected);assert.ok(crypt.floor&&crypt.calls>0);await p.screenshot({path:rt.resultsDir+'/blackglass-crypt.png'});
 assert.ok(await p.evaluate(()=>__blackglassProbe.classic()));assert.ok(await p.evaluate(()=>__blackglassProbe.view2d()));assert.deepEqual(errors,[]);console.log('Detailed browser smoke passed',JSON.stringify({hero,crypt}));
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
