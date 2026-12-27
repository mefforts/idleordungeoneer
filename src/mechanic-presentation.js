/* Physical silhouettes carry the theme; rims and symbols carry the rule. */
const travellingArtImages=new Map();
function installTravellingArt(){for(const [key,src]of Object.entries(TRAVELLING_EFFECT_ART)){const image=new Image();image.src=src;travellingArtImages.set(key,image);}}
function mechanicSprite(name,x,y,size,angle=0,alpha=1){
 const image=travellingArtImages.get(name);if(!image?.complete||!image.naturalWidth)return;
 ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.globalAlpha*=alpha;ctx.drawImage(image,-size/2,-size/2,size,size);ctx.restore();
}
function mechanicView(margin=60){return {left:game.camX-game.viewWidth/2-margin,right:game.camX+game.viewWidth/2+margin,top:game.camY-game.viewHeight/2-margin,bottom:game.camY+game.viewHeight/2+margin};}
function paintSequencePips(owner,count,progress=0,color=combatTheme('danger').color){
 if(count<2)return;const body=enemyBody(owner),x=owner.x,y=body.top-39;
 for(let i=0;i<count;i++){const px=x+(i-(count-1)/2)*13;poly([px,y-4,px+4,y,px,y+4,px-4,y],i<=progress?color:color+'38',color,1);}
}
function paintInterruptMark(x,y,r=22,progress=1){
 const theme=combatTheme('interrupt');ctx.save();ctx.lineCap='round';
 for(const side of [-1,1]){ctx.strokeStyle=theme.dark;ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(x+side*(r-7),y-r*.42);ctx.lineTo(x+side*r,y-r*.42);ctx.lineTo(x+side*r,y+r*.42);ctx.lineTo(x+side*(r-7),y+r*.42);ctx.stroke();ctx.strokeStyle=theme.color;ctx.lineWidth=2.5;ctx.stroke();}
 mechanicSprite('interrupt',x,y,19);if(progress<1)paintAbilityClock(x,y,r+6,progress,theme);ctx.restore();
}
// A single marker follows the opening, leaving the two teal endcaps at
// their actual collision boundaries. Keep the ink legible at either zoom.
function paintHedgeGap(center,opening,teal){
 const {f,lead,distance}=opening,full=distance>lead;
 const width=canvas.clientWidth,height=canvas.clientHeight,scale=Math.max(1,width)/game.viewWidth;
 const unit=Math.min(f.gapWidth/80,1/scale);
 const x=width/2+(center.x-game.camX)*scale,y=height/2+(center.y-game.camY)*scale;
 // The camera can frame the first approach behind the location header or
 // the left rail. Shift ink only along travel. A stem retains the true point.
 const dx=!f.horizontal&&data.hudLayout.side==='left'?Math.max(0,92-x)/scale:0;
 // On short landscape screens the boss bar sits above the actor.
 // Thread the label between it and the wave row until the front clears it.
 const compact=f.horizontal&&width>=600&&height<=600&&y<122;
 const dy=compact?(72-y)/scale:f.horizontal?Math.max(0,Math.min(height*.38,114)-y)/scale:0;
 ctx.save();ctx.translate(center.x,center.y);
 ctx.lineJoin='round';ctx.lineCap='round';
 if(dx||dy){
  line(0,0,dx,dy,5*unit,MECHANIC_INK.keyline);line(0,0,dx,dy,2*unit,teal.color);
  disc(0,0,4*unit,MECHANIC_INK.keyline);disc(0,0,2.4*unit,teal.hot);
  ctx.translate(dx,dy);
 }
 ctx.scale(unit,unit);
 const w=full?32:12;
 ctx.beginPath();ctx.moveTo(-w+5,-11);ctx.lineTo(w-5,-11);ctx.lineTo(w,-4);ctx.lineTo(w,4);
 ctx.lineTo(w-5,11);ctx.lineTo(-w+5,11);ctx.lineTo(-w,4);ctx.lineTo(-w,-4);ctx.closePath();
 ctx.fillStyle='#071d24f2';ctx.fill();
 ctx.strokeStyle=MECHANIC_INK.keyline;ctx.lineWidth=4;ctx.stroke();
 ctx.strokeStyle=teal.color;ctx.lineWidth=1.4;ctx.stroke();
 if(full){
  ctx.fillStyle=teal.hot;ctx.font='700 12px system-ui';ctx.textBaseline='middle';ctx.textAlign='center';
  ctx.fillText('Cross',8,0);
 }
 ctx.save();ctx.translate(full?-17:0,0);if(!f.horizontal)ctx.rotate(-Math.PI/2);
 for(const y of [-5,1]){
  ctx.strokeStyle=y<0?teal.hot:teal.color;ctx.lineWidth=2.4;ctx.beginPath();
  ctx.moveTo(-5,y+4);ctx.lineTo(0,y);ctx.lineTo(5,y+4);ctx.stroke();
 }
 ctx.restore();
 for(let i=0;i<=f.waveIndex;i++){
  const x=(i-f.waveIndex/2)*7;
  disc(x,-16,3.2,MECHANIC_INK.keyline);disc(x,-16,1.9,teal.color);
 }
 ctx.restore();
}
// One runner of the Elder's living wall. The tangent, height and depth are
// all in combat units. Both views use the same thorn hooks and folded blades.
const hedgeArt={span:94,runner:null,profiles:[]};
function hedgeRunner(){
 if(hedgeArt.runner)return hedgeArt.runner;
 const positions=[],pigments=[],faces=[];
 const vertex=(u,h,v,pigment)=>{
  // From the tilted camera the top projects toward decreasing world y.
  // Grow the first stem up from the cut end so it clears the teal gap even
  // on the lower half of a vertical wall, at the shortest runner spacing.
  const i=positions.length;
  h=Math.max(.075,h)+Math.max(0,h-9)*.78;
  positions.push([Math.max(.1,u,h*.97),h,v]);pigments.push(pigment);return i;
 };
 const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
 const unit=v=>{const length=Math.hypot(...v);return v.map(q=>q/length);};
 const wood=[0x200f20,0x4b1c29,0x76362b,0xa85730,0x4b2332,0x251822];
 const gold=[0xc57043,0xf6c976,0xfcecab,0xfff9dd,0xffe091,0xd99452];
 function cane(points,thorn=false){
  let prev;
  for(let j=0;j<points.length;j++){
   const p=points[j],q=points[Math.min(j+1,points.length-1)],r=points[Math.max(j-1,0)];
   const tangent=unit([q[0]-r[0],q[1]-r[1],q[2]-r[2]]);
   const a=unit(cross(tangent,[0,0,1])),b=cross(tangent,a);
   const palette=thorn&&j>=2?gold:wood,ring=[];
   for(let m=0;m<6;m++){
    const t=m*Math.PI/3+.21*j,x=p[3]*Math.cos(t),y=p[3]*Math.sin(t);
    ring.push(vertex(p[0]+a[0]*x+b[0]*y,p[1]+a[1]*x+b[1]*y,p[2]+a[2]*x+b[2]*y,palette[m]));
   }
   if(prev)for(let m=0;m<6;m++){
    const n=(m+1)%6;
    faces.push([prev[m],prev[n],ring[n]],[ring[n],ring[m],prev[m]]);
   }
   if(!j||j===points.length-1)for(let k=1;k<5;k++)faces.push(j?[ring[0],ring[k],ring[k+1]]:[ring[0],ring[k+1],ring[k]]);
   prev=ring;
  }
 }
 // Two trunks cross at different depths. Side shoots crook back to catch
 // the light on their ivory inner curves and finish in long splinter tips.
 cane([[0,0,0,.04],[8,5,-1,3],[21,9,-3,4.5],[34,6,-2,4],[43,4,2,3.5],
  [57,6,4,4],[65,10,0,4.5],[74,9,-3,3.5],[86,4,0,4],[94,2,0,2.6]]);
 cane([[0,0,0,.14],[11,3,2,2.7],[23,5,4,3.2],[39,8,3,2.3],[53,9,-3,3.1],
  [65,4,-5,2.6],[76,4,1,3.3],[87,6,3,2.2],[94,2,0,2.7]]);
 cane([[13,6,0,3.4],[12,9,3,3],[10,7,8,2.5],[5,1,12,.09]],true);
 cane([[24,8,-3,4.3],[24,13,-3,4.4],[25,19,-2,3.4],[31,24,0,2.2],[42,27,1,.07]],true);
 cane([[33,6,1,3],[35,8,4,2.7],[38,7,8,2.2],[47,1,12,.07]],true);
 cane([[48,7,-2,4.3],[52,13,-2,3.5],[58,17,-3,2.9],[61,21,-5,1.7],[60,25,-6,.08]],true);
 cane([[63,6,3,3.4],[61,8,6,2.9],[57,8,8,2.2],[51,1,12,.09]],true);
 cane([[76,9,-2,3.5],[82,13,1,4.2],[86,20,2,3.5],[86,25,3,2.1],[80,28,3,.05]],true);
 cane([[26,7,-2,3.6],[26,9,-5,3.2],[23,6,-8,2.3],[16,1,-12,.1]],true);
 cane([[70,7,-2,3.8],[70,9,-5,3.2],[72,7,-8,2.3],[82,1,-12,.1]],true);
 const lacquer=[0x91201c,0xde3113,0xeb4f10,0xff9428,0xffdb78];
 const ruby=[0x511323,0xb31828,0xed3623,0xff661d,0xff9741];
 const shadow=[0x0c212d,0x104753,0x318375,0x70944a,0xc7b452];
 function blade(root,tip,r,palette,twist){
  r*=1.36;
  const axis=unit(tip.map((q,i)=>q-root[i])),left=unit(cross(axis,[0,0,1]));
  const ridge=vertex(...root.map((q,i)=>(q+tip[i])*.5+(i===2?r*.55:0)),palette[4]);
  const outline=[];
  for(const [t,k,c] of [[0,0,0],[.42,-1,1],[.44,-.5,1],[.76,-.82,2],[.67,-.27,1],
   [1,0,4],[.62,.32,3],[.77,.89,3],[.39,.57,2],[.43,1.1,2]]){
   const edge=root.map((q,i)=>q+(tip[i]-q)*t+k*r*(left[i]+(i===2?twist:0)));
   edge[2]=Math.max(-11.8,Math.min(11.8,edge[2]));
   outline.push(vertex(...edge,palette[c]));
  }
  for(let j=0;j<outline.length;j++)faces.push([ridge,outline[j],outline[(j+1)%outline.length]]);
 }
 blade([13,5,-1],[19,17,-7],6.5,shadow,-.51);
 blade([17,7,2],[13,19,6],5.8,ruby,.64);
 blade([22,8,2],[34,23,3],6.1,lacquer,-.49);
 blade([31,7,-2],[29,18,-8],4.7,ruby,.51);
 blade([32,7,2],[44,14,5],5.2,shadow,.85);
 blade([43,6,-2],[36,23,-6],6,ruby,-.37);
 blade([46,10,0],[48,28,-2],8.9,lacquer,-.71);
 blade([49,7,2],[56,13,7],4.2,ruby,.88);
 blade([61,7,1],[62,20,4],5.5,shadow,-.61);
 blade([68,11,-1],[65,28,-5],8,ruby,.66);
 blade([69,10,1],[79,22,3],6.7,lacquer,.48);
 blade([74,7,1],[86,11,7],4.7,ruby,-.44);
 blade([85,5,-1],[91,19,-5],5.1,shadow,-.53);
 blade([21,6,4],[28,8,11],5.2,ruby,-.41);
 blade([38,6,-3],[51,10,-11],5.1,lacquer,-.35);
 blade([47,7,3],[40,9,9],5.5,ruby,.4);
 blade([66,12,2],[55,20,8],7,lacquer,.37);
 blade([59,6,-3],[63,9,-11],5.4,ruby,.5);
 blade([70,6,3],[78,9,11],5.2,lacquer,.38);
 return hedgeArt.runner={positions,pigments,faces};
}
// Start at the true endcap on either bank, then work outward. World-locked
// pairs of short/long sections let a camera follow the player without pops.
function hedgeSections(f,visit){
 const v=mechanicView(48),h=f.horizontal,lo=h?v.left:v.top,hi=h?v.right:v.bottom;
 if(f.at<(h?v.top:v.left)||f.at>(h?v.bottom:v.right))return;
 const span=hedgeArt.span;
 for(const s of [-1,1]){
  const edge=f.gap+s*f.gapWidth/2,first=s>0?lo-edge:edge-hi,last=s>0?hi-edge:edge-lo;
  for(let i=Math.max(0,Math.floor(first/(2*span))*2);i*span<last;i+=2){
   const a=edge+s*i*span,b=a+s*span*2;
   visit(h,s,h?a:f.at,h?f.at:a,.91,.93);
   if((i+.91)*span<last)visit(h,-s,h?b:f.at,h?f.at:b,1.09,.82);
  }
 }
}
function d3HedgeMesh(d){
 const {positions,pigments,faces}=hedgeRunner(),geometry=new THREE.BufferGeometry(),colors=[];
 for(const shade of pigments)colors.push(...new THREE.Color(shade).toArray());
 geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions.flat(),3));
 geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
 geometry.setIndex(faces.flat());geometry.computeVertexNormals();
 const material=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9,emissive:0x1e0d12,side:THREE.DoubleSide});
 material.color.multiplyScalar(1.25);
 d3SculptureEnvironmentLight(material);
 const mesh=new THREE.InstancedMesh(geometry,material,96);
 mesh.name='Walking Hedge';mesh.count=0;mesh.frustumCulled=false;
 mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);d.scene.add(mesh);
 return mesh;
}
function d3UpdateWalkingHedge(d){
 let mesh=d.walkingHedge;
 if(mesh){mesh.visible=false;mesh.count=0;}
 if(d.zone!==0||game.scene!=='combat'||d.renderer.domElement.classList.contains('hidden'))return;
 const Z=DELVE_3D_Z;let overflow=false;
 function set(h,s,x,y,span,rise){
  if(!mesh)mesh=d.walkingHedge=d3HedgeMesh(d);
  if(mesh.count>=mesh.instanceMatrix.count){overflow=true;return;}
  const m=mesh.userData.runner??=new THREE.Matrix4();
  if(h)m.set(s*span,0,0,x, 0,rise,0,0, 0,0,s*Z,y*Z, 0,0,0,1);
  else m.set(0,0,-s,x, 0,rise,0,0, s*span*Z,0,0,y*Z, 0,0,0,1);
  mesh.setMatrixAt(mesh.count++,m);
 }
 for(const event of game.themedEvents||[])if(!event.done&&event.type==='walkingHedge'){
  for(const f of walkingHedgeFields(event))hedgeSections(f,set);
 }
 // On unusually wide displays preserve every row via the cached projection.
 if(overflow){mesh.count=0;return;}
 if(mesh&&mesh.count){mesh.visible=true;mesh.instanceMatrix.needsUpdate=true;}
}
// The 2D view and translucent warning use a cached orthographic projection.
// Keep it underneath all rule ink. Only the first appearance builds a tile.
function hedgeProfile(h,s,span,rise){
 const key=(h?4:0)+(s>0?2:0)+(span>1?1:0);
 if(hedgeArt.profiles[key])return hedgeArt.profiles[key];
 const {positions,pigments,faces}=hedgeRunner(),canvas=document.createElement('canvas');
 const scale=3,ox=h?(s<0?108:1):14,oy=h?48:(s<0?144:1),w=h?110:28,l=h?64:146;
 canvas.width=w*scale;canvas.height=l*scale;
 const c=canvas.getContext('2d');c.scale(scale,scale);c.translate(ox,oy);
 const p=positions.map(([u,b,v])=>{
  const y=b*rise,z=s*(h?v:u*span);
  return [h?s*u*span:-s*v,z-y*Math.cos(DELVE_3D_ELEVATION),z*DELVE_3D_Z*Math.cos(DELVE_3D_ELEVATION)+y*Math.sin(DELVE_3D_ELEVATION)];
 });
 const layer=([i,j,k])=>p[i][2]+p[j][2]+p[k][2];
 for(const face of faces.slice().sort((a,b)=>layer(a)-layer(b))){
  c.beginPath();
  for(const i of face)c.lineTo(p[i][0],p[i][1]);c.closePath();
  const rgb=[16,8,0].map(shift=>Math.round(face.reduce((v,i)=>v+((pigments[i]>>shift)&255),0)/3));
  c.lineJoin='round';c.strokeStyle=c.fillStyle='rgb('+rgb.join(',')+')';
  c.lineWidth=.48;c.fill();c.stroke();
 }
 return hedgeArt.profiles[key]={canvas,ox,oy,w,l};
}
function paintHedgeProfiles(f){
 hedgeSections(f,(h,s,x,y,span,rise)=>{
  const {canvas,ox,oy,w,l}=hedgeProfile(h,s,span,rise);
  ctx.drawImage(canvas,x-ox,y-oy,w,l);
 });
}
function paintWalkingHedge(e,f,warning){
 const view=mechanicView(),lo=f.horizontal?view.left:view.top,hi=f.horizontal?view.right:view.bottom,normalLo=f.horizontal?view.top:view.left,normalHi=f.horizontal?view.bottom:view.right,theme=combatTheme('danger'),teal=combatTheme('safe'),q=n=>f.horizontal?{x:n,y:f.at}:{x:f.at,y:n};
 if(f.at<normalLo-40||f.at>normalHi+40)return;
 ctx.save();ctx.globalAlpha*=warning?.5:1;ctx.lineCap='round';
 if(warning||!delve3D?.walkingHedge?.visible)paintHedgeProfiles(f);
 for(const [start,end]of [[lo,Math.min(hi,f.gap-f.gapWidth/2)],[Math.max(lo,f.gap+f.gapWidth/2),hi]]){
  if(end<=start)continue;const a=q(start),b=q(end);
  const edge=f.horizontal?{x:0,y:f.width/2}:{x:f.width/2,y:0};for(const side of [-1,1]){line(a.x+edge.x*side,a.y+edge.y*side,b.x+edge.x*side,b.y+edge.y*side,5,MECHANIC_INK.keyline);line(a.x+edge.x*side,a.y+edge.y*side,b.x+edge.x*side,b.y+edge.y*side,side===1?2.5:1.5,theme.color);}
  for(let t=start+35;t<end;t+=100){const p=q(t);ctx.save();ctx.translate(p.x,p.y);if(f.horizontal)ctx.rotate(Math.PI/2);
   ctx.beginPath();ctx.moveTo(-5,-3);ctx.lineTo(0,0);ctx.lineTo(-5,3);
   ctx.lineJoin='round';ctx.lineWidth=5;ctx.strokeStyle=MECHANIC_INK.keyline;ctx.stroke();
   ctx.lineWidth=2;ctx.strokeStyle=theme.hot;ctx.stroke();ctx.restore();}
 }
 const center=q(f.gap),ends=[q(f.gap-f.gapWidth/2),q(f.gap+f.gapWidth/2)],normal=f.horizontal?{x:0,y:1}:{x:1,y:0};
 for(const p of ends){line(p.x-normal.x*18,p.y-normal.y*18,p.x+normal.x*18,p.y+normal.y*18,6,MECHANIC_INK.keyline);line(p.x-normal.x*18,p.y-normal.y*18,p.x+normal.x*18,p.y+normal.y*18,3,teal.color);disc(p.x,p.y,3,teal.hot);}
 const opening=walkingHedgeOpening(e,1.3);
 if(opening?.f.key===f.key){ctx.restore();paintHedgeGap(center,opening,teal);return;}
 for(const d of [-12,7])themedArrow(center.x-normal.x*d,center.y-normal.y*d,f.horizontal?-Math.PI/2:Math.PI,teal.hot,8);
 for(let i=0;i<=f.waveIndex;i++)disc(center.x+(f.horizontal?(i-f.waveIndex/2)*7:16),center.y+(f.horizontal?-21:(i-f.waveIndex/2)*7),2,teal.color);
 ctx.restore();
}
function paintRollingFurnaceWarning(e,warning){
 if(!e.furnace)return;const theme=combatTheme('friendly'),view=mechanicView();ctx.save();ctx.lineCap='round';
 for(const roller of e.furnace.rollers){if(roller.retired)continue;const path=furnacePath(e,roller),local=e.age-roller.delay,waiting=warning||local<0;
  const split=e.furnace.variant==='split',angle=Math.atan2(path.nextY,path.nextX),remaining=Math.max(0,1-local/Math.max(.1,path.bounce));
  if(waiting||local<path.bounce){ctx.save();ctx.setLineDash([5,8]);themedLine(path.start,path.point,1.4,theme.color+(waiting?'aa':'60'));ctx.restore();
   for(const delta of split?[-ROLLING_FURNACE.splitAngle,ROLLING_FURNACE.splitAngle]:[0]){const end={x:path.point.x+Math.cos(angle+delta)*105,y:path.point.y+Math.sin(angle+delta)*105};themedLine(path.point,end,1.5,theme.color+'b0');themedArrow(end.x,end.y,angle+delta,theme.hot,8);}
   if(insideRect(path.point,view)){ellipse(path.point.x,path.point.y+5,23,9,'#15162480');mechanicSprite('bank',path.point.x,path.point.y,36,angle+Math.PI);themedArc(path.point.x,path.point.y,24,remaining,theme.color,2);}
  }
  if(waiting){ellipse(path.start.x,path.start.y+7,25,9,'#18151e66');mechanicSprite('furnace',path.start.x,path.start.y,57,roller.angle,.55);themedArc(path.start.x,path.start.y,27,warning?.5:1-clamp((roller.delay-e.age)/ROLLING_FURNACE.interval,0,1),theme.color,2);}
 }
 if(warning)paintSequencePips(e.owner,e.furnace.rollers.length,0,theme.color);ctx.restore();
}
function paintRollingFurnaceAir(e){
 const theme=combatTheme('friendly'),view=mechanicView(90),time=abilityEffectTime();
 for(const shot of rollingFurnaceShapes(e)){if(!insideRect(shot,view))continue;const roller=e.furnace.rollers[shot.roller],previous=furnacePart(e,roller,Math.max(shot.born,e.age-.14),shot.branch)||shot;
  ctx.save();ellipse(shot.x,shot.y+shot.r*.66,shot.r*.92,shot.r*.3,'#14132080');themedLine(previous,shot,shot.r*1.45,theme.color+'25');themedLine(previous,shot,2,theme.color+'a0');
  glow(shot.x,shot.y,shot.r*1.6,'#ff9b3c55');mechanicSprite(shot.branch?'furnace-shard':'furnace',shot.x,shot.y,shot.r*2.5,shot.angle+(reducedMotion()?0:time*2.2));
  themedArc(shot.x,shot.y,shot.r,1,theme.color,2);for(let i=0;i<3&&!reducedMotion();i++){const u=(time*2+i/3)%1,a=shot.angle+Math.PI+(i-1)*.35;disc(shot.x+Math.cos(a)*(shot.r+u*24),shot.y+Math.sin(a)*(shot.r+u*24),2*(1-u),i===1?theme.hot:'#ffd58d');}
  ctx.restore();
 }
}
function paintPulseCrest(shape,theme,progress,active){
 const view=mechanicView(45),radius=(shape.r+(shape.inner||0))/2,inner=shape.inner||0,time=abilityEffectTime();ctx.save();
 if(!active){
  ctx.globalAlpha*=.55;for(let i=0;i<4;i++){const a=i*Math.PI/2;for(let j=0;j<2;j++)themedArrow(shape.x+Math.cos(a)*(shape.r+19+j*18),shape.y+Math.sin(a)*(shape.r+19+j*18),a,theme.hot,7);}
  for(let i=0;i<(shape.sequenceCount||1);i++)themedArc(shape.x,shape.y,shape.r+7+i*7,progress,theme.color,i?1:2);
  mechanicSprite('skull-wave',shape.x,shape.y,32,0,.75);ctx.restore();return;
 }
 // Clip all bone crests and spirit fire to the exact damaging annulus.
 ctx.beginPath();ctx.arc(shape.x,shape.y,shape.r,0,Math.PI*2);if(inner)ctx.arc(shape.x,shape.y,inner,0,Math.PI*2,true);ctx.clip();
 ctx.strokeStyle=theme.dark+'80';ctx.lineWidth=Math.max(3,shape.r-inner);ctx.beginPath();ctx.arc(shape.x,shape.y,radius,0,Math.PI*2);ctx.stroke();ctx.strokeStyle=theme.color+'55';ctx.lineWidth=Math.max(2,shape.r-inner-6);ctx.stroke();
 const count=Math.min(220,Math.max(10,Math.ceil(Math.PI*2*radius/40)));
 for(let i=0;i<count;i++){const a=i*Math.PI*2/count,p={x:shape.x+Math.cos(a)*radius,y:shape.y+Math.sin(a)*radius};if(!insideRect(p,view))continue;
  const size=Math.min(54,shape.r-inner+22);mechanicSprite(i%5===0?'skull-wave':'rib-wave',p.x,p.y,size*(.92+(i%3)*.05),a+Math.PI/2+Math.sin(i*2.3)*.18,.96);const b=a+Math.PI*2/count;ctx.strokeStyle=theme.hot+'70';ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.quadraticCurveTo(shape.x+Math.cos((a+b)/2)*(radius+5),shape.y+Math.sin((a+b)/2)*(radius+5),shape.x+Math.cos(b)*radius,shape.y+Math.sin(b)*radius);ctx.stroke();
  if(!reducedMotion()&&i%3===0){const f=(time*1.5+i*.31)%1;disc(p.x-Math.cos(a)*f*14,p.y-Math.sin(a)*f*14,2*(1-f),theme.hot+'b0');}
 }
 ctx.restore();ctx.save();ctx.strokeStyle=theme.color;ctx.lineWidth=2.3;ctx.beginPath();ctx.arc(shape.x,shape.y,shape.r,0,Math.PI*2);ctx.stroke();if(inner){ctx.strokeStyle=theme.hot+'c0';ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(shape.x,shape.y,inner,0,Math.PI*2);ctx.stroke();}ctx.restore();
}
function paintCounterReadiness(){
 for(const owner of game.enemies){if(resolveEnemy(owner)&&(owner.charge||owner.cast?.siphon||['charge','eruptionTrail'].includes(owner.cast?.type)))paintInterruptMark(owner.x,owner.y+12,32,owner.cast?owner.cast.windup/owner.cast.total:1);}
 const p=game.player,remaining=(p.refundFlashUntil||0)-game.frame;if(remaining<=0)return;
 const theme=combatTheme('safe'),r=12;ctx.save();ctx.globalAlpha=Math.min(1,remaining/.2);ctx.strokeStyle=theme.hot;ctx.lineWidth=2;ctx.beginPath();ctx.arc(p.x,p.y-64,r,.3,Math.PI*1.8);ctx.stroke();themedArrow(p.x+Math.cos(.3)*r,p.y-64+Math.sin(.3)*r,.3-Math.PI/2,theme.color,6);ctx.restore();
}
