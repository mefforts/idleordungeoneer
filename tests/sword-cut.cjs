// Actual two-tier sword strike registration, grounded step and workshop precedence.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
  const v=(...p)=>new THREE.Vector3(...p);
  const distance=(a,b)=>a.distanceTo(b);
  window.__swordCut={
    setup(){
      closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;
      data.ownedArmor=[];data.equippedArmor='';data.weaponType='sword';
      data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;
      normalizeProgression();normalizeZone();resetRun();game.scene='combat';game.status='running';
      game.menuPaused=game.manualPaused=true;game.frame=2;game.enemies=[];
      game.camX=game.camY=0;game.player.x=0;game.player.y=30;
      setScene('combat',false);render();d3SculptureRequest('hero');
    },
    ready(){
      return d3SculptureReady('hero')&&d3SculptureReady('heroCombat')&&delve3D?.player?.userData.geometryTier==='combat';
    },
    check([kit,combat]){
      const hero=d3SculptureHero(d3HeroSpec({...data,equippedArmor:kit}),combat),u=hero.userData;
      if(!u.swordWatch)d3SwordWatch(hero);
      if(!u.swordWatch||d3SwordWatch(hero))throw Error('Sword guard must install exactly once');
      if(!u.swordCut)d3SwordCut(hero);
      if(!u.swordCut||d3SwordCut(hero))throw Error('Sword cut must install exactly once');
      const active=u.clips.get('crescent slash'),cut=active.getClip(),bones=new Map();
      u.rig.traverse(o=>{if(o.isBone)bones.set(o.name.replace(/[^a-zA-Z0-9_]/g,''),o);});
      const point=(bone,p=v())=>u.rig.worldToLocal(bones.get(bone).localToWorld(p));
      const restore=()=>{hero.updateMatrixWorld(true);return point('weaponR',v(0,.958,0));};
      d3SculptureEquip(hero,'sword',1);
      let boots=0,plant=0,hold=0,wrist=0,tipSpan=0,maxStep=0;
      const fingerNames=['index','middle','ring','little'].flatMap(d=>[1,2,3].map(i=>d+'0'+i+'R'));
      d3SculpturePose(hero,'drawn weapon',0);const origin=restore(),marks=[];
      for(let i=0;i<=128;i++){
        d3SculpturePose(hero,'crescent slash',i/128,false);
        const tip=restore();
        const planted=['footL','footR'].map(id=>point(id));
        const grip=fingerNames.map(name=>bones.get('weaponR').worldToLocal(bones.get(name).getWorldPosition(v())));
        const row={tip,planted,grip};marks.push(row);
        boots=Math.max(boots,distance(planted[1],marks[0].planted[1]));
        if(i>=46&&i<=80)plant=Math.max(plant,distance(planted[0],marks[46].planted[0]));
        if(i)maxStep=Math.max(maxStep,distance(tip,marks[i-1].tip));
        for(let j=0;j<grip.length;j++)hold=Math.max(hold,distance(grip[j],marks[0].grip[j]));
        for(const side of ['L','R']){
          const a=point('forearm'+side),b=point('hand'+side),c=point('middle01'+side);
          wrist=Math.max(wrist,b.clone().sub(a).angleTo(c.clone().sub(b))*180/Math.PI);
        }
        tipSpan=Math.max(tipSpan,...marks.map(m=>distance(tip,m.tip)));
      }
      const loop=distance(marks[0].tip,marks[128].tip);
      const guardOffset=distance(origin,marks[0].tip);
      const contacts=[];
      if(combat){
        const p=game.player;
        const saved={...p},t=game.frame;
        game.manualPaused=game.menuPaused=false;
        for(let j=0;j<8;j++){
          const aim=j*Math.PI/4,ca=Math.cos(aim),sa=Math.sin(aim);
          Object.assign(p,{facing:ca<0?-1:1,aimAngle:aim,attackAimAngle:aim,aimTarget:null,attackPose:0,vx:0,vy:0});
          game.frame+=1;d3ActorPosition(hero,p,true);game.frame+=.3;d3ActorPosition(hero,p,true);
          const native=d3ActualBladeTip(hero,'sword');
          if(!native)throw Error('Missing long sword mesh tip');
          // Pass through the actual crossfade and sample the phase shared by impacts.
          const start=game.frame+1/60;let prev=null,gap=0,sample;
          for(let q=0;q<=28;q++){
            game.frame=start+.38*q/64;p.attackPose=.38*(1-q/64);
            d3ActorPosition(hero,p,true);
            sample=d3BladeSample(hero,native,'sword',game.frame);
            if(prev)gap=Math.max(gap,distance(prev,sample.point));
            prev=sample.point;
          }
          const P=sample.point,X=P.x-hero.position.x,Z=(P.z-hero.position.z)/DELVE_3D_Z;
          const reach=X*ca+Z*sa,error=Z*ca-X*sa;
          const grip=native.bone.getWorldPosition(v()),x=grip.x-hero.position.x,z=(grip.z-hero.position.z)/DELVE_3D_Z;
          const u=(62-(x*ca+z*sa))/Math.max(.1,reach-(x*ca+z*sa));
          const rate=[];
          for(const fps of [30,60]){
            let far=0,prior=null;
            for(let frame=0;frame<.38*fps;frame++){
              d3SculpturePose(hero,'crescent slash',frame/(.38*fps),false);
              const tip=d3BladeSample(hero,native,'sword',frame/fps).point;
              if(prior)far=Math.max(far,distance(prior,tip));
              prior=tip;
            }
            rate.push(far);
          }
          contacts.push({j,gap,error,reach,height:P.y,body:u<=1?grip.y+(P.y-grip.y)*u:null,rate});
        }
        Object.assign(p,saved);game.frame=t;game.manualPaused=game.menuPaused=true;
      }
      d3SculpturePose(hero,'crescent slash',0,false);
      const work=[];
      for(const kind of ['mine','forge']){
        const item=d3LaborPose(hero,kind,.625);
        hero.updateMatrixWorld(true);
        const p=u.rig.worldToLocal(item.tip.getWorldPosition(v())).toArray();
        if(u.action===active||d3SwordCut(hero)||!item.tool.visible||u.slots.some(s=>s.userData.asset_set==='weapons'&&s.visible))throw Error('Combat gear competing with working pose');
        work.push({kind,p,animation:u.animation});
      }
      d3LaborDispose(hero);d3SculpturePose(hero,'crescent slash',0,false);
      const afterWork=distance(restore(),marks[0].tip);
      const restored=u.action===active&&u.slots.some(s=>s.userData.asset_set==='weapons'&&s.userData.equip_slot==='longsword'&&s.visible);
      const result={kit,combat,channels:cut.tracks.length,clips:u.clips.size,duration:cut.duration,loop,guardOffset,boots,plant,hold,wrist,tipSpan,maxStep,contacts,work,afterWork,restored};
      d3SculptureDispose(hero);
      return result;
    }
  };
}
(async()=>{
  const rt=await createRuntime(),errors=[],reports=[];
  try{
    const src=s=>fs.readFileSync(path.resolve(__dirname,'..',s),'utf8');
    const html=src('index.html'),entry='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
    const labor=html.includes('function d3LaborPose(')?'':src('src/labor-catalog.js')+'\n'+src('src/labor-sculpture.js');
    const watch=html.includes('function d3SwordWatch(')?'':src('src/sword-watch.js');
    const strike=html.includes('function d3SwordCut(')?'':src('src/sword-cut.js');
    rt.serveHTML(html.replace(entry,()=>labor+'\n'+watch+'\n'+strike+'\n('+fixture.toString()+')();'+entry));
    const page=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,hasTouch:true});
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
    await page.goto(rt.baseURL,{timeout:120000});await page.click('#introDelve');
    await page.evaluate(()=>__swordCut.setup());
    await page.waitForFunction(()=>__swordCut.ready(),null,{timeout:120000});
    for(const combat of [true,false])for(const kit of ['','melee_1','ranged_2','magic_3']){
      const r=await page.evaluate(q=>__swordCut.check(q),[kit,combat]);
      reports.push(r);console.log(JSON.stringify(r));
      assert.equal(r.clips,21);assert.ok(r.channels>=120);
      assert.ok(r.duration===.38&&r.guardOffset<.0005&&r.loop<.003);
      assert.ok(r.boots<.006&&r.plant<.006&&r.hold<.0005&&r.wrist<32);
      assert.ok(r.tipSpan>2.4&&r.tipSpan<3.4&&r.maxStep<.17);
      assert.equal(r.contacts.length,combat?8:0);
      for(const {j,gap,error,reach,height,body,rate} of r.contacts){
        assert.ok(rate[0]<105&&rate[1]<62);
        assert.ok(gap<22&&Math.abs(error)<.10&&height>7&&height<17);
        if(j%4===0)assert.ok(reach>80&&reach<95&&body>=18&&body<34);
        else if(j%2===0)assert.ok(reach>43&&reach<53);
        else assert.ok(reach>53&&reach<66);
      }
      assert.ok(r.restored&&r.afterWork<.0005);
      for(const {kind,p,animation} of r.work){
        assert.equal(animation,'labor '+kind);
        const expected=kind==='mine'?[-.01903,.48658,.79838]:[-.12837,.79501,.74403];
        assert.ok(Math.max(...p.map((x,i)=>Math.abs(x-expected[i])))<.003);
      }
    }
    fs.writeFileSync(path.join(rt.resultsDir,'sword-cut.json'),JSON.stringify(reports,null,2));
    assert.deepEqual(errors,[]);
  }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1);});
