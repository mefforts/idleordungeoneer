// Render twelve named guardians in matching, deterministic portrait encounters.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const stages=['grove','foundry','landmarks','rift'],bestiaries=['forest','emberCreatures','cryptCreatures','riftCreatures'];
 let kind,tier=2,seed=3471,boss;
 const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 Math.random=random;
 d3UpdateBudget=d=>{d.gpuQuality=tier};
 function stage(k){
  kind=k;seed=3471;
  closeDrawer(false);hideOverlay(true);data=defaults();data.floor=zoneEnd(k);data.cleared=data.floor-1;
  Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,onboardingDone:true,
   masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true,combatLanguageTipSeen:true});
  normalizeProgression();normalizeZone();data.zone=emptyZone();resetRun();startFloor();
  data.ownedArmor=['melee_1'];data.equippedArmor='melee_1';data.weaponType='sword';
  game.enemies=[];game.particles=[];game.shake=0;game.camX=game.camY=0;game.frame=2.43;
  game.player.facing=-1;delveCameraState=null;
  setScene('combat',false);$('toastStack').replaceChildren();
  game.phase=0;game.phaseKills=0;refreshUI();render();
  const initial=D3_WARDENS.map(r=>D3_SCULPTURE_ASSETS[r.catalog].state);
  game.phaseKills=1;if(kind===2)game.phase=4;
  render();
  return initial;
 }
 function ready(){return d3SculptureReady(D3_WARDENS[kind].catalog)&&d3SculptureReady('heroCombat')&&d3SculptureReady(stages[kind])&&d3SculptureReady(bestiaries[kind])&&
  (kind!==0||d3SculptureReady('guardians')&&d3SculptureReady('understory'))&&(kind!==2||d3SculptureReady('regent'))&&
  !!d3SculptureFloor(3,kind)&&delve3D&&!delve3D.sculptureFailed&&!delve3DFailed}
 function show(i,ability='',quality=2){
  seed=3471;tier=quality;resize();delve3D.staticTag='';delveCameraState=null;
  Object.assign(game,{phase:1+i*2,phaseTime:1,phaseTarget:1,phaseKills:0,themedEvents:[],hostileShots:[],particles:[],hazards:[],enemies:[],
   camX:0,camY:0,boss:null,floaters:[],counterEffects:[],totems:[],frame:1.42});
  Object.assign(game.player,{x:0,y:76,vx:0,vy:0,aimTarget:null,attackPose:0,invuln:0,stagger:0,hitPose:0,facing:-1});
  boss=spawnEnemy(true,i);Object.assign(boss,{x:0,y:-46,boss:true,elite:false,champion:false,biome:kind,
    name:biome().boss[i],bossIndex:i,hp:1000,maxHp:1000,speed:0,cast:null,contact:0,wobble:0,stagger:0,castCooldown:1e6,hitPose:0});
  game.boss=boss;
  if(ability){boss.phaseQueue=[ability];if(!beginBossCast(boss))throw Error('no '+ability);boss.cast.windup=boss.cast.total*.42}
  for(const [v,x,y] of [[2,-87,-36],[1,85,16],[4,-67,79],[0,66,117]]){
    const add=spawnEnemy();Object.assign(add,{x,y,biome:kind,boss:false,bossElite:false,elite:false,champion:false,visualType:v,
      rad:14,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:v*.4,hitPose:0});
  }
  refreshUI();render();
  const d=delve3D,actor=d.actorMap.get(boss);
  return {kind,band:zoneVisualBand(),floor:zoneStage(),wave:game.phase+1,boss:boss.name,ability:boss.cast?.type,quality:d.gpuQuality,calls:d.renderer.info.render.calls,tri:d.renderer.info.render.triangles,
   height:actor.userData.height,form:actor.userData.sculpture||'batch',actors:[...d.actorMap.values()].map(a=>a.userData.species||a.userData.sculpture||'batch')};
 }
 function measure(){
  // Depth-test the visible, posed game meshes in three flat ID colours.
  // Camera framing is untouched. Omit HUD, environmental art and contact shadows.
  const d=delve3D,r=d.renderer,W=390,H=844,probe=new THREE.Scene(),target=new THREE.WebGLRenderTarget(W,H);
  probe.background=new THREE.Color(0x000000);
  const mats=[0xff0000,0x00ff00,0x0000ff].map(color=>new THREE.MeshBasicMaterial({color,side:THREE.DoubleSide}));
  const geometry=mats.map(()=>({triangles:0,skinned:0,vertices:0,parts:0}));
  function collect(root,k){
   root.traverseVisible(o=>{
    if(!o.isMesh||o.material===d.shadowMat||o.material.opacity===0||o.material.blending===THREE.AdditiveBlending)return;
    const m=o.isSkinnedMesh?new THREE.SkinnedMesh(o.geometry,mats[k]):new THREE.Mesh(o.geometry,mats[k]);
    m.matrixAutoUpdate=false;m.matrix.copy(o.matrixWorld);m.frustumCulled=false;
    if(o.isSkinnedMesh){m.skeleton=o.skeleton;m.bindMatrix.copy(o.bindMatrix);m.bindMatrixInverse.copy(o.bindMatrixInverse);m.bindMode=o.bindMode}
    if(o.morphTargetInfluences)m.morphTargetInfluences=o.morphTargetInfluences;
    probe.add(m);
    const row=geometry[k];row.triangles+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;
    row.vertices+=o.geometry.attributes.position.count;row.parts++;if(o.isSkinnedMesh)row.skinned++;
   })
  }
  collect(d.player,0);for(const [e,actor] of d.actorMap)collect(actor,e===boss?1:2);
  const previous=r.getRenderTarget(),pixels=new Uint8Array(W*H*4);
  try{r.setRenderTarget(target);r.render(probe,d.camera);r.readRenderTargetPixels(target,0,0,W,H,pixels)}
  finally{r.setRenderTarget(previous);target.dispose();mats.forEach(m=>m.dispose())}
  const counts=[0,0,0],boxes=counts.map(()=>[W,H,0,0]);
  for(let j=0;j<W*H;j++)for(let k=0;k<3;k++)if(pixels[j*4+k]>127){
   counts[k]++;const x=j%W,y=H-1-Math.floor(j/W),b=boxes[k];
   b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.max(b[2],x);b[3]=Math.max(b[3],y);
  }
  return {counts,boxes,geometry,pct:counts.map(n=>+(n*100/(W*H)).toFixed(2))};
 }
 function testStrike(){
  const d=delve3D,u=d.actorMap.get(boss).userData,p=game.player;
  const cast=boss.cast;
  if(cast.type!=='cleave')throw Error('expected a sweep warning');
  const original=cast.angle,face=Math.atan2(Math.cos(original),Math.sin(original)*DELVE_3D_Z);
  const pose=dt=>{
   game.frame+=dt;tickBossSpecial(boss,dt);render();
   return {face:u.body.rotation.y,clip:u.animation,fraction:u.action.time/u.action.getClip().duration};
  };
  // The entire lower-body capsule must clear the edge, including boots.
  const hp=p.hp;
  p.x=-113;p.y=-17;
  if(cleaveContains(p,cast))throw Error('failed to leave attack area');
  const corner=pose(cast.windup-.012);
  const contact=pose(.0121);
  const recover=pose(.14);
  boss.stagger=.6;const cancel=pose(.01);
  if(p.hp!==hp)throw Error('sidestep still took damage');
  return {face,original,angle:cast.angle,contact,corner,recover,cancel,resolved:cast.resolved,strike:u.strike};
 }
 window.__late={stage,show,ready,measure,testStrike};
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const base=fs.readFileSync('index.html','utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert(base.includes(seam));rt.serveHTML(base.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.25,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>{errors.push(e.message);console.log('error',e.message)});
  p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const expected=[
   ['root_sentinel','bramble_warden','elder_grove'],
   ['cinder_guard','ash_knight','magma_heart'],
   ['crypt_keeper','spectral_knight','regent'],
   ['rift_watcher','star_eater','unmade']
  ];
  for(let kind=0;kind<4;kind++){
   const initial=await p.evaluate(k=>__late.stage(k),kind);
   assert(initial.slice(kind).every(v=>v==='idle'),JSON.stringify(initial));
   await p.waitForFunction(()=>__late.ready(),null,{timeout:120000});
   for(let i=0;i<3;i++){
    const id=expected[kind][i];
    const row=await p.evaluate(i=>__late.show(i),i);
    assert.equal(row.form,id==='regent'?'regent':'guardian');
    assert.equal(row.actors[0],id);assert(row.actors.slice(1).every(a=>a!=='batch'));
    const area=await p.evaluate(()=>__late.measure());
    assert(area.pct[0]>.55&&area.pct[1]>1.1&&area.pct[1]<17,JSON.stringify({id,area}));
    if(id==='regent')assert(area.pct[1]>4.0,'Sovereign is smaller than his retainers');
    assert(area.geometry[1].skinned&&area.geometry[1].skinned===area.geometry[1].parts,id);
    assert(area.boxes[1][1]>82&&area.boxes[1][0]>2&&area.boxes[1][2]<388,JSON.stringify({id,area}));
    const snap=s=>p.screenshot({timeout:90000,path:rt.resultsDir+'/'+id+'-'+s+'.jpg',type:'jpeg',quality:94});
    await snap('hold');
    await p.evaluate(i=>__late.show(i,'cleave'),i);
    await snap('sweep');
    const a=await p.evaluate(()=>__late.testStrike());
    assert.equal(a.angle,a.original);
    assert(a.resolved);
    for(const sample of [a.corner,a.contact,a.recover]){
     assert.equal(sample.clip,id==='regent'?'oath cleave':'attack');
     assert(Math.abs(sample.face-a.face)<.001,JSON.stringify(a));
    }
    assert(a.corner.fraction<a.contact.fraction&&a.contact.fraction<a.recover.fraction,JSON.stringify(a));
    assert(Math.abs(a.contact.fraction-a.strike)<.002,JSON.stringify(a));
    if(id!=='regent')assert.equal(a.cancel.clip,'stagger');
    assert.deepEqual(errors,[]);
    console.log(id,area.pct,'hero, boss, pack coverage in percent',area.geometry[1].triangles,'visible boss triangles');
   }
  }
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
