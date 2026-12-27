const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const step=update;update=()=>{};
 window.__smith={
  enter(key,kit='',side='right'){
   closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=data.sculptureDetail=true;
   data.equipmentVersion=1;data.cleared=39;data.floor=40;data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;data.ore=24;
   data.tutorialSeen=data.onboardingDone=data.skillsNudgeSeen=true;
   normalizeZone();normalizeProgression();resetRun();data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;game.status='running';setScene(key);closeDrawer(false);hideOverlay(true);applyHudLayout();data.hudLayout.side=side;applyHudLayout();
   $('toastStack').replaceChildren();refreshUI();render();
  },
  ready(){return !!delve3D?.labor||!!delve3D?.laborFailed||delve3DFailed;},
  pose(phase){
   const key=game.scene;
   game.holdSkill=phase===null?null:key;
   const f=workshopAnimation(key,!!game.holdSkill,!!game.holdSkill);
   if(delve3D?.labor)delve3D.labor.motionStart=0;game.workVisualClock=(phase??0)/DeepwellAvatar.workRate(f.pose);
   refreshUI();render();const q=delve3D?.labor;
   if(!q)return {failed:!!delve3D?.laborFailed,scene:key};
   const tip=q.item.tip.getWorldPosition(new THREE.Vector3()),drop=tip.distanceTo(q.seat);
   const clip=tip.clone().project(q.camera),{heroX,feet,unit}=q.layout;
   const gap=Math.hypot(q.impact.x-(heroX-1.13*unit+(1+clip.x)*1.3*unit),q.impact.y-(feet-2.54*unit+(1-clip.y)*1.435*unit));
   const materials=q.prop.children.map(m=>m.material),paint=materials.filter(m=>m.map).length;
   return {key,kind:q.kind,drop,gap,paint,layout:q.layout,tip:tip.toArray(),phase:q.lastFrame?.phase,calls:delve3D.renderer.info.render.calls,serial:q.serial,dimension:[q.surface.width,q.surface.height],kit:q.hero.userData.kit};
  },
  returnToCombat(){game.holdSkill=null;setScene('combat');hideOverlay(true);refreshUI();render();return !delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const s=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(s.split(seam).length,2);
  rt.serveHTML(s.replace(seam,'('+fixture.toString()+')();'+seam));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1.5});
  p.on('pageerror',e=>{console.error(e.message.slice(0,230));errors.push(e.message)});p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,200));errors.push(m.text().slice(0,180));}});
  const call=(method,...args)=>p.evaluate(([method,args])=>window.__smith[method](...args),[method,args]);
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  for(const [width,height,key,kit,side] of [[390,844,'mine','','right'],[390,844,'forge','','right'],[320,568,'mine','melee_1','left'],[844,390,'forge','magic_2','left'],[1280,800,'mine','ranged_2','right']]){
   await p.setViewportSize({width,height});await call('enter',key,kit,side);await p.waitForFunction(()=>__smith.ready(),null,{timeout:90000});
   for(const phase of width===390?[null,.30,.625,.80]:[.625]){
    const q=await call('pose',phase);console.log(JSON.stringify(q));
    await p.screenshot({path:path.join(rt.resultsDir,'labor-'+key+'-'+width+'-'+(phase??'idle')+'.jpg'),type:'jpeg',quality:95});
    assert.ok(!q.failed&&q.key===key);assert.equal(q.kit,kit);
    if(phase===.625){assert.ok(q.drop<.001&&q.gap<.01);assert(q.paint>=1);}
   }
  }
  assert.ok(await call('returnToCombat'));assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
