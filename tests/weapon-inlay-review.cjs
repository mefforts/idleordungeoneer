// At each LOD inspect the actual six native meshes. Columns are unmarked,
// first cut, lower chevron, crown and the same crown on a spent riposte.
// The additional phone and portrait shots retain the game's own framing.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');

function fixture(){
 update=()=>{};
 const check=(ok,msg)=>{if(!ok)throw Error(msg);};
 const png=c=>c.toDataURL('image/png').split(',')[1];
 const read=root=>root.userData.inlay.value.toArray();
 const rows=[
  ['sword','longsword',.162],['greatsword','greatsword',.245],
  ['polearm','glaive',.245],['shield','shield',.246],
  ['staff','staff',.155],['bow','bow',.165]
 ];
 async function start(){
  closeDrawer(false);hideOverlay(true);
  data=defaults();data.combatView3D=data.sculptureDetail=true;
  data.tutorialSeen=data.onboardingDone=data.skillsNudgeSeen=true;
  data.equipmentVersion=1;data.reducedMotion=false;
  normalizeZone();normalizeProgression();resetRun();
  game.status='running';game.scene='combat';game.manualPaused=game.menuPaused=false;
  game.frame=4;game.enemies.length=0;
  data.unlockedWeapons=rows.map(r=>r[0]);
  data.weaponType='sword';data.styles.melee.weapon=0;projectCombatStyle();
  check(initDelve3D(),'WebGL unavailable');
  for(const name of ['heroCombat','hero']){
   await d3SculptureRequest(name);
   check(d3SculptureReady(name),name+' unavailable');
  }
  resize();refreshUI();
 }
 function sheet(combat){
  const d=initDelve3D(),r=d.renderer;
  const {scene,camera}=d3FittingLightRig(d);
  const actor=d3SculptureHero(d3HeroSpec(data),combat),u=actor.userData;
  scene.background=new THREE.Color(0x101e2e);
  scene.add(actor);actor.updateMatrixWorld(true);
  const W=180,H=198,atlas=document.createElement('canvas');
  atlas.width=W*5;atlas.height=H*rows.length;
  const ctx=atlas.getContext('2d'),tile=ctx.createImageData(W,H);
  const target=new THREE.WebGLRenderTarget(W,H),prior=r.getRenderTarget();
  const priorColor=r.getClearColor(new THREE.Color()),opacity=r.getClearAlpha();
  const shadows=r.shadowMap,priorShadow=shadows.enabled;
  target.texture.colorSpace=THREE.SRGBColorSpace;
  const pixels=new Uint8Array(W*H*4),stats=[];
  try{
   shadows.enabled=false;r.setRenderTarget(target);
   for(const [j,[weapon,slot,span]] of rows.entries()){
    data.weaponType=weapon;
    d3SculptureEquip(actor,weapon,1);
    const selected=new Set();
    for(const group of u.slots){
     const owned=group.userData.asset_set==='weapons'&&group.userData.equip_slot===slot;
     group.visible=owned;
     if(owned)group.traverse(m=>{if(m.isMesh)selected.add(m);});
    }
    actor.traverse(m=>{if(m.isMesh)m.visible=selected.has(m);});
    const coated=[...selected].filter(m=>m.material.userData.splitLeaf);
    check(coated.length>=1,slot+' lost all eligible finishes');
    const [,x,y]=D3_INLAY_SURFACES[slot];
    const center=u.rig.localToWorld(new THREE.Vector3(x/1000,.913+y/1000,.05));
    const h=span*u.rig.getWorldScale(new THREE.Vector3()).y;
    camera.top=h/2;camera.bottom=-h/2;camera.right=h*W/(2*H);camera.left=-camera.right;
    camera.position.copy(center).add(new THREE.Vector3(0,0,125));
    camera.lookAt(center);camera.updateProjectionMatrix();
    const delta=[];
    let last=null,calls=-1,programs=-1;
    for(const [i,rank] of [0,1,2,3,3].entries()){
     data.styles[styleForWeapon(weapon)].weapon=rank;
     const flash=i===4?d3InlayReturn({caught:3.2,spent:4,chargedUntil:5.4},4.058):0;
     d3InlayShow(actor,d3InlayRank(weapon,1),flash);
     check(read(actor)[0]===rank,'rank mismatch '+weapon);
     r.clear(true,true,true);r.render(scene,camera);
     r.readRenderTargetPixels(target,0,0,W,H,pixels);
     if(i===0){calls=r.info.render.calls;programs=r.info.programs.length;}
     check(calls>0&&r.info.render.calls===calls,slot+' added a draw');
     check(r.info.programs.length===programs,slot+' recompiled on rank change');
     if(last){
      let changed=0;
      for(let k=0;k<pixels.length;k+=4){
       const amount=Math.abs(pixels[k]-last[k])+Math.abs(pixels[k+1]-last[k+1])+Math.abs(pixels[k+2]-last[k+2]);
       if(amount>12)changed++;
      }
      delta.push(changed);
     }
     for(let y=0;y<H;y++)tile.data.set(pixels.subarray((H-y-1)*W*4,(H-y)*W*4),y*W*4);
     ctx.putImageData(tile,i*W,j*H);
     last=pixels.slice();
    }
    stats.push({slot,calls,materials:coated.length,delta});
   }
  }finally{
   shadows.enabled=priorShadow;r.setRenderTarget(prior);r.setClearColor(priorColor,opacity);
   target.dispose();scene.remove(actor);d3SculptureDispose(actor);
  }
  return {png:png(atlas),stats};
 }
 function inspect(){
  const view=document.createElement('canvas');
  view.style.cssText='position:fixed;left:-800px;top:0;width:390px;height:540px';
  document.body.appendChild(view);
  data.weaponType='sword';data.styles.melee.weapon=0;
  const paint=()=>check(d3InspectPortrait(view,.28,true,false),'inspection fallback');
  try{
   paint();
   const before=png(view),actor=d3Inspect.actor,prior=view.dataset.sculpturePortrait;
   check(read(actor)[0]===0,'new equipment already marked');
   data.styles.melee.weapon=1;paint();
   check(prior!==view.dataset.sculpturePortrait&&actor===d3Inspect.actor,'stale or recreated portrait');
   check(read(actor)[0]===1&&read(actor)[1]===0,'portrait missed first refinement');
   const first=png(view);
   data.styles.melee.weapon=3;paint();
   const finished=png(view);
   data.reducedMotion=true;
   const draw=(base=false)=>{
    const mode=d3FittingDraw(view,{t:1,base,gear:data,pose:'idle',angle:.28,near:false,presets:[]});
    check(mode==='sculpture','fitting fallback');
    return read(d3Fitting.actor)[0];
   };
   check(draw()===3&&draw(true)===0,'base preview borrowed a rank');
   data.styles.melee.weapon=1;check(draw()===1,'frozen fitting cached the previous rank');
   return {before,first,finished};
  }finally{d3FittingClose();data.reducedMotion=false;view.remove();}
 }
 function field(i){
  const p=game.player;
  data.weaponType='sword';data.styles.melee.weapon=i===0?0:1;projectCombatStyle();
  game.manualPaused=i<2;
  if(i===0){p.parry=null;game.frame=4;}
  if(i===2){
   p.parry={bearing:null,opened:3.9,until:4.2,readyAt:7.5,caught:-1,chargedUntil:-1,spent:-1};
   check(parryImpact('body'),'parry did not connect');
  }
  if(i===3)check(parryReturn()>1,'return did not connect');
  if(i===4)data.reducedMotion=true;
  if(i===5){data.reducedMotion=false;game.frame+=.40;}
  refreshUI();render();
  const d=delve3D;
  check(d?.player?.userData?.inlay&&!d.sculptureFailed,'combat fallback');
  const [level,flash]=read(d.player);
  check(level===(i===0?0:1),'combat rank invalid '+i);
  check(i===3?flash>.9:flash===0,'wrong return light '+i+' '+flash);
  return {level,flash};
 }
 window.__inlay={start,sheet,inspect,field};
}

(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();'));
  const out=path.join(rt.resultsDir,'weapon-inlay');
  fs.mkdirSync(out,{recursive:true});
  const save=(name,bytes)=>fs.writeFileSync(path.join(out,name+'.png'),Buffer.from(bytes,'base64'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,isMobile:true,hasTouch:true,reducedMotion:'no-preference'});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1200));});
  const call=(method,...args)=>p.evaluate(([name,args])=>window.__inlay[name](...args),[method,args]);
  await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForFunction(()=>!!window.__inlay,null,{timeout:120000});
  await call('start');
  for(const combat of [true,false]){
   const result=await call('sheet',combat),id=combat?'combat':'portrait';
   save('cuts-'+id,result.png);
   console.log(id,JSON.stringify(result.stats));
   assert.equal(result.stats.length,6);
   for(const row of result.stats)assert(row.delta.every(n=>n>12),row.slot+' missing a visible transition');
  }
  const views=await call('inspect');
  for(const [name,image] of Object.entries(views))save('inspect-'+name,image);
  for(const [i,name] of ['plain','first','caught','return','still','decayed'].entries()){
   const q=await call('field',i);
   console.log(name,q.level,q.flash);
   if(i<4)await p.screenshot({path:path.join(out,'field-'+name+'.jpg'),type:'jpeg',quality:96,timeout:120000});
  }
  assert.deepEqual(errors,[]);
 }catch(e){if(errors.length)console.error(errors);throw e;}
 finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
