/* A fresh save and a forged sword each face the same five enemy sequences.
   Drive the real update loop with fixed deltas, independent of render speed. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {createRuntime}=require('./runtime.cjs');
function fixture(){
 const reseed=seed=>{Math.random=()=>{seed=seed*16807%2147483647;return seed/2147483647;};};
 window.__tryOpening=({seed,rank})=>{
  closeDrawer(false);hideOverlay();data=defaults();normalizeProgression();normalizeZone();ensureJobs();resetRun();
  game.keys={};game.autoDecision=null;game.autoManualUntil=0;
  reseed(seed);beginFromIntro('delve');game.frame=0;game.movementTap=null;game.holdSkill=null;
  if(rank){
   const bars=styleUpgradeCost('melee','weapon').bars;
   for(let i=0;i<bars;i++)if(!produce('mine',true)||!produce('forge',true))throw Error('First refinement inputs unavailable');
   if(!craftStyleUpgrade('melee','weapon'))throw Error('First refinement unavailable');
  }
  data.autoBattle=true;startFloor();reseed(seed);game.autoManualUntil=0;
  const speed=delvingTimeMultiplier(),damage=weaponDamageBase();
  let nextWave=null,elapsed=0;
  for(let i=0;i<7500&&game.status==='running'&&game.phase<6;i++){
   update(.04);elapsed+=.04;
   if(game.phase>0&&nextWave===null)nextWave=+elapsed.toFixed(2);
  }
  return {seed,rank:data.styles.melee.weapon,speed,damage,nextWave,kills:game.runKills,wave:game.phase+1,status:game.status,health:Math.round(game.player.hp)};
 };
}
(async()=>{
 const rt=await createRuntime(),errors=[];
 try{
  const source=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
  const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);';
  assert.equal(source.split(seam).length,2);
  rt.serveHTML(source.replace(seam,'('+fixture.toString()+')();resize();resetRun();refreshUI();intro();render();'));
  const p=await rt.browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(rt.baseURL,{timeout:120000});await p.waitForSelector('#introDelve',{timeout:120000});
  const samples=[];
  for(const rank of [0,1])for(const seed of [7,42,111,309,1717]){
   const s=await p.evaluate(o=>window.__tryOpening(o),{seed,rank});samples.push(s);console.log(s);
   assert.equal(s.rank,rank);assert.equal(s.speed,.5);
   assert.ok(s.nextWave!==null&&s.nextWave<=300,'Starter never reached wave two on seed '+seed);
  }
  const fresh=samples.slice(0,5),forged=samples.slice(5);
  const kills=group=>group.reduce((sum,t)=>sum+t.kills,0);
  assert.ok(forged.every((s,i)=>s.damage>fresh[i].damage));
  assert.ok(kills(forged)>kills(fresh),'Refinement should increase total kills across the same openings');
  assert.deepEqual(errors,[]);
 }finally{await rt.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
