const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 const realRender=render;
 window.__grounding={
 set(){closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=data.skillsNudgeSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.player.invuln=0;game.player.x=0;game.player.y=30;game.camX=game.camY=0;game.enemies=[];game.frame=4.2;setScene('combat',false);refreshUI();realRender();},
 ready(){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.player?.userData.geometryTier==='combat'&&!delve3DFailed&&!delve3D.sculptureFailed;},
 sample(){
  render=()=>{};const g=delve3D.player,u=g.userData,result={};
  const bones={};u.rig.traverse(o=>{if(o.isBone){const n=o.name.replace(/[^a-zA-Z0-9]/g,'');if(n==='footR'||n==='footL')bones[n]=o;}});
  if(!bones.footR||!bones.footL)throw Error('native foot bones not found');
  const stride=D3_HERO_STRIDE*g.scale.x*u.rig.scale.x;
 const tables={};
  g.position.set(0,0,0);u.body.rotation.y=0;
  function point(b){g.updateMatrixWorld(true);return b.getWorldPosition(new THREE.Vector3());}
  function cycle(clip,speed,steps,grounded,half=0){
   u.heroGait=null;let start=null,max=0,sum=0,positions=[],phase=0;
   for(let i=0;i<=steps;i++){
    const moved=stride*(half+i/steps)*.5,t=1+moved/speed,e={x:0,y:moved/DELVE_3D_Z};
    g.position.z=moved;
    const a=d3HeroGroundedGait(g,e,t,false,0,clip);if(i===0&&half){a.travel=.5;a.phase=d3HeroTravelPhase(.5,clip==='forward'?D3_HERO_STEP_TRAVEL.forward:D3_HERO_STEP_TRAVEL.advance)*u.clips.get(clip).getClip().duration;}
    phase=grounded?a.phase:(t-1)*1.25;
    d3SculpturePose(g,clip,phase,true);
    const p=point(half?bones.footL:bones.footR);if(!start)start=p.clone();
    const slide=Math.hypot(p.x-start.x,p.z-start.z);
    max=Math.max(max,slide);sum+=slide;positions.push([i,p.x,p.y,p.z,phase]);
   }
   return {max,mean:sum/(steps+1),phase,positions};
  }
  for(const weapon of ['sword','shield','greatsword','polearm','staff','bow']){
   const clip=d3HeroMotion(g,weapon,1),duration=u.clips.get(clip).getClip().duration;
   g.position.set(0,0,0);const table=[];
   for(let i=0;i<=48;i++){d3SculpturePose(g,clip,Math.min(duration-.00001,i/48*duration),true);table.push([i,point(bones.footR).z,point(bones.footL).z]);}
   tables[weapon]={duration,table};
   const slow=cycle(clip,40,30,true),fast=cycle(clip,120,19,true),baseline=cycle(clip,120,19,false);
   const left=cycle(clip,95,25,true,1);result[weapon]={slow,fast,baseline,left};
  }
  u.heroGait=null;const e={x:0,y:0},clip='forward';
  d3HeroGroundedGait(g,e,1,false,0,clip);e.y=10/DELVE_3D_Z;
  const initial={...d3HeroGroundedGait(g,e,1.1,false,0,clip)};
  const same={...d3HeroGroundedGait(g,e,1.1,false,0,clip)};
  for(let i=1;i<=20;i++)d3HeroGroundedGait(g,e,1.1+i*.02,false,0,clip);
  const blocked={...u.heroGait};e.y=1000;
  const teleport={...d3HeroGroundedGait(g,e,1.6,false,0,clip)};
  e.y+=100;const hold={...d3HeroGroundedGait(g,e,1.7,true,0,clip)};
  e.y-=10/DELVE_3D_Z;const back={...d3HeroGroundedGait(g,e,1.8,false,0,clip)};
  // Sample the real combat rig through an abrupt reversal and a correction
  // crossing the yaw seam. Switching control changes the simulation time step.
  game.manualPaused=game.menuPaused=false;game.attackTimer=99;
  const pose=(angle,props={})=>{
   const actor=Object.freeze({...game.player,x:0,y:0,vx:Math.sin(angle),vy:Math.cos(angle)/DELVE_3D_Z,...props});
   d3SculpturePosition(g,actor,true);return u.body.rotation.y;
  };
  const turns=[];
  for(const hz of [30,60])for(const mode of ['manual','auto','handoff']){
   game.frame+=1;u.heroGait=null;pose(0);let y=0,prior=0,travel=0;
   const trace=[];
   for(let i=1;i<=hz/5;i++){
    game.autoBattleDriving=mode==='auto'||mode==='handoff'&&i<=hz/10;
    const dt=(game.autoBattleDriving?.5:1)/hz;
    game.frame+=dt;y-=110*dt/DELVE_3D_Z;
    const angle=pose(Math.PI,{y});
    if(angle<=prior||angle>Math.PI||u.heroGait.travel<=travel)throw Error('Reversal jitter or backwards step');
    prior=angle;travel=u.heroGait.travel;
    if(pose(Math.PI,{y})!==angle||u.heroGait.travel!==travel)throw Error('Repeated sample changed motion');
    if(i%(hz/30)===0)trace.push(angle);
   }
   turns.push({hz,mode,trace});
  }
  game.autoBattleDriving=false;game.frame+=1;
  const start=pose(3.08);game.frame+=1/60;
  const seam=pose(-3.08);game.frame+=1/60;
  const rest=pose(0,{vx:0,vy:0,facing:1});
  const immediate=[];
  for(const props of [{dashTime:.1,dashDX:1,dashDY:0},{attackPose:.2,attackAimAngle:0},
   {aimTarget:{},aimAngle:0},{hp:0},{parry:{opened:game.frame,until:game.frame+.3,caught:-1}}]){
   game.frame+=.016;immediate.push(pose(Math.PI/2,props));
   game.frame+=.016;pose(0);
  }
  data.reducedMotion=true;game.frame+=.016;immediate.push(pose(Math.PI/2));data.reducedMotion=false;
  // Compare the largest single movement of an actual grounded ankle during
  // a 45 degree correction, sampled at the same stride positions.
  function pivot(smooth){
   u.heroGait=null;u.lastFacingAt=0;u.body.rotation.y=0;
   const heading=Math.PI/4;let last,peak=0;
   for(let i=0;i<=10;i++){
    const t=i/60,x=Math.sin(heading)*t*160,z=Math.cos(heading)*t*160;
    g.position.set(x,0,z);
    if(i)u.body.rotation.y=d3HeroFacing(u,heading,t,!smooth);
    u.lastFacingAt=t;
    const a=d3HeroGroundedGait(g,{x,y:z/DELVE_3D_Z},t,false,heading,clip);
    d3SculpturePose(g,clip,a.phase,true);
    const at=point(bones.footR);if(last)peak=Math.max(peak,Math.hypot(at.x-last.x,at.z-last.z));last=at;
   }
   return peak;
  }
  const ankle=[pivot(false),pivot(true)];game.menuPaused=game.manualPaused=true;
  render=realRender;return {result,stride,initial,same,blocked,teleport,hold,back,tables,turns,start,seam,rest,immediate,ankle};
 }
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const src=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 assert.equal(src.split(seam).length,2);rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true,isMobile:true});
 p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__grounding&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});await p.evaluate(()=>__grounding.set());await p.waitForFunction(()=>__grounding.ready(),null,{timeout:120000});
 const a=await p.evaluate(()=>__grounding.sample());for(const [w,v] of Object.entries(a.result)){
  console.log('ACTUAL NATIVE PLANTED FOOT',w,'stride',a.stride,'slow max',v.slow.max,'fast max',v.fast.max,'left max',v.left.max,'old fixed timer max',v.baseline.max);
  assert(v.slow.max<1.2&&v.fast.max<1.2&&v.left.max<1.2,JSON.stringify({w,...v}));
  assert(v.fast.max<v.baseline.max*.40);assert(Math.abs(v.slow.phase-v.fast.phase)<.000001);
 }
 assert.equal(a.same.travel,a.initial.travel);assert.equal(a.blocked.travel,a.initial.travel);assert.equal(a.blocked.moving,false);
 assert.equal(a.teleport.travel,a.initial.travel);assert.equal(a.hold.travel,a.initial.travel);assert(a.back.travel<a.hold.travel);
 for(const {trace} of a.turns){
  assert.ok(trace[0]>0&&trace[0]<Math.PI*.65&&trace.at(-1)>Math.PI*.99);
  assert.ok(trace.every((v,i)=>Math.abs(v-a.turns[0].trace[i])<1e-8));
 }
 assert.ok(a.seam>a.start&&a.seam<Math.PI&&a.rest>a.seam&&a.rest<Math.PI*1.65);
 assert.ok(a.immediate.every(y=>Math.abs(y-Math.PI/2)<1e-8));
 assert.ok(a.ankle[1]<a.ankle[0]*.75);
 console.log('Native reversal at 30/60 Hz, manual, Auto and handoff',a.turns[0].trace,'ankle peak before/after',a.ankle);
 assert.deepEqual(errors,[]);
}finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
