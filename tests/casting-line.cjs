// node tests/casting-line.cjs [--all | --geometry-only]
// The regular check captures the game at 390 x 844 and DPR 1.5.
// --all adds the 320 and 430 CSS pixel warning and crowd checks.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),THREE=require('three');
function checkGeometry(){
 const ctx={THREE,game:{camX:0,camY:0},DELVE_3D_Z:1/Math.sin(.18*Math.PI)};
 vm.createContext(ctx);
 vm.runInContext(fs.readFileSync(path.join(__dirname,'../src/combat-environment-3d.js'),'utf8'),ctx);
 vm.runInContext('const delve3D={groundUniforms:d3GroveGroundUniforms(),scene:new THREE.Scene()}',ctx);
 const d=vm.runInContext('delve3D',ctx),u=d.groundUniforms,z=ctx.DELVE_3D_Z;
 u.groveLeaf.value=new THREE.Texture();
 function show(enabled,stage,x=0,y=0){
  ctx.game.camX=x;ctx.game.camY=y;
  ctx.d3FoundryRun(d,enabled,stage,240,420);
  return d.scene.children.filter(m=>m.visible).length;
 }
 assert.equal(show(false,3),0);assert.equal(show(true,1),0);assert.equal(show(true,2),0);
 assert.equal(show(true,3,1543,0),0);
 assert(!d.foundryLine);assert.equal(show(true,3),1);
 const m=d.foundryLine,g=m.geometry,mat=m.material,p=g.attributes.position,h=g.attributes.kilnHeat;
 assert(m.isMesh&&m.receiveShadow&&!m.castShadow);
 assert.equal(mat.map,u.groveLeaf.value);assert(!mat.transparent&&mat.depthWrite&&mat.depthTest);
 assert.equal(mat.side,THREE.FrontSide);
 for(const a of Object.values(g.attributes)){assert.equal(a.count,p.count);assert(a.array.every(Number.isFinite));}
 g.computeBoundingBox();
 assert(g.boundingBox.min.y>-.66&&g.boundingBox.max.y<.146,'floor/contact clearance');
 assert(g.boundingBox.min.x>-183&&g.boundingBox.max.x<183);
 assert(g.boundingBox.min.z/z>166&&g.boundingBox.max.z/z<583);
 assert(g.index.array.every(i=>i<p.count));
 const triangles=g.index.count/3;assert(triangles>500&&triangles<7400,'mobile budget');
 for(let i=0;i<g.index.count;i+=3){
  const pts=[0,1,2].map(k=>new THREE.Vector3().fromBufferAttribute(p,g.index.getX(i+k)));
  assert([1,-1].some(s=>pts.every(v=>v.x*s>46)),'occupied combat lane');
  const [a,b,c]=pts;assert(b.sub(a).cross(c.sub(a)).y>0,'degenerate or underside');
 }
 const stations=[0,0,0,0,0];
 for(let i=0;i<p.count;i++){
  const heat=h.getX(i);assert(heat>=0&&heat<=1.1);
  if(p.getX(i)>0)continue;
  for(const [k,y] of [229,300,371,440,502].entries())
   if(Math.abs(p.getZ(i)/z-y)<18)stations[k]=Math.max(stations[k],heat);
 }
 assert(stations[0]>.5&&stations[4]===0);
 assert(stations.slice(1).every((f,i)=>f<stations[i]),'dies should cool along the rack');
 const shader={...THREE.ShaderLib.standard,uniforms:{}};
 mat.onBeforeCompile(shader);
 assert.equal(shader.uniforms.groundCast,u.groundCast);
 assert.equal(shader.uniforms.foundryStage,u.foundryStage);
 assert.equal(shader.fragmentShader.split('getShadow( directionalShadowMap').length,2);
 assert.match(shader.vertexShader,/vHeat=kilnHeat/);
 assert.match(shader.fragmentShader,/bgCastColor\(bgShade,bgSun\)/);
 for(const [active,stage,x,y,n] of [[true,3,0,590,1],[true,3,306,0,0],[true,3,0,844,0],[true,3,0,-367,0],[true,3,0,-200,0],[false,3,0,0,0],[true,2,0,0,0],[true,1,0,0,0],[true,3,0,476,1]]){
  assert.equal(show(active,stage,x,y),n);assert.equal(d.foundryLine,m);
  assert.equal(d.scene.children.length,1);
 }
 console.log('Casting line',triangles,'triangles, cooling stations',stations.map(r=>r.toFixed(2)).join(' / '));
}

// Hold the simulation still for each pair. Toggle only the additional mesh
// at its usual render site, keeping the same decoded assets and camera.
function castingFixture(){
 let seed=111,step=0,clock=0,tier=2,enabled=true,lastLine;
 const line=d3FoundryRun,zoom=delveCameraZoom;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 d3UpdateBudget=d=>{d.gpuQuality=tier;};
 d3FoundryRun=(d,active,...args)=>line(d,active&&enabled,...args);
 delveCameraZoom=(w,h)=>zoom(w,h,clock);
 function boot(){
  closeDrawer(false);hideOverlay(true);data=defaults();
  data.floor=zoneEnd(1);data.cleared=data.floor-1;
  Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,
   onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,
   firstMasteryTipSeen:true,combatLanguageTipSeen:true});
  normalizeProgression();normalizeZone();data.zone=emptyZone();resetRun();
  startFloor();clock=performance.now();delveCameraState=null;setScene('combat',false);
  $('toastStack').replaceChildren();d3SculptureRequest('emberGuardians');refreshUI();render();
 }
 function ready(){
  return ['heroCombat','foundry','emberCreatures','emberGuardians'].every(k=>d3SculptureReady(k))
   &&D3_SCULPTURE_FLOORS.foundryState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;
 }
 function pose(which,quality){
  tier=quality;enabled=true;
  if(which.startsWith('walk-')){
   const end=Number(which.slice(5));
   if(end===0){delveCameraState=null;seed=1843;}
   while(step<end&&game.status==='running'){
    Object.assign(game.joystick,{pointer:1,x:0,y:1});
    update(.033);step++;clock+=33;
   }
   if(game.status!=='running')throw Error('Walk ended early at '+step);
  }else{
   seed=3277;resize();delveCameraState=null;game.frame=1.6;
   game.enemies=[];game.particles=[];game.hazards=[];game.floaters=[];
   game.shake=0;game.boss=null;
   Object.assign(game.joystick,{pointer:null,x:0,y:0});
   const py=which==='single'||which==='furnaceVents'?485:which==='beam'||which==='coolingIslands'?295:which==='crowd'?366:which==='ground'?135:205;
   game.player.x=game.camX=0;game.player.y=game.camY=py;game.player.facing=-1;
   game.player.attackPose=game.player.hitPose=game.player.invuln=0;
   if(which==='crowd'||which==='single'){
    const positions=which==='single'?[[-49,-101]]:[[0,-127],[-81,-70],[83,-64],[-77,49],[76,51],[12,127]];
    for(const [i,[x,y]] of positions.entries()){
     const e=spawnEnemy();
     Object.assign(e,{biome:1,boss:false,elite:false,champion:false,bossElite:false,visualType:i,
      rad:13,x,y:y+py,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:.05,hitPose:0});
    }
   }else{
    const e=spawnEnemy(true,2);
    Object.assign(e,{x:which==='beam'?-84:21,y:py-105,boss:true,biome:1,bossIndex:2,
      name:'The Magma Heart',elite:false,hp:1000,maxHp:1000,speed:0,phaseQueue:[which]});
    game.boss=e;
    if(!beginBossCast(e)||e.cast?.type!==which)throw Error('Missing '+which+' warning');
    e.cast.windup=e.cast.total*.35;
   }
  }
  const prior=seed;
  refreshUI();delve3D.staticTag='';render();seed=prior;
  if(!delve3D.foundryLine)throw Error('No native casting line');
  lastLine??=delve3D.foundryLine;
 }
 function shot(active){
  const prevSeed=seed,d=delve3D,paint=paintThreatTelegraphs;
  let pixels;
  enabled=active;d.staticTag='';
  if(game.boss)paintThreatTelegraphs=()=>{
   // Sample the warning in its actual projected frame, including lift and
   // tactical framing. Restore the live layers before taking a screenshot.
   const w=canvas.width,h=canvas.height,bg=ctx.getImageData(0,0,w,h);
   ctx.save();ctx.resetTransform();ctx.clearRect(0,0,w,h);ctx.restore();
   paint();pixels=ctx.getImageData(0,0,w,h).data;
   ctx.putImageData(bg,0,0);paint();
  };
  try{render();}finally{paintThreatTelegraphs=paint;seed=prevSeed;}
  let ink=0,outline=2166136261;
  if(game.boss&&!pixels)throw Error('No warning layer');
  if(pixels)for(let i=3;i<pixels.length;i+=4){
   if(pixels[i]>128)ink++;
   outline=Math.imul(outline^pixels[i],16777619)>>>0;
  }
  const r=d.renderer,mesh=d.foundryLine;
  const actors=[...d.actorMap.values()].map(o=>o.userData.species||'proxy');
  const sites=worldScenery(1,game.camX,game.camY,430,932).map(q=>[q.x,q.y,q.index,q.s,q.angle]);
  const result={active:mesh.visible,reused:mesh===lastLine,iron:mesh.material.map===d.groundUniforms.groveLeaf.value,
   hero:d.player.userData.geometryTier,webgl:!r.domElement.classList.contains('hidden'),tier:d.gpuQuality,
   xy:[game.player.x,game.player.y],hp:game.player.hp,actors,sites,calls:r.info.render.calls,
   tris:r.info.render.triangles,warning:game.boss?.cast?.type||null,ink,outline};
  return result;
 }
 window.__casting={boot,ready,pose,shot};
}

async function review(){
 const {createRuntime}=require('./runtime.cjs');
 const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
 const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 assert.equal(html.split(seam).length,2);
 assert(html.includes('function d3CastingLine('),'Build index.html before capturing the casting line');
 const rt=await createRuntime(),errors=[];
 try{
  rt.serveHTML(html.replace(seam,'('+castingFixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const out=path.join(rt.resultsDir,'casting-line');fs.mkdirSync(out,{recursive:true});
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
  // This test samples every alpha value twice in consecutive frames.
  // Ask Chromium for its frequent-read path up front. Otherwise a GPU
  // readback can switch the 2D rasterizer halfway through the first pair.
  // Only the HUD canvas is read. The 3D scene keeps its production renderer.
  await p.addInitScript(()=>{
   const context=HTMLCanvasElement.prototype.getContext;
   HTMLCanvasElement.prototype.getContext=function(kind,options,...rest){
    if(this.id==='gameCanvas'&&kind==='2d')options={...options,willReadFrequently:true};
    return context.call(this,kind,options,...rest);
   };
  });
  await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForSelector('#introDelve',{timeout:120000});
  await p.evaluate(()=>__casting.boot());
  await p.waitForFunction(()=>__casting.ready(),null,{timeout:150000});
  const views=[[390,844,2]];
  if(process.argv.includes('--all'))views.push([320,640,0],[430,932,1]);
  const rows=[],failures=[];
  function check(label,fn){
   try{fn();}catch(e){failures.push(label+' '+e.message);}
  }
  for(const [width,height,tier] of views){
   await p.setViewportSize({width,height});
   const poses=['single','crowd','ground','beam','coolingIslands','moltenDroplets','furnaceVents'];
   if(width===390)poses.unshift('walk-0','walk-22','walk-47','walk-84');
   for(const state of poses){
    await p.evaluate(([pose,q])=>__casting.pose(pose,q),[state,tier]);
    const pair=[];
    for(const active of [false,true]){
     const q=await p.evaluate(show=>__casting.shot(show),active);
     const label=[width,state,active?'after':'before'].join('-');
     await p.screenshot({path:path.join(out,label+'.jpg'),type:'jpeg',quality:96,scale:'device'});
     assert.deepEqual(errors,[]);
     check(label,()=>{
      assert.equal(q.active,active,label);
      assert(q.iron&&q.webgl&&q.reused&&q.hero==='combat',label);
      assert.equal(q.tier,tier);
      assert(!q.actors.includes('proxy'),label);
      if(state==='crowd'||state==='single')assert.equal(q.actors.length,state==='crowd'?6:1);
      else if(!state.startsWith('walk-')){
       assert(q.ink>250&&q.actors.includes('magma_heart'),label);
       assert.equal(q.warning,state);
      }
     });
     pair.push(q);
    }
    const [a,b]=pair;
    const comparable=({calls,tris,active,...same})=>same;
    check(width+' '+state,()=>assert.deepEqual(comparable(a),comparable(b),'play state or warning changed'));
    const delta=b.calls-a.calls;
    const row={width,height,tier,state,x:b.xy[0],y:b.xy[1],warningPixels:b.ink,
      callsBefore:a.calls,callsAfter:b.calls,addedTriangles:b.tris-a.tris};
    rows.push(row);console.log(row);
    check(width+' '+state,()=>assert.equal(delta,1,'one new draw'));
   }
  }
  fs.writeFileSync(path.join(out,'measurements.json'),JSON.stringify(rows,null,2)+'\n');
  assert.deepEqual(errors,[]);
  assert.deepEqual(failures,[]);
 }finally{await rt.close();}
}
module.exports={castingFixture};
if(require.main===module){
 checkGeometry();
 if(!process.argv.includes('--geometry-only'))review().catch(e=>{console.error(e);process.exitCode=1;});
}
