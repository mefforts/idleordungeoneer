/* One item supplies ten seconds of combat firing time, independently per weapon. */
const AMMUNITION_SECONDS=10,AMMUNITION_TARGET=48,BASIC_SHOT_POWER=.5;
function normalizeAmmunition(){
 const old=data.ammoCharges||{};data.ammoCharges=Object.fromEntries(['arrows','runes'].map(key=>[key,Math.max(0,Math.min(AMMUNITION_SECONDS,Number(old[key])||0))]));
}
function ammunitionResource(){return data.weaponType==='bow'?'arrows':data.weaponType==='staff'?'runes':'';}
function ammunitionCharge(key=ammunitionResource()){return Math.max(0,Number(data.ammoCharges?.[key])||0);}
function basicShotOnly(key=ammunitionResource()){
 return !!key&&ammunitionCharge(key)<=1e-8&&(data[key]||0)<1;
}
function basicShotLabel(){return Math.round(BASIC_SHOT_POWER*100)+'% power';}
function loadAmmunition(key){
 if(ammunitionCharge(key)>1e-8)return true;if((data[key]||0)<1)return false;
 data[key]--;data.ammoCharges[key]=AMMUNITION_SECONDS;return true;
}
function tickAmmunition(dt){
 const key=ammunitionResource();if(!key||ammunitionCharge(key)<=0)return;
 const p=game.player,reach=attackReach();
 if(combatTargets().some(enemy=>bodyDistance(enemy,p.x,p.y)<reach))data.ammoCharges[key]=Math.max(0,ammunitionCharge(key)-dt);
}
function renderAmmunitionHud(){
 const host=$('ammoNotice'),key=ammunitionResource(),visible=game.scene==='combat'&&!!key;if(!host)return;host.classList.toggle('hidden',!visible);if(!visible)return;
 const charge=ammunitionCharge(key),reserve=Math.floor(data[key]||0),seconds=charge>1e-8?Math.ceil(charge*10)/10:0,total=Math.ceil(reserve*AMMUNITION_SECONDS+seconds),basic=basicShotOnly(key);
 const label=RESOURCE_LABEL[key]+' · '+(basic?'Empty · Basic shots at '+basicShotLabel():format(reserve)+' in reserve · '+seconds.toFixed(1)+'s loaded · '+total+'s total firing time');
 const html=artHTML(RESOURCE_ART[key])+(basic?'<span>'+basicShotLabel()+'</span>':'<span>'+uiCompact(reserve)+'</span><small>'+uiCompact(total)+'s</small>');
 if(host.dataset.html!==html){host.innerHTML=html;host.dataset.html=html;}
 host.classList.toggle('is-empty',basic);host.classList.toggle('is-low',!basic&&total<60);
 host.setAttribute('aria-label',label+' · Open supplies');
 host.dataset.hint=label+' · Each supplies '+AMMUNITION_SECONDS+'s at full power';
 host.onclick=()=>{
  // Looking at a low reserve should never cancel an unrelated tracked order.
  if(data.craftGoal&&!String(data.craftGoal).startsWith('ammo:'+key+':'))openWorkshop(key==='arrows'?'woodworking':'warding','equipment');
  else trackAmmunition(key);
 };
}
