/* Each ticket is a real final-guardian kill followed by a surviving floor clear.
   A trip never simulates combat. It spends only time away and a vacant job slot. */
const EXPEDITION_MS=30*60*1000,EXPEDITION_LIMIT=4,EXPEDITION_STOCK_CAP=1e12;
function expeditionStamp(value){return Number.isSafeInteger(value)&&value>0&&value<=8640000000000000?value:0;}
function normalizeAwaySupplies(raw,cleared){
 const valid=raw?.version===1&&Array.isArray(raw.trips),through=valid?expeditionStamp(raw.through):0;
 const trips=valid&&through?raw.trips.slice(0,EXPEDITION_LIMIT).filter(t=>Number.isSafeInteger(t?.floor)&&t.floor>0&&t.floor<=cleared).map(t=>({
  floor:t.floor,elapsed:Number.isSafeInteger(t.elapsed)&&t.elapsed>=0&&t.elapsed<EXPEDITION_MS?t.elapsed:0
 })):[];
 const active=!!trips.length&&raw.active===true;
 return {version:1,through,active,leftAt:active?expeditionStamp(raw.leftAt):0,trips};
}
function expeditionTheme(trip){return zoneTuning(zoneForFloor(trip.floor)).theme;}
function expeditionSlotFree(){return idleRoster().filter(Boolean).length<idleSlotsUnlocked();}
function recordAwayClear(floor){
 const proof=game.expeditionClear;game.expeditionClear=0;
 if(!proof||proof!==floor||game.phase!==6||game.status!=='running')return;
 const bank=data.awaySupplies,now=expeditionStamp(Date.now());
 if(!now||bank.trips.length>=EXPEDITION_LIMIT)return;
 bank.trips.push({floor,elapsed:0});bank.through=Math.max(bank.through,now);
 toast('Expedition earned · '+bank.trips.length+'/'+EXPEDITION_LIMIT,'Skills → Expeditions · Recover '+lootDetails('loot_'+biomeIndex()).name+' while away.');
}

// Pure settlement. Advance the clock even while suspended, so a full roster,
// a backward clock change or a second pageshow cannot bank the same interval.
function advanceAwaySupplies(bank,inventory,free,from,now){
 const trips=bank.trips.map(t=>({...t})),stock={...inventory},earned=[];
 const start=expeditionStamp(from),end=expeditionStamp(now),through=Math.max(bank.through,start,end);
 const duration=start&&end?Math.min(BALANCE_CONFIG.production.offlineHours*3600000,Math.max(0,end-Math.max(start,bank.through))):0;
 let remaining=free&&bank.active?duration:0;
 while(remaining>0&&trips.length){
  const trip=trips[0],kind=expeditionTheme(trip);
  if(!Number.isSafeInteger(stock[kind])||stock[kind]<0||stock[kind]>=EXPEDITION_STOCK_CAP)break;
  const used=Math.min(remaining,EXPEDITION_MS-trip.elapsed);
  trip.elapsed+=used;remaining-=used;
  if(trip.elapsed<EXPEDITION_MS)break;
  trips.shift();stock[kind]++;earned.push(kind);
 }
 return {bank:{...bank,trips,through,leftAt:0,active:bank.active&&!!trips.length},stock,earned,duration};
}

function stampAwaySave(now){
 // Retain the last visible timestamp across clock changes and abrupt closes.
 const bank=data.awaySupplies;
 // Save the last processed instant, including on delayed or repeated pagehide.
 // A later wall-clock stamp would discard work still owed to the saved roster.
 if(hasIdleWork())now=game.lastJobsAt;
 if(!bank?.active)return now;
 // A second pagehide can occur long after the app went into the background.
 // Do not discard unprocessed time in the other slot by redating the save.
 if(bank.leftAt)return Math.max(bank.leftAt,Math.min(now,expeditionStamp(game.lastJobsAt)));
 bank.through=Math.max(bank.through,expeditionStamp(now));
 return now;
}
function settleAwaySupplies(opening){
 const bank=data.awaySupplies,stock=data.biomeLoot;
 if(!bank.active||game.restoringSave)return;
 // An order ending while away cannot also free a slot for that same trip.
 const free=opening&&offlineEarned?offlineEarned.free:expeditionSlotFree();
 const result=advanceAwaySupplies(bank,stock,free,bank.leftAt||data.savedAt,Date.now());
 // The regular jobs have already settled during startup, never charge that
 // interval again. On a live resume they must settle before save moves savedAt.
 if(!opening)settleIdleTime();
 const resources=[],newDiscoveries=[];
 for(const kind of new Set(result.earned)){
  const key='loot_'+kind;
  if(!data.discovered[key])newDiscoveries.push(key);
  resources.push({name:lootDetails(key).name+' · Expedition',quantity:result.earned.filter(v=>v===kind).length});
 }
 data.awaySupplies=result.bank;data.biomeLoot=result.stock;
 for(const key of newDiscoveries)codexDiscover(key);
 if(!save()){
  for(const key of newDiscoveries)delete data.discovered[key];
  data.awaySupplies=bank;data.biomeLoot=stock;bank.leftAt=0;bank.active=false;
  if(!opening&&drawerKind==='skills')renderDisciplineDrawer();
  return;
 }
 if(opening&&resources.length){
  if(!offlineEarned)offlineEarned={seconds:result.duration/1000,resources:[]};
  offlineEarned.resources.push(...resources);
 }else if(!opening){
  if(resources.length)toast('Expedition complete',resources.map(v=>'+'+v.quantity+' '+v.name.split(' · ')[0]).join(' · '));
  if(drawerKind==='skills')renderDisciplineDrawer();
 }
}
function installAwaySupplies(){
 let newerSave=false;
 const leave=()=>{
  if(game.idleSuspended||game.restoringSave)return;
  settleIdleTime();
  game.idleSuspended=true;
  const bank=data.awaySupplies;
  if(bank.active){bank.leftAt=expeditionStamp(Date.now());bank.through=Math.max(bank.through,bank.leftAt);}
 };
 const resume=()=>{
  if(!game.idleSuspended||document.hidden)return;
  // Consume the event pair before a stale expedition requests a reload.
  game.idleSuspended=false;
  if(newerSave){location.reload();return;}
  if(game.restoringSave)return;
  // The storage event can be delayed until after pageshow on a frozen tab.
  try{if(newerWaveSave(localStorage.getItem(KEY)))return;}catch{}
  if(data.awaySupplies.active)settleAwaySupplies(false);
  else if(settleIdleTime())save();
 };
 if(offlineEarned)game.lastJobsAt=offlineEarned.now;
 else if(hasIdleWork())game.lastJobsAt=Math.max(game.lastJobsAt,expeditionStamp(Number(data.savedAt)));
 // Active trips already save both rewards together. Otherwise persist a
 // completed offline batch before the title can be reloaded or another tab opens.
 if(data.awaySupplies.active)settleAwaySupplies(true);
 else if(offlineEarned?.resources.length)save();
 if(document.hidden)leave();
 document.addEventListener('visibilitychange',()=>document.hidden?leave():resume());
 window.addEventListener('pagehide',leave);
 window.addEventListener('pageshow',resume);
 // Another game tab may have already spent these tickets. A stale hidden
 // instance must not save over that receipt when it is closed or restored.
 window.addEventListener('storage',event=>{
  const bank=data.awaySupplies;
  if(!game.idleSuspended||!bank.active||event.key!==KEY||!event.newValue)return;
  try{
   const next=JSON.parse(event.newValue).awaySupplies;
   if(expeditionStamp(next?.through)>bank.through){newerSave=true;game.restoringSave=true;}
  }catch{}
 });
}
function expeditionTime(trip){
 const seconds=Math.ceil((EXPEDITION_MS-trip.elapsed)/1000);
 return Math.floor(seconds/60)+'m'+(seconds%60?' '+seconds%60+'s':'');
}
function expeditionUse(){
 const style=combatStyle(),target=2+2*Math.floor(data.styles[style].weapon/2);
 const label=target<=TIER_LIMITS[styleTier(style)].weapon?'Weapon +'+target:'Even weapon ranks';
 return label+' · Zone material '+Math.min(1,data.zoneMaterials)+'/1';
}
function renderAwaySupplies(host,open){
 if(!data.cleared)return;
 const bank=data.awaySupplies,trip=bank.trips[0],kind=trip&&expeditionTheme(trip),item=trip&&lootDetails('loot_'+kind);
 const full=trip&&data.biomeLoot[kind]>=EXPEDITION_STOCK_CAP,blocked=!expeditionSlotFree(),early=bank.through>Date.now();
 const state=!trip?'Earn a trip':early?'Check clock':full?'Stock full':blocked?'Slot needed':bank.active?'On · '+expeditionTime(trip):'Ready';
 const panel=document.createElement('details');panel.id='awayExpedition';panel.open=!!open;panel.classList.toggle('expedition-active',bank.active&&!blocked&&!full&&!early);
 panel.innerHTML='<summary>'+uiIcon('idle')+'<strong>Expeditions · '+bank.trips.length+'/'+EXPEDITION_LIMIT+'</strong><span>'+state+'</span></summary>'+
  '<div class="expedition-body">'+(trip?'<div class="expedition-reward">'+artHTML(item.art)+'<div><b>+1 '+item.name+' · '+format(data.biomeLoot[kind])+' held</b><small>'+expeditionUse()+'</small></div></div>':'')+
  '<p>'+(trip?'':'Finish a floor after defeating its final guardian to earn one trip for a zone material. ')+
  'Keep one idle slot free. You’ll spend one trip every '+EXPEDITION_MS/60000+' minutes away, in order. No XP or floor progress.</p>'+
  (trip?'<label>Next trip<select id="expeditionOrder" data-focus-key="expedition-order" '+(bank.trips.length===1?'disabled':'')+'>'+bank.trips.map((t,i)=>'<option value="'+i+'">'+BIOMES[expeditionTheme(t)].name+' · F'+floorStage(t.floor)+' · '+expeditionTime(t)+'</option>').join('')+'</select></label>'+
   (early?'<p>Check your device clock. Time counts again when it catches up.</p>':full?'<p>Spend some '+item.name+' or choose another trip.</p>':blocked?'<p>All slots are busy. Stop one job to free a slot. Its progress is kept.</p><div class="expedition-jobs">'+idleRoster().map((key,i)=>'<button type="button" data-release-job="'+i+'">Stop '+(data.ironOrder?.slot===i?'Iron order':SKILLS[key].name)+'</button>').join('')+'</div>':'')+
   '<button type="button" id="toggleExpedition" data-focus-key="expedition-toggle" '+(!bank.active&&(full||early||blocked)?'disabled':'')+'>'+(bank.active?'Pause expeditions':'Start expeditions')+'</button>':'')+'</div>';
 host.querySelector('.systems-workflow').after(panel);
 if(!trip)return;
 panel.querySelector('#expeditionOrder').onchange=e=>{
  const index=Number(e.target.value);
  if(Number.isInteger(index)&&index>0&&index<bank.trips.length){
   bank.trips.unshift(...bank.trips.splice(index,1));save();renderDisciplineDrawer();
  }
 };
 panel.querySelectorAll('[data-release-job]').forEach(button=>button.onclick=()=>{
  settleIdleTime();setIdleJob(Number(button.dataset.releaseJob),'');renderDisciplineDrawer();
 });
 panel.querySelector('#toggleExpedition').onclick=()=>{
  if(!bank.active&&(full||!expeditionSlotFree()||bank.through>Date.now()))return;
  bank.active=!bank.active;bank.leftAt=0;bank.through=Math.max(bank.through,expeditionStamp(Date.now()));
  if(bank.active)data.idleNoticeSlots=idleSlotsUnlocked();
  if(!save())bank.active=false;
  renderDisciplineDrawer();refreshUI();
 };
}
