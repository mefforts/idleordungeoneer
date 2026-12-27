// A deterministic Magma Heart cast using the production arena, HUD, terrain,
// projection and materials. Pass --all to exercise the other quality levels.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs'),{castingFixture}=require('./casting-line.cjs');
function quenchFixture(){
 let cast,ev,plate;
 function start(quality){
  data.combatView3D=true;game.themedEvents=[];
  window.__casting.pose('coolingIslands',quality);
  cast=game.boss.cast;ev=cast.themed;
  if(!ev||ev.points.length!==3)throw Error('Missing three islands');
  plate=delve3D.coolingPlate;
  return {total:ev.total,windup:cast.total,points:ev.points};
 }
 function state([age,classic=false]){
  data.combatView3D=!classic;
  ev.age=Math.max(0,age);ev.done=age>=ev.total;
  game.themedEvents=age<0?[]:[ev];
  cast.windup=Math.max(0,-age);
  game.boss.cast=age<0?cast:null;
  game.frame=age+3;delve3D.staticTag='';
  const f=themedFields(ev)[0],foot=q=>playerShapeContains(f,q);
  const calls={flames:0,ground:0,layer:0};
  const flame=paintEmberFlame,draw=ctx.drawImage,stamp=paintCoolingIslands;
  paintEmberFlame=(...args)=>{calls.flames++;return flame(...args);};
  ctx.drawImage=function(image,...args){
   if(image===coolingPlate.last?.sheet)calls.ground++;
   return draw.call(this,image,...args);
  };
  paintCoolingIslands=(...args)=>{calls.layer++;return stamp(...args);};
  try{refreshUI();render();}finally{paintEmberFlame=flame;ctx.drawImage=draw;paintCoolingIslands=stamp;}
  const mesh=delve3D.coolingPlate,sheet=mesh.material.map.image;
  const matches=p=>ev.points.indexOf(p);
  const surface=!!mesh.visible;
  if(surface&&mesh!==plate)throw Error('allocated another plate');
  const clearance=f.refuges.map(q=>{
   const rays=[];
   for(let i=0;i<16;i++){
    const at=r=>({x:q.x+r*Math.cos(i*Math.PI/8),y:q.y+r*Math.sin(i*Math.PI/8)});
    const o=at(40.01);
    if(f.refuges.some(p=>Math.hypot(o.x-p.x,o.y-p.y)<=40))continue;
    rays.push(!foot(at(39.99))&&foot(o));
   }
   return rays;
  });
  return {calls,surface,clearance,upload:mesh.material.map.version,dimensions:[sheet.width,sheet.height],
   cold:f.refuges.map(matches),ids:ev.points.map(p=>!foot(p)),keys:mesh.userData.plate.key,
   playing:game.status,quality:delve3D.gpuQuality,points:ev.points,alpha:mesh.material.opacity,
   depth:mesh.material.depthTest&&!mesh.material.depthWrite,position:mesh.position.toArray(),
   arena:ev.arena,z:DELVE_3D_Z,enabled:canvas.classList.contains('delve-3d-overlay')};
 }
 window.__quench={start,state};
}
async function run(){
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync('index.html','utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(raw.split(seam).length,2);
  rt.serveHTML(raw.replace(seam,[castingFixture,quenchFixture].map(f=>'('+f.toString()+')();').join('')+'resize();resetRun();refreshUI();intro();render();'));
  const out=path.join(rt.resultsDir,'quenching');fs.mkdirSync(out,{recursive:true});
  const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));p.on('console',m=>{if(/WebGL.*error|GL_INVALID|THREE.*error/i.test(m.text()))errors.push(m.text());});
  p.setDefaultTimeout(120000);
  await p.goto(rt.baseURL);await p.waitForSelector('#introDelve');await p.evaluate(()=>__casting.boot());
  await p.waitForFunction(()=>__casting.ready());
  const views=[[390,844,2]];
  if(process.argv.includes('--all'))views.push([320,640,0],[430,932,1]);
  for(const [width,height,tier]of views){
   await p.setViewportSize({width,height});
   const setup=await p.evaluate(t=>__quench.start(t),tier);
   let last;
   for(const [label,age,ids,classic=false]of [
    ['warning',-.84,[0]],['hot',.2,[0]],['leaving',1.349,[0]],['bridge',1.351,[0,1]],
    ['two',2.11,[1]],['handoff',3.7,[1,2]],['three',4.23,[2]],['return',5.88,[2,0]],
    ['last',6.32,[0]],['classic',1.78,[0,1],true],['resumed',1.78,[0,1]],['ended',setup.total,[]]
   ]){
    const s=await p.evaluate(opts=>__quench.state(opts),[age,classic]);
    const pathName=path.join(out,width+'-'+label+'.jpg');
    if(width===390||['warning','hot','bridge','classic'].includes(label))await p.screenshot({path:pathName,type:'jpeg',quality:95,scale:'device'});
    assert.deepEqual(errors,[]);assert.equal(s.playing,'running');assert.deepEqual(s.points,setup.points);
    assert.equal(s.surface,!classic&&!!ids.length,label+' 3D surface');
    assert.equal(s.enabled,!classic);assert.equal(s.quality,tier);
    assert.equal(s.calls.flames,0);assert.equal(s.calls.layer,ids.length?1:0);
    assert.equal(s.calls.ground,classic?1:0,label);
    if(!ids.length)continue;
    assert.deepEqual(s.cold,ids,label);
    assert.deepEqual(s.ids,setup.points.map((q,i)=>ids.includes(i)));
    assert(s.clearance.every(r=>r.length>0&&r.every(Boolean)),label+' foot boundary');
    assert(s.depth&&s.dimensions[0]*s.dimensions[1]<930000);
    if(!classic){
     assert.equal(s.keys,ids.reduce((v,i)=>v|1<<i,0));
     assert(Math.abs(s.position[0]-(s.arena.left+s.arena.right)*.5)<.001);
     assert(Math.abs(s.position[2]-(s.arena.top+s.arena.bottom)*.5*s.z)<.001);
     assert.equal(s.alpha===1,age>=0);
     if(last&&!last.classic)assert.equal(s.upload-last.upload,last.keys===s.keys?0:1,'shared plate redraw');
    }
    last={...s,classic};
   }
   console.log(width+'px tier '+tier+' checked all three islands, both handoffs, final return, fallback and release.');
  }
 }finally{await rt.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
