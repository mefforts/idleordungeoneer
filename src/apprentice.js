// Before the permanent slot, one successful hand batch can teach one short
// shift. No ordinary job key is saved: older games cannot run it forever.
const APPRENTICE_SKILLS=['mine','forge','wood','fletch','ward','rune'];
function apprenticeSkill(key){
 if(!APPRENTICE_SKILLS.includes(key))return false;
 const s=SKILLS[key];
 return !!s&&!s.goldGain&&canUseSkill(key)&&Object.keys(s.cost||{}).every(k=>['ore','logs','bars','cloth','scraps'].includes(k));
}
function apprenticeLimit(key){return disciplineLevel(disciplineFor(key))>=2?8:4;}
function apprenticeStock(n){return Number.isSafeInteger(n)&&n>=0&&n<=1e12;}
function apprenticeCost(key,count){
 const base=Object.fromEntries(Object.entries(SKILLS[key].cost||{}).map(([k,n])=>[k,n*count]));
 return stationCost(base,disciplineFor(key));
}
function apprenticeOffer(key){
 if(idleSlotsUnlocked()||!apprenticeSkill(key)||!data.apprentice?.ready.includes(key)||data.apprentice.shift)return null;
 const sk=SKILLS[key],stock=data[sk.resource],yielded=skillYield(key);
 if(!apprenticeStock(stock))return null;
 const step=data.craftGoal&&preparationPlan()?.steps.find(s=>s.activity===key);
 let left=Math.min(apprenticeLimit(key),step?.batches??Infinity,Math.floor((1e12-stock)/yielded));
 // Approve only what is in storage now, including any earned conservation.
 // No inventory is held or prepaid. Each batch must still be affordable.
 while(left>0){
  const cost=apprenticeCost(key,left);
  if(Object.keys(cost).every(k=>apprenticeStock(data[k]))&&hasIngredients(cost))
   return {key,left,cost,goal:step?data.craftGoal:'',target:step?stock+step.amount:0};
  left--;
 }
 return null;
}
function syncApprentice(){
 const a=data.apprentice,s=a?.shift;
 if(!s)return null;
 const {key,cost}=s;
 if(!apprenticeSkill(key)||!Number.isFinite(data[SKILLS[key].xp])||data[SKILLS[key].xp]<=0||
    !expeditionStamp(s.through)||!Number.isSafeInteger(s.left)||s.left<1||s.left>apprenticeLimit(key)||
    !cost||typeof cost!=='object'||Array.isArray(cost)||data.idleJobs[0]||data.ironOrder||
    typeof s.goal!=='string'||s.goal.length>80||s.goal&&s.goal!==data.craftGoal||!apprenticeStock(s.target))return a.shift=null;
 const stock=data[SKILLS[key].resource],yielded=skillYield(key);
 if(!apprenticeStock(stock)||!apprenticeStock(stock+yielded))return a.shift=null;
 if(s.goal){
  s.left=Math.min(s.left,Math.ceil((s.target-stock)/yielded));
  if(s.left<=0)return a.shift=null;
 }
 const next=skillCost(key);
 if(Object.keys(cost).length!==Object.keys(next).length||!Object.entries(next).every(([k,n])=>
  apprenticeStock(cost[k])&&cost[k]<=SKILLS[key].cost[k]*8&&cost[k]>=n&&apprenticeStock(data[k])&&data[k]>=n))return a.shift=null;
 return s;
}
function normalizeApprentice(){
 const a=data.apprentice;if(a==null)return;
 if(a.version!==1||!Array.isArray(a.ready)){delete data.apprentice;return;}
 ensureJobs();
 const ready=idleSlotsUnlocked()?[]:APPRENTICE_SKILLS.filter(key=>a.ready.includes(key)&&apprenticeSkill(key)&&data[SKILLS[key].xp]>0);
 const shift=a.shift&&typeof a.shift==='object'&&!Array.isArray(a.shift)?a.shift:null;
 data.apprentice={version:1,ready,shift};
 if(!idleSlotsUnlocked()||shift)for(const key of APPRENTICE_SKILLS){
  if(idleSlotsUnlocked()&&key!==shift.key)continue;
  const timer=data.jobTimers[key];
  if(!Number.isFinite(timer)||timer<0||timer>=ACTIVE_INTERVAL[key]/BALANCE_CONFIG.production.idleRate)data.jobTimers[key]=0;
 }
 if(syncApprentice())shift.through=expeditionStamp(data.savedAt)||Date.now();
 if(!ready.length&&!data.apprentice.shift)delete data.apprentice;
}
function teachApprentice(key){
 const s=data.apprentice?.shift;
 if(s?.goal&&s.goal===data.craftGoal){
  const step=preparationPlan()?.steps.find(item=>item.activity===s.key);
  s.left=Math.min(s.left,step?.batches||0);
 }
 if(s)syncApprentice();
 if(idleSlotsUnlocked()||!apprenticeSkill(key))return;
 const a=data.apprentice??={version:1,ready:[],shift:null};
 // One earned lesson per activity. Holding cannot queue shifts or refill
 // one already running. A new shift always needs another explicit press.
 if(!a.ready.includes(key))a.ready.push(key);
}
function assignApprentice(key){
 if(game.restoringSave||idleSlotsUnlocked()||data.apprentice?.shift)return false;
 settleIdleTime();ensureJobs();
 const plan=apprenticeOffer(key);if(!plan)return false;
 const a=data.apprentice;
 a.shift={...plan,through:Math.max(game.lastJobsAt,expeditionStamp(data.savedAt))};
 if(!syncApprentice())return false;
 a.ready=a.ready.filter(k=>k!==key);
 if(!save()){a.shift=null;a.ready.push(key);return false;}
 idleSnapshot='';renderIdleJobs();refreshUI();return true;
}
function stopApprentice(){
 const s=data.apprentice?.shift;if(!s||game.restoringSave)return false;
 settleIdleTime();
 if(data.apprentice.shift===s)data.apprentice.shift=null;
 save();idleSnapshot='';renderIdleJobs();refreshUI();return true;
}

// The station, the activity card and the idle roster all describe the same
// commitment. Keep the combat field to the existing single status line.
function apprenticeStatus(s){
 return SKILLS[s.key].name+' · '+s.left+(s.left===1?' batch':' batches')+' left';
}
function idleSkillControl(key){
 const sk=SKILLS[key],shift=data.apprentice?.shift,slots=idleSlotsUnlocked();
 if(shift&&(slots<2||shift.key===key)){
  const active=shift.key===key,line=apprenticeStatus(shift);
  return {active,disabled:!active,label:active?'Stop':'Idle',line,
   hint:(active?'Stop apprentice work. ':'Stop the current shift in Skills first. ')+line};
 }
 if(slots||!apprenticeSkill(key)){
  const active=idleRoster().includes(key),locked=!canUseSkill(key);
  const hint=data.ironOrder?.key===key?'Stop Iron order':active?'Stop '+sk.name:locked?skillLockReason(key):slots?'Idle '+sk.name+' · 25% base active speed':'Clear Floor 1 for a permanent idle slot';
  return {active,label:'Idle',disabled:!slots||locked&&!active,hint};
 }
 const offer=apprenticeOffer(key);
 if(!offer){
  const earned=data.apprentice?.ready.includes(key);
  const verb={mine:'Mine',forge:'Smelt',wood:'Chop',ward:'Weave',fletch:'Fletch',rune:'Craft'}[key];
  const line=earned?hasIngredients(skillCost(key))?'Storage full':'Need more ingredients':
    verb+' once for '+apprenticeLimit(key)+' idle batches\nFull slot at Zone 1 · Floor 2';
  return {active:false,disabled:true,label:'Idle',line,hint:earned?line:'Finish one batch by hand to teach your apprentice. Clear Floor 1 for a permanent idle slot.'};
 }
 const remaining=offer.left*skillInterval(key,false)-(data.jobTimers[key]||0);
 const seconds=Math.max(1,Math.ceil(remaining/skillingTimeMultiplier()));
 const cost=Object.entries(offer.cost).filter(([,n])=>n).map(([k,n])=>n+' '+RESOURCE_LABEL[k]).join(' + ');
 const amount=offer.left*skillYield(key);
 const line=(cost?cost+' → ':'Apprentice · +')+amount+' '+RESOURCE_LABEL[sk.resource]+' · '+seconds+'s';
 return {active:false,disabled:false,label:'Idle ×'+offer.left,line,
  hint:'Start '+offer.left+(offer.left===1?' batch':' batches')+' of '+sk.name+'. '+line+'. Runs while you delve or are away. Clear Floor 1 for a permanent slot.'};
}
function refreshIdleControl(){
 const shift=data.apprentice?.shift,locked=!idleSlotsUnlocked();
 const control=SKILLS[game.scene]&&idleSkillControl(game.scene);
 const el=$('idleWarning'),show=locked||control&&shift;
 el.classList.toggle('hidden',!show);
 const warning=control?.line||(shift?apprenticeStatus(shift):'Full idle jobs at Zone 1 · Floor 2');
 if(el.textContent!==warning)el.textContent=warning;
 el.title=control?.hint||'Clear Floor 1 to assign an ongoing job. Auto delve is available during combat.';
 const bar=$('activeIdleButton');if(!bar||!control)return;
 const {active,disabled,label,hint}=control,html=uiIcon(active?'stop':'idle')+'<span>'+label+'</span>';
 if(bar.innerHTML!==html)bar.innerHTML=html;
 bar.disabled=disabled;bar.dataset.hint=hint;
 bar.classList.toggle('is-idling',active);bar.setAttribute('aria-pressed',String(active));bar.setAttribute('aria-label',hint);
}
