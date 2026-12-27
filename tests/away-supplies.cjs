/* Exercise production settlement at exact boundaries and actual Skills controls. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
const T=1800000;
function fixture(){
 window.__exp={
  state(){return {bank:data.awaySupplies,floor:data.floor,cleared:data.cleared,stock:data.biomeLoot,total:data.zoneMaterials,gold:data.gold,
   ore:data.ore,job:data.idleJobs,status:game.status,phase:game.phase,proof:game.expeditionClear,summary:offlineEarned};},
  final(floor=1,complete=true){
   data.floor=floor;resetRun();game.status='running';game.phase=4;game.requiredXp=1e8;
   nextPhase();const boss=game.boss;
   dealDamage(boss,1e8,game.player.x,game.player.y);
   if(game.transition&&complete)nextPhase();
   return this.state();
  },
  elapse(ms){sessionStorage.now=String(Date.now()+ms);},
  visibility(hidden){
   Object.defineProperty(document,'hidden',{configurable:true,value:hidden});
   document.dispatchEvent(new Event('visibilitychange'));
   window.dispatchEvent(new Event(hidden?'pagehide':'pageshow'));
  },
  away(ms){this.visibility(true);this.elapse(ms);this.visibility(false);return this.state();},
  hub(){openIdleHub();renderDisciplineDrawer()},
  stale(){return !!game.restoringSave;},
  dry(){
   resetRun();game.status='running';game.phase=5;nextPhase();return this.state();
  },
  storageFailure(ms){
   const original=Storage.prototype.setItem,seen=this;
   this.visibility(true);this.elapse(ms);
   try{Storage.prototype.setItem=function(){throw Error('storage full')};this.visibility(false);return seen.state();}
   finally{Storage.prototype.setItem=original;}
  },
  checks(){
   const t=Date.now(),d=EXPEDITION_MS,stock={0:0,1:0,2:0,3:0};
   const raw={version:1,through:t,active:true,trips:[1,6,16,36,1].map(floor=>({floor,elapsed:0}))};
   const bank=normalizeAwaySupplies(raw,36);
   const go=(b,from,to,free=true,s=stock)=>advanceAwaySupplies(b,s,free,from,to);
   const one=go(bank,t,t+d-1),two=go(one.bank,t,t+d),three=go(two.bank,t,t+d,true,two.stock);
   const back=go(two.bank,t,t-90000),catchUp=go(back.bank,t,t+d);
   const busy=go(bank,t,t+d,false),later=go(busy.bank,t,t+d+1);
   const long=go(bank,t,t+1e12),capped=go(bank,t,t+d,true,{...stock,0:1e12});
   const partial=go(normalizeAwaySupplies({...raw,trips:[{floor:1,elapsed:d-1},{floor:1,elapsed:0}]},1),t,t+2*d,true,{...stock,0:1e12-1});
   const forged=normalizeAwaySupplies({...raw,trips:[null,{floor:0},{floor:5},{floor:1.5}]},1);
   const old=normalizeAwaySupplies(null,90),wrong=normalizeAwaySupplies({...raw,through:0},90);
   return {bank,one,two,three,back,catchUp,busy,later,long,capped,partial,forged,old,wrong,
    invalid:go(bank,0,t),stopped:go({...bank,active:false},t,t+d)};
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(html.includes(seam));rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const context=await rt.browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  const p=await context.newPage();
  p.on('pageerror',e=>{console.log('Page error',e.message);errors.push(e.message)});
  await p.addInitScript(()=>{if(!sessionStorage.now)sessionStorage.now=String(Date.now());Date.now=()=>Number(sessionStorage.now);});
  const state=()=>p.evaluate(()=>__exp.state()),tap=selector=>p.tap(selector,{timeout:8000});
  const snap=async name=>{if(process.env.EXPEDITION_REVIEW)await p.screenshot({path:path.join(rt.resultsDir,'expedition-'+name+'.png')})};
  await p.goto(rt.baseURL,{timeout:120000});await tap('#introDelve');
  const c=await p.evaluate(()=>__exp.checks());
  assert.equal(c.bank.trips.length,4);assert.equal(c.one.bank.trips[0].elapsed,T-1);
  assert.deepEqual(c.two.earned,[0]);assert.equal(c.two.stock[0],1);
  for(const test of [c.three,c.back,c.catchUp,c.busy,c.later,c.invalid,c.stopped,c.capped])assert.deepEqual(test.earned,[]);
  assert.equal(c.later.bank.trips[0].elapsed,1);
  for(const test of [c.forged,c.old,c.wrong])assert.deepEqual(test.trips,[]);
  assert.equal(c.long.bank.active,false);assert.deepEqual(c.long.earned,[0,1,2,3]);assert.equal(c.long.duration,8*3600000);
  assert.equal(c.partial.stock[0],1e12);assert.equal(c.partial.bank.trips.length,1);assert.equal(c.capped.bank.trips.length,4);
  const missed=await p.evaluate(()=>__exp.final(1,false));assert.equal(missed.bank.trips.length,0);assert.equal(missed.proof,1);
  const dry=await p.evaluate(()=>__exp.dry());assert.equal(dry.bank.trips.length,0);
  const first=await p.evaluate(()=>__exp.final());
  assert.equal(first.bank.trips.length,1);assert.equal(first.bank.active,false);
  await tap('#selectIdleTask');await tap('#awayExpedition summary');await snap('start');
  await tap('#toggleExpedition');assert.equal((await state()).bank.active,true);
  await tap('#consolidatedSkills [data-idle-skill=mine]');assert.deepEqual((await state()).job,['mine']);await snap('busy');
  const busy=await p.evaluate(ms=>__exp.away(ms),T);
  assert.equal(busy.bank.trips[0].elapsed,0);assert.ok(busy.ore>first.ore);assert.equal(busy.total,first.total);
  await tap('[data-release-job]');assert.deepEqual((await state()).job,['']);
  const halfway=await p.evaluate(ms=>__exp.away(ms/2),T);
  assert.equal(halfway.bank.trips[0].elapsed,T/2);assert.equal(halfway.ore,busy.ore);await snap('half');
  await tap('#toggleExpedition');await p.evaluate(ms=>__exp.away(ms),T);
  assert.equal((await state()).bank.trips[0].elapsed,T/2);
  await tap('#toggleExpedition');
  const result=await p.evaluate(ms=>__exp.away(ms/2),T);
  assert.equal(result.total,first.total+1);assert.equal(result.stock[0],first.stock[0]+1);assert.equal(result.bank.active,false);
  for(const key of ['floor','cleared','gold'])assert.equal(result[key],busy[key]);
  const repeated=await p.evaluate(ms=>{__exp.visibility(false);return __exp.away(ms);},T);
  assert.equal(repeated.total,result.total);
  await snap('spent');
  const second=await p.evaluate(()=>__exp.final(6));assert.equal(second.bank.trips[0].floor,6);
  await p.evaluate(()=>__exp.final(1));
  await p.setViewportSize({width:320,height:568});
  await p.evaluate(()=>__exp.hub());
  if(!await p.locator('#awayExpedition').evaluate(el=>el.open))await tap('#awayExpedition summary');
  await p.selectOption('#expeditionOrder','1');assert.equal((await state()).bank.trips[0].floor,1);
  await tap('#toggleExpedition');
  await p.evaluate(ms=>__exp.away(ms/2),T);
  await p.selectOption('#expeditionOrder','1');assert.equal((await state()).bank.trips[1].elapsed,T/2);
  await tap('#consolidatedSkills [data-idle-skill=mine]');
  assert.equal((await state()).job.length,2);
  const layout=await p.locator('#awayExpedition').evaluate(el=>[el.scrollWidth-el.clientWidth,...[...el.querySelectorAll('button,select,summary')].map(x=>x.getBoundingClientRect().height)]);
  assert.ok(layout[0]<=1&&layout.slice(1).every(h=>h>=44),JSON.stringify(layout));
  await p.locator('#awayExpedition').evaluate(el=>el.scrollIntoView({block:'center'}));await p.waitForTimeout(220);await snap('small');
  const before=await state();
  await p.evaluate(ms=>{__exp.visibility(true);__exp.elapse(ms);},T);
  await p.reload({timeout:120000});
  await tap('.offline-summary summary');await snap('return');
  const reopened=await state();assert.equal(reopened.stock[1],second.stock[1]+1);
  assert.match(await p.locator('.offline-summary').innerText(),/Ember Cores · Expedition/);assert.equal(reopened.bank.active,true);
  assert.equal(reopened.ore-before.ore,376);assert.equal(reopened.bank.trips.length,1);assert.equal(reopened.bank.trips[0].elapsed,T/2);
  await p.reload({timeout:120000});assert.equal((await state()).total,reopened.total);assert.equal((await state()).ore,reopened.ore);

  // A second real tab settles the remaining half trip. The older hidden tab
  // must not overwrite or repeat that receipt when it regains visibility.
  const now=await p.evaluate(ms=>{__exp.visibility(true);__exp.elapse(ms);return Date.now()},T/2);
  const other=await context.newPage();
  other.on('pageerror',e=>errors.push(e.message));
  await other.addInitScript(at=>{Date.now=()=>at;},now);
  await other.goto(rt.baseURL,{timeout:120000});
  const claimed=await other.evaluate(()=>__exp.state());assert.equal(claimed.total,reopened.total+1);assert.equal(claimed.bank.active,false);
  await p.waitForFunction(()=>__exp.stale(),null,{timeout:5000});
  await other.close();
  await Promise.all([p.waitForNavigation({timeout:120000}),p.evaluate(()=>__exp.visibility(false))]);
  assert.equal((await state()).total,claimed.total);assert.equal((await state()).ore,claimed.ore);

  // No in-memory payout should survive a failed durable receipt.
  await tap('#introDelve');const last=await p.evaluate(()=>__exp.final(1));
  await p.evaluate(()=>__exp.hub());await tap('#awayExpedition summary');await tap('#toggleExpedition');
  const failed=await p.evaluate(ms=>__exp.storageFailure(ms),T);
  assert.equal(failed.total,last.total);assert.equal(failed.bank.active,false);assert.equal(failed.bank.trips.length,1);
  assert.deepEqual(errors,[]);
  console.log('Expeditions passed. One mining slot yields '+(busy.ore-first.ore)+' ore in 30 minutes.');
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exit(1)});
