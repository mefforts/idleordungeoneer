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
function ironJobAccess(slot){
 if(data.apprentice?.shift)return 'Finish or stop apprentice work first';
 const conflict=data.idleJobs.find(ironJobConflict);
 if(conflict)return 'Stop '+SKILLS[conflict].name+' first';
 if(!idleSlotsUnlocked())return 'Clear Floor 1 first';
 if(!Number.isInteger(slot)||slot<0||slot>=idleSlotsUnlocked()||data.idleJobs[slot])return 'Free one idle slot';
 if(data.awaySupplies?.active&&data.idleJobs.filter(Boolean).length+1>=idleSlotsUnlocked())return 'Pause expeditions first';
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
function ironOrderPlan(){
 const recipe=ironOrderRecipe();if(!recipe||data.bars>=recipe.target)return null;
 const slot=data.idleJobs.findIndex(k=>!k),left=recipe.target-data.bars;
 return {...recipe,slot,left,reason:ironJobAccess(slot)};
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
function startIronOrder(goal){
 if(game.restoringSave||goal!==data.craftGoal||data.ironOrder)return false;
 settleIdleTime();ensureJobs();
 const plan=ironOrderPlan();
 if(!plan||plan.reason)return false;
 const {slot,tier,rank,left}=plan;
 data.ironOrder={version:1,goal,tier,rank,slot,left,minesLeft:left,through:game.lastJobsAt};
 if(!syncIronOrder())return false;
 const first=data.idleFirstAssigned,notice=data.idleNoticeSlots;
 data.idleFirstAssigned=true;data.idleNoticeSlots=idleSlotsUnlocked();
 if(save())return true;
 data.ironOrder=null;data.idleFirstAssigned=first;data.idleNoticeSlots=notice;
 return false;
}

// A batch consumes the mine/forge ingredients. Only the player's own click on
// the recipe can spend Gold, other materials or craft the tracked item.
function ironOrderHtml(){
 if(!idleSlotsUnlocked())return '';
 const plan=ironOrderPlan();if(!plan)return '';
 const order=data.ironOrder,reason=order?'':plan.reason;
 const left=order?.left||plan.left,batches=Math.ceil(left/skillYield('forge'));
 const ore=stationCost({ore:batches*SKILLS.forge.cost.ore},disciplineFor('forge')).ore;
 const mine=Math.max(0,ore-Math.max(0,data.ore-plan.reserve));
 const bars=left===1?'1 bar':left+' bars';
 const title=order?SKILLS[order.key].name+' · '+bars+' left':left+' Iron '+(left===1?'bar':'bars')+' · 1 slot';
 let detail='Smelts '+ore+' Ore'+(mine===ore?' from mining':mine?' ('+(ore-mine)+' held, '+mine+' to mine)':' from storage')+'. No Gold spent. You craft the gear.';
 let action=order?'stop':'start',label=order?'Stop order':'Start order';
 if(reason){
  const conflict=data.idleJobs.find(ironJobConflict);
  if(conflict){
   action='release';label='Stop '+SKILLS[conflict].name;
   detail='This job also uses Iron. Stop it to enable the order.';
   if(conflict==='mine'||conflict==='forge')detail='The order needs Mining and Smithing free.';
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
 const goal=data.craftGoal,conflict=data.idleJobs.find(ironJobConflict);
 button.onclick=()=>{
  if(goal!==data.craftGoal)return;
  const action=button.dataset.ironOrder;
  if(action==='away'||action==='slots'){
   const panel=$(action==='away'?'awayExpedition':'idleManager');
   if(action==='away')panel.open=true;
   panel.scrollIntoView({block:'center'});panel.querySelector('summary,button')?.focus({preventScroll:true});return;
  }
  if(action==='release'){
   const slot=data.idleJobs.indexOf(conflict);
   if(slot>=0&&!data.ironOrder){settleIdleTime();setIdleJob(slot,'');}
  }else if(action==='stop'){
   if(data.ironOrder)setIdleJob(data.ironOrder.slot,'');
  }else if(action==='start'&&startIronOrder(goal)){
   game.pendingIdleSkill='';idleSnapshot='';renderIdleJobs();refreshUI();
  }
  renderDisciplineDrawer();
 };
}
