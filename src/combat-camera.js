/* Optional visual-only combat framing. Simulation keeps the original view
   dimensions even when the rendered scene has a closer camera. */
const DELVE_CAMERA_MODES=Object.freeze({wide:{name:'Tactical',zoom:1},closer:{name:'Closer',zoom:1.18},detail:{name:'Close detail',zoom:1.32}});
function delveCameraMode(){return Object.hasOwn(DELVE_CAMERA_MODES,data.combatFraming)?DELVE_CAMERA_MODES[data.combatFraming]:DELVE_CAMERA_MODES.wide;}
function renderCombatCameraSettings(root){
 const group=document.createElement('section');group.className='settings-group combat-framing-settings';
 group.innerHTML='<div class="settings-item"><div><strong>Combat framing</strong><small>Closer view, same world and combat rules.</small></div><select id="combatFraming" aria-label="Combat framing">'+Object.entries(DELVE_CAMERA_MODES).map(([id,m])=>'<option value="'+id+'" '+(m===delveCameraMode()?'selected':'')+'>'+m.name+' · '+m.zoom+'×</option>').join('')+'</select></div>';
 root.append(group);$('combatFraming').onchange=()=>{const key=$('combatFraming').value;if(!Object.hasOwn(DELVE_CAMERA_MODES,key))return;data.combatFraming=key;save();render();};
}
function render(){
 const baseW=game.viewWidth,baseH=game.viewHeight;if(!baseW||!baseH)return;
 const combat=game.scene==='combat',zoom=combat?delveCameraMode().zoom:1,w=baseW/zoom,h=baseH/zoom;
 ctx.setTransform(canvas.width/w,0,0,canvas.width/w,0,0);ctx.clearRect(0,0,w,h);
 if(combat){
  // Presentation helpers that anchor threats and labels to viewport bounds
  // need the actual visible rectangle. Restore the simulation values before
  // another update can run, including when the renderer throws.
  game.viewWidth=w;game.viewHeight=h;
  try{drawCombat(w,h);}finally{game.viewWidth=baseW;game.viewHeight=baseH;}
 }else{hideDelve3D();drawWorkstationScene(w,h,game.scene);}
 const g=ctx.createRadialGradient(w*.5,h*.45,Math.min(w,h)*.3,w*.5,h*.5,Math.max(w,h)*.8);g.addColorStop(0,'#07191e00');g.addColorStop(1,'#071c2c66');quad(0,0,w,h,g);
 if(drawerKind==='gear')drawAvatarPreview();
}
