/* Earned discipline specializations. One focus per discipline; no baseline
   penalty and no new currency. The rates affect actual production and XP. */
const WORKSHOP_PATHS=Object.freeze({
 industry:{name:'Industry',description:'Faster idle and offline work',base:.12,advanced:.20},
 craft:{name:'Craft',description:'Faster hands-on work',base:.12,advanced:.20},
 study:{name:'Scholarship',description:'More discipline XP from all work',base:.15,advanced:.25}
});
const WORKSHOP_PATH_UNLOCK=5,WORKSHOP_PATH_ADVANCED=15;
let workshopPathExpanded='';
function workshopPathRank(group){
 const field=DISCIPLINES[group]?.xp;if(!field)return 0;
 const level=skillLevelAtXp(data[field]||0);
 return level>=WORKSHOP_PATH_ADVANCED?2:level>=WORKSHOP_PATH_UNLOCK?1:0;
}
function workshopPath(group){
 const id=data.workshopPaths?.[group];
 return workshopPathRank(group)>0&&Object.hasOwn(WORKSHOP_PATHS,id)?id:'';
}
function normalizeWorkshopPaths(){
 const old=data.workshopPaths;
 data.workshopPaths=Object.fromEntries(Object.keys(DISCIPLINES).map(group=>[group,old&&typeof old==='object'&&Object.hasOwn(WORKSHOP_PATHS,old[group])&&workshopPathRank(group)>0?old[group]:'']));
}
function workshopPathEffect(group,id=workshopPath(group)){
 const rank=workshopPathRank(group),def=WORKSHOP_PATHS[id];
 return rank&&def?(rank===2?def.advanced:def.base):0;
}
function workshopPathSpeed(key,active){
 const group=disciplineFor(key),id=workshopPath(group);
 return 1+((!active&&id==='industry'||active&&id==='craft')?workshopPathEffect(group,id):0);
}
function workshopPathTraining(group){
 return 1+(workshopPath(group)==='study'?workshopPathEffect(group,'study'):0);
}
function workshopPathSwitchCost(group,id){
 return workshopPath(group)&&workshopPath(group)!==id?(workshopPathRank(group)===2?75:25):0;
}
function chooseWorkshopPath(group,id){
 if(!Object.hasOwn(DISCIPLINES,group)||!Object.hasOwn(WORKSHOP_PATHS,id)||!workshopPathRank(group)||workshopPath(group)===id)return false;
 const cost=workshopPathSwitchCost(group,id);if(cost&&!hasIngredients({gold:cost}))return false;
 // Preserve fractional progress across changes to duration. Neither idle nor
 // active clocks can cash a nearly finished cycle twice by changing focus.
 const old=DISCIPLINES[group].actions.filter(key=>SKILLS[key]).map(key=>({key,idle:skillInterval(key,false),active:skillInterval(key,true)}));
 if(cost)spendIngredients({gold:cost});
 if(!data.workshopPaths||typeof data.workshopPaths!=='object')normalizeWorkshopPaths();
 data.workshopPaths[group]=id;
 for(const {key,idle,active} of old){
  if(Number.isFinite(data.jobTimers?.[key])){
   const fraction=Math.max(0,Math.min(1-1e-8,data.jobTimers[key]/idle));
   data.jobTimers[key]=fraction*skillInterval(key,false);
  }
  if(typeof game!=='undefined'&&Number.isFinite(game.activeClockMs)&&Number.isFinite(game.lastActiveAt?.[key])){
   const fraction=Math.max(0,Math.min(1-1e-8,(game.activeClockMs-game.lastActiveAt[key])/(active*1000)));
   game.lastActiveAt[key]=game.activeClockMs-fraction*skillInterval(key,true)*1000;
  }
 }
 data.miningTimer=data.jobTimers?.mine||0;data.forgeTimer=data.jobTimers?.forge||0;
 workshopPathExpanded=group;
 toast(DISCIPLINES[group].name+' · '+WORKSHOP_PATHS[id].name,workshopPathDescription(group,id));
 save();refreshUI();renderDisciplineDrawer();return true;
}
function workshopPathDescription(group,id){
 const def=WORKSHOP_PATHS[id],pct=Math.round(workshopPathEffect(group,id)*100);
 return '+'+pct+'% '+def.description.replace(/^Faster /,'').replace(/^More /,'').replace(/^[A-Z]/,m=>m.toLowerCase())+(id==='study'?'':' speed');
}
function installWorkshopPathPanel(host){
 if(!host||!Object.hasOwn(DISCIPLINES,workshopGroup))return;
 host.querySelector('.workshop-paths')?.remove();
 const group=workshopGroup,rank=workshopPathRank(group),active=workshopPath(group),section=document.createElement('details');
 section.className='workshop-paths';section.dataset.group=group;section.open=workshopPathExpanded===group;
 const status=active?WORKSHOP_PATHS[active].name:rank?'Choose a focus':'Level '+WORKSHOP_PATH_UNLOCK;
 section.innerHTML='<summary><span><b>Specialization</b><small>'+escapeHTML(status)+'</small></span><span class="workshop-path-chevron" aria-hidden="true">⌄</span></summary>'+
  (rank?'<p>One focus for '+escapeHTML(DISCIPLINES[group].name)+'. '+(rank===1?'Improves at level '+WORKSHOP_PATH_ADVANCED+'.':'Advanced specialization unlocked.')+'</p><div class="workshop-path-options">'+Object.entries(WORKSHOP_PATHS).map(([id,def])=>{
   const selected=active===id,cost=workshopPathSwitchCost(group,id);
   return '<button type="button" data-workshop-path="'+id+'" aria-pressed="'+selected+'" '+(selected||cost&&data.gold<cost?'disabled':'')+'><span><b>'+def.name+'</b><small>'+escapeHTML(workshopPathDescription(group,id))+'</small></span><em>'+(selected?'Selected':cost?cost+' gold':'Choose')+'</em></button>';
  }).join('')+'</div>':'<p>Reach level '+WORKSHOP_PATH_UNLOCK+' in '+escapeHTML(DISCIPLINES[group].name)+' to choose Industry, Craft, or Scholarship. Your current work rates are unchanged.</p>');
 // The panel lives immediately after the discipline/view navigation, not
 // above the player's primary idle assignment and resource controls.
 const view=host.querySelector('[data-workshop-view]')?.parentElement;
 if(view&&view.parentElement&&host.contains(view))view.after(section);else host.prepend(section);
 section.addEventListener('toggle',()=>{if(section.isConnected){if(section.open)workshopPathExpanded=group;else if(workshopPathExpanded===group)workshopPathExpanded='';}});
 section.querySelectorAll('[data-workshop-path]').forEach(b=>b.onclick=()=>chooseWorkshopPath(group,b.dataset.workshopPath));
}
