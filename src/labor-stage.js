// The workbench is built around the native tool edge at its lowest keyframe.
// All coordinates use the same metres as the source skeleton.
function laborWorkpiece(kind,ore,seat){
 const forge=kind==='forge',surfaces=[[],[],[]],colors=[[],[],[]];
 const sheet=campArt[3],ink=sheet?.naturalWidth?new THREE.Texture(sheet):null;
 if(ink){
  ink.colorSpace=THREE.SRGBColorSpace;ink.needsUpdate=true;
  ink.anisotropy=2;ink.name='Iron Vigil • split mineral, heartwood, blue steel';
 }

 const uv=[[],[],[]];
 const v=(x,y,z)=>new THREE.Vector3(x,y,z);
 function patch(a,b,c,tint,mat=0,shade=1){
  const plated=forge&&mat===1,wood=forge&&!mat;
  const color=new THREE.Color(tint);
  if(ink&&mat!==2){
   // The body of the material comes from its painted face. Keep the rivets
   // and the hot facets independent so light picks up the cut edges.
   const neutral=plated?1.36:wood?.90:ore==='coal'?.34:1.14;
   if(plated&&color.r>color.b)color.multiplyScalar(3.65);
   else color.lerp(new THREE.Color(neutral,neutral,neutral),plated?.73:wood?.82:.84);
  }
  color.multiplyScalar(shade);
  for(const p of [a,b,c]){
   surfaces[mat].push(p.x,p.y,p.z);
   colors[mat].push(color.r,color.g,color.b);
   if(ink&&mat!==2){
    // Front-biased oblique projection is continuous across the chipped seams.
    // Inset each swatch to keep the small-screen mip chain off adjacent ink.
    const right=forge?plated:ore!=='iron';
    const u=forge?(.5+(p.x-.10*p.z)/(plated?1.11:.66)):(p.x+.33+.06*p.z)/.86;
    const t=forge?(plated?(p.y-.04)/.84:(p.y-.09*p.z)/.47):(p.y-.22*p.z+.1)/.68;
    uv[mat].push((right?.5:0)+.026+.448*clamp(u,0,1),(forge?0:.5)+.026+.448*clamp(t,0,1));
   }
  }
 }
 function strip(a,b,c,d,tint,m,shade){
  patch(a,b,c,tint,m,shade);patch(c,d,a,tint,m,shade);
 }
 function sweep(rows,indices,tint,m=0){
  const n=rows[0].length;
  for(let j=1;j<rows.length;j++)for(let i=0;i<n;i++){
   const u=rows[j-1],w=rows[j],k=(i+1)%n;
   const pigment=typeof tint==='function'?tint(i,j):tint;
   strip(u[i],w[i],w[k],u[k],pigment,m,indices?.[j-1]??1);
  }
  for(let i=1;i<n-1;i++){
   const first=rows[0],last=rows.at(-1),color=typeof tint==='function'?tint(i,rows.length-1):tint;
   patch(first[0],first[i],first[i+1],color,m,.55);
   patch(last[0],last[i+1],last[i],color,m);
  }
 }
 const group=new THREE.Group(),hot=ore==='mithril'?'#6cf0ec':ore==='silver'?'#bfe5fc':ore==='coal'?'#52667d':'#ffbb6b';
 const ring=(x,y,z,w,d,n=12)=>Array.from({length:n},(_,i)=>v(x+Math.cos(i*Math.PI*2/n)*w,y,z+Math.sin(i*Math.PI*2/n)*d));
 const square=(x,y,z,w,d,b)=>[[w-b,d],[-w+b,d],[-w,d-b],[-w,-d+b],[-w+b,-d],[w-b,-d],[w,-d+b],[w,d-b]].map(([a,c])=>v(x+a,y,z+c));
 const block=(rows,c,m=0,shade)=>sweep(rows.map(([y,w,d,b=.02,x=0,z=0])=>square(x,y,z,w,d,b)),shade,c,m);
 group.userData.ink=ink;
 const H=seat.y;
 if(forge){
  // Split end-grain log and hammered iron hoops under the swage block.
  const top=H-.334;
  const stump=(y,r)=>ring(0,y,0,r,r*.89,18).map((p,i)=>p.multiplyScalar(1+.028*Math.sin(41*i)).setY(y));
  sweep([stump(.0,.296),stump(.022,.31),stump(.10,.281),stump(top-.02,.246),stump(top,.234)],
   [.67,.95,1,1.25],i=>['#673e2d','#563229','#78503a','#62392d','#482c2a','#583528','#986042'][i%7]);
  for(const [y,r] of [[.085,.285],[top-.075,.254]]){
   sweep([stump(y,r),stump(y+.009,r+.008),stump(y+.042,r+.004),stump(y+.048,r-.003)],[.62,1,1.64],'#485365',1);
   for(let i=0;i<7;i++){
    const a=(i+.2)*Math.PI/7,x=Math.cos(a)*r,z=Math.sin(a)*r*.89;
    sweep([ring(x,y+.012,z,.012,.012,6),ring(x,y+.023,z,.022,.022,6),ring(x,y+.035,z,.012,.012,6)],null,'#df9954',1);
   }
  }
  const shoe=[[-.334,.242,.161],[-.317,.261,.183],[-.29,.261,.183],[-.277,.235,.163],[-.26,.196,.128],[-.214,.135,.087],[-.177,.128,.079],[-.146,.18,.10],[-.12,.265,.131]];
  block(shoe.map(([y,w,d])=>[H+y,w,d,.032]),'#43546a',1,[1.03,.83,1.5,.94,.62,.58,.87,1.22]);
  block([[H-.131,.29,.13],[H-.105,.338,.138],[H-.068,.34,.145],[H-.06,.327,.136]],'#4c5874',1,[.74,.96,1.78]);
  block([[H-.065,.341,.14],[H-.048,.342,.14],[H-.043,.335,.134]],'#909dae',1,[.88,1.35]);
  const horn=[[-.55,.004,.005,-.067],[-.519,.029,.022,-.075],[-.45,.064,.038,-.085],[-.38,.087,.05,-.091],[-.30,.10,.05,-.095]];
  sweep(horn.map(([x,r,d,h])=>ring(0,0,0,r,d).map(p=>v(x,H+h-p.z,p.x))),[1,.97,.88,.84],'#848997',1);
  // The hot billet's upper face is the exact point of contact.
  block([[H-.043,.235,.055,.009],[H-.031,.243,.059,.009],[H-.006,.237,.056,.009],[H,.221,.046,.009]],'#ff7032',2,[.65,.86,1.5]);
  block([[H-.044,.088,.056,.009,.173],[H-.009,.088,.055,.009,.173]],'#9b472f',1);
  // A stamped acorn on the face of the swage, with chased oak sprigs.
  function brass(x,y,z){return v(x,H+y,z);}
  function leaf(x,y,x1,y1,width,z){
   const length=Math.hypot(x1-x,y1-y),dx=width*(y1-y)/length,dy=-width*(x1-x)/length;
   const a=brass(x,y,z),b=brass(x1,y1,z),m=brass((x+x1)*.5,(y+y1)*.5,z+.008);
   for(const s of [-1,1]){
    const f=brass(m.x+s*dx,m.y-H+s*dy,z+.003);
    patch(a,f,m,s<0?'#ffdb82':'#ad5c26',1);patch(m,f,b,s<0?'#eab567':'#c87d3f',1);
   }
  }
  for(const sign of [-1,1]){
   leaf(.054*sign,-.19,.131*sign,-.129,.011,.142);
   leaf(.073*sign,-.174,.069*sign,-.131,.009,.144);
   leaf(.085*sign,-.166,.145*sign,-.157,.009,.144);
  }
  leaf(0,-.129,0,-.244,.048,.148);leaf(-.055,-.161,.055,-.161,.018,.155);
  for(const i of [-1,0,1])leaf(.019*i,-.145,.019*i,-.166,.006,.161);
  patch(brass(-.018,-.178,.164),brass(0,-.211,.164),brass(.018,-.178,.164),'#ffd36d',2);
 }else{
  // Split basalt and ore veins. Each ledge follows its own hand-authored profile.
  const palettes=[['#31374d','#475065','#38445c','#565267','#45495d','#464255','#465165'],['#596170','#6c6c78','#8b8190','#5c6679','#57566a']];
  function ledge(cx,cz,h,r,d,phase=0){
   const n=11;
   const tier=(u,a,drift)=>ring(cx+drift,h*u,cz,r*a,d*a,n).map((p,i)=>{
    const k=1+.132*Math.sin(i*5.4+phase);
    return v(cx+(p.x-cx)*k,p.y+(u===0?0:.056*h*Math.sin(i*4.4+phase)),cz+(p.z-cz)*k);
   });
   const rows=[tier(0,1.13,0),tier(.19,1.02,-.02),tier(.24,1,.011),tier(.56,.95,.009),tier(.69,.85,-.019),tier(.81,.8,-.03),tier(.95,.58,.021),tier(1,.30,.032)];
   for(let i=0;i<n;i++){
    const k=(i+1)%n;
    for(let j=1;j<rows.length;j++){
     const p=rows[j-1],q=rows[j],inks=palettes[j>=6?1:0],c=inks[(i*3+j+phase)%inks.length];
     const a=p[i],b=q[i],e=q[k],f=p[k];
     patch(a,b,e,c,0,.47+j*.088);patch(a,e,f,c,0,.54+j*.092);
     if((i+j+phase)%5===0&&j>2&&a.z>cz){
      const out=v(0,0,.003);
      const ur=(t,u)=>a.clone().lerp(b,t).lerp(e,u).add(out);
      patch(ur(.19,.13),ur(.86,.38),ur(.50,.34),hot,2);
      patch(ur(.41,.37),ur(.85,.35),ur(.94,.60),hot,2,.83);
     }
    }
    patch(rows.at(-1)[i],v(cx,h,cz),rows.at(-1)[k],i%2?hot:'#8b7770',i%2?2:0);
   }
  }
  ledge(.17,-.04,H+.026,.27,.27,0);ledge(-.037,.079,H,.178,.151,2);
  ledge(.187,.196,H*.51,.15,.16,5);ledge(-.184,.025,H*.38,.12,.157,7);
  ledge(-.13,.287,H*.18,.09,.084,3);ledge(.355,.21,H*.15,.075,.079,6);
  patch(v(-.105,H-.04,.097),v(0,H,0),v(.062,H-.026,.05),hot,2);
  // Broken outcrops grow in different planes along the painted seam.
  function crystal(x,y,z,a,h,r){
   const row=(f,w)=>ring(x+Math.sin(a)*f*h,y+Math.cos(a)*f*h,z+.015*f,w*r,w*r*.76,5);
   const base=row(0,.79),cut=row(.56,1),tip=row(.9,.60),cap=row(1,.04);
   for(let i=0;i<5;i++)tip[i].y+=Math.sin(i*2.4)*.021;
   const gem=ore==='mithril'?['#268097','#43cada','#8cf6fc','#d7fff9','#389ab8']:ore==='iron'?['#995a44','#ffd19a','#9f674f','#ffc974','#ae6441']:ore==='silver'?['#507cab','#b7d5f0','#8e97cd','#e8ffff','#8ea8d6']:['#333955','#4b5265','#293346','#758596','#394360'];
   sweep([base,cut,tip,cap],[.43,.87,1.65],i=>gem[i],2);
  }
  for(const p of [[.24,.31,.173,.46,.263,.039],[.27,.32,.156,.93,.211,.046],[.22,.32,.19,.11,.17,.030],
    [.098,.15,.297,.01,.178,.025],[.13,.125,.297,.38,.14,.033],[-.142,.06,.14,-.63,.121,.032],[.28,.035,.28,.7,.14,.028]])crystal(...p);
 }
 for(let i=0;i<surfaces.length;i++)if(surfaces[i].length){
  const geo=new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.Float32BufferAttribute(surfaces[i],3));geo.setAttribute('color',new THREE.Float32BufferAttribute(colors[i],3));
  geo.computeVertexNormals();
  if(uv[i].length)geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv[i],2));
  const mat=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:[.87,.49,.57][i],metalness:[.04,.59,.2][i]});
  if(uv[i].length){
   mat.map=ink;
   if(!forge&&ore==='mithril')mat.color.set(0x89ffe3);
   if(!forge&&ore==='coal')mat.color.set(0x999297);
  }
  if(i===2){
   const molten={iron:0xff4b15,silver:0xffb781,steel:0xff7528,mithril:0x83f9f4};
   mat.emissive.set(forge?molten[ore]:hot).multiplyScalar(forge?.91:ore==='coal'?.03:.17);
  }
  const mesh=new THREE.Mesh(geo,mat);mesh.castShadow=mesh.receiveShadow=true;group.add(mesh);
 }
 group.position.set(seat.x,0,seat.z);group.name=forge?'Swage block':'Split vein';return group;
}

// A small transparent stage shares the combat context. The dedicated clone
// never changes the equipped weapon or advances a simulation timer.
function laborActorStage(d,key,kind){
 const warding=kind==='ward'||kind==='rune',salvage=D3_SALVAGE_CATALOG[kind]?.contact;
 const spec=d3HeroSpec(data),tag=spec.key+'|'+key+'|'+!!campArt[warding||salvage?7:kind==='wood'||kind==='fletch'?5:3]?.naturalWidth;
 if(d.labor?.tag===tag)return d.labor;
 if(d.labor)disposeLaborStage(d);
 const forge=kind==='forge',timber=kind==='wood'||kind==='fletch',scene=new THREE.Scene();
 const camera=new THREE.OrthographicCamera(-1.13,1.47,2.54,-.33,.01,25);
 camera.position.set(0,salvage?(kind==='scavenge'?2.85:2.45):kind==='ward'?2.2:kind==='rune'?2.75:1.45,10);camera.lookAt(0,0,0);
 d3SculptureLighting(d);scene.environment=d.sculptureLighting.texture;
 const hero=d3SculptureHero(spec,true);
 {
  // Give the close-up its own studio response on the cloned surfaces.
  // Pose sampling still runs on the compact combat armature.
  for(const material of hero.userData.ownedMaterials){
   const hair=/hair|fibre|fringe/i.test(material.name);
   if(hair){
    material.roughness=Math.max(.76,material.roughness);
    material.metalness=0;
   }
   delete material.userData.actorLighting;
   d3SculptureActorLight(material,false);
   material.envMapIntensity=hair?.52:1.26;
  }
 }
 hero.scale.setScalar(1/42);hero.rotation.y=kind==='scavenge'?.58:kind==='clean'?.61:kind==='polish'?.83:kind==='ward'?.695:kind==='rune'?.908:kind==='fletch'?1.13:kind==='wood'?.98:1.08;scene.add(hero);
 const keyLight=new THREE.DirectionalLight(forge?0xffbd74:timber?0xffdda4:0xffdf9c,forge?2.23:timber?2.82:2.01);
 keyLight.position.set(-3.4,4.1,1.2);
 const sky=new THREE.HemisphereLight(timber?0xc9ebff:0xdae3ff,forge?0xa67455:timber?0x6c5b57:0x634959,timber?1.43:1.38);
 const rim=new THREE.DirectionalLight(0x8ac7fc,timber?2.58:2.45);rim.position.set(1,1.8,-2.3);
 const ember=new THREE.PointLight(forge?0xff9d59:0xffbf7a,forge?.5:.29,2.3,2);
 scene.add(keyLight,sky,rim,ember);
 // Using the actual sampled attachment also accommodates revised tools.
 const item=d3LaborPose(hero,kind,salvage?salvage.referencePhase:warding?D3_WARDING_CATALOG[kind].contact.referencePhase:.625);
 const seat=item.tip.getWorldPosition(new THREE.Vector3());
 const ore=key.startsWith('mithril')?'mithril':key.startsWith('steel')?'steel':key==='coal'?'coal':key.startsWith('silver')?'silver':'iron';
 const prop=salvage?laborSalvage(kind,key,hero.rotation.y):warding?laborWarding(kind,hero.rotation.y):timber?laborTimber(kind,key,seat,hero.rotation.y):laborWorkpiece(kind,ore,seat);scene.add(prop);
 const halo=new THREE.Mesh(d.geo.plane,d.shadowMat);
 halo.rotation.x=-Math.PI/2;halo.position.set(seat.x,.001,seat.z);halo.scale.set(1.27,1.11,1);scene.add(halo);
 ember.position.copy(seat).add(new THREE.Vector3(-.21,.29,.23));
 // The broad cast and the contact darkening under the soles serve different
 // distances. A transparent receiver lets the actual shadow fall on the art.
 let receiver=null;
 {
  if(timber)keyLight.position.set(2.1,4.9,3.6);
  else {
   keyLight.position.set(-2.4,4.8,3.2);
   keyLight.intensity=forge?3.3:2.68;
   sky.intensity=forge?1.54:1.69;
   if(salvage){
    keyLight.position.set(-1.7,4.8,3.7);keyLight.color.set(0xffdda8);
    keyLight.intensity=kind==='scavenge'?3.04:2.72;
    rim.position.set(2.3,2.2,-3.1);rim.color.set(0x9dceff);
    ember.color.set(kind==='scavenge'?0xffb95d:prop.userData.palette[2]);
   }else if(warding){
    keyLight.position.set(1.8,4.6,3.1);keyLight.color.set(0xffd7a0);
    rim.position.set(-2.4,2.7,-2.3);rim.color.set(0x81abff);
    ember.color.set(kind==='rune'?0x5bbdf4:0xffb15b);
   }
  }
  keyLight.target.position.set(.32,.86,0);scene.add(keyLight.target);
  if(timber){rim.position.set(-3.2,1.7,-1.7);rim.color.set(0xffce85);}
  keyLight.castShadow=true;
  const map=keyLight.shadow;
  map.mapSize.set(512,512);map.normalBias=.004;map.bias=-.00022;
  Object.assign(map.camera,{left:-1.55,right:1.55,top:1.55,bottom:-1.55,near:1,far:11});map.camera.updateProjectionMatrix();
  receiver=new THREE.Mesh(d.geo.plane,new THREE.ShadowMaterial({color:0x05071a,opacity:.54,depthWrite:false}));
  receiver.rotation.x=-Math.PI/2;receiver.scale.set(4,4,1);
  receiver.position.y=-.005;receiver.receiveShadow=true;scene.add(receiver);
  hero.traverse(o=>{if(o.isSkinnedMesh)o.castShadow=true;});
 }
 const surface=document.createElement('canvas');
 return d.labor={tag,key,kind,timber,warding,salvage,receiver,keyLight,scene,camera,hero,ember,prop,seat,item,surface,last:null,lastFrame:null,serial:0};
}
function disposeLaborStage(d){
 const q=d?.labor;if(!q)return;
 d3LaborDispose(q.hero);d3SculptureDispose(q.hero);
 q.prop.userData.ink?.dispose();
 q.receiver?.material.dispose();q.keyLight?.shadow.map?.dispose();
 for(const m of q.prop.children){m.geometry.dispose();m.material.dispose();}
 q.surface.width=q.surface.height=1;d.labor=null;
}
function paintLaborActor(d,q,unit,phase,working){
 const scale=Math.min(360,Math.max(92,unit*canvas.width/Math.max(1,game.viewWidth)));
 const sw=Math.ceil(scale*2.6),sh=Math.ceil(scale*2.87);
 const cue=d3LaborExpressionCue(q,phase,working,reducedMotion(),game.workBonusReaction);
 const stamp=[sw,sh,phase,working,cue?.stamp].join(':');
 if(q.last===stamp)return;
 const r=d.renderer,clear=r.getClearColor(new THREE.Color()),alpha=r.getClearAlpha(),target=r.getRenderTarget();
 const shadow=r.shadowMap,restore={enabled:shadow.enabled,type:shadow.type,autoUpdate:shadow.autoUpdate,needsUpdate:shadow.needsUpdate};
 const previousFog=d.groundUniforms,uniforms=['groveStage','cryptStage','foundryStage','riftStage','fixtureCount'],values=uniforms.map(k=>previousFog[k].value);
 try{
  for(const k of uniforms)previousFog[k].value=0;
  if(q.kind==='forge')previousFog.foundryStage.value=1;else previousFog.groveStage.value=1;
  d3LaborPose(q.hero,q.kind,phase);
  d3LaborExpression(q,cue);
  if(q.timber)timberSettle(q,phase);
  else if(q.warding||q.salvage)q.prop.userData.animate(phase);
  const spark=working&&!reducedMotion()?Math.max(0,1-Math.abs(.625-phase)*12):0;
  q.ember.intensity=q.salvage?.17:q.warding?.24:q.timber?.25:(q.kind==='forge'?1.25:.57)+.38*spark;
  r.setRenderTarget(null);r.setClearColor(0,0);
  if(sw!==r.domElement.width||sh!==r.domElement.height){r.setSize(sw,sh,false);d.size='';}
  if(q.receiver){
   shadow.enabled=d.gpuQuality!==0;shadow.type=THREE.PCFSoftShadowMap;shadow.autoUpdate=false;shadow.needsUpdate=shadow.enabled;
   q.receiver.visible=shadow.enabled;
  }
  r.render(q.scene,q.camera);
  if(q.surface.width!==sw||q.surface.height!==sh){q.surface.width=sw;q.surface.height=sh;}
  const image=q.surface.getContext('2d');image.globalCompositeOperation='copy';image.drawImage(r.domElement,0,0);
  q.last=stamp;q.serial++;
 }finally{
  d3LaborExpressionRestore(q);
  Object.assign(shadow,restore);
  uniforms.forEach((k,i)=>previousFog[k].value=values[i]);
  r.setRenderTarget(target);r.setClearColor(clear,alpha);d.staticTag='';
 }
}
function laborImpact(frame,q,anchor){
 const modelPoint=(q.kind==='fletch'||q.warding||q.salvage?q.item.tip.getWorldPosition(new THREE.Vector3()):q.seat.clone()).project(q.camera);
 const point={x:(modelPoint.x*1.3+.17)*100/1.78,y:(-1.105-modelPoint.y*1.435)*100/1.78};
 q.impact={x:anchor.x+point.x*anchor.scale,y:anchor.y+point.y*anchor.scale};
 const rig={workPiece:point,toolTip:point};
 paintWorkshopBonusCapture(frame,anchor,rig);paintWorkshopSpeedEffects(frame,anchor,rig);
 if(q.salvage){caravanImpact(q,frame,anchor.scale);return;}
 if(q.warding){wardImpact(q,frame,anchor.scale);return;}
 if(q.timber){
  ctx.save();ctx.translate(q.impact.x,q.impact.y);timberChips(frame,anchor.scale);ctx.restore();
  return;
 }
 const t=(frame.phase-.625+1)%1;
 if(!frame.working||reducedMotion()||t>.31)return;
 ctx.save();ctx.translate(anchor.x+point.x*anchor.scale,anchor.y+point.y*anchor.scale);ctx.scale(anchor.scale,anchor.scale);
 const forge=frame.pose==='smith',fraction=t/.31;
 if(fraction<.49){
  const flash=ctx.createRadialGradient(0,0,.24,0,0,forge?19:13);
  flash.addColorStop(0,'#fffee1');flash.addColorStop(.22,forge?'#ffdb79ad':'#fff1cc76');
  flash.addColorStop(1,forge?'#ff822100':'#8fcee400');
  ctx.fillStyle=flash;ctx.globalAlpha=.86*(1-fraction/.49);ctx.fillRect(-20,-20,40,40);
 }
 for(let i=0;i<(forge?13:8);i++){
  const theta=2.1*i+.35*frame.workCycle;
  const dx=Math.cos(theta)*(9+17*rng(i,6,3)),rise=12+22*rng(i,4,5),x=dx*fraction,y=-rise*fraction+19*fraction*fraction;
  ctx.globalAlpha=(1-fraction)**.72;
  ctx.strokeStyle=forge?i%3?'#ffc353':'#fff5cd':i%2?'#efbc83':'#96d6e1';
  ctx.lineWidth=.42+.46*rng(i,1,6);ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+dx*.11,y+(-rise+38*fraction)*.10);ctx.stroke();
 }
 ctx.restore();
}
// Light and particles are anchored in the original panoramic paintings.
// Camera crops shift the hanging lamps and furnace together on wide screens.
function laborHearth(kind,x,y,dw,dh,time){
 if(reducedMotion())return;
 const forge=kind==='forge',t=time*1.45;
 ctx.save();ctx.translate(x,y);ctx.scale(dw/1000,dh/500);
 function pool(x,y,r,h,color,opacity){
  ctx.save();ctx.translate(x,y);ctx.scale(1,h/r);
  const g=ctx.createRadialGradient(0,0,0,0,0,r);
  g.addColorStop(0,color);g.addColorStop(1,'rgba(255,122,30,0)');
  ctx.globalAlpha=opacity;ctx.fillStyle=g;ctx.fillRect(-r,-r,2*r,2*r);ctx.restore();
 }
 const lx=forge?478:362,ly=forge?111:147;
 pool(lx,ly,53,52,'#ffcf65',.12+.042*Math.sin(t*2.1)+.026*Math.sin(t*3.7));
 if(forge){
  const fire=.76+.14*Math.sin(t*5.3)+.06*Math.sin(t*11.8)+.04*Math.sin(t*18);
  ctx.globalCompositeOperation='screen';
  pool(294,247,95,50,'#ff9523',fire*.53);
  pool(260,335,173,26,'#ffa745',.13*fire);
  // Irregular tongues begin on the painted coals under the hearth arch.
  for(let i=0;i<12;i++){
   const phase=(t*(.65+.4*rng(i,2,17))+i*.383)%1;
   const f=Math.sin(phase*Math.PI),ax=244+104*rng(i,0,3),ay=247+8*rng(i,1,7);
   const bend=Math.sin(t*3+i*1.4)*5,r=3+5*rng(i,12,8),h=(9+25*rng(i,4,3))*(.34+.8*f);
   ctx.fillStyle=i%3?'#ffb12a':'#ffe39d';ctx.globalAlpha=f*.53;
   ctx.beginPath();ctx.moveTo(ax-r,ay);ctx.bezierCurveTo(ax-r,ay-h*.49,ax+bend+3,ay-h*.5,ax+bend,ay-h);
   ctx.quadraticCurveTo(ax+r,ay-h*.62,ax+r,ay);ctx.closePath();ctx.fill();
  }
  ctx.globalCompositeOperation='source-over';
 }else{
  pool(409,342,135,30,'#ffd690',.09+.022*Math.sin(t*2.1));
  pool(551,194,92,118,'#8fd8eb',.043+.017*Math.sin(t*1.43));
 }
 for(let i=0;i<(forge?21:16);i++){
  const age=(i*.618+t*(forge?.42:.135)*(1+.35*rng(i,8,5)))%1;
  const px=(forge?200:275)+(forge?177:350)*rng(i,26,1)+Math.sin(5*age+i*.9)*6;
  const py=(forge?246:307)-age*(forge?93:178)-13*rng(i,7,3);
  const r=.28+.6*rng(i,2,6);
  ctx.globalAlpha=Math.sin(Math.PI*age)*(forge?.88:.54);
  ctx.fillStyle=forge?(i%3?'#ffb849':'#fff298'):(i%3?'#ffe8b8':'#94d7ec');
  ctx.beginPath();ctx.ellipse(px,py,r,r*(forge?2.2:1.12),Math.sin(age*3+i)*.6,0,Math.PI*2);ctx.fill();
 }
 ctx.restore();
}
function drawLaborStage(w,h,key){
 const base=SKILLS[key].scene||key;
 const kind=base==='mine'||base==='silverMine'?'mine':base==='forge'||base==='silverSmelt'?'forge':
  base==='polish'&&SKILLS[key].workPose==='clean'?'clean':
  ['wood','fletch','ward','rune','scavenge','polish'].includes(base)?base:null;
 const salvage=D3_SALVAGE_CATALOG[kind]?.contact,ruin=kind==='scavenge';
 const quarter=salvage&&!campArt[8]?.naturalWidth;
 const art=campArt[salvage?quarter?(ruin?0:1):8:kind==='ward'||kind==='rune'?6:kind==='wood'||kind==='fletch'?4:2];
 if(!kind||!art?.complete||!art.naturalWidth||data.combatView3D===false||!d3SculptureEnabled())return false;
 const d=initDelve3D();if(!d||d.laborFailed)return false;
 d3SculptureRequest('heroCombat');if(!d3SculptureReady('heroCombat'))return false;
 try{
  const q=laborActorStage(d,key,kind),active=game.holdSkill===key&&!$('skillHold').disabled;
  const working=active||(idleRoster().includes(key)&&hasIngredients(skillCost(key))),frame=workshopAnimation(key,active,working);
  const ratio=w/Math.max(1,canvas.clientWidth),right=(data.hudLayout.side==='right'?62:8)*ratio;
  let left=(data.hudLayout.side==='left'?62:8)*ratio;
  const stop=clamp(game.workAreaBottom??h*.72,h*.4,h*.88),sw=art.naturalWidth/(quarter?2:1),sh=art.naturalHeight/2;
  // The idle lesson and tracked goal can take two extra rows on a phone.
  // Use the open strip alongside them in landscape, and work beneath them
  // in portrait. Toasts come and go without shifting the camera.
  let top=90*ratio;
  const rail=game.workRail;
  if(rail&&rail.bottom>top){
   const lateral=Math.max(left,rail.right+8*ratio);
   if(w-lateral-right>=(stop-top)*.79)left=lateral;
   else top=Math.min(stop-96*ratio,rail.bottom+5*ratio);
  }
  const free=Math.max(96*ratio,stop-top);
  const unit=Math.max(22,Math.min((w-left-right)/(q.warding?1.76:1.97),free/(ruin?1.94:q.warding?2.30:2.46),247*ratio));
  const mid=(w+left-right)*.5,feet=stop-.21*unit-Math.min(.36*unit,Math.max(0,free-unit*2.85)*.31),heroX=mid-(ruin?.18:kind==='clean'?.13:kind==='polish'?.17:kind==='wood'?.305:kind==='fletch'?.215:kind==='ward'?.243:kind==='rune'?.196:.265)*unit;
  const dw=Math.max(w,feet*sw/(sh*.758)),dh=dw*sh/sw;
  const x=clamp(mid-dw*(salvage?(ruin?.43:.54):kind==='mine'?.416:kind==='wood'?.463:kind==='fletch'?.31:kind==='ward'?.397:kind==='rune'?.575:.39),w-dw,0),y=feet-.758*dh;
  const anchor={x:heroX,y:feet,scale:unit*1.78/100,height:1.78*unit};
  // Start at the resting key when a hold starts. Finish the current sweep
  // after release, without awarding another batch or advancing the job.
  const motionClock=frame.time*DeepwellAvatar.workRate(frame.pose);
  if(reducedMotion()||motionClock<q.motionStart)q.motionStart=null;
  if(working&&q.motionStart==null&&!reducedMotion())q.motionStart=motionClock;
  const elapsed=q.motionStart==null?0:motionClock-q.motionStart;
  if(!working&&Math.floor(elapsed)>(q.lastFrame?.cycle??0))q.motionStart=null;
  const current=q.motionStart==null?0:elapsed%1;
  q.lastFrame={phase:current,working,cycle:Math.floor(elapsed)};
  frame.phase=current;frame.workCycle=q.lastFrame.cycle;
  paintLaborActor(d,q,unit,current,working);
  ctx.fillStyle='#091320';ctx.fillRect(0,0,w,h);
  const lower=quarter||salvage&&!ruin||kind==='forge'||kind==='fletch'||kind==='rune';
  ctx.drawImage(art,quarter?sw:0,(lower?sh:0)+1,sw,sh-2,x,y,dw,dh);
  if(q.salvage)caravanAir(kind,x,y,dw,dh,frame.time);
  else if(q.warding)wardAmbient(kind,x,y,dw,dh,frame.time);
  else if(q.timber)timberAmbient(kind,x,y,dw,dh,frame.time);
  else laborHearth(kind,x,y,dw,dh,frame.time);
  const edge=ctx.createLinearGradient(0,feet+.04*unit,0,y+dh);
  edge.addColorStop(0,'#09132000');edge.addColorStop(1,'#091320');
  ctx.fillStyle=edge;ctx.fillRect(0,feet+.04*unit,w,h);
  // A single pool at the boots unites the stump and the skinned cast.
  const area=ctx.createRadialGradient(mid,feet,0,mid,feet,unit*1.23);
  area.addColorStop(0,kind==='forge'?'#ff7f321c':'#ffb74d12');area.addColorStop(1,'#ff932000');
  ctx.fillStyle=area;ctx.fillRect(0,Math.max(0,feet-unit*1.23),w,h);
  ctx.save();ctx.translate(mid,feet+.035*unit);ctx.scale(1,.19);
  const occlusion=ctx.createRadialGradient(0,0,0,0,0,unit*1.20);
  occlusion.addColorStop(0,'#0b0e20ae');occlusion.addColorStop(.62,'#0a0d174e');occlusion.addColorStop(1,'#07081200');
  ctx.fillStyle=occlusion;ctx.fillRect(-1.20*unit,-1.20*unit,2.4*unit,2.4*unit);ctx.restore();
  ctx.drawImage(q.surface,heroX-1.13*unit,feet-2.54*unit,2.60*unit,2.87*unit);
  q.layout={w,h,unit,heroX,feet,stop,top,left,art:[x,y,dw,dh]};
  laborImpact(frame,q,anchor);
  // Receipts rise above the workpiece, clear of both the face and the rail.
  const receipt=clamp(heroX+.77*unit,left+42,w-right-42);
  paintWorkshopReward({x:receipt,y:feet,height:unit*2.55});
  return true;
 }catch(_){disposeLaborStage(d);d.laborFailed=true;return false;}
}
