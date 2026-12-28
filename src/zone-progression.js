/* Three authored equipment tiers. Combat power is finite; skill dedication adds
   a small, explicit bonus rather than another unbounded damage multiplier. */
const TIER_LIMITS=BALANCE_CONFIG.equipment.tiers;
const ENCHANTMENT=BALANCE_CONFIG.equipment.enchantment;
const TIER_RESOURCES=BALANCE_CATALOG.tierResourceKeys;
const TIER_PROMOTION_COSTS=BALANCE_CONFIG.equipment.promotionCosts[2];
const WEAPON_RIGS={sword:{height:57,grip:[.49,.85]},shield:{height:33,grip:[.5,.5]},polearm:{height:104,grip:[.19,.79]},greatsword:{height:76,grip:[.5,.84]},bow:{height:54,grip:[.16,.5],flip:true},staff:{height:80,grip:[.5,.78]}};
let workshopTier=1,tierProgressionInstalled=false,zone2CampImage=null;
function enchantmentChance(rank){return ENCHANTMENT.chances[Math.max(0,Math.min(ENCHANTMENT.chances.length-1,Math.floor(Number(rank)||0)))];}
function tier2Unlocked(){return data.cleared>=zoneEnd(0)||data.floor>=zoneStart(1);}
function styleTier(id=combatStyle()){return Math.max(1,...equipmentTiers().filter(tier=>tier<=Number(data.styles?.[id]?.tier)&&equipmentTierUnlocked(tier))); }
function styleUpgradeCap(id,kind){
 const tier=kind==='armor'?ownedArmorTier(id):styleTier(id);
 return TIER_LIMITS[tier][kind]||0;
}
function normalizeTierProgression(){
 for(const key of TIER_RESOURCES)data[key]=Math.max(0,Math.min(1e12,Number(data[key])||0));
 const legacy=data.tierProgressionVersion!==1;
 if(legacy){
  data.legacyProgressionArchive={styles:JSON.parse(JSON.stringify(data.styles)),armor:[...(data.archivedArmor||[]),...(data.ownedArmor||[])]};
 }
 normalizeRefinementRanks();
 for(const [id,s]of Object.entries(data.styles)){
  s.tier=legacy?(tier2Unlocked()&&(data.refinementRankArchive?.[id]?.weapon??s.weapon)>=10?2:1):styleTier(id);
  for(const kind of ['weapon','armor','speed','reach','enchant'])s[kind]=Math.min(styleUpgradeCap(id,kind),finiteRank(s[kind]));
 }
 data.tierProgressionVersion=1;
 if(legacy)data.zone2SkillsAnnounced=tier2Unlocked();
 if(SKILLS[data.lastSkill]?.tier>1&&!canUseSkill(data.lastSkill))data.lastSkill='mine';
}

function styleStats(id=combatStyle()){
 const s=data.styles[id],level=Math.min(50,1+Math.floor(Math.sqrt(s.xp/80))),armor=armorStats(),skillLevel=levelRange(data[DISCIPLINES[STYLE_DEFS[id].group].xp]||0).lvl;
 const proficiencyPercent=(level-1)*3/49,craftsmanshipPercent=Math.min(5,Math.max(0,skillLevel-10)*.1),weapon=id===combatStyle()?data.weaponType:s.lastWeapon;
 return {id,name:STYLE_DEFS[id].name,level,skillLevel,tier:styleTier(id),baseDamage:weaponDamageBase(WEAPON_TYPES[weapon]?weapon:STYLE_DEFS[id].weapon),
  damagePercent:proficiencyPercent+craftsmanshipPercent+(id==='magic'?armor.magic:0),proficiencyPercent,craftsmanshipPercent,
  speedPercent:Number((s.speed*BALANCE_CONFIG.equipment.speedPerRank*100).toFixed(6)),reachPercent:Number((s.reach*BALANCE_CONFIG.equipment.reachPerRank*100).toFixed(6)),armorHealth:armor.health,guardPercent:armor.guard,movePercent:armor.move};
}
function earnStyleXp(amount,id=combatStyle()){
 const before=styleStats(id).level;data.styles[id].xp+=amount;
 if(styleStats(id).level>before)toast(STYLE_DEFS[id].name+' proficiency '+styleStats(id).level,'Combat proficiency adds up to 3% damage. Dedicated skilling adds up to another 5%.');
}
function armorStats(){
 const set=armorLoadout(),rank=set?Math.min(TIER_LIMITS[set.tier].armor,data.styles[set.style].armor):0,r=BALANCE_CONFIG.equipment.reinforcement;
 return {set,rank,health:set?set.health+rank*r.healthPerRank:0,guard:set?(set.style==='melee'?set.perk:0)+rank*r.guardPerRank:0,move:set?.style==='ranged'?set.perk:0,magic:set?.style==='magic'?set.perk:0};
}
function weaponArtTier(id=data.weaponType){return styleTier(styleForWeapon(id));}
function describeEquipment(d){
 const a=ARMOR_SETS[d.equippedArmor],s=d.styles?.[styleForWeapon(d.weaponType)]||{};
 return {armor:a||null,style:a?.style||'travel',tier:a?.tier||0,weaponTier:Math.max(1,Math.min(maximumEquipmentTier(),Number(s.tier)||1))};
}





function paintEquipmentWeapon(c,d,type,pose={x:0,y:0,angle:0}){
 const actual=type||d.weaponType,a=equipmentRegion(d,'weapons',actual),rig=WEAPON_RIGS[actual];if(!a||!rig)return false;
 const [x,y,w,h]=a.region,height=rig.height,width=height*w/h;
 c.save();c.translate(pose.x,pose.y);c.rotate(pose.angle||0);if(rig.flip)c.scale(-1,1);
 if(actual==='bow'){
  const left=-rig.grip[0]*width,top=-rig.grip[1]*height;
  c.beginPath();c.moveTo(left,top);c.lineTo(left+width,top);c.lineTo(left+width*.84,top+height*.1);c.lineTo(left+width*.84,top+height*.9);c.lineTo(left+width,top+height);c.lineTo(left,top+height);c.closePath();c.clip();
 }
 c.drawImage(a.image,x,y,w,h,-rig.grip[0]*width,-rig.grip[1]*height,width,height);c.restore();return true;
}
function promoteStyle(id,voucher){
 if(!STYLE_DEFS[id]||styleTier(id)>=maximumEquipmentTier())return false;const p=promotionDetails(id);
 if(!equipmentTierUnlocked(p.tier)){toast(p.name+' locked',equipmentTierGate(p.tier));return false;}
 if(data.styles[id].weapon<p.rank||weaponCraftLevel(STYLE_DEFS[id].weapon)<p.level){toast('Finish your '+TIER_LIMITS[p.tier-1].name+' training',(p.rank?'Refinement '+p.rank+' and ':'')+DISCIPLINES[STYLE_DEFS[id].group].name+' level '+p.level+'.');return false;}
 if(!(voucher===undefined?spendAtStation(p.cost,STYLE_DEFS[id].group):spendUpgradeVoucher('promotion:'+id,voucher)))return false;
 data.styles[id].tier=p.tier;data.styles[id].weapon=0;equipmentWorkXp(id,'promotion');if(data.craftGoal==='promotion:'+id)data.craftGoal='';projectCombatStyle();codexDiscover(p.tier===3?'unlock_mithril':'unlock_steel');
 toast(STYLE_DEFS[id].name+' upgraded to '+p.name,'Refinement 1–'+TIER_LIMITS[p.tier].weapon+' unlocked');save();refreshUI();renderDisciplineDrawer();return true;
}
function styleUpgradeBase(id,kind,rank=data.styles[id][kind]||0){
 const tier=kind==='armor'?ownedArmorTier(id):styleTier(id);
 return {...styleUpgradeMaterials(id,kind,rank),...(upgradeZoneMaterialCost(tier,kind,rank)?{zoneMaterials:1}:{})};
}

function craftStyleUpgrade(id,kind,voucher){
 if(!STYLE_DEFS[id]||!['weapon','armor','enchant','speed','reach'].includes(kind))return false;
 const s=data.styles[id],cap=styleUpgradeCap(id,kind);if(s[kind]>=cap){toast(TIER_LIMITS[styleTier(id)].name+' limit reached',styleTier(id)===1?'Clear Zone 1 and upgrade this style to Steel for the next tier.':styleTier(id)===2?'Complete Zone 3 and train to level 20, then promote this style to Mithril for the next tier.':'This is the current Mithril upgrade limit.');return false;}
 if(kind==='armor'&&!data.ownedArmor.some(key=>ARMOR_SETS[key]?.style===id)){toast('Craft an armor set first','Choose a '+ARMOR_STYLES[id].label+' set above.');return false;}
 if(!(voucher===undefined?spendAtStation(styleUpgradeBase(id,kind),upgradeGroup(id,kind)):spendUpgradeVoucher('upgrade:'+id+':'+kind,voucher)))return false;
 // The pin names a kind, not its rank. Clear only the fulfilled target
 // before the new rank can be saved or interpreted as another order.
 if(data.craftGoal==='upgrade:'+id+':'+kind)data.craftGoal='';
 const oldMax=game.player.maxHp;s[kind]++;equipmentWorkXp(id,kind);if(kind==='weapon'){data.firstWeaponCrafted=true;announceWeaponUpgradeTip();}projectCombatStyle();game.player.maxHp=maxHp()+waveVitality();
 if(kind==='armor'&&armorLoadout()?.style===id)game.player.hp=Math.min(game.player.maxHp,game.player.hp+Math.max(0,game.player.maxHp-oldMax));
 if(kind==='enchant')codexDiscover('permanent_enchant');
 toast(STYLE_DEFS[id].name+' '+{weapon:'refinement',armor:'reinforcement',enchant:'enchantment',speed:'attack speed',reach:'reach'}[kind]+' '+s[kind]+' / '+cap,'Permanent '+STYLE_DEFS[id].name+' progression · '+TIER_LIMITS[styleTier(id)].name+' tier');
 save();refreshUI();renderDisciplineDrawer();return true;
}
function canUseSkill(key){const s=SKILLS[key];if(!s)return false;const tier=s.tier||1,required=s.requiredLevel||(['silverMine','silverSmelt'].includes(key)?10:equipmentTierSkillLevel(tier));return equipmentTierUnlocked(tier)&&disciplineLevel(disciplineFor(key))>=required;}
function skillLockReason(key){if(canUseSkill(key))return 'Available';const s=SKILLS[key],tier=s?.tier||1,group=DISCIPLINES[disciplineFor(key)],level=s?.requiredLevel||(['silverMine','silverSmelt'].includes(key)?10:equipmentTierSkillLevel(tier));return [!equipmentTierUnlocked(tier)?equipmentTierGate(tier):'',disciplineLevel(disciplineFor(key))<level?group.name+' level '+level:''].filter(Boolean).join(' · ');}




function refinementForTarget(id,target=zoneBalance().dps){
 const cap=styleUpgradeCap(styleForWeapon(id),'weapon'),stats=styleStats(styleForWeapon(id)),w=WEAPON_TYPES[id];
 for(let r=0;r<=cap;r++)if(weaponDamageBase(id,r)*w.power*(1+stats.damagePercent/100)*(1+stats.speedPercent/100)/w.cooldown*1.05>=target)return r;
 return null;
}

function skillMenuState(){return JSON.stringify([workshopTier,workshopGroup,workshopView,styleBench,recipeCategory,data.floor,data.cleared,data.weaponType,data.equipmentVersion,data.ownedArmor,data.equippedArmor,data.styles,data.tools,data.toolRefinements,data.trinketRefinements,data.specificVouchers,data.stationLevels,data.stationCredits,data.stationSaved,data.workshopPaths,data.weaponForms,data.craftGoal,idleRoster(),data.ironOrder?.left,data.awaySupplies?.active,data.idleNoticeSlots,game.pendingIdleSkill,...Object.keys(RESOURCE_LABEL).map(k=>data[k]),...Object.values(DISCIPLINES).map(d=>data[d.xp])]);}

function enterActivity(key){
 if(!SKILLS[key])return false;if(!canUseSkill(key)){toast('Activity locked',skillLockReason(key));return false;}
 workshopTier=SKILLS[key].tier||1;closeDrawer();hideOverlay();setScene(key,false);game.menuPaused=!!game.manualPaused;updatePauseHud();save();return true;
}
function goalDetails(action){
 const [type,id,quantity]=String(action||'').split(':');
 if(type==='ammo'&&['arrows','runes'].includes(id)){
  const target=Math.max(1,Math.min(100000,Math.floor(Number(quantity)||30)));
  const seconds=target*AMMUNITION_SECONDS,duration=seconds%60?seconds+'s':(seconds/60)+' min';
  return {name:(id==='arrows'?'Arrows':'Runes')+' · '+duration+' supply',art:RESOURCE_ART[id],cost:{[id]:target},target,group:id==='arrows'?'woodworking':'warding',view:'refine',done:(data[id]||0)>=target};
 }
 if(type==='promotion'&&STYLE_DEFS[id]){const p=promotionDetails(id);return {name:STYLE_DEFS[id].name+' '+p.name+' promotion',art:'codex-'+(p.tier===3?'unlock_mithril':'unlock_steel'),cost:stationCost(p.cost||{},STYLE_DEFS[id].group),baseCost:p.cost||{},group:STYLE_DEFS[id].group,view:'equipment',done:styleTier(id)>=maximumEquipmentTier()};}
 if(type==='armor'&&ARMOR_SETS[id]){const a=ARMOR_SETS[id];return {name:a.name,art:a.art,cost:armorRecipeCost(id),baseCost:a.cost,group:a.group,view:'equipment',done:data.ownedArmor.includes(id)};}
 return legacyGoalDetails(action);
}
function installTierProgressionUI(){
 if(tierProgressionInstalled)return;tierProgressionInstalled=true;
 for(const [key,sk]of Object.entries(SKILLS).filter(([,s])=>s.tier>=2||s.workPose==='clean')){
  if($(key+'Panel'))continue;const panel=document.createElement('section');panel.className='panel';panel.id=key+'Panel';panel.setAttribute('aria-label',sk.name);$('gameDrawer').append(panel);
  BONUS_DEFS[key]={name:sk.name+' bonus',art:key==='relicClean'?'rough-opal':'action-'+key};
 }
 TOOL_DEFS.pickaxe.skills.push('coal','mithrilMine');TOOL_DEFS.hatchet.skills.push('willow','yew');TOOL_DEFS.mattock.skills.push('ancientScavenge','cleanAncient','garnetSearch','relicClean','deepScavenge','restoreEnchanted','sapphireSearch');
 for(const key of TIER_RESOURCES)if(!CODEX_ITEMS.some(a=>a.id==='resource_'+key))CODEX_ITEMS.push({id:'resource_'+key,cat:'Materials',name:RESOURCE_LABEL[key],desc:equipmentTierGate(SKILLS[RESOURCE_SOURCE[key]].tier)+' material · '+SKILLS[RESOURCE_SOURCE[key]].name+' · '+(SKILLS[RESOURCE_SOURCE[key]].cost?Object.entries(SKILLS[RESOURCE_SOURCE[key]].cost).map(([k,n])=>n+' '+RESOURCE_LABEL[k]).join(' + '):'Gather directly')});
 for(const [id,sk]of Object.entries(SKILLS).filter(([,s])=>s.tier>=2))CODEX_ITEMS.push({id:'skill_'+id,cat:'Skills',name:sk.name,desc:equipmentTierGate(sk.tier)+' and '+DISCIPLINES[disciplineFor(id)].name+' level '+((sk.tier-1)*10)+' · '+sk.item});
 CODEX_ITEMS.push({id:'unlock_mithril',cat:'Weapons',name:'Mithril tier',desc:'Complete Zone 3 and train the matching discipline to level 20. Promote an owned Steel style; craft the blue ranged, green Mage or Mithril melee set separately.'});
 CODEX_ITEMS.push({id:'unlock_steel',cat:'Weapons',name:'Steel tier',desc:'Clear Zone 1, finish Iron refinement 3, train crafting to level 10 and promote a combat style. Steel has 12 refinements with growing costs.'});
 zone2CampImage=new Image();zone2CampImage.src=iconAsset('zone2-gathering');
 $('consolidatedSkills').addEventListener('click',e=>{const promote=e.target.closest('[data-promote-style]'),tier=e.target.closest('[data-workshop-tier]');if(promote&&!promote.disabled)promoteStyle(promote.dataset.promoteStyle);if(tier){workshopTier=Number(tier.dataset.workshopTier);renderDisciplineDrawer();}});
}
function refreshTierProgressionUI(){
 if(!tierProgressionInstalled)return;
 if(equipmentTierUnlocked(3)&&!data.mithrilSkillsAnnounced){data.mithrilSkillsAnnounced=true;toast('Tier 3 equipment available','Mithril melee, blue ranged and green Mage gear. Matching discipline level 20 is required.');}
 if(zoneNumber()===2&&!data.cryptWarningSeen&&game.scene==='combat'&&game.status==='running'&&!game.menuPaused&&!game.manualPaused&&!game.boss&&$('overlay').classList.contains('hidden')){data.cryptWarningSeen=true;toast('The Hollow Crypt','Fallen foes awaken as pursuing souls. Keep moving, and dash across expanding bone rings.');save();}
 if(tier2Unlocked()&&!data.zone2SkillsAnnounced){data.zone2SkillsAnnounced=true;toast('Zone 2 skilling unlocked','Tier 2 recipes are visible in Skills. Each needs level 10 in its matching discipline as well as Zone 2 access.');}
 const key=game.scene;if(SKILLS[key]?.tier>=2){
  $('activeTool').textContent=({mithrilSmelt:'Smithing hammer',mithrilFletch:'Fletching knife',verdantWeave:'Weaving shuttle',verdantRune:'Engraving burin',sapphireCut:'Jeweler’s chisel',steelSmelt:'Smithing hammer',steelFletch:'Fletching knife',aetherWeave:'Weaving shuttle',greaterRune:'Engraving burin',garnetCut:'Jeweler’s chisel'})[key]||TOOL_DEFS[toolForSkill(key)]?.name||'Prospecting mattock';
 }
 if(SKILLS[game.scene]?.workPose==='clean')$('activeTool').textContent='Restoration brush';
}

function defaults(){return {oathRecords:{},autoBattle:false,autoBattleProfile:"balanced",skillXpCurveVersion:0,preparationEconomyVersion:1,preparationEconomyCredit:0,lootPresentationVersion:1,upgradeVouchers:{iron:0,steel:0},voucherRolls:{},lootHistory:[],timeProgressionVersion:1,timeMilestones:0,timeRates:null,legacyDungeoneeringLevel:0,zoneLayoutVersion:1,tierProgressionVersion:0,coal:0,steelBars:0,willowLogs:0,ancientSalvage:0,ancientFragments:0,garnets:0,cutGarnets:0,runicCloth:0,progressionVersion:3,firstWeaponCrafted:false,eliteSpoils:[],eliteSpoilsSequence:0,eliteBoon:null,eliteBoons:null,eliteBoonSequence:0,weaponUpgradeTipSeen:false,firstMasteryTipSeen:false,essenceEnchantTipSeen:false,combatLanguageTipSeen:false,zone2TravelTipSeen:false,masteryRewardVersion:0,earlyMasteryClaimed:false,zoneAbilityVersion:0,styles:null,tools:{},stationLevels:{},stationCredits:{},stationSaved:{},goldHighWater:45,skillsNudgeSeen:false,idleNoticeSlots:0,idleFirstAssigned:false,floor:1,cleared:0,mastery:{},biomeLoot:{},gold:45,essence:0,ore:0,bars:0,weapon:0,armor:0,enchant:0,weaponType:'sword',unlockedWeapons:['sword'],zone:null,zoneShopVersion:0,zoneShops:{},dungeonShopVersion:0,dungeonShops:{},dungeoneeringXp:0,dungeonMastery:null,miningXp:0,smithingXp:0,miningTimer:0,forgeTimer:0,logs:0,arrows:0,ammoCharges:{arrows:0,runes:0},cloth:0,runes:0,scraps:0,scavengeXp:0,scavengingXp:0,scavengeDry:0,silverOre:0,silverBars:0,opals:0,cutOpals:0,artisanXp:0,artisanDisciplineXp:0,trinkets:[],equippedRing:'',equippedRings:[],equippedAmulet:'',devSpeedUnlocked:false,devTravelUnlocked:false,delveGoldRemainder:0,woodXp:0,fletchXp:0,wardXp:0,runeXp:0,idleJobs:[],jobTimers:{},skillBoosts:{},discovered:{},tutorialSeen:false,onboardingDone:false,masteryIntroSeen:false,blacksmithXp:0,woodworkingXp:0,wardingSkillXp:0,lastSkill:'mine',skillAutoReturn:false,custom:DeepwellAvatar.normalizeCustom(),savedAt:Date.now()};}



function setScene(scene,force=true){if(eliteRewardOpen())return false;resetArenaTouch(true);clearSkillBonuses();if(!$('skillQuickPicker').classList.contains('hidden'))closeSkillPicker();
 if(scene==='codex'){showCodex();return}if(!['combat',...SKILL_KEYS].includes(scene))return;if(SKILLS[scene]&&!canUseSkill(scene)){toast('Activity locked',skillLockReason(scene));return;}
 game.holdSkill=null;closeResourcePicker();game.scene=scene;
 if(scene==='combat')game.campEntryPause=false;if(SKILLS[scene])codexDiscover('skill_'+scene);
 document.querySelectorAll('.tab').forEach(t=>t.classList.toggle('active',t.dataset.tab===scene));
 for(const key of ['combat',...SKILL_KEYS])$(key+'Panel').classList.toggle('panel-active',!drawerKind&&key===scene||drawerKind==='gear'&&key==='combat');
 $('stageWrap').dataset.scene=scene;$('campStrip').classList.toggle('hidden',scene!=='combat');$('announcement').classList.toggle('hidden',scene!=='combat'||game.announcementTime<=0);$('combatTopHUD').classList.toggle('hidden',scene!=='combat');$('bossHud').classList.toggle('hidden',scene!=='combat'||!game.boss);$('joystickZone').classList.toggle('hidden',scene!=='combat');$('dashButton').classList.toggle('hidden',scene!=='combat');
 const sk=SKILLS[scene];$('ambientCaption').textContent=scene==='combat'?'DEFEAT · DISCOVER · DESCEND':DISCIPLINES[disciplineFor(scene)].name.toUpperCase()+' · HOLD TO PRODUCE';
 $('skillActionBar').classList.toggle('hidden',scene==='combat');$('arenaBottomActions').classList.toggle('hidden',scene!=='combat');$('quickPause').classList.toggle('hidden',scene!=='combat');updatePauseHud();
 if(sk){data.lastSkill=scene;codexDiscover('discipline_'+disciplineFor(scene));}
 $('sceneEyebrow').textContent=scene==='combat'?biomeLabel():'THE LIVING CAMP';$('sceneTitle').textContent=scene==='combat'?biome().name:DISCIPLINES[disciplineFor(scene)].name;
 $('sceneSubtitle').textContent=scene==='combat'?'Zone '+(zoneNumber()+1)+' · stage '+zoneStage()+'/'+zoneFloorCount()+' · '+biomeDetail()+' · '+floorModifier():'✋ Hold scene to work · ◷ Full idle slot at Floor 2';$('floorPill').classList.toggle('hidden',scene!=='combat');
 $('stageStatus').textContent=scene==='combat'?'ACTIVE DELVE':idleRoster()?.includes(scene)?'◷ BACKGROUND JOB ACTIVE':'✋ ACTIVE ONLY';$('controlsText').textContent=scene==='combat'?'WASD TO MOVE · SPACE TO DASH':'HOLD THE SCENE TO WORK';
 if(force){if(scene==='combat'){if(game.status==='ready')intro();else if(game.status==='upgrade')showUpgrade();else if(game.status==='clear')showClearAgain();else if(game.status==='dead')showDeathAgain();else hideOverlay();}else hideOverlay()}
 resize();refreshUI();
}

// Visual anticipation and the real strike share target priority. The
// windup never commits a target or changes who can actually take damage.
function rankAttackTargets(p,reach){
 const ranged=isRanged();
 const targets=combatTargets().map(e=>ranged?{e,d:bodyDistance(e,p.x,p.y),point:bodyPoint(e,p.x,p.y)}:
  {e,d:meleeDistance(e,p.x,p.y),point:e}).filter(o=>o.d<reach).sort((a,b)=>a.d-b.d);
 if(!targets.length)return targets;
 if(enemyShieldMultiplier(targets[0].e)<1){const protectedEnemy=targets[0].e,index=targets.findIndex(t=>protectedEnemy.guardIds?.includes(t.e)||t.e.shieldLink?.target===protectedEnemy);if(index>0)targets.unshift(targets.splice(index,1)[0]);}
 if(game.autoBattleDriving&&game.autoDecision?.target&&enemyShieldMultiplier(targets[0].e)>=1){const index=targets.findIndex(o=>o.e===game.autoDecision.target&&enemyShieldMultiplier(o.e)>=.7);if(index>0)targets.unshift(targets.splice(index,1)[0]);}
 if(isRanged()&&p.aimTarget){const index=targets.findIndex(o=>o.e===p.aimTarget);if(index>0)targets.unshift(targets.splice(index,1)[0]);}
 return targets;
}
function attack(){
 const p=game.player,reach=attackReach(),targets=rankAttackTargets(p,reach);
 if(!targets.length)return false;
 const first=targets[0],angle=Math.atan2(first.point.y-p.y,first.point.x-p.x);
 p.facing=Math.cos(angle)<0?-1:1;p.aimFacing=p.facing;p.aimAngle=angle;p.aimTarget=first.e;
 let damage=weaponHitDamage(attackDamage());
 if(isRanged()){
  // Empty weapons still use the normal projectile, hit test and attack clock.
  // Load only after finding a target. The next stocked shot restores full power.
  if(!loadAmmunition(ammunitionResource()))damage*=BASIC_SHOT_POWER;
  p.swordStrike=null;p.attackPose=.38;p.attackAimAngle=angle;
  const socket=DeepwellAvatar.poseRig({pose:'combat',attack:1,aimAngle:localAimAngle(p.aimAngle),data}),hand=data.weaponType==='bow'?socket.main:socket.back,origin={x:p.x+hand.x*p.facing*.98,y:p.y+18+hand.y*.98},speed=data.weaponType==='bow'?360:295;
  for(let i=0;i<1+waveRank('multishot');i++){
   const target=targets[Math.min(i,targets.length-1)].e,point=bodyPoint(target,origin.x,origin.y),a=Math.atan2(point.y-origin.y,point.x-origin.x);
   game.shots.push({x:origin.x,y:origin.y,vx:Math.cos(a)*speed,vy:Math.sin(a)*speed,damage:damage*(i===0?1:.15),combatStyle:combatStyle(),life:Math.max(1.4,(reach+90)/speed),pierce:waveRank('pierce'),ricochet:data.weaponType==='staff'?waveRank('echo'):0,homing:data.weaponType==='staff'?waveRank('technique'):0,hits:new Set(),magic:data.weaponType==='staff'});
  }
 }else{
  p.attackPose=.38;p.attackAimAngle=angle;
  // Preserve the location even when this very hit removes the enemy.
  p.swordStrike=data.weaponType==='sword'&&typeof d3SwordTarget==='function'?d3SwordTarget(first.e,angle):null;
  const form=weaponForm(),maxHits=Math.max(1,(data.weaponType==='greatsword'?4:data.weaponType==='polearm'?3:1)+waveRank('cleave')+form.hits),cone=(data.weaponType==='greatsword'?1.65:data.weaponType==='polearm'?.68:1.05)*form.cone;let hits=0;
  const firstParticle=game.particles.length;
  for(const t of targets){if(hits>=maxHits)break;const a=Math.atan2(t.point.y-p.y,t.point.x-p.x),delta=Math.atan2(Math.sin(a-angle),Math.cos(a-angle));if(Math.abs(delta)>cone)continue;dealDamage(t.e,damage*(hits?.84:1),p.x,p.y);hits++;}
  game.swings.push({x:p.x,y:p.y,angle,reach,cone,life:.22,max:.22,style:data.weaponType});
  const sx=Math.cos(angle),sy=Math.sin(angle),span=reach*.48/Math.hypot(sx,sy*MELEE_DEPTH);
  burst(p.x+sx*span,p.y+sy*span,3,'#f8d7a0');
  // Keep the same particle generation and random stream in both views.
  // The native sword uses its own sparks at the actual contact instead.
  if(data.weaponType==='sword')for(let i=firstParticle;i<game.particles.length;i++){
   const bit=game.particles[i];if(bit.color==='#ffdfad'||bit.color==='#f8d7a0')bit.swordDust=true;
  }
 }
 return true;
}
function drawPlayer(p){
 if(p.dashTime>0){glow(p.x,p.y-3,64,'#86efdd9a');for(let i=1;i<=3;i++){ctx.save();ctx.globalAlpha=.2/i;ellipse(p.x-p.dashDX*i*21,p.y-p.dashDY*i*21,22,14,'#affff2');ctx.restore()}}
 DeepwellAvatar.render(ctx,{x:p.x,y:p.y+18,scale:.98,time:game.frame,pose:'combat',dash:p.dashTime>0,vx:p.vx,vy:p.vy,facing:p.facing,aimAngle:localAimAngle(p.aimAngle),attack:p.attackPose/.38,charge:data.weaponType==='bow'?clamp(1-game.attackTimer/attackCooldown(),0,1):0,hit:p.hitPose/.26,data});
}

function localAimAngle(angle=0){return Math.max(-.8,Math.min(.8,Math.atan2(Math.sin(angle),Math.abs(Math.cos(angle)))));}
function updateCombatAim(){
 const p=game.player;if(!isRanged()){p.aimTarget=null;return;}
 const reach=attackReach(),available=combatTargets(),inRange=e=>available.includes(e)&&e.hp>0&&bodyDistance(e,p.x,p.y)<reach;
 const ranked=available.filter(inRange).sort((a,b)=>(data.weaponType==='staff'&&waveRank('technique')?Number(!!(b.elite||b.boss))-Number(!!(a.elite||a.boss)):0)||bodyDistance(a,p.x,p.y)-bodyDistance(b,p.x,p.y));
 let target=data.weaponType==='staff'&&waveRank('technique')?ranked[0]:p.aimTarget&&inRange(p.aimTarget)?p.aimTarget:ranked[0];
 if(game.autoBattleDriving&&game.autoDecision?.target&&inRange(game.autoDecision.target))target=game.autoDecision.target;
 if(target&&enemyShieldMultiplier(target)<1){const source=available.find(enemy=>enemy.shieldLink?.target===target&&inRange(enemy)||target.guardIds?.includes(enemy)&&inRange(enemy));if(source)target=source;}
 if(target){const point=bodyPoint(target,p.x,p.y);p.aimTarget=target;p.aimAngle=Math.atan2(point.y-p.y,point.x-p.x);if(Math.abs(point.x-p.x)>3)p.aimFacing=point.x<p.x?-1:1;p.facing=p.aimFacing||p.facing;}
 else{p.aimTarget=null;p.aimAngle=p.facing<0?Math.PI:0;}
}
