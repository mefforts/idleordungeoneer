const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 update=()=>{};
 window.__woven={
  enter(key,kit='',side='right'){
   closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=data.sculptureDetail=true;
   data.equipmentVersion=1;data.cleared=39;data.floor=40;data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;data.cloth=40;data.scraps=40;data.ore=24;data.logs=data.willowLogs=40;data.bars=24;
   data.tutorialSeen=data.onboardingDone=data.skillsNudgeSeen=true;
   normalizeZone();normalizeProgression();resetRun();data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;game.status='running';data.wardingXp=skillXpThreshold(25);setScene(key);closeDrawer(false);hideOverlay(true);applyHudLayout();data.hudLayout.side=side;applyHudLayout();
   $('toastStack').replaceChildren();refreshUI();render();
  },
  ready(){if(campArt[6]?.naturalWidth&&campArt[7]?.naturalWidth&&d3SculptureReady('heroCombat'))render();return delve3D?.labor?.key===game.scene||!!delve3D?.laborFailed||delve3DFailed;},
  pose(phase){
   const key=game.scene;
   game.holdSkill=phase===null?null:key;
   const action=workshopAnimation(key,!!game.holdSkill,!!game.holdSkill);
   if(delve3D?.labor)delve3D.labor.motionStart=0;game.workVisualClock=(phase??0)/DeepwellAvatar.workRate(action.pose);
   refreshUI();render();const q=delve3D?.labor;
   if(!q)return {failed:!!delve3D?.laborFailed,scene:key};
   const tip=q.item.tip.getWorldPosition(new THREE.Vector3()),drop=tip.distanceTo(q.seat);
   const clip=tip.clone().project(q.camera),{heroX,feet,unit}=q.layout;
   const gap=Math.hypot(q.impact.x-(heroX-1.13*unit+(1+clip.x)*1.3*unit),q.impact.y-(feet-2.54*unit+(1-clip.y)*1.435*unit));
   const materials=q.prop.children.map(m=>m.material),paint=materials.filter(m=>m.map).length;
   const c=D3_WARDING_CATALOG[q.kind].contact,rot=q.hero.rotation.y,Y=new THREE.Vector3(0,1,0);
   const vector=v=>new THREE.Vector3(...v),f=q.lastFrame.phase;
   let error=null,delta=0;
   if(c.beater){
    const b=c.beater;
    const reed=q.prop.userData.reed[0];
    delta=reed.position.z;
    const travel=laborReturn(f,b.phases);
    if(Math.abs(delta-(b.toPoint[2]-b.fromPoint[2])*travel)>1e-6)throw Error('beater registration');
    const h=c.shuttle;
    if(f>=h.phases[0]&&f<=h.phases[2]){
     const pt=vector(h.fromPoint).lerp(vector(h.toPoint),laborReturn(f,h.phases)).addScaledVector(vector(h.axis),h.tip);
     error=pt.applyAxisAngle(Y,rot).distanceTo(tip);
    }
   }else{
    for(let i=0;i<4;i++)if(f>=c.phases[i]&&f<=c.phases[i+1]){
     const v=laborCurve(f,c.phases[i],c.phases[i+1]);
     const pt=vector(c.points[i]).lerp(vector(c.points[i+1]),v);
     error=pt.applyAxisAngle(Y,rot).distanceTo(tip);
    }
   }
   const geometry=q.prop.children.map(m=>m.geometry);
   if(geometry.some(g=>!g.getAttribute('position').array.every(Number.isFinite)))throw Error('invalid workshop geometry');
   const tris=geometry.reduce((a,g)=>a+(g.index?.count||g.getAttribute('position').count)/3,0);
   return {key,kind:q.kind,drop,gap,paint,error,tris,delta,phase:f,kit:q.hero.userData.kit,calls:delve3D.renderer.info.render.calls};
  },
  returnToCombat(){game.holdSkill=null;setScene('combat');hideOverlay(true);refreshUI();render();return !delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const s=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(s.split(seam).length,2);
  rt.serveHTML(s.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1.5});
  p.on('pageerror',e=>{console.error(e.message.slice(0,230));errors.push(e.message)});p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,200));errors.push(m.text().slice(0,180));}});
  const call=(method,...args)=>p.evaluate(([method,args])=>window.__woven[method](...args),[method,args]);
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  for(const [width,height,key,kit,side] of [[390,844,'ward','','right'],[390,844,'rune','','right'],[320,568,'ward','melee_2','left'],[844,390,'rune','magic_1','left'],[1280,800,'ward','ranged_3','right']]){
   await p.setViewportSize({width,height});await call('enter',key,kit,side);await p.waitForFunction(()=>__woven.ready(),null,{timeout:90000});
   const stops=key==='ward'?[null,.125,.3125,.5,.625,.75,.82]:[null,.1875,.34375,.5,.65625,.78,.8125];
   for(const phase of width===390?stops:[.5]){
    const q=await call('pose',phase);console.log(JSON.stringify(q));
    await p.screenshot({path:path.join(rt.resultsDir,'moth-'+key+'-'+width+'-'+(phase??'idle')+'.jpg'),type:'jpeg',quality:95});
    assert.ok(!q.failed&&q.key===key);assert.equal(q.kit,kit);assert.equal(q.kind,key);
    if(q.error!==null)assert.ok(q.error<.002,'edge missed its guide');
    if(phase===.75)assert.ok(q.delta<-.25);
    assert.ok(q.gap<.01&&q.paint>=2&&q.tris<16000);
   }
  }
  assert.ok(await call('returnToCombat'));assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
