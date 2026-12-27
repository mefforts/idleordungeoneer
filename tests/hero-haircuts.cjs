// Round-trip every look against the two shipped skeletons, including a
// hidden helmet, two opposite dyes, and a return to the original haircut.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__hairCheck=async()=>{
  closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=data.sculptureDetail=true;
  data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
  normalizeProgression();normalizeZone();resetRun();
  game.status='running';game.manualPaused=game.menuPaused=true;game.enemies=[];setScene('combat',false);render();
  await Promise.all(['hero','heroCombat'].map(k=>d3SculptureRequest(k)));
  const records=[];
  for(const low of [false,true]){
   const seen=new Map();
   for(const style of [0,1,2,3,4,5,0]){
    for(const dye of ['#3f3332','#d8d2b9']){
     const spec=d3HeroSpec({custom:{hair:style,hairColor:dye},equippedArmor:'magic_2',hideDelveHelmet:true});
     const root=d3SculptureHero(spec,low),u=root.userData;
     d3SculpturePose(root,'drawn weapon',.23,false);root.updateMatrixWorld(true);
     const slots=u.slots.filter(o=>o.visible),hair=slots.find(o=>o.userData.equip_slot==='hair');
     if(!hair||slots.some(o=>o.userData.equip_slot==='headgear'))throw Error('Unexpected helmet');
     let chosen,ear;
     hair.traverseVisible(o=>{
      if(!o.isSkinnedMesh)return;
      if(o.material.name.toLowerCase().includes('charcoal ink hair'))chosen=o;
      else if(o.material.name==='Brass')ear=o;
     });
     if(!chosen||!ear)throw Error('Missing visible locks or earring');
     const geo=chosen.geometry,n=geo.attributes.position.count;
     if(seen.has(style)&&seen.get(style)!==geo)throw Error('Cached geometry lost');
     seen.set(style,geo);
     const attrs=geo.attributes,skin=attrs.skinIndex.getX(0);
     if(chosen.skeleton.bones[skin]?.name!=='head')throw Error('Wrong head binding');
     if(![attrs.position,attrs.normal,attrs.color,attrs.skinWeight,attrs.skinIndex].every(a=>a.count===n&&a.array.every(Number.isFinite)))throw Error('Invalid haircut attributes');
     if(!geo.index.array.every(i=>i<n))throw Error('Invalid haircut topology');
     for(let i=0;i<n;i++)if(attrs.skinIndex.getX(i)!==skin||attrs.skinWeight.getX(i)!==1)throw Error('Hair detached from head');
     chosen.computeBoundingBox();
     const b=chosen.boundingBox,span=b.getSize(new THREE.Vector3());
     if(!(span.x>.14&&span.x<.37&&span.y>.16&&span.y<.38&&span.z>.14&&span.z<.35))throw Error('Unexpected posed contour '+span.toArray());
     // Custom pigment is applied after vertex paint in both lighting
     // programs. The material's shared base color stays unchanged.
     const shader={...THREE.ShaderLib.standard,uniforms:{...THREE.ShaderLib.standard.uniforms}};
     chosen.material.onBeforeCompile(shader);
     const tone=shader.uniforms.dyedTone?.value;
     if(!tone?.isColor||tone.getHexString()!==dye.slice(1)||!shader.fragmentShader.includes('dyedTone*body'))
      throw Error('Missing custom hair pigment on '+style+' / '+(low?'combat':'inspection'));
     records.push({low,style,dye,geometry:geo.uuid,triangles:geo.index.count/3,color:tone.toArray()});
     d3SculptureDispose(root);
    }
   }
   const helmet=d3SculptureHero(d3HeroSpec({equippedArmor:'melee_1',custom:{hair:5}}),low);
   if(helmet.userData.slots.some(s=>s.visible&&s.userData.equip_slot==='hair'))throw Error('Locks visible under a helmet');
   d3SculptureDispose(helmet);
  }
  return records;
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const anchor='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const root=path.join(__dirname,'..');
  let html=fs.readFileSync(path.join(root,'index.html'),'utf8');
  // The art-only review ref can be run before the final game integration.
  if(!html.includes('function d3HairFit(')){
   const src=['hair-catalog','hair-fit'].map(n=>fs.readFileSync(path.join(root,'src',n+'.js'),'utf8')).join('\n');
   const hook="if(typeof d3SwordWatch==='function')d3SwordWatch(root);";
   assert.equal(html.split(hook).length,2);
   html=html.replace(hook,()=>hook+'d3HairFit(root,spec,combat);').replace(anchor,()=>src+'\n'+anchor);
  }
  rt.serveHTML(html.replace(anchor,()=>'('+fixture.toString()+')();'+anchor));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const all=await p.evaluate(()=>__hairCheck());
  for(const low of [false,true]){
   const records=all.filter(q=>q.low===low);
   assert.equal(new Set(records.map(q=>q.geometry)).size,6);
   for(let i=0;i<6;i++){
    const styles=records.filter(q=>q.style===i);
    assert.equal(new Set(styles.map(q=>q.geometry)).size,1);
    assert.equal(new Set(styles.map(q=>q.color.join(':'))).size,2);
    assert(styles[0].triangles<=(low?3100:30000));
   }
   console.log(low?'Combat':'Portrait',records.slice(0,12).filter((_,i)=>!(i%2)).map(q=>q.triangles));
  }
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(error=>{console.error(error);process.exit(1);});
