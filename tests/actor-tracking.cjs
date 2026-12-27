// Step an untouched opening with reproducible input. Compare the uploaded
// matrices immediately after drawing (no manual skeleton refresh), including
// transitions into a frame where the shadow pass was deliberately skipped.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 let s=111,step=0;
 Math.random=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
 function draw(){const seed=s;render();s=seed;}
 window.__track={
  open(){s=111;draw();return game.status;},
  ready(){return ['heroCombat','grove','forest','understory'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&
    D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  move({to,quality,shadow}){
   while(step<to&&game.status==='running'){
    const [x,y]=[[1,0],[0,1],[-1,0],[0,-1]][Math.floor(step/18)%4];
    Object.assign(game.joystick,{pointer:1,x,y});update(.04);step++;
   }
   const d=delve3D;
   d.gpuQuality=quality;d.gpuFrameMs=20;d.gpuSlowSince=d.gpuFastSince=0;
   const every=D3_RENDER_BUDGETS[quality].shadowEvery;
   d.renderSerial+=((shadow?0:1)-d.renderSerial%every+every)%every;
   draw();
   const bones=new Set(),expected=new THREE.Matrix4();let max=0,meshCount=0;
   for(const m of [d.player,...d.actorMap.values()]){
    m.traverseVisible(o=>{
     if(!o.isSkinnedMesh||bones.has(o.skeleton))return;
     const sk=o.skeleton;meshCount++;bones.add(sk);
     for(let i=0;i<sk.bones.length;i++){
      expected.multiplyMatrices(sk.bones[i].matrixWorld,sk.boneInverses[i]);
      for(let j=0;j<16;j++)max=Math.max(max,Math.abs(expected.elements[j]-sk.boneMatrices[i*16+j]));
     }
    });
   }
   const labels=Array.from(d.healthLayout.values());let collisions=0;
   for(const [i,a] of labels.entries())for(let k=i+1;k<labels.length;k++){
    const b=labels[k];
    if(Math.abs(a.x-b.x)<a.half+b.half&&a.y+3>b.y-b.tag&&b.y+3>a.y-a.tag)collisions++;
   }
   return {step,quality:d.gpuQuality,shadow,active:d.sculptureShadows,actors:d.actorMap.size+1,meshCount,max,collisions,bars:labels.length,
    status:game.status,live:game.enemies.length,xyz:d.player.position.toArray(),calls:d.renderer.info.render.calls};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|WebGL|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  await p.tap('#introDelve');assert.equal(await p.evaluate(()=>__track.open()),'running');
  await p.waitForFunction(()=>__track.ready(),null,{timeout:120000});
  const frames=[];
  for(const [to,quality,shadow] of [[0,0,true],[24,0,false],[98,1,true],[120,1,false],[133,2,true],[160,0,true],[184,0,false],[211,0,true],[233,0,false]]){
   const q=await p.evaluate(o=>__track.move(o),{to,quality,shadow});frames.push(q);console.log(JSON.stringify(q));
   if([0,120,184,233].includes(to))await p.screenshot({path:path.join(rt.resultsDir,'tracking-'+to+'.jpg'),quality:95});
  }
  assert(frames.some(q=>q.bars>=2&&q.live>=4));
  for(const q of frames){
   assert(q.active&&q.meshCount>=1&&q.calls>20&&q.max<.001,'Skinning out of step '+JSON.stringify(q));
   assert.equal(q.collisions,0,'Overlapping health labels at '+q.step);
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
