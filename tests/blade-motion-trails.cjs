const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realRender=render;
 window.__bladeReview={
  set(style){
   render=realRender;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(2,sampleFloorStage(2,2));data.cleared=data.floor-1;data.combatView3D=true;data.sculptureDetail=true;data.combatFraming='detail';data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=data.skillsNudgeSeen=true;data.equipmentVersion=1;data.tierProgressionVersion=1;
   normalizeProgression();normalizeZone();resetRun();data.weaponType=style;game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.player.invuln=0;game.player.x=0;game.player.y=42;game.camX=game.camY=0;game.enemies=[];game.frame=5;setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();
  },
  ready(){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.player?.userData.geometryTier==='combat'&&!delve3DFailed&&!delve3D.sculptureFailed;},
  capture(style,quality=2){
   render=()=>{};const d=delve3D,root=d.player,p=game.player;d.gpuQuality=quality;
   d3SculptureEquip(root,style,1);root.userData.body.rotation.y=.48;d3ClearBladeTrail(d);if(d.bladeTrail)d.bladeTrail.root=null;
   const nativeTip=d3ActualBladeTip(root,style);
   if(!nativeTip)return {error:'no actual tip',boneNames:root.userData.rig.children.map(o=>o.name),slots:root.userData.slots.filter(o=>o.userData.asset_set==='weapons').map(o=>({name:o.name,slot:o.userData.equip_slot,visible:o.visible}))};
   let last=null,distance=0,counts=[];
   const save=JSON.stringify(data),hp=p.hp,n=game.swings.length;
   for(let i=0;i<9;i++){
    const phase=.15+i*.047;game.frame=5+i*.016;p.attackPose=.38*(1-phase);
    d3SculpturePose(root,d3HeroMotion(root,style,2),phase,false);
    d3UpdateBladeTrail(d,false);
    const current=d3BladeSample(root,nativeTip,style,game.frame);if(last)distance+=last.point.distanceTo(current.point);last=current;
    counts.push(d.bladeTrail.mesh.geometry.drawRange.count);
   }
   const q=d.bladeTrail,info={style,quality,tipLength:nativeTip.length,meshName:nativeTip.mesh.name,index:nativeTip.index,vertexCount:nativeTip.mesh.geometry.attributes.position.count,samples:q.samples.length,drawCount:q.mesh.geometry.drawRange.count,distance,counts,visible:q.mesh.visible,oneMesh:d.scene.children.filter(o=>o.name==='native-blade-motion-ribbon').length,stableData:save===JSON.stringify(data)&&p.hp===hp&&game.swings.length===n};
   d.renderer.render(d.scene,d.camera);return info;
  },
  noTrail(){d3ClearBladeTrail(delve3D);delve3D.renderer.render(delve3D.scene,delve3D.camera);return !delve3D.bladeTrail.mesh.visible;},
  pause(){d3UpdateBladeTrail(delve3D,true);return !delve3D.bladeTrail.mesh.visible;},
  restore(){game.player.attackPose=0;render=realRender;realRender();}
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(src.split(seam).length,2);
 rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__bladeReview&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
 const call=(name,...args)=>p.evaluate(({name,args})=>__bladeReview[name](...args),{name,args});
 for(const style of ['sword','shield','greatsword','polearm']){
  await call('set',style);await p.waitForFunction(()=>__bladeReview.ready(),null,{timeout:120000});await p.waitForTimeout(1300);
  let info=await call('capture',style,2);console.log('BLADE RIBBON',JSON.stringify(info));assert(!info.error,JSON.stringify(info));assert(info.tipLength>9&&info.tipLength<180);assert(info.distance>10&&info.samples>=3&&info.samples<=11);assert(info.drawCount>0&&info.drawCount<=60&&info.visible&&info.oneMesh===1&&info.stableData);
  await p.waitForTimeout(160);await p.screenshot({path:rt.resultsDir+'/blade-'+style+'-after.png'});
  assert(await call('noTrail'));await p.waitForTimeout(160);await p.screenshot({path:rt.resultsDir+'/blade-'+style+'-before.png'});
  info=await call('capture',style,0);assert(info.samples<=6&&info.drawCount<=30);assert(await call('pause'));await call('restore');
 }
 assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
