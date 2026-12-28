// Run node tests/graver-pose.cjs build/warding/raw/warding-catalog.js
// after building the game from the intended armory and the reference clip.
// The paired cameras share the production workpiece, lights, and action.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
const root=path.join(__dirname,'..');

function read(file){
 const src=fs.readFileSync(file,'utf8');
 const match=src.match(/const D3_WARDING_CATALOG=(\{.*\});\s*$/s);
 assert(match,'Expected a generated Warding catalog');
 const stations=JSON.parse(match[1]);
 const {curves}=stations.rune;
 delete stations.rune.curves;
 const raw=Buffer.from(curves,'base64');
 assert.equal(raw.toString('base64'),curves);
 const tracks=new Map();
 let cursor=0;
 for(const [name,prop,count] of stations.rune.bones){
  const n=count*({p:6,q:8})[prop],id=name+' '+prop;
  assert(!tracks.has(id));
  tracks.set(id,raw.subarray(cursor,cursor+n));cursor+=n;
 }
 assert.equal(cursor,raw.length);
 return {stations,tracks,curves};
}

function compare(a,b){
 assert.deepEqual(Object.keys(a.stations),Object.keys(b.stations));
 assert(JSON.stringify(a.stations.ward)===JSON.stringify(b.stations.ward),'Changed loom action or tool');
 for(const key of Object.keys(a.stations.rune)){
  assert(JSON.stringify(a.stations.rune[key])===JSON.stringify(b.stations.rune[key]),'Changed graver '+key);
 }
 assert.deepEqual(Object.keys(a.stations.rune),Object.keys(b.stations.rune));
 const allowed=['clavicle.L q','upper_arm.L q','forearm.L q','hand.L q'];
 const changed=Array.from(a.tracks.keys()).filter(k=>!a.tracks.get(k).equals(b.tracks.get(k)));
 assert(changed.length&&changed.every(k=>allowed.includes(k)),JSON.stringify(changed));
 console.log('Changed arm tracks',changed);
}

function closeup(){
 window.__graverView=(angle)=>{
  const d=delve3D,q=d.labor,u=q.hero.userData;
  if(q.kind!=='rune'||u.geometryTier!=='combat')throw Error('Missing compact workshop actor');
  const old=q.camera,bg=q.scene.background;
  const eye=old.clone();
  const yaw=angle==='reverse'?q.hero.rotation.y+1.05:0;
  eye.position.set(10*Math.sin(yaw),2.75,10*Math.cos(yaw));
  eye.lookAt(0,0,0);
  eye.updateMatrixWorld(true);
  const world=id=>u.labor.bones.get(id).getWorldPosition(new THREE.Vector3());
  // Lock the frame to the sternum. No camera compensation for shoulder movement.
  const target=world('chest').add(new THREE.Vector3(.05,.08,.06)).applyMatrix4(eye.matrixWorldInverse);
  const h=.508,w=h*2.6/2.87;
  Object.assign(eye,{left:target.x-w,right:target.x+w,top:target.y+h,bottom:target.y-h});
  eye.updateProjectionMatrix();
  q.camera=eye;q.last=null;q.scene.background=new THREE.Color(0x1a2332);
  try{
   paintLaborActor(d,q,360,q.lastFrame.phase,true);
   const keys=['chest','head','footL','footR','upper_armL','forearmL','handL','weaponL','weaponR'];
   const points=Object.fromEntries(keys.map(k=>[k,world(k).toArray()]));
   return {
    points,phase:q.lastFrame.phase,wd:u.wardrobe,
    calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,
    img:q.surface.toDataURL('image/jpeg',.96).split(',')[1]
   };
  }finally{
   q.camera=old;q.last=null;q.scene.background=bg;
  }
 };
}

async function main(){
 assert(process.argv[2],'Provide the candidate warding-catalog.js');
 const a=read(process.argv[3]||path.join(root,'src/warding-catalog.js'));
 const b=read(process.argv[2]);
 compare(a,b);
 const source=fs.readFileSync(path.join(__dirname,'warding-stage.cjs'),'utf8');
 const fixture=source.slice(source.indexOf('function fixture('),source.indexOf('(async()=>{'));
 assert(fixture.startsWith('function fixture(')&&fixture.includes('window.__woven'));
 const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
 const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
 assert.equal(html.split(seam).length,2);
 const rt=await createRuntime(),errors=[],baseline=new Map();
 const dst=path.join(rt.resultsDir,'graver');
 fs.mkdirSync(dst,{recursive:true});
 try{
  for(const [name,version] of [['source',a],['brace',b]]){
   const hook='D3_WARDING_CATALOG.rune.curves='+JSON.stringify(version.curves)+';('+fixture+')();('+closeup.toString()+')();';
   rt.serveHTML(html.replace(seam,()=>hook+'resize();resetRun();refreshUI();intro();render();'));
   const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
   p.setDefaultTimeout(120000);
   p.on('pageerror',e=>errors.push(e.message.slice(0,180)));
   p.on('console',m=>{if(/THREE\.PropertyBinding|THREE\.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text().slice(0,200));});
   await p.goto(rt.baseURL);
   await p.waitForSelector('#introDelve');
   await p.evaluate(()=>__woven.enter('rune'));
   await p.waitForFunction(()=>__woven.ready());
   for(const frame of [1,13,33,41,53]){
    const phase=(frame-1)/64;
    const out=await p.evaluate(v=>__woven.pose(v),phase);
    assert(!out.failed&&out.kind==='rune'&&out.gap<.01&&out.tris<16000);
    assert(out.error===null || out.error<.002);
    assert(Math.abs(out.phase-phase)<.00002);
    const save=view=>path.join(dst,name+'-'+view+'-'+frame+'.jpg');
    await p.screenshot({path:save('phone'),type:'jpeg',quality:96,scale:'device',animations:'disabled'});
    for(const view of ['front','reverse']){
     const {img,...meta}=await p.evaluate(v=>__graverView(v),view);
     const bytes=Buffer.from(img,'base64');
     assert(bytes.length>9500);
     fs.writeFileSync(save(view),bytes);
     assert.equal(meta.wd,'wayfarer');
     const key=view+'-'+frame;
     if(name==='source')baseline.set(key,meta);
     else{
      const before=baseline.get(key);
      const dist=k=>1000*Math.hypot(...meta.points[k].map((v,i)=>v-before.points[k][i]));
      for(const k of ['chest','head','footL','footR','weaponR'])assert(dist(k)<.01,k);
      assert(dist('handL')<1&&dist('weaponL')<1,'Offhand registration drift');
      assert(dist('upper_armL')<36&&dist('forearmL')<56,'Excessive motion');
      console.log(key,'delta mm',...['upper_armL','forearmL','handL','weaponL'].map(k=>dist(k).toFixed(3)));
     }
    }
    assert.deepEqual(errors,[]);
   }
   await p.close();
  }
 }finally{await rt.close();}
}

main().catch(e=>{console.error(e);process.exitCode=1});
