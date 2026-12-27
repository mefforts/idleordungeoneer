/* Illustrated props, motion and collision share the same event geometry. */
function themedSprite(art,kind,x,y,width=44,angle=0,alpha=1,centered=false){
 const image=themedEffectImages.get(art+'-'+kind);if(!image?.complete||!image.naturalWidth)return;
 const pose=themedArtworkPose(art,x,y,centered),height=width*136/128;ctx.save();ctx.globalAlpha*=alpha;
 if(!centered)ellipse(x,y+width*4/128,width*40/128,width*9/128,'#10142148');
 if(centered||pose.center){ctx.translate(x,y+(centered?0:-width*48/128)+pose.bob);ctx.rotate(angle+pose.sway);ctx.scale(pose.sx,pose.sy);ctx.drawImage(image,-width/2,-height/2,width,height);}
 else{ctx.translate(x,y+pose.bob);ctx.rotate(angle+pose.sway);ctx.scale(pose.sx,pose.sy);ctx.drawImage(image,-width/2,-width*116/128,width,height);}ctx.restore();
}
function themedArc(x,y,r,progress,color='#f2e7d4',width=2){ctx.save();ctx.strokeStyle=color;ctx.lineWidth=width;ctx.beginPath();ctx.arc(x,y,r,-Math.PI/2,-Math.PI/2+Math.PI*2*clamp(progress,0,1));ctx.stroke();ctx.restore();}
function themedArrow(x,y,angle,color,size=8){ctx.save();ctx.translate(x,y);ctx.rotate(angle);line(-size,-size*.6,0,0,2,color);line(0,0,-size,size*.6,2,color);ctx.restore();}
function themedLine(a,b,width,color){line(a.x,a.y,b.x,b.y,width,color);}
function themedProjectileShapes(e,age=e.age){
 const result=[],t=e.target,a=e.arena,add=(point,r,key,art,factor=.5)=>result.push({...point,r,key,art,factor});
 switch(e.type){
 case 'sporeFan':for(let fan=0;fan<3;fan++)for(let i=0;i<4;i++){const local=age-fan*.6,angle=e.angle+(i-1.5)*.42+(fan-1)*.22;if(local>=0&&local<2.2)add({x:e.origin.x+(fan-1)*42+Math.cos(angle)*local*118,y:e.origin.y+Math.sin(angle)*local*118},9,'spore'+fan+'-'+i,'pod',.4);}break;
 case 'pollenTide':for(let i=0;i<6;i++){const local=age-i*.4;if(local<0||local>=2.3)continue;const side=(i%3-1)*65;add({x:e.origin.x+Math.cos(e.angle)*local*155-Math.sin(e.angle)*side,y:e.origin.y+Math.sin(e.angle)*local*155+Math.cos(e.angle)*side},11,'debris'+i,'seed',.4);}break;
 case 'clingingSeeds':if(e.state.attachedAt===null&&age<1){const u=clamp(age/.85,0,1);add({x:e.origin.x+(t.x-e.origin.x)*u,y:e.origin.y+(t.y-e.origin.y)*u},12,'clinging','seed',.3);}break;
 case 'rollingFurnace':result.push(...rollingFurnaceShapes(e,age).map(q=>({...q,art:q.branch?'furnace-shard':'furnace'})));break;
 case 'cinderStitch':if(age>=0&&age<2.2)add({x:e.origin.x+Math.cos(e.angle)*age*170,y:e.origin.y+Math.sin(e.angle)*age*170},9,'needle','needle',.5);break;
 case 'hollowChorus':for(let i=0;i<3;i++){const local=age-i*1.25,angle=e.angle+(i-1)*1.9,q={x:t.x+Math.cos(angle)*145,y:t.y+Math.sin(angle)*145};if(local>=0&&local<2.6)for(let j=0;j<5;j++){const direction=Math.atan2(t.y-q.y,t.x-q.x)+(j-2)*.22;add({x:q.x+Math.cos(direction)*local*120,y:q.y+Math.sin(direction)*local*120},10,'chorus'+i+'-'+j,'wisp',.45);}}break;
 case 'astralSlingshot':for(let i=0;i<5;i++){const local=age-i*.3;if(local>=0&&local<3.5)add(themedSlingshot(e,local,i),9,'slingshot'+i,'star');}break;
 case 'orbitTransfer':if(e.partner&&age>=0)add(themedOrbit(e,age),18,'blade','blade',.75);break;
 case 'stargateVolley':for(let i=0;i<4;i++){const local=age-i*.6;if(local>=0&&local<2.3)add(themedPortalShot(e,local),10,'portal'+i,'star',.6);}break;
 }
 return result;
}
// The flood is painted into a single world-space plate. Bake only when the
// rocks change temperature. Time, player position and camera are deliberately
// absent from the key. No draw call depends on the number of fissures.
function coolingPlate(e,f){
 const a=f.arena,w=a.right-a.left,h=a.bottom-a.top;
 if(!(w>0&&h>0))return null;
 const key=e.points.reduce((bits,q,i)=>f.refuges.includes(q)?bits|(1<<i):bits,0);
 let row=coolingPlate.last;
 if(row?.points===e.points&&row.key===key&&row.arena===a)return row;
 // The total area is bounded even on a high-DPI tablet.
 const scale=Math.min(2.75,1480/Math.max(w,h),Math.sqrt(920000/(w*h)));
 const sheet=row?.sheet||document.createElement('canvas');
 sheet.width=Math.ceil(w*scale);sheet.height=Math.ceil(h*scale);
 const c=sheet.getContext('2d');c.scale(sheet.width/w,sheet.height/h);
 c.lineJoin='round';c.lineCap='round';
 const tau=2*Math.PI;
 function path(vertices){
  c.beginPath();for(const [x,y]of vertices)c.lineTo(x,y);
 }
 function stroke(ink,weight){c.strokeStyle=ink;c.lineWidth=weight;c.stroke();}
 function face(v,ink){path(v);c.closePath();c.fillStyle=ink;c.fill();}
 function bloom(x,y,r,from,mid,to){
  const rad=c.createRadialGradient(x,y,0,x,y,r);
  rad.addColorStop(0,from);rad.addColorStop(.54,mid);rad.addColorStop(1,to);
  c.beginPath();c.arc(x,y,r,0,tau);c.fillStyle=rad;c.fill();
 }
 // Draw a split crust. Each fault forks off a parent seam, with short
 // basalt shards catching the reflected orange light on just one side.
 let seed=489;
 const roll=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 c.fillStyle='#79201d47';c.fillRect(0,0,w,h);
 function fault(x,y,heading,count,width,fork){
  const seam=[[x,y]],bank=[];
  let angle=heading;
  for(let i=0;i<count;i++){
   angle=heading+.46*(angle-heading)+1.34*(roll()-.5);
   const length=(fork?7:12)+(fork?11:17)*roll();
   const dx=Math.cos(angle),dy=Math.sin(angle),taper=Math.sin(Math.PI*(i+1)/(count+1));
   const m=width*(.15+.83*taper)*(.7+roll()*.7);
   const nx=x+dx*length,ny=y+dy*length;
   bank.push([nx-dy*m,ny+dx*m]);
   if(!fork&&i>1&&roll()<.31)fault(x,y,angle+(roll()<.5?-1:1)*(.7+roll()),3+Math.floor(roll()*6),width*.42,true);
   if(!fork&&roll()>.48){
    const s=roll()<.5?-1:1,chip=(2.5+roll()*5)*s;
    const edge=[[x-dy*chip,y+dx*chip],[nx-dy*chip,ny+dx*chip],[nx-dx*length*.63-2.4*dy*chip,ny-dy*length*.63+2.4*dx*chip]];
    face(edge,'#371f2ba8');path(edge.slice(0,2));stroke(s>0?'#ff894e99':'#d15b4570',.85);
   }
   x=nx;y=ny;seam.push([x,y]);
  }
  if(!fork){path(seam);stroke('#ff482820',width*6);stroke('#ff60272b',width*3);}
  path(seam);stroke('#2c142bce',width*1.3+1.2);
  face(seam.concat(bank.reverse()),fork?'#ff7830bb':'#fa4221df');
  path(seam);stroke(fork?'#ff974fbc':'#ff833de0',width*.46);
  if(!fork){
   path(seam.slice(2,-2));stroke('#ffdb73ef',width*.28);
   const p=seam[Math.floor(count*.45)];bloom(p[0],p[1],width*11,'#ff931696','#e9361425','#de3b0b00');
  }
 }
 // Curl inwards from broken seams around the outside. Leave dark floor
 // between them so the cast can still be located in the foundry.
 for(let i=0;i<Math.ceil(h/102);i++){
  const left=i%2===0;
  fault(left?-4:w+4,28+i*102+roll()*39,(left?0:Math.PI)+(roll()-.5)*1.8,8+Math.floor(roll()*6),2.4+roll()*2.3,false);
 }
 for(let i=0;i<Math.ceil(w/155);i++){
  fault(i*155+23+roll()*85,-2,1.23+roll()*.68,9,3.3,false);
  fault(i*155+36+roll()*99,h+4,-1.99+roll()*.86,8,3.9,false);
 }
 for(let i=0;i<w*h/1350;i++){
  const x=roll()*w,y=roll()*h,s=.44+roll();
  face([[x,y-1.8*s],[x+.7*s,y],[x,y+1.2*s],[x-s,y]],roll()<.5?'#ffd684ac':'#ff613acb');
 }
 // These are the three molds of the guardian's gauntlet. The outer
 // slabs are chipped basalt. Their diamond cores sit below the rim.
 function island(q,i,cold){
  const x=q.x-a.left,y=q.y-a.top;
  c.save();c.translate(x,y);
  if(cold){
   c.save();c.globalCompositeOperation='destination-out';c.beginPath();c.arc(0,0,f.r,0,tau);c.fillStyle='#fff';c.fill();c.restore();
   bloom(0,0,f.r,'#50ffedc9','#2698a5be','#2bc9c48b');
  }else bloom(0,0,f.r,'#ff9126ae','#f5542076','#e91e2000');
  const cool=['#102336','#193b4e','#265364','#30697a','#418c91'];
  const hot=['#2a1829','#3a202d','#532a30','#702f2c','#ac5238'];
  const tones=cold?cool:hot;
  function ring(r,n,turn,irregular){
   return Array.from({length:n},(_,k)=>{
    const t=turn+tau*k/n,s=r*(1+irregular*Math.cos(17*k+1.5*i+1));
    return [s*Math.cos(t),s*Math.sin(t)*.91];
   });
  }
  const turn=i*1.7-.09,edge=ring(37,10,turn,.057),rim=ring(32,10,turn,.045);
  face(edge.map(([u,v])=>[u,v+5]),'#100f23ce');
  face(edge,'#171322');stroke('#201524',2.3);
  for(let j=0;j<10;j++){
   const k=(j+1)%10;
   face([edge[j],edge[k],rim[k],rim[j]],tones[edge[j][1]<0?4:0]);
   face([rim[j],rim[k],[0,0]],tones[1+(j*37+i)%3]);
   if(j%3===1){path([rim[j],[rim[j][0]*.51+2,rim[j][1]*.51],rim[j].map(a=>a*.43)]);
    stroke('#131a2e',2.2);stroke(cold?'#3bd6d4':'#fd7432',.82);}
   if(edge[j][1]<-4){path([edge[j],edge[k]]);stroke(cold?'#baf9e7':'#ffad54',.85);}
  }
  for(let j=0;j<3;j++){
   const theta=j*tau/3+turn;
   c.beginPath();c.ellipse(0,0,24,21.6,0,theta,theta+1.72);stroke('#261620',3.8);stroke('#a77245',1.8);
   c.beginPath();c.ellipse(0,0,23.3,21,0,theta+.34,theta+.98);stroke('#f3c379',.84);
   c.save();c.scale(1,.91);c.rotate(theta-.16);
   face([[19,0],[24,-4],[30,0],[24,4]],'#221525');stroke('#c38d52',1.1);
   face([[20.5,0],[24,-2.9],[28.4,0],[24,2.9]],cold?'#8ce8d8':'#ed7742');
   face([[20.5,0],[24,-2.9],[28.4,0]],cold?'#d1fff4':'#ffdc82');c.restore();
  }
  const gem=[[0,-16],[12,-1],[0,15],[-12,-1]];
  face(gem,'#240f24');stroke('#100f22',6);stroke('#e5a250',2.3);
  for(let k=0;k<4;k++)face([gem[k],gem[(k+1)%4],[2,-3]],(cold?['#baffff','#1bacae','#2394a9','#79f3eb']:['#ffa644','#b43220','#df3a17','#ff7626'])[k]);
  face([[-3,-9],[0,-12.5],[7,-2],[2,-4]],cold?'#f6fff8':'#ffe898');
  face([[2,-3],[6,1],[-.4,11.3]],cold?'#6bebe6':'#ff9f37');
  bloom(0,0,21,cold?'#d5ffff47':'#ffca4654',cold?'#4afbf017':'#ff611b34','#ff961300');
  c.restore();
 }
 for(const cold of [false,true])e.points.forEach((q,i)=>{if(f.refuges.includes(q)===cold)island(q,i,cold);});
 return coolingPlate.last={sheet,arena:a,points:e.points,w,h,key};
}
function d3UpdateCoolingPlate(d){
 let m=d.coolingPlate;
 if(m)m.visible=false;
 if(game.scene!=='combat'||d.renderer.domElement.classList.contains('hidden'))return;
 let e=game.themedEvents?.find(q=>q.type==='coolingIslands'&&!q.done&&q.age<=q.total);
 if(!e){
  const cast=game.enemies.find(q=>q.cast?.themed?.type==='coolingIslands')?.cast;
  if(cast)e={...cast.themed,age:-cast.windup,warningTotal:cast.total};
 }
 if(!e)return;
 const f=themedFields(e,Math.max(0,e.age))[0],plate=coolingPlate(e,f);
 if(!plate)return;
 if(!m){
  const map=new THREE.CanvasTexture(plate.sheet);map.colorSpace=THREE.SRGBColorSpace;
  map.generateMipmaps=false;map.minFilter=THREE.LinearFilter;
  const material=new THREE.MeshBasicMaterial({map,transparent:true,depthWrite:false,toneMapped:false});
  m=d.coolingPlate=new THREE.Mesh(new THREE.PlaneGeometry(1,1),material);
  m.rotation.x=-Math.PI/2;m.name='Quenching floor';m.renderOrder=-2;d.scene.add(m);
 }
 if(m.userData.plate!==plate){
  const {arena:a,w,h}=plate;
  if(m.userData.px!==plate.sheet.width||m.userData.py!==plate.sheet.height){
   if(m.userData.plate)m.material.map.dispose();
   m.userData.px=plate.sheet.width;m.userData.py=plate.sheet.height;
  }
  m.userData.plate=plate;
  m.position.set((a.left+a.right)*.5,.14,(a.top+a.bottom)*.5*DELVE_3D_Z);
  m.scale.set(w,h*DELVE_3D_Z,1);m.material.map.needsUpdate=true;
 }
 m.material.opacity=themedFieldCue(e,f,e.age<0).alpha;m.visible=true;
}
function paintCoolingIslands(e,f){
 const plate=coolingPlate(e,f),a=f.arena,m=typeof delve3D!=='undefined'&&delve3D?.coolingPlate;
 if(!plate)return;
 const ground=m?.visible&&m.userData.plate===plate&&canvas.classList.contains('delve-3d-overlay');
 if(!ground&&plate)ctx.drawImage(plate.sheet,a.left,a.top,plate.w,plate.h);
 const cold=combatTheme('safe'),hot=combatTheme('danger');
 const t=Math.max(0,e.age),turn=t%2.1;
 // Hot stamps are broken. Never draw a red warning through the refuge,
 // even where placement squeezed the three stones together.
 ctx.save();
 for(const q of f.refuges){
  ctx.beginPath();ctx.rect(a.left-64,a.top-64,plate.w+128,plate.h+128);
  ctx.moveTo(q.x+f.r+4,q.y);ctx.arc(q.x,q.y,f.r+4,0,2*Math.PI);ctx.clip('evenodd');
 }
 for(const q of e.points)if(!f.refuges.includes(q)){
  ctx.setLineDash([7,5]);themedArc(q.x,q.y,f.r,1,'#301421c9',4);
  themedArc(q.x,q.y,f.r,1,hot.color,1.9);
 }
 ctx.restore();
 for(const [i,q] of f.refuges.entries()){
  const left=Math.max(0,Math.min(e.total-t,(i+1)*2.1-turn));
  const progress=clamp(left/2.1,0,1);
  themedArc(q.x,q.y,f.r,1,'#071a2a',5);
  themedArc(q.x,q.y,f.r,1,cold.color,3.25);
  // Closing arc marks the foot-center limit (the hero has 9 units of
  // clearance). The incoming stone keeps a full arc during the overlap.
  themedArc(q.x,q.y,f.r-9,1,'#072b37bb',2.7);
  themedArc(q.x,q.y,f.r-9,progress,cold.hot,2.4);
  const angle=-Math.PI/2+2*Math.PI*progress;
  disc(q.x+Math.cos(angle)*(f.r-9),q.y+Math.sin(angle)*(f.r-9),2.25,'#fffbd5');
 }
 if(f.refuges.length===2){
  const [p,q]=f.refuges,angle=Math.atan2(q.y-p.y,q.x-p.x);
  const dist=Math.hypot(q.x-p.x,q.y-p.y);
  if(dist>=f.r*1.35){
   const x=(q.x+p.x)/2,y=(q.y+p.y)/2;
   themedArrow(x,y,angle,'#082334',9);themedArrow(x,y,angle,'#fffee5',6);
  }
 }
}
function paintThemedField(e,f,warning=false){
 if(e.type==='walkingHedge')return paintWalkingHedge(e,f,warning);
 const active=!warning&&e.age>=f.start&&e.age<=f.end;if(!active&&e.age>f.end||f.reveal!==undefined&&e.age<f.reveal)return;
 const language=THEMED_MECHANICS[e.type].language,theme=combatTheme(language),color=theme.color,time=abilityEffectTime(),cue=themedFieldCue(e,f,warning),progress=cue.progress,alpha=cue.alpha;
 ctx.save();ctx.globalAlpha*=alpha;ctx.lineCap='round';ctx.lineJoin='round';
 if(f.shape==='circle'){
  paintAbilityFootprint(f,theme,progress,active,cue.pending);
  if(active){paintAbilityScars(f.x,f.y,f.r,e.kind,theme,1,true);paintThemedImpact(e,f,theme);}
  const until=f.start-e.age,fall=active?0:clamp(until/.8,0,1)*65,scale=active?1.06:.65+.2*progress;
  if(['hammer','branch','droplet','comet'].includes(f.art)){ellipse(f.x,f.y,f.r*.6,f.r*.18,'#11131b60');themedSprite(f.art,e.kind,f.x,f.y-fall,f.r*1.55*scale,f.art==='branch'?.2:0);}
  else if(f.art==='vent'){themedSprite('vent',e.kind,f.x,f.y+13,f.r*1.65);if(active)for(let i=0;i<3;i++)paintEmberFlame(f.x+(i-1)*13,f.y,23+(i%2)*10,i);}
  else if(f.art==='sporeCloud')paintThemedSporeCloud(e,f,theme,active);
  else if(f.art==='lens'){themedSprite('lens',e.kind,f.x,f.y+25,70,time*.25);if(active){themedSprite('prism',e.kind,f.x,f.y,74);for(let i=0;i<8;i++){const a=i*Math.PI/4;themedSprite('star',e.kind,f.x+Math.cos(a)*f.r*.6,f.y+Math.sin(a)*f.r*.6,21,a);}}}
  else if(f.art==='ghost')themedSprite('ghost',e.kind,f.x,f.y+20,60,0,.75);
  else if(f.art==='pod'){themedSprite('pod',e.kind,f.x,f.y+18,45+progress*18);if(active)for(let i=0;i<6;i++){const a=i*Math.PI/3;themedSprite('seed',e.kind,f.x+Math.cos(a)*f.r*.65,f.y+Math.sin(a)*f.r*.6,16,a);}}
  else if(f.art!=='clock')themedSprite(f.art||THEMED_MECHANICS[e.type].art,e.kind,f.x,f.y+15,active?65:43);
 }else if(f.shape==='segment'){
  const angle=Math.atan2(f.b.y-f.a.y,f.b.x-f.a.x),length=Math.hypot(f.b.x-f.a.x,f.b.y-f.a.y),count=Math.min(14,Math.max(1,Math.ceil(length/32)));
  paintAbilityFootprint(f,theme,progress,active,cue.pending);themedArrow(f.b.x,f.b.y,angle,theme.hot,7);
  if(f.art==='prism'){themedLine(f.a,f.b,active?7:1,theme.hot);if(active)themedLine(f.a,f.b,2,'#fff9ed');}
  else if(f.art==='clock'){themedLine(f.a,f.b,11,'#393440');themedLine(f.a,f.b,7,'#e3d8b8');for(let i=0;i<3;i++){const t=(i+.5)/3;disc(f.a.x+(f.b.x-f.a.x)*t,f.a.y+(f.b.y-f.a.y)*t,4,'#f4ead5');}}
  else if(f.art!=='rift')for(let i=0;i<count;i++){const u=(i+.5)/count,x=f.a.x+(f.b.x-f.a.x)*u,y=f.a.y+(f.b.y-f.a.y)*u;if(f.art==='flame'){if(active)paintEmberFlame(x,y,22,i);else {disc(x,y,4,'#ffb878');line(x-7,y,x+7,y,1,color);}}else themedSprite(f.art,e.kind,x,y-(active?0:25*(1-progress)),f.art==='branch'?65:36,angle+(f.art==='branch'?0:Math.PI/2));}
  if(f.art==='rift')paintThemedRiftSeam(e,f,active);
 }else if(f.shape==='gate'){
  const lo=f.horizontal?f.arena.left:f.arena.top,hi=f.horizontal?f.arena.right:f.arena.bottom,coordinate=n=>f.horizontal?{x:n,y:f.at}:{x:f.at,y:n};
  for(const [left,right]of [[lo,f.gap-f.gapWidth/2],[f.gap+f.gapWidth/2,hi]]){const a=coordinate(left),b=coordinate(right),half=f.width/2,rect=f.horizontal?{left:a.x,right:b.x,top:a.y-half,bottom:b.y+half}:{left:a.x-half,right:b.x+half,top:a.y,bottom:b.y};paintAbilityFootprint({shape:'rect',rect},theme,progress,active,cue.pending);ctx.save();ctx.beginPath();if(f.horizontal)ctx.rect(left,f.at-140,right-left,190);else ctx.rect(f.at-140,left,190,right-left);ctx.clip();for(let n=left+14;n<right-10;n+=28){const q=coordinate(n);themedSprite(f.art,e.kind,q.x,q.y+9,42,f.horizontal?0:Math.PI/2);}ctx.restore();}
  const q=coordinate(f.gap),teal=combatTheme('safe');for(const end of [f.gap-f.gapWidth/2,f.gap+f.gapWidth/2]){const p=coordinate(end),dx=f.horizontal?0:18,dy=f.horizontal?18:0;line(p.x-dx,p.y-dy,p.x+dx,p.y+dy,6,MECHANIC_INK.keyline);line(p.x-dx,p.y-dy,p.x+dx,p.y+dy,3,teal.color);}themedArrow(q.x,q.y,f.horizontal?-Math.PI/2:0,teal.hot,10);
 }else if(f.shape==='rect'){
  paintAbilityFootprint(f,theme,progress,active,cue.pending);themedSprite('coffin',e.kind,(f.rect.left+f.rect.right)/2,f.rect.bottom,100,e.serial%2?.1:-.1);
  for(const y of [f.rect.top-16,f.rect.bottom+16])themedArrow((f.rect.left+f.rect.right)/2,y,y<f.rect.top?-Math.PI/2:Math.PI/2,combatTheme('safe').color,8);
 }else if(f.shape==='arc'){
  ctx.strokeStyle=color;ctx.lineWidth=f.width;ctx.beginPath();ctx.arc(f.x,f.y,f.r,f.gap+f.gapHalf,f.gap+Math.PI*2-f.gapHalf);ctx.stroke();
  ctx.save();ctx.beginPath();ctx.moveTo(f.x,f.y);ctx.arc(f.x,f.y,f.r+90,f.gap+f.gapHalf,f.gap+Math.PI*2-f.gapHalf);ctx.closePath();ctx.clip();for(let i=0;i<14;i++){const angle=f.gap+f.gapHalf+(Math.PI*2-f.gapHalf*2)*(i+.5)/14;themedSprite('rib',e.kind,f.x+Math.cos(angle)*f.r,f.y+Math.sin(angle)*f.r,34,angle+Math.PI/2);}ctx.restore();
  themedArrow(f.x+Math.cos(f.gap)*(f.r+12),f.y+Math.sin(f.gap)*(f.r+12),f.gap,combatTheme('safe').hot,10);
 }else if(f.shape==='triangle'){
  const [a,b,c]=f.points;paintAbilityFootprint(f,theme,progress,active,cue.pending);
  for(const q of f.points){themedSprite('star',e.kind,q.x,q.y+14,48,active?time*.3:0);themedArc(q.x,q.y,23,progress,theme.hot);}
  if(active)for(let i=0;i<8;i++){const u=(i%4+.5)/4,v=(Math.floor(i/4)+.5)/3;if(u+v<1)themedSprite('star',e.kind,a.x+(b.x-a.x)*u+(c.x-a.x)*v,a.y+(b.y-a.y)*u+(c.y-a.y)*v,18,time*.2);}
 }else if(f.shape==='flood'){
  paintCoolingIslands(e,f);
 }
 if(f.order){const q=f.shape==='circle'?f:f.a;for(let i=0;i<f.order;i++)disc(q.x+(i-(f.order-1)/2)*8,q.y+18,2.3,theme.hot);}
 ctx.restore();
}
function paintThemedSpecial(e,warning=false){
 const t=e.target,a=e.arena,s=e.state,age=warning?0:e.age,time=abilityEffectTime(),def=THEMED_MECHANICS[e.type],theme=combatTheme(def.language),gold=combatTheme('reflect'),teal=combatTheme('safe');
 const timer=(q,r,p,color)=>themedArc(q.x,q.y,r,p,color,2.2),prop=(art,q,size=45,angle=0,alpha=1)=>themedSprite(art,e.kind,q.x,q.y,size,angle,alpha);
 if(e.relocation&&(warning||age<.5)){const alpha=warning?.65:Math.max(0,1-age/.5);for(const q of [e.relocation.from,e.relocation.to]){prop('portal',q,58,0,alpha);themedArc(q.x,q.y,25,1,theme.color,2);}}
 if(e.path.length>1&&['backdraft','hauntedFootsteps'].includes(e.type)){for(let i=0;i<e.path.length-1;i++){const q=e.path[i];themedLine(q,e.path[i+1],2,theme.color+'99');themedArrow(q.x,q.y,Math.atan2(e.path[i+1].y-q.y,e.path[i+1].x-q.x),theme.hot,5);}if(e.type==='hauntedFootsteps'&&warning)for(const u of [.15,.65])prop('ghost',themedPathPoint(e.path,u),46,0,.35);}
 switch(e.type){
 case 'walkingHedge':if(warning)paintSequencePips(e.owner,e.hedge.waves.length,0,theme.color);break;
 case 'burrowingBriar':for(let i=0;i<9;i++){const u=i/8,q={x:e.origin.x+(t.x-e.origin.x)*u,y:e.origin.y+(t.y-e.origin.y)*u};prop('root',q,20+i*2,Math.sin(i)*.15,.4+.6*u);}break;
 case 'briarLeash':case 'rallyThread':{
  const end=themedLinkEnd(e);if(!end)break;const start=e.owner,signal=e.type==='rallyThread'?TOTEM_SIGNALS.fury:theme;
  for(let i=0;i<16;i++){const u=i/15,x=start.x+(end.x-start.x)*u,y=start.y+(end.y-start.y)*u;prop(e.kind===0?'root':e.kind===2?'rib':'blade',{x,y},18,Math.atan2(end.y-start.y,end.x-start.x)+Math.PI/2);}
  themedLine(start,end,2,signal.color);for(const q of [start,end]){prop(e.type==='rallyThread'?'banner':'sapling',q,48);paintAbilityEmblem(e.type==='rallyThread'?'damage':'portal',q.x,q.y-30,9,signal);}
  const mid={x:(start.x+end.x)/2,y:(start.y+end.y)/2};paintInterruptMark(mid.x,mid.y,17,1-age/e.total);break;}
 case 'clingingSeeds':if(warning){themedLine(e.origin,t,1.4,theme.color+'80');prop('seed',t,28);}break;
 case 'graftedSwap':{
  const old=s.previous||e.origin,q=e.points[0];for(const point of [old,q]){prop('portal',point,62);timer(point,29,warning?.5:1-age/e.total,teal.color);}prop('sapling',s.swapped?old:q,64);themedLine(old,q,1,teal.color+'77');themedArrow((old.x+q.x)/2,(old.y+q.y)/2,e.angle,teal.hot,9);break;}
 case 'sporeFan':for(let i=0;i<3;i++)prop('mushroom',{x:e.origin.x+(i-1)*42,y:e.origin.y},46);break;
 case 'pollenTide':ctx.save();ctx.translate(t.x,t.y);ctx.rotate(e.angle);for(let i=0;i<6;i++){const y=(i-2.5)*37,x=reducedMotion()?0:((time*40+i*17)%100)-50;ctx.strokeStyle='#dbc68b70';ctx.lineWidth=1.4;ctx.beginPath();ctx.moveTo(x-35,y);ctx.quadraticCurveTo(x,y-12,x+45,y+3);ctx.stroke();themedArrow(x+45,y+3,0,theme.hot+'99',5);}ctx.restore();break;
 case 'rollingFurnace':paintRollingFurnaceWarning(e,warning);break;
 case 'cinderStitch':for(let i=0;i<12;i++){if(i%4===3)continue;const q={x:e.origin.x+Math.cos(e.angle)*(i+1)*28,y:e.origin.y+Math.sin(e.angle)*(i+1)*28};if(age>i*.13+1&&age<i*.13+3)paintEmberFlame(q.x,q.y,22,i);else if(age<i*.13+1){disc(q.x,q.y,3,'#ffba78');themedArc(q.x,q.y,17,.7,theme.color+'88',1);}}break;
 case 'slagAnchors':for(let i=0;i<2;i++)if(!s['anchor'+i]){const q=e.points[i];prop('anchor',q,62);paintInterruptMark(q.x,q.y-12,24,1-age/e.total);}break;
 case 'emberCatch':{const q=e.points[0],yellow=combatTheme('interrupt'),red=combatTheme('danger');ellipse(q.x,q.y+8,18,5,'#17151b88');glow(q.x,q.y-12,29,yellow.color+'40');prop('droplet',{x:q.x,y:q.y-6-(reducedMotion()?0:Math.sin(time*2)*3)},48);paintEmberFlame(q.x,q.y-4,31,0);paintInterruptMark(q.x,q.y,28,warning?1:1-age/e.total);ctx.save();ctx.setLineDash([4,8]);themedArc(q.x,q.y,MECHANIC_RULES.opportunity.emberFailRadius,1,red.color+'a0',1.5);ctx.restore();if(!warning)themedArc(q.x,q.y,MECHANIC_RULES.opportunity.emberFailRadius+4,age/e.total,red.hot,2);break;}
 case 'soulLantern':{const q=e.points[0];prop('lantern',q,65);paintInterruptMark(q.x,q.y,28,1);break;}
 case 'graveClock':{prop('clock',{x:t.x,y:t.y+20},58);const phase=age<1.5?age/1.5:age<2.2?1:1-(age-2.2)/1.8,angle=e.angle-1+phase*2;themedArrow(t.x+Math.cos(angle)*110,t.y+Math.sin(angle)*110,angle,teal.hot,10);break;}
 case 'returningSigil':for(let i=0;i<e.points.length;i++){const q=e.points[i],active=i===(s.stage||0);prop('lantern',q,active?45:32,0,active?1:.35);paintAbilityEmblem('mirror',q.x,q.y,15,gold);timer(q,29,active?1-(age-(s.stageAt||0)-(i?.6:0))/3.6:1,active?gold.hot:gold.color+'66');for(let j=0;j<=i;j++)disc(q.x+(j-i/2)*8,q.y+37,2.5,gold.hot);}break;
 case 'hollowChorus':for(let i=0;i<3;i++){const angle=e.angle+(i-1)*1.9,q={x:t.x+Math.cos(angle)*145,y:t.y+Math.sin(angle)*145},local=age-i*1.25;prop('ghost',q,57,0,.65);prop('lantern',{x:q.x+18,y:q.y-35-(local<0?12:0)},27);timer(q,26,clamp(1+local,0,1),theme.hot);}break;
 case 'borrowedBreath':{
  const p=game.player;prop('wisp',{x:p.x,y:p.y-36},25,0,.6);timer(p,32,1-age/e.total,theme.color);
  for(const q of e.points){prop('stone',q,48);paintAbilityEmblem('heal',q.x,q.y-12,10,teal);timer(q,27,1-age/e.total,teal.color);}break;}
 case 'astralSlingshot':{const lens={x:t.x-55,y:t.y-40};prop('lens',lens,76,time*.1);for(let i=0;i<14;i++){const q=themedSlingshot(e,i*.18,0);disc(q.x,q.y,1.8,theme.color+'88');}break;}
 case 'gravityWell':{prop('lens',{x:t.x,y:t.y+23},86,time*.2);themedArc(t.x,t.y,170,1,theme.color+'77');for(let i=0;i<8;i++){const a=i*Math.PI/4,rad=80+(reducedMotion()?0:(1-(time*.5)%1)*80);themedArrow(t.x+Math.cos(a)*rad,t.y+Math.sin(a)*rad,a+Math.PI,theme.hot,7);}timer(t,38,1-age/2.7,theme.hot);break;}
 case 'orbitTransfer':if(e.partner){const start=themedOrbit(e,1.5),end=themedOrbit(e,2.3);themedLine(start,end,2,theme.color+'99');for(const q of [e.owner,e.partner])themedArc(q.x,q.y,70,1,theme.color+'55',1);themedArrow(end.x,end.y,Math.atan2(end.y-start.y,end.x-start.x),theme.hot,11);}break;
 case 'stargateVolley':{const first={x:a.left+45,y:t.y-70},second={x:a.right-45,y:t.y+55};for(const q of [first,second])prop('portal',q,68);ctx.save();ctx.setLineDash([3,7]);themedLine(first,second,1,theme.color+'60');ctx.restore();const exit={x:second.x+Math.cos(e.angle)*100,y:second.y+Math.sin(e.angle)*100};themedLine(second,exit,2,theme.color);themedArrow(exit.x,exit.y,e.angle,theme.hot,11);break;}
 case 'riftScissors':{const u=clamp(age/e.total,0,1);for(const side of [-1,1]){prop('rift',{x:t.x+side*135*(1-u),y:t.y+35},65,side<0?0:Math.PI);themedArrow(t.x,t.y+side*145,side<0?-Math.PI/2:Math.PI/2,teal.hot,10);}break;}
 case 'collapsingNova':{const q=e.points[0],radius=age<2.5?Math.max(30,180-age*62):30;paintAbilityEmblem('mirror',q.x,q.y,18,gold);timer(q,29,age<2.5?1-age/2.5:1-(age-2.5)/3.5,gold.hot);if(age<2.5){themedArc(q.x,q.y,radius,1,theme.color,3);for(let i=0;i<8;i++){const a=i*Math.PI/4;prop('star',{x:q.x+Math.cos(a)*radius,y:q.y+Math.sin(a)*radius},23,a);}}else if(!s.launched)for(let i=0;i<4;i++){const a=i*Math.PI/2;themedArrow(q.x+Math.cos(a)*50,q.y+Math.sin(a)*50,a,theme.hot,9);}break;}
 case 'prismRelay':prop('prism',{x:a.left+(a.right-a.left)*.25,y:t.y-85},70);prop('prism',{x:a.left+(a.right-a.left)*.75,y:t.y+35},70);break;
 case 'turningBulwark':{const q=e.owner,angle=e.angle+age*.5;themedArc(q.x,q.y,q.rad+31,1,combatTheme('shield').color+'55',1);ctx.save();ctx.translate(q.x,q.y);ctx.rotate(angle);ctx.strokeStyle=combatTheme('shield').color;ctx.lineWidth=8;ctx.beginPath();ctx.arc(0,0,q.rad+23,-1.05,1.05);ctx.stroke();ctx.restore();prop('shield',{x:q.x+Math.cos(angle)*(q.rad+28),y:q.y+Math.sin(angle)*(q.rad+28)+12},49,angle+Math.PI/2);break;}
 }
}
function paintThemedAir(){for(const e of game.themedEvents||[]){if(e.done)continue;if(e.type==='clingingSeeds'&&e.state.attachedAt!==null){const p=game.player;for(let i=0;i<3;i++)themedSprite('seed',e.kind,p.x+(i-1)*19,p.y-28+(reducedMotion()?0:Math.sin(abilityEffectTime()*2+i)*3),20,i*.6,1,true);themedArc(p.x,p.y-12,32,1-(e.age-e.state.attachedAt)/3.5,combatTheme('danger').hot,2);}
 if(e.type==='soulLantern'){const q=e.points[0],recipient=supportTotemRecipient({owner:e.owner,x:q.x,y:q.y});if(!recipient)continue;for(let i=0;i<=Math.floor(e.age/1.15);i++){const u=(e.age-i*1.15)/1.5;if(u>=0&&u<=1&&!e.state['soul'+i]){const x=q.x+(recipient.x-q.x)*u,y=q.y+(recipient.y-q.y)*u;themedSprite('wisp',e.kind,x,y,23,0,.85,true);paintAbilityEmblem('heal',x+6,y-7,4.5,TOTEM_SIGNALS.mend);}}}
 if(e.type==='rollingFurnace'){paintRollingFurnaceAir(e);continue;}
 const theme=combatTheme(THEMED_MECHANICS[e.type].language),previousShots=new Map(themedProjectileShapes(e,Math.max(0,e.age-.10)).map(q=>[q.key,q]));for(const q of themedProjectileShapes(e)){const previous=previousShots.get(q.key);if(previous&&previous.portal===q.portal){line(previous.x,previous.y,q.x,q.y,q.r*.9,theme.color+'55');line(previous.x,previous.y,q.x,q.y,1.3,theme.hot+'99');}glow(q.x,q.y,q.r*2.4,theme.color+'30');themedSprite(q.art,e.kind,q.x,q.y,q.r*2.7,(q.angle||e.angle)+(reducedMotion()?0:e.age*(q.art==='boulder'?2:1)),1,true);paintProjectileSignal(q.x,q.y,q.r,theme);}}}
function paintThemedEvent(e,warning=false){ctx.save();for(const field of themedFields(e,warning?0:e.age))paintThemedField(e,field,warning);paintThemedSpecial(e,warning);ctx.restore();}
function paintThemedWarning(owner,cast){if(!cast.themed)return false;paintThemedEvent({...cast.themed,age:-cast.windup,warningTotal:cast.total},true);return true;}
function paintThemedGround(){for(const event of game.themedEvents||[])if(!event.done)paintThemedEvent(event);}
