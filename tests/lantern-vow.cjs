// The starter kit is checked at its gameplay resolution and in the same
// native lighting used by Inspect. No alternate cameras or flat stand-ins.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function travelFixture(){
 const check=(pass,label)=>{if(!pass)throw Error(label)};
 const count=m=>(m.geometry.index?.count||m.geometry.attributes.position.count)/3;
 window.__vow={
  async start(){
   closeDrawer(false);hideOverlay(true);data=defaults();data.weaponType='sword';data.equippedArmor='';data.hideDelveHelmet=true;
   data.combatView3D=data.sculptureDetail=true;
   data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
   data.equipmentVersion=data.tierProgressionVersion=1;normalizeProgression();normalizeZone();resetRun();
   game.status='running';game.menuPaused=game.manualPaused=true;
   game.frame=2;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;
   setScene('combat',false);render();
   await Promise.all(['hero','heroCombat'].map(k=>d3SculptureRequest(k)));
   for(const k of ['hero','heroCombat'])check(d3SculptureReady(k),k);
  },
 field([vx,vy,weapon]){
   Object.assign(data,{weaponType:weapon,equippedArmor:'',hideDelveHelmet:true});
   Object.assign(game.player,{vx,vy,aimTarget:null,attackPose:0});
   game.frame+=.3;render();
   const actor=delve3D.player,u=actor.userData;
   check(u.geometryTier==='combat'&&!u.kit&&u.wardrobe==='wayfarer','Missing travel kit');
   let triangles=0;u.rig.traverseVisible(m=>{if(m.isMesh)triangles+=count(m)});
   check(triangles>8000&&triangles<42000,'Travel density '+triangles);
   return {triangles,animation:u.animation,weapon:u.weapon};
 },
 inspect([angle,pose,combat,near,weapon]){
   const root=d3SculptureHero(d3HeroSpec(data),combat),u=root.userData;
   const d=initDelve3D(),q=d3FittingStart(d);q.actor=root;q.scene.add(root);q.pose=pose;d3Fitting=q;
   try{
    d3SculptureEquip(root,weapon,1);
    check(u.face.size===8&&u.clips.size>=21,'Missing face or motion');
    const parts=['neck','cloak','shoulders.L','shoulders.R'];
    let triangles=0,groups=0;
    for(const part of parts){
     const s=u.slots.find(o=>o.userData.asset_set==='wayfarer'&&o.userData.equip_slot===part);
     check(s?.visible,'Hidden slot '+part);
     s.traverseVisible(m=>{
       if(!m.isSkinnedMesh)return;
       check(m.skeleton.bones.length===213,'Skin remap');
       check(m.material.userData.actorLighting,'No actor light');
       triangles+=count(m);groups++;
       for(const attr of ['position','uv','normal','skinIndex','skinWeight']){
        const stream=m.geometry.attributes[attr];
        check(stream&&stream.array.every(Number.isFinite),'Invalid '+attr);
       }
     });
    }
    d3FittingPose(root,weapon,.39,pose,true);
    const w=616,h=674,canvas=document.createElement('canvas');
    d3FittingCapture(q,root,canvas,w,h,angle,near);
    const ctx=canvas.getContext('2d'),image=ctx.getImageData(0,0,w,h);
    let painted=0;for(let i=3;i<image.data.length;i+=4)painted+=Number(image.data[i]>200);
    check(painted>8000,'Empty viewport');
    ctx.globalCompositeOperation='destination-over';ctx.fillStyle='#172333';ctx.fillRect(0,0,w,h);
    return {image:canvas.toDataURL('image/jpeg',.965).split(',')[1],triangles,groups,painted,animation:u.animation};
   }finally{d3FittingClose();}
 }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[],out=path.join(rt.resultsDir,'lantern-vow');
 fs.mkdirSync(out,{recursive:true});
 try{
  const anchor='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  assert.equal(raw.split(anchor).length,2);rt.serveHTML(raw.replace(anchor,()=>'('+travelFixture.toString()+')();'+anchor));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.setDefaultTimeout(120000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,500));});
  await p.goto(rt.baseURL);await p.click('#introDelve');
  await p.evaluate(()=>__vow.start());

  const results=[];
  for(const [name,vx,vy,weapon] of [['idle-phone',0,0,'sword'],['run-phone',-40,-100,'sword'],['side-phone',90,0,'sword'],['bow-phone',0,0,'bow']]){
   const report=await p.evaluate(v=>__vow.field(v),[vx,vy,weapon]);
   await p.screenshot({type:'jpeg',quality:96,path:path.join(out,name+'.jpg')});
   results.push({name,...report});
  }
  for(const [name,yaw,pose='idle',combat=false,near=false,weapon='sword'] of [
   ['front',-.18],['back',2.84],['oak',-.82],['close',-.51,'idle',false,true],['nape',-2.45,'idle',false,true],
   ['stride',-2.63,'walk'],['strike',.55,'attack'],['draw',.52,'attack',false,false,'bow'],
   ['mine',1.1,'mine'],['smith',-.84,'smith'],['combat',-.33,'idle',true],['cloak',2.84,'walk',true]
  ]){
   const {image,...report}=await p.evaluate(q=>__vow.inspect(q),[yaw,pose,combat,near,weapon]);
   fs.writeFileSync(path.join(out,name+'.jpg'),Buffer.from(image,'base64'));
   results.push({name,pose,yaw,combat,near,...report});console.log(name,report);
  }
  fs.writeFileSync(path.join(out,'poses.json'),JSON.stringify(results,null,2)+'\n');
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
