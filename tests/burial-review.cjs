// Run the packed game in portrait and sweep both original reduced skin sets.
// Classify a leg contact by solid angle (a generalized winding number over
// the posed thigh/shin triangles), then check nearest surface distance.
// These are sampled point contacts. They do not certify intersections
// between unsampled faces or poses.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__clothScene={
 setup(){closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;game.frame=2;game.enemies=[];game.camX=game.camY=0;game.player.x=0;game.player.y=30;setScene('combat',false);render();},
 ready(){return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.player?.userData.geometryTier==='combat'&&!delve3DFailed&&!delve3D.sculptureFailed;},
 crypt(stage=2){data.floor=floorAtZone(2,sampleFloorStage(2,stage));data.cleared=data.floor-1;normalizeZone();game.enemies=[];for(let i=0;i<3;i++){const e=spawnEnemy();Object.assign(e,{biome:2,boss:false,elite:false,champion:false,bossElite:false,visualType:[1,0,3][i],rad:13,x:[-32,72,-88][i],y:[-10,-102,-138][i],hp:100,maxHp:100,cast:null,contact:0,stagger:0,wobble:i*.4});}game.player.x=16;game.player.y=64;game.player.aimTarget={x:-32,y:-10};game.player.aimAngle=2.15;game.camX=game.camY=0;render();},
 cryptReady(){return D3_SCULPTURE_ASSETS.cryptCreatures.state==='ready'&&D3_SCULPTURE_ASSETS.landmarks.state==='ready'&&D3_SCULPTURE_FLOORS.state==='ready'&&game.enemies.every(e=>delve3D?.actorMap.get(e)?.userData.sculpture==='cryptCreature')&&!delve3D?.sculptureFailed;},
 details(){let d=delve3D;return {species:game.enemies.map(e=>d.actorMap.get(e)?.userData.species),calls:d.renderer.info.render.calls,triangles:d.renderer.info.render.triangles,level:game.enemies.map(e=>d.actorMap.get(e)?.userData.lod)};},
 contact(){
  const model=d3SculptureCryptCreature({biome:2,visualType:1,boss:false,elite:false,champion:false}),u=model.userData,all={};
  const v3=(...x)=>new THREE.Vector3(...x),pp=v3(),temp=new THREE.Triangle();
  const collect=(parts)=>{let a=[];for(const q of parts)q.traverse(o=>{if(o.isSkinnedMesh&&!a.includes(o))a.push(o)});return a};
  for(const [key,parts] of [['near',u.near],['far',u.far]]){
   const list=collect(parts),ivory=list.find(o=>/ancient ivory/.test(o.material.name)),cloth=list.find(o=>/funerary woven shroud/.test(o.material.name));
   if(!ivory||!cloth)throw Error('missing original skinned parts: '+list.map(o=>o.material.name));
   const attr=(o,i,k)=>o.geometry.attributes[k].getComponent(i,0);
   const bone=(o,i)=>o.skeleton.bones[attr(o,i,'skinIndex')].name;
   const mid=[];
   for(let i=0;i<cloth.geometry.attributes.position.count;i++)if(/loincloth/.test(bone(cloth,i))&&cloth.geometry.attributes.uv.getY(i)<=.72)mid.push(i);
   const ids=ivory.geometry.index.array,faces=[];
   for(let i=0;i<ids.length;i+=3){if(!/thigh|shin/.test(bone(ivory,ids[i])))continue;faces.push([ids[i],ids[i+1],ids[i+2]])}
   if(!mid.length||!faces.length)throw Error('No posed contact samples');
   let deepest=0,hits=0,n=0,minimum=1e6;
   for(const [name,count] of [['idle',5],['travel',32],['attack',12]])for(let phase=0;phase<=count;phase++){
    d3SculpturePose(model,name,phase/count,false);model.updateMatrixWorld(true);ivory.skeleton.update();cloth.skeleton.update();
    const local=u.rig.matrixWorld.clone().invert(),home=local.clone().multiply(ivory.matrixWorld),coat=local.clone().multiply(cloth.matrixWorld);
    const pts=[];for(const triangle of faces)for(const index of triangle)pts[index]??=ivory.getVertexPosition(index,v3()).applyMatrix4(home);
    for(const i of mid){
     const p=cloth.getVertexPosition(i,v3()).applyMatrix4(coat);if(!p.toArray().every(Number.isFinite))throw Error('non-finite cloth vertex');
     n++;let best=1e6,omega=0;
     for(const ids of faces){const a=pts[ids[0]],b=pts[ids[1]],c=pts[ids[2]];
      const ax=a.x-p.x,ay=a.y-p.y,az=a.z-p.z,bx=b.x-p.x,by=b.y-p.y,bz=b.z-p.z,cx=c.x-p.x,cy=c.y-p.y,cz=c.z-p.z;
      const ra=Math.sqrt(ax*ax+ay*ay+az*az),rb=Math.sqrt(bx*bx+by*by+bz*bz),rc=Math.sqrt(cx*cx+cy*cy+cz*cz);
      const numerator=ax*(by*cz-bz*cy)+ay*(bz*cx-bx*cz)+az*(bx*cy-by*cx);
      const denominator=ra*rb*rc+ra*(bx*cx+by*cy+bz*cz)+rb*(cx*ax+cy*ay+cz*az)+rc*(ax*bx+ay*by+az*bz);
      omega+=2*Math.atan2(numerator,denominator);
      if(Math.min(ax,bx,cx)>.068||Math.max(ax,bx,cx)<-.068||Math.min(ay,by,cy)>.068||Math.max(ay,by,cy)<-.068||Math.min(az,bz,cz)>.068||Math.max(az,bz,cz)<-.068)continue;
      temp.set(a,b,c);temp.closestPointToPoint(p,pp);const d2=pp.distanceToSquared(p);if(d2<best)best=d2;}
     if(best<1e6){minimum=Math.min(minimum,Math.sqrt(best));if(Math.abs(omega)>2*Math.PI&&best>.000016){hits++;deepest=Math.max(deepest,Math.sqrt(best));}}
    }
   }
   all[key]={faces:faces.length,clothVertices:mid.length,samples:n,hits,deepest,minimum,bones:ivory.skeleton.bones.length};
  }
  d3SculptureDispose(model);
  return all;
 },
 inspect(){ensureCreatureCodexEntries();let e=CODEX_ITEMS.find(x=>{let z=d3BestiarySpec(x);return z?.catalog==='cryptCreatures'&&z.index===1});data.discovered=data.discovered||{};data.discovered[e.id]=true;showCodex(e.id);return e.name;},
 inspected(){return d3Bestiary?.actor?.userData.species},
 };
}
(async()=>{const rt=await createRuntime(),errors=[];try{
 const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace('resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);','('+fixture.toString()+')();resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);');
 rt.serveHTML(html);const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,hasTouch:true});p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(m.type()==='error'&&/THREE|GL_INVALID|Shader Error|WebGLProgram/i.test(m.text()))errors.push(m.text());});
 await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');await p.evaluate(()=>__clothScene.setup());await p.waitForFunction(()=>__clothScene.ready(),null,{timeout:120000});
 for(let stage of [2,3]){await p.evaluate(stage=>__clothScene.crypt(stage),stage);await p.waitForFunction(()=>__clothScene.cryptReady(),null,{timeout:120000});let d=await p.evaluate(()=>__clothScene.details());console.log(d);assert.equal(d.species[0],'bone_thrall');await p.screenshot({path:rt.resultsDir+'/burial-court-'+stage+'.png'});}
 const result=await p.evaluate(()=>__clothScene.contact());
 console.log('POSED MESH CONTACT',result);
 fs.writeFileSync(rt.resultsDir+'/burial-court-contacts.json',JSON.stringify(result,null,2)+'\n');
 for(const [lod,r] of Object.entries(result)){
  assert.equal(r.bones,44,lod+' should contain only the 44 named bones after orphan binding');
  assert.equal(r.samples,r.clothVertices*52);
  assert.ok(r.samples>=5000 && r.faces>=450,lod+' contact sweep lacks samples');
  assert.ok(r.hits/r.samples<.001 && r.deepest<.015,lod+' contact depth or incidence regressed');
 }
 console.log(await p.evaluate(()=>__clothScene.inspect()));await p.click('#codexInspectModel');await p.waitForFunction(()=>document.getElementById('bestiaryInspectCanvas')?.dataset.renderMode==='sculpture',null,{timeout:120000});assert.equal(await p.evaluate(()=>__clothScene.inspected()),'bone_thrall');
 await p.screenshot({path:rt.resultsDir+'/burial-court-inspection.png'});
 await p.selectOption('#bestiaryInspectPose','travel');await p.waitForTimeout(280);await p.screenshot({path:rt.resultsDir+'/burial-court-travel.png'});assert.deepEqual(errors,[]);
 }finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});