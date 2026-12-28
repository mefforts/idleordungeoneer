// Use the normal combat renderer, the same wave and a stationary simulation.
// node tests/rowan-way.cjs [earlier-standalone.html]
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
const kit=fs.readFileSync(path.join(__dirname,'scene-direction.cjs'),'utf8');
const a=kit.indexOf('function fixture()'),b=kit.indexOf('(async()=>',a);
assert(a>0&&b>a);
function add(){
 window.shiftReview=(x,y)=>{
  for(const e of game.enemies){e.x+=x;e.y+=y;}
  game.camX=x;game.camY=y;game.player.x+=x;game.player.y+=y;
  delveCameraState=null;delve3D.staticTag='';render();
 };
}
const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
async function test(rt,file,label,failures){
 const html=fs.readFileSync(file,'utf8');
 assert.equal(html.split(seam).length,2);
 rt.serveHTML(html.replace(seam,()=>'('+kit.slice(a,b)+')();('+add.toString()+')();'+seam));
 const dir=path.join(rt.resultsDir,'rowan');fs.mkdirSync(dir,{recursive:true});
 const p=await rt.browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1.5,hasTouch:true,isMobile:true});
 p.setDefaultTimeout(120000);
 p.on('pageerror',e=>failures.push(e.message));
 p.on('console',m=>{if(/THREE.WebGLProgram|GL_INVALID|Shader Error/.test(m.text()))failures.push(m.text().slice(0,130))});
 await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>!document.documentElement.classList.contains('game-loading'));
 await p.click('#introDelve');
 const shoot=id=>p.screenshot({path:path.join(dir,label+'-'+id+'.jpg'),type:'jpeg',quality:94,animations:'disabled'});
 for(const [id,w,h,stage,x,y,quality] of [
  ['gate',390,844,1,0,0,2],['court',390,844,2,0,0,2],['ruins',390,844,3,0,0,2],
  ['edge',390,844,1,184,-186,2],['wide',844,390,1,0,0,2],['small',320,568,1,0,0,0]
 ]){
  await p.setViewportSize({width:w,height:h});
  await p.evaluate(stage=>__stageReview.set(0,'','sword',stage),stage);
  // Short screens legitimately cull the furthest enemies.
  // Only the camera size changes between the wide and small shots.
  if(id!=='small')await p.waitForFunction(()=>!!__stageReview.ready());
  if(x||y)await p.evaluate(([x,y])=>shiftReview(x,y),[x,y]);
  await p.evaluate(q=>__stageReview.stats(q),quality);
  await p.waitForTimeout(240);
  const row=await p.evaluate(q=>__stageReview.stats(q),quality);
  assert(row.mode==='combat'&&row.calls<1100&&row.actors.length>=(id==='small'?2:5)&&!row.inkFailed);
  await shoot(id);
  if(id==='gate'){await p.evaluate(()=>__stageReview.quiet());await shoot('clearing');}
  console.log(label,id,row.calls,row.triangles,row.ink);
  assert.deepEqual(failures,[]);
 }
 assert(await p.evaluate(()=>__stageReview.lite()));await shoot('lite');
 assert(await p.evaluate(()=>__stageReview.flat()));
 await p.close();assert.deepEqual(failures,[]);
}
(async()=>{const rt=await createRuntime();
 try{
  if(process.argv[2])await test(rt,process.argv[2],'before',[]);
  await test(rt,path.join(__dirname,'../index.html'),'after',[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
