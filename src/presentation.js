/* Player-facing presentation. Rules and progression remain in their systems. */
const UI_GLYPHS={
 search:'M10.5 3a7.5 7.5 0 1 0 0 15a7.5 7.5 0 0 0 0-15Zm5.3 12.8L21 21',
 arrow:'M5 12h14m-6-6 6 6-6 6',back:'M19 12H5m6-6-6 6 6 6',chevron:'m9 5 7 7-7 7',close:'m6 6 12 12M18 6 6 18',check:'m5 12 4 4L19 6',
 book:'M4 4h6l2 2 2-2h6v15h-6l-2 2-2-2H4V4Zm8 2v15',info:'M12 10v7m0-11v1',lock:'M7 10V7a5 5 0 0 1 10 0v3M5 10h14v11H5V10Zm7 4v3',
 idle:'M12 4a8 8 0 1 1-8 8 8 8 0 0 1 8-8Zm0 3v5l3 2',stop:'M7 7h10v10H7z',play:'m8 5 11 7-11 7V5Z',track:'M7 3h10v18l-5-4-5 4V3Z',
 grid:'M4 4h6v6H4V4Zm10 0h6v6h-6V4ZM4 14h6v6H4v-6Zm10 0h6v6h-6v-6Z',craft:'m4 5 8 3 8-3-2 7-5 2v4h5v2H6v-2h5v-4l-5-2-2-7Z',
 heart:'M12 20 4 12C-1 5 7 1 12 7c5-6 13-2 8 5l-8 8Z',shield:'m12 3 8 3-1 8-7 7-7-7-1-8 8-3Z',speed:'m13 3-8 11h6l-1 7 9-12h-6l1-6Z',
 reach:'M4 12h16m-4-4 4 4-4 4M8 8l-4 4 4 4',sword:'m4 20 4-4m-3-3 6 6m-2-5L19 4l1 1-1 4-9 8',bag:'M8 3h8l-2 5 6 6c4 8-20 8-16 0l6-6-2-5Zm2 5h4',
 plus:'M12 5v14M5 12h14',minus:'M5 12h14',up:'m6 14 6-6 6 6',down:'m6 10 6 6 6-6',settings:'M5 6h14M5 12h14M5 18h14M9 3v6m6 0v6m-5 0v6',
 spark:'m12 3 3 6 6 3-6 3-3 6-3-6-6-3 6-3 3-6Z',xp:'m12 3 8 6-3 11H7L4 9l8-6Z',move:'M12 3v18M3 12h18m-12-6 3-3 3 3m-6 12 3 3 3-3M6 9l-3 3 3 3m12-6 3 3-3 3',
 export:'M12 3v12m-5-5 5 5 5-5M4 15v6h16v-6',import:'M12 15V3m-5 5 5-5 5 5M4 15v6h16v-6',eye:'M2 12Q12 0 22 12 12 24 2 12Zm10-3a3 3 0 1 0 0 6 3 3 0 0 0 0-6Z'
};
let presentationInstalled=false,equipmentTab='weapons',uiTooltipTimer=0;
const presentationResourceImages=new Map();
function uiIcon(name,cls=''){return '<svg class="ui-glyph '+cls+'" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="'+(UI_GLYPHS[name]||UI_GLYPHS.info)+'" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>';}
function uiButton(icon,label,attrs='',cls=''){return '<button type="button" class="icon-action '+cls+'" aria-label="'+escapeHTML(label)+'" data-hint="'+escapeHTML(label)+'" '+attrs+'>'+uiIcon(icon)+'</button>';}
function codexLink(id,label='Read in Codex'){return uiButton('book',label,'data-codex-entry="'+id+'" data-focus-key="book-'+id+'"','codex-link');}
function uiSection(title,content='',extra=''){return '<div class="compact-section-title"><h3>'+title+'</h3>'+extra+'</div>'+content;}
function uiCompact(value){return formatCompact(Math.max(0,Number(value)||0));}
function skillShortName(key){return {mine:'Iron',forge:'Iron bars',silverMine:'Silver',silverSmelt:'Silver bars',wood:'Oak',fletch:'Arrows',ward:'Warded cloth',rune:'Runes',scavenge:'Relic fragments',polish:'Opal',coal:'Coal',steelSmelt:'Steel bars',willow:'Willow',steelFletch:'Steel arrows',ancientScavenge:'Ancient salvage',cleanAncient:'Ancient fragments',aetherWeave:'Runic cloth',greaterRune:'Greater runes',garnetSearch:'Garnet',garnetCut:'Cut garnet'}[key]||SKILLS[key].name;}
function materialChip(k,v,context=''){
 const held=Math.floor(data[k]||0),enough=held>=v,label=RESOURCE_LABEL[k]||k,help=label+' · '+format(held)+' / '+format(v)+(enough?'':' · '+format(v-held)+' needed')+(k==='zoneMaterials'?' · Any combination of Verdant Seeds, Ember Cores, Grave Dust or Rift Shards. Earlier Zone materials are spent first.':'');
 return '<button type="button" class="cost-chip '+(enough?'enough':'short')+'" data-source="'+k+'" data-focus-key="cost-'+context+'-'+k+'" aria-label="'+escapeHTML(help)+'" data-hint="'+escapeHTML(help)+'">'+artHTML(RESOURCE_ART[k]||'relic')+'<span class="cost-name sr-only">'+label+'</span><span class="cost-amount">'+uiCompact(held)+'<i>/</i>'+uiCompact(v)+'</span>'+(enough?'':'<span class="cost-shortfall" aria-hidden="true">−</span>')+'</button>';
}
function materialCosts(cost,context=''){return '<div class="material-chips">'+Object.entries(cost||{}).filter(([,n])=>n>0).map(([k,n])=>materialChip(k,n,context)).join('')+'</div>';}
function trackRecipeButton(goal,name){return '<button type="button" class="icon-action track-button '+(data.craftGoal===goal?'is-tracked':'')+'" data-track-goal="'+goal+'" data-focus-key="track-'+goal+'" aria-pressed="'+(data.craftGoal===goal)+'" aria-label="'+escapeHTML((data.craftGoal===goal?'Untrack ':'Track ')+name)+'" data-hint="'+(data.craftGoal===goal?'Untrack recipe':'Track recipe')+'">'+uiIcon('track')+'</button>';}
function goalRequirement(action){
 const [type,id,kind]=String(action||'').split(':');
 if(type==='armor'&&ARMOR_SETS[id]){const a=ARMOR_SETS[id];if(!equipmentTierUnlocked(a.tier))return equipmentTierGate(a.tier);if(levelRange(data[DISCIPLINES[a.group].xp]||0).lvl<a.level)return DISCIPLINES[a.group].name+' '+a.level;}
 if(type==='weapon'&&WEAPON_TYPES[id]&&weaponCraftLevel(id)<WEAPON_LEVELS[id])return DISCIPLINES[STYLE_DEFS[styleForWeapon(id)].group].name+' '+WEAPON_LEVELS[id];
 if(type==='promotion'&&STYLE_DEFS[id]){const p=promotionDetails(id);if(!equipmentTierUnlocked(p.tier))return equipmentTierGate(p.tier);if(data.styles[id].weapon<p.rank)return 'Refinement '+p.rank;if(weaponCraftLevel(STYLE_DEFS[id].weapon)<p.level)return 'Crafting '+p.level;}
 if(type==='upgrade'&&STYLE_DEFS[id]){if(data.styles[id][kind]>=styleUpgradeCap(id,kind))return 'Max';if(kind==='armor'&&!data.ownedArmor.some(k=>ARMOR_SETS[k]?.style===id))return 'Craft armor';}
 return '';
}
function idleButtonHtml(key,label='Idle'){
 const {active,disabled,hint:reason,label:text,ongoing}=idleSkillControl(key);
 const cycle=ongoing?'<small class="gathering-cycle">Ongoing · '+gatheringCycle(key,false)+'</small>':'';
 return '<button type="button" class="idle-action '+(active?'is-idling':'')+'" data-idle-skill="'+key+'" data-focus-key="idle-'+(label==='Idle'?'card':'hub')+'-'+key+'" aria-pressed="'+active+'" aria-label="'+escapeHTML(reason)+'" data-hint="'+escapeHTML(reason)+'" '+(disabled?'disabled':'')+'>'+uiIcon(active?'stop':'idle')+'<span>'+text+'</span>'+cycle+'</button>';
}

function skillTierControls(){return '<nav class="tier-selector" aria-label="Resource tier">'+equipmentTiers().map(t=>'<button type="button" data-workshop-tier="'+t+'" data-focus-key="tier-'+t+'" class="'+(workshopTier===t?'active':'')+'" aria-pressed="'+(workshopTier===t)+'" data-hint="'+(t===1?'Starter materials':tier2Unlocked()?'Advanced materials':'Clear Zone 1')+'">'+(t===2&&!tier2Unlocked()?uiIcon('lock'):'')+'<span>Tier '+t+'</span></button>').join('')+'</nav>';}
function idlePickerHtml(){
 const key=game.pendingIdleSkill;if(!SKILLS[key])return '';
 return '<section class="idle-choice" aria-label="Replace an idle task"><strong>Idle · '+skillShortName(key)+'</strong><p>Replace a task</p>'+idleRoster().map((old,i)=>'<button type="button" data-replace-idle="'+i+'" data-focus-key="idle-replace-'+i+'">'+artHTML('action-'+old)+'<span>'+(data.ironOrder?.slot===i?'Iron order':skillShortName(old))+'</span>'+uiIcon('arrow')+artHTML('action-'+key)+'</button>').join('')+'<button type="button" data-cancel-idle>Cancel</button></section>';
}

function recipeCard(icon,name,desc,cost,action,label,owned=false,selected=false,idIcon='',locked=false){
 const weapon=/data-recipe-weapon="([^"]+)"/.exec(action),jewel=/data-craft-trinket="([^"]+)"/.exec(action),upgrade=/data-style-upgrade="([^"]+)"/.exec(action),tool=/data-craft-tool="([^"]+)"/.exec(action);
 const goal=weapon?'weapon:'+weapon[1]:jewel?'trinket:'+jewel[1]:upgrade?'upgrade:'+upgrade[1]:tool?'tool:'+tool[1]:action.includes('data-prospect-opal')?'prospect:opal':'';
 const ready=hasIngredients(cost),codex=weapon?'weapon_'+weapon[1]:jewel?'trinket_'+jewel[1]:tool?'tool_'+tool[1]:upgrade?(upgrade[1].endsWith('enchant')?'permanent_enchant':'permanent_armor'):'resource_opals';
 const level=weapon?WEAPON_LEVELS[weapon[1]]:0,maxed=upgrade&&data.styles[upgrade[1].split(':')[0]][upgrade[1].split(':')[1]]>=styleUpgradeCap(...upgrade[1].split(':'));
 const needsArmor=upgrade&&upgrade[1].endsWith(':armor')&&!data.ownedArmor.some(k=>ARMOR_SETS[k]?.style===upgrade[1].split(':')[0]);
 const text=selected?uiIcon('check'):owned?'Equip':locked?(maxed?'Max':weapon?'Lv. '+level:needsArmor?'Craft armor':'Locked'):upgrade?'Upgrade':label==='PROSPECT'?'Prospect':'Craft';
 let effect='';if(upgrade){
  const [style,kind]=upgrade[1].split(':'),s=data.styles[style],cap=styleUpgradeCap(style,kind);
  name={weapon:'Refinement',armor:'Reinforcement',speed:'Attack speed',reach:'Reach',enchant:'Enchantment'}[kind];
  effect='<span class="recipe-rank">'+s[kind]+' / '+cap+'</span>'+(maxed?'':kind==='armor'?'<span>'+uiIcon('heart')+' +'+BALANCE_CONFIG.equipment.reinforcement.healthPerRank+'</span><span>+'+BALANCE_CONFIG.equipment.reinforcement.guardPerRank+'% damage reduction</span>':kind==='speed'?'<span>'+uiIcon('speed')+' +2%</span>':kind==='reach'?'<span>'+uiIcon('reach')+' +3%</span>':'');
  if(kind==='enchant')effect+='<span>'+Math.round(enchantmentChance(s.enchant)*100)+'%'+(maxed?'':' → '+Math.round(enchantmentChance(s.enchant+1)*100)+'%')+' arc chance</span>';
  if(kind==='weapon'){
   const weapon=combatStyle()===style?data.weaponType:Object.hasOwn(WEAPON_TYPES,s.lastWeapon)&&styleForWeapon(s.lastWeapon)===style?s.lastWeapon:STYLE_DEFS[style].weapon,current=weaponDps(weapon,{equipmentOnly:true}).toFixed(1),next=maxed?'':weaponDps(weapon,{equipmentOnly:true,next:true}).toFixed(1);
   effect+='<span class="refinement-dps" aria-label="Equipment damage per second: '+current+(maxed?'':' to '+next)+'">'+current+(maxed?'':' → '+next)+' DPS</span>';
  }
 }
 else if(jewel)effect='<span>'+jewelryValueText(jewel[1])+'</span>';else if(tool)effect='<span>'+uiIcon('speed')+' +8%</span>';else if(weapon)effect='<span>'+weaponDps(weapon[1]).toFixed(1)+' DPS</span>';
 const guided=firstRefinementRoute(goal);
 return '<article class="craft-tile compact-recipe '+(ready||owned?'can-make':'needs-material')+' '+(selected?'is-equipped':'')+'"><div class="craft-tile-icon">'+artHTML(idIcon||'anvil')+'</div><div class="craft-tile-body"><div class="recipe-title"><strong>'+escapeHTML(name)+'</strong>'+codexLink(codex,name+' details')+'</div><div class="recipe-effects">'+effect+'</div>'+(weapon?'<small class="weapon-role">'+weaponRole(weapon[1])+(!owned&&['bow','staff'].includes(weapon[1])?' · Starts below the sword in single-target damage.':'')+'</small>':'')+(!owned&&!maxed?materialCosts(cost,goal):'')+(!owned&&!selected?workshopVoucherButtonHtml(goal):'')+'</div><div class="recipe-actions"><button type="button" class="craft-tile-action" data-focus-key="craft-'+goal+'" '+action+' '+(locked||selected||!owned&&!ready?'disabled':'')+' aria-label="'+escapeHTML((selected?'Equipped: ':owned?'Equip ':upgrade?'Upgrade ':'Craft ')+name)+'">'+text+'</button>'+(!guided&&!owned&&!maxed&&goal?trackRecipeButton(goal,name):'')+'</div>'+guided+'</article>';
}
function armorRecipeCard(a){
 const owned=data.ownedArmor.includes(a.id),selected=data.equippedArmor===a.id,level=levelRange(data[DISCIPLINES[a.group].xp]||0).lvl,zoneLocked=!equipmentTierUnlocked(a.tier),locked=!owned&&(level<a.level||zoneLocked),cost=armorRecipeCost(a.id),ready=hasIngredients(cost);
 return '<article class="armor-set-card compact-armor '+(selected?'is-equipped':'')+'"><div class="armor-portrait">'+artHTML(a.art)+'</div><div class="armor-set-copy"><div class="recipe-title"><h4>'+a.name+'</h4>'+codexLink('armor_set_'+a.id,a.name+' details')+'</div><div class="recipe-effects"><span>'+uiIcon('heart')+' +'+a.health+'</span><span>'+uiIcon(a.style==='melee'?'shield':a.style==='ranged'?'move':'spark')+' '+(a.style==='melee'?'':'+')+a.perk+'%</span></div>'+(!owned?materialCosts(cost,'armor:'+a.id)+workshopVoucherButtonHtml('armor:'+a.id):'')+'</div><div class="armor-set-actions"><button type="button" data-focus-key="armor-action-'+a.id+'" '+(owned?'data-equip-armor="'+a.id+'"':'data-make-armor="'+a.id+'"')+' '+(selected||locked||!owned&&!ready?'disabled':'')+' aria-label="'+escapeHTML((selected?'Equipped: ':owned?'Equip ':'Craft ')+a.name)+'">'+(selected?uiIcon('check'):owned?'Equip':locked?(zoneLocked?equipmentTierGate(a.tier):'Lv. '+a.level):'Craft')+'</button>'+(!owned?trackRecipeButton('armor:'+a.id,a.name):'')+'</div></article>';
}

function classEquipmentHtml(group){
 const style=Object.keys(STYLE_DEFS).find(id=>STYLE_DEFS[id].group===group);
 const weapons=(RECIPE_WEAPONS[group]||[]).map(id=>{const w=WEAPON_TYPES[id],owned=data.unlockedWeapons.includes(id),locked=!owned&&weaponCraftLevel(id)<WEAPON_LEVELS[id];return recipeCard('',weaponDisplayName(id),'',stationCost({bars:w.cost[0],gold:w.cost[1],...(w.extras||{})},group),'data-recipe-weapon="'+id+'"','MAKE',owned,data.weaponType===id,weaponArt(id),locked);}).join('');
 const upgradeCard=(id,kind)=>{const s=data.styles[id],needsSet=kind==='armor'&&!data.ownedArmor.some(key=>ARMOR_SETS[key]?.style===id),maxed=s[kind]>=styleUpgradeCap(id,kind);return recipeCard('',styleRecipeName(id,kind),kind==='armor'?'+'+BALANCE_CONFIG.equipment.reinforcement.healthPerRank+' HP · +'+BALANCE_CONFIG.equipment.reinforcement.guardPerRank+'% damage reduction':'',maxed?{}:styleUpgradeCost(id,kind),'data-style-upgrade="'+id+':'+kind+'"','UPGRADE',false,false,'style-'+id+'-'+kind,needsSet||maxed);};
 const enchants=group==='warding'?uiSection('Enchantments','<div class="style-switch">'+Object.entries(STYLE_DEFS).map(([id,d])=>'<button type="button" data-enchant-style="'+id+'" class="'+(styleBench===id?'active':'')+'" aria-pressed="'+(styleBench===id)+'">'+d.name+'</button>').join('')+'</div>'+upgradeCard(styleBench,'enchant'),codexLink('permanent_enchant','Enchantments')):'';
 return uiSection('Weapons','<div class="craft-tile-list">'+weapons+tierPromotionHtml(style)+'</div>')+ammunitionSupplyHtml(style==='magic'?'runes':style==='ranged'?'arrows':'')+uiSection('Armor','<div class="armor-set-list">'+Object.values(ARMOR_SETS).filter(a=>a.style===style).map(armorRecipeCard).join('')+'</div>')+uiSection('Upgrades',firstSmithPlans(style)+'<div class="craft-tile-list">'+['weapon','armor','speed','reach'].map(k=>upgradeCard(style,k)).join('')+'</div>', '<span class="tier-tag">'+TIER_LIMITS[styleTier(style)].name+'</span>')+enchants;
}

function armorEquipmentHtml(){
 const worn=armorLoadout(),owned=data.ownedArmor.map(id=>ARMOR_SETS[id]);
 return (owned.length?'<div class="owned-armor-grid">'+owned.map(a=>'<button type="button" data-equip-armor="'+a.id+'" class="owned-armor-option" aria-pressed="'+(worn?.id===a.id)+'" data-focus-key="equip-armor-'+a.id+'" aria-label="'+escapeHTML((worn?.id===a.id?'Equipped: ':'Equip ')+a.name)+'">'+artHTML(a.art)+'<span><b>'+a.name+'</b><small>'+uiIcon('heart')+' +'+a.health+'</small></span>'+(worn?.id===a.id?uiIcon('check','selection-check'):'')+'</button>').join('')+'</div><button type="button" class="travel-clothes" data-equip-armor="" '+(!worn?'disabled':'')+'>Travel clothes</button>':'<div class="empty-loadout">'+uiIcon('shield')+'<p>No armor</p></div>')+'<div class="armor-craft-links">'+Object.entries(ARMOR_STYLES).map(([style,d])=>'<button type="button" data-armor-bench="'+d.group+'">'+d.label+uiIcon('craft')+'</button>').join('')+'</div>';
}
function renderArmory(){
 const focusKey=document.activeElement?.closest('[data-focus-key]')?.dataset.focusKey;renderTrinketEquipment();renderMaterialInventory();const el=$('combatWeaponSelector'),signature=equipmentUIState();
 if(el&&el.dataset.state!==signature){el.innerHTML=Object.entries(WEAPON_TYPES).filter(([id])=>data.unlockedWeapons.includes(id)).map(([id,w])=>'<div class="weapon-option '+(data.weaponType===id?'selected':'')+'"><button type="button" class="weapon-equip" data-weapon="'+id+'" data-focus-key="equip-weapon-'+id+'" aria-pressed="'+(data.weaponType===id)+'" aria-label="'+escapeHTML((data.weaponType===id?'Equipped: ':'Equip ')+weaponDisplayName(id))+'"><span class="weapon-option-icon">'+artHTML(weaponArt(id))+'</span><span class="weapon-option-copy"><strong>'+weaponDisplayName(id)+'</strong><small>'+STYLE_DEFS[styleForWeapon(id)].name+' <span>·</span> '+data.styles[styleForWeapon(id)].weapon+' / '+styleUpgradeCap(styleForWeapon(id),'weapon')+'</small></span><span class="weapon-option-dps">'+weaponDps(id,{run:true}).toFixed(1)+'<small>DPS</small></span><span class="weapon-equip-marker">'+uiIcon(data.weaponType===id?'check':'arrow')+'</span></button>'+codexLink('weapon_'+id,w.name+' details')+'</div>').join('');el.dataset.state=signature;el.querySelectorAll('button').forEach(bindTouchNavigation);if(focusKey)el.querySelector('[data-focus-key="'+focusKey+'"]')?.focus({preventScroll:true});}
}
function equipmentUIState(){return JSON.stringify([data.weaponType,data.unlockedWeapons,data.styles,data.weaponForms,data.equippedArmor,data.equippedRings,data.equippedAmulet,data.trinketRefinements,game.player.rallyTime>0,game.player.hp<game.player.maxHp*.5,(data.eliteBoons||[]).map(b=>b.id).join(','),zoneNumber(),zoneShopFor().ranks,...Object.values(STYLE_DEFS).map(d=>levelRange(data[DISCIPLINES[d.group].xp]||0).lvl),game.upgrades]);}
function refreshArenaUI(){
 if(!arenaInstalled)return;
 const hp=game.player?.hp,max=game.player?.maxHp;
 $('combatTopHUD').classList.toggle('wounded',hp>0&&hp<=max*.30);
 const dps=weaponDps(data.weaponType,{run:true});$('quickDamage').textContent=Math.round(dps);$('hudWeapon').querySelector('small').textContent='DPS';$('hudWeapon').title=dps.toFixed(1)+' DPS';$('hudWeapon').setAttribute('aria-label','Equipment · '+dps.toFixed(1)+' damage per second');
 const side=data.hudLayout?.side||'right';if($('stageWrap').dataset.hudSide!==side||document.querySelector('.hud-actions').dataset.order!==data.hudLayout.order.join(','))applyHudLayout();
 $('speedControl').classList.toggle('hidden',!speedControlVisible());refreshSpeedChoices();
 const speed=$('speedToggle'),rate=displayedSceneSpeed();speed.dataset.tooltip=speedControlName()+' · '+rate+'×';speed.setAttribute('aria-label',speedControlName()+' '+rate+' times. Adjust Delving and Skilling.');speed.querySelector('.speed-badge').textContent=rate+'×';$('quickPause').dataset.tooltip=game.manualPaused?'Resume':'Pause';
 refreshEquipmentUI();refreshDungeoneeringUI();refreshAutoBattleUI();const host=$('combatReadiness'),signature=equipmentUIState();if(host&&drawerKind==='gear'&&host.dataset.signature!==signature){host.innerHTML=pacingReadinessHtml();host.dataset.signature=signature;}
}
function pacingReadinessHtml(){
 const stats=[['sword',weaponDps(data.weaponType,{run:true}).toFixed(1),'Damage per second','DPS'],['heart',maxHp()+waveVitality(),'Maximum health','HP'],['speed',(1/attackCooldown()).toFixed(2),'Attacks per second','/s'],['reach',Math.round(attackReach()),'Attack range','']];
 return '<div class="loadout-stats">'+stats.map(([icon,n,label,unit])=>'<span data-hint="'+label+'" aria-label="'+n+' '+label.toLowerCase()+'">'+uiIcon(icon)+'<b>'+n+'</b><small>'+unit+'</small></span>').join('')+'</div>';
}
function styleCardsHtml(){
 const tabs='<nav class="style-switch style-inspector" aria-label="Combat style">'+Object.entries(STYLE_DEFS).map(([id,d])=>'<button type="button" data-inspect-style="'+id+'" class="'+(id===inspectedStyle?'active':'')+'" aria-pressed="'+(id===inspectedStyle)+'">'+artHTML('style-'+id+'-weapon')+'<span>'+d.name+'<small>'+styleStats(id).level+'</small></span></button>').join('')+'</nav>';
 return tabs+Object.entries(STYLE_DEFS).filter(([id])=>id===inspectedStyle).map(([id,d])=>{
  const s=data.styles[id],stats=styleStats(id),before=80*(stats.level-1)**2,next=80*stats.level**2,pct=stats.level>=50?100:Math.min(100,(s.xp-before)/(next-before)*100);
  return '<article class="combat-style-card"><div class="proficiency-label"><span>Proficiency '+stats.level+'</span><small>'+format(s.xp)+' XP</small></div><div class="style-proficiency"><i style="width:'+pct+'%"></i></div><dl><div><dt>Damage</dt><dd>+'+stats.damagePercent.toFixed(1)+'%</dd></div><div><dt>Speed</dt><dd>+'+stats.speedPercent+'%</dd></div><div><dt>Reach</dt><dd>+'+stats.reachPercent+'%</dd></div><div><dt>Reinforcement</dt><dd>'+s.armor+'</dd></div></dl><div class="style-card-actions"><button type="button" data-train-style="'+id+'">Train'+uiIcon('arrow')+'</button>'+codexLink('weapon_'+d.weapon,'Proficiency and upgrades')+'</div></article>';
 }).join('');
}
function renderTrinketEquipment(){
 const el=$('trinketEquipment');if(!el)return;const rings=data.equippedRings||[],signature=JSON.stringify([data.trinkets,rings,data.equippedAmulet,data.trinketRefinements]);if(el.dataset.state===signature)return;el.dataset.state=signature;
 el.innerHTML=['ring','amulet'].map(type=>{const isRing=type==='ring',selected=isRing?rings:[data.equippedAmulet],available=data.trinkets.filter(id=>TRINKETS[id]?.type===type);
  return uiSection(isRing?'Rings':'Amulet',available.length?available.map(id=>'<div class="jewel-equip-line"><button type="button" class="jewel-equip-row '+(selected.includes(id)?'selected':'')+'" data-equip-jewel="'+id+'" aria-pressed="'+selected.includes(id)+'" aria-label="'+escapeHTML((selected.includes(id)?'Remove ':'Equip ')+TRINKETS[id].name)+'">'+artHTML(TRINKETS[id].icon)+'<span><b>'+TRINKETS[id].name+'</b><small>'+jewelryValueText(id)+(jewelryRank(id)?' · +'+jewelryRank(id):'')+'</small></span>'+uiIcon(selected.includes(id)?'check':'plus')+'</button>'+codexLink('trinket_'+id,TRINKETS[id].name+' details')+'</div>').join(''):'<p class="empty-note">None crafted</p>','<span class="soft-count">'+(isRing?rings.length+' / 4':data.equippedAmulet?'1 / 1':'0 / 1')+'</span>');
 }).join('');el.querySelectorAll('[data-equip-jewel]').forEach(b=>b.onclick=()=>equipTrinket(b.dataset.equipJewel));
}
function renderIdleJobs(){
 ensureJobs();const limit=idleSlotsUnlocked(),jobs=idleRoster(),order=data.ironOrder,shift=data.apprentice?.shift;
 const count=limit?jobs.filter(Boolean).length+' / '+limit:'Full slot after Floor 1';
 const needs=jobs.map(key=>key&&Object.entries(skillCost(key)).find(([resource,n])=>(data[resource]||0)<n)?.[0]);
 const speed=skillingTimeMultiplier();
 const signature=JSON.stringify([limit,jobs,order?.slot,order?.left,shift&&apprenticeStatus(shift),speed,needs,
  ...jobs.map(k=>k&&[canUseSkill(k),skillYield(k),skillInterval(k,false)])]);
 if(signature!==idleSnapshot){idleSnapshot=signature;
  $('idleManager').innerHTML='<div class="compact-section-title"><h3>'+uiIcon('idle')+'Idle</h3><span class="soft-count">'+count+'</span></div>'+(jobs.length?'<div class="idle-task-cards">'+jobs.map((key,i)=>{if(!key)return '<div class="idle-task-empty"><button type="button" data-choose-idle>'+uiIcon('plus')+'<span>'+(limit>1&&jobs.some(Boolean)?'Choose second job':'Choose a skill')+'</span></button></div>';const sk=SKILLS[key],ordered=order?.slot===i,missing=needs[i];
   const training=shift?.key===key,name=training?'Apprentice':ordered?'Iron order':skillShortName(key);
   const seconds=skillInterval(key,false)/speed;
   const detail=training?apprenticeStatus(shift):ordered?sk.name+' · '+order.left+(order.left===1?' bar':' bars')+' left':!canUseSkill(key)?uiIcon('lock')+skillLockReason(key):missing?'Needs '+RESOURCE_LABEL[missing]:'+'+skillYield(key)+' / '+(seconds<.01?'&lt;0.01':Number(seconds.toFixed(2)))+'s';
   return '<article class="idle-task-card'+(ordered?' iron-task':missing?' needs-stock':'')+'"><button type="button" data-idle-visit="'+key+'" aria-label="View '+sk.name+'">'+artHTML('action-'+key)+'<span><strong>'+name+'</strong><small>'+detail+'</small><span class="idle-task-progress"><i data-idle-progress="'+key+'"></i></span></span></button>'+uiButton('close','Stop '+(ordered?'Iron order':sk.name),'data-stop-idle="'+i+'"')+'</article>';}).join('')+'</div>':'<div class="compact-lock-note">'+uiIcon('idle')+'<span>Work once for a short shift. Ongoing gathering at level 3.</span>'+codexLink('discipline_blacksmithing','Idle tasks')+'</div>');
  $('idleManager').querySelectorAll('[data-choose-idle]').forEach(b=>b.onclick=openIdleHub);
  $('idleManager').querySelectorAll('[data-stop-idle]').forEach(b=>b.onclick=()=>{setIdleJob(Number(b.dataset.stopIdle),'');renderDisciplineDrawer();});
  $('idleManager').querySelectorAll('[data-idle-visit]').forEach(b=>b.onclick=()=>{const key=b.dataset.idleVisit;workshopTier=SKILLS[key].tier||1;openWorkshop(disciplineFor(key),SKILLS[key].cost?'refine':'gather');});
  $('idleManager').querySelectorAll('button').forEach(bindTouchNavigation);
 }
 $('idleManager').querySelectorAll('[data-idle-progress]').forEach(el=>{const key=el.dataset.idleProgress;el.style.width=(canUseSkill(key)?Math.min(100,(data.jobTimers[key]||0)/skillInterval(key,false)*100):0)+'%';});
}
function installEquipmentSurface(){
 const panel=$('combatPanel'),surface=document.createElement('section');surface.className='equipment-surface';surface.innerHTML='<div class="loadout-hero"><div class="loadout-avatar" id="loadoutAvatar"></div><div class="loadout-names"><strong id="loadoutWeaponName"></strong><span id="loadoutArmorName"></span><div id="loadoutStats"></div></div>'+codexLink('permanent_armor','Equipment guide')+'</div><nav class="loadout-tabs" aria-label="Equipment type">'+[['weapons','sword','Weapons'],['armor','shield','Armor'],['jewelry','spark','Jewelry'],['materials','bag','Materials']].map(([id,icon,name])=>'<button type="button" data-equipment-tab="'+id+'" aria-pressed="'+(id===equipmentTab)+'">'+uiIcon(icon)+'<span>'+name+'</span></button>').join('')+'<button type="button" id="equipmentCodex" data-codex-entry="" aria-label="Open Codex guides">'+uiIcon('book')+'<span>Codex</span></button></nav><div id="loadoutWeapons" class="loadout-page"></div><div id="loadoutArmor" class="loadout-page hidden"></div><div id="loadoutJewelry" class="loadout-page hidden"></div><div id="loadoutMaterials" class="loadout-page hidden"></div><details class="loadout-training"><summary>Training</summary><div id="loadoutTraining"></div></details><div class="loadout-powers" id="loadoutPowers"></div>';
 panel.append(surface);$('loadoutAvatar').append($('avatarPreview'));d3InstallInspector();$('loadoutStats').append($('combatReadiness'));$('loadoutWeapons').append($('combatWeaponSelector'),$('gearCraftLink'));installWeaponFormsUI();$('loadoutArmor').append($('armorEquipment'));$('loadoutJewelry').append($('trinketEquipment'),$('jewelryCraftLink'));$('loadoutTraining').append($('combatStyles'));$('loadoutPowers').append($('activeBuffs'));
 $('gearCraftLink').innerHTML=uiIcon('craft')+'<span>Craft weapons</span>'+uiIcon('arrow');$('jewelryCraftLink').innerHTML=uiIcon('craft')+'<span>Craft jewelry</span>'+uiIcon('arrow');
 bindTouchNavigation($('equipmentCodex'));surface.querySelectorAll('[data-equipment-tab]').forEach(b=>b.onclick=()=>{equipmentTab=b.dataset.equipmentTab;renderEquipmentTab();});renderEquipmentTab();
}
function renderEquipmentTab(){
 const scroll=drawerKind==='gear'?drawerPageScroll(drawerPageKey('gear')):null;
 document.querySelectorAll('[data-equipment-tab]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.equipmentTab===equipmentTab)));
 for(const [id,node]of [['weapons','loadoutWeapons'],['armor','loadoutArmor'],['jewelry','loadoutJewelry'],['materials','loadoutMaterials']])$(node)?.classList.toggle('hidden',id!==equipmentTab);
 if(scroll!==null)$('gameDrawer').scrollTop=scroll;
}

function intro(){
 game.status='ready';
 const away=offlineEarned?.resources?.length?'<details class="offline-summary"><summary>'+uiIcon('bag')+'While away</summary><div class="intro-yields">'+offlineEarned.resources.map(v=>'<span>+'+format(v.quantity)+' '+escapeNotice(v.name)+'</span>').join('')+'</div></details>':'';
 const floor='Zone '+(zoneNumber()+1)+' · Floor '+zoneStage()+'/'+zoneFloorCount(),resume=autoWaveLabel();
 showOverlay('<h2 class="intro-name"><span>Idle or Dungeoneer</span></h2>'+
  '<div class="intro-actions">'+away+'<div class="grove-start-choices">'+
   '<button type="button" class="grove-start" id="introDelve" aria-label="Delve · '+(resume?resume+' · '+floor:'begin floor '+data.floor)+'"><span class="grove-icon">'+artHTML('nav-delve')+'</span><strong>Delve</strong><small>'+(resume||floor)+'</small></button>'+
   '<button type="button" class="grove-start" id="introSkills" aria-label="Skills: gather and craft"><span class="grove-icon">'+artHTML('skills-menu')+'</span><strong>Skills</strong><small>Gather &amp; craft</small></button>'+
  '</div><div class="intro-options">'+
   '<button type="button" id="introCustomize" aria-label="Customize appearance">'+artHTML('settings-menu')+'<span>Appearance</span></button>'+
   '<button type="button" id="introCodex" aria-label="Codex">'+artHTML('codex-menu')+'<span>Codex</span></button>'+
  '</div></div>','intro-overlay');
 $('introDelve').onclick=()=>beginFromIntro('delve');$('introSkills').onclick=()=>beginFromIntro('skills');$('introCustomize').onclick=()=>creator.open();$('introCodex').onclick=()=>showCodex();
}
function beginFromIntro(mode='delve'){
 const first=!data.onboardingDone;data.tutorialSeen=true;data.onboardingDone=true;save();resumeAutoWave();
 if(mode==='skills'){game.campEntryPause=true;game.manualPaused=true;game.menuPaused=true;setScene(data.lastSkill&&SKILLS[data.lastSkill]?data.lastSkill:'mine',false);updatePauseHud();}
 else if(first)toast('Move to dodge',navigator.maxTouchPoints?'Double tap while moving to dash':'Press Space to dash');
}
function renderHudSettings(){
 const host=$('hudSettings');if(!host)return;
 host.innerHTML='<div class="compact-section-title"><h3>Navigation</h3></div><div class="hud-side-choices" role="group" aria-label="Control side"><button type="button" data-hud-side="left" aria-pressed="'+(data.hudLayout.side==='left')+'">'+uiIcon('back')+'Left</button><button type="button" data-hud-side="right" aria-pressed="'+(data.hudLayout.side==='right')+'">Right'+uiIcon('arrow')+'</button></div><details class="pin-order-details"><summary>Reorder pins</summary><ol id="hudPinOrder">'+data.hudLayout.order.map((id,i)=>{const pin=ARENA_PINS.find(p=>p.id===id);return '<li draggable="true" data-order-pin="'+id+'"><span class="pin-grip" aria-hidden="true">⋮⋮</span><b>'+pin.name+'</b><button type="button" data-pin-move="'+id+'" data-direction="-1" aria-label="Move '+pin.name+' up" '+(i===0?'disabled':'')+'>'+uiIcon('up')+'</button><button type="button" data-pin-move="'+id+'" data-direction="1" aria-label="Move '+pin.name+' down" '+(i===ARENA_PINS.length-1?'disabled':'')+'>'+uiIcon('down')+'</button></li>';}).join('')+'</ol><button type="button" id="resetHudPins">Reset order</button></details>';
 host.querySelectorAll('[data-hud-side]').forEach(b=>b.onclick=()=>{data.hudLayout.side=b.dataset.hudSide;applyHudLayout();save();renderHudSettings();host.querySelector('[data-hud-side="'+data.hudLayout.side+'"]').focus({preventScroll:true});});
 host.querySelectorAll('[data-pin-move]').forEach(b=>b.onclick=()=>moveHudPin(b.dataset.pinMove,Number(b.dataset.direction)));
 $('resetHudPins').onclick=()=>{data.hudLayout.order=ARENA_PINS.map(p=>p.id);applyHudLayout();save();renderHudSettings();};
 host.querySelectorAll('[data-order-pin]').forEach(row=>{row.ondragstart=e=>{pinDrag=row.dataset.orderPin;e.dataTransfer.setData('text/plain',pinDrag);row.classList.add('is-dragging');};row.ondragover=e=>e.preventDefault();row.ondrop=e=>{e.preventDefault();const moving=pinDrag||e.dataTransfer.getData('text/plain'),target=row.dataset.orderPin,order=data.hudLayout.order;if(moving===target||!order.includes(moving))return;order.splice(order.indexOf(moving),1);order.splice(order.indexOf(target),0,moving);applyHudLayout();save();renderHudSettings();host.querySelector('details').open=true;pinDrag=null;};row.ondragend=()=>{row.classList.remove('is-dragging');pinDrag=null;};});
}
function renderSettingsDrawer(){
 const focusId=document.activeElement?.id,scroll=$('gameDrawer').scrollTop,codeWasOpen=$('codeEntry')&&!$('codeEntry').classList.contains('hidden'),codeValue=$('codeInput')?.value||'';
 renderLegacySettingsDrawer();const root=$('settingsView'),motion=$('settingReducedMotion').closest('.settings-item'),resume=$('settingLastSkill').closest('.settings-item'),appearance=$('settingsCustomize').closest('.settings-item');
 for(const row of [motion,resume,appearance])row.querySelector('small')?.remove();resume.querySelector('strong').textContent='Resume last skill';appearance.querySelector('strong').textContent='Appearance';
 $('settingsCustomize').innerHTML=uiIcon('settings');$('settingsCustomize').setAttribute('aria-label','Edit appearance');$('settingLastSkill').setAttribute('aria-pressed',String(!!data.skillAutoReturn));
 const mastery=$('settingsMastery'),codes=$('settingsCodes'),code=$('codeEntry'),tour=$('settingsTour'),help=$('settingsHelp'),exp=$('settingsExport'),imp=$('settingsImport'),file=$('settingsImportFile'),reset=$('settingsReset');
 mastery.innerHTML=artHTML('mastery-points')+'<span>Dungeoneering Mastery</span>'+uiIcon(masteryUnlocked()?'chevron':'lock');mastery.dataset.hint=masteryUnlocked()?'Dungeoneering Mastery':'Reach Zone 2';codes.innerHTML=uiIcon('spark')+'<span>Redeem code</span>'+uiIcon('chevron');help.innerHTML=uiIcon('book')+'<span>Controls</span>'+uiIcon('chevron');tour.innerHTML=uiIcon('eye')+'<span>Show tips</span>'+uiIcon('chevron');exp.innerHTML=uiIcon('export')+'<span>Backup/Export</span>';imp.innerHTML=uiIcon('import')+'<span>Restore</span>';reset.innerHTML=uiIcon('close')+'<span>Reset progress</span>';reset.onclick=()=>{$('resetButton').click();if(!data.tutorialSeen&&game.status==='ready'){closeDrawer();intro();}};$('codeFeedback').textContent='';
 const nodes=[motion,resume,appearance,mastery,help,tour,codes,code,exp,imp,file,reset];for(const node of nodes)node.remove();root.replaceChildren();
 const general=document.createElement('section');general.className='settings-group';general.append(motion,resume,appearance);root.append(general);renderDisplayModes(root);renderAutoBattleSettings(root);renderCombatCameraSettings(root);
 const controls=document.createElement('section');controls.id='hudSettings';controls.className='hud-settings';root.append(controls);renderHudSettings();
 const actions=document.createElement('section');actions.className='settings-actions';actions.append(mastery,help,tour,codes,code);root.append(actions);
 const save=document.createElement('section');save.className='settings-save';save.innerHTML='<div class="compact-section-title"><h3>Save</h3></div><div class="save-actions"></div>';save.querySelector('.save-actions').append(exp,imp);save.append(file,reset);root.append(save);root.insertAdjacentHTML('beforeend',recentMessagesHtml());refreshTestTravel();
 if(codeWasOpen)code.classList.remove('hidden');$('codeInput').value=codeValue;$('gameDrawer').scrollTop=scroll;if(focusId)$(focusId)?.focus({preventScroll:true});
}
function showMastery(){
 if(masteryUnlocked()&&!timeRank('delve')&&!timeRank('skilling')){masteryDraft=null;openZoneShop();return;}
 const previousScroll=$('overlayCard').classList.contains('mastery-overlay')?$('overlayCard').scrollTop:0;if(!masteryUnlocked()){toast('Mastery locked','Reach Zone 2');return;}game.menuPaused=true;game.keys={};if(!masteryDraft)masteryDraft=masteryNewDraft();
 const m=masteryDraft,live=game.status==='running'||game.status==='upgrade',changed=masteryChanged(),bi=biomeIndex();
 const branches=Object.entries(TALENTS).map(([key,t])=>{const cost=masteryCost(key,m),able=cost!==null&&m.points>=cost,readout=key==='onslaught'?PRESSURE[m.onslaught]+'× spawns':key==='fortune'?(100*ZONE_ABILITY_REWARDS.monsterChance*(1+.1*m.fortune)).toFixed(1)+'% Sigil drops':(1.5*(1+.25*m.adaptation)).toFixed(2)+'% rare finds';return '<div class="talent-node"><div class="talent-head"><span class="talent-icon">'+artHTML('codex-permanent_talent_'+key)+'</span><div><strong>'+t.name+'</strong><small>'+readout+'</small></div><b>'+m[key]+'/'+t.max+'</b></div><div class="talent-steps">'+Array.from({length:t.max},(_,i)=>'<span class="'+(i<m[key]?'filled':'')+'"></span>').join('')+'</div><div class="mastery-rank-actions"><button type="button" data-refund="'+key+'" aria-label="Remove '+t.name+' rank" '+(m[key]>0?'':'disabled')+'>'+uiIcon('minus')+'</button><span class="rank-price">'+(cost===null?uiIcon('check'):artHTML('mastery-points')+'<b>'+cost+'</b>')+'</span><button type="button" data-invest="'+key+'" aria-label="Add '+t.name+' rank" '+(able?'':'disabled')+'>'+uiIcon('plus')+'</button></div></div>';}).join('');
 const routes=BIOMES.map((b,i)=>{const unlocked=data.cleared+1>=zoneStart(i);return '<button type="button" class="mastery-route '+(bi===i?'current':'')+'" data-biome="'+i+'" '+(unlocked&&!live&&!changed?'':'disabled')+'>'+b.name+uiIcon(unlocked?'arrow':'lock')+'</button>';}).join('');
 showOverlay('<div class="mastery-head"><div><h2>Dungeoneering Mastery</h2><p>Dungeoneering '+dungeonProgress().level+'</p></div>'+uiButton('close','Close Mastery','id="masteryClose"','mastery-close')+'</div><div class="mastery-bank"><div class="mastery-bank-primary">'+artHTML('mastery-points')+'<strong>'+format(m.points)+'</strong></div>'+codexLink('permanent_mastery','Mastery guide')+'</div><p class="time-milestone">Game time ranks stay active here. Reassign them separately in the Dungeon Shop.</p><div class="talent-grid">'+branches+'</div><section class="pressure-box"><div class="pressure-title"><strong>Spawn rate</strong><span>'+PRESSURE[m.intensity]+'×</span></div><div class="pressure-options">'+Array.from({length:m.onslaught+1},(_,i)=>'<button type="button" data-intensity="'+i+'" class="pressure-choice '+(i===m.intensity?'active':'')+'" aria-pressed="'+(i===m.intensity)+'">'+PRESSURE[i]+'×</button>').join('')+'</div></section><div class="mastery-actions"><button type="button" id="resetMastery" class="mastery-reset">Refund allocations</button><button type="button" id="applyMastery" class="mastery-commit" '+(changed?'':'disabled')+'>Apply'+uiIcon('check')+'</button></div><details class="mastery-travel"><summary>Travel</summary><p>Purchased Dungeon perks stay active across its Zones.</p><div class="mastery-route-grid">'+routes+'</div><button type="button" id="returnFrontier" class="mastery-frontier" '+(data.floor===data.cleared+1||live||changed?'disabled':'')+'>Deepest floor · '+(data.cleared+1)+uiIcon('arrow')+'</button></details>','mastery-overlay');
 $('overlayCard').scrollTop=previousScroll;$('masteryClose').onclick=()=>masteryClose();$('applyMastery').onclick=()=>showMasteryDecision('apply');$('resetMastery').onclick=resetMasteryAllocation;
 document.querySelectorAll('[data-invest]').forEach(b=>b.onclick=()=>investMastery(b.dataset.invest));document.querySelectorAll('[data-refund]').forEach(b=>b.onclick=()=>refundMastery(b.dataset.refund));document.querySelectorAll('[data-intensity]').forEach(b=>b.onclick=()=>selectIntensity(Number(b.dataset.intensity)));document.querySelectorAll('[data-biome]').forEach(b=>b.onclick=()=>travelToBiome(Number(b.dataset.biome)));
 $('returnFrontier').onclick=()=>{if(live||masteryChanged())return;masteryDraft=null;data.floor=data.cleared+1;data.zone=emptyZone();resetRun();save();setScene('combat',false);intro();};
}
function showMasteryDecision(kind){
 const applying=kind==='apply',live=game.status==='running'||game.status==='upgrade',detail=applying?(live?'This floor restarts. Purchased training and loot stay.':'Save these upgrades?'):'These edits will be lost.';
 showOverlay('<h2>'+(applying?'Apply Mastery?':'Discard edits?')+'</h2><p>'+detail+'</p><div class="mastery-confirm-actions"><button type="button" id="masteryDecisionBack" class="mastery-cancel">Back</button><button type="button" id="masteryDecisionConfirm" class="mastery-commit">'+(applying?live?'Apply & restart':'Apply':'Discard')+'</button></div>','mastery-confirm-overlay');$('masteryDecisionBack').onclick=()=>showMastery();$('masteryDecisionConfirm').onclick=()=>{if(applying)applyMastery();else masteryClose(true);};
}

function showDeathAgain(){
 const resume=autoWaveLabel();
 showOverlay('<div class="floor-result"><div class="overlay-sigil"></div><h2>Defeated</h2><p>Equipment, loot and training kept.</p>'+(resume?'<button type="button" class="primary-cta" id="resumeDefeat">'+resume+uiIcon('arrow')+'</button>':'')+'<button type="button" class="'+(resume?'secondary':'primary')+'-cta" id="repeatFloor">Retry Floor '+zoneStage()+uiIcon('arrow')+'</button><button type="button" class="secondary-cta" id="deathSkills">'+uiIcon('craft')+'Go skilling</button></div>');if(resume)$('resumeDefeat').onclick=resumeAutoWave;$('repeatFloor').onclick=startFloor;$('deathSkills').onclick=skillAfterDefeat;$('overlayCard').querySelectorAll('button').forEach(bindTouchNavigation);
}
function die(){
 const auto=game.autoBattleDriving&&data.autoBattle===true,phase=autoBattleRetryPhase();game.status='dead';clearEncounterState();syncZone();save();if(auto){scheduleAutoInterlude('retry',phase);refreshUI();return;}clearAutoBattleLesson();showDeathAgain();$('repeatFloor').id='retryFloor';offerAutoDefeatRetry();refreshUI();
}
function showClearAgain(){
 const floor=game.lastClearedFloor??Math.max(1,data.floor-1),zone=zoneForFloor(floor),stage=floorStage(floor);
 showOverlay('<div class="floor-result"><h2>'+(stage===zoneFloorCount(zone)?'Zone cleared':'Floor cleared')+'</h2><p>'+BIOMES[zone%BIOMES.length].name+' · Floor '+stage+'</p>'+(idleSlotsUnlocked()>data.idleNoticeSlots?'<button type="button" class="secondary-cta idle-unlock-cta" id="selectIdleTask">'+uiIcon('idle')+'Select idle task'+uiIcon('arrow')+'</button>':'')+'<button type="button" class="secondary-cta" id="clearZoneShop">'+artHTML('zone-shop')+'Dungeon Shop</button><button type="button" class="primary-cta" id="continueFloor">Continue'+uiIcon('arrow')+'</button></div>');$('continueFloor').onclick=startFloor;$('clearZoneShop').onclick=()=>openZoneShop(zone);if($('selectIdleTask'))$('selectIdleTask').onclick=openIdleHub;
}
function polishNotice(title,description=''){
 title=String(title);description=String(description);
 if(/^(MONSTER SWARM|ENCOUNTER CLEARED|THE FLOOR IS YOURS|OVERLORD APPROACHES)/.test(title))return {title:'',description:''};
 if(title==='Delve paused · Gather or Craft')return {title:'',description:''};
 if(/^(Mining|Smithing|Woodcutting|Fletching|Warding|Runecrafting|Scavenging|Gem Cutting|Coal Mining|Willow Woodcutting|Ancient Salvaging|Steel Smithing|Runic Weaving|Garnet)/.test(title)&&/is now idle/.test(title))return {title:title.replace(' is now idle',' · idle'),description:''};
 if(/upgraded to Steel/.test(title))description='Refinement 1–'+TIER_LIMITS[2].weapon+' unlocked';
 if(/intended permanent ceiling|Permanent .+ progression|trained separately|armor and weapons equip independently|One weapon equipped|Equipped automatically|larger gathering bonuses|Independent progression|bounded|reference build/.test(description))description='';
 if(/crafted & equipped/.test(title))description='';
 if(/proficiency \d+$/.test(title))description='';
 if(title==='Zone 2 skilling unlocked'){title='Tier 2 unlocked';description='Steel · willow · ancient salvage · garnets';}
 if(title==='Zone 2'&&description.startsWith('Replay cleared floors with Delve.'))description='Replay cleared floors with Delve.';
 if(title==='Full idle speed'&&description.startsWith(SKILLS.mine.name+' continues'))description='Mining · Track gear to order Iron bars.';
 if(title==='Testing Delve speed unlocked'){title='Delve speed unlocked';description='';}
 if(title==='Sandbox filled'){title='Resources added';description='';}
 if(title==='Mastery applied')description=description.includes('Floor restarted')?'Floor restarted · paused':'';
 if(/IDLE UNLOCKED/.test(title))title='Idle unlocked';
 return {title,description};
}
function rememberNotice(title,description=''){
 ({title,description}=polishNotice(title,description));if(!title)return;const now=Date.now(),history=data.noticeHistory||(data.noticeHistory=[]),last=history.at(-1);if(last&&last.title===title&&last.description===description&&now-last.time<1500)return;
 history.push({title:title.slice(0,160),description:description.slice(0,350),time:now});if(history.length>40)history.shift();const stack=$('toastStack');if(!stack)return;const item=document.createElement('div');item.className='toast';if(title==='Move to dodge')item.dataset.sceneTip='combat';item.dataset.notice=String(++noticeSequence);item.innerHTML='<strong>'+escapeNotice(title)+'</strong>'+(description?'<small>'+escapeNotice(description)+'</small>':'');
 if(/IDLE UNLOCKED|SECOND IDLE SLOT|Idle unlocked/.test(title)){const action=document.createElement('button');action.className='idle-toast-action';action.textContent='Select idle task '+String.fromCharCode(8250);action.onclick=()=>{openIdleHub();item.remove();};item.append(action);}
 while(stack.children.length>=2)stack.firstElementChild.remove();stack.append(item);$('noticeHistoryButton')?.classList.remove('hidden');setTimeout(()=>item.remove(),/unlocked/i.test(title)?8000:5000);
}
function recentMessagesHtml(){
 const history=[...(data.noticeHistory||[])].reverse().map(n=>({...n,...polishNotice(n.title,n.description)})).filter(n=>n.title);
 return '<details class="recent-messages" id="recentMessages"><summary>Messages <span>'+history.length+'</span></summary>'+(history.length?'<ol>'+history.map(n=>'<li><time>'+new Date(n.time).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})+'</time><div><strong>'+escapeNotice(n.title)+'</strong>'+(n.description?'<p>'+escapeNotice(n.description)+'</p>':'')+'</div></li>').join('')+'</ol>':'<p>No messages</p>')+'</details>';
}
function refreshCompact(){
 const combat=game.scene==='combat',key=combat?'mine':game.scene,sk=SKILLS[key],disc=disciplineOf(key),level=levelRange(data[disc.xp]||0),missing=Object.entries(skillCost(key)).filter(([k,n])=>(data[k]||0)<n),locked=!canUseSkill(key);
 $('quickLocation').textContent=combat?'Zone '+(zoneNumber()+1)+' · Floor '+zoneStage()+'/'+zoneFloorCount():disc.name+' · '+level.lvl;
 $('quickDamage').textContent=Math.round(weaponDps(data.weaponType,{run:true}));$('quickGold').textContent=uiCompact(data.gold);$('quickGold').parentElement.title=format(data.gold)+' gold';
 $('hpFill').parentElement.setAttribute('aria-valuenow',Math.ceil(game.player.hp));$('hpFill').parentElement.setAttribute('aria-valuemin','0');$('hpFill').parentElement.setAttribute('aria-valuemax',game.player.maxHp);$('xpFill').parentElement.title='Dungeoneering '+dungeonProgress().level+' · next point: '+dungeoneeringJourney().nextLabel;
 $('activeSkillName').textContent=sk.name;$('activeSkillLevel').textContent=disc.name+' · '+level.lvl;
 const stockHtml=(sk.cost?Object.entries(skillCost(key)).filter(([,n])=>n>0).map(([k,n])=>'<button type="button" class="activity-stock '+((data[k]||0)>=n?'':'is-short')+'" data-activity-source="'+k+'" aria-label="'+RESOURCE_LABEL[k]+': '+format(data[k]||0)+' / '+n+'" data-hint="'+RESOURCE_LABEL[k]+' · '+format(data[k]||0)+' / '+n+'">'+artHTML(RESOURCE_ART[k])+'<span>'+uiCompact(data[k])+'<i>/'+n+'</i></span></button>').join('')+'<span class="stock-arrow">'+uiIcon('arrow')+'</span>':'')+'<span class="activity-stock stock-output" data-material="'+escapeHTML(RESOURCE_LABEL[sk.resource])+'" aria-label="'+format(data[sk.resource]||0)+' '+RESOURCE_LABEL[sk.resource]+'" data-hint="'+RESOURCE_LABEL[sk.resource]+' · '+format(data[sk.resource]||0)+'">'+artHTML(RESOURCE_ART[sk.resource])+'<b>'+uiCompact(data[sk.resource])+'</b></span>'+(sk.goldGain?'<span class="activity-stock stock-gold" aria-label="'+workGoldLabel(key)+' Gold per search">'+artHTML('coins')+'<b>'+uiCompact(data.gold)+'</b><small>+'+workGoldLabel(key)+'</small></span>':'');
 if($('activeStock').dataset.signature!==stockHtml){$('activeStock').innerHTML=stockHtml;$('activeStock').dataset.signature=stockHtml;}
 $('skillHoldText').textContent=locked?'Locked':missing.length?'Need materials':game.holdSkill===key?'Working':'Hold';$('skillHold').disabled=locked||!!missing.length;$('skillHold').setAttribute('aria-label',locked?skillLockReason(key):missing.length?'Missing '+missing.map(([k])=>RESOURCE_LABEL[k]).join(', '):'Hold to '+sk.verb.toLowerCase()+'. Space also works.');$('skillHold').dataset.hint=locked?skillLockReason(key):'Hold to '+sk.verb.toLowerCase()+' · Space';
 const last=game.lastActiveAt?.[key],interval=skillInterval(key)*1000,pct=last===undefined?0:clamp((game.activeClockMs-last)/interval*100,0,100);$('activeProgress').style.width=(game.holdSkill===key?pct:0)+'%';$('skillHold').classList.toggle('is-holding',game.holdSkill===key);
 $('skillCraft').classList.remove('hidden');$('skillGather').classList.remove('selected');$('skillCraft').classList.remove('selected');updatePauseHud();refreshPolishUI();refreshPresentationUI();
}
function refreshPolishUI(){
 const key=game.scene,sk=SKILLS[key],combat=key==='combat';
 if(sk&&!$('skillActionBar').classList.contains('hidden')){const bar=$('skillActionBar').getBoundingClientRect(),arena=canvas.getBoundingClientRect();game.workAreaBottom=(bar.top-arena.top-16)*game.viewHeight/Math.max(1,arena.height);}
 if($('activityDetails')&&sk){const idle=idleRoster().includes(key)&&!game.holdSkill,missing=Object.entries(skillCost(key)).find(([k,n])=>(data[k]||0)<n),text=missing?'Need '+RESOURCE_LABEL[missing[0]]:idle?'Idling':game.holdSkill===key?'Working':'';const html=text?'<span class="work-status"><i class="work-dot '+(idle||game.holdSkill?'working':'')+'"></i>'+text+'</span>':'';if($('activityDetails').dataset.html!==html){$('activityDetails').innerHTML=html;$('activityDetails').dataset.html=html;}}
 let goal=goalDetails(data.craftGoal);if(goal?.done){data.craftGoal='';goal=null;}const el=$('trackedRecipe');if(el){el.classList.toggle('hidden',!goal||combat);if(goal){const missing=Object.entries(goal.cost).filter(([k,n])=>(data[k]||0)<n),requirement=goalRequirement(data.craftGoal),html=uiIcon('track')+artHTML(goal.art)+'<span><b>'+goal.name+'</b><small>'+(requirement?uiIcon('lock')+requirement:missing.length?missing.map(([k,n])=>artHTML(RESOURCE_ART[k])+' '+uiCompact(data[k])+'/'+n).join(' '):uiIcon('check')+'Ready')+'</small></span>'+uiIcon('chevron');if(el.dataset.html!==html){el.innerHTML=html;el.dataset.html=html;}el.onclick=()=>openWorkshop(goal.group,goal.view||'equipment');}}
 refreshTrackedStep(goal,combat);
 $('quickGear').classList.toggle('active',drawerKind==='gear');$('quickSkills').classList.toggle('active',drawerKind==='skills'||!combat);$('quickCodex').classList.toggle('active',!!codexSession);$('quickSettings').classList.toggle('active',drawerKind==='settings');$('delveNav')?.classList.toggle('active',combat&&!drawerKind||drawerKind==='delve');
 const buffHost=$('activeBuffs');if(buffHost){const entries=zoneAbilities().filter(u=>waveRank(u.id)),boon=eliteBoonHud(),html=entries.length||boon?'<div class="buff-icon-strip">'+entries.map(u=>'<button type="button" class="buff-icon" data-codex-entry="'+u.codex+'" aria-label="'+u.name+', rank '+waveRank(u.id)+'" data-hint="'+u.name+' · '+powerCompact(u.id,waveRank(u.id))+'">'+artHTML(u.art)+'<b>'+waveRank(u.id)+'</b></button>').join('')+boon+'</div>':'';if(buffHost.dataset.html!==html){buffHost.innerHTML=html;buffHost.dataset.html=html;}}
 renderAmmunitionHud();refreshRareEliteUI();
 refreshSystemsUI();
}
function refreshPresentationUI(){
 if(!presentationInstalled)return;
 const combat=game.scene==='combat',sk=SKILLS[game.scene];document.querySelector('.hud-brand').textContent=combat?biome().name:sk?.name||'Camp';
 $('drawerKicker').classList.add('sr-only');
 const hold=$('skillHold'),art=sk?'action-'+game.scene:'action-mine',img=hold.querySelector('.hold-art');if(img&&img.dataset.art!==art){img.src=iconAsset(art);img.dataset.art=art;}
 const progress=parseFloat($('activeProgress').style.width)||0;hold.style.setProperty('--work-progress',progress+'%');
 const count=hold.querySelector('.hold-yield');if(count&&sk)count.textContent='+'+skillYield(game.scene);
 if($('loadoutWeaponName')){$('loadoutWeaponName').textContent=weaponDisplayName();$('loadoutArmorName').textContent=armorLoadout()?.name||'Travel clothes';}
 refreshMobileUI();refreshBossCall();
 const nudge=$('skillsNudge');if(nudge){nudge.querySelector('strong').textContent='Forge a weapon';nudge.querySelector('p').textContent='';$('skillsNudgeOpen').textContent='Skills '+String.fromCharCode(8250);}
 const idleNudge=$('idleUnlockNudge');
 if(idleNudge){
  const second=idleSlotsUnlocked()>1;
  idleNudge.querySelector('strong').textContent=second?'Second idle slot':'Idle unlocked';
  idleNudge.querySelector('p').textContent='';
  $('idleNudgeOpen').textContent=second?(idleRoster().some(Boolean)?'Add another job ›':'Choose jobs ›'):'Select idle task ›';
  if(second)$('idleNudgeOpen').setAttribute('aria-label','Choose idle jobs. Two can run together.');
  else $('idleNudgeOpen').removeAttribute('aria-label');
 }
 $('hudWeapon').title=weaponDps(data.weaponType,{run:true}).toFixed(1)+' DPS';$('hudWeapon').dataset.hint='Equipment · '+weaponDps(data.weaponType,{run:true}).toFixed(1)+' DPS';
 if(combat){const phase=game.phase,html=phase>=0&&phase<6?'<b>Wave '+(phase+1)+'</b>'+Array.from({length:6},(_,i)=>'<i class="'+(i<phase?'complete':i===phase?'current':'')+'">'+uiIcon(i%2?'shield':'sword')+'</i>').join('')+(phase%2===0?'<span>'+game.phaseKills+' / '+game.phaseTarget+'</span>':''):'';if($('phaseBadge').innerHTML!==html)$('phaseBadge').innerHTML=html;$('phaseBadge').setAttribute('aria-label',phase>=0&&phase<6?'Encounter '+(phase+1)+' of 6'+(phase%2===0?' · '+game.phaseKills+' of '+game.phaseTarget+' defeated':''):'Ready');}
 refreshWorkNavigation();refreshProgressionHud();refreshProgressionGuide();
 if(sk){
  const rect=canvas.getBoundingClientRect(),rail={right:0,bottom:0};
  for(const id of ['trackedRecipe','trackedNextStep','idleWarning','firstRefinementHint']){
   const box=$(id)?.getBoundingClientRect();
   if(!box?.width||!box.height)continue;
   rail.right=Math.max(rail.right,(box.right-rect.left)*game.viewWidth/Math.max(1,rect.width));
   rail.bottom=Math.max(rail.bottom,(box.bottom-rect.top)*game.viewHeight/Math.max(1,rect.height));
  }
  game.workRail=rail;
 }
}

function hideUiTooltip(){clearTimeout(uiTooltipTimer);$('uiTooltip')?.classList.add('hidden');}
function showUiTooltip(el){
 const tooltip=$('uiTooltip');if(!tooltip||!el.isConnected)return;const label=el.dataset.hint;if(!label)return;tooltip.textContent=label;tooltip.classList.remove('hidden');const r=el.getBoundingClientRect(),b=tooltip.getBoundingClientRect();let left=r.left+r.width/2-b.width/2,top=r.bottom+7;if(top+b.height>innerHeight-10)top=r.top-b.height-7;tooltip.style.left=Math.max(8,Math.min(innerWidth-b.width-8,left))+'px';tooltip.style.top=Math.max(8,top)+'px';
}
function installPresentationUI(){
 if(presentationInstalled)return;presentationInstalled=true;document.body.classList.add('player-ui');
 $('drawerClose').innerHTML=uiIcon('close');$('skillGather').innerHTML=uiIcon('grid')+'<span class="sr-only">Skills</span>';$('skillGather').setAttribute('aria-label','Skills');$('skillGather').dataset.hint='Skills';$('skillGather').onclick=()=>openWorkshop(SKILLS[game.scene]?disciplineFor(game.scene):workshopGroup,SKILLS[game.scene]?.cost?'refine':'gather');
 $('skillCraft').innerHTML=uiIcon('craft')+'<span class="sr-only">Recipes</span>';$('skillCraft').setAttribute('aria-label','Recipes');$('skillCraft').dataset.hint='Recipes';
 const hold=$('skillHold'),progress=$('activeProgress'),text=$('skillHoldText');hold.replaceChildren();const icon=document.createElement('img');icon.className='hold-art';icon.alt='';hold.append(icon,text);const yieldLabel=document.createElement('b');yieldLabel.className='hold-yield';hold.append(yieldLabel);const track=document.createElement('div');track.className='active-progress sr-only';track.append(progress);hold.append(track);
 installEquipmentSurface();
 $('helpButton').onclick=()=>showCodex('controls');
 for(const id of ['activeSkillName','activeSkillLevel','activeTool','activityDetails'])$(id)?.classList.add('sr-only');
 document.body.insertAdjacentHTML('beforeend','<div id="uiTooltip" class="ui-tooltip hidden" role="tooltip"></div>');
 document.addEventListener('click',e=>{hideUiTooltip();const book=e.target.closest('[data-codex-entry]'),source=e.target.closest('[data-activity-source]');if(book){e.preventDefault();showCodex(book.dataset.codexEntry);}else if(source){goToSource(source.dataset.activitySource);}});
 document.addEventListener('keydown',e=>{if(codexSession&&['Digit1','Digit2','Digit3'].includes(e.code)&&!e.target.matches('input,textarea,select,[contenteditable="true"]')){e.preventDefault();e.stopImmediatePropagation();}},true);
 document.addEventListener('pointerover',e=>{if(e.pointerType==='touch')return;const target=e.target.closest('[data-hint]');if(target){clearTimeout(uiTooltipTimer);uiTooltipTimer=setTimeout(()=>showUiTooltip(target),350);}});
 document.addEventListener('pointerout',e=>{if(e.target.closest('[data-hint]'))hideUiTooltip();});document.addEventListener('focusin',e=>{const target=e.target.closest('[data-hint]');if(target)showUiTooltip(target);});document.addEventListener('focusout',hideUiTooltip);document.addEventListener('scroll',hideUiTooltip,true);window.addEventListener('resize',hideUiTooltip);
 const armorPlans=CODEX_ITEMS.find(e=>e.id==='permanent_armor');if(armorPlans){armorPlans.name='Armor';armorPlans.cat='Armor';armorPlans.desc='Craft, equip and reinforce armor sets.';}
 installMobileUI();installAutoBattleUI();installWorkshopUI();installRestorationUI();installDelveTravelUI();installRareEliteUI();installProgressionGuidance();installCurrentGuides();refreshPresentationUI();
}
function drawAvatarPreview(){
 const preview=$('avatarPreview');if(!preview)return;
 const hd=d3InspectPortrait(preview,.28,false),button=$('gearInspectOpen');if(button)button.hidden=!hd;
 if(!hd){delete preview.dataset.sculpturePortrait;preview.dataset.renderMode='classic';const c=preview.getContext('2d'),r=preview.getBoundingClientRect(),dpr=Math.min(2,devicePixelRatio||1),w=Math.max(1,Math.round(r.width*dpr)),h=Math.max(1,Math.round(r.height*dpr));if(preview.width!==w||preview.height!==h){preview.width=w;preview.height=h;}c.setTransform(w/220,0,0,h/190,0,0);c.clearRect(0,0,220,190);DeepwellAvatar.render(c,{x:84,y:177,scale:DeepwellAvatar.appearance(data).head==='hair'?1.30:1.20,time:game.frame,pose:'idle',data});}
 d3InspectFrame();
}
function presentationResourceImage(key){
 if(!presentationResourceImages.has(key)){const im=new Image();im.src=iconAsset(RESOURCE_ART[key]||'relic');presentationResourceImages.set(key,im);}return presentationResourceImages.get(key);
}
