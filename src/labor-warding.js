// The veil hangs over the far beam of a horizontal loom. Position, twist
// and the delayed ripple below the roll follow the left-hand beating stroke.
// The shorter altar cloth uses the other half of the embroidered sheet.
function wardVeil(r,loom){
 const nx=24,ny=20,count=(nx+1)*(ny+1),points=new Float32Array(count*3);
 const geo=new THREE.BufferGeometry(),uv=[],pigment=[],faces=[];
 for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
  const s=i/nx,t=j/ny,f=(j*(nx+1)+i);
  uv.push((loom?0:.5)+.009+.482*s,.982-.465*t);
  const x=1.04+.11*Math.sin(s*19+t*.52)-.23*Math.sin(t*Math.PI)**2;
  pigment.push(x,x,x);
  if(i<nx&&j<ny)faces.push(f,f+nx+1,f+1,f+1,f+nx+1,f+nx+2);
 }
 const pos=new THREE.BufferAttribute(points,3);pos.setUsage(THREE.DynamicDrawUsage);
 geo.setIndex(faces);geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
 geo.setAttribute('color',new THREE.Float32BufferAttribute(pigment,3));geo.setAttribute('position',pos);
 const silk=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({map:r.ink,vertexColors:true,roughness:.92,metalness:0,side:THREE.DoubleSide}));
 silk.name=loom?'Moon moth • figured silk':'Celestial embroidery';silk.castShadow=silk.receiveShadow=true;
 const wave=phase=>{
  for(let j=0;j<=ny;j++){
   const t=j/ny;
   // The first two rows wrap around the beam, then hang under gravity.
   const curve=Math.sin(Math.min(t/.12,1)*Math.PI*.5),drop=Math.max(0,t-.09);
   const k=phase-t*.17;
   const energy=loom?laborReturn(k,[.60,.76,.815])-.44*laborReturn(k,[.775,.83,.903]):0;
   for(let i=0;i<=nx;i++){
    const s=i/nx,u=s-.5,dip=1-4*u*u;
    const fold=Math.sin(23*s+t*.92)+.66*Math.sin(42*s+Math.sin(t*2+s)*.91);
    let x,y,z;
    if(loom){
     x=.015+u*(.512-.029*t+.019*Math.sin(t*4))+.013*t*Math.sin(t*4.6);
     y=.965-.518*drop-.011*dip-.008*t*fold+.011*energy*dip;
     z=.628+.059*curve+drop*(.022*fold+.078*energy)+.018*t;
    }else{
     x=-.018+u*.276;
     y=.843-.383*drop-.05*dip*t*t-.005*t*fold;
     z=.603+.101*curve+.025*t*fold-.023*t;
    }
    pos.setXYZ(j*(nx+1)+i,x,y,z);
   }
  }
  pos.needsUpdate=true;geo.computeVertexNormals();
 };
 wave(0);geo.computeBoundingSphere();geo.boundingSphere.radius+=.1;
 r.group.add(silk);return wave;
}

// Fourteen pairs of threads travel to opposite heddles. During the pass
// the maple shuttle fits between the two warp planes. During the beat they
// exchange height, then open for the return.
function wardShed(r,contact){
 const n=28,rows=9,geo=new THREE.BufferGeometry(),color=[],indices=[];
 const pos=new THREE.BufferAttribute(new Float32Array(n*rows*6),3);pos.setUsage(THREE.DynamicDrawUsage);
 const dyes=['#99d4cc','#275166','#ffcf75','#477574'].map(hex=>new THREE.Color(hex));
 for(let i=0;i<n;i++)for(let j=0;j<rows;j++){
  const f=(i*rows+j)*2,c=dyes[(i*3)%4];
  color.push(c.r,c.g,c.b,c.r,c.g,c.b);
  if(j)indices.push(f-2,f-1,f,f,f-1,f+1);
 }
 geo.setAttribute('color',new THREE.Float32BufferAttribute(color,3));geo.setAttribute('position',pos);geo.setIndex(indices);
 const silk=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({side:THREE.DoubleSide,vertexColors:true,roughness:.8}));
 silk.receiveShadow=true;silk.name='Heddles • split warp';r.group.add(silk);
 const [axisX,y]=contact.shuttle.fromPoint;
 const set=(phase,stroke)=>{
  const clear=(1-2*laborReturn(phase,[.51,.76,.97]));
  for(let i=0;i<n;i++){
   const u=i/(n-1),x=axisX+.19+u*.272;
   for(let j=0;j<rows;j++){
    const t=j/(rows-1),d=.235+.399*t,k=(i*rows+j)*2;
    const open=Math.sin(t*Math.PI)**.66;
    const h=y-.021+.013*t+(i%2?1:-1)*.061*open*clear+.013*open*(1-stroke);
    const width=.0025+.0011*open;
    pos.setXYZ(k,x-width,h,d);pos.setXYZ(k+1,x+width,h,d);
   }
  }
  pos.needsUpdate=true;geo.computeVertexNormals();
 };
 set(0,0);geo.computeBoundingSphere();geo.boundingSphere.radius+=.1;return set;
}

function wardLoom(r,contact){
 const {group,p,rod,face,join,ring,plank,T}=r;
 const brass='#fff0c7',oak='#75402c',buff='#a9693e',blue='#173749';
 const {beater:b}=contact;
 for(const s of [-1,1]){
  const x=.015+s*.287;
  for(const j of [-1,1]){
   const z=.43+j*.203;
   const foot=p(x+s*.052,.024,z+j*.021),knee=p(x+s*.006,.73,z);
   rod(foot,knee,.044,oak,'oak','frame',.031,8);
   rod(knee,p(x,.91,z),.035,buff,'oak','frame',.043,8);
   rod(foot.clone().setY(.002),foot.clone().setY(.051),.052,blue);
   rod(foot.clone().setY(.037),foot.clone().setY(.057),.053,brass,'brass');
   for(const h of [.70,.82,.86])rod(p(x,h,z),p(x,h+.009,z),.046,brass,'brass');
   rod(p(x+s*.022,.33,z),p(.015+s*.076,.825,z),.017,oak,'oak','frame',.027,8);
  }
  plank(x,.845,.44,.038,.052,.257,buff);
  const f=x+s*.04;
  for(let j=0;j<5;j++){
   const z=.275+.079*j;
   const gold=(y,d,h)=>p(f+s*h,y,z+d);
   for(const t of [-1,1]){
    face(gold(.87,0,0),gold(.838,.026*t,0),gold(.838,0,.008),brass,'brass');
    face(gold(.812,0,0),gold(.838,.026*t,0),gold(.838,0,.008),'#dfa15f','brass');
   }
  }
  for(const h of [.883,.811])rod(p(f,h,.194),p(f,h,.687),.005,brass,'brass');
  for(const j of [-1,1]){
   const z=.43+j*.203;
   const toe=p(x+s*.044,.06,z+j*.021);
   const pt=(t,d=0)=>toe.clone().lerp(p(x,.782,z),t).add(p(d,0,.024));
   for(const t of [.061,.12,.83]){
    rod(pt(t),pt(t+.02),.036,brass,'brass','frame',.037,7);
   }
   rod(pt(.18,.011),pt(.74,.011),.008,buff,'oak','frame',.005);
  }
  plank(x,.80,.44,.039,.008,.26,brass,'brass');
  plank(x+s*.026,.26,.43,.021,.024,.252,oak);
  for(const z of [.231,.633]){
   rod(p(x,.831,z),p(x,.959,z),.046,oak,'oak','frame',.041);
   rod(p(x,.901,z),p(x,.915,z),.05,brass,'brass');
  }
  // A carved ivory wheel, pinned into each end of the cloth roller.
  const a=.015+s*.317;
  rod(p(x,.914,.633),p(a+s*.018,.914,.633),.063,blue,'oak','frame',.069,16);
  rod(p(a+s*.016,.914,.633),p(a+s*.025,.914,.633),.069,brass,'brass','frame',.063,16);
  rod(p(a+s*.024,.914,.633),p(a+s*.041,.914,.633),.039,buff,'oak','frame',.024);
  rod(p(a+s*.04,.914,.633),p(a+s*.046,.914,.633),.016,'#67e9da','light');
  for(let i=0;i<6;i++){
   const v=T*i/6;
   rod(p(a+s*.026,.914+.043*Math.cos(v),.633+.043*Math.sin(v)),p(a+s*.027,.914+.067*Math.cos(v),.633+.067*Math.sin(v)),.007,blue);
  }
 }
 for(const z of [.231,.633]){
  plank(.015,.778,z,.302,.031,.028,oak);
  rod(p(-.302,.915,z),p(.333,.915,z),.045,buff,'oak','frame',.045,24);
  for(let j=0;j<5;j++){
   const x=-.115+j*.055;
   rod(p(x,.914,z),p(x+.042,.914,z),.046,j%2?blue:'#4b7e84','oak','frame',.046,18);
  }
 }
 // A rod above the warp, with a hand-sized brass-bound grip and reed teeth.
 // The pivot itself is the center of the left palm.
 const o=p(...b.fromPoint),h=(x,y,z=0)=>o.clone().add(p(x,y,z));
 rod(h(-.449,0),h(.076,0),.017,oak,'oak','reed',.017,12);
 rod(h(-.058,0),h(.059,0),.018,blue,'oak','reed',.018,12);
 for(const x of [-.442,-.39,-.066,.061]){
  rod(h(x,0),h(x+.01,0),.022,brass,'brass','reed',.022);
 }
 for(let i=0;i<29;i++){
  const x=-.355+.00973*i;
  rod(h(x,-.008),h(x,-.081),.0023,i%4?buff:brass,i%4?'oak':'brass','reed',.0022,4);
 }
 rod(h(-.391,-.081),h(-.06,-.081),.008,brass,'brass','reed');
 for(const x of [-.39,-.066])rod(h(x,0),h(x,-.081),.008,buff,'oak','reed');
 // A hanging charm set beyond the throw and a tray of skeins below it.
 for(const x of [-.246,.276]){
  const y=.74,z=.65;
  for(let k=0;k<3;k++){
   const u=x+(k-1)*.013;
   rod(p(u,y,z),p(u,.423+.037*(k%2),z+.016),.0035,brass,'brass');
   rod(p(u,.482,z+.015),p(u,.339+.026*(k%2),z+.019),.009,'#8e2136','oak','frame',.013);
   rod(p(u,.481,z+.015),p(u,.457,z+.016),.012,brass,'brass');
  }
 }
 plank(.015,.295,.421,.292,.022,.179,oak);
 plank(.015,.298,.60,.293,.005,.006,brass,'brass');
 for(let j=0;j<5;j++){
  const x=-.185+.1*j,z=.433+.024*Math.sin(j*5),top=.46+.04*Math.sin(j);
  rod(p(x,.306,z),p(x,top,z),.022,buff);
  for(const h of [.317,top-.009])rod(p(x,h,z),p(x,h+.011,z),.049,buff,'oak','frame',.049,12);
  for(let i=0;i<5;i++){
   const h=.331+(top-.37)*i/5;
   const w=.048-.003*i/5;
   rod(p(x,h,z),p(x,h+.004,z),w,i===2?brass:'#925e4d',i===2?'brass':'oak','frame',w,12);
  }
  rod(p(x,.323,z),p(x,top-.012,z),.047,['#ae3140','#336c79','#edd39a','#8d5839','#38517c'][j],'oak','frame',.042,12);
 }
 const wave=wardVeil(r,true),shed=wardShed(r,contact);
 r.finish();
 const reed=group.children.filter(m=>m.userData.pivot==='reed'),travel=p(...b.toPoint).sub(o);
 group.userData.animate=phase=>{
  const stroke=laborReturn(phase,b.phases);
  for(const m of reed)m.position.copy(travel).multiplyScalar(stroke);
  wave(phase);shed(phase,stroke);
 };
 group.userData.reed=reed;
 return group;
}

// Each luminous segment terminates exactly at the pre-baked graver path.
// The inlay has a darker backing that stays visible while the tool returns.
function wardInlay(r,c,point){
 const geo=new THREE.BufferGeometry(),xyz=new THREE.BufferAttribute(new Float32Array(48),3),indices=[];
 const segments=c.pointsUV.slice(1).map(([x1,y1],i)=>{
  const [x,y]=c.pointsUV[i],dx=x1-x,dy=y1-y,d=Math.hypot(dx,dy);
  function corners(width,h,t){
   const ox=width*dy/d,oy=-width*dx/d,u=x+dx*t,v=y+dy*t;
   return [point(x+ox,y+oy,h),point(u+ox,v+oy,h),point(u-ox,v-oy,h),point(x-ox,y-oy,h)];
  }
  r.quad(...corners(.007,.0006,1),'#16263e');
  const k=4*i;indices.push(k,k+1,k+2,k+2,k+3,k);
  return {full:corners(.004,.0012,1)};
 });
 geo.setIndex(indices);geo.setAttribute('position',xyz);xyz.setUsage(THREE.DynamicDrawUsage);
 const cut=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({side:THREE.DoubleSide,color:'#aafafa',transparent:true,depthWrite:false}));
 cut.name='Incised star';cut.frustumCulled=false;cut.renderOrder=2;r.group.add(cut);
 const sample=phase=>{
  for(let i=0;i<4;i++){
   const t=laborCurve(phase,c.phases[i],c.phases[i+1]),{full}=segments[i];
   for(let j=0;j<4;j++){
    const v=full[j],start=full[j===2?3:0],m=j===0||j===3?1:t;
    xyz.setXYZ(4*i+j,start.x+m*(v.x-start.x),start.y+m*(v.y-start.y),start.z+m*(v.z-start.z));
   }
  }
  xyz.needsUpdate=true;cut.material.opacity=1-laborCurve(phase,.84,.975);
 };
 sample(0);
 return sample;
}
function wardAltar(r,contact){
 const {group,p,rod,ring,join,T,plank,quad,face}=r,c=contact.frame;
 const X=p(...c.u),Z=p(...c.v),N=p(...c.normal),o=p(...c.origin);
 const point=(x,z,h)=>o.clone().addScaledVector(X,x).addScaledVector(Z,z).addScaledVector(N,h);
 const gold='#fff2ce',blue='#233852',bronze='#ba8053',frost='#b9fff8';
 const disk=(radius,height,n=48)=>ring(point(0,0,height),radius,radius,n,X,Z);
 // A column of cut slate under a level shoulder and tilted brass bed.
 const course=(profile,color,finish='slate',n=12)=>{
  join(profile.map(([y,w])=>ring(p(o.x,y,o.z),w,w,n,undefined,undefined,T/(2*n))),color,finish,'frame',[.68,1.15,1.32,.88,1.22]);
 };
 course([[.01,.328],[.039,.341],[.084,.335],[.114,.289],[.126,.286]],'#e7e0ed');
 course([[.097,.315],[.112,.311],[.136,.285],[.142,.28]],gold,'brass');
 course([[.14,.268],[.17,.266],[.254,.19],[.498,.158],[.652,.184],[.727,.25]],'#eee8ff');
 course([[.175,.27],[.192,.263],[.207,.246]],gold,'brass');
 course([[.676,.227],[.693,.243],[.709,.247]],gold,'brass');
 // Ribs split into two ogees and meet the overhanging ledge.
 for(let i=0;i<8;i++){
  const a=T*i/8;
  const rib=(h,d,k=0)=>p(o.x+d*Math.sin(a+k),h,o.z+d*Math.cos(a+k));
  const A=rib(.189,.257),B=rib(.281,.202),C=rib(.534,.19);
  rod(A,B,.021,gold,'brass','frame',.011,6);
  rod(B,C,.011,gold,'brass','frame',.008,6);
  for(const s of [-1,1]){
   const D=rib(.589,.206,.069*s),E=rib(.632,.229,.231*s);
   rod(C,D,.009,gold,'brass','frame',.012,6);
   rod(D,E,.012,gold,'brass','frame',.009,6);
   rod(E,rib(.708,.265,.39*s),.009,gold,'brass','frame',.021,6);
  }
  // An encircling bezel seats each stone against the fluting.
  const jewel=rib(.407,.198);
  rod(rib(.283,.196),rib(.366,.199),.011,gold,'brass','frame',.013);
  rod(rib(.459,.199),rib(.534,.19),.013,gold,'brass','frame',.009);
  for(const s of [-1,1]){
   const holder=rib(.407,.197,s*.109);
   rod(rib(.36,.20),holder,.006,gold,'brass','frame',.008,6);
   rod(holder,rib(.46,.20),.008,gold,'brass','frame',.006,6);
  }
  join([ring(rib(.368,.202),.002,.002,5),ring(jewel,.022,.022,5),ring(rib(.461,.203),.002,.002,5)],'#72d8db','light');
 }
 course([[.71,.245],[.741,.305],[.785,.304],[.817,.287],[.827,.27]],'#fff6f0');
 course([[.729,.293],[.742,.318],[.752,.316]],gold,'brass',24);
 course([[.786,.313],[.801,.31],[.81,.306]],gold,'brass',24);
 course([[.826,.181],[.845,.168],[.851,.149]],blue,'oak',24);
 join([ring(p(o.x,.833,o.z),.115,.115,24),disk(.145,-.069,24),disk(.168,-.056,24)],bronze,'brass');
 join([disk(.162,-.062),disk(.182,-.051),disk(.18,-.031),disk(.162,-.02)],gold,'brass','frame',[.82,1.1,1.54]);
 join([disk(contact.radius,-contact.thickness),disk(contact.radius,-.005),disk(contact.radius-.005,0)],'#99a6c0','slate','frame',[1.21,1.63]);
 // A raised bail leaves space below the fist. Twin shoes are riveted
 // through the brass rim outside the palm. The spindle follows the
 // contact ledger, so both end caps move with the actual grasp.
 const grip=p(...contact.grip),axis=p(...contact.gripAxis).normalize();
 const radial=N.clone().cross(axis).normalize();
 const bar=z=>grip.clone().addScaledVector(axis,z);
 const loop=(z,a,b=a,n=12)=>ring(bar(z),a,b,n,N,radial);
 join([loop(-.079,.010),loop(-.064,.0117),loop(.064,.0117),loop(.079,.010)],blue,'oak','frame',[.58,1,.63]);
 for(const sign of [-1,1]){
  const at=sign*.08;
  const heel=o.clone().addScaledVector(radial,Math.sqrt(.155**2-at*at)).addScaledVector(axis,at).addScaledVector(N,-.039);
  const knee=bar(at).addScaledVector(radial,-.028).addScaledVector(N,-.025);
  const toe=bar(at).addScaledVector(N,-.006);
  rod(heel,knee,.014,bronze,'brass','frame',.011);
  rod(knee,toe,.012,gold,'brass','frame',.014);
  const rows=[[.059,.012],[.063,.015],[.068,.014],[.074,.019],[.083,.019],[.089,.013],[.091,.006]];
  if(sign<0)rows.reverse();
  join(rows.map(([t,r])=>loop(sign*t,r,r,10)),(i,j)=>j===3?bronze:gold,'brass','frame',[.65,1.18,.87,1.42,.98,.72]);
  const end=bar(sign*.09);
  rod(end,bar(sign*.096),.008,frost,'slate','frame',.004,7);
 }
 for(let i=0;i<32;i++){
  const a=i*T/32,b=a+T/80,L=i%4===0?.101:i%2?.121:.115;
  const pt=(theta,d,h=.0007)=>point(Math.cos(theta)*d,Math.sin(theta)*d,h);
  face(pt(a,.134),pt(b,.134),pt((a+b)*.5,L),i%4?'#d69e55':frost,i%4?'oak':'light');
  quad(pt(a,.106),pt(a+T/32,.106),pt(a+T/32,.109),pt(a,.109),'#f1bc6f');
 }
 for(const s of [-1,1]){
  const a=point(.034*s,0,.0008);
  for(const t of [-1,1])face(a,point(0,t*.012,.002),point(0,.047*t,.001),'#92fffb','light');
 }
 // A crescent lip binds the short red cloth under the graver.
 for(let i=0;i<7;i++){
  const a=(i-3)*.041;
  rod(p(a-.018,.838,.598),p(a-.018,.851,.598),i%3?.006:.011,gold,'brass');
 }
 rod(p(-.171,.843,.609),p(.135,.843,.609),.009,gold,'brass');
 wardVeil(r,false);
 group.userData.animate=wardInlay(r,contact,point);
 return r.finish();
}
function laborWarding(kind,yaw){
 const loom=kind==='ward';
 const r=laborArtisan(loom?'The moth loft':'Star graver',yaw,campArt[7]);
 const contact=D3_WARDING_CATALOG[kind].contact;
 return loom?wardLoom(r,contact):wardAltar(r,contact);
}
function wardAmbient(kind,x,y,w,h,time){
 if(reducedMotion())return;
 const loom=kind==='ward';
 ctx.save();ctx.translate(x,y);ctx.scale(w/1000,h/500);
 for(const [lx,ly] of (loom?[[258,112]]:[[194,169],[780,94]])){
  const pool=ctx.createRadialGradient(lx,ly,1,lx,ly,63);
  pool.addColorStop(0,'#ffe9a4');pool.addColorStop(1,'#ff8d2600');
  ctx.fillStyle=pool;ctx.globalAlpha=.13+.028*Math.sin(time*3+lx);ctx.fillRect(lx-65,ly-65,130,130);
 }
 for(let i=0;i<24;i++){
  const age=(time*.22+rng(i,73,2))%1;
  const u=110+775*rng(i,18,2)+12*Math.sin(i+age*3.4),v=338-210*age+47*rng(i,24,9);
  ctx.globalAlpha=Math.sin(age*Math.PI)*.67;ctx.fillStyle=i%4?'#ffe794':'#79fffe';
  ctx.beginPath();ctx.arc(u,v,.43+.7*rng(i,14,6),0,Math.PI*2);ctx.fill();
 }
 ctx.restore();
}
function wardImpact(q,frame,scale){
 if(!frame.working||reducedMotion())return;
 const loom=q.kind==='ward',t=frame.phase;
 const life=loom?Math.max(0,1-Math.abs(.75-t)*9):laborCurve(t,.16,.21)*(1-laborCurve(t,.81,.87));
 if(!life)return;
 ctx.save();ctx.translate(q.impact.x,q.impact.y);ctx.scale(scale,scale);
 const radius=loom?8:14,g=ctx.createRadialGradient(0,0,.15,0,0,radius);
 g.addColorStop(0,'#fffce3');g.addColorStop(.13,'#b7ffeabd');g.addColorStop(1,'#31d3ff00');
 ctx.globalAlpha=life*.84;ctx.fillStyle=g;ctx.fillRect(-radius,-radius,2*radius,2*radius);
 for(let i=0;i<8;i++){
  const k=(i*.14+t*3)%1,x=(i%2?-1:1)*k*(3+i),y=-Math.sin(k*2.4)*(4+i*.7);
  ctx.globalAlpha=life*Math.sin(k*Math.PI);ctx.fillStyle=i%2?'#aafcff':'#fff8ca';
  ctx.fillRect(x-.32,y-.32,.64,.64);
 }
 ctx.restore();
}
