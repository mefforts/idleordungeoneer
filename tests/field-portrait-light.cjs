// Run with node tests/field-portrait-light.cjs after npm run build.
// Capture one pose per outfit. Only the live arena light inputs vary.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');

function fixture(){
 window.fieldPortraitSamples=async()=>{
  const d=initDelve3D(),canvas=$('fieldPortrait');
  if(!d||!canvas)throw Error('Field portrait unavailable');
  await d3SculptureRequest('heroCombat');
  if(!d3SculptureReady('heroCombat'))throw Error('Combat rig unavailable');
  if(d.renderer.domElement.width<122||d.renderer.domElement.height<122)throw Error('Combat surface too small');
  const u=d.groundUniforms,fields=[u.groveStage,u.foundryStage,u.cryptStage,u.riftStage,u.fixtureCount];
  const prior=fields.map(f=>f.value),lights=[...u.fixtureLamps.value,...u.fixtureTints.value];
  const original=lights.map(v=>v.clone());
  const zones=['Neutral','Grove','Foundry','Crypt','Rift'],rows=[],shots=[];
  const sheet=document.createElement('canvas');sheet.width=390;sheet.height=212;
  const ctx=sheet.getContext('2d');
  ctx.fillStyle='#101e2e';ctx.fillRect(0,0,sheet.width,sheet.height);
  ctx.fillStyle='#fff0d6';ctx.textAlign='center';ctx.font='12px sans-serif';
  zones.forEach((name,i)=>ctx.fillText(name,39+78*i,18));
  try{
   for(let i=0;i<3;i++){
    u.fixtureLamps.value[i].set(-12+12*i,4,25,125);
    u.fixtureTints.value[i].set(.48,.17+.07*i,.06);
   }
   for(const [row,kit] of ['', 'melee_1'].entries()){
    const spec=d3HeroSpec({custom:defaults().custom,equippedArmor:kit});
    const actor=d3SculptureHero(spec,true);
    let reference;
    try{
     for(const [i,zone] of zones.entries()){
      const expected=[0,0,0,0,i?1+(i-1)%3:0];
      if(i)expected[i-1]=1+i%3;
      fields.forEach((f,j)=>{f.value=expected[j];});
      // Force a real draw, never a cache hit from the previous room.
      actor.userData.renderTag=spec.key+':probe:'+zone;
      canvas.width=canvas.height=122;
      delete canvas.dataset.renderMode;
      d3FieldCameo(d,actor,true);
      if(canvas.dataset.renderMode!=='sculpture')throw Error('Missing capture in '+zone);
      const rgba=canvas.getContext('2d').getImageData(0,0,122,122).data;
      reference??=rgba;
      let opaque=0,changed=0;
      for(let k=0;k<rgba.length;k+=4){
       if(rgba[k+3]>192)opaque++;
       if(rgba[k]!==reference[k]||rgba[k+1]!==reference[k+1]||
          rgba[k+2]!==reference[k+2]||rgba[k+3]!==reference[k+3])changed++;
      }
      const restored=fields.every((f,j)=>f.value===expected[j]);
      rows.push({outfit:kit||'wayfarer',zone,opaque,changed,restored});
      shots.push(canvas.toDataURL('image/png').split(',')[1]);
      ctx.drawImage(canvas,i*78+1,row*92+29,76,76);
     }
    }finally{d3SculptureDispose(actor);}
   }
  }finally{
   fields.forEach((f,j)=>{f.value=prior[j];});
   lights.forEach((v,i)=>v.copy(original[i]));
   d.fieldLook=undefined;delete canvas.dataset.renderMode;
  }
  return {rows,shots,sheet:sheet.toDataURL('image/png').split(',')[1]};
 };
}

(async()=>{
 const rt=await createRuntime();
 try{
  const dir=process.env.PORTRAIT_REVIEW_DIR||path.join(rt.resultsDir,'field-portrait-light');
  fs.mkdirSync(dir,{recursive:true});
  const source=fs.readFileSync(process.env.PORTRAIT_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,()=> '('+fixture.toString()+')();'+seam));
  const page=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(/THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
  await page.goto(rt.baseURL,{timeout:120000});
  await page.waitForSelector('#introDelve');
  await page.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'));
  await page.click('#introDelve');
  const {rows,shots,sheet}=await page.evaluate(()=>window.fieldPortraitSamples());
  const save=(name,b64)=>fs.writeFileSync(path.join(dir,name+'.png'),Buffer.from(b64,'base64'));
  save('zones-390',sheet);
  rows.forEach((r,i)=>save(r.outfit+'-'+r.zone,shots[i]));
  fs.writeFileSync(path.join(dir,'samples.json'),JSON.stringify(rows,null,2)+'\n');
  assert.deepEqual(errors,[]);
  assert.equal(rows.length,10);
  assert(shots[0]!==shots[5],'Different outfits returned the same cached face');
  for(const row of rows){
   assert(row.opaque>500,'Empty portrait '+JSON.stringify(row));
   assert(row.restored,'Changed the combat lights '+JSON.stringify(row));
   assert.equal(row.changed,0,JSON.stringify(row));
  }
  console.log('Two field portraits match across all four regions. All combat lights restored.');
 }finally{await rt.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
