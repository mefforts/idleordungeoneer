const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realDraw=drawCombat,realSkill=drawWorkstationScene;
 let presented=null;
 drawCombat=(w,h)=>{presented={w,h,view:[game.viewWidth,game.viewHeight],transform:ctx.getTransform().a,corners:offscreenThreatCorners(w,h)};return realDraw(w,h);};
 drawWorkstationScene=(w,h,scene)=>{presented={w,h,view:[game.viewWidth,game.viewHeight],transform:ctx.getTransform().a,scene};return realSkill(w,h,scene);};
 window.__framing={
  setup(){closeDrawer(false);hideOverlay(true);data=defaults();data.combatFraming='wide';data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.manualPaused=game.menuPaused=true;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;setScene('combat',false);render();},
  ready(){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.player?.userData.geometryTier==='combat'&&D3_SCULPTURE_ASSETS.grove.state==='ready'&&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D.sculptureFailed;},
  state(){render();const d=delve3D,q=d?new THREE.Vector3(game.camX+73,0,(game.camY-91)*DELVE_3D_Z).project(d.camera):null;return {zoom:delveCameraMode().zoom,sim:[game.viewWidth,game.viewHeight],display:presented,canvas:[canvas.width,canvas.height,canvas.clientWidth,canvas.clientHeight],projected:q?[q.x*canvas.clientWidth/2,-q.y*canvas.clientHeight/2]:null,player:[game.player.x,game.player.y,game.player.hp],visible:!!d&&!d.renderer.domElement.classList.contains('hidden')};},
  settings(){openDrawer('settings');},
  close(){closeDrawer(false);game.manualPaused=game.menuPaused=true;render();},
  classic(){data.combatView3D=false;render();},
  skill(){setScene('mine',false);render();},
  unknown(){data.combatFraming='invalid';return delveCameraMode().zoom;}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(src.split(seam).length,2);
 rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__framing&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=n=>p.evaluate(n=>__framing[n](),n);await call('setup');await p.waitForFunction(()=>__framing.ready(),null,{timeout:120000});const base=await call('state');assert.equal(base.zoom,1);assert.equal(base.visible,true);
 function projection(q){assert.ok(Math.abs(q.projected[0]-73*q.canvas[2]/q.display.w)<.02);assert.ok(Math.abs(q.projected[1]+91*q.canvas[3]/q.display.h)<.02);assert.ok(Math.abs(q.display.transform-q.canvas[0]/q.display.w)<.0001);}
 projection(base);await p.screenshot({path:rt.resultsDir+'/camera-wide.png'});await call('settings');await p.selectOption('#combatFraming','detail');await call('close');const close=await call('state');
 assert.equal(close.zoom,1.32);assert.deepEqual(close.sim,base.sim);assert.deepEqual(close.player,base.player);assert.ok(Math.abs(close.display.w*1.32-base.sim[0])<.001);assert.ok(Math.abs(close.display.h*1.32-base.sim[1])<.001);projection(close);assert.ok(Math.abs(close.projected[0]/base.projected[0]-1.32)<.001);assert.deepEqual(close.display.view,[close.display.w,close.display.h]);await p.screenshot({path:rt.resultsDir+'/camera-close.png'});
 await call('classic');const classic=await call('state');assert.equal(classic.visible,false);assert.deepEqual(classic.sim,base.sim);assert.deepEqual(classic.player,base.player);assert.equal(classic.display.w,close.display.w);
 await call('skill');const skill=await call('state');assert.equal(skill.display.scene,'mine');assert.equal(skill.display.w,skill.sim[0]);assert.equal(skill.display.h,skill.sim[1]);
 await p.reload({timeout:120000});await p.waitForFunction(()=>window.__framing&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});assert.equal((await call('state')).zoom,1.32);assert.equal(await call('unknown'),1);assert.deepEqual(errors,[]);console.log('Optional camera visual-only framing, actual projection and canvas alignment, skilling unchanged, save round-trip',JSON.stringify({base,close,classic,skill}));
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
