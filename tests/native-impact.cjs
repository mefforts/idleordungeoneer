const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realRender=render;
 window.__nativeImpact={
  setup(){render=realRender;closeDrawer();hideOverlay();data=defaults();delete data.combatView3D;data.sculptureDetail=true;data.reducedMotion=false;data.combatFraming='detail';data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();
   data.floor=floorAtZone(1,sampleFloorStage(1,2));data.cleared=data.floor-1;normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=56;game.frame=5;
   const e=spawnEnemy();Object.assign(e,{biome:1,boss:false,elite:false,champion:false,bossElite:false,visualType:1,rad:13,x:0,y:-16,hp:10000,maxHp:10000,cast:null,contact:0,stagger:0,wobble:.2});setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();},
  ready(){return D3_SCULPTURE_ASSETS.emberCreatures.state==='ready'&&D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.actorMap.get(game.enemies[0])?.userData.sculpture==='emberCreature'&&delve3D?.player?.userData.geometryTier==='combat'&&!delve3DFailed&&!delve3D.sculptureFailed;},
  report(){const d=delve3D,q=d3ImpactQueue.at(-1),m=d.nativeImpact?.mesh;return {events:d3ImpactQueue.length,style:q?.style,critical:q?.critical,surface:q?.surface,point:q?.point.toArray(),foot:q?.foot.toArray(),rayCount:d3ImpactRayCount,draw:m?.geometry.drawRange.count||0,visible:!!m?.visible,depthTest:!!m?.material.depthTest,meshCount:d.scene.children.filter(o=>o.name==='native-confirmed-contact-sparks').length};},
  hit(style='melee',critical=false,quality=2){
   render=()=>{};const d=delve3D,e=game.enemies[0];d.gpuQuality=quality;d3ClearNativeImpacts(d);game.frame=5;
   const old=Math.random,origHp=e.hp,before=JSON.stringify(data);let count=0;
   const attack=()=>{count=0;Math.random=()=>{count++;return critical?0:.99};try{dealDamage(e,8,game.player.x,game.player.y,style);}finally{Math.random=old;}return {damage:origHp-e.hp,randomCalls:count};};
   data.combatView3D=false;const classic=attack();const plain=game.floaters.at(-1);
   delete data.combatView3D;e.hp=origHp;const native=attack();
   if(plain.impact||!game.floaters.at(-1).impact)throw Error('A fresh save must report native hits without a prior view toggle');
   d3UpdateNativeImpacts(d,false);d.renderer.render(d.scene,d.camera);
   return {...this.report(),classic,native,unchanged:before===JSON.stringify(data),nativeActor:d.actorMap.get(e).userData.species};
  },
  step(dt){game.frame+=dt;d3UpdateNativeImpacts(delve3D,false);delve3D.renderer.render(delve3D.scene,delve3D.camera);return this.report();},
  crowd(){const d=delve3D,e=game.enemies[0];d3ClearNativeImpacts(d);game.frame=6;d.gpuQuality=2;for(let i=0;i<30;i++)d3RecordNativeImpact(e,0,56,i%2?'magic':'melee',true);d3UpdateNativeImpacts(d,false);return this.report();},
  pause(){d3UpdateNativeImpacts(delve3D,true);return this.report();},
  reduced(){data.reducedMotion=true;const e=game.enemies[0];d3RecordNativeImpact(e,0,56,'melee',true);d3UpdateNativeImpacts(delve3D,false);const r=this.report();data.reducedMotion=false;return r;},
  restore(){d3ClearNativeImpacts(delve3D);render=realRender;render();}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(seam).length,2);rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');await p.evaluate(()=>__nativeImpact.setup());await p.waitForFunction(()=>__nativeImpact.ready(),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__nativeImpact[name](...args),{name,args});
 const screenshots=process.env.IMPACT_REVIEW==='1';
 let actual=0,report=[];
 for(const [style,critical,quality] of [['melee',false,2],['magic',true,2],['ranged',true,0]]){
  const q=await call('hit',style,critical,quality);console.log('CONFIRMED NATIVE CONTACT',JSON.stringify(q));report.push(q);assert.deepEqual(q.classic,q.native);assert(q.native.damage>0&&q.unchanged&&q.events===1&&q.style===style&&q.critical===critical&&q.draw>0&&q.visible&&q.depthTest&&q.meshCount===1&&q.nativeActor==='ash_imp');if(q.surface)actual++;
  assert(q.point.every(Number.isFinite)&&q.foot.every(Number.isFinite));if(quality===0)assert(q.draw<=42&&!q.surface&&q.rayCount===0);
  if(screenshots){await p.waitForTimeout(120);await p.screenshot({path:rt.resultsDir+'/impact-'+style+'-contact.jpg',type:'jpeg',quality:94});}
  const a=await call('step',.10);assert(a.events===1&&a.draw<q.draw&&a.draw>0&&a.visible);if(screenshots&&style==='magic')await p.screenshot({path:rt.resultsDir+'/impact-magic-sparks.jpg',type:'jpeg',quality:94});
  const b=await call('step',.34);assert(b.events===0&&!b.visible&&b.draw===0);
 }
 assert(actual>=1,'At least one direct hit must ray-intersect the actual native creature. '+JSON.stringify(report));const c=await call('crowd');assert.equal(c.events,12);assert(c.rayCount===2&&c.draw<=12*14*6&&c.meshCount===1&&c.visible);
 const paused=await call('pause');assert.equal(paused.events,0);assert(!paused.visible&&paused.draw===0);const reduced=await call('reduced');assert.equal(reduced.events,0);assert(!reduced.visible&&reduced.draw===0);
 await call('restore');assert.deepEqual(errors,[]);if(screenshots)fs.writeFileSync(path.join(rt.resultsDir,'native-impact.json'),JSON.stringify({report,crowd:c,paused,reduced},null,2));console.log('Confirmed actual native hit, damage and combat RNG parity, depth-tested cap, quality tiers, expiry, pause, reduced motion passed.');
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
