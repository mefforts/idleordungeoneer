// Exercise the real shipped rigs, workshop tracks, fitting room and battlefield.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const check=(ok,reason)=>{if(!ok)throw Error(reason);};
 const count=o=>(o.geometry.index?.count||o.geometry.attributes.position.count)/3;
 const layers=u=>u.slots.filter(o=>o.visible&&o.userData.regalia);
 const dye=tier=>['#3f3332','#d8d2b9','#a75f41'][tier-1];
 function gear(kind,tier,helmet,weapon){
  return {...data,equippedArmor:kind+'_'+tier,weaponType:weapon,hideDelveHelmet:!helmet,
   custom:DeepwellAvatar.normalizeCustom({...data.custom,hair:tier+1,hairColor:dye(tier)})};
 }
 window.__regalia={
  async setup(){
   closeDrawer(false);hideOverlay(true);data=defaults();data.combatView3D=data.sculptureDetail=true;
   data.onboardingDone=data.tutorialSeen=data.skillsNudgeSeen=data.masteryIntroSeen=true;
   data.equipmentVersion=data.tierProgressionVersion=1;normalizeProgression();normalizeZone();resetRun();
   game.status='running';game.menuPaused=game.manualPaused=true;
   game.frame=2;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;
   setScene('combat',false);render();
   await Promise.all(['hero','heroCombat'].map(k=>d3SculptureRequest(k)));
   for(const k of ['hero','heroCombat'])check(d3SculptureReady(k),k+': '+D3_SCULPTURE_ASSETS[k].error);
   render();
  },
  field([kind,helmet,weapon]){
   Object.assign(data,gear(kind,3,helmet,weapon));
   data.ownedArmor=[1,2,3].map(i=>kind+'_'+i);
   game.frame+=.3;render();
   const actor=delve3D.player,u=actor.userData;
   check(u.geometryTier==='combat'&&layers(u).length===1+Number(helmet),'Missing combat armor');
   let triangles=0;u.rig.traverseVisible(m=>{if(m.isMesh)triangles+=count(m);});
   check(triangles<42000,'Combat triangle budget '+triangles);
   return {kit:u.kit,triangles,scale:actor.scale.toArray(),hero:u.sculpture,weapon:u.weapon};
  },
  audit(kind){
   const reports=[];
   for(const combat of [true,false])for(const tier of [1,2,3])for(const helmet of [true,false]){
    const root=d3SculptureHero(d3HeroSpec(gear(kind,tier,helmet,'sword')),combat),u=root.userData;
    const slots=u.slots.filter(s=>s.visible),wear=layers(u),catalog=d3RegaliaCatalog(kind);
    check(wear.length===1+Number(helmet),'Missing outfit');
    check(slots.some(s=>s.userData.equip_slot==='hair')===!helmet,'Hair visibility');
    check(slots.filter(s=>s.userData.equip_slot==='headgear').length===Number(helmet),'Helmet visibility');
    check(!slots.some(s=>!s.userData.regalia&&s.userData.asset_set!=='base'&&catalog.replace.includes(s.userData.equip_slot)),'Overlapping kit');
    let joints=0,base;
    u.rig.traverse(o=>{if(o.isBone)joints++;if(!base&&o.isSkinnedMesh)base=o;});
    check(joints===213&&u.face.size===8&&u.clips.size>=21,'Hero palette changed');
    let forelocks=0,tris=0,calls=0,peak=0,samples=0,minY=Infinity,maxY=-Infinity,rawLow=Infinity;
    const meshes=[],textures=new Set();
    for(const layer of wear)layer.traverseVisible(o=>{
     if(!o.isSkinnedMesh)return;
     check(o.skeleton===base.skeleton,'Detached garment');
     check(o.material.userData.actorLighting&&u.ownedMaterials.has(o.material),'Missing actor light');
     if(o.userData.forelock){
      forelocks++;
      check(o.material.vertexColors&&o.material.userData.dye?.hue===dye(tier),'Fitted hair lost its pigment');
      check(o.skeleton.bones[o.geometry.attributes.skinIndex.getX(0)].name==='head','Fitted hair lost its binding');
     }else{
      check(o.material.map,'Missing texture');
      textures.add(o.material.map.uuid);
     }
     const g=o.geometry,a=g.attributes,n=a.position.count;
     const streams=[a.position,a.normal,a.color,a.skinIndex,a.skinWeight];
     if(!o.userData.forelock)streams.push(a.uv);
     check(streams.every(b=>b&&b.count===n&&b.array.every(Number.isFinite)),'Vertex attributes');
     check(g.index.array.every(i=>i<n)&&a.skinIndex.array.every(i=>i<joints),'Geometry index');
     for(let j=0;j<n;j++){
      const w=a.skinWeight;
      check(Math.abs(w.getX(j)+w.getY(j)+w.getZ(j)+w.getW(j)-1)<1e-5,'Non-unit skin');
     }
     tris+=count(o);calls++;meshes.push(o);
    });
    check(forelocks===Number(helmet&&typeof D3_REGALIA_FRINGE!=='undefined'),'Wrong fringe visibility');
    check(calls>0&&calls<=18&&textures.size>=3,'Unexpected textile draw groups');
    for(const weapon of ['staff','greatsword','polearm','sword','shield','bow']){
     d3SculptureEquip(root,weapon,tier);
     let total=0;u.rig.traverseVisible(o=>{if(o.isMesh)total+=count(o);});
     peak=Math.max(peak,total);
    }
    check(!combat||peak<42000,'Over combat budget '+peak);
    const point=new THREE.Vector3();
    function sample(name){
     root.updateMatrixWorld(true);base.skeleton.update();
     for(const m of meshes)for(let i=0;i<m.geometry.attributes.position.count;i+=tier===3?19:89){
      m.getVertexPosition(i,point);
      check(Number.isFinite(point.lengthSq())&&point.lengthSq()<12,'Bad drape in '+name);
      rawLow=Math.min(rawLow,point.y);
      if(catalog.train&&point.y<.052){
       const slack=.052-point.y;
       point.y=.052-.044*slack/(.044+slack);
       check(point.y>=.008,'Train penetrated the floor in '+name);
      }
      if(catalog.train)check(point.y>=.008,'Outfit penetrated floor in '+name);
      minY=Math.min(minY,point.y);maxY=Math.max(maxY,point.y);samples++;
     }
    }
    const clips=u.clips.size;
    for(const name of u.clips.keys())for(const phase of [.05,.44,.96]){
     d3SculpturePose(root,name,phase,false);sample(name);
    }
    for(const work of ['mine','forge'])for(const t of [0,.36,.62,.9]){
     const item=d3LaborPose(root,work,t);check(item.tool.visible,'Missing work tool');
     sample(work);
    }
    d3LaborDispose(root);check(u.clips.size===clips,'Temporary clip leaked');
    d3SculptureDispose(root);
    reports.push({combat,tier,helmet,tris,calls,peak,samples,rawLow,minY,maxY,clips,joints});
   }
   return reports;
  },
  fitting([kind,tier,helmet,pose,weapon,angle,near]){
   const canvas=document.createElement('canvas');
   Object.assign(canvas.style,{position:'fixed',top:'0',left:'0',width:'390px',height:'460px',pointerEvents:'none'});
   document.body.appendChild(canvas);
   const opts={gear:gear(kind,tier,helmet,weapon),t:performance.now(),base:false,presets:[],pose,angle,near};
   try{
    check(d3FittingDraw(canvas,opts)==='sculpture','Fitting room switched away from 3D');
    const q=d3Fitting,u=q.actor.userData;
    check(layers(u).length===1+Number(helmet)&&u.kit===kind+'_'+tier,'Fitting room changed class');
    check(Boolean(u.labor)===['mine','smith'].includes(pose),'Wrong workshop tool');
    const ctx=canvas.getContext('2d');
    let visible=0;
    const pix=ctx.getImageData(0,0,canvas.width,canvas.height).data;
    for(let j=3;j<pix.length;j+=4)if(pix[j]>100)visible++;
    check(visible>1500,'Fitting room surface missing');
    ctx.globalCompositeOperation='destination-over';ctx.fillStyle='#172333';ctx.fillRect(0,0,canvas.width,canvas.height);
    return {image:canvas.toDataURL('image/jpeg',.95).split(',')[1],visible,clip:u.animation};
   }finally{canvas.remove();}
  }
 };
}
// Only the art review ref needs these two hooks. Integrated game builds are
// always exercised as shipped, without touching index.html on disk.
function candidate(html,anchor,kind){
 const src=n=>fs.readFileSync(path.join(__dirname,'../src',n+'.js'),'utf8')+'\n';
 const name={magic:'mage',ranged:'ranger',melee:'knight'}[kind];
 const key={magic:'D3_MAGE_MESH',ranged:'D3_RANGER_MESH',melee:'D3_KNIGHT_MESH'}[kind];
 let include='';
 if(!html.includes('const D3_REGALIA_FRINGE='))include+=src('regalia-fringe');
 if(!html.includes('const '+key+'='))include+=src(name+'-catalog');
 if(!html.includes('function d3RegaliaFit(')){
  const fit="if(typeof d3HairFit==='function')d3HairFit(root,spec,combat);";
  const ready='a.gltf=gltf;a.state=';
  assert.equal(html.split(fit).length,2);assert.equal(html.split(ready).length,2);
  html=html.replace(fit,()=>fit+'d3RegaliaFit(root,spec,combat);')
   .replace(ready,()=>"if(key==='hero'||key==='heroCombat')await d3RegaliaPrepare(key);"+ready);
  include+=src('regalia-fit');
 }
 return html.replace(anchor,()=>include+'('+fixture.toString()+')();'+anchor);
}
(async()=>{
 const kind=process.argv[2]||'magic',weapon={magic:'staff',ranged:'bow',melee:'shield'}[kind];
 assert.ok(weapon);
 const rt=await createRuntime(),errors=[],out=path.join(rt.resultsDir,'regalia-'+kind);
 fs.mkdirSync(out,{recursive:true});
 try{
  const anchor='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const raw=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  assert.equal(raw.split(anchor).length,2);const html=candidate(raw,anchor,kind);
  console.log('Candidate HTML',Buffer.byteLength(html));
  rt.serveHTML(html);
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,reducedMotion:'reduce'});
  p.setDefaultTimeout(120000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID|Appearance preview fell/.test(m.text()))errors.push(m.text().slice(0,500));});
  await p.goto(rt.baseURL);await p.click('#introDelve');
  await p.evaluate(()=>__regalia.setup());
  const reports=await p.evaluate(k=>__regalia.audit(k),kind);
  assert.equal(reports.length,12);
  for(const combat of [true,false])for(const helmet of [true,false]){
   const tiers=reports.filter(r=>r.combat===combat&&r.helmet===helmet);
   assert.ok(tiers[0].tris<tiers[1].tris&&tiers[1].tris<tiers[2].tris);
   console.log(combat?'combat':'inspection',helmet?'headgear':'hair',tiers.map(t=>[t.peak,t.tris,t.calls,t.samples]));
  }
  fs.writeFileSync(path.join(out,'audit.json'),JSON.stringify(reports,null,2)+'\n');
  for(const [hat,equipment] of [[true,weapon],[false,'sword']]){
   const details=await p.evaluate(v=>__regalia.field(v),[kind,hat,equipment]);
   console.log(details);assert.equal(details.hero,'hero');assert.equal(details.kit,kind+'_3');
   await p.screenshot({type:'jpeg',quality:95,path:path.join(out,'battle-'+equipment+'.jpg')});
  }
  for(const [name,tier,hat,pose,tool,angle,near=false] of [
   ['apprentice',1,false,'idle',weapon,-.18],['journeyman',2,true,'walk',weapon,.3],
   ['master',3,true,'idle',weapon,.25],['uncovered',3,false,'idle','sword',-.15],
   ['portrait',3,true,'idle',weapon,.19,true],['temple',3,true,'idle',weapon,-.72,true],['back',3,false,'idle',weapon,2.83],
   ['attack',3,true,'attack',weapon,.62],['slash',3,false,'attack','sword',-.45],
   ['mine',3,true,'mine','sword',1.02],['smith',3,false,'smith','sword',.65]
  ]){
   const report=await p.evaluate(v=>__regalia.fitting(v),[kind,tier,hat,pose,tool,angle,near]);
   fs.writeFileSync(path.join(out,name+'.jpg'),Buffer.from(report.image,'base64'));
   console.log(name,report.clip,report.visible);
  }
  assert.deepEqual(errors,[]);
 }finally{
  if(errors.length)console.log(errors.slice(0,4));
  await rt.close();
 }
})().catch(error=>{console.error(error);process.exitCode=1;});
