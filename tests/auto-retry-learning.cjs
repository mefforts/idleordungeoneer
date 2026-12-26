const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),{createRuntime}=require('./runtime.cjs');
function fixture(){
 window.__retry={
  setup(){data.autoBattle=true;data.combatView3D=false;game.manualPaused=game.menuPaused=false;game.autoManualUntil=0;game.autoBattleDriving=true;game.phase=2;game.transition=0;game.status='running';game.enemies=[];game.keys={};game.joystick.pointer=null;game.mouseMove.active=false;clearAutoBattleLesson();},
  defeat(kind){const p=game.player;p.invuln=p.dashTime=p.dashCooldown=p.dashGuard=p.hitInvuln=0;p.hp=1;game.autoManualUntil=0;game.autoBattleDriving=true;
   if(kind==='contact'){const owner={hp:100,x:p.x,y:p.y,rad:15};hurtEncounter(owner,owner,p.maxHp*2);}
   else hurt(p.maxHp*2);
   refreshAutoBattleUI();return {status:game.status,pending:game.autoInterlude,trace:game.autoDamageTrace,label:$('autoBattleNext').textContent};
  },
  resume(){game.autoInterlude.left=0;updateAutoBattleInterlude(.1);game.enemies=[];game.spawnTimer=999;game.phaseTarget=999;game.autoBattleDriving=true;refreshAutoBattleUI();return {status:game.status,phase:game.phase,lesson:autoBattleActiveLesson(),profile:autoBattleLearnedProfile(autoBattleProfile()),base:autoBattleProfile(),body:autoBattleBodyLearning(),rate:autoBattleRate(),max:game.player.maxHp,hp:game.player.hp,label:$('autoBattleNext').textContent};},
  ignoreManual(){game.autoManualUntil=performance.now()+10000;game.autoBattleDriving=true;autoBattleNoteDamage(40,'contact');const trace=game.autoDamageTrace;game.autoManualUntil=0;return trace;},
  phaseAdvance(){game.phase++;game.autoDecision=null;return {lesson:autoBattleActiveLesson(),base:autoBattleLearnedProfile(autoBattleProfile()),body:autoBattleBodyLearning()};},
  reset(){resetRun();return {lesson:game.autoRetryLesson,trace:game.autoDamageTrace};}
 };
}
(async()=>{const rt=await createRuntime();try{
 const seam='resize();resetRun();refreshUI();intro();requestAnimationFrame(frame);',html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');assert.equal(html.split(seam).length,2);rt.serveHTML(html.replace(seam,'('+fixture.toString()+')();'+seam));
 const p=await rt.browser.newPage({viewport:{width:320,height:844},hasTouch:true,deviceScaleFactor:1}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(rt.baseURL);await p.click('#introDelve');await p.evaluate(()=>__retry.setup());
 const call=(name,...args)=>p.evaluate(({name,args})=>__retry[name](...args),{name,args});
 let r=await call('defeat','contact');assert.equal(r.status,'dead');assert.equal(r.pending.phase,2);assert.equal(r.pending.lesson.body,1);assert.equal(r.pending.lesson.field,0);assert.match(r.label,/Wider spacing/);
 let a=await call('resume');assert.equal(a.status,'running');assert.equal(a.phase,2);assert.equal(a.body.margin,3);assert.equal(a.body.risk,1.16);assert.equal(a.profile.caution,a.base.caution);assert.equal(a.rate,.5);assert.equal(a.hp,a.max);
 const max=a.max;assert.equal(await call('ignoreManual'),null);
 for(let i=0;i<4;i++){r=await call('defeat','hazard');a=await call('resume');}
 assert.equal(a.lesson.field,3);assert.equal(a.lesson.body,1);assert.equal(a.lesson.count,5);assert(a.profile.caution>a.base.caution);assert(a.profile.caution<=a.base.caution*1.286);assert.equal(a.max,max);assert.equal(a.rate,.5);assert.match(a.label,/Earlier evasions/);
 const advanced=await call('phaseAdvance');assert.equal(advanced.lesson,null);assert.equal(advanced.body.margin,0);assert.equal(advanced.base.caution,a.base.caution);
 const reset=await call('reset');assert.equal(reset.lesson,null);assert.equal(reset.trace,null);assert.deepEqual(errors,[]);
 console.log('Retry learning: actual body and hazard defeats, wave-specific memory, manual exclusion, capped risk, no stat or idle speed changes, mobile labels, reset.');
}finally{await rt.close();}})().catch(e=>{console.error(e);process.exit(1)});
