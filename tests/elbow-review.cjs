// Run node tests/elbow-review.cjs build/elbow against a synchronized
// index.html. The same action and workpiece are used for both armories.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createHash}=require('node:crypto'),{createRuntime}=require('./runtime.cjs');
const root=path.resolve(__dirname,'..');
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
 };
}
function closeup(){
 window.__graverView=(angle)=>{
  const d=delve3D,q=d.labor,u=q.hero.userData;
  if(q.kind!=='rune'||u.geometryTier!=='combat')throw Error('Missing compact workshop actor');
  const old=q.camera,bg=q.scene.background;
  const eye=old.clone();
  const guard=angle==='left'||angle==='right';
  let yaw=angle==='reverse'?q.hero.rotation.y+1.05:angle==='table'?q.hero.rotation.y:0;
  if(guard)yaw=q.hero.rotation.y+(angle==='left'?1:-1)*1.74;
  eye.position.set(10*Math.sin(yaw),guard ? .58 : angle==='table'?7.0:2.75,10*Math.cos(yaw));
  eye.lookAt(0,0,0);
  eye.updateMatrixWorld(true);
  const world=id=>u.labor.bones.get(id).getWorldPosition(new THREE.Vector3());
  // Lock to the same sternum or elbow joint in the two armories.
  const guide=new THREE.Vector3(...D3_WARDING_CATALOG.rune.contact.grip).applyAxisAngle(new THREE.Vector3(0,1,0),q.hero.rotation.y);
  const center=guard?world(angle==='left'?'forearmL':'forearmR'):world('chest').add(new THREE.Vector3(.05,.08,.06));
  const target=center.applyMatrix4(eye.matrixWorldInverse);
  const h=guard ? .205 : .508,w=h*2.6/2.87;
  Object.assign(eye,{left:target.x-w,right:target.x+w,top:target.y+h,bottom:target.y-h});
  eye.updateProjectionMatrix();
  q.camera=eye;q.last=null;q.scene.background=new THREE.Color(0x1a2332);
  try{
   paintLaborActor(d,q,guard?295:245,q.lastFrame.phase,true);
   const keys=['chest','head','footL','footR','upper_armL','forearmL','handL','upper_armR','forearmR','handR','weaponL','weaponR'];
   const points=Object.fromEntries(keys.map(k=>[k,world(k).toArray()]));
   const error=guide.distanceTo(world('weaponL'));
   const wrists=['L','R'].map(side=>{
    const forearm=world('hand'+side).sub(world('forearm'+side));
    const palm=world('middle01'+side).sub(world('hand'+side));
    return forearm.angleTo(palm)*180/Math.PI;
   });
   return {
    points,error,wrists,tip:q.item.tip.getWorldPosition(new THREE.Vector3()).toArray(),phase:q.lastFrame.phase,wd:u.wardrobe,
    calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,
    img:q.surface.toDataURL('image/jpeg',.96).split(',')[1]
   };
  }finally{
   q.camera=old;q.last=null;q.scene.background=bg;
  }
 };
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
 const src=fs.readFileSync(path.join(__dirname,'warding-stage.cjs'),'utf8');
 const ix=src.indexOf('function fixture()'),iy=src.indexOf('(async()=>',ix);
 assert(ix>0&&iy>ix);
 const setup=[src.slice(ix,iy),closeup.toString(),probe.toString()].map(t=>'('+t+')();').join('');
 const run='resize();resetRun();refreshUI();intro();render();';
 chunks.push(a.subarray(offset,i),Buffer.from('\n'+setup+run),a.subarray(i+Buffer.byteLength(seam)));
 return Buffer.concat(chunks.map(q=>Buffer.isBuffer(q)?q:Buffer.from(q)));
}
async function main(){
 const dirs=process.argv.slice(2).map(p=>path.resolve(p));
 assert(dirs.length,'Supply the baked elbow build folder');
 const rt=await createRuntime(),errors=[],baseline=new Map();
 try{
  for(const dir of [root,...dirs]){
   const label=dir===root?'source':path.basename(dir);
   const out=path.join(rt.resultsDir,'elbow',label);
   fs.mkdirSync(out,{recursive:true});
   const shot=(file,img)=>{
    const buf=Buffer.from(img,'base64');assert(buf.length>7500,'Empty view '+file);
    fs.writeFileSync(path.join(out,file+'.jpg'),buf);
   };
   rt.serveHTML(html({dir}));
   const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
   p.setDefaultTimeout(120000);
   p.on('pageerror',e=>errors.push(e.message.slice(0,160)));
   p.on('console',m=>{if(/THREE\.PropertyBinding|THREE\.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,200));});
   await p.goto(rt.baseURL);
   await p.waitForSelector('#introDelve');
   await p.evaluate(()=>__woven.enter('rune'));
   await p.waitForFunction(()=>__woven.ready());
   for(const frame of [1,33,41]){
    const phase=(frame-1)/64;
    const sample=await p.evaluate(v=>__woven.pose(v),phase);
    assert(!sample.failed&&sample.kind==='rune'&&sample.gap<.01&&sample.tris<16000);
    assert(sample.error===null||sample.error<.002);
    assert(Math.abs(sample.phase-phase)<.00002);
    await p.screenshot({path:path.join(out,'phone-'+frame+'.jpg'),type:'jpeg',quality:96,scale:'device',animations:'disabled'});
    const views=frame===41?['front','reverse','right','left','table']:['front','reverse'];
    for(const view of views){
     const {img,...meta}=await p.evaluate(v=>__graverView(v),view);
     const key=view+'-'+frame;
     shot(key,img);assert.equal(meta.wd,'wayfarer');assert(meta.error<.002);
     if(dir===root)baseline.set(key,meta);
     else{
      const before=baseline.get(key);
      assert.deepEqual(meta.points,before.points);
      assert.deepEqual(meta.tip,before.tip);
      assert(meta.calls<=before.calls+4&&meta.triangles<=before.triangles+50);
     }
     console.log(label,key,meta.calls,meta.triangles);
    }
    assert.deepEqual(errors,[]);
   }
   await p.evaluate(()=>__cloak.hd());
   for(const [key,...view] of [['hd-guard',-.76],['hd-back',2.23],['hd-mine',-.95,false,false,'mine'],['compact-guard',-.76,false,true]]){
    const img=await p.evaluate(v=>__cloak.wardrobe(v),view);
    shot(key,img);
   }
   await p.close();assert.deepEqual(errors,[]);
  }
 }finally{await rt.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
