// Check the six controller positions after the real native mixer, including
// same-time re-sampling, blend interruption and repeated inspection updates.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function windFixture(){
 const check=(pass,label)=>{if(!pass)throw Error(label)};

 window.__wind={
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

 verify(combat){
  const root=d3SculptureHero(d3HeroSpec(data),combat),u=root.userData;
  try{
   const joints=[];
   u.rig.traverse(o=>{if(o.isBone)joints.push(o);});
   check(joints.length===213,'Wrong skeleton');
   const snapshot=()=>joints.map(o=>o.position.clone());
   const changed=base=>joints.filter((o,i)=>!o.position.equals(base[i]));
   const untouched=(base,label)=>check(!changed(base).length,label);
   const poses=[...u.clips.keys()];
   let samples=0,peak=0;
   for(const clip of poses){
    d3SculpturePose(root,clip,.28,false);
    const base=snapshot(),should=clip==='drawn weapon'||clip==='forward'||clip.endsWith(' stance')||clip.endsWith(' advance');
    for(let i=0;i<8;i++){
     const active=d3TravelWind(root,i*.33);
     check(active===should,'Unexpected wind on '+clip);
     const different=changed(base);
     check(different.length===(should?6:0),'Unexpected edits on '+clip);
     for(const bone of different){
      check(/^clothstreamL0[123]0[01]$/.test(bone.name.replace(/[^a-zA-Z0-9]/g,'')),'Wrong joint');
      peak=Math.max(peak,bone.position.distanceTo(base[joints.indexOf(bone)]));
     }
     const sampled=snapshot();
     d3TravelWind(root,i*.33);untouched(sampled,'Same-time drift');
     d3TravelWind(root,i+.81,true);untouched(sampled,'Pause drift');
     d3TravelWind(root,i+.81,false,true);untouched(base,'Reduced motion moved cloth');
     samples++;
    }
   }
   check(peak>.03&&peak<.25,'Movement envelope '+peak);
   d3SculpturePose(root,'drawn weapon',.52,true);const original=snapshot();
   for(let i=0;i<30;i++){
    d3TravelWind(root,i/30);d3SculpturePose(root,'drawn weapon',.52,true);
    untouched(original,'Repeated idle input');
   }
   for(let i=0;i<45;i++){
    const t=i/30;
    d3SculptureMotion(root,['drawn weapon','forward','brace'][Math.floor(i/6)%3],t,true,t);
    const before=snapshot();
    d3TravelWind(root,t);d3TravelWindClear(root);
    untouched(before,'Blend reset');
   }
   d3SculpturePose(root,'drawn weapon',.52,true);
   const saved=snapshot();
   d3TravelWind(root,1.16);u.swordCue={seconds:0};
   check(!d3TravelWind(root,1.16),'Contact override');untouched(saved,'Contact drift');
   u.swordCue=null;
   for(const kind of ['mine','forge']){
    d3LaborPose(root,kind,.57);const tool=snapshot();
    check(!d3TravelWind(root,.34),'Work pose changed');untouched(tool,'Workshop drift');
   }
   d3LaborDispose(root);
   for(const pose of ['idle','walk','attack']){
    d3FittingPose(root,'sword',.27,pose,true);const still=snapshot();
    d3TravelWind(root,.63);d3FittingPose(root,'sword',.27,pose,true);
    untouched(still,'Inspection drift '+pose);
   }
   for(const kit of ['melee_1','magic_2','ranged_3']){
    const other=d3SculptureHero(d3HeroSpec({...data,equippedArmor:kit}),combat);
    d3SculpturePose(other,'drawn weapon',.53,true);
    check(!d3TravelWind(other,.31),'Unexpected clothing change '+kit);
    d3SculptureDispose(other);
   }
   return {combat,poses:poses.length,samples,peak};
  }finally{d3SculptureDispose(root);}
 },
 controls(){
   // Capture the controller deltas in unscaled model units. The native
   // review applies these to its high-density triangles on every pose.
   const root=d3SculptureHero(d3HeroSpec(data),false),u=root.userData,motion={};
   try{
    for(const name of ['drawn weapon','forward']){
     d3SculpturePose(root,name,.52,true);
     motion[name]=Array.from({length:300},(_,i)=>{
      check(d3TravelWind(root,i/30),'Inactive pose '+name);
      const deltas={};
      for(const j of u.travelWind.span){
       const bone='cloth.streamL.0'+(1+j.row)+'.0'+Number(j.edge>0);
       deltas[bone]=j.offset.toArray();
      }
      return deltas;
     });
    }
    return motion;
   }finally{d3SculptureDispose(root);}
 },
 capture([pose,t,angle,combat]){
  const root=d3SculptureHero(d3HeroSpec(data),combat);
  const q=d3FittingStart(initDelve3D());
  q.actor=root;q.scene.add(root);q.pose=pose;d3Fitting=q;
  try{
   d3SculptureEquip(root,'sword',1);
   d3FittingPose(root,'sword',0,pose,true);
   if(t!==null)check(d3TravelWind(root,t),'Moving sample was inactive');
   root.updateMatrixWorld(true);
   const canvas=document.createElement('canvas');
   d3FittingCapture(q,root,canvas,704,782,angle,false);
   const ctx=canvas.getContext('2d');ctx.globalCompositeOperation='destination-over';
   ctx.fillStyle='#172333';ctx.fillRect(0,0,704,782);
   return canvas.toDataURL('image/jpeg',.97).split(',')[1];
  }finally{d3FittingClose();}
 }
 };
}
function inject(html){
 if(html.includes('function d3TravelWind('))return html;
 for(const fn of ['d3SculpturePose','d3SculptureMotion']){
  const before=new RegExp('function '+fn+'\\([^)]*\\)\\{');
  assert.ok(before.test(html),'Missing '+fn);
  html=html.replace(before,m=>m+'d3TravelWindClear(root);');
 }
 return html;
}
(async()=>{
 const rt=await createRuntime(),errors=[],out=path.join(rt.resultsDir,'travel-wind');
 fs.mkdirSync(out,{recursive:true});
 try{
  const anchor='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const raw=inject(fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'));
  const library=raw.includes('function d3TravelWind(')?'':fs.readFileSync(path.join(__dirname,'../src/travel-wind.js'),'utf8');
  assert.equal(raw.split(anchor).length,2);
  rt.serveHTML(raw.replace(anchor,()=>library+'\n('+windFixture.toString()+')();'+anchor));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.setDefaultTimeout(120000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,500));});
  await p.goto(rt.baseURL);await p.click('#introDelve');
  await p.evaluate(()=>__wind.start());

  const results=[];
  for(const combat of [true,false]){
   const result=await p.evaluate(value=>__wind.verify(value),combat);
   console.log(result);results.push(result);
   assert.ok(result.samples>=168);
  }
  fs.writeFileSync(path.join(out,'motion.json'),JSON.stringify(await p.evaluate(()=>__wind.controls()))+'\n');
  for(const [name,pose,yaw,combat] of [['idle','idle',-.22,false],['walk','walk',2.72,true]]){
   for(const [frame,t] of [['rest',null],['rise',.78],['fall',2.04]]){
    const bytes=await p.evaluate(q=>__wind.capture(q),[pose,t,yaw,combat]);
    fs.writeFileSync(path.join(out,name+'-'+frame+'.jpg'),Buffer.from(bytes,'base64'));
   }
  }
  fs.writeFileSync(path.join(out,'audit.json'),JSON.stringify(results,null,2)+'\n');
  assert.deepEqual(errors,[]);
 }finally{
  if(errors.length)console.error(errors.slice(0,4));await rt.close();
 }
})().catch(error=>{console.error(error);process.exitCode=1;});
