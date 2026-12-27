// Use the game camera, boss decoder and UI. Compare HUD rectangles in CSS
// pixels and confirm that the framing never moves a hitbox or the arena.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let n=554,tier=2,e;
 Math.random=()=>((n=(Math.imul(1664525,n)+1013904223)>>>0)/4294967296);
 d3UpdateBudget=d=>{d.gpuQuality=tier;};
 function start(){
  closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(0,1);data.cleared=data.floor-1;
  Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
    onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true,combatLanguageTipSeen:true});
  normalizeProgression();normalizeZone();data.zone=emptyZone();startFloor();
  game.enemies=[];game.particles=[];game.shake=0;game.camX=game.camY=0;game.frame=2.43;
  game.player.facing=-1;delveCameraState=null;
  setScene('combat',false);$('toastStack').replaceChildren();d3SculptureRequest('guardians');refreshUI();render();
 }
 function show(id,quality,elite=false,x=0,y=-46,type=null){
  tier=quality;n=554;resize();delve3D.staticTag='';delveCameraState=null;
  game.enemies=[];game.particles=[];game.boss=null;game.hazards=[];game.camX=game.camY=0;
  game.player.x=0;game.player.y=62;game.frame=1.42;
  Object.assign(game,{phase:1,phaseTime:1,phaseTarget:1,phaseKills:0,themedEvents:[],hostileShots:[],
   floaters:[],counterEffects:[],totems:[]});
  e=spawnEnemy(true,id);Object.assign(e,{x,y,boss:!elite,elite,champion:false,biome:0,
    name:biome().boss[id],bossIndex:id,hp:1000,maxHp:1000,speed:0,cast:null,contact:0,
    wobble:0,stagger:0,castCooldown:1e6,hitPose:0});
  if(!elite)game.boss=e;
  if(type){
   e.phaseQueue=[type];if(!beginBossCast(e))throw Error('no cast '+type);
   e.cast.windup=e.cast.total*.37;
  }
  if(type==='cleave'){
   for(let i=0;i<4;i++){
    const add=spawnEnemy();Object.assign(add,{x:[-93,69,97,-67][i],y:[7,-53,45,-81][i],visualType:[2,0,1,5][i]});
   }
  }
  const coords=()=>[game.camX,game.camY,game.viewWidth,game.viewHeight,game.player.x,game.player.y,e.x,e.y,e.cast.windup];
  const initial=coords();
  refreshUI();render();
  const d=delve3D,box=d.healthLayout.get(e);
  const rect=id=>{const b=$(id).getBoundingClientRect();return {x:b.left,y:b.top,w:b.width,h:b.height};};
  const screen=rect('gameCanvas');
  const scale=screen.w*delveCameraState.zoom/game.viewWidth;
  const into=(x,y)=>[screen.x+screen.w/2+(x-game.camX)*scale,screen.y+screen.h/2+(y-game.camY+delveCameraState.lift)*scale];
  const hud=rect('bossHud'),belt=rect('autoBattleControls');
  const plate=$('bossCast');
  return {name:e.cast.label,hud,belt,bar:into(box.x,box.y),scale,initial,after:coords(),label:plate.textContent,
   hint:$('bossMechanicHint').textContent,progress:plate.lastElementChild.style.transform,
   clock:rect('bossCast'),foot:into(game.player.x,game.player.y+18),face:into(box.source.x,box.source.y),
   actor:d.actorMap.get(e).userData.sculpture};
 }
 window.__casts={start,show,clear(){
  e.cast=null;refreshUI();return $('bossCast').classList.contains('hidden');
 },ready:()=>['heroCombat','grove','forest','understory','guardians'].every(k=>d3SculptureReady(k))
  &&D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed};
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync('index.html','utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,()=> '('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__casts.start());await p.waitForFunction(()=>__casts.ready(),null,{timeout:120000});
  for(const [width,height] of [[390,844],[320,568],[844,390],[430,932]]){
   await p.setViewportSize({width,height});
   for(const [id,x,y,type] of [[0,0,-46,'cleave'],[2,-36,-74,'ground']]){
    const q=await p.evaluate(a=>__casts.show(...a),[id,width===320?0:2,false,x,y,type]);
    console.log(width,type,q.label,q.hint,Math.round(q.face[1]),Math.round(q.foot[1]));
    assert.deepEqual(q.initial,q.after);
    assert.equal(q.name,q.label);assert(q.hint.length&&q.hint!==q.name);
    assert.equal(q.progress,'scaleX(0.63)');
    const {clock,hud,belt}=q;
    assert(clock.h>0&&clock.x>=0&&clock.y>=0&&clock.x+clock.w<=width+.1);
    assert(hud.y+hud.h<belt.y);
    assert(q.foot[1]<belt.y&&q.face[1]>0);
    assert(q.face[1]<hud.y||q.face[1]>hud.y+hud.h);
    await p.screenshot({path:path.join(rt.resultsDir,'cast-'+(process.env.OBSERVE||'review')+'-'+width+'-'+type+'.jpg'),quality:95});
    assert.equal(q.actor,'guardian');assert(await p.evaluate(()=>__casts.clear()));
    assert.deepEqual(errors,[]);
   }
  }
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
