// Actual two-tier sword readiness, continuity, grip and workshop precedence.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
  const v=(...p)=>new THREE.Vector3(...p);
  const distance=(a,b)=>a.distanceTo(b);
  window.__swordWatch={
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
      const active=u.clips.get('drawn weapon'),watch=active.getClip(),bones=new Map();
      u.rig.traverse(o=>{if(o.isBone)bones.set(o.name.replace(/[^a-zA-Z0-9_]/g,''),o);});
      const point=(bone,p=v())=>u.rig.worldToLocal(bones.get(bone).localToWorld(p));
      const restore=()=>{hero.updateMatrixWorld(true);return point('weaponR',v(0,.958,0));};
      d3SculptureEquip(hero,'sword',1);
      let boots=0,hold=0,wrist=0,tipSpan=0,maxStep=0;
      const fingerNames=['index','middle','ring','little'].flatMap(d=>[1,2,3].map(i=>d+'0'+i+'R'));
      const marks=[];
      for(let i=0;i<=128;i++){
        d3SculpturePose(hero,'drawn weapon',i/128*watch.duration,true);
        const tip=restore();
        const planted=['footL','footR'].map(id=>point(id));
        const grip=fingerNames.map(name=>bones.get('weaponR').worldToLocal(bones.get(name).getWorldPosition(v())));
        const row={tip,planted,grip};marks.push(row);
        for(let j=0;j<2;j++)boots=Math.max(boots,distance(planted[j],marks[0].planted[j]));
        for(let j=0;j<grip.length;j++)hold=Math.max(hold,distance(grip[j],marks[0].grip[j]));
        for(const side of ['L','R']){
          const a=point('forearm'+side),b=point('hand'+side),c=point('middle01'+side);
          wrist=Math.max(wrist,b.clone().sub(a).angleTo(c.clone().sub(b))*180/Math.PI);
        }
        tipSpan=Math.max(tipSpan,...marks.map(m=>distance(tip,m.tip)));
      }
      const loop=distance(marks[0].tip,marks[128].tip);
      let last=point('handR');
      // Hold destination phase constant to isolate cross-fade continuity.
      for(let i=0;i<=24;i++){
        d3SculptureMotion(hero,'forward',.044,true,1+i/120,.16);
        hero.updateMatrixWorld(true);
        const p=point('handR');maxStep=Math.max(maxStep,distance(p,last));last=p;
      }
      const walk=u.animation;
      d3SculpturePose(hero,'crescent slash',.46,false);const strike=u.animation;
      d3SculpturePose(hero,'drawn weapon',0);
      const resumed=distance(restore(),marks[0].tip);
      const work=[];
      for(const kind of ['mine','forge']){
        const item=d3LaborPose(hero,kind,.625);
        hero.updateMatrixWorld(true);
        const p=u.rig.worldToLocal(item.tip.getWorldPosition(v())).toArray();
        if(u.action===active||d3SwordWatch(hero)||!item.tool.visible||u.slots.some(s=>s.userData.asset_set==='weapons'&&s.visible))throw Error('Combat gear competing with working pose');
        work.push({kind,p,animation:u.animation});
      }
      d3LaborDispose(hero);d3SculpturePose(hero,'drawn weapon',0);
      const afterWork=distance(restore(),marks[0].tip);
      const restored=u.action===active&&u.slots.some(s=>s.userData.asset_set==='weapons'&&s.userData.equip_slot==='longsword'&&s.visible);
      const result={kit,combat,channels:watch.tracks.length,clips:u.clips.size,loop,boots,hold,wrist,tipSpan,walk,strike,maxStep,resumed,work,afterWork,restored};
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
    rt.serveHTML(html.replace(entry,()=>labor+'\n'+watch+'\n('+fixture.toString()+')();'+entry));
    const page=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,hasTouch:true});
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
    await page.goto(rt.baseURL,{timeout:120000});await page.click('#introDelve');
    await page.evaluate(()=>__swordWatch.setup());
    await page.waitForFunction(()=>__swordWatch.ready(),null,{timeout:120000});
    for(const combat of [true,false])for(const kit of ['','melee_1','ranged_2','magic_3']){
      const r=await page.evaluate(q=>__swordWatch.check(q),[kit,combat]);
      reports.push(r);console.log(JSON.stringify(r));
      assert.equal(r.clips,21);assert.ok(r.channels>=120);
      assert.equal(r.walk,'forward');assert.equal(r.strike,'crescent slash');
      assert.ok(r.loop<.0002&&r.boots<.0005&&r.hold<.0005&&r.wrist<35);
      assert.ok(r.tipSpan>.07&&r.tipSpan<.24&&r.maxStep<.076&&r.resumed<.0005);
      assert.ok(r.restored&&r.afterWork<.0005);
      for(const {kind,p,animation} of r.work){
        assert.equal(animation,'labor '+kind);
        const expected=kind==='mine'?[-.01903,.48658,.79838]:[-.12837,.79501,.74403];
        assert.ok(Math.max(...p.map((x,i)=>Math.abs(x-expected[i])))<.003);
      }
    }
    fs.writeFileSync(path.join(rt.resultsDir,'sword-watch.json'),JSON.stringify(reports,null,2));
    assert.deepEqual(errors,[]);
  }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1);});

