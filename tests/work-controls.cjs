// Exercise the production widgets in both mirrored layouts. Verify actual
// hit targets, including when a recipe needs two ingredients.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__workControls=(key,side)=>{
  data=defaults();data.cleared=76;data.floor=77;data.combatView3D=false;
  normalizeProgression();normalizeZone();resetRun();game.status='running';game.scene=key;
  data.hudLayout.side=side;applyHudLayout();closeDrawer(false);hideOverlay(true);setScene(key,false);
  game.scene=key;game.holdSkill=null;
  data.ore=9999898;data.bars=43759;data.coal=99876;data.mithrilOre=799;
  $('toastStack').replaceChildren();refreshUI();
  const bar=$('skillActionBar'),report=[];
  const b=bar.getBoundingClientRect();
  for(const q of bar.querySelectorAll('button,.stock-output')){
   if(!q.getClientRects().length)continue;
   const {x,y,width,height}=q.getBoundingClientRect(),at=document.elementFromPoint(x+width/2,y+height/2);
   const interactive=q.tagName==='BUTTON';
   report.push({id:q.id||q.dataset.activitySource||'stock',x,y,width,height,interactive,hit:!interactive||q.disabled||at===q||q.contains(at),overflow:q.scrollWidth-q.clientWidth,inside:x>=b.left-1&&y>=b.top-1&&x+width<=b.right+1&&y+height<=b.bottom+1});
  }
  const rail=Array.from(document.querySelectorAll('.hud-actions.icon-rail button')).filter(q=>q.getClientRects().length).map(q=>{
   const {x,y,width,height}=q.getBoundingClientRect();return {x,y,width,height,id:q.id};
  });
  return {key:game.scene,report,rail};
 };
 update=()=>{};render=()=>{};
}
(async()=>{
 const rt=await createRuntime(),errors=[],bad=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL,{timeout:120000});
  await p.waitForSelector('#introDelve',{timeout:120000});let layouts=0;
  const screens=[[320,568],[360,740],[390,844],[430,932],[480,320],[568,320],[844,390],[768,1024],[1280,800]];
  // A wider fallback can push the word "materials" outside the work button.
  for(const [w,h,wide] of [...screens,[480,320,true],[568,320,true],[844,390,true]]){
   if(wide&&w===480)await p.addStyleTag({content:'#skillActionBar #skillHoldText{font-family:"DejaVu Sans",sans-serif!important}'});
   await p.setViewportSize({width:w,height:h});await p.waitForTimeout(90);
   for(const side of ['left','right'])for(const key of ['mine','forge','mithrilSmelt','fletch','greaterRune','ancientScavenge']){
    const q=await p.evaluate(args=>__workControls(...args),[key,side]);assert.equal(q.key,key);layouts++;
    if(process.env.WORK_REVIEW&&side==='left'&&['mine','forge','mithrilSmelt','fletch'].includes(key))await p.screenshot({path:path.join(rt.resultsDir,'controls-'+key+'-'+w+'.jpg'),type:'jpeg',quality:94});
    const found=q.report.filter(r=>r.interactive);assert.ok(found.length>=4);
    for(const r of q.report){
     if(!r.hit||!r.inside||r.overflow>1||r.x<0||r.x+r.width>w+1||r.y<0||r.y+r.height>h+1||r.interactive&&(r.width<43.9||r.height<43.9))bad.push({w,h,side,key,r});
     for(const b of [...found,...q.rail])if(b!==r&&Math.min(r.x+r.width,b.x+b.width)>Math.max(r.x,b.x)+1&&Math.min(r.y+r.height,b.y+b.height)>Math.max(r.y,b.y)+1)bad.push({w,h,side,key,overlap:[r.id,b.id]});
    }
   }
  }
  console.log(layouts,'layouts',bad.length,'problems',errors);
  fs.writeFileSync(path.join(rt.resultsDir,'work-hitboxes.json'),JSON.stringify(bad,null,1));
  assert.deepEqual(bad.slice(0,3),[]);assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
