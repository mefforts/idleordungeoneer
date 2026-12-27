/* Active discoveries reward attention without changing idle/offline clocks. */
const SKILL_BONUS_RARITIES=Object.freeze([
 {id:'common',name:'Common',chance:.65,speed:.35,seconds:6,color:'#d5d8b0',mark:'Ⅰ'},
 {id:'uncommon',name:'Uncommon',chance:.24,speed:.50,seconds:8,color:'#91d9ae',mark:'Ⅱ'},
 {id:'rare',name:'Rare',chance:.09,speed:.75,seconds:10,color:'#9bc9f0',mark:'Ⅲ'},
 {id:'very-rare',name:'Very rare',chance:.02,speed:1,seconds:15,color:'#dfb1ed',mark:'Ⅳ'}
]);
function rollSkillBonusRarity(){let roll=Math.random();for(const rarity of SKILL_BONUS_RARITIES){roll-=rarity.chance;if(roll<0)return rarity;}return SKILL_BONUS_RARITIES.at(-1);}
function normalizeSkillingBuffs(){
 const valid=new Map();for(const item of Array.isArray(data.skillingBuffs)?data.skillingBuffs:[]){
  const rarity=SKILL_BONUS_RARITIES.find(r=>r.id===item?.rarity),left=Number(item?.left);
  if(!rarity||!SKILLS[item.key]||!Number.isFinite(left)||left<=0)continue;
  const id=item.key+':'+rarity.id;valid.set(id,{key:item.key,rarity:rarity.id,left:Math.min(rarity.seconds,Math.max(valid.get(id)?.left||0,left))});
 }data.skillingBuffs=[...valid.values()];
}
function skillBuffs(key){return (data.skillingBuffs||[]).filter(b=>b.key===key&&b.left>1e-8).map(b=>({...b,definition:SKILL_BONUS_RARITIES.find(r=>r.id===b.rarity)})).filter(b=>b.definition).sort((a,b)=>b.definition.speed-a.definition.speed);}
function skillBuffMultiplier(key){return 1+(skillBuffs(key)[0]?.definition.speed||0);}
function skillBonusReward(node){
 const rarity=SKILL_BONUS_RARITIES.find(r=>r.id===node.rarity)||SKILL_BONUS_RARITIES[0],strongest=skillBuffs(node.key)[0]?.definition.speed||0,instant=strongest>rarity.speed;
 return {rarity,instant,batches:node.windfall,amount:instant?node.windfall*(node.craft?skillYield(node.key):1):node.amount};
}
// One timing window per outcrop or spark. Node lifetime advances in visible
// seconds, independent of earned work speed and the current animation.
function strikeWindow(node,reward){
 if(reward.instant||!DISCIPLINES.blacksmithing.actions.includes(node.key)||bonusState().primed===node.key)return '';
 const age=6-node.left;
 return age<.8?'aim':age<1.9?'strike':'';
}
function showStrikeCue(node,reward){
 const stage=strikeWindow(node,reward),el=node.el;
 if(el.dataset.timing!==stage)el.dataset.timing=stage;
 if(stage==='aim'){
  const inset=reducedMotion()?3:3+3*Math.max(0,1-(6-node.left)/.8);
  el.style.setProperty('--strike-inset',-inset.toFixed(1)+'px');
 }
 return stage;
}
function placeStrikeReceipt(pop,node){
 const layer=$('skillBonusLayer'),half=pop.offsetWidth/2+4;
 const x=clamp(node.x,half,Math.max(half,layer.clientWidth-half));
 pop.style.left=x+'px';
 // A clamped edge receipt can swing in front of the smith. Use the existing
 // labor camera bounds when present; the sprite scene needs no adjustment.
 const stage=typeof delve3D==='undefined'?null:delve3D?.labor,q=stage?.layout;
 if(!q||stage.key!==node.key||!q.w||!q.h)return;
 const scale=canvas.clientWidth/q.w,unit=q.unit*scale,top=(q.feet-1.95*q.unit)*scale;
 if(Math.abs(x-q.heroX*scale)>half+.26*unit||node.y<top||node.y>top+.65*unit+pop.offsetHeight*2.3)return;
 pop.style.top=(top>165?top:top+.65*unit+pop.offsetHeight*2.3+4)+'px';
}
function activeCycleStart(key,now){
 const state=bonusState();
 if(state.primed!==key)return now;
 // Only activeSkill can spend this, after a successful, ingredient-paid hit.
 // Backdate this one cooldown, never advance the shared clock or idle timers.
 state.primed='';
 return now-skillInterval(key)*250;
}
function refreshSkillBonusOffer(node){
 const reward=skillBonusReward(node),rarity=reward.rarity,skill=SKILLS[node.key],effect=reward.instant?(node.craft?'Instantly craft up to ':'+')+reward.amount+' '+skill.item+(node.craft?' using available ingredients':' instantly'):'+'+Math.round(rarity.speed*100)+'% '+(node.craft?'crafting':'gathering')+' speed for '+rarity.seconds+' seconds of active work',signature=(reward.instant?'resource:':'speed:')+effect;
 const stage=showStrikeCue(node,reward),timing=stage==='strike'?' · Strike now for a 25% head start on the next cycle':stage==='aim'?' · Wait for Strike to start the next cycle 25% ahead':'';
 if(node.el.dataset.effect===signature&&node.el.dataset.prompt===stage)return;
 node.el.dataset.prompt=stage;
 node.el.dataset.effect=signature;node.el.dataset.reward=reward.instant?'resource':'speed';const badge=node.el.querySelector(':scope > span');if(reward.instant)badge.innerHTML=artHTML(RESOURCE_ART[skill.resource])+(node.craft?'≤':'+')+reward.amount;else badge.textContent='+'+Math.round(rarity.speed*100)+'% · '+rarity.seconds+'s';
 node.el.setAttribute('aria-label',rarity.name+' '+BONUS_DEFS[node.key].name+': '+effect+(reward.instant?' · stronger speed bonus already active':node.craft?'':', plus '+node.amount+' '+skill.item)+timing);node.el.title=effect+' · tap or drag across'+timing;
}
function instantlyRefineSkill(key,batches){
 let amount=0;for(let i=0;i<Math.min(5,Math.max(0,Math.floor(batches)));i++){const made=produce(key,true);if(!made)break;amount+=made;}return amount;
}
function grantSkillBuff(key,rarity){
 if(!data.skillingBuffs)data.skillingBuffs=[];
 const existing=data.skillingBuffs.find(b=>b.key===key&&b.rarity===rarity.id);
 if(existing)existing.left=rarity.seconds;else data.skillingBuffs.push({key,rarity:rarity.id,left:rarity.seconds});
}
function activeSkillCanAdvance(key){return key===game.scene&&bonusEligible()&&canUseSkill(key)&&hasIngredients(skillCost(key));}
function advanceSkillWork(seconds,speed=skillingTimeMultiplier()){
 let left=Math.max(0,seconds);
 // Split at expiries: a bonus never accelerates time after its own deadline.
 while(left>1e-9){
  const key=game.holdSkill,working=!!key&&activeSkillCanAdvance(key),buffs=working?skillBuffs(key):[],step=Math.min(left,.1,...buffs.map(b=>b.left)),multiplier=buffs[0]?1+buffs[0].definition.speed:1;
  advanceActiveWork(step*speed*multiplier);left-=step;
  if(working)for(const buff of data.skillingBuffs||[])if(buff.key===key)buff.left=Math.max(0,buff.left-step);
  data.skillingBuffs=(data.skillingBuffs||[]).filter(b=>b.left>1e-8);
 }
}
function beginSkillBonusReaction(key,rarity,origin){
 game.workBonusSerial=(game.workBonusSerial||0)+1;
 game.workBonusReaction={key,age:0,duration:rarity.speed>=.75?1.6:1.35,variant:game.workBonusSerial%2,rarity:rarity.id,color:rarity.color,origin:origin?{x:origin.x,y:origin.y}:null};
}
function tickSkillBonusReaction(dt){
 const reaction=game.workBonusReaction;if(!reaction)return;
 reaction.age+=dt;if(reaction.age>=reaction.duration||reaction.key!==game.scene)game.workBonusReaction=null;
}
function skillBuffLabel(buff){return buff.definition.name+' · +'+Math.round(buff.definition.speed*100)+'% work speed · '+buff.left.toFixed(1)+'s of active work remaining';}
function refreshSkillBuffUI(){
 const host=$('skillWorkBuff');if(!host)return;const key=game.scene,buffs=SKILLS[key]?skillBuffs(key):[],buff=buffs[0];
 for(const node of bonusState().nodes)refreshSkillBonusOffer(node);
 host.classList.toggle('hidden',!buff);if(!buff){if(document.activeElement===host)$('skillHold').focus({preventScroll:true});return;}
 const rarity=buff.definition,working=game.holdSkill===key&&activeSkillCanAdvance(key);
 host.style.setProperty('--skill-rarity',rarity.color);host.dataset.rarity=rarity.id;
 host.querySelector('b').textContent='+'+Math.round(rarity.speed*100)+'% '+(SKILLS[key].cost||key==='ward'?'crafting':'gathering')+' speed';
 host.querySelector('small').textContent=buff.left.toFixed(1)+'s'+(bonusState().primed===key?(working?'':' paused')+' · Strike ready':' remaining'+(working?'':' · paused'));
 host.querySelector('i').style.width=Math.min(100,buff.left/rarity.seconds*100)+'%';
 host.setAttribute('aria-label',skillBuffLabel(buff)+(working?'':'. Paused until you work.')+(bonusState().primed===key?' Your next active action starts a cycle 25% ahead.':''));
}
function showSkillBuffDetails(){
 const key=game.scene,buffs=skillBuffs(key);if(!buffs.length)return;
 showOverlay('<p class="overlay-kicker">ACTIVE SKILLING BONUS</p><h2>'+SKILLS[key].name+'</h2>'+codexRuleList(buffs.map(b=>['+'+Math.round(b.definition.speed*100)+'% speed',b.left.toFixed(1)+'s remaining']))+'<p>The strongest bonus applies. Timers count real seconds of active work in this activity. Equal pickups refresh it; stronger pickups improve it. Weaker gathering pickups give 1–5 resources. Weaker refining pickups instantly complete up to five normal recipe batches, consuming available ingredients and stopping when the next batch is unaffordable. The receipt shows the actual output, including each recipe’s normal batch yield. Idling and offline work keep their normal rate.</p><button type="button" class="primary-button" id="skillBuffReturn">Return to work</button>','skill-buff');
 $('skillBuffReturn').onclick=()=>{hideOverlay();$('skillHold').focus({preventScroll:true});};
}
