// Inspect real combat captures and geometry, including after a change of
// clothes. Changing weapon or posing the actor must not redraw its face.
const {createRuntime}=require('./runtime.cjs'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function fixture(){
 window.__cameo={
  async start(){
   closeDrawer(false);hideOverlay(true);
   data=defaults();data.combatView3D=data.sculptureDetail=true;
   data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
   data.equipmentVersion=data.tierProgressionVersion=1;
   normalizeProgression();normalizeZone();resetRun();
   game.status='running';game.menuPaused=game.manualPaused=true;
   game.frame=2;game.enemies=[];game.camX=game.camY=game.player.x=game.player.y=0;
   setScene('combat',false);
   await Promise.all(['heroCombat','grove','forest'].map(k=>D3_SCULPTURE_ASSETS[k]?d3SculptureRequest(k):null));
   if(!d3SculptureReady('heroCombat'))throw Error('HD hero unavailable');
  },
  show([kit,helmet,weapon,hp,side]){
   data.ownedArmor=kit?[kit]:[];data.equippedArmor=kit;data.hideDelveHelmet=!helmet;data.weaponType=weapon;
   data.hudLayout.side=side;applyHudLayout();
   game.player.maxHp=hp>120?hp:120;game.player.hp=hp;game.frame+=.1;
   resize();refreshUI();render();
   const c=$('fieldPortrait'),r=c.getBoundingClientRect(),d=delve3D;
   if(!d?.player||d.player.parent!==d.actors||d.fieldStudio?.scene.children.includes(d.player))throw Error('Actor missing from live scene');
   const bytes=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
   let area=0,stamp=0;for(let i=3;i<bytes.length;i+=4){if(bytes[i]>127)area++;stamp=(stamp+bytes[i-3]*(i+1))%2147483647;}
   const box=selector=>{
    const el=document.querySelector(selector),q=el.getBoundingClientRect();
    return [q.left,q.top,q.right,q.bottom].map(Math.round);
   };
   const overlap=(a,b)=>Math.min(a[2],b[2])-Math.max(a[0],b[0])>1&&Math.min(a[3],b[3])-Math.max(a[1],b[1])>1;
   const warnings=[];
   for(const [a,b] of [['#fieldCameo','#hpLabel'],['#hpLabel','#runLevelLabel'],['#combatTopHUD .meters','.hud-resources'],['#combatTopHUD .meters','.hud-center'],['#combatTopHUD .meters','#idleWarning'],['#combatTopHUD .meters','#firstWeaponHint']]){
    if(document.querySelector(a)&&document.querySelector(b)&&overlap(box(a),box(b)))warnings.push([a,b,box(a),box(b)]);
   }
   return {stamp,area,mode:c.dataset.renderMode,size:Math.round(r.width),hp:$('hpLabel').textContent,wounded:$('combatTopHUD').classList.contains('wounded'),warnings};
  }
 };
}
(async()=>{
 const r=await createRuntime(),errors=[];
 try{
  const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(src.split(seam).length,2);
  r.serveHTML(src.replace(seam,()=> '('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await r.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/Battle portrait unavailable|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,190));});
  await p.goto(r.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__cameo.start());
  const issues=[],stamps=[];
  for(const [width,height,kit,weapon,hp,helmet=true,side='right'] of [
   [390,844,'','sword',120],[390,844,'','bow',25],[390,844,'ranged_3','bow',120],
   [320,480,'magic_3','staff',120],[320,568,'magic_3','staff',1234,false,'left'],
   [375,667,'melee_3','sword',120],[430,932,'magic_3','staff',1234],
   [568,320,'ranged_3','bow',120],[640,360,'magic_3','staff',120,true,'left'],
   [844,390,'ranged_3','bow',120,true,'left'],[1280,800,'melee_3','sword',120]]){
   await p.setViewportSize({width,height});
   const q=await p.evaluate(v=>__cameo.show(v),[kit,helmet,weapon,hp,side]);
   const name=[width,height,kit,weapon].join('-');stamps.push(q.stamp);
   console.log(name,JSON.stringify(q));
   if(q.warnings.length||q.mode!=='sculpture'||q.area<1800||q.size<28||q.wounded!==(hp===25))issues.push(name);
   await p.screenshot({path:path.join(r.resultsDir,'face-'+name+'.jpg'),quality:95});
   if(process.env.CAMEO_DETAIL){
    const data=await p.locator('#fieldPortrait').evaluate(c=>c.toDataURL().split(',')[1]);
    fs.writeFileSync(path.join(r.resultsDir,'stamp-'+name+'.png'),Buffer.from(data,'base64'));
   }
  }
  assert.equal(stamps[0],stamps[1]);assert.notEqual(stamps[0],stamps[2]);assert.notEqual(stamps[3],stamps[4]);
  assert.deepEqual(errors,[]);assert.deepEqual(issues,[]);
 }finally{await r.close();}
})().catch(e=>{console.error(e);process.exit(1)});
