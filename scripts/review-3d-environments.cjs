/* Actual integrated terrain render at three depths per biome, with a mobile check.
   An opt-in --board path produces a reference sheet from the in-game renderer. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('../tests/runtime.cjs');
function fixture(){
 window.__livingDelveReview={
  show(k,stage){
   closeDrawer();hideOverlay();data=defaults();data.floor=floorAtZone(k,sampleFloorStage(k,stage));data.cleared=data.floor-1;data.combatView3D=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;data.zone2SkillsAnnounced=data.skillsNudgeSeen=true;data.idleNoticeSlots=2;data.idleFirstAssigned=true;data.equipmentVersion=data.tierProgressionVersion=1;data.ownedArmor=['melee_1'];data.equippedArmor='melee_1';
   normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=true;game.manualPaused=false;game.phase=stage===3?4:0;game.phaseTarget=zoneBalance().targets[game.phase];game.frame=4.7;game.camX=game.camY=0;game.player.x=0;game.player.y=22;game.enemies=[];
   const points=[[-100,-55],[109,-46],[-150,83],[155,105],[-70,155],[79,-145]];
   for(let i=0;i<points.length;i++){const e=spawnEnemy();e.elite=e.boss=false;e.rad=15;e.x=points[i][0];e.y=points[i][1];e.visualType=i%6;e.biome=k;e.hp=e.maxHp=100;e.lastHitAt=-20;}
   setScene('combat',false);$('toastStack').replaceChildren();$('idleUnlockNudge').classList.add('hidden');refreshUI();render();
   const d=delve3D;if(!d||delve3DFailed)throw Error('3D failed');
   if(d.renderer.domElement.classList.contains('hidden'))throw Error('3D scene hidden');
   const q=new THREE.Vector3(game.camX+71,0,(game.camY-82)*DELVE_3D_Z).project(d.camera);
   return {kind:k,stage,view:d.view,active:d.dressingMap.size,calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,props:d.propMap.size,x:q.x*game.viewWidth/2,y:-q.y*game.viewHeight/2};
  },
  board(){
   const S=document.createElement('main');S.id='livingBoard';S.style.cssText='position:fixed;inset:0;z-index:99999;background:#18232a;color:#efe1cb;padding:15px;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:60px repeat(4,1fr);gap:7px;font:14px system-ui;';document.body.append(S);
   const head=document.createElement('header');head.style.cssText='grid-column:span 3;padding:0 8px;';head.innerHTML='<b style="font-size:28px;letter-spacing:-.6px">Idle or Dungeoneer · The Living Delve</b><div style="color:#aab6b8">V12.2  /  Twelve depth environments rendered using the actual in-game 3D scene</div>';S.append(head);
   const names=['Overgrowth','Embervault','Crypt','Rift'];
   for(let k=0;k<4;k++)for(let stage=1;stage<=3;stage++){
    this.show(k,stage);const card=document.createElement('section');card.style.cssText='position:relative;overflow:hidden;background:#26333d;border:1px solid #ffffff2a;border-radius:6px';
    const cp=document.createElement('canvas');cp.width=delve3D.renderer.domElement.width;cp.height=delve3D.renderer.domElement.height;cp.style.cssText='width:100%;height:100%;object-fit:cover;';const c=cp.getContext('2d');const sw=Math.min(cp.width,840),sh=Math.min(cp.height,600),sx=(cp.width-sw)/2,sy=(cp.height-sh)/2;cp.width=sw;cp.height=sh;c.drawImage(delve3D.renderer.domElement,sx,sy,sw,sh,0,0,sw,sh);const fx=canvas.width/delve3D.renderer.domElement.width,fy=canvas.height/delve3D.renderer.domElement.height;c.drawImage(canvas,sx*fx,sy*fy,sw*fx,sh*fy,0,0,sw,sh);card.append(cp);
    const label=document.createElement('div');label.textContent=names[k]+' · '+zoneFloorName(k,zoneStage());label.style.cssText='position:absolute;left:8px;top:8px;padding:5px 8px;background:#17232bd9;border:1px solid #ffffff22;border-radius:4px;font-weight:600;';card.append(label);S.append(card);
   }
  },
  travel(){const d=delve3D,prior=d.dressingMap.size;game.player.x=game.camX=1800;game.player.y=game.camY=1700;render();return {before:prior,after:d.dressingMap.size,keys:[...d.dressingMap.keys()]};},
  restore2D(){data.combatView3D=false;render();return delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();\nresize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 const p=await rt.browser.newPage({viewport:{width:768,height:600},deviceScaleFactor:1});p.on('pageerror',e=>errors.push(e.message));await p.route(rt.baseURL+'/**',r=>r.fulfill({contentType:'text/html',body:html}));await p.goto(rt.baseURL);await p.click('#introDelve');const stats=[];
 for(let k=0;k<4;k++)for(let stage=1;stage<=3;stage++){const s=await p.evaluate(([k,stage])=>__livingDelveReview.show(k,stage),[k,stage]);assert.equal(s.view,k+':'+stage);assert.ok(s.active>0&&s.props>0);assert.ok(Math.abs(s.x-71)<.01&&Math.abs(s.y+82)<.01);assert.ok(s.calls<1600,'Environment draw calls bounded');stats.push(s);if(stage===2)await p.screenshot({path:rt.resultsDir+'/living-delve-'+k+'.png'});}
 await p.setViewportSize({width:390,height:844});const m=await p.evaluate(()=>__livingDelveReview.show(0,1));assert.ok(m.calls<1000,'Mobile draw calls bounded');await p.screenshot({path:rt.resultsDir+'/living-delve-mobile.png'});const travel=await p.evaluate(()=>__livingDelveReview.travel());assert.ok(travel.after<150);assert.ok(travel.keys.every(key=>Number(key.split(':')[0])>5));assert.ok(await p.evaluate(()=>__livingDelveReview.restore2D()));
 const arg=process.argv.indexOf('--board');if(arg!==-1){await p.setViewportSize({width:1500,height:1450});await p.evaluate(()=>__livingDelveReview.board());await p.screenshot({path:process.argv[arg+1]});}
 assert.deepEqual(errors,[]);console.log(JSON.stringify({bands:stats,mobile:m,travel:travel.after},null,2));
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
