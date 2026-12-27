/* An optional, finite order for one tracked recipe. The underlying slot is
   deliberately empty on disk. An older client can never replay an order as an
   unlimited Mine or Forge job. Actual work always goes through produce(). */
function ironOrderRecipe(){
 const goal=data.craftGoal;
 if(typeof goal!=='string'||goal.length>80)return null;
 const parts=goal.split(':'),[type,id,kind]=parts;
 let tier=1,rank=0;
 if(type==='upgrade'){
  if(parts.length!==3||!Object.hasOwn(STYLE_DEFS,id)||!['weapon','armor','speed','reach','enchant'].includes(kind))return null;
  tier=kind==='armor'?ownedArmorTier(id):styleTier(id);rank=data.styles[id][kind];
  if(tier!==1||rank>=styleUpgradeCap(id,kind))return null;
 }else{
  const pool={weapon:WEAPON_TYPES,armor:ARMOR_SETS,tool:TOOL_DEFS};
  if(parts.length!==2||!Object.hasOwn(pool,type)||!Object.hasOwn(pool[type],id))return null;
 }
 const recipe=goalDetails(goal),target=recipe?.cost?.bars,limit=recipe?.baseCost?.bars;
 if(recipe?.done||!Number.isSafeInteger(limit)||!Number.isSafeInteger(target)||target<=0||target>limit)return null;
 return {goal,tier,rank,target,limit,reserve:recipe.cost.ore||0};
}
function ironJobConflict(key){
 return key==='mine'||key==='forge'||!!(SKILLS[key]?.cost?.ore||SKILLS[key]?.cost?.bars);
}
function ironJobAccess(slot,jobs=data.idleJobs){
 if(data.apprentice?.shift)return 'Finish or stop apprentice work first';
 const conflict=jobs.find(ironJobConflict);
 if(conflict)return 'Stop '+SKILLS[conflict].name+' first';
 if(!idleSlotsUnlocked())return 'Clear Floor 1 first';
 if(!Number.isInteger(slot)||slot<0||slot>=idleSlotsUnlocked()||jobs[slot])return 'Free one idle slot';
 if(data.awaySupplies?.active&&jobs.filter(Boolean).length+1>=idleSlotsUnlocked())return 'Pause expeditions first';
 if(!canUseSkill('mine')||!canUseSkill('forge'))return 'Unlock Mining and Forging';
 for(const amount of [data.ore,data.bars])if(!Number.isSafeInteger(amount)||amount<0||amount>1e12)return 'Check Iron storage';
 // Never let a future recipe change silently authorize other ingredients.
 if(SKILLS.mine.cost||Object.keys(SKILLS.forge.cost).some(k=>k!=='ore'))return 'Iron order unavailable';
 return '';
}
function ironOrderStep(recipe,order){
 const key=data.ore-recipe.reserve>=skillCost('forge').ore?'forge':'mine';
 if(key==='mine'&&order.minesLeft<=0)return '';
 return data[SKILLS[key].resource]+skillYield(key)<=1e12?key:'';
}
function ironOrderOre(left){
 const batches=Math.ceil(left/skillYield('forge'));
 return stationCost({ore:batches*SKILLS.forge.cost.ore},disciplineFor('forge')).ore;
}
function ironOrderSwitchSlot(jobs,goal){
 const miner=jobs.indexOf('mine');
 if(miner>=0)return miner;
 // Prefer an empty slot. Only offer to stop a gatherer whose material
 // is already covered, and never pick between two matching workers.
 if(jobs.some(key=>!key||ironJobConflict(key)))return -1;
 const cost=goalDetails(goal)?.cost;
 const ready=jobs.filter(key=>{
  if(key!=='wood'&&key!=='ward')return false;
  const material=SKILLS[key].resource,needed=cost?.[material],held=data[material];
  return Number.isSafeInteger(needed)&&needed>0&&apprenticeStock(held)&&held>=needed;
 });
 return ready.length===1?jobs.indexOf(ready[0]):-1;
}
function ironOrderPlan(replace=false){
 const recipe=ironOrderRecipe();if(!recipe||data.bars>=recipe.target)return null;
 const jobs=data.idleJobs.slice(),slot=replace?ironOrderSwitchSlot(jobs,recipe.goal):jobs.findIndex(k=>!k);
 const replacing=replace?jobs[slot]:'';
 if(replace){
  if(slot<0||data.ironOrder)return null;
  jobs[slot]='';
 }
 const left=recipe.target-data.bars,ore=ironOrderOre(left);
 const mine=Math.max(0,ore-Math.max(0,data.ore-recipe.reserve));
 return {...recipe,slot,replacing,left,ore,mine,reason:ironJobAccess(slot,jobs)};
}
function syncIronOrder(){
 const order=data.ironOrder;if(order==null)return null;
 const recipe=ironOrderRecipe();
 if(!recipe||order.version!==1||order.goal!==recipe.goal||order.rank!==recipe.rank||order.tier!==recipe.tier||
   !Number.isSafeInteger(order.left)||order.left<=0||order.left>recipe.limit||
   !Number.isSafeInteger(order.minesLeft)||order.minesLeft<0||order.minesLeft>recipe.limit||
   !expeditionStamp(order.through)||ironJobAccess(order.slot))return data.ironOrder=null;
 // Credit any bars supplied actively. Spending them elsewhere cannot increase
 // the approved order. Bound mining too, even if the player uses ore by hand.
 order.left=Math.min(order.left,recipe.target-data.bars);
 if(order.left<=0||!(order.key=ironOrderStep(recipe,order)))return data.ironOrder=null;
 return order;
}
function normalizeIronOrder(){
 if(data.ironOrder==null)return;
 ensureJobs();const order=syncIronOrder();if(!order)return;
 for(const key of ['mine','forge']){
  const value=data.jobTimers[key];
  if(!Number.isFinite(value)||value<0||value>=ACTIVE_INTERVAL[key]/BALANCE_CONFIG.production.idleRate)data.jobTimers[key]=0;
 }
 // The normal import flow intentionally rebases savedAt on this device.
 // A foreign clock must not block the other worker after an import.
 order.through=expeditionStamp(data.savedAt)||Date.now();
}
function idleRoster(){
 if(data.apprentice?.shift){const jobs=data.idleJobs.slice();jobs[0]=data.apprentice.shift.key;return jobs;}
 const order=data.ironOrder;
 if(!order)return data.idleJobs;
 const jobs=data.idleJobs.slice();jobs[order.slot]=order.key;return jobs;
}
function startIronOrder(goal,switchOffer=null){
 if(game.restoringSave||game.idleSuspended||goal!==data.craftGoal||data.ironOrder)return false;
 settleIdleTime();ensureJobs();
 const plan=ironOrderPlan(!!switchOffer);
 if(!plan||plan.reason)return false;
 const {slot,tier,rank,left}=plan;
 if(switchOffer){
  // A stale button cannot change seats, replace another job or enlarge
  // the approved bar and ore amounts. Credit recent hand work first.
  if(switchOffer.reason||switchOffer.replacing!==plan.replacing||switchOffer.goal!==goal||switchOffer.slot!==slot||switchOffer.tier!==tier||
     switchOffer.rank!==rank||!(left<=switchOffer.left&&plan.ore<=switchOffer.ore&&plan.mine<=switchOffer.mine))return false;
  data.idleJobs[slot]='';
 }
 data.ironOrder={version:1,goal,tier,rank,slot,left,minesLeft:left,through:game.lastJobsAt};
 const first=data.idleFirstAssigned,notice=data.idleNoticeSlots;
 if(syncIronOrder()){
  data.idleFirstAssigned=true;data.idleNoticeSlots=idleSlotsUnlocked();
  if(save())return true;
 }
 data.ironOrder=null;data.idleFirstAssigned=first;data.idleNoticeSlots=notice;
 if(switchOffer)data.idleJobs[slot]=plan.replacing;
 return false;
}

// A batch consumes the mine/forge ingredients. Only the player's own click on
// the recipe can spend Gold, other materials or craft the tracked item.
function ironOrderHtml(){
 if(!idleSlotsUnlocked())return '';
 const replace=ironOrderPlan(true),plan=replace||ironOrderPlan();if(!plan)return '';
 const order=data.ironOrder,reason=order?'':plan.reason;
 const left=order?.left||plan.left,ore=order?ironOrderOre(left):plan.ore;
 const mine=order?Math.max(0,ore-Math.max(0,data.ore-plan.reserve)):plan.mine;
 const bars=left===1?'1 bar':left+' bars';
 const title=order?SKILLS[order.key].name+' · '+bars+' left':left+' Iron '+(left===1?'bar':'bars')+' · 1 slot';
 let detail='Smelts '+ore+' Ore'+(mine===ore?' from mining':mine?' ('+(ore-mine)+' held, '+mine+' to mine)':' from storage')+'. No Gold spent. You craft the gear.';
 let action=order?'stop':'start',label=order?'Stop order':'Start order';
 if(replace&&!reason){
  action='switch';label='Switch to order';
  detail='Replaces '+SKILLS[plan.replacing].name+'. '+(mine?'Mines as needed and smelts ':'Smelts ')+ore+' Ore, then stops. No Gold spent. You craft the gear.';
 }
 if(reason){
  const conflict=data.idleJobs.find(key=>key!=='mine'&&ironJobConflict(key));
  if(conflict){
   action='release';label='Stop '+SKILLS[conflict].name;
   detail='This job also uses Iron. Stop it to enable the order.';
   if(conflict==='forge')detail=replace?'Stop Smithing before switching Mining.':'The order needs Smithing free.';
  }else if(plan.slot<0){action='slots';label='View jobs';detail='Free one idle slot for this order.';}
  else if(data.awaySupplies?.active){action='away';label='View trips';detail='An expedition needs this slot.';}
  else{action='';detail=reason;}
 }
 return '<div class="iron-order'+(order?' is-working':'')+'"><strong>'+title+'</strong>'+
  (action?'<button type="button" data-iron-order="'+action+'" data-focus-key="iron-order" aria-describedby="ironOrderDetail">'+escapeHTML(label)+'</button>':'')+
  '<small id="ironOrderDetail">'+escapeHTML(detail)+'</small></div>';
}
function bindIronOrder(host){
 const button=host.querySelector('[data-iron-order]');if(!button)return;
 const goal=data.craftGoal,conflict=data.idleJobs.find(key=>key!=='mine'&&ironJobConflict(key));
 const offer=button.dataset.ironOrder==='switch'?ironOrderPlan(true):null;
 const releaseSlot=data.idleJobs.indexOf(conflict),running=data.ironOrder;
 button.onclick=()=>{
  if(game.restoringSave||game.idleSuspended||!button.isConnected||goal!==data.craftGoal)return;
  const action=button.dataset.ironOrder;
  if(action==='away'||action==='slots'){
   const panel=$(action==='away'?'awayExpedition':'idleManager');
   if(action==='away')panel.open=true;
   panel.scrollIntoView({block:'center'});panel.querySelector('summary,button')?.focus({preventScroll:true});return;
  }
  if(action==='release'){
   if(releaseSlot>=0&&data.idleJobs[releaseSlot]===conflict&&!data.ironOrder)setIdleJob(releaseSlot,'');
  }else if(action==='stop'){
   if(running&&data.ironOrder===running)setIdleJob(running.slot,'');
  }else if((action==='start'||action==='switch'&&offer)&&startIronOrder(goal,offer)){
   game.pendingIdleSkill='';idleSnapshot='';renderIdleJobs();refreshUI();
  }
  renderDisciplineDrawer();
 };
}
