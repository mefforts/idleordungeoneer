// Salvage props are authored on the same Y-up, metre-scale root as the
// workshop skeleton. Only the handful of moving surfaces leave the frame.
function caravanStone(key){
 if(key.startsWith('sapphire'))return ['#192854','#2366c6','#67c4ff','#c5f7ff'];
 if(key.startsWith('garnet'))return ['#521132','#b72342','#ff684b','#ffe0a1'];
 if(key==='restoreEnchanted'||key==='deepScavenge')return ['#31174c','#8654b4','#d6a2ff','#ffecff'];
 if(key==='ancientScavenge'||key==='cleanAncient')return ['#542511','#c47531','#fea64a','#fff5ba'];
 return ['#184559','#298889','#89e3c9','#fff3c9'];
}
function caravanDig(r,c,palette){
 const {p,rod,ring,join,face,quad,plank,T}=r;
 const [shade,ink,glaze,gleam]=palette;
 const bone='#ffe5bc',seal='#f5cc83',green='#476c55';
 const [soil,furrow]=c.points.map(a=>p(...a));
 const y=soil.y,z=(soil.z+furrow.z)/2;
 // An exposed channel through accumulated soil, surrounded by broken
 // tesserae. The boot nearest the dig plants on the low side of the cut.
 const rim=(radius,h)=>Array.from({length:28},(_,i)=>{
  const a=T*i/28,x=Math.cos(a),v=Math.sin(a);
  const d=radius*(1+.072*Math.sin(5*a)+.037*Math.cos(9*a));
  return p(.035+.63*d*x,h+.012*Math.sin(i*6.6)*radius,z+.326*d*v);
 });
 join([rim(1.03,.005),rim(.96,.071),rim(.78,.136),rim(.55,.161)],
  (i,j)=>['#59575b','#704e40','#936448','#795447','#ac7a57'][(i+3*j)%5],'oak','frame',[.58,.92,1.03]);
 const cut=(d,h)=>[[-1,-.72],[-.7,-1],[.75,-1],[1,-.69],[1,.74],[.61,1],[-.81,1],[-1,.76]]
  .map(([u,v])=>p(soil.x+.119*u*d,h,z+.171*v*d));
 join([cut(1.33,.142),cut(1.08,y-.006),cut(1,y)],'#91604a','oak','frame',[1,.87]);
 for(let i=0;i<23;i++){
  const a=T*(i+.14)/23,v=.78+.105*Math.sin(4*a),x=.035+.591*v*Math.cos(a),q=z+.308*v*Math.sin(a);
  if(Math.abs(x)<.204||x>.108&&x<.386&&q<.74)continue;
  const width=.046+.047*(.5+.5*Math.cos(17*a));
  const pebble=(k,h)=>ring(p(x+k*.01,h,q),width*k,width*.73*k,6,undefined,undefined,a);
  join([pebble(.94,.084),pebble(1,.139),pebble(.67,.161+.042*Math.abs(Math.sin(5*a)))],
   i%3?'#c5b6a0':'#e1d5ab','slate','frame',[.81,1.18]);
  if(i%4===0){
   const root=p(x,.154,q);
   for(let j=-1;j<=1;j++){
    const mid=root.clone().add(p(.025*j,.05,-.012*j));
    const tip=root.clone().add(p(.091*j,.13-.046*Math.abs(j),-.025));
    face(root,mid.clone().add(p(-.022,0,0)),tip,green);
    face(root,tip,mid.clone().add(p(.021,0,0)),'#a4af65');
   }
  }
 }
 // Two raised rails and a field of old brass studs show the direction
 // of the scrape. Hold their inside edges clear of the steel.
 for(const s of [-1,1]){
  const bx=soil.x+.135*s;
  plank(bx,.153,z,.018,.036,.18,'#d2b493','slate');
  for(let i=-2;i<=2;i++)rod(p(bx,.186,z+.071*i),p(bx,.198,z+.071*i),.012,bone,'brass','frame',.009,6);
 }
 // A little wayfinder's shield hangs below a wrapped crossbar. The face
 // follows the relic's YXZ lift, including the backward swing at the top.
 const id='relic',bar=c.relic;
 const spans=[[-.303,.024],[-.281,.072],[-.223,.110],[-.154,.115],[-.098,.091],[-.071,.044]];
 const outline=(height,width)=>[[-1,.42],[-.73,.92],[0,1.12],[.73,.92],[1,.42],[1,-.56],[.7,-1],[-.7,-1],[-1,-.56]]
  .map(([x,t])=>p(x*width,height,.031*t));
 join(spans.map(a=>outline(...a)),(i,j)=>i<4?ink:shade,'oak',id,[.72,.87,1,.88,1.43]);
 for(const s of [-1,1]){
  let last=p(.021*s,-.303,.021);
  for(const [h,w] of spans.slice(1)){
   const stop=p(.87*w*s,h,.024);
   rod(last,stop,.009,bone,'brass',id,.009,6);last=stop;
  }
  const post=p(s*bar.width*.5,0,0);
  rod(last,post,.012,bone,'brass',id,.009,6);
  rod(p(post.x*.93,0,0),p(post.x*1.12,0,0),.023,seal,'brass',id);
  for(const [h,w] of [[-.178,.081],[-.206,.078],[-.234,.061]]){
   const point=p(s*w,h,.034),top=p(s*.014,h+.021,.04);
   face(point,top,p(s*.017,h+.007,.04),glaze,'oak',1,id);
  }
 }
 rod(p(-bar.width/2,0,0),p(bar.width/2,0,0),bar.radius,'#522932','oak',id);
 const sealR=(z,d)=>ring(p(0,-.148,z),d,d,8,p(1),p(0,-1),T/16);
 join([sealR(.027,.05),sealR(.043,.051),sealR(.049,.04)],bone,'brass',id,[.8,1.38]);
 join([sealR(.049,.036),sealR(.061,.023),sealR(.064,.016)],i=>i%2?glaze:gleam,'light',id,[.88,1.08]);
 for(const s of [-1,1])face(p(-.012,-.155,.063),p(.012,-.155,.063),p(0,-.148+s*.067,.051),seal,'oak',1,id);
}

function caravanBench(r,clean,palette){
 const {p,ring,join,rod,plank,quad,face}=r;
 const [shade,ink,glaze,gleam]=palette;
 const brass='#ffdeb2',wood='#673e37',edge='#bd7747',teal='#203444';
 // The lapidary works against an oxblood pad let into a travelling chest.
 // A split apron under the top leaves room for the standing knee.
 const lift=clean?0:.03,Y=.745+lift,Z=.531;
 for(const s of [-1,1])for(const t of [-1,1]){
  const x=.396*s,z=Z+.153*t;
  const knee=h=>p(x+s*.046*(Y-h),h,z+t*.064*(Y-h));
  rod(knee(.012),knee(.585),.029,wood,'oak','frame',.048);
  rod(knee(.01),knee(.049),.042,brass,'brass','frame',.036);
  rod(knee(.471),knee(.526),.053,brass,'brass','frame',.055);
  rod(knee(.445),p(x*.72,.564,z),.019,edge);
 }
 for(const s of [-1,1]){
  rod(p(.417*s,.24,Z-.169),p(.417*s,.24,Z+.169),.024,edge);
  plank(.421*s,.56,Z,.016,.027,.206,brass,'brass');
 }
 plank(0,.26,Z,.419,.026,.027,wood);
 plank(0,.622,Z,.456,.073,.202,wood);
 for(let j=-1;j<=1;j++){
  const x=j*.286;
  plank(x,.624,Z+.207,.136,.061,.01,'#995336');
  plank(x,.626,Z+.219,.122,.044,.006,wood);
  rod(p(x,.624,Z+.221),p(x,.624,Z+.244),.019,brass,'brass','frame',.013);
 }
 plank(0,Y-.043,Z,.492,.037,.238,teal);
 plank(0,Y-.044,Z,.497,.007,.243,brass,'brass');
 plank(0,Y-.008,Z,.495,.012,.241,edge);
 plank(0,Y+.007,Z,.331,.006,.211,clean?'#522531':'#192b3c');
 for(const x of [-.468,-.364,.364,.468])for(const z of [Z-.219,Z+.219])rod(p(x,Y,z),p(x,Y+.012,z),.009,brass,'brass');
 const X=-.407;
 // A shallow bowl of chips and a stoppered phial reflect the stone color.
 const foot=(h,w)=>ring(p(X,Y+h,Z+.085),w,w,12);
 join([foot(.004,.04),foot(.019,.045),foot(.05,.078),foot(.061,.081)],brass,'brass');
 join([foot(.061,.078),foot(.066,.064)],shade);
 for(let i=0;i<9;i++){
  const a=i*2.4,q=p(X+.043*Math.cos(a),Y+.063,Z+.085+.041*Math.sin(a));
  join([ring(q,.016,.018,5),ring(q.clone().add(p(.005,.011+.013*(i%2),.002)),.008,.009,5)],i%2?glaze:ink);
 }
 for(const side of [-1,1]){
  const x=.413*side,z=Z-.108,stem=(h,w)=>ring(p(x,Y+h,z),w,w,9);
  join([stem(.005,.046),stem(.026,.057),stem(.099,.054),stem(.143,.023),stem(.18,.024)],side<0?teal:ink,'oak','frame',[.71,.92,1.2,.9]);
  join([stem(.121,.04),stem(.143,.026),stem(.15,.032),stem(.178,.031)],brass,'brass');
  join([stem(.179,.021),stem(.204,.023)],edge);
  quad(p(x-.026,Y+.036,z+.05),p(x-.021,Y+.041,z+.05),p(x-.019,Y+.098,z+.05),p(x-.026,Y+.106,z+.051),gleam,'light',.7);
 }
 // Loose tools lie on a diagonal. Their stone handles pick up a little sky.
 for(let i=0;i<3;i++){
  const z=Z+.054+i*.056;
  rod(p(.234,Y+.026,z-.024),p(.434,Y+.026,z),.012,wood);
  rod(p(.204,Y+.023,z-.028),p(.26,Y+.026,z-.022),.016,brass,'brass','frame',.011);
  rod(p(.136,Y+.02,z-.036),p(.211,Y+.022,z-.028),.003,'#a7c7ca','oak','frame',.011);
 }
}

function caravanShard(r,c,palette){
 const {p,join,rod,face,quad,ring,T}=r;
 const [shade,ink,glaze,gleam]=palette;
 const brass='#fff3c8',id='shard';
 // This battered rim fits outside the two level brush strokes.
 const contour=[[-.093,-.106],[.011,-.112],[.097,-.09],[.115,-.039],[.112,.055],[.069,.104],[-.051,.112],[-.107,.092],[-.12,.024],[-.113,-.07]];
 const rim=(z,w)=>contour.map(([u,v])=>p(w*u,w*v,z));
 join([rim(-.044,.92),rim(-.034,1),rim(-.006,1),rim(-.001,.956)],'#807773','slate',id,[.58,.8,1.26]);
 join([rim(-.014,1.01),rim(-.005,1.015),rim(-.0008,.972)],brass,'brass',id,[.74,1.54],false);
 for(let i=0;i<10;i++){
  const a=rim(0,.89)[i],b=rim(0,.89)[(i+1)%10];
  face(a,b,p(),i%2?shade:ink,'oak',1,id);
  rod(a,b,.0026,brass,'brass',id,.0026,5);
 }
 // A winged stone emerges from the dust. All inlays are nearly flush.
 const hub=(z,w,n=8)=>ring(p(0,0,z),w*.86,w,n,p(1),p(0,-1));
 join([hub(.0002,.04),hub(.001,.037)],brass,'brass',id);
 join([hub(.0011,.031),hub(.002,.017)],i=>i%2?glaze:gleam,'light',id,[.76]);
 for(const s of [-1,1]){
  for(let j=0;j<3;j++){
   const x=.073-.014*j,y=.059-.043*j;
   face(p(.026*s,y*.39,.0004),p(x*s,y,.0005),p(.061*s,y-.017,.0004),j%2?brass:glaze,'oak',1,id);
  }
  for(const t of [-1,1])face(p(.035*s,.059*t,.0004),p(.013*s,.043*t,.0004),p(0,.074*t,.0004),brass,'oak',.95,id);
 }
 // The supporting palm clasps the rear bail along its actual grip axis.
 const bar=c.shard,grip=p(...bar.grip),axis=p(...bar.axis),handle=d=>grip.clone().addScaledVector(axis,d);
 rod(handle(-bar.width/2),handle(bar.width/2),bar.radius,shade,'oak',id);
 for(const sign of [-1,1]){
  const end=handle(sign*bar.width*.5);
  rod(handle(sign*.05),end,.017,brass,'brass',id,.02);
  rod(end,p(.102,-sign*.04,-.021),.01,brass,'brass',id,.016);
 }
 // Two independent dust skins disappear down the actual shaft of the
 // fan. Their vertical boundary tracks the bristles, even when scrubbed.
 for(let j=0;j<2;j++){
  const mesh=j?'lower':'upper';
  const h=c.pointsUV[2*j][1];
  const top=j?.0001:.079,bottom=j?-.078:.0001;
  const s=j?-1:1;
  for(let i=0;i<9;i++){
   const x=(i-4.5)*.0195,x1=x+.0195;
   const lower=bottom+(j?.008*Math.sin(i):0),upper=top-(j?0:.006*Math.sin(i));
   quad(p(x,lower,.0024),p(x1,lower,.0024),p(x1,upper,.0024),p(x,upper,.0024),i%3?'#a47e59':'#927157','oak',.88,mesh);
   face(p(x+.002,h,.0026),p(x+.01,h+.012*s,.0026),p(x1,h-.019*s,.0026),'#d3a576','oak',.89,mesh);
  }
 }
}
function caravanVise(r,c,palette){
 const {p,join,rod,ring,T,face,quad}=r;
 const [shade,ink,glaze,gleam]=palette;
 const v=c.vise,id='vise',brass='#ffe5b7',brim=(y,r,n=12,theta=0)=>ring(p(0,y,0),r,r,n,undefined,undefined,theta);
 // A hand-held pin vise with an indexed collet. Its spring fingers
 // hold the girdle down while the stone turns under the cutting tool.
 join([brim(v.handleEnd,.018),brim(-.214,.022),brim(-.197,v.gripRadius),
       brim(-.1,v.gripRadius),brim(v.handleTop,.024)],shade,'oak',id);
 for(const h of [-.219,-.103,-.087])join([brim(h,.018),brim(h+.008,.022)],brass,'brass',id);
 join([brim(v.handleTop,.028),brim(-.059,.049),brim(-.039,.071),brim(-.029,.075)],brass,'brass',id,[.75,1.04,1.42]);
 join([brim(-.038,.066),brim(-.008,v.radius),brim(.004,v.radius)],i=>i%2?shade:ink,'oak',id,[.96,1.2]);
 const bands=[brim(.004,v.radius),brim(.032,.072,12,T/24),brim(v.tableHeight,v.tableRadius)];
 for(let j=0;j<2;j++)for(let i=0;i<12;i++){
  const next=(i+1)%12,a=bands[j][i],b=bands[j+1][i],d=bands[j][next],e=bands[j+1][next];
  face(a,b,d,(i+j)%3?ink:glaze,'oak',1.13,id);
  face(b,e,d,(i+2*j)%4?glaze:gleam,'light',(i%2?.64:.88),id);
 }
 for(let i=0;i<12;i++){
  face(bands[2][i],bands[2][(i+1)%12],p(0,v.tableHeight,0),i%4?glaze:gleam,'light',.93,id);
  if(i%2)continue;
  const a=T*i/12,x=Math.cos(a),z=Math.sin(a);
  rod(p(x*.059,-.052,z*.059),p(x*.092,.004,z*.092),.008,brass,'brass',id,.006,6);
  rod(p(x*.092,.004,z*.092),p(x*.084,.022,z*.084),.007,brass,'brass',id,.005,6);
 }
}

function laborSalvage(kind,key,yaw){
 const dig=kind==='scavenge',clean=kind==='clean';
 const r=laborArtisan(dig?'The buried wayfinder':clean?'The traveller’s seal':'The lapidary',yaw,campArt[7]);
 const c=D3_SALVAGE_CATALOG[kind].contact,palette=caravanStone(key);
 if(dig)caravanDig(r,c,palette);
 else{
  caravanBench(r,clean,palette);
  if(clean)caravanShard(r,c,palette);else caravanVise(r,c,palette);
 }
 const group=r.finish(),pivot=group.children.filter(m=>m.userData.pivot!=='frame');
 const guide=dig?c.relic:clean?c.shard:c.vise;
 const {p}=r,a=p(...(guide.origin||guide.fromPoint)),b=p(...(guide.toPoint||guide.origin));
 const origin=p(),q=new THREE.Quaternion(),turn=new THREE.Quaternion();
 const angles=new THREE.Euler(),scratch=p(),up=p(0,1);
 group.userData.animate=t=>{
  // Raise and rotate the suspended work around the same frame used to
  // author the left palm. Restoration is continuous over the loop seam.
  if(dig||clean){
   const f=laborReturn(clean&&t<c.referencePhase?t+1:t,guide.phases);
   origin.copy(a).lerp(b,f);
   q.setFromEuler(angles.set((guide.pitch||0)+guide.tilt*f,guide.yaw,0,'YXZ'));
  }else{
   const [s,e,u,v]=guide.phases;
   const twist=(1-laborCurve(t,s,e)+laborCurve(t,u,v))*guide.twist;
   origin.copy(a);
   q.setFromEuler(angles.set(guide.pitch,guide.yaw,0,'YXZ')).multiply(turn.setFromAxisAngle(up,twist));
  }
  for(const m of pivot){
   m.position.copy(origin);m.quaternion.copy(q);
   const part=m.userData.pivot;
   if(part==='upper'||part==='lower'){
    const i=part==='upper'?0:2;
    const pass=laborCurve(t,c.phases[i],c.phases[i+1]);
    const reset=laborCurve(t,.97,1);
    const left=1-pass*(1-reset);
    m.visible=left>.003;m.scale.x=Math.max(.003,left);
    const edge=(i?-.08775:.08775)*(1-left);
    m.position.add(scratch.set(edge,0,0).applyQuaternion(q));
   }
  }
 };
 group.userData.guide=pivot.find(mesh=>mesh.userData.pivot===(dig?'relic':clean?'shard':'vise'));
 group.userData.palette=palette;
 group.userData.animate(c.referencePhase);
 return group;
}
function caravanAir(kind,x,y,w,h,time){
 if(reducedMotion())return;
 const ruin=kind==='scavenge';
 ctx.save();ctx.translate(x,y);ctx.scale(w/1000,h/500);
 for(let i=0;i<24;i++){
  const age=(time*(ruin?.16:.09)+i*.619)%1;
  const u=70+rng(i,78,3)*860+18*Math.sin(i+age*2),v=365-246*age-48*rng(i,17,1);
  const width=.5+.65*rng(i,1,2);
  ctx.globalAlpha=Math.sin(age*Math.PI)*(ruin?.54:.41);ctx.fillStyle=i%3?'#ffe2a0':'#b6f5ff';
  ctx.beginPath();ctx.ellipse(u,v,width,width*.61,age*2.7,0,Math.PI*2);ctx.fill();
 }
 ctx.restore();
}
function caravanImpact(q,frame,scale){
 if(!frame.working||reducedMotion())return;
 const c=D3_SALVAGE_CATALOG[q.kind].contact,phase=frame.phase;
 const dig=q.kind==='scavenge',clean=q.kind==='clean';
 const start=clean&&phase>=c.phases[2]?c.phases[2]:c.phases[0];
 const stop=clean&&phase<c.phases[2]?c.phases[1]:c.phases.at(-1);
 if(phase<start||phase>stop)return;
 const v=(phase-start)/(stop-start);
 ctx.save();ctx.translate(q.impact.x,q.impact.y);ctx.scale(scale,scale);
 const palette=q.prop.userData.palette;
 const gain=Math.sin(Math.PI*Math.pow(v,dig?.6:1));
 if(!clean){
  const a=ctx.createRadialGradient(0,0,0,0,0,dig?9:7);
  a.addColorStop(0,'#fff6d2');a.addColorStop(.2,dig?'#ffc274ad':palette[2]+'af');a.addColorStop(1,'#ff922400');
  ctx.fillStyle=a;ctx.globalAlpha=gain*.87;ctx.fillRect(-11,-11,22,22);
 }
 for(let i=0;i<(dig?13:8);i++){
  const age=(v*(clean?1.8:1.07)+.159*i)%1;
  const spread=dig?31:13;
  const x=(rng(i,2,99)-.5)*spread*age-(clean?(start===.5?-1:1)*5*age:0);
  const y=-(rng(i,2,35)+.42)*Math.sin(age*2.7)*spread*.46;
  ctx.globalAlpha=Math.sin(age*Math.PI)*gain;
  if(clean||dig){
   ctx.fillStyle=i%2?'#f1c380':'#bd8051';
   ctx.beginPath();ctx.ellipse(x,y,dig?1.1:.85,dig?.76:.46,i*2+age*4,0,Math.PI*2);ctx.fill();
  }else{
   ctx.strokeStyle=i%2?'#fffbea':palette[2];ctx.lineWidth=.48;
   ctx.beginPath();ctx.moveTo(x-1.1,y);ctx.lineTo(x+1.1,y);ctx.moveTo(x,y-1.6);ctx.lineTo(x,y+1.6);ctx.stroke();
  }
 }
 ctx.restore();
}
