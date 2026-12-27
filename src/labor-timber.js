// Lantern Loft. Positions are in the work scene's Y-up metres. The two
// wooden halves are separate objects so the axe can open a real split.
function laborTimber(kind,key,seat,yaw){
 const contact=D3_TIMBER_CATALOG[kind].contact;
 const group=new THREE.Group(),chop=kind==='wood',willow=key.startsWith('willow');
 const p=(x,y,z)=>new THREE.Vector3(x,y,z),Y=p(0,1,0),PI=Math.PI,T=2*PI;
 const sheet=campArt[5],ink=sheet?.naturalWidth?new THREE.Texture(sheet):null;
 if(ink){ink.colorSpace=THREE.SRGBColorSpace;ink.needsUpdate=true;ink.anisotropy=2;}
 group.userData.ink=ink;
 group.name=chop?'Windfall • splitting block':'Windfall • fletcher’s cradle';
 const layers=new Map();
 // Keep all painted facets in one buffer per moving part. Swatches share
 // a mip chain with a small inset. Unwrap the bark around the actual cut,
 // reserving the center of the growth rings for the end faces.
 const table=seat.y-.212;
 function woodUV(out,v,swatch,a){
  let x,y,col=0,row=0;
  if(swatch===3){
   // Match the split at either end of the semicircle. The lower stump
   // spans a full turn, with the wrap on the back of the iron band.
   const phase=Math.atan2(v.z,v.x);
   let u=(phase+PI*.5)/T;
   if(side)u=Math.abs(phase)/PI;
   else if(a.z<0&&a.x<0&&u<.5)u++;
   else if(a.z<0&&a.x>=0&&u>.5)u--;
   x=u;y=side?(v.y-table)/.276:v.y/table;row=1;
  }else if(swatch===4){
   const radius=side?.185:.276;
   col=1;row=1;x=.54+v.x/(2*radius);y=.50-v.z/(2*radius);
  }else if(swatch===5){
   col=1;x=.5+v.x*2.9;y=(v.y-table)/.276;
  }else if(swatch===6){
   x=v.y*1.16;y=.52+(Math.abs(v.x)-.3)*2.6;
  }else{
   x=.5+v.x*1.04;y=.5+(v.z+.03)*1.2+(v.y-.67)*.6;
  }
  out.push(col*.5+.019+.462*clamp(x,0,1),row*.5+.019+.462*clamp(y,0,1));
 }
 let side=0;
 function tri(a,b,c,tint,mat=0,shade=1){
  const swatch=mat;
  if(mat>=3)mat=1;
  const id=mat+side*10;
  if(!layers.has(id))layers.set(id,{mat,side,xyz:[],pigment:[],uv:[]});
  const layer=layers.get(id),color=new THREE.Color(tint).multiplyScalar(shade);
  for(const v of [a,b,c]){
   layer.xyz.push(v.x,v.y,v.z);layer.pigment.push(color.r,color.g,color.b);
   if(mat===1)woodUV(layer.uv,v,swatch,a);
  }
 }
 function quad(a,b,c,d,...args){tri(a,b,c,...args);tri(c,d,a,...args);}
 function join(rows,color,mat=0,light=[],close=true){
  const n=rows[0].length;
  for(let j=1;j<rows.length;j++)for(let i=0;i<n;i++){
   const q=(i+1)%n,a=rows[j-1],b=rows[j];
   quad(a[i],b[i],b[q],a[q],typeof color==='function'?color(i,j):color,mat,light[j-1]??1);
  }
  if(close)for(let i=1;i<n-1;i++){
   const a=rows[0],b=rows.at(-1),c=typeof color==='function'?color(i,rows.length-1):color;
   tri(a[0],a[i],a[i+1],c,mat,.6);tri(b[0],b[i+1],b[i],c,mat,1.16);
  }
 }
 function disk(x,y,z,r,n=16,depth=r){return Array.from({length:n},(_,i)=>p(x+r*Math.cos(T*i/n),y,z+depth*Math.sin(T*i/n)));}
 function lathe(x,z,profile,color,mat,n=12){
  join(profile.map(([y,r])=>disk(x,y,z,r,n)),color,mat,[.59,1,1.25,1]);
 }
 function rod(from,to,r,color,mat=0,toRadius=r,n=7){
  const axis=to.clone().sub(from).normalize();
  const right=p(0,0,0).crossVectors(axis,Math.abs(axis.y)>.94?p(0,0,1):Y).normalize();
  const up=right.clone().cross(axis);
  const loop=(v,r)=>Array.from({length:n},(_,i)=>v.clone().addScaledVector(right,r*Math.cos(i*T/n)).addScaledVector(up,r*Math.sin(i*T/n)));
  join([loop(from,r),loop(to,toRadius)],color,mat);
 }
 function block(x,y,z,w,h,d,bevel,color,mat=0,slant=0){
  function row(v,inset){
   const a=w-inset,c=d-inset,b=Math.min(bevel,a*.7,c*.7);
   return [[a-b,c],[-a+b,c],[-a,c-b],[-a,-c+b],[-a+b,-c],[a-b,-c],[a,-c+b],[a,c-b]].map(([u,t])=>p(x+u+v*slant,y+v,z+t));
  }
  join([row(-h,bevel*.45),row(-h+bevel*.5,0),row(h-bevel*.65,0),row(h,bevel*.5)],color,mat,[.55,.83,1.46]);
 }
 function emblem(x,y,z,r){
  const diamond=(scale,depth)=>[p(x,y-r*scale,z+depth),p(x+.77*r*scale,y,z+depth),p(x,y+r*scale,z+depth),p(x-.77*r*scale,y,z+depth)];
  const a=diamond(1,0),b=diamond(.72,.005),c=diamond(.49,.01);
  for(let j=0;j<4;j++){
   const k=(j+1)%4;
   quad(a[j],a[k],b[k],b[j],j<2?'#ffe0a1':'#985238',2);
   quad(b[j],b[k],c[k],c[j],'#183344',2);
   tri(c[j],c[k],p(x,y,z+.024),['#438790','#c0fff0','#77cac5','#24425b'][j],0);
  }
 }
 const brass='#d9a059',blue='#344150',warm='#995a3b',honey='#e1a45b';
 if(chop){
  group.position.set(seat.x,0,seat.z);
  group.rotation.y=yaw-Math.atan2(contact.tangent[2],contact.tangent[0]);
  const height=seat.y,n=34;
  // The long grain diverges around hollows and fluted roots. A second
  // cambium lip sits just inside the broken bark at the cut.
  function ring(y,r,root=0,twist=0){
   return disk(0,y,0,r,n).map((v,i)=>{
    const a=T*i/n,branch=Math.max(0,Math.sin(5*a+.8))**4;
    v.applyAxisAngle(Y,twist).multiplyScalar(1+.052*Math.sin(a*4)+.033*Math.sin(a*13)+root*branch);
    v.y=y;return v;
   });
  }
  const rows=[ring(0,.302,.32),ring(.038,.30,.27),ring(.124,.274,.09,.02),
   ring(table-.069,.251,0,.056),ring(table-.012,.257,0,.052),ring(table,.246,0,.045)];
  join(rows,i=>['#ffecd1','#e6cdbf','#fcf8f3','#f2e6dd'][i%4],3,[.69,1.08,1.46,1.4,1.85],false);
  for(let i=0;i<n;i++){
   const a=rows.at(-1)[i],b=rows.at(-1)[(i+1)%n];
   tri(a,p(0,table,0),b,'#ffebd7',4,.86);
   if(i%3!==1){
    const root=rows[i%2][i],top=rows[4][i];
    const middle=root.clone().lerp(top,.25+.17*(i%4)).addScaledVector(p(Math.cos(T*i/n),0,Math.sin(T*i/n)),.018);
    tri(root,rows[2][(i+1)%n],middle,'#dfc7c9',3,.86);
    tri(top,middle,rows[3][(i+1)%n],i%3?'#d7b9ac':'#fff2db',3,i%3?1.:1.68);
   }
  }
  // An old iron reinforcement and individual driven brass studs.
  join([ring(.188,.278),ring(.196,.284),ring(.239,.281),ring(.246,.273)],blue,2,[.6,1,1.54],false);
  for(let i=0;i<13;i++){
   const a=i*T/13,out=p(Math.sin(a),0,Math.cos(a));
   const v=ring(.218,.282)[Math.round(((PI/2-a+T)%T)*n/T)%n];
   rod(v,v.clone().addScaledVector(out,.012),.014,brass,2,.01,7);
  }
  // Cut round. Both slabs retain their own end grain and squared split
  // surfaces. The notch terminates at the measured strike of the axe.
  for(const sign of [-1,1]){
   side=sign;
   const m=18,R=.158;
   const arch=(y,r,gap=0)=>Array.from({length:m+1},(_,j)=>{
    const a=j*PI/m,rr=r*(1+.046*Math.sin(a*5*sign+.52)+.033*Math.cos(a*9));
    return p(rr*Math.cos(a),y,sign*(gap+rr*Math.sin(a)));
   });
   const lip=height+.064,L=arch(table,.146,.001),B=arch(table+.014,R,.001),C=arch(height,R,.001),D=arch(lip-.009,.159,.003),E=arch(lip,.15,.003);
   const bark=willow?['#d4ffce','#b8e4c4','#ceffd2']:['#ffe3d6','#f5dadd','#ffeadf'];
   const glow=willow?3.25:1.38;
   for(let j=0;j<m;j++){
    const k=j+1;
    quad(L[j],B[j],B[k],L[k],'#b0834c');
    quad(B[j],C[j],C[k],B[k],bark[j%bark.length],3,glow);
    quad(C[j],D[j],D[k],C[k],bark[j%bark.length],3,glow*1.18);
    quad(D[j],E[j],E[k],D[k],honey);
    if(j%5===1)tri(B[j],D[j],B[j].clone().lerp(B[k],.19),'#412535');
   }
   quad(L[0],L[m],C[m],C[0],'#f8d6bf',5,.91);
   quad(C[0],C[m],E[m],E[0],'#ffebd7',5);
   for(let j=0;j<m;j++){
    tri(E[j],E[j+1],p(0,lip,sign*.003),willow?'#ffffed':'#fff3e1',4,1.02);
    if(j===4||j===13)tri(E[j],E[j].clone().lerp(E[j+1],.28),p(E[j].x*.37,lip+.002,E[j].z*.38),'#93503a');
   }
   // Pale strands catch on the newly hewn ridge.
   for(let j=0;j<7;j++){
    const x=(j-3)*.035;
    tri(p(x,lip,.004*sign),p(x+.012,lip,.006*sign),p(x-.002,lip+.006+.015*Math.sin(j*27)**2,.012*sign),'#fae0a2');
   }
   side=0;
  }
  // Shelf fungi and the stamped mark on the steel band.
  for(const [x,y,z,r] of [[-.21,.095,.202,.056],[-.161,.065,.235,.033],[.212,.112,.174,.046],[.237,.064,.189,.03]]){
   lathe(x,z,[[y-.036,r*.23],[y,r*.17],[y+.016,r*.21]],'#eac58b',0);
   lathe(x,z,[[y,r*.38],[y+.011,r],[y+.023,r*.86],[y+.04,r*.12]],'#cb4a23',0);
  }
  emblem(.043,.218,.3,.045);
  group.userData.slot=height;
 }else{
  const origin=p(...contact.shaftOrigin).applyAxisAngle(Y,yaw),direction=p(...contact.shaftAxis).applyAxisAngle(Y,yaw);
  const center=origin.clone().addScaledVector(direction,.18);
  group.position.set(center.x,0,center.z);
  const H=origin.y-.116;
  // Mortised trestles, through-tenons, copper shoes and the hanging maker's seal.
  for(let i=-1;i<=1;i+=2){
   for(let j=-1;j<=1;j+=2){
    const x=i*.308,z=j*.192;
    block(x,.397,z,.048,.397,.047,.011,'#ffebd9',6,-i*.146);
    block(x+i*.05,.058,z,.059,.047,.055,.01,blue,2);
    block(x+i*.05,.096,z,.061,.012,.056,.004,brass,2);
    rod(p(i*.33,.34,z),p(i*.108,H-.135,z),.035,warm,0,.027,6);
   }
   block(0,.32,i*.19,.4,.037,.032,.006,'#f6d2b5',1);
  }
  for(let i=-1;i<=1;i++)block(0,H-.046,i*.191,.434,.046,.094,.008,'#ffe4be',1);
  block(0,H-.121,.227,.397,.035,.032,.009,'#ead3c3',1);
  for(const s of [-1,1]){
   block(s*.377,H-.052,.288,.029,.063,.012,.005,blue,2);
   rod(p(s*.377,H-.048,.299),p(s*.377,H-.048,.316),.011,brass,2,.009);
  }
  block(0,H-.174,.275,.097,.166,.006,.004,'#9b2737');
  tri(p(-.097,H-.339,.282),p(.097,H-.339,.282),p(0,H-.423,.282),'#792938');
  for(let i=-1;i<=1;i+=2)block(i*.087,H-.174,.282,.005,.157,.002,.001,brass,2);
  emblem(0,H-.20,.286,.071);
  // Carving cradle. Keep a palm's width clear underneath the left hand.
  const along=(u,v=0,h=0)=>p((u-.18)*direction.x+v*direction.z,origin.y+h,(u-.18)*direction.z-v*direction.x);
  for(const i of [.008,.292]){
   const q=along(i);
   block(q.x,H+.042,q.z,.049,.042,.044,.006,'#834829');
   block(q.x,H+.09,q.z,.035,.012,.029,.004,brass,2);
   for(const s of [-1,1])rod(along(i,s*.022,-.019),along(i,s*.022,.002),.007,blue,2);
  }
  rod(along(-.31),along(.449),contact.shaftRadius,'#f6ce8a',0,contact.shaftRadius,11);
  rod(along(.448),along(.496),.013,'#cf8042',0,.005);
  for(const u of [-.273,-.218,.405])rod(along(u-.011),along(u+.01),.014,'#9c302d');
  // Spare flights and completed arrows in a leather tube on the far rail.
  const x=.318,z=-.128;
  lathe(x,z,[[H,.091],[H+.015,.095],[H+.243,.072],[H+.254,.084]],'#64333a',0);
  for(const y of [H+.016,H+.239])lathe(x,z,[[y,.093],[y+.007,.097],[y+.021,.094]],brass,2);
  for(let i=0;i<5;i++){
   const start=p(x,H+.181,z),end=p(x+(i-2)*.06,H+.48+.036*((i*7)%3),z+Math.cos(i*8)*.08);
   rod(start,end,.006,'#efbd75');
   const axis=end.clone().sub(start).normalize();
   for(const d of [-1,1]){
    const a=end.clone().addScaledVector(axis,-.154),b=end.clone().addScaledVector(axis,-.037);
    const c=b.clone().add(p(.027*d,.024,0)),q=a.clone().lerp(c,.24).add(p(.014*d,.003,0));
    quad(a,b,c,q,i%2?'#db4c38':'#2b878c');tri(q,c,b,i%2?'#fd955d':'#88f4df');
   }
   rod(end.clone().addScaledVector(axis,-.056),end,.008,'#f5bb71',2);
  }
  group.userData.axis=direction;
  group.userData.origin=origin;
 }
 for(const a of layers.values()){
  const geo=new THREE.BufferGeometry();
  for(const [name,arr,size] of [['position',a.xyz,3],['color',a.pigment,3],['uv',a.uv,2]])if(arr.length)geo.setAttribute(name,new THREE.Float32BufferAttribute(arr,size));
  geo.computeVertexNormals();geo.computeBoundingSphere();
  const mat=new THREE.MeshStandardMaterial({side:THREE.DoubleSide,vertexColors:true,metalness:a.mat===2?.54:.014,roughness:a.mat===2?.37:.81,map:a.mat===1?ink:null});
  const mesh=new THREE.Mesh(geo,mat);mesh.castShadow=mesh.receiveShadow=true;mesh.userData.split=a.side;
  group.add(mesh);
 }
 return group;
}

function timberSettle(q,phase){
 if(q.kind!=='wood')return;
 // Once the bit seats, the cut opens away from either side of its plane.
 // The next billet is in position before the resting pose.
 const t=clamp((phase-.604)/.128,0,1),reset=clamp((phase-.83)/.159,0,1);
 const angle=.29*t*t*(3-2*t)*(1-reset*reset*(3-2*reset));
 for(const piece of q.prop.children){
  const sign=piece.userData.split;
  if(!sign)continue;
  const hinge=q.prop.userData.slot-.212;
  piece.rotation.x=sign*angle;
  piece.position.set(0,hinge*(1-Math.cos(angle)),sign*(.067*angle-hinge*Math.sin(angle)));
 }
}

function timberChips(frame,scale){
 const carve=frame.pose==='fletch',f=frame.phase;
 if(reducedMotion()||!frame.working)return;
 const age=(f-(carve?.31:.625)+1)%1;
 if(age>(carve?.56:.335))return;
 ctx.save();ctx.scale(scale,scale);
 if(carve){
  // The shaving curls behind the working edge. Keep the cut visible at
  // the level of the hands, independent from the production timer.
  const t=age/.56;
  ctx.translate(-2-10*t,1+12*t*t);ctx.rotate(-t*1.7);ctx.globalAlpha=Math.min(1,10*t,4*(1-t));
  ctx.beginPath();ctx.moveTo(0,0);ctx.bezierCurveTo(2,-1,-1,-5,-3,-4);ctx.bezierCurveTo(-6,-3,-3,1,-2,-1);
  ctx.strokeStyle='#ffd787';ctx.lineWidth=.61;ctx.stroke();
 }else{
  const t=age/.335;
  for(let j=0;j<10;j++){
   const amp=rng(j,8,frame.workCycle),x=(j%2?1:-1)*(6+amp*24)*t;
   const y=-(9+rng(j,3,2)*34)*t+28*t*t;
   ctx.save();ctx.translate(x,y);ctx.rotate(.6*j+t*(j%2?-6:7));
   ctx.globalAlpha=1-t*t;ctx.fillStyle=j%3===0?'#864632':j%2?'#ffe9a9':'#f2ad59';
   ctx.beginPath();ctx.moveTo(-.74,0);ctx.lineTo(.44,-.6);ctx.lineTo(1.65+amp,1.4);ctx.closePath();ctx.fill();ctx.restore();
  }
 }
 ctx.restore();
}

function timberAmbient(kind,x,y,dw,dh,time){
 const inside=kind==='fletch',steady=reducedMotion(),t=steady?0:time;
 ctx.save();ctx.translate(x,y);ctx.scale(dw,dh);
 const px=inside?.193:.847,py=inside?.294:.344;
 const light=ctx.createRadialGradient(px,py,0,px,py,.098+.002*Math.cos(t*4));
 light.addColorStop(0,'#ffcf7188');light.addColorStop(.4,'#ff9d412b');light.addColorStop(1,'#ff8c1800');
 ctx.fillStyle=light;ctx.fillRect(px-.11,py-.11,.22,.22);
 if(!steady){
  for(let j=0;j<18;j++){
   const rise=(rng(j,5,6)+t*(.05+.034*rng(j,2,7)))%1;
   const mx=.215+.57*rng(j,5,7)+Math.sin(t*.55+j)*.014;
   const my=.73-.64*rise,star=rng(j,2,4)*.00125+.00066;
   ctx.globalAlpha=Math.sin(rise*Math.PI)*(.45+.4*Math.sin(j+.7*t));
   ctx.fillStyle=j%4?'#ffcf80':'#acece8';ctx.beginPath();ctx.ellipse(mx,my,star,star*2,0,0,Math.PI*2);ctx.fill();
  }
 }
 ctx.restore();
}
