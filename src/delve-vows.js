/* Optional manual trials reuse the actual completed guardian floor.
   Attempt state is intentionally not serialized: a reload cannot bank a partial trial. */
const DELVE_VOW_DASH_LIMIT=12,DELVE_VOW_CAP=5;
let delveVowSelection=3,delveVowPending=null;
function normalizeDelveVows(){
 const records=data.oathRecords&&typeof data.oathRecords==='object'&&!Array.isArray(data.oathRecords)?data.oathRecords:{},clean={};
 for(const [key,value] of Object.entries(records).slice(0,1000)){
  const f=Number(key);
  if(!Number.isSafeInteger(f)||String(f)!==key||f<1||f>Math.min(data.cleared||0,zoneEnd(999))||zoneEnd(zoneForFloor(f))!==f||!value||typeof value!=='object')continue;
  const entry={};
  for(const k of ['unbroken','measured','crown']){
   const n=Number(value[k]);if(Number.isFinite(n)&&n>0&&n<=86400)entry[k]=Math.max(.01,Math.round(n*100)/100);
  }
  // A crown encodes a simultaneous success, never the union of separate attempts.
  if(entry.crown&&(!entry.unbroken||!entry.measured))delete entry.crown;
  if(Object.keys(entry).length)clean[key]=entry;
 }
 data.oathRecords=clean;
}
function delveVowBonus(cleared=data.cleared){
 let count=0;
 for(const [key,record] of Object.entries(data.oathRecords||{})){
  if(Number(key)<=cleared&&record?.crown&&++count>=DELVE_VOW_CAP)break;
 }
 return Math.min(DELVE_VOW_CAP,count)/100;
}
function delveVowClock(seconds){
 const n=Math.max(0,Math.round(seconds||0));
 return Math.floor(n/60)+':'+String(n%60).padStart(2,'0');
}
function delveVowName(mask){return mask===3?'Crown Trial':mask===1?'Unbroken':'Measured';}
function delveVowEligible(floor){
 return Number.isSafeInteger(floor)&&floor>=1&&floor<=Math.min(data.cleared||0,zoneEnd(999))&&zoneEnd(zoneForFloor(floor))===floor;
}
function activeDelveVow(){const v=game.delveVow;return v&&v.floor===data.floor&&game.status==='running'?v:null;}
function beginDelveVow(floor,mask){
 if(!delveVowEligible(floor)||![1,2,3].includes(mask)||eliteRewardOpen())return false;
 checkpointGroundXp();closeDrawer(false);hideOverlay();game.autoInterlude=null;game.autoBattleDriving=false;
 data.floor=floor;data.zone=emptyZone();masteryDraft=null;delveVowPending={floor,mask};startFloor();save();return true;
}
function noteDelveVowDamage(amount){
 const v=activeDelveVow();if(!v||!(amount>0))return;
 v.damage+=amount;
 if(v.mask&1&&!v.damageBroken){v.damageBroken=true;toast('Unbroken vow lost','You can still finish this trial and earn other selected honors.');}
}
function noteDelveVowDash(){
 const v=activeDelveVow();if(!v)return;
 v.dashes++;
 if(v.mask&2&&v.dashes>DELVE_VOW_DASH_LIMIT&&!v.dashBroken){v.dashBroken=true;toast('Measured vow lost','The dash allowance has been used. Continue for any remaining honor.');}
}
function delveVowStatus(v){
 return [v.mask&1?(v.damageBroken?'Unbroken lost':'Unbroken intact'):'',v.mask&2?(v.dashBroken?'Measured lost':v.dashes+'/'+DELVE_VOW_DASH_LIMIT+' dashes'):''].filter(Boolean).join(' · ');
}
function finishDelveVow(floor){
 const v=game.delveVow;game.delveVow=null;
 if(!v||v.floor!==floor||!delveVowEligible(floor))return null;
 const seconds=Math.max(.01,Math.round((game.frame-v.startFrame)*100)/100),
  unbroken=!!(v.mask&1)&&!v.damageBroken,measured=!!(v.mask&2)&&!v.dashBroken,crown=v.mask===3&&unbroken&&measured;
 const before=delveVowBonus(),records=data.oathRecords||(data.oathRecords={}),record=records[floor]||(records[floor]={}),newHonors=[];
 if(seconds>86400)return {...v,seconds,unbroken:false,measured:false,crown:false,newHonors,bonus:0};
 for(const [key,passed] of [['unbroken',unbroken],['measured',measured],['crown',crown]])if(passed){
  if(!record[key])newHonors.push(key);
  if(!record[key]||seconds<record[key])record[key]=seconds;
 }
 if(!Object.keys(record).length)delete records[floor];
 return {...v,seconds,unbroken,measured,crown,newHonors,bonus:Math.round((delveVowBonus()-before)*100)};
}
function renderDelveVows(host,zone){
 const floor=zoneEnd(zone);
 if(!delveVowEligible(floor))return;
 const record=data.oathRecords?.[floor]||{},bonus=Math.round(delveVowBonus()*100);
 let html='<section class="delve-vows"><header><h4>Guardian Oaths</h4><small>Manual trial · '+escapeHTML(zoneFloorName(zone,zoneFloorCount(zone)))+'</small></header><div class="vow-choices">';
 for(const [bit,key,name,description] of [[1,'unbroken','Unbroken','Take no damage.'],[2,'measured','Measured','Use at most '+DELVE_VOW_DASH_LIMIT+' dashes.']]){
  html+='<button type="button" class="vow-choice" data-vow-bit="'+bit+'" aria-pressed="'+!!(delveVowSelection&bit)+'"><b>'+name+'</b><small>'+description+'</small><span>'+ (record[key]?'Best '+delveVowClock(record[key]):'Not yet earned')+'</span></button>';
 }
 html+='</div><div class="vow-earn"><b>'+(record.crown?'Crown Seal · Best '+delveVowClock(record.crown):'Crown Seal')+'</b><small>Complete both in the same run. First seal per zone adds +1 percentage point of auto speed. '+bonus+' / '+DELVE_VOW_CAP+' earned.</small></div><button type="button" id="beginDelveVow" class="primary-cta" '+(!delveVowSelection?'disabled':'')+'>'+ (delveVowSelection?'Begin '+delveVowName(delveVowSelection):'Choose an oath')+uiIcon('arrow')+'</button></section>';
 host.querySelector('.delve-floor-list').insertAdjacentHTML('beforebegin',html);
 host.querySelectorAll('[data-vow-bit]').forEach(button=>button.onclick=()=>{delveVowSelection^=Number(button.dataset.vowBit);renderDelveTravel();host.querySelector('[data-vow-bit="'+button.dataset.vowBit+'"]')?.focus({preventScroll:true});});
 $('beginDelveVow').onclick=()=>beginDelveVow(floor,delveVowSelection);
}
function showDelveVowResult(v,award,essence){
 const status=(v.mask&1?'<span class="'+(v.unbroken?'earned':'lost')+'">Unbroken · '+(v.unbroken?'fulfilled':'lost')+'</span>':'')+(v.mask&2?'<span class="'+(v.measured?'earned':'lost')+'">Measured · '+(v.measured?'fulfilled':'lost')+'</span>':'');
 showOverlay('<div class="floor-result vow-result"><h2>'+(v.crown?(v.newHonors.includes('crown')?'Crown Seal earned':'Crown Trial fulfilled'):v.unbroken||v.measured?'Oath fulfilled':'Trial complete')+'</h2><p>'+escapeHTML(biome().name)+' · '+delveVowClock(v.seconds)+' combat time</p><div class="vow-result-status">'+status+'</div><p>'+ (v.bonus?'Auto speed increased by '+v.bonus+' percentage point.':v.crown?'Crown personal best: '+delveVowClock(data.oathRecords[v.floor].crown)+'.':'Normal guardian rewards are retained.')+'</p><div class="floor-rewards"><span>'+artHTML('coins')+'+'+award+'</span><span>'+artHTML('essence')+'+'+essence+'</span></div><button type="button" class="primary-cta" id="vowRetry">Retry '+delveVowName(v.mask)+uiIcon('arrow')+'</button><button type="button" class="secondary-cta" id="vowReturn">Return to frontier</button></div>','floor-clear-overlay');
 $('vowRetry').onclick=()=>beginDelveVow(v.floor,v.mask);$('vowReturn').onclick=()=>startDelveFloor(delveFrontier());
}
function startFloor(){
 if(eliteRewardOpen())return false;
 const prior=game.status==='dead'&&game.delveVow?.floor===data.floor?game.delveVow:null,request=delveVowPending||prior;
 delveVowPending=null;game.scene='combat';game.manualPaused=game.menuPaused=false;resetRun();
 game.delveVow=request&&request.floor===data.floor&&delveVowEligible(request.floor)?{floor:request.floor,mask:request.mask,startFrame:game.frame,damage:0,dashes:0,damageBroken:false,dashBroken:false}:null;
 if(game.delveVow){game.autoBattleDriving=false;game.autoInterlude=null;}
 game.status='running';hideOverlay();setScene('combat',false);nextPhase();updatePauseHud();refreshUI();announceZone2TravelTip();
}

function clearFloor(){
 collectAllGroundLoot();
 game.status='clear';game.phase=6;const floor=data.floor,clearedZone=zoneNumber(),clearedStage=zoneStage(),clearedName=biome().name,award=grantDelveGold(delveGoldReward('floor',floor)),essence=2+Math.floor(floor/2);
 game.lastClearedZone=clearedZone;game.lastClearedFloor=floor;data.essence+=essence;codexDiscover('permanent_essence');data.cleared=Math.max(data.cleared,floor);const beforeLevel=data.timeMilestones;normalizeTimeProgression();syncZone();if(data.timeMilestones>beforeLevel)toast('Dungeoneering '+dungeonProgress().level,'1 point earned · choose Delving or Skilling in the Dungeon Shop.');
 const oath=finishDelveVow(floor);
 const frontier=Math.max(1,data.cleared+1),replay=floor<frontier-1,ending=isZoneFinal();
 data.floor=oath?floor:replay&&ending?zoneStart(clearedZone):floor+1;data.zone=zoneSnapshot();game.upgrades={...zoneShopFor().ranks};ensureJobs();if(ending)codexDiscover('biome_'+biomeIndex());save();
 if(oath){showDelveVowResult(oath,award,essence);refreshUI();return;}
 if(game.autoBattleDriving&&data.autoBattle===true){scheduleAutoInterlude('advance');refreshUI();return;}
 const idle=floor===1&&data.cleared===1||ending&&clearedZone===0&&data.cleared===zoneEnd(0);
 showOverlay('<div class="floor-result"><h2>'+(ending?'Zone cleared':'Floor cleared')+'</h2><p>'+clearedName+' · Floor '+clearedStage+'</p>'+(floor===1&&data.cleared===1?'<p class="progression-tip">Your first idle slot is ready. Clear all five Zone 1 floors to reach Zone 2 and earn your first Mastery point: choose faster Delving or faster Skilling, including idle. Your second idle slot unlocks there too.</p>':'')+'<div class="floor-rewards"><span>'+artHTML('coins')+'+'+award+'</span><span>'+artHTML('essence')+'+'+essence+'</span>'+(data.timeMilestones>beforeLevel?'<span>'+artHTML('mastery-points')+'+1 point</span>':'')+'</div>'+(idle?'<button type="button" class="secondary-cta idle-unlock-cta" id="selectIdleTask">'+uiIcon('idle')+'Select idle task</button>':'')+'<button type="button" class="secondary-cta" id="clearZoneShop">'+artHTML('zone-shop')+(masteryFor().points?'Choose game time · '+masteryFor().points+' point'+(masteryFor().points===1?'':'s'):'Dungeon Shop')+'</button><button type="button" class="primary-cta" id="nextFloor">Continue'+uiIcon('arrow')+'</button></div>','floor-clear-overlay');
 $('nextFloor').onclick=startFloor;$('clearZoneShop').onclick=()=>openZoneShop(clearedZone);if($('selectIdleTask'))$('selectIdleTask').onclick=openIdleHub;refreshUI();
 if(idle)toast('Idle unlocked',clearedZone===0&&floor===1?'Your second idle slot unlocks when you reach Zone 2.':'Two tasks can now run together.');
}
