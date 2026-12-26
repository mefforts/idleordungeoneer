/* Weapon forms are lateral build choices. No form is a permanent damage
   upgrade, no idle-exclusive multiplier is added, and all legacy saves
   start in their exact previous balanced combat posture. */
const FORM_BASE=Object.freeze({name:'Standard',damage:1,interval:1,reach:1,cone:1,hits:0,detail:'Original weapon balance.'});
const WEAPON_FORMS=Object.freeze({
 sword:{lunge:{name:'Duelist',damage:1.08,interval:1.08,reach:1.22,cone:.64,hits:0,detail:'Long, narrow single-target cuts.'},sweep:{name:'Whirl',damage:.84,interval:.88,reach:.92,cone:1.35,hits:1,detail:'Shorter sweeping cuts strike an extra foe.'}},
 shield:{pike:{name:'Vanguard',damage:1.10,interval:1.10,reach:1.17,cone:.74,hits:0,detail:'Measure the distance and strike through a narrow opening.'},brace:{name:'Close Guard',damage:.85,interval:.85,reach:.88,cone:1.20,hits:0,detail:'Quick close-range ripostes; same block chance.'}},
 greatsword:{execution:{name:'Executioner',damage:1.20,interval:1.20,reach:1.08,cone:.65,hits:-2,detail:'Deliberate crushing blows into a smaller group.'},harvest:{name:'Harvest',damage:.88,interval:.94,reach:.94,cone:1.14,hits:1,detail:'Wider, shorter arcs cut through larger packs.'}},
 polearm:{thrust:{name:'Impaler',damage:1.12,interval:1.12,reach:1.25,cone:.55,hits:-1,detail:'A precise long thrust into a narrow line.'},reap:{name:'Reaper',damage:.88,interval:.93,reach:.90,cone:1.40,hits:1,detail:'Shorten your reach to sweep an extra enemy.'}},
 bow:{longshot:{name:'Longshot',damage:1.24,interval:1.24,reach:1.22,cone:1,hits:0,detail:'Measured heavy arrows, more damage per arrow.'},quickdraw:{name:'Quickdraw',damage:.80,interval:.80,reach:.88,cone:1,hits:0,detail:'Rapid short-range shots consume arrows faster.'}},
 staff:{focus:{name:'Channeler',damage:1.25,interval:1.25,reach:1.14,cone:1,hits:0,detail:'Concentrated bolts deliver more damage per rune.'},weave:{name:'Weaver',damage:.80,interval:.80,reach:.90,cone:1,hits:0,detail:'Rapid shorter-range casts consume runes faster.'}}
});
function weaponFormUnlocked(){return (Number(data.cleared)||0)>=5;}
function weaponFormCanChange(){return game.scene!=='combat'||game.status!=='running'||game.phase<0;}
function normalizeWeaponForms(){
 const old=data.weaponForms&&typeof data.weaponForms==='object'&&!Array.isArray(data.weaponForms)?data.weaponForms:{};
 data.weaponForms=Object.fromEntries(Object.keys(WEAPON_FORMS).map(id=>[id,typeof old[id]==='string'&&Object.hasOwn(WEAPON_FORMS[id],old[id])?old[id]:'']));
}
function weaponFormId(id=data.weaponType){
 const key=data.weaponForms?.[id];return weaponFormUnlocked()&&typeof key==='string'&&Object.hasOwn(WEAPON_FORMS[id]||{},key)?key:'';
}
function weaponForm(id=data.weaponType){return WEAPON_FORMS[id]?.[weaponFormId(id)]||FORM_BASE;}
function selectWeaponForm(key){
 const id=data.weaponType;
 if(!weaponFormUnlocked()||!weaponFormCanChange()||!data.unlockedWeapons?.includes(id)||!Object.hasOwn(WEAPON_FORMS,id)||typeof key!=='string'||(key!==''&&!Object.hasOwn(WEAPON_FORMS[id],key)))return false;
 normalizeWeaponForms();if(data.weaponForms[id]===key)return true;data.weaponForms[id]=key;
 // Equipment choices cannot reset an already running attack interval.
 if(game.player)game.attackTimer=Math.max(game.attackTimer||0,attackCooldown());
 save();refreshUI();return true;
}
function weaponFormLine(f,id){
 const part=(value,label)=>value===1?'':(value>1?'+':'')+Math.round((value-1)*100)+'% '+label;
 const stats=[part(f.damage,'hit damage'),part(f.interval,'attack interval'),part(f.reach,'reach')];
 if(styleForWeapon(id)==='melee'){stats.push(part(f.cone,'arc'));if(f.hits)stats.push((f.hits>0?'+':'')+f.hits+' targets');}
 return stats.filter(Boolean).join(' · ')||'Unmodified attacks';
}
function installWeaponFormsUI(){
 const anchor=$('combatStyles')?.closest('.panel-section');if(!anchor||$('weaponFormChoice'))return;
 anchor.insertAdjacentHTML('afterend','<section id="weaponFormChoice" class="panel-section weapon-form-panel"><details><summary><span>Combat technique</span><small id="weaponFormSummary"></small></summary><div id="weaponFormBody"></div></details></section>');
 $('weaponFormBody').addEventListener('click',event=>{const b=event.target.closest('[data-weapon-form]');if(b&&!b.disabled)selectWeaponForm(b.dataset.weaponForm);});
}
function refreshWeaponFormsUI(){
 const host=$('weaponFormChoice');if(!host)return;
 const id=data.weaponType,forms=WEAPON_FORMS[id],selected=weaponFormId(id),unlocked=weaponFormUnlocked(),can=weaponFormCanChange(),body=$('weaponFormBody');
 host.hidden=!forms;if(!forms)return;
 $('weaponFormSummary').textContent=unlocked?weaponForm(id).name:'Floor 5';
 const signature=JSON.stringify([id,selected,unlocked,can]);
 if(body.dataset.signature===signature)return;
 const focus=document.activeElement?.closest('[data-weapon-form]')?.dataset.weaponForm;
 body.dataset.signature=signature;
 if(!unlocked){body.innerHTML='<p class="weapon-form-note">Clear Floor 5 to learn a technique for each weapon you craft. Techniques trade one strength for another.</p>';return;}
 const cards=[['',FORM_BASE],...Object.entries(forms)];
 body.innerHTML='<p class="weapon-form-note">'+(can?'Choose a technique for '+WEAPON_BASE_NAMES[id]+'. No gold cost; each choice has a trade-off.':'Finish or leave the current encounter to change technique.')+'</p><div class="weapon-form-list">'+cards.map(([key,f])=>'<button type="button" data-weapon-form="'+key+'" aria-pressed="'+(selected===key)+'" '+(can?'':'disabled')+'><strong>'+f.name+'</strong><span>'+f.detail+'</span><small>'+weaponFormLine(f,id)+'</small></button>').join('')+'</div>';
 for(const button of body.querySelectorAll('button'))bindTouchNavigation(button);
 if(focus!==undefined)Array.from(body.querySelectorAll('[data-weapon-form]')).find(b=>b.dataset.weaponForm===focus)?.focus({preventScroll:true});
}
