/* Actual GPU/mobile viewport validation for the six original Embervault rigs.
   Uses exact game rendering and world coordinates, not a mock animation. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){window.__emberTest={
 setup(){closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.reducedMotion=false;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();
 data.floor=floorAtZone(1,sampleFloorStage(1,2));data.cleared=data.floor-1;normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=84;
 for(let i=0;i<6;i++){const e=spawnEnemy();Object.assign(e,{biome:1,boss:false,elite:false,champion:false,bossElite:false,visualType:i,rad:13,x:(i%3-1)*88,y:Math.floor(i/3)*100-132,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:i*.4});}setScene('combat',false);render();},
 ready(){return D3_SCULPTURE_ASSETS.emberCreatures.state==='ready'&&D3_SCULPTURE_ASSETS.foundry.state==='ready'&&D3_SCULPTURE_FLOORS.foundryState==='ready'&&game.enemies.every(e=>delve3D?.actorMap.get(e)?.userData.sculpture==='emberCreature')&&!delve3DFailed&&!delve3D?.sculptureFailed;},
 details(){const d=delve3D;return {models:game.enemies.map(e=>{const g=d.actorMap.get(e),u=g.userData;return {species:u.species,foot:[g.position.x,g.position.z],expected:[e.x,(e.y+e.rad*.65)*DELVE_3D_Z],lod:u.lod,clips:[...u.clips.keys()],height:u.height,stride:u.nativeGaitStride};}),stage:d.groundUniforms.foundryStage.value,calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,visible:!d.renderer.domElement.classList.contains('hidden')};},
 motion(){const t=game.frame,paused=game.menuPaused,manual=game.manualPaused,unpause=()=>{game.menuPaused=game.manualPaused=false;};
 let reports=[];unpause();for(const e of game.enemies){const g=delve3D.actorMap.get(e),u=g.userData,orig={x:e.x,y:e.y,contact:e.contact,cast:e.cast};e.cast=null;e.contact=0;u.gait=null;game.frame=t;d3SculpturePosition(g,e,false);
 const stride=u.nativeGaitStride*1.08;for(let i=1;i<=10;i++){game.frame=t+i/30;e.y=orig.y+stride*i/10/DELVE_3D_Z;d3SculpturePosition(g,e,false);}
 const walking={pose:u.animation,phase:u.gait.phase,moving:u.gait.moving,yaw:u.body.rotation.y};e.cast={windup:.35,total:.8};game.frame=t+.4;d3SculpturePosition(g,e,false);
 reports.push({species:u.species,walking,attack:u.animation});Object.assign(e,orig);u.gait=null;u.turn=null;
 }game.menuPaused=paused;game.manualPaused=manual;game.frame=t;render();return reports;},
 crowd(){for(let i=0;i<20;i++){const e=spawnEnemy();Object.assign(e,{biome:1,boss:false,elite:false,bossElite:false,champion:false,visualType:i%6,rad:13,x:i===19?20:(i%5-2)*56,y:i===19?50:-224+Math.floor(i/5)*47,cast:null,contact:0});}render();return [...delve3D.actorMap.values()].filter(m=>m.userData.sculpture==='emberCreature').map(m=>m.userData.lod);},
 fallback(){game.enemies=game.enemies.slice(0,6);data.sculptureDetail=false;render();const classic=game.enemies.every(e=>delve3D.actorMap.get(e)?.userData.sculpture!=='emberCreature');data.sculptureDetail=true;render();return classic;},
 special(){const e=game.enemies[0];Object.assign(e,{elite:true,champion:true});const boss=game.enemies[1];Object.assign(boss,{boss:true,elite:true,champion:false,bossIndex:1,rad:32});render();return {champion:delve3D.actorMap.get(e)?.userData.sculpture,boss:delve3D.actorMap.get(boss)?.userData.sculpture||'classic',bossEligible:d3SculptureEmberEligible(boss,1)};}
};}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),html=raw.replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');assert.notEqual(html,raw);rt.serveHTML(html);
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');await p.evaluate(()=>__emberTest.setup());await p.waitForFunction(()=>__emberTest.ready(),null,{timeout:120000});
 const detail=await p.evaluate(()=>__emberTest.details());assert.deepEqual(detail.models.map(m=>m.species),['emberling','ash_imp','slag_beetle','soot_wisp','furnace_hound','obsidian_crawler']);assert.ok(detail.stage===2&&detail.visible,JSON.stringify(detail));
 for(const m of detail.models){assert.equal(m.clips.length,3);assert.ok(m.foot.every((v,j)=>Math.abs(v-m.expected[j])<.001),JSON.stringify(m));assert.ok(m.stride>=8&&m.stride<=20);}
 await p.screenshot({path:rt.resultsDir+'/ember-native-390.jpg',type:'jpeg',quality:94});
 const motion=await p.evaluate(()=>__emberTest.motion());for(const m of motion){assert.ok(m.walking.moving&&m.walking.pose==='travel'&&Math.abs(m.walking.phase-1)<.0001&&m.attack==='attack',JSON.stringify(m));assert.ok(Math.abs(m.walking.yaw)<.3,JSON.stringify(m));}
 await p.setViewportSize({width:320,height:720});await p.waitForTimeout(400);await p.screenshot({path:rt.resultsDir+'/ember-native-320.jpg',type:'jpeg',quality:94});
 const lod=await p.evaluate(()=>__emberTest.crowd());assert.ok(lod.includes('near')&&lod.includes('far'),JSON.stringify(lod));assert.equal(await p.evaluate(()=>__emberTest.fallback()),true);await p.waitForFunction(()=>__emberTest.ready(),null,{timeout:20000});const special=await p.evaluate(()=>__emberTest.special());assert.ok(special.champion==='emberCreature'&&special.boss!=='emberCreature'&&!special.bossEligible,JSON.stringify(special));
 assert.deepEqual(errors,[]);console.log('Embervault actual mobile view, original encounter origin, six rig identities, physical projected gait phase, cast clip, crowd LOD, classic fallback and unchanged boss routing passed',JSON.stringify({detail,motion,lod,special}));
}finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});

