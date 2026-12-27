// A first victory unlocks a choice, never an automatic grant of a rank.
// The permanent wallet and the temporary combat effect have separate owners.
const GUARDIAN_LESSONS=Object.freeze(['fire','frost','ward']);
function lessonDungeon(index=zoneNumber()){return dungeonForZone(index).id===dungeonForZone(0).id;}
function lessonAvailable(id){
 return GUARDIAN_LESSONS.includes(id)&&!dungeonShopFor(0).ranks[id]&&dungeonPerkUnlocked(dungeonPerk(id,0),0);
}
function normalizeGuardianLesson(){
 const s=data.guardianLesson;
 if(!s)return;
 if(s.version!==1||s.earned!==true||!(data.cleared>=1||data.seenElites?.[0]?.[0]===true)){
  delete data.guardianLesson;return;
 }
 const goal=lessonAvailable(s.goal)?s.goal:'';
 data.guardianLesson={version:1,earned:true,hidden:s.hidden===true||!!s.goal&&!goal,goal,used:s.used!==false};
}
function guardianLesson(index=zoneNumber()){
 if(!lessonDungeon(index)||!lessonDungeon()||!GUARDIAN_LESSONS.some(lessonAvailable))return null;
 if(data.guardianLesson)return data.guardianLesson;
 // A returning player's prior clear or reached checkpoint also qualifies.
 // Do not write a preference or wake the HUD until that player opts in.
 const wave=reachedAutoWave();
 if(data.cleared<1&&!(wave?.floor===1&&wave.index>=2))return null;
 return {version:1,earned:true,hidden:true,goal:'',used:false};
}
function finishGuardianLesson(){
 const practicing=!!game.guardianTrial;
 game.guardianTrial=null;
 const w=game.waveCredits;
 const unlock=!data.guardianLesson&&data.floor===1&&data.cleared===0&&game.phase===1&&game.status==='running'&&
  w?.floor===1&&w.index===1&&w.paid.boss===1&&game.phaseKills>=game.phaseTarget&&GUARDIAN_LESSONS.some(lessonAvailable);
 if(unlock)data.guardianLesson={version:1,earned:true,hidden:false,goal:'',used:false};
 // Commit completion after pending summons and released attacks have cleared.
 if(unlock||practicing)save();
}
function guardianPracticeWave(){
 const w=game.waveCredits;
 return game.status==='running'&&!game.delveVow&&!game.autoInterlude&&!game.restoringSave&&
  w?.floor===data.floor&&w.index===game.phase&&[0,2,4].includes(game.phase)&&!(game.transition>0)&&!game.phaseCleanupPending&&lessonDungeon();
}
function beginGuardianPractice(resume=''){
 const s=data.guardianLesson;
 if(!s?.goal||!guardianPracticeWave()||!lessonAvailable(s.goal))return false;
 if(s.used&&resume!==s.goal)return false;
 s.used=true;game.guardianTrial={wave:game.waveCredits,id:s.goal};
 return true;
}
function currentGuardianPractice(){
 const t=game.guardianTrial;
 return t&&t.wave===game.waveCredits&&t.wave.floor===data.floor&&t.wave.index===game.phase&&
  game.status==='running'&&!game.delveVow&&data.guardianLesson?.goal===t.id?t.id:'';
}
function checkpointGuardianPractice(){
 const id=currentGuardianPractice();
 if(id&&data.autoWave?.index===game.phase)data.autoWave.practice=id;
}
function restoreGuardianPractice(wave){
 if(wave.practice&&wave.practice===data.guardianLesson?.goal&&data.guardianLesson.used&&
    wave.floor===data.floor&&wave.index===game.phase)beginGuardianPractice(wave.practice);
}
function finishLessonPurchase(id,index){
 const s=data.guardianLesson;
 if(s?.goal===id&&lessonDungeon(index)){
  s.goal='';s.hidden=true;game.guardianTrial=null;
 }
}
function lessonAction(action){
 const s=guardianLesson(shopZone);
 if(!s||game.restoringSave||drawerKind!=='shop'||dungeonShopView!=='abilities')return;
 if(action==='show'||action==='hide')s.hidden=action==='hide';
 else if(action==='stop'){
  s.goal='';s.hidden=true;game.guardianTrial=null;
 }else{
  if(s.hidden||s.goal||!lessonAvailable(action))return;
  s.goal=action;
 }
 data.guardianLesson=s;
 if(s.goal&&!s.used)beginGuardianPractice();
 save();
 shopSignature='';renderZoneShop();refreshProgressionHud();
 const host=$('zoneShopView');
 host.querySelector('[data-lesson-action="show"],[data-lesson-review],[data-lesson-action="hide"]')?.focus({preventScroll:true});
}
function guardianLessonHtml(){
 const s=guardianLesson(shopZone);if(!s)return '';
 const title=s.used&&!s.goal?'Track an ability':'Guardian lesson';
 if(s.hidden)return '<button type="button" class="lesson-open" data-lesson-action="show">'+(s.goal?'Show '+dungeonPerk(s.goal).name:title)+uiIcon('chevron')+'</button>';
 const header='<div class="lesson-heading"><strong>'+title+'</strong><button type="button" data-lesson-action="hide">Hide</button></div>';
 const live=guardianPracticeWave(),end=live?'for this attempt at Wave '+(game.phase+1):'for the next swarm';
 let body;
 if(s.goal){
  const p=zoneAbility(s.goal),cost=dungeonPerkCost(s.goal,0),money=dungeonShopFor().currency;
  const state=currentGuardianPractice()?'Practicing until Wave '+(game.phase+1)+' ends':s.used?'Tracking rank 1':'Practice queued for the next swarm';
  const label=!s.used?'Cancel':currentGuardianPractice()?'End & untrack':'Stop tracking';
  body='<div class="lesson-tracked">'+artHTML(p.art)+'<div><b>'+p.name+'</b><small>'+state+'</small></div></div>'+
   '<div class="lesson-progress"><span>'+formatDungeonCurrency(money)+' / '+cost+' Sigils</span><button type="button" data-lesson-review>Review</button><button type="button" data-lesson-action="stop">'+label+'</button></div>';
 }else{
  const note=s.used?'Track a permanent rank. You choose when to buy.':'Try rank 1 '+end+'. Track it without spending Sigils.';
  body='<p>'+note+'</p><div class="lesson-picks">'+GUARDIAN_LESSONS.filter(lessonAvailable).map(id=>{
   const p=zoneAbility(id),cost=dungeonPerkCost(id,0),effect=powerSummary(id,1).replace('hit damage / s','burn per hit / s');
   const action=s.used?'Track':live?'Try + track':'Queue + track';
   return '<button type="button" data-lesson-action="'+id+'">'+artHTML(p.art)+'<span><b>'+p.name+'</b><small>'+effect+'</small></span><span class="lesson-choice"><b>'+action+'</b><small>'+cost+' to keep</small></span></button>';
  }).join('')+'</div>';
 }
 return '<section class="guardian-lesson" aria-label="'+title+'">'+header+body+'</section>';
}
function bindGuardianLesson(host){
 for(const button of host.querySelectorAll('[data-lesson-action]'))button.onclick=()=>lessonAction(button.dataset.lessonAction);
 const review=host.querySelector('[data-lesson-review]');if(!review)return;
 const id=data.guardianLesson.goal,buy=host.querySelector('[data-buy-zone="'+id+'"]'),card=buy?.closest('article');
 if(!card)return;
 card.classList.add('lesson-picked');
 card.querySelector('.shop-rank').textContent+=' · Tracked';
 buy.innerHTML='<strong>Buy</strong><span>'+dungeonPerkCost(id,0,shopZone)+' Sigils</span>';
 review.onclick=()=>{
  card.scrollIntoView({block:'center',behavior:'instant'});
  (buy.disabled?card:buy).focus({preventScroll:true});
 };
}
function guardianLessonCue(node){
 const s=data.guardianLesson;
 let text='';
 if(s&&!s.hidden&&game.scene==='combat'&&!drawerKind&&game.status==='running'&&!game.manualPaused&&!game.menuPaused&&
    !game.boss&&!game.delveVow&&!game.autoInterlude&&game.phase%2===0&&lessonDungeon()&&GUARDIAN_LESSONS.some(lessonAvailable)){
  if(!s.goal)text=s.used?'Track':'Lesson';
  else{
   const cost=dungeonPerkCost(s.goal,0),n=dungeonShopFor().currency;
   text=n>=cost?'Review':currentGuardianPractice()?'Practice':'/ '+cost;
  }
 }
 if(text){
  if(node.dataset.lesson!==text)node.dataset.lesson=text;
  node.setAttribute('aria-label',node.getAttribute('aria-label')+' · '+(s.goal?dungeonPerk(s.goal).name+' · ':'Guardian lesson · ')+text);
 }else if(node.dataset.lesson)delete node.dataset.lesson;
}
