/* Dungeoneering milestones and earned game clocks share one point bank. */
function dungeoneeringMilestone(rank){const m=BALANCE_CONFIG.mastery;return m.firstZones[rank-1]||m.laterFirstZone*Math.pow(m.laterZoneGrowth,rank-m.firstZones.length-1);}
function masteryMilestoneLabel(rank){return rank===2?'Complete Zone 2':'Reach Zone '+dungeoneeringMilestone(rank);}
function dungeoneeringJourney(){
 const frontier=Math.max(1,Math.floor(Number(data.cleared)||0)+1),zone=zoneForFloor(frontier)+1;let level=0;
 while(level<40&&zone>=dungeoneeringMilestone(level+1))level++;
 const nextZone=dungeoneeringMilestone(level+1),previous=level?zoneStart(dungeoneeringMilestone(level)-1):1,next=zoneStart(nextZone-1);
 return {level,zone,nextZone,nextLabel:masteryMilestoneLabel(level+1),xp:Math.max(0,frontier-previous),required:Math.max(1,next-previous)};
}
function normalizeTimeProgression(){
 const m=data.dungeonMastery,journey=dungeoneeringJourney();if(!m)return;
 if(data.timeProgressionVersion!==1){
  const oldLevel=1+Math.floor(Math.sqrt((data.dungeoneeringXp||0)/DUNGEONEERING_XP_STEP));
  data.legacyDungeoneeringLevel=Math.max(oldLevel,Number(data.legacyDungeoneeringLevel)||0);
  // Existing Mastery unlocked 2× Delving. Preserve that entitlement, balances
  // and allocations while new saves earn their first speed choice in Zone 2.
  if(m.earned>0&&m.delveSpeed<4){m.earned+=4-m.delveSpeed;m.delveSpeed=4;}
  data.timeMilestones=0;data.timeProgressionVersion=1;
 }
 const credited=Math.max(0,Math.floor(Number(data.timeMilestones)||0)),awarded=Math.max(0,journey.level-credited);
 if(awarded){m.points+=awarded;m.earned+=awarded;data.timeMilestones=journey.level;}
 if(!data.timeRates||typeof data.timeRates!=='object')data.timeRates={};
 for(const kind of ['delve','skilling']){
  const maximum=earnedTimeRate(kind),selected=Number(data.timeRates[kind]);
  data.timeRates[kind]=timeRateChoices(kind).includes(selected)?selected:maximum;
 }
}
function timeRank(kind){return Math.max(0,Math.floor(Number(data.dungeonMastery?.[kind==='delve'?'delveSpeed':'skillingSpeed'])||0));}
function timeRateForRank(kind,rank){const m=BALANCE_CONFIG.mastery;return rank<=0?1:kind==='delve'?1+rank*m.delveStep:rank<=m.skillingLinearRanks?rank+1:m.skillingLinearRanks+1+(rank-m.skillingLinearRanks)*m.skillingLaterStep;}
function earnedTimeRate(kind){return timeRateForRank(kind,timeRank(kind));}
function timeRateChoices(kind){return [...(kind==='delve'?[.25,.5,.75]:[]),...Array.from({length:timeRank(kind)+1},(_,rank)=>timeRateForRank(kind,rank))];}
function selectedTimeRate(kind){const value=Number(data.timeRates?.[kind]);return timeRateChoices(kind).includes(value)?value:earnedTimeRate(kind);}
function delvingTimeMultiplier(){return selectedTimeRate('delve')*(data.devSpeedUnlocked?(game.devSpeed||1):1)*autoBattleClock();}
function hasIdleWork(){return !!(data.ironOrder||data.apprentice?.shift||data.idleJobs?.some(Boolean));}
function elapsedJobSeconds(from,now){
 return Math.min(BALANCE_CONFIG.production.offlineHours*3600,Math.max(0,(now-from)/1000));
}
// This runs before game is constructed. Even a short reconnect can finish a
// partially worked batch. Count each output once when tiers share a resource.
function settleOpeningJobs(){
 const from=expeditionStamp(Number(data.savedAt)),now=Date.now();
 if(!from||now<=from||!hasIdleWork())return;
 const seconds=elapsedJobSeconds(from,now),free=expeditionSlotFree();
 const items=new Map(SKILL_KEYS.map(k=>[SKILLS[k].resource,SKILLS[k].item]));
 for(const key of idleRoster())if(key)items.set(SKILLS[key].resource,SKILLS[key].item);
 items.set('gold','Gold');
 const before=new Map([...items.keys()].map(k=>[k,data[k]||0]));
 advanceProduction(seconds);
 const resources=[];
 for(const [key,name] of items){
  const quantity=data[key]-before.get(key);
  if(quantity>0)resources.push({name,quantity});
 }
 offlineEarned={seconds,resources,free,now};
}
function settleIdleTime(speed=skillingTimeMultiplier()){
 if(game.restoringSave||game.idleSuspended)return false;
 const order=data.ironOrder||data.apprentice?.shift;
 const now=Date.now(),start=Math.max(game.lastJobsAt,order?.through||0);
 const seconds=elapsedJobSeconds(start,now);
 // A device clock correction must not replay work already accounted for.
 game.lastJobsAt=Math.max(start,now);
 if(order)order.through=game.lastJobsAt;
 if(!seconds||!hasIdleWork())return false;
 advanceProduction(seconds,speed);
 return true;
}
function buyTimeUpgrade(kind){
 if(!['delve','skilling'].includes(kind)||masteryFor().points<1)return false;
 settleIdleTime();const previous=selectedTimeRate(kind),m=masteryFor(),key=kind==='delve'?'delveSpeed':'skillingSpeed';m[key]++;m.points--;
 data.timeRates[kind]=kind==='delve'&&previous<1?previous:earnedTimeRate(kind);masteryDraft=null;shopSignature='';
 toast((kind==='delve'?'Delving':'Skilling')+' '+earnedTimeRate(kind)+'×',(kind==='skilling'?'Gathering, crafting and idle work, including offline.':'Combat, enemies and ammunition advance together.')+' Use the Speed button to choose your rate.');
 save();refreshUI();return true;
}
function setTimeRate(kind,value){
 if(!['delve','skilling'].includes(kind)||!timeRateChoices(kind).includes(value))return false;settleIdleTime();data.timeRates[kind]=value;save();return true;
}
function gameTimeShopHtml(){
 const m=masteryFor(),journey=dungeoneeringJourney();
 return '<section class="game-time-shop" aria-labelledby="gameTimeTitle"><div class="game-time-heading"><h3 id="gameTimeTitle">Game time</h3><span>'+artHTML('mastery-points')+'<b>'+format(m.points)+'</b> '+(m.points===1?'point':'points')+'</span></div><p class="time-milestone">Dungeoneering '+journey.level+' · '+(journey.level?'Next point: '+journey.nextLabel:'First point: reach Zone 2')+'</p>'+(m.points===1&&!timeRank('delve')&&!timeRank('skilling')?'<p class="time-first-choice">Your first point: choose faster Delving or faster Skilling.</p>':'')+'<div class="game-time-choices">'+['delve','skilling'].map(kind=>{
  const name=kind==='delve'?'Delving':'Skilling',current=earnedTimeRate(kind),next=timeRateForRank(kind,timeRank(kind)+1);
  return '<article class="game-time-card"><h4>'+uiIcon(kind==='delve'?'sword':'idle')+name+'</h4><p>'+(kind==='delve'?'Faster combat and encounters.':'Gathering, crafting <b>and idling</b>, online and offline.')+'</p><div class="time-rate"><strong>'+current+'×</strong>'+uiIcon('arrow')+'<strong>'+next+'×</strong></div><button type="button" data-buy-time="'+kind+'" data-focus-key="time-'+kind+'" '+(m.points<1?'disabled':'')+' aria-label="Increase '+name+' from '+current+' to '+next+' times for one Dungeoneering point">'+(m.points?'1 point':'Need 1 point')+'</button></article>';
 }).join('')+'</div><small>Each rank costs one shared Dungeoneering point. Milestones: reach Zone 2, complete Zone 2, then reach Zones 10, 20, 40…</small>'+((timeRank('delve')+timeRank('skilling'))?'<button type="button" data-refund-time class="secondary-cta">Reassign game time · return '+(timeRank('delve')+timeRank('skilling'))+' points</button>':'')+'</section>';
}
function refreshSpeedChoices(){
 const host=$('speedOptions'),kind=game.scene==='combat'?'delve':'skilling',signature=JSON.stringify([kind,timeRank('delve'),timeRank('skilling'),!!data.devSpeedUnlocked]);
 if(host.dataset.context&&host.dataset.context!==kind)closeSpeedChoices();host.dataset.context=kind;
 if(host.dataset.choices!==signature){
  host.dataset.choices=signature;host.setAttribute('aria-label','Game speed');
  const testing=data.devSpeedUnlocked?'<section class="speed-option-group" aria-labelledby="testingSpeedTitle"><h3 id="testingSpeedTitle">Testing · '+(kind==='delve'?'Delving':'Skilling')+'</h3><p>Additional multiplier</p><div class="speed-rate-grid">'+[1,2,5,10,25,50,100,500].map(rate=>'<button type="button" data-speed="'+rate+'" aria-label="Testing '+(kind==='delve'?'Delving':'Skilling')+' multiplier '+rate+' times">'+(rate<1?rate.toFixed(2):rate)+'×</button>').join('')+'</div></section>':'';
  host.innerHTML=testing+[kind,kind==='delve'?'skilling':'delve'].map(path=>{
   const name=path==='delve'?'Delving':'Skilling';
   return '<section class="speed-option-group" aria-labelledby="'+path+'SpeedTitle"><h3 id="'+path+'SpeedTitle">'+name+'</h3><p>'+(path==='delve'?'Slow down freely · Mastery unlocks faster delving':'Includes active work and idling · Mastery unlocks faster skilling')+'</p><div class="speed-rate-grid">'+timeRateChoices(path).map(rate=>'<button type="button" data-time-kind="'+path+'" data-time-rate="'+rate+'" '+(!data.devSpeedUnlocked&&path===kind?'data-speed="'+rate+'" ':'')+'aria-label="'+name+' speed '+rate+' times">'+(rate<1?rate.toFixed(2):rate)+'×</button>').join('')+'</div></section>';
  }).join('')+'<button type="button" class="speed-shop-link" id="speedShopLink">Unlock more speeds '+uiIcon('arrow')+'</button>';
  host.querySelectorAll('[data-time-rate]').forEach(button=>button.onclick=()=>{if(setTimeRate(button.dataset.timeKind,Number(button.dataset.timeRate))){closeSpeedChoices(true);refreshArenaUI();}});
  host.querySelectorAll('[data-speed]:not([data-time-rate])').forEach(button=>button.onclick=()=>setArenaSpeed(Number(button.dataset.speed)));
  $('speedShopLink').onclick=()=>{closeSpeedChoices();openZoneShop();};
  host.querySelectorAll('button').forEach(bindTouchNavigation);
 }
 host.querySelectorAll('[data-time-rate]').forEach(button=>{const active=Number(button.dataset.timeRate)===selectedTimeRate(button.dataset.timeKind);button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));});
 host.querySelectorAll('[data-speed]:not([data-time-rate])').forEach(button=>{const active=Number(button.dataset.speed)===selectedSceneSpeed();button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));});
 if(!host.classList.contains('hidden'))positionSpeedChoices();
}
function dungeonPerkUnlocked(p,index=zoneNumber()){return !!p&&(maximumZone()-balanceDungeon(index).firstZone>=perkUnlockZone(p,index)||(balanceDungeon(index).id===BALANCE_CONFIG.mastery.legacyPerkDungeon&&(data.legacyDungeoneeringLevel||0)>=p.level));}

function refundTimeRanks(){
 const m=masteryFor(),refund=timeRank('delve')+timeRank('skilling');if(!refund)return false;
 settleIdleTime();const slow=selectedTimeRate('delve');m.points+=refund;m.delveSpeed=m.skillingSpeed=0;data.timeRates={delve:slow<1?slow:1,skilling:1};masteryDraft=null;shopSignature='';save();refreshUI();renderZoneShop();$('zoneShopView')?.querySelector('[data-buy-time="skilling"]')?.focus({preventScroll:true});toast('Game time points returned','Choose Delving or Skilling again in the Dungeon Shop.');return true;
}
