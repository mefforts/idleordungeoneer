// Enter a real fresh save through the title button. A fixed input path and
// simulation clock keep the character, camera and wave reproducible across
// the original and revised native foliage catalogs.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let s=111,step=0;
 // Hold the initial rendering tier while the software renderer captures a
 // frame. The in-game camera still responds normally to the live actors.
 d3UpdateBudget=()=>{};
 Math.random=()=>((s=(Math.imul(1664525,s)+1013904223)>>>0)/4294967296);
 function draw(){const prior=s;render();s=prior;}
 window.__fronds={
  fresh(){return data.tutorialSeen===false&&!data.onboardingDone&&!data.armor&&!data.equippedArmor&&!data.weapon;},
  open(){s=111;draw();return game.status;},
  ready(){return ['heroCombat','grove','forest','understory'].every(k=>D3_SCULPTURE_ASSETS[k].state==='ready')&&
    D3_SCULPTURE_FLOORS.groveState==='ready'&&!delve3DFailed&&!delve3D?.sculptureFailed;},
  plants(){
   const inspect=(m,tag)=>{
    let tris=0,fronds=0,curls=0;
    m.traverse(o=>{if(o.userData.fiddleheads)curls+=Number(o.userData.fiddleheads);
     if(!o.isMesh)return;const g=o.geometry,t=(g.index?.count??g.attributes.position.count)/3;
     tris+=t;if(/bracken/i.test(o.material.name))fronds+=t;
    });
    return {tag,tris,fronds,curls};
   };
   const out=[inspect(D3_SCULPTURE_ASSETS.understory.modules.get('fern_patch').object,'understory')];
   const m=D3_SCULPTURE_ASSETS.grove.modules.get('woodland_ferns').object;
   m.traverse(o=>{if(o.userData.sculpture_lod)out.push(inspect(o,o.userData.sculpture_lod));});
   return out.sort((a,b)=>a.tag.localeCompare(b.tag));
  },
  move(to){
   while(step<to&&game.status==='running'){
    // Walk a small clockwise square. Touch movement is fed to the game
    // unchanged. No camera, enemy, damage, stat or time-scale overrides.
    const [x,y]=[[1,0],[0,1],[-1,0],[0,-1]][Math.floor(step/18)%4];
    Object.assign(game.joystick,{pointer:1,x,y});
    update(.04);step++;
   }
   draw();
   const d=delve3D,hero=d.player.userData;
   d.renderer.getContext().finish();
   const live=game.enemies.filter(e=>e.hp>0),nearby=live.filter(e=>Math.hypot(e.x-game.player.x,e.y-game.player.y)<185);
   return {step,status:game.status,scene:game.scene,floor:data.floor,phase:game.phase,armor:data.armor,weapon:data.weapon,
     equipped:data.equippedArmor||'',health:Math.round(game.player.hp),xy:[game.player.x,game.player.y].map(x=>Math.round(x)),
     hero:hero.geometryTier,webgl:!d.renderer.domElement.classList.contains('hidden'),calls:d.renderer.info.render.calls,
     triangles:d.renderer.info.render.triangles,mode:delveCameraMode().name,zoom:delveCameraState.zoom,
     enemies:live.length,nearby:nearby.length,species:live.map(e=>d.actorMap.get(e)?.userData.species||'distant')};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const variant=process.env.FERN_VARIANT||'after';assert(['before','after'].includes(variant));
  const source=fs.readFileSync(process.env.FERN_HTML||path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const out=path.join(rt.resultsDir,'fern-encounters');fs.mkdirSync(out,{recursive:true});
  const width=Number(process.env.FERN_WIDTH||390),height=width===320?640:width===430?932:844;
  const p=await rt.browser.newPage({viewport:{width,height},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{
   if(m.type()==='error'&&/THREE|Shader Error|WebGLProgram|GL_INVALID/.test(m.text()))errors.push(m.text());
  });
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  assert(await p.evaluate(()=>__fronds.fresh()));await p.locator('#introDelve').tap();
  assert.equal(await p.evaluate(()=>__fronds.open()),'running');
  await p.waitForFunction(()=>__fronds.ready(),null,{timeout:120000});
  const plants=await p.evaluate(()=>__fronds.plants());console.log(plants);
  if(variant==='after'){
   const [far,near,cover]=plants;
   assert.deepEqual(plants.map(q=>q.tag),['far','near','understory']);
   assert(far.tris<=2964&&far.fronds===2238&&far.curls===3);
   assert(near.tris<=8500&&near.fronds===6412&&near.curls===3);
   assert(cover.tris<=1070&&cover.fronds===1040&&cover.curls===0);
  }
  const samples=[],film=[];
  const move=t=>p.evaluate(t=>__fronds.move(t),t);
  const snap=async file=>{
   await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
   await p.screenshot({path:file,type:'jpeg',quality:95});
  };
  for(const [label,t] of [['arrival',0],['first',24],['wave',120],['crowd',233]]){
   if(label==='crowd'&&process.env.FERN_FILM==='1'){
    const frames=path.join(out,variant+'-walk');fs.mkdirSync(frames,{recursive:true});
    // 36 actual frames, 2 ticks per sample, played at 12.5 fps.
    for(let j=0;j<36;j++){
     const state=await move(163+2*j);film.push(state);
     assert(state.webgl&&state.calls<1100);
     await snap(path.join(frames,String(j).padStart(3,'0')+'.jpg'));
    }
   }
   const q=await move(t);console.log(label,q);samples.push({label,...q});
   await snap(path.join(out,[variant,width,label].join('-')+'.jpg'));
   assert(q.webgl&&q.hero==='combat'&&q.mode==='Cinematic'&&q.calls<1100);
   assert(!q.armor&&!q.weapon&&!q.equipped&&q.scene==='combat'&&q.floor===1);
  }
  assert.deepEqual(samples[0].xy,[0,0]);assert.equal(samples[0].enemies,0);
  assert(Math.max(...samples.map(q=>q.enemies))>=5);
  assert.deepEqual(errors,[]);
  fs.writeFileSync(path.join(out,variant+'-'+width+'.json'),JSON.stringify({plants,samples,film},null,2)+'\n');
 }finally{await rt.close();}
})().catch(err=>{console.error(err);process.exit(1);});
