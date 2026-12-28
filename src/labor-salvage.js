// Salvage props are authored on the same Y-up, metre-scale root as the
// workshop skeleton. Only the handful of moving surfaces leave the frame.
function caravanStone(key){
 if(key.startsWith('sapphire'))return ['#192854','#2366c6','#67c4ff','#c5f7ff'];
 if(key.startsWith('garnet'))return ['#521132','#b72342','#ff684b','#ffe0a1'];
 if(key==='restoreEnchanted'||key==='deepScavenge')return ['#31174c','#8654b4','#d6a2ff','#ffecff'];
 if(key==='ancientScavenge'||key==='cleanAncient')return ['#542511','#c47531','#fea64a','#fff5ba'];
 return ['#184559','#298889','#89e3c9','#fff3c9'];
}
// The little dispatch chest has burst open. Its right wall is
// gone, leaving the raised boot and the suspended wayfinder clear to move.
function caravanWreck(r,c,palette){
 const {p,up,out,face,quad,join,ring,rod,plank}=r;
 const [a,b]=c.points.map(point=>p(...point)),z=(a.z+b.z)/2;
 const iron='#697280',gold='#ffdb98',end='#e6aa67',dark='#33232d';
 const left=p(-1);
 // Split a plank along its grain. The two ends of each strip meet the same
 // neighbours, even at the splintered ends. The outer strips catch the key.
 function board(start,tip,N,w,paint,cuts,depth=.033,incised=true){
  const along=tip.clone().sub(start).normalize(),side=N.clone().cross(along).normalize();
  const point=(t,u,h=0)=>start.clone().lerp(tip,t).addScaledVector(side,u*w).addScaledVector(N,h);
  const line=(i,d)=>point(d,2*i/(cuts.length-1)-1).addScaledVector(along,cuts[i]*d);
  const low=v=>v.clone().addScaledVector(N,-depth);
  for(let i=1;i<cuts.length;i++){
   const s=line(i-1,0),t=line(i-1,1),u=line(i,1),v=line(i,0);
   if(i===1){s.addScaledVector(N,-.006);t.addScaledVector(N,-.006);quad(s,t,low(t),low(s),dark);}
   if(i===cuts.length-1){u.addScaledVector(N,-.006);v.addScaledVector(N,-.006);quad(v,u,low(u),low(v),paint,'oak',.6);}
   quad(s,t,u,v,paint,'oak',i===1?.63:i===cuts.length-1?1.32:1+.12*Math.cos(4*i));
   quad(t,low(t),low(u),u,end,'oak',.74+.22*(i%2));
   quad(s,low(s),low(v),v,dark);quad(low(s),low(t),low(u),low(v),dark);
  }
  // Long incised fibres and the warm edge of a lifted flake.
  if(!incised)return;
  for(const [i,u] of [-.41,.19,.38].entries()){
   const x=.06+.18*i;
   face(point(x,u,.001),point(x+.17,u+.093,.001),point(x+.39,u-.065,.001),i===1?end:dark);
  }
 }
 function strap(x,h){
  plank(x,h*.5+.005,.847,.038,h*.5,.009,iron,'slate');
  plank(x-.031,h*.5+.005,.857,.004,h*.47,.002,'#819397');
  for(const y of [.041,h-.024]){
   rod(p(x,y,.855),p(x,y,.872),.019,gold,'brass','frame',.014);
   rod(p(x,y,.872),p(x,y,.874),.011,'#f1ba65','oak','frame',.008,6);
  }
 }
 // Shadow under the lid, two split fascia boards and one surviving side.
 plank(-.169,.075,.644,.209,.068,.169,dark);
 board(p(-.398,.043,.837),p(.236,.043,.837),out,.039,'#8c503e',[.02,-.024,.09,.074,.119,.015,.08,.041]);
 board(p(-.398,.12,.837),p(.181,.12,.837),out,.035,'#477176',[.094,.058,.093,-.009,.045,-.063,-.018,.064]);
 board(p(-.4,.049,.417),p(-.4,.049,.836),left,.044,'#774235',[.002,0,.003,.005,0]);
 board(p(-.4,.138,.417),p(-.4,.138,.836),left,.04,'#6a8681',[-.005,0,.002,-.024,-.012,.001]);
 board(p(-.414,.047,.792),p(-.414,.143,.469),left,.036,'#ba7a45',[0,.019,-.012,.003,.006],.015);
 // The mattock drags over the last unbroken tongue. Keep all relief outside
 // the adze width and keep its full on-surface stroke on the same plane.
 board(p(-.288,.172,.429),p(-.288,.172,.808),up,.146,'#9e5f3d',[.013,-.018,.021,-.062,.009,-.031,.011]);
 board(p(a.x,a.y,z-.211),p(a.x,a.y,z+.142),up,.104,'#c28c5c',[.016,-.011,.028,.02,-.013,.006,.033,.019],.033,false);
 for(const s of [-1,1])face(p(a.x+s*.074,a.y+.001,z-.135),p(a.x+s*.064,a.y+.001,z+.034),p(a.x+s*.072,a.y+.001,z+.122),dark);
 plank(-.355,.183,.626,.038,.012,.22,iron,'slate');
 for(const v of [.445,.62,.81])rod(p(-.355,.194,v),p(-.355,.208,v),.015,gold,'brass','frame',.011);
 for(const x of [-.355,.094])strap(x,.161);
 // Low fragments have landed diagonally across the bridge.
 board(p(-.579,.04,.437),p(-.438,.076,.706),up,.055,'#ac6940',[.014,-.081,.032,-.041,-.104,.01]);
 board(p(-.662,.026,.526),p(-.424,.141,.58),up,.035,'#bb6a39',[.008,-.019,.033,-.04,.01],.016);
 board(p(.027,.046,.704),p(.492,.046,.731),up,.086,'#854635',[.044,.027,-.061,.054,.025,.001,.063]);
 board(p(.362,.034,.894),p(.194,.166,.863),up,.036,'#be7b47',[.015,-.016,.03,-.04,-.018],.025);
 // A sprung splinter with its nail still bent in the end.
 board(p(-.438,.06,.712),p(-.469,.282,.487),left,.047,'#a56737',[.01,-.036,.043,.017,-.07,.006],.023);
 rod(p(-.463,.22,.531),p(-.501,.224,.531),.008,iron,'slate');
 rod(p(-.501,.224,.531),p(-.513,.235,.537),.014,gold,'brass');
 // Peeled paint exposes the grain below the broken rim.
 for(const [x,u,y] of [[-.316,.096,.14],[-.271,.031,.109],[-.088,.12,.101],[.117,.067,.132]]){
  face(p(x,y,.839),p(x+u,y-.008,.839),p(x+u*.42,y-.015,.839),end);
 }
 // A fold in the route map runs from the wayfinder to the broken end.
 const crease=[[.018,.109],[.112,.154],[.17,.135],[.214,.161],[.26,.126],[.284,.056]];
 const map=(i,t)=>p(crease[i][0]+.032*t,crease[i][1]-.011*t,.587+.223*t);
 const edge=(j,v)=>map(j,v).add(p(0,.001));
 for(let i=1;i<crease.length;i++){
  quad(map(i-1,0),map(i,0),map(i,1),map(i-1,1),i%2?'#e3b870':'#c28752');
  for(const t of [.2,.74]){
   quad(edge(i-1,t),edge(i,t),edge(i,t+.05),edge(i-1,t+.05),'#8e4938');
  }
 }
 // A scarlet silk tabard is pinched in the lid and spills over the lock.
 const tab=[[-.265,.002],[-.23,.01],[-.204,.022],[-.164,.009],[-.103,.021],[-.072,.012]];
 const fold=(h,v,i)=>p(tab[i][0]+h*.06,h,v+tab[i][1]);
 for(let i=1;i<tab.length;i++){
  const cloth=(h,v,y,w,dye)=>quad(fold(h,v,i-1),fold(h,v,i),fold(y,w,i),fold(y,w,i-1),dye);
  cloth(.149,.789,.159,.845,'#f08149');
  cloth(.159,.845,.068,.866,i%2?'#982536':'#d34132');
  cloth(.068,.866,.058,.868,'#edac62');
  face(fold(.058,.868,i-1),fold(.058,.868,i),fold(i===3?.013:.032,.89,i),'#ab3134');
 }
 plank(-.164,.126,.884,.046,.045,.008,'#482c30');
 rod(p(-.164,.121,.891),p(-.164,.121,.903),.059,gold,'brass','frame',.049,8);
 rod(p(-.164,.121,.903),p(-.164,.121,.91),.038,palette[0],'oak','frame',.031,8);
 for(const s of [-1,1]){
  face(p(-.182,.121,.912),p(-.146,.121,.912),p(-.164,.121+s*.046,.911),gold);
  face(p(-.164,.109,.913),p(-.164,.133,.913),p(-.164+s*.043,.121,.911),gold);
 }
 // A traveller's medicine flask among the scattered fare.
 const bottle=(d,h)=>ring(p(.426-.13*h,.046+h,.737),d,d,9);
 join([bottle(.048,0),bottle(.071,.02),bottle(.067,.12),bottle(.029,.155),bottle(.025,.183)],
  i=>i===2?'#63bbad':'#266866','oak','frame',[.53,1,1.4,.79]);
 rod(p(.404,.206,.737),p(.402,.23,.737),.04,gold,'brass');
 rod(p(.402,.23,.737),p(.399,.257,.737),.021,end,'oak','frame',.025);
 join([bottle(.071,.051),bottle(.07,.09)],'#cb9763','oak','frame',[1],false);
 rod(p(.377,.117,.793),p(.373,.117,.798),.024,'#ad392b','oak','frame',.019);
 for(const [x,v,n] of [[.448,.874,4],[.205,.944,2],[.129,.96,1],[-.448,.791,1],[-.509,.751,3],[-.591,.669,1]]){
  for(let i=0;i<n;i++){
   const at=p(x+.004*i,.011*i,v-.002*i);
   rod(at,at.clone().add(p(0,.011)),.035,gold,'brass','frame',.034,10);
   if(i===n-1)rod(at.clone().add(p(0,.011)),at.clone().add(p(0,.014)),.021,'#d19842','brass','frame',.018,8);
  }
 }
 // Ferns growing from a seam in the walkway. Leaf pairs fold along the
 // midrib, changing from cool sage in shadow to pale tips in the lantern.
 for(const [x,v,s,k] of [[-.484,.599,-1,1],[-.489,.618,1,.67],[.519,.741,1,.735]]){
  const stem=t=>p(x+s*k*(.226*t*t-.067*t),.012+.315*k*(1.5*t-.68*t*t),v+.146*k*t);
  for(let i=0;i<7;i++){
   const t=i/7,o=stem(t),next=stem(t+1/7);
   rod(o,next,.005,'#788651','oak','frame',.004,5);
   for(const d of [-1,1]){
    const w=k*(1-.72*t),m=o.clone().add(p((.07*d+.08*t*s)*w,.044*w,.016*d*w));
    const tip=m.clone().add(p((.06*d+.068*t*s)*w,(.003-.075*t*d*s)*w,.021*d*w));
    const lobes=[m.clone().add(p(-d*.019*w,.026*w)),m.clone().add(p(d*.018*w,-.017*w,.021*w))];
    face(o,lobes[0],tip,i>4?'#d8bd5d':'#97a85b');
    face(o,tip,lobes[1],i>4?'#82985b':'#396565');
   }
  }
 }
}
function caravanDig(r,c,palette){
 const {p,rod,ring,join,face,T}=r;
 const [shade,ink,glaze,gleam]=palette;
 const bone='#ffe5bc',seal='#f5cc83';
 caravanWreck(r,c,palette);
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
