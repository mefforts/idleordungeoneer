// Capture the same armed, stationary, single-target strike at 30 samples/s.
// The animation can anticipate. Only the real attack may cause a hit.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let enemy,tip,hero,seed=4027;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 window.__timing={
  setup(){
   closeDrawer(false);hideOverlay(true);data=defaults();
   Object.assign(data,{floor:1,cleared:0,combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',weaponType:'sword',autoBattle:false,
    tutorialSeen:true,onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();resetRun();
   Object.assign(game,{camX:0,camY:0,scene:'combat',status:'running',manualPaused:false,menuPaused:false,phase:0,frame:1,attackTimer:1,enemies:[],shake:0});
   Object.assign(game.player,{vx:0,vy:0,x:0,y:0,facing:1});
   enemy=spawnEnemy();Object.assign(enemy,{biome:0,boss:false,elite:false,champion:false,uncommon:false,bossElite:false,visualType:0,
    rad:14,x:59,y:0,speed:0,hp:750,maxHp:750,cast:null,contact:0,stagger:0,wobble:0});
   setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();
  },
  ready(){return ['heroCombat','grove','understory','forest'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&
   D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  begin(){
   d3UpdateBudget=()=>{};delve3D.gpuQuality=2;render();
   hero=delve3D.player;tip=d3ActualBladeTip(hero,'sword');
   const p=game.player,tests=[];
   if(typeof d3SwordCue==='function'){
    game.attackTimer=.112;
    tests.push(d3SwordCue(p)?.seconds===.112);
    p.dashTime=.14;tests.push(!d3SwordCue(p));p.dashTime=0;
    data.reducedMotion=true;tests.push(!d3SwordCue(p));data.reducedMotion=false;
    data.weaponType='bow';tests.push(!d3SwordCue(p));data.weaponType='sword';
    enemy.hp=0;tests.push(!d3SwordCue(p));enemy.hp=750;
    const life=p.hp;p.hp=0;tests.push(!d3SwordCue(p));p.hp=life;
    const x=enemy.x;enemy.x=attackReach()+enemy.rad+6;
    enemy.speed=60;game.attackTimer=-1;tests.push(d3SwordCue(p)?.seconds>0);
    enemy.speed=0;tests.push(!d3SwordCue(p));enemy.x=x;
   }
   return {tests,reach:attackReach(),cut:!!hero.userData.swordCut};
  },
  step(i){
   const p=game.player;game.frame=2+i/30;game.attackTimer=-i/30;
   let did=false;
   if(i===0)did=attack();
   if(i>=0)game.attackTimer=attackCooldown()-i/30;
   if(i>0){
    p.attackPose=Math.max(0,.38-i/30);enemy.hitPose=Math.max(0,(enemy.hitPose||0)-1/30);
    for(const sw of game.swings)sw.life-=1/30;
    game.swings=game.swings.filter(sw=>sw.life>0);
   }
   for(const o of game.floaters)if(i>0){o.y-=32/30;o.life-=1/30;}
   if(i>0)game.particles=[];
   render();
   const sample=d3BladeSample(hero,tip,'sword',game.frame),impact=d3ImpactQueue.at(-1),cue=hero.userData.swordCue;
   const grip=tip.bone.getWorldPosition(new THREE.Vector3());
   const gap=impact?new THREE.Line3(grip,sample.point).closestPointToPoint(impact.point,true,new THREE.Vector3()).distanceTo(impact.point):null;
   return {i,did,hp:enemy.hp,t:cue?.seconds??null,angle:cue?.angle,hit:impact?.time??null,steel:impact?.steel??false,gap,tip:sample.point.toArray(),base:sample.base.toArray(),
    trail:delve3D.bladeTrail?.samples.length||0,animation:hero.userData.animation};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[],review=process.env.CUT_FILM==='1',old=process.env.CUT_BASE==='1';
 try{
  const source=fs.readFileSync(process.env.CUT_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,()=> '('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:review?2:1,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__timing.setup());await p.waitForFunction(()=>__timing.ready(),null,{timeout:120000});
  const start=await p.evaluate(()=>__timing.begin());console.log(start);
  if(!old)assert(start.cut&&start.tests.length===8&&start.tests.every(Boolean));
  const out=path.join(rt.resultsDir,old?'sword-before':'sword-after');
  fs.mkdirSync(out,{recursive:true});
  const frames=[];
  for(let i=-8;i<=15;i++){
   const q=await p.evaluate(i=>__timing.step(i),i);frames.push(q);
   if(review||i===0)await p.screenshot({path:path.join(out,'f-'+String(i+8).padStart(2,'0')+'.jpg'),type:'jpeg',quality:97,clip:{x:52,y:252,width:286,height:278}});
  }
  const hit=frames[8],hp=hit.hp;
  fs.writeFileSync(path.join(out,'timing.json'),JSON.stringify(frames,null,2));
  console.log({gap:hit.gap,steel:hit.steel,trail:hit.trail,best:Math.min(...frames.filter(q=>q.gap!==null).map(q=>q.gap))});
  assert(hp<750&&hit.hit===2&&hit.did);
  assert(frames.every(q=>q.hp===(q.i<0?750:hp)),'damage must stay on the same simulation tick');
  if(!old){
   for(const q of frames)if(q.i>=-4&&q.i<=6)assert(q.t!==null&&Math.abs(q.t+q.i/30)<1e-6&&q.angle===0,'mistimed key '+q.i);
   assert(hit.trail>=2&&hit.steel&&hit.gap<.01,'impact and live blade separated');
   assert(frames.at(-1).t===null);
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
