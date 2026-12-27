// Production cameras and materials at deterministic combat and fitting-room poses.
// Replace the two catalog payloads only inside the local test response.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createHash}=require('node:crypto'),{createRuntime}=require('./runtime.cjs');
const root=path.resolve(__dirname,'..');
const build=path.resolve(process.argv[2]||'build/crosswind');
const digest=b=>createHash('sha256').update(b).digest('hex');

function probe(){
 window.__cloak={
  async hd(){
   await d3SculptureRequest('hero');if(!d3SculptureReady('hero'))throw Error('HD hero unavailable');
  },
  wardrobe([angle,close=false,combat=false,pose='idle']){
   const root=d3SculptureHero(d3HeroSpec(data),combat);
   const q=d3FittingStart(initDelve3D());q.actor=root;q.scene.add(root);q.pose=pose;d3Fitting=q;
   try{
    d3SculptureEquip(root,'sword',1);d3FittingPose(root,'sword',.39,pose,true);
    const w=730,h=812,c=document.createElement('canvas');
    d3FittingCapture(q,root,c,w,h,angle,close);
    const ctx=c.getContext('2d');ctx.globalCompositeOperation='destination-over';ctx.fillStyle='#172333';ctx.fillRect(0,0,w,h);
    return c.toDataURL('image/jpeg',.96).split(',')[1];
   }finally{d3FittingClose();}
  },
  field([pose,variant]){
   const d=delve3D,p=game.player,u=d.player.userData;
   window.studyCut=variant;
   Object.assign(p,{x:-8,y:64,vx:0,vy:0,facing:-1,aimTarget:null,attackPose:0});
   if(pose==='run')Object.assign(p,{vx:75,vy:-80});
   if(pose==='side')Object.assign(p,{vx:-101,vy:0});
   if(pose==='ward')p.parry={opened:2.02,caught:-1,until:2.37,bearing:2.8};else p.parry=null;
   game.attackTimer=pose==='cut'?0:pose==='tell'?.11:.62;
   game.frame=2.15;d.gpuQuality=2;u.lastFacingAt=null;
   d.staticTag='';render();d.player.updateMatrixWorld(true);
   const c=d.renderer.domElement.getBoundingClientRect(),state={variant,cue:!!u.swordCue,head:u.fieldFit?.head?.scale?.toArray(),yaw:u.body.rotation.y,pose:u.animation,look:data.custom,yp:game.player.y,backing:d.size,quality:d.gpuQuality,css:[c.x,c.y,c.width,c.height],calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,items:{}};
   const steel=new THREE.Box3();
   for(const s of u.slots){
    if(!s.visible)continue;
    const bounds=new THREE.Box3(),pigments=[],v=new THREE.Vector3();
    s.traverseVisible(m=>{
     if(!m.isSkinnedMesh)return;
     m.skeleton.update();pigments.push(m.material.name);
     for(let i=0;i<m.geometry.attributes.position.count;i++){
      m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);
      if(s.userData.equip_slot==='longsword')steel.expandByPoint(v);
      v.project(d.camera);
      v.x=(1+v.x)*c.width*.5+c.x;v.y=(1-v.y)*c.height*.5+c.y;bounds.expandByPoint(v);
     }
    })
    if(bounds.isEmpty())continue;
    const b=[bounds.min.x,bounds.min.y,bounds.max.x,bounds.max.y].map(v=>Math.round(v*10)*.1);
    if(!b.every(Number.isFinite))throw Error('Invalid hero bounds');
    state.items[s.userData.equip_slot]={b,pigments};
   }
   if(!state.head||u.geometryTier!=='combat'||u.face.size!==8||u.wardrobe!=='wayfarer')throw Error('Missing hero');
   if(steel.isEmpty())throw Error('Missing sword');
   state.blade=[...steel.min.toArray(),...steel.max.toArray()];
   return state;
  }
 }
}

function scene(after){
 const html=fs.readFileSync(path.join(root,'index.html'));
 const parts=[];let offset=0;
 function patch(startMark,endMark,content,keep=false){
  const start=html.indexOf(startMark,offset);
  assert(start>=offset,'Missing '+startMark);
  const i=keep?start+Buffer.byteLength(startMark):start;
  const j=html.indexOf(endMark,i);
  assert(j>i,'Missing '+endMark);
  parts.push(html.subarray(offset,i),Buffer.from(content));
  offset=j;
 }
 if(after){
  const assets=path.join(build,'assets/sculpture');
  const manifest=JSON.parse(fs.readFileSync(path.join(assets,'manifest.json')));
  const report=JSON.parse(fs.readFileSync(path.join(build,'review/slots.json')));
  for(const id of ['hero','heroCombat']){
   const data=fs.readFileSync(path.join(assets,id+'.glb.gz'));
   assert.equal(digest(data),manifest[id].sha256);
   assert.equal(report[id].unchanged,45);
   patch('<script id="sculptureAsset-'+id+'" type="application/octet-stream">','</script>',data.toString('base64'),true);
  }
  const tag='<script id="sculptureAsset-sharedImages" type="application/octet-stream">';
  const i=html.indexOf(tag,offset),j=html.indexOf('</script>',i);
  assert(i>=offset&&j>i);
  assert.equal(digest(Buffer.from(html.toString('ascii',i+tag.length,j),'base64')),report.sharedDictionarySha256);
  // The native cowl and sword shoulder already include their silhouette.
  // Compare three head proportions without stretching the new clothing.
  patch(" const fits={\n  'shoulders.R'"," const dye={"," const fits={};\n");
  patch(" h.scale.multiply(row.cut);"," row.finalQ.copy(h.quaternion);",[
   " if(window.studyCut==='mid'){h.scale.multiply(new THREE.Vector3(1.16,1.12,1.16));h.rotateX(-.14)}",
   " else if(window.studyCut!=='native'){h.scale.multiply(row.cut);h.rotateX(-.165)}\n"
  ].join('\n'));
 }
 const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 const i=html.indexOf(seam,offset);assert(i>offset);
 const source=fs.readFileSync(path.join(__dirname,'scene-direction.cjs'),'utf8');
 const a=source.indexOf('function fixture()'),b=source.indexOf('(async()=>',a);assert(a>0&&b>a);
 parts.push(html.subarray(offset,i),Buffer.from('\n('+source.slice(a,b)+')();('+probe.toString()+')();\n'),html.subarray(i));
 return Buffer.concat(parts);
}

async function capture(rt,after){
 rt.serveHTML(scene(after));
 const dir=path.join(rt.resultsDir,'crosswind',after?'after':'before');
 fs.mkdirSync(dir,{recursive:true});
 const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2});
 const errors=[],metrics={};
 p.setDefaultTimeout(120000);
 p.on('pageerror',e=>errors.push(e.message));
 p.on('console',m=>{if(/THREE\.PropertyBinding|THREE\.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,200));});
 try{
  const shot=name=>p.screenshot({path:path.join(dir,name+'.jpg'),type:'jpeg',quality:95,animations:'disabled'});
  await p.goto(rt.baseURL);
  await p.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'));
  await p.click('#introDelve');
  const setup=async()=>{
   // A repeated setup reuses the same scene and camera while replacing
   // the enemy instances. Force a redraw before inspecting their bindings.
   await p.evaluate(()=>{
    __stageReview.set(0,'','sword',1);
    __stageReview.stats(2);
   });
   await p.waitForFunction(()=>!!__stageReview.ready());
   await p.evaluate(()=>__stageReview.stats(2));
  };
  await setup();
  for(const pose of ['idle','cut','run','guard']){
   const variants=after&&['idle','cut'].includes(pose)?['native','mid','field']:['field'];
   for(const variant of variants){
    const key=variant+'-'+pose;
    const q=await p.evaluate(opts=>__cloak.field(opts),[pose==='guard'?'ward':pose,variant]);
    metrics[key]=q;
    await shot(key);
    if(pose==='cut')assert(q.cue,key+' strike absent');
    assert.equal(q.items.neck.pigments.some(n=>n.includes('rose madder')),after,key+' scarf');
    assert.equal(q.items['shoulders.R'].pigments.some(n=>n.includes('blued oak')),after,key+' pauldron');
    console.log(key,q.head,q.items.neck.b,q.items.cloak.b,q.calls,q.triangles);
   }
  }
  if(after){
   const x=key=>metrics[key+'-idle'].head[0];
   assert(x('native')<x('mid')&&x('mid')<x('field'));
  }
  await setup();
  assert(await p.evaluate(()=>__stageReview.startMotion()));
  metrics.motion=await p.evaluate(()=>__stageReview.animate(48));
  assert(metrics.motion.shown);await shot('field-motion');
  await p.evaluate(()=>__stageReview.endMotion());
  fs.writeFileSync(path.join(dir,'metrics.json'),JSON.stringify(metrics,null,2));
  await p.evaluate(()=>__cloak.hd());
  for(const [key,...view] of [['hd-front',-.38],['hd-portrait',-.55,true],['hd-rear',2.78],
                              ['hd-mine',-.85,false,false,'mine'],['low-front',-.38,false,true]]){
   const data=await p.evaluate(opts=>__cloak.wardrobe(opts),view);
   const jpeg=Buffer.from(data,'base64');
   assert(jpeg.length>9000,key+' empty capture');
   fs.writeFileSync(path.join(dir,key+'.jpg'),jpeg);
  }
  assert.deepEqual(errors,[]);
  return metrics;
 }finally{await p.close();}
}

(async()=>{
 const rt=await createRuntime();
 try{
  const before=await capture(rt,false),after=await capture(rt,true);
  for(const key of ['field-idle','field-cut','field-guard','field-run']){
   const a=before[key],b=after[key];
   assert.deepEqual(b.head,a.head);
   assert.equal(a.yaw,b.yaw);
   assert(a.blade.every((v,i)=>Math.abs(v-b.blade[i])<.01),key+' sword displacement');
   assert(b.calls<=a.calls+6&&b.triangles<=a.triangles*1.02,key+' budget');
  }
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
