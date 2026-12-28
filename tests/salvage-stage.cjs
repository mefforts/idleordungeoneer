const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 update=()=>{};
 window.__caravan={
  enter(key,kit,side){
   closeDrawer(false);hideOverlay(true);
   data=defaults();data.combatView3D=data.sculptureDetail=true;
   data.equipmentVersion=1;data.cleared=79;data.floor=80;
   data.tutorialSeen=data.onboardingDone=data.skillsNudgeSeen=true;
   normalizeZone();normalizeProgression();resetRun();game.status='running';
   data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;
   data[DISCIPLINES[disciplineFor(key)].xp]=skillXpThreshold(25);
   for(const res of ['scraps','opals','garnets','sapphires','ancientSalvage','enchantedSalvage'])data[res]=90;
   if(!canUseSkill(key))throw Error(key+' '+skillLockReason(key));
   setScene(key);closeDrawer(false);hideOverlay(true);
   data.hudLayout.side=side;applyHudLayout();
   $('toastStack').replaceChildren();refreshUI();render();
  },
  ready(){
   if(campArt[8]?.naturalWidth&&campArt[7]?.naturalWidth&&d3SculptureReady('heroCombat')){
    render();return delve3D?.labor?.key===game.scene||!!delve3D?.laborFailed||delve3DFailed;
   }
   return false;
  },
  pose(phase,mode='work'){
   const key=game.scene;
   data.reducedMotion=mode==='still';game.holdSkill=phase===null?null:key;
   const q=delve3D?.labor;
   if(!q)return {failed:true,key};
   const resources=()=>Object.keys(SKILLS[key].cost||{}).concat(SKILLS[key].resource,'gold',SKILLS[key].xp).map(n=>data[n]);
   const start=resources();
   const f=workshopAnimation(key,!!game.holdSkill,!!game.holdSkill);
   game.workVisualClock=(phase??0)/DeepwellAvatar.workRate(f.pose);
   game.workBonusReaction=mode==='bonus'?{key,age:.26,duration:1,variant:1,color:'#fff'}:null;
   q.motionStart=0;
   refreshUI();render();
   const serial=q.serial;render();
   if(serial!==q.serial||q.bonusHead?.active)throw Error('Repeated pose or head drift');
   if(JSON.stringify(start)!==JSON.stringify(resources()))throw Error('Visuals changed skill results');
   const tip=q.item.tip.getWorldPosition(new THREE.Vector3());
   const clip=tip.clone().project(q.camera),{heroX,feet,unit,w,left}=q.layout;
   const gap=Math.hypot(q.impact.x-(heroX-1.13*unit+(1+clip.x)*1.3*unit),q.impact.y-(feet-2.54*unit+(1-clip.y)*1.435*unit));
   const c=q.salvage,t=Math.round(q.lastFrame.phase*1e8)/1e8;
   const pivot=q.prop.userData.guide,local=a=>pivot.localToWorld(new THREE.Vector3(...a));
   const hold=q.hero.userData.labor.bones.get('weaponL').getWorldPosition(new THREE.Vector3());
   const guide=hold.distanceTo(local(c.shard?.grip||c.vise?.grip||c.relic?.pivot));
   const span=(points,a,b,frame)=>frame(points[0]).lerp(frame(points[1]),laborCurve(t,a,b)).distanceTo(tip);
   let error=null;
   if(c.shard){
    for(const i of [0,2]){
     const a=c.phases[i],b=c.phases[i+1];
     if(t>=a&&t<=b)error=span(c.pointsUV.slice(i,i+2),a,b,v=>local([...v,0]));
    }
   }else if(t>=c.phases[0]&&t<=c.phases[1]){
    error=span(c.points,c.phases[0],c.phases[1],c.vise?local:v=>q.prop.localToWorld(new THREE.Vector3(...v)));
   }
   let tris=0,paint=0;
   for(const m of q.prop.children){
    for(const attr of Object.values(m.geometry.attributes))if(!attr.array.every(Number.isFinite))throw Error(m.name+' invalid coordinates');
    tris+=m.geometry.attributes.position.count/3;if(m.material.map)paint++;
   }
   const right=w-(data.hudLayout.side==='right'?62:8)*w/Math.max(1,canvas.clientWidth);
   const margin=Math.min(q.impact.x-left,right-q.impact.x)/unit;
   return {key,kind:q.kind,kit:q.hero.userData.kit,t,error,guide,gap,margin,tris,paint,calls:delve3D.renderer.info.render.calls};
  },
  combat(){game.holdSkill=null;setScene('combat');hideOverlay(true);refreshUI();render();return !delve3D.renderer.domElement.classList.contains('hidden');}
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:1.5});
  p.on('pageerror',e=>{console.error(e.message.slice(0,180));errors.push(e.message)});
  p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,180));errors.push(m.text().slice(0,180))}});
  const call=(method,...args)=>p.evaluate(([method,args])=>window.__caravan[method](...args),[method,args]);
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const scenes=[
   [390,844,'scavenge','scavenge','', 'right',[null,.234375,.5,.625,.8125]],
   [390,844,'relicClean','clean','', 'right',[null,.25,.625,.9375]],
   [390,844,'polish','polish','', 'right',[null,.375,.625,.75]],
   [320,568,'ancientScavenge','scavenge','melee_2','left',[.6875]],
   [844,390,'cleanAncient','clean','magic_1','right',[.25]],
   [390,844,'garnetSearch','clean','ranged_1','left',[.6875]],
   [1280,800,'garnetCut','polish','ranged_3','right',[.625]],
   [390,844,'deepScavenge','scavenge','magic_3','left',[.8125]],
   [390,844,'restoreEnchanted','clean','melee_3','right',[.9375]],
   [844,390,'sapphireSearch','clean','ranged_2','left',[.625]],
   [390,844,'sapphireCut','polish','magic_2','left',[.625]]
  ];
  for(const [width,height,key,kind,kit,side,stops] of scenes){
   await p.setViewportSize({width,height});await call('enter',key,kit,side);
   await p.waitForFunction(()=>__caravan.ready(),null,{timeout:90000});
   for(const phase of stops){
    const q=await call('pose',phase);console.log(JSON.stringify(q));
    await p.screenshot({path:path.join(rt.resultsDir,'caravan-'+key+'-'+width+'-'+(phase??'idle')+'.jpg'),type:'jpeg',quality:95,timeout:120000});
    assert.ok(!q.failed&&q.key===key);assert.equal(q.kind,kind);assert.equal(q.kit,kit);
    assert(Math.abs(q.t-(phase??0))<1e-5,'unexpected work phase');
    assert(q.guide<.002&&q.gap<.01&&q.margin>.04,'hand or tool left its guide');
    if(q.error!==null)assert(q.error<.0015,'edge missed the workpiece');
    assert(q.paint>=2&&q.tris<14000);
   }
   if(kit===''){
    assert.equal((await call('pose',.25,'still')).t,0);
    assert((await call('pose',.625,'bonus')).guide<.002);
   }
  }
  assert(await call('combat'));assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
