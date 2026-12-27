// Native mobile camera comparisons at fixed positions. Optional motion uses
// real auto-combat after the last test formation has been placed.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function install(tier){
 let seed=3281,chapter=0,band=0,clock=0;
 const step=update,zoom=delveCameraZoom;
 d3UpdateBudget=d=>{d.gpuQuality=tier};
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);
 const draw=()=>{const state=seed;render();seed=state;};
 const assets=[['grove','forest','understory'],['foundry','emberCreatures'],['landmarks','cryptCreatures'],['rift','riftCreatures']];
 const statekey=['groveState','foundryState','state','riftState'];
 const ring=[[0,-127],[-81,-70],[83,-64],[-77,49],[76,51],[12,127]];
 // Observe decoded samples including JPEG artifacts. The last -> first
 // transitions should resemble ordinary neighboring texels in both axes.
 function material(key){
  const t=D3_SCULPTURE_FLOORS.textures[key],canvas=document.createElement('canvas');
  canvas.width=t.image.width;canvas.height=t.image.height;
  const ctx=canvas.getContext('2d');ctx.drawImage(t.image,0,0);
  const w=canvas.width,h=canvas.height,px=ctx.getImageData(0,0,w,h).data;
  let sx=0,sy=0,s=0,blue=0,green=0,red=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const k=(x+y*w)*4,j=(((x+1)%w)+y*w)*4,l=(x+((y+1)%h)*w)*4;
   for(let c=0;c<3;c++){
    const a=Math.abs(px[k+c]-px[j+c]),b=Math.abs(px[k+c]-px[l+c]);
    if(x===w-1)sx+=a;if(y===h-1)sy+=b;
    s+=a+b;
   }
   red+=px[k];green+=px[k+1];blue+=px[k+2];
  }
  const normal=key.endsWith('-normal'),gradient=s/(6*w*h);
  return {key,w,h,normal,gradient,seams:[sx/(3*h*gradient),key.startsWith('crypt-trim')?null:sy/(3*w*gradient)],
   mean:[red,green,blue].map(x=>x/(w*h)),wrap:t.wrapS===THREE.RepeatWrapping&&t.wrapT===(key.startsWith('crypt-trim')?THREE.ClampToEdgeWrapping:THREE.RepeatWrapping),
   encoding:t.colorSpace===(normal?THREE.NoColorSpace:THREE.SRGBColorSpace)};
 }
 function view(){
  const d=delve3D,r=d.renderer;
  r.getContext().finish();
  const props=[...d.propMap.values()].filter(o=>o.visible).map(o=>({name:o.userData.sculptureLandmark||o.name,mode:o.userData.occlusionMode,x:+o.position.x.toFixed(1),y:+(o.position.z/DELVE_3D_Z).toFixed(1)}));
  return {chapter,band,biome:biomeIndex(),floor:data.floor,local:zoneStage(),name:zoneFloorName(),visual:zoneVisualBand(),
   center:[game.player.x,game.player.y],hero:d.player.userData.geometryTier,webgl:!r.domElement.classList.contains('hidden'),mode:delveCameraMode().name,zoom:delveCameraState.zoom,
   renderer:[r.domElement.width,r.domElement.height],tier:d.gpuQuality,props,lamps:d.groundUniforms.fixtureCount.value,actors:game.enemies.length,calls:r.info.render.calls,triangles:r.info.render.triangles};
 }
 window.__field={
  textures(){
   const prefix=['grove','foundry','crypt','rift'][chapter]+'-';
   return Object.keys(D3_SCULPTURE_FLOORS.textures).filter(key=>key.startsWith(prefix)).sort().map(material);
  },
  start(z,s){
   chapter=z;band=s;seed=3281;closeDrawer(false);hideOverlay(true);data=defaults();data.floor=floorAtZone(z,sampleFloorStage(z,s));data.cleared=data.floor-1;
   Object.assign(data,{combatView3D:true,sculptureDetail:true,combatFraming:'cinematic',tutorialSeen:true,onboardingDone:true,
      masteryIntroSeen:true,skillsNudgeSeen:true,firstWeaponCrafted:true,firstMasteryTipSeen:true});
   normalizeProgression();normalizeZone();data.zone=emptyZone();startFloor();
   game.enemies=[];game.particles=[];game.frame=1.6;game.shake=0;game.camX=game.camY=0;delveCameraState=null;
   game.player.facing=-1;setScene('combat',false);$('toastStack').replaceChildren();refreshUI();draw();
   return {chapter,band,biome:biomeIndex(),title:zoneFloorName(),visual:zoneVisualBand(),floor:data.floor,error:delve3DFailed};
  },
  ready(){
   const kind=biomeIndex();
   return ['heroCombat',...assets[kind]].every(k=>d3SculptureReady(k))&&D3_SCULPTURE_FLOORS[statekey[kind]]==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;
  },
  assemble(x,y,populated){
   game.enemies=[];game.particles=[];game.shake=0;game.frame=1.6;
   const p={x,y};resolveWorldCollisions(p);resolveWorldCollisions(p);
   game.player.x=game.camX=p.x;game.player.y=game.camY=p.y;delveCameraState=null;
   if(populated)for(const [i,[u,v]] of ring.entries()){
    const e=spawnEnemy();
    Object.assign(e,{biome:biomeIndex(),boss:false,elite:false,champion:false,bossElite:false,visualType:i,rad:13,
      x:p.x+u,y:p.y+v,hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:.05,hitPose:0});
   }
   draw();return view();
  },
  startAuto(){
   data.autoBattle=true;game.autoManualUntil=0;game.autoDecision=null;
   game.player.invuln=0;game.spawnTimer=77;
   clock=performance.now();delveCameraZoom=(w,h)=>zoom(w,h,clock);
   refreshUI();return autoBattleEngaged();
  },
  next(){
   for(let j=0;j<3;j++)step(1/60);
   clock+=1000/20;draw();
   return {x:game.player.x,y:game.player.y,time:game.frame,hp:game.player.hp,alive:game.enemies.length,mode:game.status};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const baseline=!!process.env.DEPTH_BASE;
  const raw=fs.readFileSync(process.env.DEPTH_BASE||path.join(__dirname,'../index.html'),'utf8');
  const variant=baseline?'before':'after';
  const zones=(process.env.DEPTH_ZONE||'1,2,3').split(',').map(Number);
  const width=Number(process.env.DEPTH_WIDTH||390),height=width===320?640:width===430?932:844,tier=width===320?0:2;
  const start='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(raw.split(start).length,2);
  rt.serveHTML(raw.replace(start,'('+install.toString()+')('+tier+');resize();resetRun();refreshUI();intro();render();'));
  const out=path.join(rt.resultsDir,'depth-art',String(width));fs.mkdirSync(out,{recursive:true});
  for(const z of zones){
   assert([1,2,3].includes(z));
   const p=await rt.browser.newPage({viewport:{width,height},deviceScaleFactor:1,isMobile:true,hasTouch:true});
   p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());});
   await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
   const call=(name,...args)=>p.evaluate(({name,args})=>window.__field[name](...args),{name,args});
   const views=[],motion=[];let textures=[];
   for(const band of [1,2,3]){
    const stage=await call('start',z,band);assert.equal(stage.visual,band);assert.equal(stage.biome,z);
    await p.waitForFunction(()=>__field.ready(),null,{timeout:120000});
    for(const full of [false,true]){
     const q=await call('assemble',0,0,full);
     assert(q.webgl&&q.hero==='combat'&&q.mode==='Cinematic'&&q.tier===tier);
     assert.equal(q.actors,full?6:0);assert.deepEqual(q.center,[0,0]);
     assert(q.props.some(a=>a.name));assert(q.calls>0&&q.calls<675);
     if(!baseline&&z===3)assert(q.lamps>0,'unlit local observatory');
     const key=[variant,z,band,full?'crowd':'arrival'].join('-');
     await p.screenshot({path:path.join(out,key+'.jpg'),type:'jpeg',quality:95});
     views.push(q);console.log(key,q.name,q.calls,q.triangles,q.lamps);assert.deepEqual(errors,[]);
    }
    if(band===1){
     textures=await call('textures');assert.equal(textures.length,8);
     for(const t of textures){
      assert(t.wrap&&t.encoding&&t.gradient>.2,JSON.stringify(t));
      if(!baseline)assert(t.w===640&&t.h===640&&Math.max(...t.seams)<2.4,JSON.stringify(t));
      if(t.normal&&!baseline)assert(t.mean[2]>240&&Math.abs(t.mean[0]-127)<3&&Math.abs(t.mean[1]-127)<3,JSON.stringify(t));
     }
    }
   }
   if(process.env.DEPTH_FILM==='1'){
    assert(await call('startAuto'));
    const frames=path.join(out,variant+'-'+z+'-frames');fs.mkdirSync(frames,{recursive:true});
    for(let i=0;i<30;i++){
     motion.push(await call('next'));
     await p.screenshot({path:path.join(frames,String(i).padStart(3,'0')+'.jpg'),type:'jpeg',quality:95});
    }
    assert(motion.at(-1).time>motion[0].time&&motion.every(q=>q.mode==='running'));
   }
   assert.deepEqual(errors,[]);
   fs.writeFileSync(path.join(out,variant+'-'+z+'.json'),JSON.stringify({views,textures,motion},null,2)+'\n');
   await p.close();
  }
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exit(1)});
