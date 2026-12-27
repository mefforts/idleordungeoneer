const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const seed=()=>{
  data=defaults();data.combatView3D=false;data.onboardingDone=data.tutorialSeen=data.firstWeaponCrafted=true;
  game.scene='combat';game.status='running';hideOverlay(true);resetRun();
  game.scene='combat';game.status='running';game.menuPaused=game.manualPaused=false;setScene('combat',false);
  update=()=>{};render=()=>{};refreshUI();$('toastStack').replaceChildren();
  return $('idleWarning').textContent;
 };
 const layout=(side,floor,mode)=>{
  data.cleared=floor;data.hudLayout.side=side;applyHudLayout();
  data.combatView3D=mode!=='2D';data.sculptureDetail=mode==='HD';
  data.autoBattle=true;game.autoDecision=null;game.manualPaused=false;
  game.autoInterlude=floor===5?{kind:'retry',phase:4,left:4,lesson:{count:3,label:'Evade sooner'}}:null;
  refreshAutoBattleUI();
  $('bossHud').classList.remove('hidden');
  $('bossName').textContent='The Elder Grove';
  $('bossMechanicHint').textContent='Three rings · gaps rotate · purple shots rebound';
  $('bossMechanicHint').style.opacity='1';
  const ids=['bossHud','bossMechanicHint','autoBattleControls','autoBattleToggle','autoBattleRate','autoBattleStatus','autoBattleNext','parryButton','dashButton'];
  const boxes={};
  for(const id of ids){
   const el=$(id);if(!el.getClientRects().length)continue;
   const {left,right,top,bottom,width,height}=el.getBoundingClientRect();
   const hit=document.elementFromPoint(left+width/2,top+height/2);
   boxes[id]={left,right,top,bottom,width,height,clipped:el.scrollWidth>el.clientWidth+1,reachable:el===hit||el.contains(hit),text:el.innerText};
  }
  return boxes;
 };
 const menu=mode=>{
  data.combatView3D=mode!=='2D'; data.sculptureDetail=mode==='HD';
  openDrawer('settings');const buttons={};
  for(const id of ['combatViewToggle','sculptureViewToggle']){
   const el=$(id);if(!el.getClientRects().length)continue;
   el.scrollIntoView({block:'center'});const {width,height,left,top}=el.getBoundingClientRect();
   const fit=el.scrollWidth<=el.clientWidth+1;
   buttons[id]={width,height,left,top,fit,hit:el.contains(document.elementFromPoint(left+width/2,top+height/2))};
  }
  closeDrawer(false);return buttons;
 };
 window.__belt={seed,layout,menu};
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();'+seam));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',err=>errors.push(err.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForFunction(()=>window.__belt&&!document.documentElement.classList.contains('game-loading'),null,{timeout:120000});
  const call=(key,...args)=>p.evaluate(({key,args})=>__belt[key](...args),{key,args});
  assert.match(await call('seed'),/idle jobs.*Zone 1.*Floor 2/i);
  const apart=(x,y)=>x.right<=y.left||x.left>=y.right||x.bottom<=y.top||x.top>=y.bottom;
  let count=0;
  for(const [width,height] of [[320,568],[360,740],[375,812],[390,844],[430,932],[568,320],[600,360],[680,700],[681,740],[844,390],[1366,768]]){
   await p.setViewportSize({width,height});await p.waitForTimeout(80);
   for(const mode of ['HD','Lite','2D']){
    const b=await call('menu',mode);
    assert.ok(b.combatViewToggle);assert.equal(!!b.sculptureViewToggle,mode!=='2D');
    for(const [id,q]of Object.entries(b))assert.ok(q.width>=44&&q.height>=44&&q.fit&&q.hit,JSON.stringify({width,height,mode,id,q}));
   }
   for(const side of ['left','right'])for(const [floor,mode] of [[0,'HD'],[5,'Lite'],[75,'2D'],[750,'HD']]){
    const b=await call('layout',side,floor,mode),label=[width,height,side,floor,mode].join('/');
    const valid=(q,msg)=>assert.ok(q,label+' '+msg+' '+JSON.stringify(b));
    valid(!!b.parryButton===(floor!==5),'parry visibility');
    if(b.parryButton)valid(apart(b.autoBattleControls,b.parryButton),'parry collision');
    valid(apart(b.autoBattleControls,b.dashButton),'dash collision');
    valid(b.bossHud&&b.bossMechanicHint,'boss hint missing');
    for(const id of ['bossHud','bossMechanicHint'])for(const key of ['autoBattleControls','autoBattleStatus','autoBattleNext']){
     if(b[key])valid(apart(b[id],b[key]),id+' covered by '+key);
    }
    const targets=['autoBattleToggle','parryButton','dashButton'].filter(id=>b[id]);
    for(const [id,q] of Object.entries(b)){
     valid(q.left>=0&&q.top>=0&&q.right<=width+1&&q.bottom<=height+1&&!q.clipped,id+' clipped');
     if(targets.includes(id))valid(q.width>=44&&q.height>=44&&q.reachable,id+' unreachable');
     for(const other of targets)if(other!==id&&id!=='autoBattleControls'&&id!=='autoBattleRate')valid(apart(q,b[other]),id+' overlaps '+other);
    }
    if(process.env.BELT_REVIEW&&side==='right'&&floor===0)
     await p.screenshot({path:path.join(rt.resultsDir,'controls-'+width+'.png'),clip:{x:0,y:height-175,width,height:175}});
    count++;
   }
  }
  assert.deepEqual(errors,[]);console.log('Reachable, untruncated controls across',count,'phone, landscape and desktop combinations');
 }finally{await rt.close();}
})().catch(error=>{console.error(error);process.exit(1);});
