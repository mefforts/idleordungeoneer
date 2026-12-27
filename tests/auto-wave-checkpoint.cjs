/* Fixed combat frames, real saved pages, browser events, buttons and tabs. */
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 let seed=42;Math.random=()=>{seed=seed*16807%2147483647;return seed/2147483647;};
 const state=()=>({phase:game.phase,scene:game.scene,status:game.status,floor:data.floor,cleared:data.cleared,auto:data.autoBattle,
  running:autoBattleEngaged(),paused:game.manualPaused,hp:game.player.hp,boss:game.boss&&[game.boss.hp,game.boss.maxHp],rare:game.rareEliteCount,
  marker:data.autoWave||null,conflict:!!game.restoringSave,money:data.gold,ore:data.ore,bars:data.bars,materials:data.zoneMaterials,sigils:dungeonShopFor().currency,
  essence:data.essence,rank:data.styles.melee.weapon,ground:game.groundLoot?.length||0,style:data.styles.melee.xp,xp:data.dungeoneeringXp,
  blessings:data.eliteBoons.map(b=>b.uid),spoils:data.eliteSpoils.map(b=>b.id),supply:data.awaySupplies?.trips?.length});
 function earnWave(){
  if(game.phase!==0)throw Error('Expected first pack');
  while(game.phaseKills<game.phaseTarget){
   const e=spawnEnemy();game.phaseSpawned++;e.hp=0;onKill(e);
  }
  if(!(game.transition>0))throw Error('Unfinished pack');
  save();if(data.autoWave?.index!==1||data.autoWave.rare!==0)throw Error('Transition lost or carried the previous quota');
  nextPhase();collectAllGroundLoot();save();refreshUI();return state();
 }
 function killSpecial(type){
  const enemy=game.enemies.find(e=>type==='boss'?e.boss:e.interludeEscort);
  if(!enemy)throw Error('No '+type);
  const original=dropEliteSpoils;
  dropEliteSpoils=e=>{
   const ordinary=Math.random;let first=true;
   Math.random=()=>{if(first){first=false;return 0;}return ordinary()};
   try{return original(e)}finally{Math.random=ordinary}
  };
  try{enemy.hp=0;onKill(enemy);}finally{dropEliteSpoils=original;}
  collectAllGroundLoot();save();return state();
 }
 window.__wave={
  state,earnWave,killSpecial,
  injure(){dealDamage(game.boss,14,game.player.x,game.player.y);save();return state();},
  openReward(){return openEliteReward(data.eliteSpoils.at(-1)?.id);},
  age(){for(let i=0;i<125;i++)update(.04);refreshUI();return state();},
  manual(){game.autoBattleDriving=autoBattleEngaged();game.player.hp=0;die();return state();},
  craft(){for(let i=0;i<8;i++){produce('mine',true);produce('forge',true);}
   if(!craftStyleUpgrade('melee','weapon'))throw Error('No first refinement');return state();},
  replay(){startDelveFloor(data.floor);return state();},
  quit(){window.dispatchEvent(new Event('pagehide'));return state();},
  badSave(legacy){
   const raw=JSON.parse(localStorage.getItem(KEY));
   if(legacy){delete raw.autoWave;delete raw.autoWaveRevision;}else raw.autoWave={...raw.autoWave,index:12};
   game.restoringSave=true;localStorage.setItem(KEY,JSON.stringify(raw));
  },
  quota(){
   game.rareEliteCount=1;game.rareEliteSpawned=true;game.autoBattleDriving=true;die();
   updateAutoBattleInterlude(4.1);return state();
  }
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const raw=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8'),seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.ok(raw.includes(seam));rt.serveHTML(raw.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const context=await rt.browser.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true});
  const page=async()=>{const p=await context.newPage();p.on('pageerror',e=>{errors.push(e.message);console.log('pageerror',e.message)});p.setDefaultTimeout(7500);
   await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});return p;};
  const p=await page(),call=(key,...args)=>p.evaluate(([key,...args])=>__wave[key](...args),[key,...args]);
  const read=()=>call('state'),reload=async()=>{await p.reload({timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});};
  const snap=async name=>{if(process.env.RESUME_REVIEW)await p.screenshot({path:path.join(rt.resultsDir,'resume-'+name+'.png')});};
  const conserved=(a,b)=>{for(const key of ['money','ore','bars','materials','sigils','essence','rank','style','xp','blessings','spoils','supply'])assert.deepEqual(a[key],b[key],key);};
  const label=()=>p.locator('#introDelve small').innerText();
  await p.tap('#introDelve');await p.tap('#autoBattleToggle');assert.equal((await read()).auto,true);
  const start=await call('earnWave');assert.equal(start.marker.index,1);
  const hurt=await call('injure');assert.ok(hurt.boss[0]<hurt.boss[1]);
  await reload();const intro=await call('age');assert.equal(intro.phase,-1);assert.equal(intro.running,false);assert.equal(intro.status,'ready');
  assert.match(await label(),/Resume wave 2/i);conserved(hurt,intro);
  for(const [width,height] of [[320,568],[375,667],[390,844],[844,390],[1280,720]]){
   await p.setViewportSize({width,height});await p.waitForTimeout(160);
   const rect=await p.locator('#introDelve').evaluate(el=>{
    const b=el.getBoundingClientRect(),l=el.querySelector('small').getBoundingClientRect();
    return {x:b.x,y:b.y,w:b.width,h:b.height,caption:l.height,inside:l.bottom<=b.bottom+1,overflow:el.scrollWidth-el.clientWidth};
   });
   assert.ok(rect.caption<=19&&rect.inside&&rect.overflow<=1&&rect.x>=0&&rect.y>=0&&rect.x+rect.w<=width+1,JSON.stringify(rect));await snap(width);
  }
  await p.setViewportSize({width:390,height:844});await p.tap('#introCodex');await p.tap('#codexClose');assert.match(await label(),/Resume wave 2/i);
  await p.tap('#introCustomize');await p.keyboard.press('Escape');await p.waitForSelector('#introDelve');
  await p.tap('#introSkills');const skilled=await call('age');assert.equal(skilled.phase,1);assert.ok(skilled.paused&&!skilled.running&&skilled.scene!=='combat');
  await reload();await p.tap('#introDelve');const back=await read();conserved(hurt,back);
  assert.equal(back.phase,1);assert.equal(back.boss[0],back.boss[1]);assert.ok(back.running);
  await call('killSpecial','elite');assert.equal(await call('openReward'),true);await p.locator('[data-elite-choice]').first().tap();
  const credited=await call('killSpecial','boss');assert.equal(credited.blessings.length,1);assert.equal(credited.marker.paid.elite,1);assert.equal(credited.marker.paid.boss,1);
  await reload();await p.tap('#introDelve');conserved(credited,await read());
  await call('killSpecial','elite');conserved(credited,await call('killSpecial','boss'));

  await p.keyboard.down('d');await call('manual');await p.keyboard.up('d');await p.waitForSelector('#resumeDefeat');await snap('defeat');
  await p.tap('#resumeDefeat');assert.equal((await read()).phase,1);
  const other=await page();await other.evaluate(()=>__wave.age());
  assert.equal((await read()).conflict,false,'A passive title is not a new active session');
  await other.tap('#introDelve');
  const newer=await other.evaluate(()=>__wave.craft());assert.equal(newer.rank,1);
  await p.waitForSelector('#newerDelveSave');const stale=await call('quit');assert.ok(stale.conflict);await snap('newer');
  await other.close();
  await Promise.all([p.waitForNavigation({timeout:120000}),p.tap('#newerDelveSave button')]);
  conserved(newer,await read());await p.tap('#introDelve');assert.equal((await read()).phase,1);
  // This tab sleeps through storage events. Its ordinary pagehide save must
  // still compare the durable revision before replacing the newer record.
  const asleep=await page();
  await asleep.evaluate(()=>window.addEventListener('storage',e=>e.stopImmediatePropagation(),true));
  assert.equal((await call('replay')).phase,0);
  assert.ok((await asleep.evaluate(()=>__wave.quit())).conflict);
  await asleep.close();
  await reload();assert.doesNotMatch(await label(),/Resume/i);await p.tap('#introDelve');
  assert.equal((await read()).marker,null);
  assert.equal((await call('quota')).rare,1);
  await call('earnWave');await p.tap('#autoBattleToggle');assert.equal((await read()).marker,null);
  await p.tap('#autoBattleToggle');await call('badSave',false);await reload();assert.doesNotMatch(await label(),/Resume/i);
  await p.tap('#introDelve');assert.equal((await read()).phase,0);await call('badSave',true);await reload();assert.doesNotMatch(await label(),/Resume/i);
  assert.equal((await read()).rank,1);assert.deepEqual(errors,[]);
  console.log('Auto checkpoints passed in cold launches, title routes, five layouts, a manual defeat, a stale second tab, elite/guardian credits, quota, travel and old saves.');
 }finally{await rt.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
