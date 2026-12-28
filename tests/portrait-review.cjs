// Run node tests/portrait-review.cjs build/portrait. PORTRAIT_FIELD=1
// adds matched combat views. FIELD_ONLY=1 skips the wardrobe views.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createHash}=require('node:crypto'),{createRuntime}=require('./runtime.cjs');
const root=path.resolve(__dirname,'..');
const digest=b=>createHash('sha256').update(b).digest('hex');
const field=!!process.env.PORTRAIT_FIELD||!!process.env.FIELD_ONLY;
function stage(){
 window.__portrait={
  async ready(){
   if(!initDelve3D())throw Error('No WebGL');
   await Promise.all(['hero','heroCombat'].map(key=>d3SculptureRequest(key)));
   return d3SculptureReady('hero')&&d3SculptureReady('heroCombat');
  },
  view([name,angle,mood='idle',combat=false,look={},cameo=true]){
   const custom={...data.custom,...look};
   if(look.shade) custom.skinColor=DeepwellAvatar.COLOR_SETS.skinColor.at(-1);
   const spec=d3HeroSpec({...data,custom});
   const actor=d3SculptureHero(spec,combat);
   const q=d3FittingStart(initDelve3D());q.actor=actor;q.scene.add(actor);q.pose='idle';q.cameo=cameo;d3Fitting=q;
   try{
    d3SculptureEquip(actor,'sword',1);
    d3FittingPose(actor,'sword',.39,'idle',true);
    d3FacePose(actor,mood==='blink'?3.18:.39,mood==='focus'?.25:0,0,mood!=='blink');
    d3VigilMood(actor,mood==='blink'?'idle':mood,mood==='focus'?.82:1);
    actor.updateMatrixWorld(true);
    const w=600,h=632,c=document.createElement('canvas');
    d3FittingCapture(q,actor,c,w,h,angle,true);
    const g=c.getContext('2d');g.globalCompositeOperation='destination-over';g.fillStyle='#172333';g.fillRect(0,0,w,h);
    const state=actor.userData;
    return {img:c.toDataURL('image/jpeg',.97).split(',')[1],name:state.animation,combat:state.geometryTier,wd:state.wardrobe,draw:q.d.renderer.info.render.calls,tris:q.d.renderer.info.render.triangles};
   }finally{d3FittingClose();}
  },
  field(pose){
   const d=delve3D,p=game.player,u=d.player.userData;
   Object.assign(p,{x:-8,y:64,vx:0,vy:0,facing:-1,aimTarget:null,attackPose:0});
   if(pose==='run')Object.assign(p,{vx:75,vy:-80});
   if(pose==='side')Object.assign(p,{vx:-101,vy:0});
   if(pose==='ward')p.parry={opened:2.02,caught:-1,until:2.37,bearing:2.8};else p.parry=null;
   game.attackTimer=pose==='cut'?0:pose==='tell'?.11:.62;
   game.frame=2.15;d.gpuQuality=2;u.lastFacingAt=null;
   d.staticTag='';render();d.player.updateMatrixWorld(true);
   const c=d.renderer.domElement.getBoundingClientRect(),state={cue:!!u.swordCue,head:u.fieldFit?.head?.scale?.toArray(),yaw:u.body.rotation.y,pose:u.animation,look:data.custom,yp:game.player.y,backing:d.size,quality:d.gpuQuality,css:[c.x,c.y,c.width,c.height],calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,items:{}};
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
function html(candidate){
 const a=fs.readFileSync(path.join(root,'index.html'));
 const chunks=[];let offset=0;
 for(const id of ['hero','heroCombat']){
  const tag='<script id="sculptureAsset-'+id+'" type="application/octet-stream">';
  const where=a.indexOf(tag,offset);assert(where>=offset);
  const start=where+Buffer.byteLength(tag),end=a.indexOf('</script>',start);
  assert(start>=offset&&end>start);
  const current=Buffer.from(a.toString('ascii',start,end),'base64');
  const src=path.join(candidate.dir,'assets/sculpture');
  const payload=fs.readFileSync(path.join(src,id+'.glb.gz'));
  const sha=JSON.parse(fs.readFileSync(path.join(src,'manifest.json')))[id].sha256;
  assert.equal(digest(payload),sha);
  const prior=JSON.parse(fs.readFileSync(path.join(root,'assets/sculpture/manifest.json')))[id].sha256;
  assert.equal(prior,digest(current));
  chunks.push(a.subarray(offset,start),payload.toString('base64'));offset=end;
 }
 const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 const i=a.indexOf(seam,offset);assert(i>offset);
 let setup='';
 if(field){
  const text=fs.readFileSync(path.join(__dirname,'scene-direction.cjs'),'utf8');
  const ix=text.indexOf('function fixture()'),iy=text.indexOf('(async()=>',ix);
  assert(ix>0&&iy>ix);
  setup='('+text.slice(ix,iy)+')();';
 }
 const run=field?seam:'resize();resetRun();refreshUI();intro();render();';
 chunks.push(a.subarray(offset,i),Buffer.from('\n('+stage.toString()+')();'+setup+run),a.subarray(i+Buffer.byteLength(seam)));
 return Buffer.concat(chunks.map(q=>Buffer.isBuffer(q)?q:Buffer.from(q)));
}
(async()=>{
 const versions=process.argv.slice(2).map(dir=>({dir:path.resolve(dir),label:path.basename(dir)}));
 assert(versions.length,'node tests/portrait-review.cjs build/portrait');
 if(field||!process.env.SKIP_SOURCE)versions.unshift({dir:root,label:'source'});
 assert.equal(new Set(versions.map(v=>v.label)).size,versions.length);
 assert(versions.every(v=>/^[A-Za-z0-9_-]+$/.test(v.label)));
 const rt=await createRuntime(),errors=[],baseline=new Map();
 try{
  for(const candidate of versions){
   const out=path.join(rt.resultsDir,'portrait',candidate.label),records=[];fs.mkdirSync(out,{recursive:true});
   rt.serveHTML(html(candidate));
   const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
   p.setDefaultTimeout(120000);
   p.on('pageerror',e=>errors.push(e.message));
   p.on('console',m=>{if(/THREE\.PropertyBinding|THREE\.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,200));});
   await p.goto(rt.baseURL);
   await p.waitForSelector('#introDelve');
   if(field){
    await p.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'));
    await p.click('#introDelve');
    await p.evaluate(()=>{__stageReview.set(0,'','sword',1);__stageReview.stats(2);});
    await p.waitForFunction(()=>!!__stageReview.ready());
    await p.evaluate(()=>__stageReview.stats(2));
    for(const pose of ['idle','cut','ward','run']){
     const file='field-'+pose;
     const q=await p.evaluate(v=>__portrait.field(v),pose);
     await p.screenshot({path:path.join(out,file+'.jpg'),scale:'device',type:'jpeg',quality:97,animations:'disabled'});
     assert.deepEqual(errors,[]);
     if(pose==='cut')assert(q.cue,file+' sword cue');
     assert(q.items.head&&q.items.hair&&q.items.neck);
     assert(q.items.neck.pigments.some(n=>n.includes('rose madder')));
     if(candidate.label==='source')baseline.set(file,q);
     else {
      const a=baseline.get(file);
      assert.deepEqual(q.head,a.head);
      assert.equal(q.yaw,a.yaw);
      assert(q.blade.every((z,i)=>Math.abs(z-a.blade[i])<.01));
      for(const id of ['neck','shoulders.L','shoulders.R','cloak'])assert.deepEqual(q.items[id],a.items[id]);
      assert(q.calls<=a.calls&&q.triangles<=a.triangles*1.02);
     }
     console.log(candidate.label,file,q.items.head.b,q.items.hair.b,q.calls,q.triangles);
     records.push({file,...q});
    }
   }
   if(!process.env.FIELD_ONLY){
   assert(await p.evaluate(()=>__portrait.ready()));
   for(const test of [['front',.02],['left',-.56],['right',.77],['profile',1.51],['ear',-1.34],['rear',2.80],['blond',-.44,'idle',false,{eyes:1,hairColor:'#dcb76e',eyeColor:'#8564c1'}],['focus',-.53,'focus',false,{},false],['combat',-.53,'focus',true],['blink',.29,'blink'],['victory',.38,'victory',false,{eyes:2,hair:3,eyeColor:'#4aaeb2',shade:1}],['dusk',-.37,'idle',false,{eyes:3,hair:4,eyeColor:'#b78b42',shade:1}],['travel',.59,'idle',true,{},false]]){
    if(process.env.VIEWS&&!process.env.VIEWS.split(',').includes(test[0]))continue;
    const {img,...meta}=await p.evaluate(v=>__portrait.view(v),test);
    const file=test[0];
    fs.writeFileSync(path.join(out,file+'.jpg'),Buffer.from(img,'base64'));
    assert.deepEqual(errors,[]);
    assert.equal(meta.wd,'wayfarer');
    console.log(candidate.label,file,meta.name,meta.combat,meta.draw,meta.tris);
    records.push({file,...meta});
   }
   }
   await p.close();assert(records.length);
   fs.writeFileSync(path.join(out,'meta.json'),JSON.stringify(records,null,2)+'\n');}
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exit(1)})
