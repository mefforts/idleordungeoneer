/* Visual-only cinematic framing. The world, simulation viewport, attack
   reach, movement, and every mechanic footprint remain unchanged. */
const DELVE_CAMERA_MODES=Object.freeze({cinematic:{name:'Cinematic',zoom:1.80,dynamic:true},wide:{name:'Tactical',zoom:1},closer:{name:'Closer',zoom:1.18},detail:{name:'Close detail',zoom:1.32}});
let delveCameraState=null;
function delveCameraMode(){
 const value=data.combatFraming;
 if(value===undefined||value===null||value==='')return DELVE_CAMERA_MODES.cinematic;
 return Object.hasOwn(DELVE_CAMERA_MODES,value)?DELVE_CAMERA_MODES[value]:DELVE_CAMERA_MODES.wide;
}
function delveCameraTarget(w,h){
 const mode=delveCameraMode();if(!mode.dynamic)return mode.zoom;
 const portrait=h>w*1.18;let limit=portrait?1.80:1.42;
 // Reduced-motion players receive a stable closer view: no dynamic zoom.
 if(reducedMotion())return portrait?1.23:1.12;
 const p=game.player,cx=game.camX,cy=game.camY;
 if(!p||![cx,cy,p.x,p.y].every(Number.isFinite))return limit;
 // The arch emitter projects 225 units above the entry stone. On shorter
 // portrait screens, leave room for the wave and health lines. Ease back
 // to the standard combat fit once the player moves off the entry stone.
 if(portrait&&game.phase<=0&&biomeIndex()===0){
  const offset=Math.hypot(cx,cy),height=canvas.clientHeight||h;
  if(offset<112){
   const initial=clamp((.5-96/height)*h/225,1.25,limit);
   const blend=clamp((offset-14)/98,0,1);
   limit=initial+(limit-initial)*blend*blend*(3-2*blend);
  }
 }
 let neededX=Math.abs(p.x-cx)+45,neededY=Math.abs(p.y-cy)+78;
 let count=0;
 // Keep the active engagement framed, not every remote incoming enemy.
 // Existing offscreen direction indicators continue to announce threats.
 const reach=typeof attackReach==='function'?attackReach():85,engagement=Math.min(280,Math.max(185,reach+65));
 for(const e of game.enemies||[]){
  if(!(e.hp>0)||!Number.isFinite(e.x)||!Number.isFinite(e.y))continue;
  const d=Math.hypot(e.x-p.x,e.y-p.y),important=e.boss||e.bossElite||d<engagement||((e.cast||e.charge?.remaining>0)&&d<Math.max(w,h)*.48);
  if(!important)continue;
  const r=Math.max(8,e.rad||13);count++;
  neededX=Math.max(neededX,Math.abs(e.x-cx)+r+24);
  neededY=Math.max(neededY,Math.abs(e.y-cy)+r+42);
 }
 // Widen proactively for large nearby crowds or broad boss windups.
 const crowd=count>14?1.12:count>9?1.28:count>4?(portrait?1.54:1.34):limit;
 const fit=Math.min(w*.5/Math.max(1,neededX),h*.5/Math.max(1,neededY),limit,crowd);
 return Math.max(1,fit);
}
function delveCameraZoom(w,h,now=performance.now()){
 const mode=delveCameraMode(),target=delveCameraTarget(w,h),paused=game.menuPaused||game.manualPaused||game.status!=='running'||reducedMotion();
 const prev=delveCameraState,dt=prev?(now-prev.time)/1000:0;
 // Initial scene and stable paused frames use an exact target. Playing
 // encounters open quickly when a threat approaches an edge, close slowly.
 let zoom=target;
 if(mode.dynamic&&!paused&&prev&&prev.mode===mode&&prev.w===w&&prev.h===h&&dt>=0&&dt<.40){
  const ease=1-Math.exp(-dt*(target<prev.zoom?13:3.8));
  zoom=prev.zoom+(target-prev.zoom)*ease;if(Math.abs(zoom-target)<.0015)zoom=target;
 }
 delveCameraState={mode,w,h,time:now,zoom,target};return zoom;
}
function renderCombatCameraSettings(root){
 const group=document.createElement('section');group.className='settings-group combat-framing-settings';
 group.innerHTML='<div class="settings-item"><div><strong>Combat framing</strong><small>Cinematic moves closer and widens for nearby threats. Combat rules stay the same.</small></div><select id="combatFraming" aria-label="Combat framing">'+Object.entries(DELVE_CAMERA_MODES).map(([id,m])=>'<option value="'+id+'" '+(m===delveCameraMode()?'selected':'')+'>'+m.name+(m.dynamic?' · adaptive':(' · '+m.zoom+'×'))+'</option>').join('')+'</select></div>';
 root.append(group);$('combatFraming').onchange=()=>{const key=$('combatFraming').value;if(!Object.hasOwn(DELVE_CAMERA_MODES,key))return;data.combatFraming=key;delveCameraState=null;save();render();};
}
function render(){
 if(game.status==='ready'&&!game.customizing&&!drawerKind&&
    $('overlayCard').classList.contains('intro-overlay')&&!$('overlay').classList.contains('hidden')){
  d3PrepareTitle();return;
 }
 if(game.customizing&&typeof d3Fitting!=='undefined'&&d3Fitting&&!d3Fitting.failed)return;
 if(delve3D?.labor&&(game.scene!==delve3D.labor.key||data.combatView3D===false||!d3SculptureEnabled()))disposeLaborStage(delve3D);
 const baseW=game.viewWidth,baseH=game.viewHeight;if(!baseW||!baseH)return;
 const combat=game.scene==='combat';if(!combat)delveCameraState=null;
 const zoom=combat?delveCameraZoom(baseW,baseH):1,w=baseW/zoom,h=baseH/zoom;
 ctx.setTransform(canvas.width/w,0,0,canvas.width/w,0,0);ctx.clearRect(0,0,w,h);
 if(combat){
  // Presentation helpers that anchor threats and labels to viewport bounds
  // need the actual visible rectangle. Restore the unchanged simulation.
  game.viewWidth=w;game.viewHeight=h;
  try{drawCombat(w,h);}finally{game.viewWidth=baseW;game.viewHeight=baseH;}
 }else{hideDelve3D();drawWorkstationScene(w,h,game.scene);}
 const g=ctx.createRadialGradient(w*.5,h*.45,Math.min(w,h)*.3,w*.5,h*.5,Math.max(w,h)*.8);g.addColorStop(0,'#07191e00');g.addColorStop(1,combat?'#071c2c40':'#071c2c66');quad(0,0,w,h,g);
 if(drawerKind==='gear')drawAvatarPreview();
}
