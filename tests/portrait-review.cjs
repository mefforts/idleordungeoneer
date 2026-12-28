const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createHash}=require('node:crypto'),{createRuntime}=require('./runtime.cjs');
const root=path.resolve(__dirname,'..');
const digest=b=>createHash('sha256').update(b).digest('hex');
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
 chunks.push(a.subarray(offset,i),Buffer.from('\n('+stage.toString()+')();resize();resetRun();refreshUI();intro();render();'),a.subarray(i+Buffer.byteLength(seam)));
 return Buffer.concat(chunks.map(q=>Buffer.isBuffer(q)?q:Buffer.from(q)));
}
(async()=>{
 const versions=process.argv.slice(2).map(dir=>({dir:path.resolve(dir),label:path.basename(dir)}));
 assert(versions.length,'node tests/portrait-review.cjs build/portrait');
 if(!process.env.SKIP_SOURCE)versions.unshift({dir:root,label:'source'});
 assert.equal(new Set(versions.map(v=>v.label)).size,versions.length);
 assert(versions.every(v=>/^[A-Za-z0-9_-]+$/.test(v.label)));
 const rt=await createRuntime(),errors=[];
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
   assert(await p.evaluate(()=>__portrait.ready()));
   for(const test of [['front',.02],['left',-.56],['right',.77],['profile',1.51],['focus',-.53,'focus',false,{},false],['combat',-.53,'focus',true],['blink',.29,'blink'],['victory',.38,'victory',false,{eyes:2,hair:3,eyeColor:'#4aaeb2',shade:1}],['dusk',-.37,'idle',false,{eyes:3,hair:4,eyeColor:'#b78b42',shade:1}],['travel',.59,'idle',true,{},false]]){
    if(process.env.VIEWS&&!process.env.VIEWS.split(',').includes(test[0]))continue;
    const {img,...meta}=await p.evaluate(v=>__portrait.view(v),test);
    const file=test[0];
    fs.writeFileSync(path.join(out,file+'.jpg'),Buffer.from(img,'base64'));
    assert.deepEqual(errors,[]);
    assert.equal(meta.wd,'wayfarer');
    console.log(candidate.label,file,meta.name,meta.combat,meta.draw,meta.tris);
    records.push({file,...meta});
   }
   await p.close();assert(records.length);
   fs.writeFileSync(path.join(out,'meta.json'),JSON.stringify(records,null,2)+'\n');}
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exit(1)})
