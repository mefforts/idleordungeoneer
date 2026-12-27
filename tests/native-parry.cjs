// Hold the enemy still and launch one projectile at the real contact hull.
// The button, collision check, sword bearing and return all use gameplay code.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=431;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 let e;
 window.__guard={
  setup(){
   closeDrawer(false);hideOverlay(true);data=defaults();
   Object.assign(data,{floor:1,cleared:0,combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',weaponType:'sword',autoBattle:false,
    tutorialSeen:true,onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();resetRun();
   Object.assign(game,{camX:0,camY:0,scene:'combat',status:'running',manualPaused:false,menuPaused:false,phase:0,frame:1,attackTimer:.90,enemies:[],shake:0,
    phaseTarget:14,phaseSpawned:1,spawnTimer:10,phaseTime:.2});
   Object.assign(game.player,{vx:0,vy:0,x:0,y:0,facing:1});
   e=spawnEnemy();Object.assign(e,{biome:0,boss:false,elite:false,champion:false,uncommon:false,bossElite:false,visualType:0,
    rad:14,x:63,y:-12,speed:0,hp:750,maxHp:750,cast:null,contact:0,stagger:0,wobble:0});
   game.hostileShots=[{x:e.x,y:e.y,vx:-89,vy:0,life:2,rad:4,damage:12,owner:e}];
   setScene('combat',false);$('toastStack').replaceChildren();refreshUI();render();
  },
  ready(){return ['heroCombat','grove','understory','forest'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&
   D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  begin(){d3UpdateBudget=()=>{};delve3D.gpuQuality=2;render();return [...delve3D.player.userData.clips.keys()];},
  frame(i){
   if(i)tickCombat(1/30);
   refreshAutoBattleUI();render();
   const p=game.player,u=delve3D.player.userData,w=p.parry;
   return {i,t:game.frame,hp:p.hp,enemy:e.hp,actions:u.clips.size,angle:u.body.rotation.y,pose:u.animation,cut:!!u.swordCue,signal:$('parryButton').dataset.signal,
    face:delve3D.facePosition,opened:w?.opened,caught:w?.caught,spent:w?.spent,response:u.response?.value.y,shots:game.hostileShots.length};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[],review=process.env.GUARD_FILM;
 try{
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));
  rt.serveHTML(raw.replace(seam,()=> '('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:review==='film'?2:1});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__guard.setup());await p.waitForFunction(()=>__guard.ready(),null,{timeout:120000});
  const clips=await p.evaluate(()=>__guard.begin());
  assert.ok(clips.includes('brace')&&!clips.includes('sword ward'));
  const frames=[],out=path.join(rt.resultsDir,'guard-'+(review||'test'));
  if(review)fs.mkdirSync(out,{recursive:true});
  for(let i=0;i<45;i++){
   if(i===10)await p.tap('#parryButton');
   const f=await p.evaluate(i=>__guard.frame(i),i);frames.push(f);
   if(review&&(review==='film'||[0,9,11,14,16,18,22,27,30,39].includes(i)))
    await p.screenshot({path:path.join(out,'parry-'+String(i).padStart(3,'0')+'.jpg'),type:'jpeg',quality:96});
  }
  if(review)fs.writeFileSync(path.join(out,'data.json'),JSON.stringify(frames));
  const hit=frames.find(f=>f.caught>=0),counter=frames.find(f=>f.spent>=0);
  console.log({poses:[...new Set(frames.map(f=>f.pose))],hit:hit?.i,counter:counter?.i,signals:[...new Set(frames.map(f=>f.signal))]});
  assert.ok(hit&&counter&&hit.i<counter.i&&hit.shots===0&&frames[9].signal==='timing');
  assert.ok(frames.every(f=>f.hp===frames[0].hp));
  assert.ok(frames[0].actions===clips.length&&frames.slice(10).every(f=>f.actions===clips.length+1));
  const pivot=frames.slice(10,28).map((f,i)=>Math.abs(f.angle-frames[i+9].angle));
  assert.ok(Math.max(...pivot)<.45,'Guard should turn into the cut without snapping');
  assert.ok(Math.abs(hit.angle-frames[9].angle)>.55,'Step into the incoming attack');
  assert.ok(frames[14].pose==='sword ward'&&frames[14].response>.4&&hit.response>.8);
  assert.ok(frames[44].pose!=='sword ward'&&frames[44].response===0);
  assert.ok(counter.enemy<frames[0].enemy&&counter.cut);
  assert.deepEqual(errors,[]);
 }finally{if(errors.length)console.log(errors.slice(0,2));await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
