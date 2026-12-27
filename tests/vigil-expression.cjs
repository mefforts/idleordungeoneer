// Inspect the native head on the running game lighting, face controls and dyes.
// The catalog contains no independent facial actor or additional skin palettes.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function portraitFixture(){
 const check=(value,why)=>{if(!value)throw Error(why)};
 const hair=['#74513b','#3f3332','#a75f41','#d8d2b9','#655374','#c59650'];
 const skin=['#e3b18a','#bc8068','#80513f','#684737','#ce9876','#f1d6bc'];
 const eyes=['#2387aa','#8564c1','#3f9d6e','#b78b42','#546b9b','#4aaeb2'];
 window.__portrait={
  async start(){
   closeDrawer(false);hideOverlay(true);data=defaults();
   data.combatView3D=data.sculptureDetail=true;
   data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
   data.equipmentVersion=data.tierProgressionVersion=1;normalizeProgression();normalizeZone();resetRun();
   game.status='running';game.menuPaused=game.manualPaused=true;
   game.frame=2;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;
   setScene('combat',false);render();
   await Promise.all(['hero','heroCombat'].map(k=>d3SculptureRequest(k)));
   for(const k of ['hero','heroCombat'])check(d3SculptureReady(k),k);
  },
  draw([style,angle,expression,combat]){
   const look=DeepwellAvatar.normalizeCustom({...data.custom,hair:style,hairColor:hair[style],skinColor:skin[style],eyeColor:eyes[style],eyes:style%4});
   const spec=d3HeroSpec({custom:look,hideDelveHelmet:true,equippedArmor:''});
   const root=d3SculptureHero(spec,combat),u=root.userData;
   const d=initDelve3D();
   const q=d3FittingStart(d);q.actor=root;q.scene.add(root);q.pose='idle';d3Fitting=q;
   try{
    d3SculptureEquip(root,'none',1);
    check(u.face.size===8&&u.clips.size>=21,'Face or actions missing');
    const head=u.slots.find(o=>o.userData.asset_set==='base'&&o.userData.equip_slot==='head');
    check(head&&head.visible,'Missing head');
    const colors=new Set();let tris=0,mats=0;
    head.traverseVisible(o=>{
     if(!o.isSkinnedMesh)return;
     const m=o.material,g=o.geometry;
     check(m.userData.actorLighting,'Preview skipped actor lighting');
     colors.add(m.name);tris+=g.index.count/3;mats++;
     check(o.skeleton.bones.length===213,'Changed joint count');
     for(const key of ['position','skinIndex','normal','skinWeight']){
      const attr=g.getAttribute(key);
      check(attr&&attr.array.every(Number.isFinite),'Invalid '+key);
     }
    });
    check(tris>2000&&tris<(combat?5200:33500),'Unexpected head density '+tris);
    for(const term of ['iris','complexion','catchlight','mouth seam','inked lid'])check([...colors].some(s=>s.toLowerCase().includes(term)),term);
    d3FittingPose(root,'sword',0,'idle',true);
    const time=expression==='blink'?3.18:1;
    const mood=expression==='blink'?'victory':expression;
    const read=()=>Array.from(u.face.values(),o=>[o.bone.position.y,o.bone.scale.y]);
    const apply=()=>{
     d3FacePose(root,time,0,0,false);
     check(d3VigilMood(root,mood,1),'Missing expression '+mood);
    };
    d3FacePose(root,time,0,0,false);
    const baseline=JSON.stringify(read());
    check(!d3VigilMood(root,mood,0)&&!d3VigilMood(root,'unknown',1)&&!d3VigilMood(root,mood,NaN),'Invalid mood changed the pose');
    check(JSON.stringify(read())===baseline,'Zero weight or invalid key moved a joint');
    apply();
    const state=JSON.stringify(read());
    check(state!==baseline,'Expression did not move any joint');
    for(let i=0;i<8;i++)apply();
    check(JSON.stringify(read())===state,'Accumulated pose drift');
    root.updateMatrixWorld(true);
    for(const side of ['L','R']){
     const eyelid=u.face.get('faceeye'+side);
     check(eyelid&&(['blink','defeated'].includes(expression)?eyelid.bone.scale.y<.04:eyelid.bone.scale.y>.07),'Eyelid '+side);
    }
    const canvas=document.createElement('canvas');d3FittingCapture(q,root,canvas,688,750,angle,true);
    const ctx=canvas.getContext('2d'),image=ctx.getImageData(0,0,688,750);
    let painted=0;for(let i=3;i<image.data.length;i+=4)painted+=Number(image.data[i]>200);
    check(painted>34000,'Empty portrait');
    ctx.globalCompositeOperation='destination-over';ctx.fillStyle='#172333';ctx.fillRect(0,0,688,750);
    return {image:canvas.toDataURL('image/jpeg',.965).split(',')[1],tris,mats,painted};
   }finally{d3FittingClose();}
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[],out=path.join(rt.resultsDir,'vigil-expression');
 fs.mkdirSync(out,{recursive:true});
 try{
  const anchor='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const library=raw.includes('function d3VigilMood(')?'':fs.readFileSync(path.join(__dirname,'../src/vigil-expression.js'),'utf8');
  assert.equal(raw.split(anchor).length,2);
  rt.serveHTML(raw.replace(anchor,()=>library+'\n('+portraitFixture.toString()+')();'+anchor));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.setDefaultTimeout(120000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,500));});
  await p.goto(rt.baseURL);await p.click('#introDelve');
  await p.evaluate(()=>__portrait.start());
  const results=[];
  for(const [name,style,yaw,expression='idle',combat=false] of [
   ['portrait',0,-.04],['quarter',0,.66],['profile',0,-1.25],['blink',0,-.08,'blink'],
   ['focus',0,-.04,'focus'],['victory',0,-.04,'victory'],['defeated',0,-.04,'defeated'],
   ['combat',0,.34,'idle',true],['combat-focus',0,.50,'focus',true],['combat-defeated',0,-.34,'defeated',true],
   ['joy',0,.45,'victory'],['resolve',0,-.52,'focus'],['defeat',0,.45,'defeated'],
   ['crop',2,.4],['swept',3,-.21,'focus'],['knot',5,-.16,'victory']
  ]){
   const {image,...report}=await p.evaluate(q=>__portrait.draw(q),[style,yaw,expression,combat]);
   fs.writeFileSync(path.join(out,name+'.jpg'),Buffer.from(image,'base64'));
   results.push({name,style,yaw,expression,combat,...report});console.log(name,report);
  }
  fs.writeFileSync(path.join(out,'portraits.json'),JSON.stringify(results,null,2)+'\n');
  assert.deepEqual(errors,[]);
 }finally{
  if(errors.length)console.error(errors.slice(0,4));await rt.close();
 }
})().catch(error=>{console.error(error);process.exitCode=1});
