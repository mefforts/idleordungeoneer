/* Read-only recipe planning. All work and spending still use normal controls. */
function preparationActivity(resource){
 if(resource==='gold'&&canUseSkill('deepScavenge'))return 'deepScavenge';
 if(resource==='arrows'&&canUseSkill('mithrilFletch'))return 'mithrilFletch';
 if(resource==='runes'&&canUseSkill('verdantRune'))return 'verdantRune';
 if(resource==='gold')return canUseSkill('ancientScavenge')?'ancientScavenge':'scavenge';
 if(resource==='arrows'&&canUseSkill('steelFletch'))return 'steelFletch';
 if(resource==='runes'&&canUseSkill('greaterRune'))return 'greaterRune';
 return RESOURCE_SOURCE[resource];
}
function preparationRequirements(action){
 const [type,id]=String(action||'').split(':'),requirements=[];
 if(type==='promotion'&&STYLE_DEFS[id]){
  const p=promotionDetails(id);requirements.push({label:equipmentTierGate(p.tier),ready:equipmentTierUnlocked(p.tier),action:'delve',tier:p.tier});
  if(p.rank)requirements.push({label:TIER_LIMITS[p.tier-1].name+' refinement '+data.styles[id].weapon+' / '+p.rank,ready:data.styles[id].weapon>=p.rank,group:STYLE_DEFS[id].group,action:'refine'});
  requirements.push({label:DISCIPLINES[STYLE_DEFS[id].group].name+' '+weaponCraftLevel(STYLE_DEFS[id].weapon)+' / '+p.level,ready:weaponCraftLevel(STYLE_DEFS[id].weapon)>=p.level,group:STYLE_DEFS[id].group,action:'train'});
 }else if(type==='weapon'&&WEAPON_TYPES[id])requirements.push({label:DISCIPLINES[STYLE_DEFS[styleForWeapon(id)].group].name+' '+weaponCraftLevel(id)+' / '+WEAPON_LEVELS[id],ready:weaponCraftLevel(id)>=WEAPON_LEVELS[id],group:STYLE_DEFS[styleForWeapon(id)].group,action:'train'});
 else if(type==='armor'&&ARMOR_SETS[id]){const a=ARMOR_SETS[id];if(a.tier>1)requirements.push({label:equipmentTierGate(a.tier),ready:equipmentTierUnlocked(a.tier),action:'delve',tier:a.tier});requirements.push({label:DISCIPLINES[a.group].name+' '+levelRange(data[DISCIPLINES[a.group].xp]||0).lvl+' / '+a.level,ready:levelRange(data[DISCIPLINES[a.group].xp]||0).lvl>=a.level,group:a.group,action:'train'});}
 return requirements;
}
function preparationPlan(action=data.craftGoal,ammoRecipe=''){
 const goal=goalDetails(action);if(!goal||goal.done)return null;
 // A newly unlocked recipe can still need an ingredient from another
 // discipline. Try lower tiers with the same stock, credits and target.
 if(!ammoRecipe&&typeof action==='string'&&action.startsWith('ammo:')){
  const choices=action.startsWith('ammo:arrows:')?['mithrilFletch','steelFletch','fletch']:['verdantRune','greaterRune','rune'];
  for(const key of choices){
   if(!canUseSkill(key))continue;
   const plan=preparationPlan(action,key);
   if(plan&&!plan.tooLarge&&!plan.steps.some(step=>step.blocked))return plan;
  }
 }
 const stock=Object.fromEntries(Object.keys(RESOURCE_LABEL).map(key=>[key,Math.max(0,Number(data[key])||0)])),credits=JSON.parse(JSON.stringify(data.stationCredits||{})),steps=[],byActivity=new Map();let cycles=0;
 function costAt(base,group){const rate=stationRank(group)*.02,credit=credits[group]||{};return Object.fromEntries(Object.entries(base||{}).filter(([,n])=>n>0).map(([key,n])=>[key,key==='gold'?n:n-Math.min(n,Math.floor((credit[key]||0)+n*rate+1e-8))]));}
 function recipe(base,group,depth){
  if(depth>12)throw Error('Recipe dependency cycle');let cost;
  // A later ingredient can consume an earlier one (e.g. willow → cloth).
  // Recheck the whole recipe before reserving anything for this craft.
  for(let pass=0;pass<20;pass++){
   cost=costAt(base,group);for(const [key,n]of Object.entries(cost).sort(([a],[b])=>(a==='gold'?-1:b==='gold'?1:0)))ensure(key,n,depth+1);
   cost=costAt(base,group);if(Object.entries(cost).every(([key,n])=>(stock[key]||0)>=n))break;
  }
  const credit=credits[group]||(credits[group]={}),rate=stationRank(group)*.02;
  for(const [key,n]of Object.entries(cost)){stock[key]-=n;if(key!=='gold')credit[key]=Math.max(0,Number(((credit[key]||0)+(base[key]||0)*rate-((base[key]||0)-n)).toFixed(8)));}
 }
 function ensure(resource,amount,depth){
  if((stock[resource]||0)>=amount)return;
  const activity=ammoRecipe&&SKILLS[ammoRecipe].resource===resource?ammoRecipe:preparationActivity(resource),skill=SKILLS[activity];
  if(!skill&&activity!=='prospect'){if(!byActivity.has(resource)){const step={activity:null,resource,amount:amount-(stock[resource]||0),blocked:true};steps.push(step);byActivity.set(resource,step);}stock[resource]=amount;return;}
  const outputResource=activity==='prospect'?'opals':skill.resource,yieldAmount=activity==='prospect'?1:skillYield(activity),perGold=activity==='prospect'?0:skillGoldYield(activity);
  while((stock[resource]||0)<amount){
   if(++cycles>10000)throw Error('Recipe plan is too large');
   recipe(activity==='prospect'?{scraps:12}:skill.cost||{},activity==='prospect'?'scavenging':disciplineFor(activity),depth);
   stock[outputResource]=(stock[outputResource]||0)+yieldAmount;if(perGold)stock.gold=(stock.gold||0)+perGold;
   let step=byActivity.get(activity);if(!step){step={activity,resource:outputResource,batches:0,amount:0,gold:0,blocked:activity!=='prospect'&&!canUseSkill(activity)};steps.push(step);byActivity.set(activity,step);}
   step.batches++;step.amount+=yieldAmount;step.gold+=perGold;
  }
 }
 try{
  const [type,id]=String(action).split(':');
  if(type==='promotion'&&STYLE_DEFS[id]){
   for(let rank=data.styles[id].weapon;rank<promotionDetails(id).rank;rank++)recipe(styleUpgradeBase(id,'weapon',rank),STYLE_DEFS[id].group,0);
   recipe(promotionDetails(id).cost,STYLE_DEFS[id].group,0);
  }else if(type==='ammo')ensure(id,goal.target,0);
  else recipe(goal.baseCost||goal.cost,goal.group,0);
 }catch(_){return {goal,steps:[],requirements:preparationRequirements(action),tooLarge:true};}
 // A partly stocked recipe can simulate its first craft before discovering
 // the rest of its ingredients. Keep each input ahead of the combined batch
 // so two ore do not send the player to Smithing with seven mining batches left.
 const ordered=[],seen=new Set();
 function include(step){
  if(!step||seen.has(step))return;
  seen.add(step);
  const cost=step.activity==='prospect'?{scraps:12}:SKILLS[step.activity]?.cost;
  for(const key of Object.keys(cost||{}))include(byActivity.get(preparationActivity(key)||key));
  ordered.push(step);
 }
 steps.forEach(include);
 return {goal,steps:ordered,requirements:preparationRequirements(action)};
}
function preparationNext(plan){
 if(!plan)return null;const missing=plan.requirements.find(r=>!r.ready);
 if(missing?.action==='delve')return {kind:'delve',label:missing.tier===3?'Complete Zone 3':'Reach Zone 2',...missing};
 if(missing?.action==='train'){
  const step=plan.steps.find(s=>s.activity&&s.activity!=='prospect'&&disciplineFor(s.activity)===missing.group&&!s.blocked),activity=step?.activity||trainingActivity(missing.group);
  return {kind:'activity',activity,label:'Train '+DISCIPLINES[missing.group].name};
 }
 const blocked=plan.steps.find(s=>s.blocked&&s.activity&&SKILLS[s.activity]);if(blocked){const tier=SKILLS[blocked.activity].tier||1;if(!equipmentTierUnlocked(tier))return {kind:'delve',label:tier===3?'Complete Zone 3':'Reach Zone 2'};const group=disciplineFor(blocked.activity),activity=trainingActivity(group);return {kind:'activity',activity,label:'Train '+DISCIPLINES[group].name+' to '+((tier-1)*10)};}
 if(plan.steps[0]){const step=plan.steps[0];return {kind:step.activity==='prospect'?'prospect':step.activity?'activity':'resource',activity:step.activity,resource:step.resource,label:step.activity==='prospect'?'Prospect opals':step.activity?SKILLS[step.activity].name:'Earn '+RESOURCE_LABEL[step.resource]};}
 if(missing?.action==='refine')return {kind:'bench',group:missing.group,label:'Refine weapon'};
 return {kind:'bench',group:plan.goal.group,view:plan.goal.view,label:'Return to '+plan.goal.name};
}
function installTrackedPreparation(){
 // Keep the recipe, step and unlock warning in flow together. They cannot
 // compete for the same fixed spot when the name or requirements wrap.
 const route=document.createElement('div');route.className='tracked-route';
 $('idleWarning').before(route);route.append($('trackedRecipe'));
 route.insertAdjacentHTML('beforeend','<button type="button" id="trackedNextStep" class="tracked-next-step hidden"></button>');
 // Tracking rebuilds the drawer while retaining its scroll position. Bring
 // the new action into view, including when the choice was near the bottom.
 $('gameDrawer').addEventListener('click',event=>{
  if(event.target.closest('[data-hide-smith-plans]')){
   data.firstSmithPlansHidden=true;save();renderDisciplineDrawer();
   $('consolidatedSkills').querySelector('[data-style-upgrade="melee:weapon"]')?.focus({preventScroll:true});return;
  }
  const id=event.target.closest('[data-track-goal]')?.dataset.trackGoal;
  if(!id||data.craftGoal!==id||drawerKind!=='skills')return;
  const next=$('consolidatedSkills').querySelector('[data-preparation-next]');
  next?.scrollIntoView({block:'center'});next?.focus({preventScroll:true});
 });
}
function refreshTrackedStep(goal,combat){
 const button=$('trackedNextStep');if(!button)return;
 const plan=goal&&!combat&&!drawerKind?preparationPlan():null,next=preparationNext(plan);
 button.classList.toggle('hidden',!next);
 if(!next)return;
 const step=plan.steps[0],batch=next.kind==='activity'&&step?.activity===next.activity&&step.batches;
 const here=batch&&next.activity===game.scene;
 let label=next.label;
 if(batch){
  label=(here?'':'Go to ')+SKILLS[next.activity].name+' · '+batch+(batch===1?' batch':' batches')+(here?' left':'');
 }else if(next.kind==='bench'&&!plan.steps.length&&plan.requirements.every(r=>r.ready)){
  label=data.craftGoal.endsWith(':weapon')?'Return to refinement':'Return to recipe';
 }
 button.classList.toggle('work-here',!!here);
 if(button.textContent!==label)button.textContent=label;
 if(here)button.setAttribute('aria-label','Work one batch. '+label);
 else button.removeAttribute('aria-label');
 // An in-place tap is a normal single work input. Continuous work stays
 // on the existing Hold control with the same cost and cooldown.
 button.onclick=()=>here?activeSkillCanAdvance(next.activity)&&activeSkill(next.activity):openPreparationStep();
}
function showTrackedRecipe(action){
 const pin=[...$('consolidatedSkills').querySelectorAll('[data-track-goal]')].find(b=>b.dataset.trackGoal===action&&!b.closest('.preparation-plan'));
 const row=pin?.closest('article');
 if(row){
  row.scrollIntoView({block:'center'});
  (row.querySelector('.recipe-actions button:enabled:not(.track-button),.armor-set-actions button:enabled:not(.track-button)')||pin).focus({preventScroll:true});
 }
}
function openPreparationStep(action=data.craftGoal){
 const plan=preparationPlan(action),next=preparationNext(plan);if(!next)return false;
 if(next.kind==='activity'){if(canUseSkill(next.activity))enterActivity(next.activity);else{openWorkshop(disciplineFor(next.activity),'gather');toast('Activity locked',skillLockReason(next.activity));}}
 else if(next.kind==='prospect')openWorkshop('scavenging','refine');
 else if(next.kind==='delve'){closeDrawer();setScene('combat',true);}
 else if(next.kind==='resource')goToSource(next.resource);
 else {openWorkshop(next.group,next.view||'equipment');showTrackedRecipe(action);}
 return true;
}
function preparationHtml(){
 const plan=preparationPlan();if(!plan)return '';const next=preparationNext(plan),[type,id]=String(data.craftGoal).split(':');
 return '<section class="preparation-plan" aria-label="Tracked preparation"><div class="preparation-title"><b>'+escapeHTML(plan.goal.name)+'</b>'+trackRecipeButton(data.craftGoal,plan.goal.name)+'</div>'+(plan.requirements.length?'<ul class="preparation-requirements">'+plan.requirements.map(r=>'<li class="'+(r.ready?'ready':'')+'">'+uiIcon(r.ready?'check':'lock')+escapeHTML(r.label)+'</li>').join('')+'</ul>':'')+(type==='promotion'?'<p>Route includes any required refinements and promotion. Armor is crafted separately.</p>':'')+'<button type="button" class="preparation-next" data-preparation-next data-focus-key="preparation-next">'+uiIcon('arrow')+'Next: '+escapeHTML(next.label)+'</button>'+ironOrderHtml()+(plan.tooLarge?'<p>Open the source to prepare this large batch.</p>':plan.steps.length?'<details id="preparationRoute"><summary>'+plan.steps.length+' preparation '+(plan.steps.length===1?'step':'steps')+'</summary><ol>'+plan.steps.map(step=>'<li><span>'+escapeHTML(step.activity==='prospect'?'Prospect opals':step.activity?SKILLS[step.activity].name:step.resource==='zoneMaterials'?'Find Zone materials':'Defeat guardians')+'</span><small>'+(step.batches?step.batches+' '+(step.batches===1?'batch':'batches')+' · ':'')+'+'+uiCompact(step.amount)+' '+escapeHTML(RESOURCE_LABEL[step.resource])+(step.gold?' · +'+uiCompact(step.gold)+' Gold':'')+(step.blocked?' · '+escapeHTML(step.activity?skillLockReason(step.activity):'Delve to earn'):'')+'</small></li>').join('')+'</ol></details>':'<p>Materials ready.</p>')+'</section>';
}
function trackedAmmoTarget(resource){
 const prior=String(data.craftGoal||'').split(':');
 if(prior.length===3&&prior[0]==='ammo'&&prior[1]===resource){
  const count=Number(prior[2]);
  if(Number.isSafeInteger(count)&&count>0&&count<=100000&&count>data[resource])return count;
 }
 return AMMUNITION_TARGET;
}
function ammunitionOrderConflict(resource){
 // Previewing supplies must not cancel a running job bound to another goal.
 const order=data.ironOrder?.goal||data.apprentice?.shift?.goal;
 return !!order&&!String(order).startsWith('ammo:'+resource+':');
}
function trackAmmunition(resource=ammunitionResource(),seconds){
 if(!['arrows','runes'].includes(resource))return false;
 const count=seconds===undefined?trackedAmmoTarget(resource):Math.max(1,Math.min(100000,Math.ceil(seconds/AMMUNITION_SECONDS)));
 if(!Number.isSafeInteger(count))return false;
 if((data[resource]||0)<count&&!ammunitionOrderConflict(resource)){data.craftGoal='ammo:'+resource+':'+count;save();}
 openWorkshop(resource==='arrows'?'woodworking':'warding','refine');$('gameDrawer').scrollTop=0;return true;
}
function trackNextRefinement(style){
 if(!STYLE_DEFS[style]||data.styles[style].weapon>=styleUpgradeCap(style,'weapon'))return false;
 data.craftGoal='upgrade:'+style+':weapon';save();openPreparationStep();if(drawerKind)$('gameDrawer').scrollTop=0;return true;
}
function ammunitionSupplyHtml(resource=ammunitionResource()){
 if(!resource)return '';const total=(data[resource]||0)*AMMUNITION_SECONDS+ammunitionCharge(resource),style=resource==='arrows'?'ranged':'magic';
 const target=trackedAmmoTarget(resource),ready=(data[resource]||0)>=target;
 const action=ready||ammunitionOrderConflict(resource)?'View supplies':target===AMMUNITION_TARGET?'Prepare 8 minutes of '+resource:'View tracked '+resource+' · '+target;
 return '<aside class="ammunition-supply"><b>'+(basicShotOnly(resource)?'Basic shots · '+basicShotLabel():uiCompact(total)+'s at full power')+'</b><span>Each '+(resource==='arrows'?'arrow':'rune')+' supplies 10 firing seconds. Empty weapons keep firing at '+basicShotLabel()+'.</span><button type="button" data-prepare-ammo="'+resource+'">'+action+uiIcon('arrow')+'</button>'+(data.unlockedWeapons.some(id=>styleForWeapon(id)===style)&&data.styles[style].weapon<styleUpgradeCap(style,'weapon')?'<button type="button" data-prepare-refinement="'+style+'">Prepare next refinement'+uiIcon('arrow')+'</button>':'')+'</aside>';
}
function weaponRole(id){return {bow:'Long range · '+basicShotLabel()+' without arrows',staff:'Ranged splash · '+basicShotLabel()+' without runes',polearm:'Long melee reach · 3 base sweep targets',greatsword:'Wide cleave · 4 base sweep targets',shield:'Close range · '+Math.round(100*(1-SHIELD_DAMAGE_SCALE))+'% damage reduction',sword:'Close-range single target'}[id]||'';}
function combatTipAlpha(owner,key,slot='default'){
 const now=game.tipClock||0,reminders=owner.tipReminders||(owner.tipReminders={});if(!reminders[slot]||reminders[slot].key!==key)reminders[slot]={key,start:now};
 const phase=(now-reminders[slot].start)%9;
 if(reducedMotion())return phase<3.2?1:0;
 return phase<.35?phase/.35:phase<2.5?1:phase<3.3?(3.3-phase)/.8:0;
}
function encounterTip(label,x,y,color,size,owner,key=label,slot='default'){ctx.save();ctx.globalAlpha*=combatTipAlpha(owner,key,slot);encounterLabel(label,x,y,color,size);ctx.restore();}

// A first-time suggestion only. Tracking and work still use the ordinary
// planner, Hold button, station credits and paid refinement action.
function firstRefinementAvailable(){
 return !data.firstRefinementDismissed&&!data.firstWeaponCrafted&&!data.craftGoal&&
  !data.styles[combatStyle()].weapon&&styleTier(combatStyle())===1;
}
// Reuse the existing hint only in ordinary combat. Work scenes already have
// a tracked route, and finishing an order alone may not cover the whole cost.
function trackedUpgradeReview(){
 const action=data.craftGoal;
 if(typeof action!=='string'||!action||action.length>80||game.scene!=='combat'||game.status!=='running'||
    game.autoInterlude||game.boss?.hp>0||activeDelveVow()||drawerKind||game.customizing||tourIndex>=0||
    !$('overlay').classList.contains('hidden'))return null;
 const parts=action.split(':'),[type,id,kind]=parts;
 let title,step='craft',style='';
 if(type==='upgrade'){
  if(parts.length!==3||!Object.hasOwn(STYLE_DEFS,id)||!['weapon','armor','speed','reach','enchant'].includes(kind))return null;
  style=id;
  const rank=data.styles[id][kind]+1,tier=kind==='armor'?ownedArmorTier(id):styleTier(id);
  const item=id==='melee'&&data.weaponType==='sword'?'Sword':STYLE_DEFS[id].name;
  title=({weapon:item,armor:'Armor',speed:'Speed',reach:'Reach',enchant:'Enchant'})[kind]+' +'+rank;
  step=tier+'.'+rank;
 }else if(parts.length===2&&type==='weapon'&&Object.hasOwn(WEAPON_TYPES,id)&&id!=='sword')title=WEAPON_BASE_NAMES[id];
 else if(parts.length===2&&type==='armor'&&Object.hasOwn(ARMOR_SETS,id))title=STYLE_DEFS[ARMOR_SETS[id].style].name+' armor';
 else return null;
 if(data.dismissedUpgradeReviews?.[action]===step||goalRequirement(action))return null;
 const goal=goalDetails(action);if(!goal||goal.done||!hasIngredients(goal.cost))return null;
 return {action,title,style,step,group:goal.group,name:goal.name};
}
function handleTrackedReview(dismiss=false){
 const token=$('firstWeaponHint').dataset.review;
 if(!token)return false;
 const offer=trackedUpgradeReview();
 // Combat rewards, spending or a tap in a different drawer may have changed
 // the recipe since the last HUD refresh. Never redirect a stale tap.
 if(!offer||token!==offer.action+'@'+offer.step){refreshFirstRefinement();return true;}
 if(dismiss){
  const old=data.dismissedUpgradeReviews;
  data.dismissedUpgradeReviews={...(old&&typeof old==='object'&&!Array.isArray(old)?old:{}),[offer.action]:offer.step};
  save();refreshFirstRefinement();
 }else{
  if(offer.style)styleBench=offer.style;
  openWorkshop(offer.group,'equipment');showTrackedRecipe(offer.action);
 }
 return true;
}
function refreshFirstRefinement(){
 const hint=$('firstWeaponHint'),row=$('firstRefinementHint');
 const offer=trackedUpgradeReview(),dismiss=$('dismissFirstRefinement');
 if(offer){
  const token=offer.action+'@'+offer.step;
  if(hint.dataset.review!==token||hint.firstElementChild?.textContent!==offer.title){
   hint.dataset.review=token;hint.setAttribute('aria-label','Review '+offer.name+'. Ready to craft. No materials spent on review.');
   hint.innerHTML='<b>'+escapeHTML(offer.title)+'</b><span>Ready · Review ›</span>';
   dismiss.setAttribute('aria-label','Dismiss this upgrade reminder');
  }
  row.classList.remove('hidden');hint.classList.remove('hidden');return;
 }
 if(hint.dataset.review){delete hint.dataset.review;dismiss.setAttribute('aria-label','Dismiss the first weapon tip');}
 const show=['combat','mine','forge'].includes(game.scene)&&firstRefinementAvailable();
 row.classList.toggle('hidden',!show);hint.classList.toggle('hidden',!show);if(!show)return;
 const id=data.weaponType,style=combatStyle(),cost=styleUpgradeCost(style,'weapon');
 const current=weaponDps(id,{equipmentOnly:true}).toFixed(1),next=weaponDps(id,{equipmentOnly:true,next:true}).toFixed(1);
 const name=id==='sword'?'Sword':WEAPON_BASE_NAMES[id],bars=Math.min(cost.bars||0,data.bars||0);
 const progress=hasIngredients(cost)?'Ready':bars<cost.bars?bars+'/'+cost.bars+' bars':'Need '+(cost.gold-data.gold)+'g';
 const title=name+' +1 · '+progress,damage=current+' → '+next+' DPS';
 const label='Open Skills for '+title+'. Equipment damage '+damage+'. Costs '+cost.bars+' iron bars and '+cost.gold+' gold.';
 if(hint.getAttribute('aria-label')!==label){
  hint.setAttribute('aria-label',label);
  hint.innerHTML='<b>'+escapeHTML(title)+'</b><span>'+damage+' ›</span>';
 }
}
function firstRefinementRoute(action){
 if(!action.endsWith(':weapon'))return '';
 const style=combatStyle();
 if(action!=='upgrade:'+style+':weapon'||!firstRefinementAvailable())return '';
 const plan=preparationPlan(action);
 if(!plan?.steps.length||plan.steps.some(s=>s.blocked||!SKILLS[s.activity]))return '';
 // Each fresh activity produces its first batch on press. Temporary buffs and
 // perfect Strikes can beat this baseline. The route is never auto-worked.
 const speed=skillingTimeMultiplier(),cost=plan.goal.cost;
 const verbs={mine:'Mine',forge:'Smith',scavenge:'Scavenge'};
 const route=plan.steps.map(s=>(verbs[s.activity]||SKILLS[s.activity].name)+' ×'+s.batches).join(' → ');
 let duration=0;
 for(const {activity,batches} of plan.steps){
  const interval=skillInterval(activity),last=game.lastActiveAt?.[activity];
  const cooldown=last===undefined?0:Math.max(0,interval-(game.activeClockMs-last)/1000-duration);
  duration+=cooldown+(batches-1)*interval;
 }
 const seconds=Math.round(duration/speed);
 const price=cost.bars+' bars + '+cost.gold+' Gold';
 const detail=route+(seconds?' · ~'+seconds+'s hold':'');
 return '<button type="button" class="first-refinement-route" data-prepare-refinement="'+style+'" data-focus-key="first-refinement" aria-label="'+escapeHTML('Track +1 and open '+SKILLS[plan.steps[0].activity].name+'. '+detail+'. Upgrade costs '+price+'.')+'"><b>Track +1</b><span>'+price+'</span><small>'+escapeHTML(detail)+'</small>'+uiIcon('arrow')+'</button>';
}

// Once the Iron sword reaches +1, show what each normal recipe would do.
// The ordinary tracking handler owns selection and navigation. These rows
// never call a crafting, equipping, spending or work action.
function firstSmithPlans(style){
 const melee=data.styles.melee;
 if(style!=='melee'||data.weaponType!=='sword'||data.craftGoal||data.firstSmithPlansHidden||
    styleTier(style)!==1||melee.weapon!==1||melee.speed||data.unlockedWeapons.includes('shield'))return '';
 const speed=BALANCE_CONFIG.equipment.speedPerRank*100,reduction=Math.round(100*(1-SHIELD_DAMAGE_SCALE));
 const row=(action,art,title,dps,benefit)=>{
  const cost=goalDetails(action).cost;
  const text=Object.entries(cost).filter(([k])=>k!=='zoneMaterials').map(([k,n])=>n+' '+(k==='bars'?(n===1?'bar':'bars'):RESOURCE_LABEL[k])).join(' + ');
  const zone=cost.zoneMaterials,gate=goalRequirement(action);
  const detail=(zone?'Zone material '+Math.min(zone,data.zoneMaterials)+'/'+zone:benefit)+(gate?' · '+gate:'');
  const label=title+' · '+dps.toFixed(1)+' DPS';
  return '<button type="button" data-track-goal="'+action+'" data-focus-key="smith-plan-'+action+'" aria-label="'+escapeHTML('Track '+label+'. '+detail+'. '+text)+'">'+artHTML(art)+'<b>'+escapeHTML(label)+'</b><span>'+escapeHTML(detail)+'</span><small>'+escapeHTML(text)+'</small><strong>Track '+uiIcon('chevron')+'</strong></button>';
 };
 return '<section class="smith-plans" aria-label="Next melee upgrade"><div><b>What to forge next</b><button type="button" data-hide-smith-plans aria-label="Hide upgrade suggestions">Hide</button></div>'+
  '<p>Your +1 carries over to Sword &amp; Shield.</p>'+
  row('upgrade:melee:speed','style-melee-speed','Quick strikes',zoneCombatProfile('sword',{speed:styleStats(style).speedPercent+speed}).dps,'+'+Number(speed.toFixed(2))+'% attack speed')+
  row('weapon:shield',weaponArt('shield'),'Shield',weaponDps('shield'),reduction+'% less damage taken while equipped')+
  row('upgrade:melee:weapon',weaponArt('sword'),'Sword +'+(melee.weapon+1),weaponDps('sword',{next:true}),'Stronger hits')+'</section>';
}
