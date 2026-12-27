const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__lanternEntry=(away=false)=>{
  offlineEarned=away?{resources:[{name:'Iron ore',quantity:750},{name:'Oak logs',quantity:360},{name:'Copper',quantity:1480}]}:null;
  intro();
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  const src=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  assert.equal(src.split(seam).length,2);rt.serveHTML(src.replace(seam,'('+fixture.toString()+')();'+seam));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForFunction(()=>window.__lanternEntry&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  const check=async(width,height,variant)=>{
   await p.setViewportSize({width,height});await p.waitForTimeout(160);
   const report=await p.evaluate(()=>{
    const card=document.getElementById('overlayCard'),title=card.querySelector('h2');
    const rect=q=>{const {x,y,width,height}=q.getBoundingClientRect();return [x,y,width,height,q.scrollWidth-q.clientWidth]};
    const buttons=Array.from(card.querySelectorAll('button,summary')).map(rect);
    return {title:title.textContent,brand:rect(title),buttons,overflow:card.scrollWidth-card.clientWidth,art:getComputedStyle(card,'::before').backgroundImage.includes('url('),mark:getComputedStyle(title).backgroundImage.includes('url(')};
   });
   console.log(width,height,variant,JSON.stringify(report));
   if(process.env.ENTRY_REVIEW)await p.screenshot({path:path.join(rt.resultsDir,'entry-'+width+'-'+variant+'.jpg'),type:'jpeg',quality:94});
   assert.ok(report.art&&report.mark);assert.equal(report.title,'Idle or Dungeoneer');assert.ok(report.overflow<=1);
   for(const [x,y,w,h,overflow] of report.buttons){
    assert.ok(x>=0&&y>=-1&&x+w<=width+1&&y+h<=height+1&&w>=44&&h>=44&&overflow<=1,JSON.stringify(report));
   }
  };
  for(const [w,h] of [[390,844],[1366,768],[320,568],[430,932],[844,390],[768,1024],[1024,768],[568,320]])await check(w,h,'fresh');
  await p.evaluate(()=>{document.querySelector('#introDelve small').textContent='Zone 104 · Floor 100/100';});
  for(const [w,h] of [[320,568],[390,844],[568,320]])await check(w,h,'deep');
  await p.setViewportSize({width:390,height:844});await p.evaluate(()=>__lanternEntry(true));await p.tap('.offline-summary summary');
  await check(390,844,'earned');assert.match(await p.locator('.intro-yields').innerText(),/Iron ore/);
  await p.tap('#introCodex');await p.waitForSelector('#codexEntries');await p.tap('#codexClose');await p.waitForSelector('#introDelve');
  await p.tap('#introDelve');assert.equal(await p.evaluate(()=>__deepwell.getState().status),'running');
  assert.deepEqual(errors,[]);console.log('Responsive title, collection and Codex round trip passed');
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exit(1)});
