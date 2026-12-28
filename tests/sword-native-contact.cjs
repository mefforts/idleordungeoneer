// Native Ash Fall timing and reach tests. Exercise the actual skinned
// triangle surfaces, not target radii or a proxy collision cylinder.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
  const V=(...args)=>new THREE.Vector3(...args);
  let root,tip,bones,base,hand;
  const marker=name=>bones.get(name).getWorldPosition(V());
  const pose=(aim,moving,time)=>{
    root.userData.body.rotation.y=Math.atan2(Math.cos(aim),Math.sin(aim)*DELVE_3D_Z);
    d3SculpturePose(root,moving?'forward':'drawn weapon',time,true);
  };
  window.__cutLayer={
    async setup(){
      closeDrawer(false);hideOverlay(true);data=defaults();
      Object.assign(data,{combatView3D:true,sculptureDetail:true,weaponType:'sword',equippedArmor:'',ownedArmor:[],
        tutorialSeen:true,onboardingDone:true,masteryIntroSeen:true,skillsNudgeSeen:true});
      normalizeProgression();normalizeZone();resetRun();
      Object.assign(game,{camX:0,camY:0,scene:'combat',status:'running',manualPaused:true,menuPaused:true,
        phase:0,frame:2,attackTimer:1,enemies:[],shake:0});
      Object.assign(game.player,{vx:0,vy:0,x:0,y:30,facing:1});
      setScene('combat',false);
      // This fixture stops the ordinary frame loop. Draw after both native
      // catalogs load, independently of the title artwork's decode event.
      const loaded=await Promise.all(['heroCombat','forest'].map(d3SculptureRequest));
      if(!loaded.every(Boolean))throw Error('Native sword fixture failed to load its catalogs');
      render();
    },
    ready(){return d3SculptureReady('heroCombat')&&d3SculptureReady('forest')&&delve3D?.player?.userData.geometryTier==='combat';},
    begin(){
      root=d3SculptureHero(d3HeroSpec(data),true);
      if(!root.userData.swordWatch)d3SwordWatch(root);
      if(!root.userData.swordCut)d3SwordCut(root);
      d3SetPosition(root,game.player.x,game.player.y+13);
      d3SculptureEquip(root,'sword',1);pose(0,false,0);
      bones=new Map();root.traverse(o=>{if(o.isBone)bones.set(o.name.replace(/[^a-zA-Z0-9_]/g,''),o);});
      tip=d3ActualBladeTip(root,'sword');
      // A separate actor provides the untouched gait. The original mixer
      // may legitimately skip writes when consecutive keys are identical.
      base=d3SculptureHero(d3HeroSpec(data),true);
      if(!base.userData.swordWatch)d3SwordWatch(base);
      d3SetPosition(base,game.player.x,game.player.y+13);
      d3SculptureEquip(base,'sword',1);
      base.traverse(o=>{if(o.isBone&&o.name.replace(/[^a-zA-Z0-9_]/g,'')==='handR')hand=o;});
      return !!tip&&!!root.userData.swordCut;
    },
    measure([degree,range,moving]){
      const p=game.player,aim=degree*Math.PI/180;
      const target={angle:aim,x:p.x+Math.cos(aim)*range,y:p.y+Math.sin(aim)*range,radius:13,height:42};
      const hold=()=>bones.get('weaponR').worldToLocal(marker('middle01R'));
      let last=null,maxGap=0,ground=0,minY=1e4,maxSlip=0,grasp,center=0,plant=0,restore=0;
      const steps=[];
      for(let i=0;i<=64;i++){
        const time=.38*i/64;
        pose(aim,moving,time*.87);
        const feet=['footL','footR'].map(marker);
        const ok=d3SwordContact(root,{...target,seconds:.16625-time},p,moving);
        if(!ok&&i!==64)throw Error('No contact pose at '+i);
        const sample=d3BladeSample(root,tip,'sword',time);
        const steel=sample.point;
        if(last)maxGap=Math.max(maxGap,steel.distanceTo(last));
        last=steel;minY=Math.min(minY,steel.y);
        for(const [j,name] of ['footL','footR'].entries()){
          const shift=feet[j].distanceTo(marker(name));
          if(moving)ground=Math.max(ground,shift);
        }
        if(!moving&&i>=24&&i<=39){
          const current=['footL','footR'].map(marker);
          if(!steps.length)steps.push(...current);
          plant=Math.max(plant,...steps.map((a,j)=>a.distanceTo(current[j])));
        }
        if(i>=16&&i<=42){
          const q=hold();
          if(grasp)maxSlip=Math.max(maxSlip,q.distanceTo(grasp));
          else grasp=q;
        }
        if(i===28){
          const goal=V(target.x,target.height*.52,(target.y+.65*target.radius)*DELVE_3D_Z);
          center=new THREE.Line3(marker('weaponR'),steel).closestPointToPoint(goal,true,V()).distanceTo(goal);
          d3SwordContact(root,null,p,moving);
          base.userData.body.rotation.y=root.userData.body.rotation.y;
          d3SculpturePose(base,moving?'forward':'drawn weapon',time*.87,true);
          restore=marker('handR').distanceTo(hand.getWorldPosition(V()));
          d3SwordContact(root,{...target,seconds:0},p,moving);
        }
      }
      d3SwordContact(root,null,p,moving);
      return {degree,range,moving,maxGap,minY,ground,plant,maxSlip,center,restore};
    },
    switchPose(startWalking){
      const p=game.player;
      let previous,peak=0,kick=0;
      pose(0,startWalking,0);
      for(let i=0;i<=64;i++){
        const t=.38*i/64,walk=i<25?startWalking:!startWalking;
        d3SculptureMotion(root,walk?'forward':'drawn weapon',t,true,4+t,.12);
        d3SwordContact(root,{seconds:.16625-t,x:p.x+59,y:p.y,angle:0,radius:14,height:54},p,walk);
        const current={pelvis:marker('pelvis'),blade:d3BladeSample(root,tip,'sword',t).point};
        if(previous){
          peak=Math.max(peak,current.pelvis.distanceTo(previous.pelvis));
          kick=Math.max(kick,current.blade.distanceTo(previous.blade));
        }
        previous=current;
      }
      d3SwordContact(root,null,p,false);
      return {peak,kick};
    },
    mesh([kind,range,degree,inside,moving=false,phase]){
      const p=game.player,bearing=degree*Math.PI/180;
      // Optional probes sample the true reach boundary and a short step inside it.
      const floor=inside!==undefined;
      if(floor)range=(attackReach()+13-inside)/Math.hypot(Math.cos(bearing),MELEE_DEPTH*Math.sin(bearing));
      const e={visualType:kind,x:p.x+Math.cos(bearing)*range,y:p.y+Math.sin(bearing)*range,rad:13};
      if(floor)e.y+=actorFootOffset(p)-actorFootOffset(e);
      const angle=floor?Math.atan2(e.y-p.y,e.x-p.x):bearing;
      const creature=d3SculptureForest(e);
      game.frame=2;d3ActorPosition(creature,e,false);creature.updateMatrixWorld(true);
      const cue={seconds:0,angle,x:e.x,y:e.y,radius:e.rad,height:creature.userData.height*creature.scale.y};
      const surfaces=[];
      creature.traverseVisible(m=>{if(m.isSkinnedMesh&&m.geometry?.attributes.position)surfaces.push(m);});
      const stride=root.userData.clips.get('forward')?.getClip().duration;
      if(phase!==undefined&&!(stride>0))throw Error('Missing forward stride');
      pose(angle,moving,phase===undefined?2:phase*stride);
      const planted=moving?['footL','footR'].map(marker):null;
      d3SwordContact(root,cue,p,moving);
      const slip=planted?Math.max(planted[0].distanceTo(marker('footL')),planted[1].distanceTo(marker('footR'))):0;
      const point=d3BladeSample(root,tip,'sword',2).point;
      const origin=marker('weaponR'),axis=point.clone().sub(origin),length=axis.length();
      const probe=new THREE.Raycaster(origin,axis.normalize(),length*.12,length);
      if(floor)probe.far+=100;
      const nearest=probe.intersectObjects(surfaces,false)[0]?.distance;
      const hit=nearest<=length;
      d3SwordContact(root,null,p,moving);d3SculptureDispose(creature);
      if(floor)return {kind,degree,range,inside,moving,phase,hit,slip,short:nearest===undefined?null:nearest-length,gap:attackReach()-meleeDistance(e,p.x,p.y)};
      return !!hit;
    },
    end(){d3SculptureDispose(root);d3SculptureDispose(base);}
  };
}
(async()=>{
  const rt=await createRuntime(),errors=[];
  try{
    const src=pathName=>fs.readFileSync(path.join(__dirname,'..',pathName),'utf8');
    const html=src('index.html'),entry='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
    const modules=[['d3SwordWatch','sword-watch'],['d3SwordCut','sword-cut'],['d3SwordContact','sword-contact']]
      .map(([name,file])=>html.includes('function '+name+'(')?'':src('src/'+file+'.js')).join('\n');
    rt.serveHTML(html.replace(entry,()=>modules+'\n('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
    const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
    p.on('pageerror',e=>errors.push(e.message));
    p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
    await p.goto(rt.baseURL,{timeout:120000});
    await p.waitForSelector('#introDelve',{timeout:120000});
    await p.evaluate(()=>__cutLayer.setup());
    await p.waitForFunction(()=>__cutLayer.ready(),null,{timeout:120000});
    assert(await p.evaluate(()=>__cutLayer.begin()));
    const rows=[];
    for(const moving of [false,true])for(const range of [32,49,62,73])for(const degree of [0,45,90,270]){
      const row=await p.evaluate(a=>__cutLayer.measure(a),[degree,range,moving]);rows.push(row);
    }
    const changes=[];
    for(const start of [true,false])changes.push(await p.evaluate(q=>__cutLayer.switchPose(q),start));
    const surfaces=[];
    for(const range of [49,62,73])for(let kind=0;kind<6;kind++)for(let degree=0;degree<360;degree+=45){
      const hit=await p.evaluate(a=>__cutLayer.mesh(a),[kind,range,degree]);surfaces.push({kind,degree,range,hit});
    }
    if(process.env.MELEE_SURFACES){
      const floor=[];
      for(const moving of [false,true])for(const inside of [.25,12]){
        const probes=[];
        for(let kind=0;kind<6;kind++)for(let degree=0;degree<360;degree+=45){
          const row=await p.evaluate(a=>__cutLayer.mesh(a),[kind,null,degree,inside,moving]);
          assert(Math.abs(row.gap-inside)<1e-6);
          probes.push(row);floor.push(row);
        }
        console.log({moving,inside,intersections:probes.filter(r=>r.hit).length,total:probes.length});
      }
      fs.writeFileSync(path.join(rt.resultsDir,'native-melee-surfaces.json'),JSON.stringify(floor,null,2));
    }
    if(process.env.MELEE_GAITS){
      const samples=[];
      for(const inside of [.25,4,12]){
        for(let i=0;i<8;i++){
          const batch=await p.evaluate(([phase,inside])=>{
            const rows=[];
            for(let kind=0;kind<6;kind++)for(let degree=0;degree<360;degree+=45)
              rows.push(__cutLayer.mesh([kind,null,degree,inside,true,phase]));
            return rows;
          },[i/8,inside]);
          for(const row of batch){
            assert(Math.abs(row.gap-inside)<1e-6&&row.slip<.001);
            assert(row.short===null||Number.isFinite(row.short));
          }
          samples.push(...batch);
        }
        const rows=samples.filter(r=>r.inside===inside),misses=rows.filter(r=>!r.hit);
        console.log({inside,walkingHits:rows.length-misses.length,tests:rows.length,
          worstShortfall:Math.max(0,...misses.map(r=>r.short||0)),offAxis:misses.filter(r=>r.short===null).length,
          missesBySpecies:Array.from({length:6},(_,kind)=>misses.filter(r=>r.kind===kind).length),
          missesByGait:Array.from({length:8},(_,i)=>misses.filter(r=>r.phase===i/8).length)});
      }
      fs.writeFileSync(path.join(rt.resultsDir,'native-melee-gaits.json'),JSON.stringify(samples,null,2));
    }
    await p.evaluate(()=>__cutLayer.end());
    const counts=[49,62,73].map(x=>surfaces.filter(q=>q.range===x&&q.hit).length);
    const max=k=>Math.max(...rows.map(q=>q[k]));
    console.log({counts,changes,plant:max('plant'),ground:max('ground'),slip:max('maxSlip'),step:max('maxGap'),release:max('restore'),floor:Math.min(...rows.map(q=>q.minY))});
    fs.writeFileSync(path.join(rt.resultsDir,'native-sword-contact.json'),JSON.stringify({rows,surfaces,counts,changes},null,2));
    assert(max('ground')<.001&&max('plant')<.05&&max('maxSlip')<.0001);
    assert(max('maxGap')<28&&max('restore')<.001&&rows.every(q=>q.minY>0));
    assert(changes.every(q=>q.peak<8&&q.kick<30));
    assert(counts[0]>=44&&counts[1]>=39&&counts[2]>=26);
    assert.deepEqual(errors,[]);
  }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
