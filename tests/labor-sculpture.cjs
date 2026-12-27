// Verify both original Oathbound work poses on the shipped mobile skeleton.
const fs=require('node:fs');
const assert=require('node:assert/strict');
const path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
  let subject,scene,camera,renderer;
  const v3=(...p)=>new THREE.Vector3(...p);
  const node=(root,name)=>{
    let found;
    root.userData.rig.traverse(o=>{if(o.isBone&&o.name.replace(/[^a-zA-Z0-9_]/g,'')===name)found=o;});
    if(!found)throw Error('Unknown bone '+name);
    return found;
  };
  window.__ironVigil={
    setup(){
      closeDrawer();hideOverlay();data=defaults();data.combatView3D=true;data.sculptureDetail=true;
      data.onboardingDone=data.tutorialSeen=data.masteryIntroSeen=true;normalizeProgression();normalizeZone();
      resetRun();game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=true;
      game.frame=2;game.enemies=[];setScene('combat',false);render();
    },
    ready(){
      return D3_SCULPTURE_ASSETS.heroCombat.state==='ready'&&delve3D?.player?.userData.geometryTier==='combat';
    },
    start(){
      scene=new THREE.Scene();scene.background=new THREE.Color(0x1b2431);
      camera=new THREE.OrthographicCamera(-58,58,55,-55,.1,1000);
      camera.position.set(0,58,300);camera.lookAt(0,46,0);
      renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
      renderer.setSize(580,550);renderer.outputColorSpace=THREE.SRGBColorSpace;
      const fill=new THREE.HemisphereLight(0xffedd8,0x627997,1.3);
      const key=new THREE.DirectionalLight(0xffddbb,2.4);key.position.set(1,2,2);
      const edge=new THREE.DirectionalLight(0x98d6ff,2);edge.position.set(-1,.8,-1);
      scene.add(fill,key,edge);
      const canvas=renderer.domElement;
      Object.assign(canvas.style,{position:'fixed',zIndex:999999,left:0,top:0,width:'100vw',height:'auto'});
      document.body.appendChild(canvas);
    },
    actor(kit){
      if(subject){d3LaborDispose(subject);d3SculptureDispose(subject);scene.remove(subject);}
      subject=d3SculptureHero(d3HeroSpec({...data,equippedArmor:kit}),true);
      subject.position.x=-12;subject.rotation.y=1.18;subject.scale.setScalar(1);
      d3SculptureEquip(subject,'greatsword',1);
      scene.add(subject);subject.updateMatrixWorld(true);
      return {kit:subject.userData.kit,clips:subject.userData.clips.size};
    },
    check(kind){
      const rig=subject.userData.rig;
      const footL=node(subject,'footL'),footR=node(subject,'footR'),left=node(subject,'weaponL');
      const marks=[],feet=[];
      let grip=0,open=0,below=0,moved=0;
      for(let i=0;i<=128;i++){
        const item=d3LaborPose(subject,kind,i/128);
        scene.updateMatrixWorld(true);
        if(!item.tool.visible)throw Error('Invisible active tool');
        if(subject.userData.slots.some(x=>x.userData.asset_set==='weapons'&&x.visible))throw Error('Combat weapons were still visible');
        const point=rig.worldToLocal(item.tip.getWorldPosition(v3()));
        marks.push(point);
        if(i===0)feet.push(footL.getWorldPosition(v3()),footR.getWorldPosition(v3()));
        moved=Math.max(moved,footL.getWorldPosition(v3()).distanceTo(feet[0])/42,footR.getWorldPosition(v3()).distanceTo(feet[1])/42);
        if(kind==='mine'){
          const p=item.tool.worldToLocal(left.getWorldPosition(v3()));
          grip=Math.max(grip,Math.hypot(p.x,p.z));open=Math.max(open,p.y);
        }
        const pos=item.tool.geometry.getAttribute('position');
        const transform=rig.matrixWorld.clone().invert().multiply(item.tool.matrixWorld);
        for(let j=0;j<pos.count;j++)below=Math.min(below,v3().fromBufferAttribute(pos,j).applyMatrix4(transform).y);
      }
      return {impact:marks[80].toArray(),min:marks.findIndex(q=>q.y===Math.min(...marks.map(q=>q.y))),loop:marks[0].distanceTo(marks[128]),grip,open,moved,below};
    },
    pose(kind,t,yaw=1.18){
      subject.rotation.y=yaw;
      const item=d3LaborPose(subject,kind,t);scene.updateMatrixWorld(true);
      renderer.render(scene,camera);
      return {image:renderer.domElement.toDataURL('image/png').split(',')[1],triangles:item.tool.geometry.index.count/3,draws:item.tool.geometry.groups.length};
    },
    dispose(){
      d3LaborDispose(subject);d3LaborDispose(subject);
      const clips=subject.userData.clips.size;
      const restored=subject.userData.slots.some(x=>x.userData.asset_set==='weapons'&&x.userData.equip_slot==='greatsword'&&x.visible);
      d3SculptureDispose(subject);renderer.dispose();
      return {clips,restored};
    }
  };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
   const source=file=>fs.readFileSync(path.resolve(__dirname,'..',file),'utf8');
   const html=source('index.html');
   const injection=html.includes('function d3LaborPose(')?'':source('src/labor-catalog.js')+'\n'+source('src/labor-sculpture.js')+'\n';
   const anchor='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
   rt.serveHTML(html.replace(anchor,()=>injection+'('+fixture.toString()+')();'+anchor));
   const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,hasTouch:true});
   p.on('pageerror',e=>errors.push(e.message));
   p.on('console',m=>{if(/THREE.PropertyBinding|THREE.WebGLProgram|Shader Error|GL_INVALID/.test(m.text()))errors.push(m.text());});
   await p.goto(rt.baseURL,{timeout:120000});await p.click('#introDelve');
   await p.evaluate(()=>__ironVigil.setup());await p.waitForFunction(()=>__ironVigil.ready(),null,{timeout:120000});
   await p.evaluate(()=>__ironVigil.start());
   const report=[];
   for(const kit of ['', 'melee_3','ranged_2','magic_3']){
     const actor=await p.evaluate(q=>__ironVigil.actor(q),kit);
     assert.equal(actor.kit,kit);
     for(const kind of ['mine','forge']){
       const r=await p.evaluate(k=>__ironVigil.check(k),kind);
       console.log(kit||'base',kind,r);report.push({kit,kind,...r});
       const phases=kit?[.375,.625]:[0,.375,.5625,.625,.72];
       for(const t of phases){
         const {image,triangles,draws}=await p.evaluate(([k,t])=>__ironVigil.pose(k,t),[kind,t]);
         assert.ok(triangles<=2500&&draws<=2);
         fs.writeFileSync(path.join(rt.resultsDir,'labor-'+(kit||'base')+'-'+kind+'-'+t+'.png'),Buffer.from(image,'base64'));
       }
     }
   }
   fs.writeFileSync(path.join(rt.resultsDir,'labor-contact.json'),JSON.stringify(report,null,2));
   for(const r of report){
     const expected=r.kind==='mine'?[-.01903,.48658,.79838]:[-.12837,.79501,.74403];
     assert.equal(r.min,80);assert.ok(r.loop<.0001&&r.moved<.008&&r.below===0);
     assert.ok(Math.max(...r.impact.map((x,i)=>Math.abs(x-expected[i])))<.003,'Working edge missed the authored contact');
     if(r.kind==='mine')assert.ok(r.grip<.009&&r.open>.193);
   }
   assert.deepEqual(await p.evaluate(()=>__ironVigil.dispose()),{clips:21,restored:true});
   assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
