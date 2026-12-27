/* Deepwell bestiary: stylized sculptural silhouettes, warm outlines by material,
   individually authored species. All geometry is original and runs offline. */
function d3Geometries(){
 const lathe=p=>new THREE.LatheGeometry(p.map(([r,y])=>new THREE.Vector2(r,y)),20);
 const leaf=(()=>{const g=new THREE.BufferGeometry(),v=[],f=[];for(let i=0;i<=8;i++){const t=i/8,w=Math.sin(Math.PI*t)**.8;for(let j=-1;j<=1;j++)v.push(j*w,2*t-1,(1-Math.abs(j))*.22*w+.36*t*t);}for(let i=0;i<8;i++)for(let j=0;j<2;j++){let a=i*3+j;f.push(a,a+1,a+3,a+1,a+4,a+3);}g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(f);g.computeVertexNormals();return g;})();
 const facet=(pts,bevel=.08)=>{const shape=new THREE.Shape();pts.forEach(([x,y],i)=>i?shape.lineTo(x,y):shape.moveTo(x,y));shape.closePath();const g=new THREE.ExtrudeGeometry(shape,{depth:.4,bevelEnabled:true,bevelSize:bevel,bevelThickness:.12,bevelSegments:1,steps:1,curveSegments:1});g.translate(0,0,-.2);return g;};
 const cape=(border=false)=>{const v=[],f=[],rows=10,cols=12;for(let i=0;i<=rows;i++){const t=i/rows,w=.66+.32*t;for(let j=0;j<=cols;j++){const u=j/cols*2-1;v.push(u*w,1-2*t+(t**6)*(.08*Math.cos(u*Math.PI*3)),.1*Math.cos(u*Math.PI*2)*t-.35*t*t-(border?.022:0));}}for(let i=0;i<rows;i++)for(let j=0;j<cols;j++){if(border&&j!==0&&j!==cols-1&&i!==rows-1)continue;const a=i*(cols+1)+j;f.push(a,a+1,a+cols+1,a+1,a+cols+2,a+cols+1);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(f);g.computeVertexNormals();return g;};
 const bevel=lathe([[0,-.5],[.7,-.5],[.92,-.41],[1,-.26],[1,.26],[.92,.41],[.7,.5],[0,.5]]);
 return {box:new THREE.BoxGeometry(1,1,1),orb:new THREE.SphereGeometry(1,18,12),rock:new THREE.IcosahedronGeometry(1,1),gem:new THREE.OctahedronGeometry(1,0),cyl:new THREE.CylinderGeometry(1,1,1,12),cone:new THREE.ConeGeometry(1,1,10),taper:new THREE.CylinderGeometry(.56,1,1,12),torus:new THREE.TorusGeometry(1,.075,6,24),plane:new THREE.PlaneGeometry(1,1),bevel,leaf,cape:cape(),capeBorder:cape(true),
  plate:facet([[-.82,-.9],[-1,-.12],[-.72,.72],[0,1],[.72,.72],[1,-.12],[.82,-.9],[0,-1]]),shield:facet([[-.92,.72],[-.5,1],[.5,1],[.92,.72],[.78,-.33],[0,-1],[-.78,-.33]]),blade:facet([[-.72,-1],[-.82,-.75],[-.65,.58],[0,1],[.65,.58],[.82,-.75],[.72,-1]],.055),axe:facet([[-.95,-.5],[-.18,-.6],[.32,-.96],[.87,-.5],[1,.2],[.68,.82],[.17,.92],[-.2,.54],[-.95,.5]],.055),cloth:facet([[-.86,-1],[-1,.52],[-.55,.95],[0,.8],[.5,1],[.9,.55],[.85,-1],[0,-.83]],.025),
  curl:(()=>{const p=[[.78,-1],[.96,-.72],[.79,-.3],[.56,.14],[.32,.53],[.15,.81],[0,1]],v=[],f=[];for(let i=0;i<p.length;i++){const [r,y]=p[i],bend=.7*((y+1)/2)**2;for(let j=0;j<12;j++){const a=j*Math.PI/6;v.push(Math.cos(a)*r+bend,y,Math.sin(a)*r);}}for(let i=0;i<p.length-1;i++)for(let j=0;j<12;j++){let a=i*12+j,b=i*12+(j+1)%12;f.push(a,a+12,b,b,a+12,b+12);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(f);g.computeVertexNormals();return g;})(),
  cap:lathe([[0,-.32],[.27,-.32],[.78,-.29],[.98,-.18],[1,-.04],[.97,.18],[.81,.49],[.58,.74],[.26,.91],[0,1]]),
  drop:lathe([[0,-1],[.48,-.9],[.85,-.64],[1,-.22],[.94,.18],[.66,.55],[.29,.84],[0,1.18]]),
  bell:lathe([[0,-.9],[.27,-.74],[.72,-.63],[1,-.43],[.93,.13],[.65,.57],[.3,.8],[0,.87]]),
  horn:lathe([[.78,-1],[.98,-.8],[.82,-.4],[.57,.18],[.29,.63],[0,1]]),
  skull:lathe([[0,-.7],[.48,-.69],[.66,-.52],[.7,-.18],[.96,.05],[1,.48],[.87,.77],[.51,.99],[0,1.06]])};
}
function d3O(g,c,x,y,z,a,b,d,r=0,glow=false){return d3Part(g,'orb',c,x,y,z,a,b,d,r,glow);}
function d3P(g,type,c,x,y,z,a,b,d,r=0,glow=false){return d3Part(g,type,c,x,y,z,a,b,d,r,glow);}
function d3L(g,c,x,y,z,w,h,angle=0,tilt=0){const p=d3P(g,'leaf',c,x,y,z,w,h,Math.max(2,w*.7),angle);p.rotation.x=tilt;return p;}
function d3H(g,c,x,y,z,w,h,angle=0,glow=false){return d3P(g,'horn',c,x,y,z,w,h,w,angle,glow);}
function d3Link(g,c,a,b,r){const m=d3Bone(g,c,a,b,r);d3O(g,c,...a,r,r,r);return m;}
function d3Chain(g,c,points,r){for(let i=1;i<points.length;i++)d3Link(g,c,points[i-1],points[i],r*(1-(i-1)/points.length*.58));}
function d3Eye(g,x,y,z,w,h,c='#f7e8bf',iris='#283d36',ang=0,glow=false){
 d3O(g,'#242538',x,y,z,w*1.25,h*1.18,w*.45,ang);
 d3O(g,c,x,y,z+w*.26,w,h,w*.38,ang,glow);
 d3O(g,iris,x+w*.12,y-h*.05,z+w*.57,w*.48,h*.68,w*.23,ang);
 d3O(g,'#fff6df',x-w*.10,y+h*.30,z+w*.77,w*.20,w*.20,w*.11,0,true);
}
function d3Face(g,y,z,w,h,spacing,colors={},ang=0){
 for(const s of [-1,1])d3Eye(g,s*spacing,y,z,w,h,colors.white||'#fff1cd',colors.iris||'#2c3443',s*ang,!!colors.glow);
 if(colors.cheek)for(const s of [-1,1])d3O(g,colors.cheek,s*(spacing+w*.60),y-h*1.12,z-1,w*.64,h*.32,1);
 d3O(g,colors.mouth||'#3b2835',0,y-h*1.05,z+1,w*.5,h*.25,1.5);
}
function d3Fierce(g,y,z,spacing,w,c='#332e37'){for(const t of [-1,1]){d3O(g,c,t*spacing,y,z,w,1.7,2.4,t*.37);d3O(g,c,t*(spacing+w*.62),y-.8,z-.6,w*.32,2,1.7,t*.45);}}
function d3Claw(g,c,x,y,z,s=1){for(let j=-1;j<=1;j++)d3H(g,c,x+j*3*s,y,z+2*s,1.8*s,4.5*s,Math.PI*.7);}
function d3Leg(g,limbs,c,x,y,z,dx,dz,r,foot='#ecd7ae'){
 const p=d3Body(g);p.position.set(x,y,z);d3Chain(p,c,[[0,0,0],[dx*.78,-y*.4,dz*.5],[dx,-y+2,dz]],r);d3O(p,foot,dx,-y+2,dz+2,r*1.35,r*.75,r*1.55);limbs.push(p);return p;
}
function d3Skull(g,x,y,z,size,bone='#dcd5bb',eye='#90d9d8',ang=0){
 const h=d3Body(g);h.position.set(x,y,z);h.rotation.z=ang;h.scale.setScalar(size);
 d3P(h,'skull',bone,0,3,0,10,10,9);
 d3O(h,'#a6a196',0,-5,5,7.4,4,5);
 d3O(h,bone,0,-6,7,7,3.1,4);
 for(const s of [-1,1]){d3O(h,'#302c40',s*4.2,4,7.7,3.9,3.7,2.6,s*.24);d3O(h,eye,s*4.2,4.2,9.7,1.65,1.85,1.2,0,true);}
 d3P(h,'gem','#4a3946',0,-.2,8,1.9,2.1,1.2);
 for(let i=-2;i<=2;i++)d3O(h,'#433d47',i*2.45,-5.5,10.5,.40,2.0,.7);
 return h;
}
function d3Mushroom(g,x,y,z,s,cap='#994d56',stem='#f0d3a2'){
 const a=d3Body(g);a.position.set(x,y,z);a.scale.setScalar(s);
 d3P(a,'taper',stem,0,9,0,5.8,18,5.8);d3O(a,'#bca07d',0,16,0,11,2.6,11);d3P(a,'cap',cap,0,19,0,15,10,15);
 for(let i=0;i<7;i++){const t=i*2.399;d3O(a,'#f2d7b3',Math.cos(t)*(5+(i%2)*5),24+(i%2?0:3),Math.sin(t)*(5+(i%2)*5),2.1,1.1,2.6);}
 return a;
}
/* Sculpted, modular adventurer. The look and gear come from the existing save;
   kits are visually independent of the weapon, just as they are mechanically. */
const D3_BASE_LOOK={hair:0,eyes:0,chest:0,legs:0,boots:0,hairColor:'#74513b',eyeColor:'#2387aa',chestColor:'#72937c',legsColor:'#705b48',bootsColor:'#93704f',skinColor:'#e3b18a'};
const D3_KITS={
 melee_1:['#819292','#c9d4cf','#465b60','#a7a18a','#435559','#725539'],melee_2:['#91aab7','#e0e9df','#466273','#c4bd94','#3e535e','#654f3b'],melee_3:['#6494ad','#c1ddea','#34546d','#c5d2c6','#344c62','#594a39'],
 ranged_1:['#886447','#b69a65','#513f31','#c3ac78','#65774f','#745238'],ranged_2:['#536c4e','#91a174','#304b3b','#b5a276','#3f5e46','#634b36'],ranged_3:['#49759d','#9abbcf','#283f61','#c6b98b','#385a82','#604a36'],
 magic_1:['#c5bca3','#eee5c9','#897e66','#a89c7f','#c5bca3','#75583c'],magic_2:['#526f9b','#9bb2cf','#2c4367','#b5c2c9','#526f9b','#68513c'],magic_3:['#537f61','#a5c7a3','#2c503d','#d0c393','#537f61','#645039']};
function d3Shade(c,f){return '#'+c.slice(1).match(/../g).map(x=>Math.max(0,Math.min(255,Math.round(parseInt(x,16)*f))).toString(16).padStart(2,'0')).join('');}
function d3HeroSpec(d={}){const look=typeof DeepwellAvatar!=='undefined'?DeepwellAvatar.normalizeCustom(d.custom):{...D3_BASE_LOOK,...d.custom};const kit=Object.hasOwn(D3_KITS,d.equippedArmor)?d.equippedArmor:'';const helmet=!!kit&&d.hideDelveHelmet!==true;return {look,kit,helmet,key:JSON.stringify([kit,look,helmet])};}
function d3Hero(data={}){
 const root=new THREE.Group();d3Shadow(root,58,40);root.scale.setScalar(1.17);const body=d3Body(root),arms=[],legs=[];
 const spec=d3HeroSpec(data),look=spec.look,kit=spec.kit,style=kit.split('_')[0]||'travel',tier=Number(kit.split('_')[1])||0;
 const [mid,light,dark,trim,cloth,leather]=D3_KITS[kit]||[look.chestColor,d3Shade(look.chestColor,1.27),d3Shade(look.chestColor,.63),d3Shade(look.bootsColor,1.42),look.chestColor,look.bootsColor];
 const skin=look.skinColor,hair=look.hairColor,hairHi=d3Shade(hair,1.32),skinShadow=d3Shade(skin,.82),metal=style==='melee',ranger=style==='ranged',mage=style==='magic';
 // Long boots, articulated shoulders, distinctive asymmetric details and layered hems.
 for(const s of [-1,1]){
  const l=d3Body(body);l.position.set(s*6.5,26,0);d3O(l,tier?dark:look.legsColor,0,-8,0,5.6,10,5.8);d3P(l,'bevel',tier?leather:look.bootsColor,0,-18,0,5.3,11+(look.boots%2)*2,6);d3P(l,'bevel',dark,0,-23,3.1,6.5,4,8.9);d3O(l,leather,0,-21.2,4.4,6,4,8.2);d3P(l,'bevel',trim,0,-13.3,0,5.8,2.1,6.3);
  if(!tier){if(look.legs===1)d3P(l,'bevel',d3Shade(look.legsColor,1.24),0,-9.7,0,6.1,3,6.2);else if(look.legs===2)d3O(l,look.legsColor,0,-6,0,6.7,8.4,6.6);if(look.boots===1)d3P(l,'bevel',d3Shade(look.bootsColor,1.24),0,-12.3,0,6.4,3.8,6.9);if(look.boots===3)d3P(l,'plate',d3Shade(look.bootsColor,1.35),0,-18,5.8,4.6,5.7,1.8);}
  if(metal){d3P(l,'plate',mid,0,-15,5.6,4.8,8,1.3);d3P(l,'plate',light,0,-15,6.8,2.7,6.4,.8);if(tier>1)d3P(l,'gem',trim,0,-5,5,3.4,3.2,1.5);}
  else if(ranger||look.boots>=2){for(let i=0;i<2;i++)d3P(l,'bevel',trim,0,-16-i*3.8,0,5.5,1,6.2);}
  legs.push(l);
  const a=d3Body(body);a.position.set(s*12.4,46,0);d3O(a,cloth,0,-8,0,5,10,5);d3P(a,'bevel',tier?leather:dark,0,-17,0,4.5,9,5);d3O(a,skin,0,-23.5,.6,4.1,4.1,4.3);
  if(metal){d3P(a,'plate',dark,s*1.2,0,0,8.6,8.8,8.2,s*-.14);d3P(a,'plate',mid,s*1.8,1,2,7.7,7.8,7.1,s*-.18);d3P(a,'plate',light,s*1.2,2.2,4.4,5.5,4.5,3.7,s*-.2);d3P(a,'plate',mid,0,-16,4.1,4.9,6.5,2.1);if(tier>=2)d3P(a,'gem',trim,s*6,3,3,3.4,6.2,3,s*-.4);if(tier===3)d3P(a,'gem','#a7e1e3',0,2,9,2,3.4,1,0,true);}
  else if(ranger){d3P(a,'plate',mid,s*1.5,-.5,1,6.2,5.3,6.4,s*-.24);d3P(a,'plate',light,s*1.6,-.2,5,5,3.8,1.5,s*-.24);d3P(a,'bevel',trim,0,-15,0,4.8,1.5,5.4);d3P(a,'bevel',trim,0,-19,0,4.8,1.5,5.4);if(s===-1&&tier>1)d3P(a,'plate',light,-2,3,-1,8.2,7,7.5,.25);}
  else if(mage){d3P(a,'bell',mid,0,-15,0,6,7,6,Math.PI);d3P(a,'bevel',trim,0,-19,0,6.1,1.9,6.4);d3P(a,'gem',light,0,-12,5.5,2.5,4,1.3);}
  else{d3P(a,'bevel',light,0,-2,0,5.2,3,5.2);d3P(a,'bevel',trim,0,-19,0,4.8,1.6,5.3);}
  arms.push(a);
 }
 d3P(body,'bevel',dark,0,30,0,11.5,9,8.5);d3P(body,'taper',cloth,0,39,0,13,22,8.7,Math.PI);d3P(body,'bevel',leather,0,29.5,0,13,4.5,9.7);d3P(body,'plate',trim,0,29.5,9.4,3.8,3.3,1.4);d3P(body,'plate',dark,0,29.5,10.4,2.1,1.6,.7);
 // Each armor discipline has a recognizably different silhouette from behind, too.
 if(metal){d3P(body,'plate',dark,0,40,8,11.9,12,4);d3P(body,'plate',mid,0,41,10.2,11.5,10.7,2.4);d3P(body,'plate',light,0,43,12.1,8.9,6,1.5);for(const s of [-1,1]){d3P(body,'plate',mid,s*7.8,25,5,5.8,7.2,5.1,s*.12);d3P(body,'plate',trim,s*7.8,24,9.5,4.4,5.4,1,s*.12);}if(tier>1){d3P(body,'gem',trim,0,40,13.6,3.8,5.8,1.6);d3P(body,'gem',tier===3?'#b3f0f0':'#d8c98c',0,40,15.1,2.1,3.7,1,0,tier===3);}}
 else if(ranger){d3P(body,'plate',mid,0,40,8,10.8,10,3.1);d3Bone(body,leather,[-9,48,11],[9,31,10],2.1);d3P(body,'plate',trim,0,39,12.2,3,2.9,1.4,.65);d3P(body,'taper',dark,9,43,-14,4.5,29,4.5,-.31);d3P(body,'bevel',trim,13,57,-14,4.8,2.3,4.8);for(let i=0;i<4;i++){const a=d3P(body,'cyl','#b89c70',11+i*1.2,59+i%2*2,-15+i*.8,.65,8,.65,-.25);d3L(body,light,12+i*1.2,63+i%2*2,-15+i*.8,1.4,3.3,-.25);}}
 else if(mage){d3P(body,'bell',mid,0,25,0,14.5,16,9.5,0);d3P(body,'bevel',trim,0,12,0,14.2,2.2,9.8);d3P(body,'plate',dark,0,26,8,6.4,15,2.3);d3P(body,'plate',trim,0,28,10,3.7,11,.9);d3P(body,'gem',tier===3?'#a9ebbd':light,0,44,10.2,4.6,4.6,2,0,tier>1);for(const s of [-1,1])d3P(body,'plate',light,s*6,20,8,2,6,1,s*.15);}
 else{for(const s of [-1,1]){d3P(body,'plate',mid,s*7.1,25,3.8,5.5,8,5.5,s*.16);d3P(body,'plate',light,s*6.7,24,8.6,3.8,6.6,.75,s*.16);}if(look.chest===1){d3Bone(body,leather,[-8,47,9],[8,32,9],2);d3P(body,'plate',light,-6,43,10,4.5,5.5,.8,.2);}else if(look.chest===2){d3P(body,'plate',dark,0,39,9,8.9,8.6,2);d3P(body,'plate',light,0,40,10.5,6.8,6.3,1);d3P(body,'gem',trim,0,40,12.1,2.1,2.7,.8);}else if(look.chest===3){for(const s of [-1,1])d3Bone(body,leather,[s*8,47,9],[-s*8,32,9],1.8);d3P(body,'plate',trim,0,39.5,11,2.4,2.6,1);}else for(let i=0;i<3;i++)d3O(body,trim,0,34+i*5,9,1.1,1.2,.85);}
 d3P(body,'bevel',leather,-10,27,5.3,4,7,4);d3P(body,'plate',trim,-10,28.5,9,3.6,2.7,1.2);
 const cloak=d3Body(body);cloak.position.set(0,48,-7.5);const clothAccent=metal?'#a84e48':ranger?dark:mage?mid:d3Shade(look.chestColor,.77);
 if(metal&&tier>1||mage||ranger&&tier>=2){d3P(cloak,'cape',clothAccent,0,-18,-3,style==='magic'?16:14,20,7);d3P(cloak,'capeBorder',trim,0,-18,-3,style==='magic'?16:14,20,7);}
 else{d3P(cloak,'cape',clothAccent,0,-9,-2,10,11,5);}
 d3O(body,clothAccent,0,49,0,11.3,3.2,9.4);
 const head=d3Body(body);head.position.set(0,60,1);
 d3O(head,skin,0,0,0,11.2,11.5,10.1);d3O(head,skin,0,-4,2.2,10,7.1,8.7);
 for(const s of [-1,1]){d3O(head,skin,s*11.1,-1,0,2.5,3.8,2.8);d3O(head,skinShadow,s*11.2,-1,2,1.25,2.1,.9);const eh=[3.5,2.7,4.2,2.8][look.eyes]||3.5;d3Eye(head,s*4.5,.5,8.8,2.85,eh,'#fff4dd',look.eyeColor,s*(look.eyes===1?.24:-.05));d3O(head,hair,s*4.6,4.8,9,3.3,.8,1.1,s*(look.eyes===3?.25:-.08));d3O(head,skinShadow,s*7.3,-3.9,8.4,2.1,.9,.6);}
 d3O(head,skinShadow,0,-3.5,10.1,1.65,1.6,1.5);d3O(head,'#70484a',0,-6.4,9,2.3,.67,.8);
 d3O(head,hair,0,5,-2.2,11.2,6,9.3);
 if(spec.helmet){for(const s of [-1,1])d3L(head,hair,s*8.7,1.4,5,2.8,5.3,s*-.12);d3L(head,hairHi,-2.8,4.1,8.7,3.3,3.9,-.53);}
 else if(look.hair===4){for(let i=0;i<9;i++){let t=i*2.399;d3O(head,i%3===0?hairHi:hair,Math.cos(t)*7.6,7.3+i%3*1.5,Math.sin(t)*6.8,5,5.4,4.7);}}
 else if(look.hair===2){d3O(head,hair,0,7,-.9,11.3,4.4,10);}
 else if(look.hair===5){d3O(head,hair,0,10,-5.4,6,7,6);d3O(head,trim,0,8.3,-5.2,5.9,1.3,5.9);for(const s of [-1,1])d3L(head,hair,s*7,3,4,4,6,s*.45);}
 else{const sweep=look.hair===1?1:look.hair===3?-1:0;for(let i=0;i<5;i++)d3P(head,'curl',i===1||i===3?hairHi:hair,(i-2)*3.9,7+(i%2)*1.5,4+(i%3),3.7,7.2,4,(i-2)*.18+sweep*.48);d3L(head,hair,-8,1,4,3.5,7,.36);d3L(head,hair,8,1,4,3.5,7,-.36);}
 if(spec.helmet&&metal){d3P(head,'cap',dark,0,5,-1.6,13,11,12);d3P(head,'cap',mid,0,6,-2,12.4,11.2,11.7);d3P(head,'bevel',light,0,4,-2,12.8,2.8,11.9);for(const s of [-1,1]){d3P(head,'plate',mid,s*10,-2,3,4.2,8.4,5,s*.13);d3P(head,'plate',trim,s*10.3,-2,7.2,2.8,5.6,1,s*.13);}d3P(head,'gem',trim,0,9,10.3,2.9,4,1.8);if(tier>=2){d3P(head,'curl',clothAccent,0,13,-5,5.2,12,4.3,-.18);d3P(head,'curl',light,0,11,-6,2.1,10,3,-.2);}if(tier===3){for(const s of [-1,1])d3P(head,'plate',light,s*12,8,-2,3.5,7,5,s*-.5);}}
 else if(spec.helmet&&ranger){d3P(head,'cap',dark,0,6,-2,13,10,11);d3P(head,'bevel',mid,0,5,-1,15,2.8,12.2,-.13);d3P(head,'plate',light,0,7,9,6.5,2,2,-.13);d3P(head,'curl',tier===3?'#b5dcdf':'#d2c592',10,12,-3,4.2,12,3,-.56);d3P(head,'gem',trim,10,6,4,2.8,3.3,2);}
 else if(spec.helmet&&mage){d3P(head,'bevel',dark,0,8,-1,17,3.5,14,.10);d3P(head,'bevel',trim,0,9.4,-1,15.4,1.6,13,.10);d3P(head,'curl',mid,0,17,-3,11,13,10,.14);d3P(head,'bevel',dark,0,10,-1,12,2.5,11,.1);d3P(head,'gem',tier===3?'#d7eebc':'#d8caae',0,11,10.4,3.3,4.5,2,0,tier>1);}
 const weapons=d3Body(arms[1]);weapons.position.set(0,-23,0);const offhand=d3Body(arms[0]);offhand.position.set(0,-18,4);
 root.userData={body,head,legs,arms,weapons,offhand,weapon:'',cloak,lookKey:spec.key,kit};return root;
}
const D3_WEAPON_MATERIALS=[['#b2bbb6','#e0dfc9','#9f8058','#684b39','#8ed9c2'],['#a4c3d2','#eff0da','#c2a371','#4f5155','#a0d3f4'],['#77abc5','#d0f3ee','#d7c99b','#314f5b','#d5f6c6']];
function d3EquipHero(root,weapon,tier=1){
 tier=Math.max(1,Math.min(3,Number(tier)||1));const u=root.userData,key=weapon+':'+tier;if(u.weapon===key)return;u.weapon=key;u.weapons.clear();u.offhand.clear();const h=u.weapons,off=u.offhand,[m,edge,gold,wood,gem]=D3_WEAPON_MATERIALS[tier-1],dark=d3Shade(wood,.75);
 const grip=(g,y=0,l=11)=>{d3P(g,'bevel',wood,0,y,0,2.3,l,2.4);for(let i=0;i<3;i++)d3P(g,'bevel',gold,0,y-l*.32+i*l*.32,0,2.5,1,2.6);};
 if(weapon==='staff'||weapon==='polearm'){
  d3P(h,'cyl',wood,0,13,0,2.2,70,2.2);grip(h,0,18);d3P(h,'bevel',gold,0,44,0,3.6,7,3.6);d3P(h,'gem',m,0,-24,0,2.2,6,2.2);
  if(weapon==='staff'){for(const s of [-1,1]){d3P(h,'curl',gold,s*8,54,0,4.1,14,3.8,s*-.55);d3P(h,'gem',m,s*10,49,0,3.3,7,3,s*-.36);}d3P(h,'gem',gem,0,58,0,8,12,7.8,.12,true);if(tier>1){const r=d3P(h,'torus',gold,0,58,0,13,13,13);r.rotation.y=.4;}if(tier===3)d3P(h,'gem',edge,0,72,0,3.1,5,3.1,0,true);}
  else {d3P(h,'blade',edge,0,57,0,4.6,17,2.4);d3P(h,'blade',m,0,57,1.5,2.7,16,1.4);d3P(h,'axe',edge,7,49,0,10,12,2.8,-.05);d3P(h,'axe',m,5.5,49,2,6.7,8.8,1.1,-.05);d3P(h,'curl',gold,-5.5,46,0,3.7,8,3.3,.5);}
 }else if(weapon==='bow'){
  const p=[];for(let i=0;i<=10;i++){const a=(i/10-.5)*2.54;p.push([Math.cos(a)*21-8,Math.sin(a)*29,0]);}d3Chain(h,wood,p,3.1);d3Bone(h,edge,p[0],p[10],.55);for(const s of [-1,1]){d3P(h,'curl',gold,4,s*24,0,3.1,9,3,s*.65+(s<0?Math.PI:0));d3P(h,'gem',gem,7,s*18,2.7,2.7,4.5,1.2,0,tier===3);}d3P(h,'bevel',dark,12,0,0,3.5,10,3.4);
 }else{const l=weapon==='greatsword'?54:35,w=weapon==='greatsword'?6.8:4.2;grip(h,0,11);d3P(h,'gem',gold,0,-7,0,3.2,3.5,2.9);for(const s of [-1,1])d3P(h,'curl',gold,s*5,6,0,2.7,6,2.5,s*-1.23);d3P(h,'gem',m,0,7,0,3.9,5,3.8);d3P(h,'blade',edge,0,7+l*.5,0,w,l*.5,2.4);d3P(h,'blade',m,0,7+l*.47,1.8,w*.68,l*.43,1.25);if(tier>1)d3P(h,'blade',dark,0,7+l*.43,2.45,w*.15,l*.35,.35);if(tier===3)d3P(h,'gem',gem,0,13,3,2,3,1,0,true);
  if(weapon==='shield'){d3P(off,'shield',wood,0,-1,3,12.5,16.7,4);d3P(off,'shield',gold,0,-1,5.7,12.2,16.3,2.5);d3P(off,'shield',m,0,-1,7.3,10.3,13.7,1.6);d3P(off,'shield',dark,0,-1,8.5,7.7,10.8,1);d3P(off,'gem',gem,0,1,10,4.2,6.6,2.1,0,tier===3);for(const s of [-1,1])for(let i=0;i<2;i++)d3O(off,gold,s*(8-i*1.5),7-i*14,9,1.2,1.2,1);}
 }
}
const D3_SPECIES=[['Mossling','Moss Beetle','Walking Sapling','Capling','Bramble Hound','Root Crawler'],['Emberling','Ash Imp','Slag Beetle','Soot Wisp','Furnace Hound','Obsidian Crawler'],['Shade','Bone Thrall','Grave Moth','Bone Scarab','Shroudling','Grave Crawler'],['Riftling','Shard Crawler','Astral Jelly','Star Moth','Void Hound','Rift Wisp']];
const D3_BOSSES=[['Root Sentinel','Bramble Warden','The Elder Grove'],['Cinder Guard','Ash Knight','The Magma Heart'],['Crypt Keeper','Spectral Knight','The Pale Sovereign'],['Rift Watcher','Star Eater','The Unmade']];
function d3Moss(g,l,v){
 const bark='#725039',wood='#b58a54',green='#558447',moss='#83ac56',lime='#bed477',deep='#354d38';
 if(v===0){d3O(g,deep,0,15,0,19,14,15);d3O(g,moss,0,21,0,19,14,15);for(let i=0;i<9;i++){let a=i*2.399;d3O(g,i%2?green:lime,Math.cos(a)*13,24+(i%3)*3,Math.sin(a)*10,7,5,7);}d3L(g,lime,-4,39,0,6,11,.8,-.3);d3L(g,'#dce392',4,42,-2,5,9,-.7,-.4);d3Face(g,20,14,4.6,5.1,6.6,{iris:'#416442',cheek:'#d6bc7a'});for(const s of [-1,1]){d3O(g,bark,s*10,3,3,5.2,3.4,7.5);d3O(g,green,s*17,12,1,4.5,5,4.5);}}
 else if(v===1){d3O(g,deep,0,12,0,16.8,11,22);d3O(g,moss,0,19,-4,18,10,19);d3O(g,green,0,16,17,11,9,10);d3O(g,deep,0,22,-3,1.2,7.3,16);for(const s of [-1,1]){for(let i=0;i<3;i++)d3Leg(g,l,bark,s*12,10,-12+i*12,s*11,4,2.7,'#bda36b');for(let i=0;i<3;i++)d3O(g,lime,s*(7+i*2),25-(i===2?2:0),-11+i*9,3,1.5,4);d3Chain(g,wood,[[s*6,23,18],[s*11,32,22],[s*15,36,20]],2);d3L(g,lime,s*13,33,20,3.4,6,s*-.6);}for(const s of [-1,1]){d3O(g,deep,s*7,19,25,4.1,3.8,2.5,s*.3);d3P(g,'gem','#d9e6a0',s*7,19,27,2.7,3.1,1.5,s*.22);d3O(g,'#456a3c',s*7,19,28.2,1.1,2.1,.7,s*.22);}d3O(g,bark,0,14,26,4,1.4,1.4);}
 else if(v===2){d3P(g,'taper',bark,0,22,0,12,37,10);d3O(g,wood,0,33,5,10,15,8);for(let i=0;i<4;i++)d3O(g,deep,0,12+i*7,9,.75,3,1);d3Face(g,33,12.5,3.7,4.2,4.7,{white:'#f4e8b4',iris:deep});for(const s of [-1,1]){d3Leg(g,l,bark,s*6,12,0,s*8,6,4,wood);const a=d3Body(g);a.position.set(s*9,24,0);d3Chain(a,bark,[[0,0,0],[s*10,-2,2],[s*14,7,4]],3.2);d3L(a,moss,s*13,8,4,4,7,s*-.6);l.push(a);}for(let i=0;i<6;i++){let a=i*1.05;d3L(g,i%2?lime:green,Math.cos(a)*9,46+(i%3)*2,Math.sin(a)*7,6.1,11,-Math.cos(a)*.7,-Math.sin(a)*.65);}}
 else if(v===3){d3O(g,'#d4b28a',0,13,0,11,14,9);d3O(g,'#e8cba0',0,21,0,13,3.3,13);d3P(g,'cap','#b54f63',0,25,0,23,13,21,-.08);d3P(g,'cap','#d77c75',-2,27,-2,17,12,15,-.08);for(let i=0;i<10;i++){let a=i*2.399,r=6+i%3*5;d3O(g,'#f5dfb9',Math.cos(a)*r,36-r*.31,Math.sin(a)*r,2.8+i%2,1.4,2.5+i%2);}d3Face(g,15,9.5,3.7,4.4,4.6,{iris:'#753a53',cheek:'#db887d'});for(const s of [-1,1]){d3O(g,'#bd9473',s*8,3,4,5.5,3,6);d3O(g,'#e8cba0',s*10,12,0,4,6,3,s*.35);}}
 else if(v===4){d3O(g,bark,0,17,-6,12,12,20);for(let i=0;i<5;i++)d3L(g,i%2?moss:green,0,27,-15+i*6,9,10,i%2?.4:-.4,1);d3O(g,deep,0,22,15,12,12,11);d3O(g,wood,0,17,24,9,7,9);d3O(g,'#342b2c',0,20,31,5,3,3);for(const s of [-1,1]){d3L(g,green,s*9,34,14,5,10,s*-.5,-.3);d3Eye(g,s*5.8,24,24,3.3,2.1,'#dfecaa',deep,s*.4);d3O(g,deep,s*5.8,26,24.5,4,1.6,2.2,s*.35);for(let i=0;i<2;i++)d3Leg(g,l,bark,s*8,16,-16+i*25,s*5,3,3.6,wood);}d3Chain(g,bark,[[0,20,-23],[0,29,-31],[5,38,-36]],3.2);d3L(g,moss,5,40,-38,4.2,9,-.5);}
 else{for(let i=0;i<5;i++){const z=-24+i*11,y=8+Math.sin(i*.7)*6;d3O(g,bark,Math.sin(i*.8)*4,y,z,10.5,8.8,10);d3O(g,wood,Math.sin(i*.8)*4,y+5,z,8,4,8);d3L(g,i%2?lime:green,0,y+11,z,3.2,6,i%2?.6:-.6);for(const s of [-1,1])d3Leg(g,l,bark,s*7,y-1,z,s*8,1,2.4,wood);}d3O(g,deep,0,18,28,11,10,10);d3Face(g,20,36,3.7,3.2,4.7,{white:'#dbebbe',iris:'#39523a'});for(const s of [-1,1])d3H(g,wood,s*8,28,27,2.8,7,s*-.6);}
}
function d3Ember(g,l,v){
 const coal='#34313e',ash='#64505b',lava='#ff864b',hot='#ffe492',red='#c34f43',iron='#845b4e';
 if(v===0){d3P(g,'drop',red,0,20,0,16,22,14,.13);d3P(g,'drop',lava,0,21,5,12.5,17,10,-.17,true);d3P(g,'drop',hot,1,14,9,8,10,5,.19,true);d3H(g,lava,7,41,0,6,13,-.52,true);d3Face(g,18,14,4.2,5,5.6,{white:'#fff5d0',iris:'#663541',cheek:'#ffac63'});for(const s of [-1,1])d3O(g,coal,s*9,3,2,5.5,3,7);}
 else if(v===1){d3O(g,coal,0,15,0,10,11,9);d3O(g,ash,0,29,2,15,13,12);d3O(g,red,0,25,8,9,7,6);for(const s of [-1,1]){d3Eye(g,s*6,29,12,3.9,2.9,hot,'#742f3d',s*.34);d3P(g,'plate',coal,s*6,33,13,4.7,1.4,1.5,s*.36);}d3O(g,red,0,23,13,5.5,2.8,2.3);for(const s of [-1,1])d3P(g,'curl',hot,s*3,24,15,1.2,2.4,1,Math.PI+s*.2);for(const s of [-1,1]){d3H(g,iron,s*10,43,-1,4.8,11,s*-.46);d3L(g,red,s*12,34,0,4.4,8,s*-.95);d3Leg(g,l,coal,s*7,12,1,s*4,5,3.5,ash);let a=d3Body(g);a.position.set(s*9,17,0);d3Chain(a,ash,[[0,0,0],[s*8,-4,1],[s*9,-8,7]],3.7);d3Claw(a,hot,s*9,-8,7,.7);l.push(a);}d3Chain(g,red,[[0,9,-7],[8,9,-17],[10,17,-21]],2.8);d3P(g,'gem',lava,10,20,-22,4,6,3,0,true);}
 else if(v===2){d3O(g,red,0,13,-2,18,13,22);d3O(g,lava,0,21,-2,18,7.5,19,0,true);for(let i=0;i<7;i++){let a=2.399*i;d3P(g,'rock',i%2?coal:ash,Math.cos(a)*12,22+(i%3)*2,Math.sin(a)*15,8.7,6,9,a*.2);}d3O(g,coal,0,12,18,11,10,10);d3Face(g,14,26,3.9,3.8,5.3,{white:hot,iris:'#68333b'});for(const s of [-1,1])for(let i=0;i<3;i++)d3Leg(g,l,coal,s*13,11,-13+i*12,s*10,3,3.3,iron);}
 else if(v===3){d3P(g,'drop',coal,0,22,0,16,18,14,Math.PI);for(let i=0;i<6;i++){const a=i*2.4;d3O(g,i%2?ash:coal,Math.cos(a)*11,27+i%3*3,Math.sin(a)*9,8,7,7);}d3P(g,'drop',ash,7,12,-1,7,15,7,2.8);d3Face(g,29,13,4.3,5.1,6.0,{white:hot,iris:'#9c3f41',glow:true});for(let i=0;i<4;i++)d3O(g,lava,Math.cos(i*2.4)*18,14+i*6,Math.sin(i*2.4)*12,1.8,2.4,1.8,0,true);}
 else if(v===4){d3O(g,coal,0,17,-5,13,13,21);d3O(g,red,0,23,-3,12,9,18);for(let i=0;i<5;i++)d3P(g,'rock',iron,0,29,-17+i*7,7,5,6);d3O(g,coal,0,22,16,13,11,11);d3O(g,iron,0,17,25,9,7,9);d3O(g,lava,0,15,31,7,1.8,3,0,true);for(const s of [-1,1]){d3Eye(g,s*6,24,24,3.8,2.3,hot,'#873e3e',s*.36,true);d3O(g,coal,s*6,26.5,25,5,1.8,2,s*.4);d3H(g,ash,s*9,34,15,4,9,s*-.46);for(let i=0;i<2;i++){d3Leg(g,l,coal,s*9,17,-15+i*25,s*5,4,4.4,iron);d3O(g,lava,s*12,18,-15+i*25,1.6,4,3,0,true);}}d3Chain(g,coal,[[0,18,-23],[0,26,-35],[3,34,-40]],4);d3P(g,'drop',lava,3,38,-41,4.5,8,4,.2,true);}
 else{d3O(g,coal,0,13,0,15,10,19);d3O(g,lava,0,19,0,12,7,14,0,true);for(let i=0;i<3;i++)d3P(g,'rock',ash,0,23,-10+i*10,10,5,7);for(const s of [-1,1]){for(let i=0;i<3;i++)d3Leg(g,l,coal,s*11,10,-10+i*10,s*12,4,3,iron);d3Chain(g,coal,[[s*8,13,12],[s*18,12,19],[s*18,11,29]],4);d3O(g,ash,s*19,11,31,7,5,8);d3H(g,lava,s*23,11,35,3,6,s*.9,true);}d3Face(g,15,17,3.6,3.2,5.2,{white:hot,iris:'#6a3445',glow:true});d3Chain(g,coal,[[0,17,-16],[0,31,-22],[0,43,-20],[0,46,-9]],5.2);d3H(g,lava,0,44,-5,5,9,Math.PI*.75,true);}
}
function d3Crypt(g,l,v){
 const bone='#d9cbb4',old='#b1a99f',ink='#353047',violet='#736284',mist='#abc4c3',spirit='#9ce2d3';
 if(v===0){d3P(g,'drop',ink,0,25,0,18,25,15,Math.PI);d3P(g,'drop',violet,0,27,-1,15,21,13,Math.PI);d3O(g,'#252438',0,32,9,12,13,7);d3Face(g,32,14,4.1,5,5.8,{white:spirit,iris:'#594766',glow:true});for(const s of [-1,1]){d3L(g,violet,s*13,18,0,6,14,s*.55);d3O(g,mist,s*16,19,7,4,5,4,0,true);}d3P(g,'drop',mist,4,10,-5,6,14,6,2.9);}
 else if(v===1){d3P(g,'cyl',old,0,19,0,3,20,3);d3O(g,bone,0,12,0,9,5,6);for(let i=0;i<3;i++){const y=20+i*5;d3O(g,bone,0,y,0,9-i*.5,2.2,5.8);d3O(g,ink,0,y+1,5,3,1.3,1);}d3Skull(g,0,34,2,1.05,bone,spirit);for(const s of [-1,1]){d3Leg(g,l,old,s*5,11,0,s*5,4,2.4,bone);const a=d3Body(g);a.position.set(s*8,28,0);d3Chain(a,bone,[[0,0,0],[s*9,-5,1],[s*11,-13,6]],2.4);d3O(a,bone,s*11,-13,6,3.4,3,4);l.push(a);}d3P(g,'gem',violet,0,24,6,3,5,1.5);}
 else if(v===2||v===5){if(v===2){d3O(g,ink,0,22,0,8,13,8);d3O(g,old,0,31,2,9,8,8);d3Skull(g,0,30,8,.59,bone,spirit);for(const s of [-1,1]){const a=d3Body(g);a.position.set(s*4,22,0);d3L(a,violet,s*14,10,0,13,23,s*-1.04,-.8);d3L(a,'#a58b9a',s*14,-4,1,9,15,s*-1.9,-.8);d3O(a,ink,s*19,11,5,5,7,1.6,s*.7);d3O(a,bone,s*19,12,6,3,4,1.4);d3O(a,ink,s*19,12,7,1.4,1.7,.8);d3L(g,bone,s*6,40,-1,1.4,8,s*-.45);l.push(a);}}
 else{d3O(g,ink,0,13,-5,13,8,16);for(let i=0;i<4;i++)d3O(g,bone,0,19,-14+i*6,10.5,2.6,4.4);d3Skull(g,0,16,13,1.0,bone,spirit);for(const s of [-1,1])for(let i=0;i<4;i++)d3Leg(g,l,bone,s*8,12,-15+i*9,s*(14+(i%2)*4),i*2-3,2.35,old);}}
 else if(v===3){d3O(g,ink,0,12,-3,17,10,21);d3O(g,old,0,18,-3,16,11,19);d3Skull(g,0,20,3,1.22,bone,spirit);for(const s of [-1,1]){for(let i=0;i<3;i++)d3Leg(g,l,old,s*12,10,-13+i*11,s*11,2,2.6,bone);d3H(g,bone,s*8,15,19,3,8,s*.68);}}
 else{d3P(g,'drop',ink,0,24,0,14,22,12,Math.PI);d3O(g,old,0,29,0,13,14,11);for(let i=0;i<5;i++){let a=d3P(g,'torus',bone,0,16+i*5,0,12.6-i*.7,12.6-i*.7,10);a.rotation.set(1.57,.1,i%2?.18:-.18);}d3O(g,ink,0,34,9,10,7,4);d3Face(g,35,12,3.8,4.2,5.3,{white:spirit,iris:'#4c4b73',glow:true});for(const s of [-1,1]){d3L(g,old,s*13,16,3,4.7,14,s*.48);d3O(g,bone,s*14,20,6,4,4.5,3);}}
}
function d3Star(g,c,x,y,z,r,depth=2){for(let i=0;i<5;i++){let a=i*1.257;d3P(g,'gem',c,x+Math.sin(a)*r*.48,y+Math.cos(a)*r*.48,z,r*.28,r*.76,depth,-a,true);}d3O(g,c,x,y,z,r*.38,r*.38,depth,0,true);}
function d3Rift(g,l,v){
 const voidc='#303455',navy='#4d5689',aqua='#8de1da',pink='#dc9ee0',light='#e7f9d7',blue='#727fc2';
 if(v===0){d3O(g,navy,0,22,0,14,14,13);for(let i=0;i<5;i++){let a=i*1.257;d3P(g,'drop',blue,Math.sin(a)*14,22+Math.cos(a)*14,0,6.5,11,6.5,-a);}d3O(g,'#a9bddd',0,23,8,11,10,6);d3Face(g,24,13,4,4.6,5.5,{white:light,iris:navy,cheek:pink});d3Star(g,aqua,0,42,2,6);for(const s of [-1,1])d3O(g,aqua,s*12,9,3,4.5,4,4.5,0,true);}
 else if(v===1){d3P(g,'rock',voidc,0,12,-3,15,10,17);for(let i=0;i<5;i++){let a=i*2.399;d3P(g,'gem',i%2?pink:aqua,Math.cos(a)*9,21+i%3*5,Math.sin(a)*10,5.5,11+i%3*3,5.5,(i-2)*.17,true);}d3O(g,navy,0,13,12,11,9,9);d3Face(g,15,19,3.3,3.4,5.4,{white:light,iris:voidc});for(const s of [-1,1]){for(let i=0;i<3;i++)d3Leg(g,l,navy,s*10,10,-11+i*10,s*12,3,2.6,blue);d3Chain(g,voidc,[[s*9,12,8],[s*19,12,16],[s*20,13,23]],3.3);d3P(g,'gem',aqua,s*21,14,24,5.8,7.2,6,s*.4,true);}}
 else if(v===2){d3P(g,'bell',navy,0,29,0,19,17,17);d3P(g,'cap','#9bb4df',0,33,-1,20,12,18);d3O(g,aqua,0,26,0,18,4,16,0,true);for(let i=0;i<8;i++){let a=i*.785;d3Chain(g,i%2?pink:blue,[[Math.cos(a)*12,26,Math.sin(a)*11],[Math.cos(a)*17,15,Math.sin(a)*14],[Math.cos(a)*13,7,Math.sin(a)*11],[Math.cos(a)*16,2,Math.sin(a)*12]],2.2);}d3Face(g,32,15,4.2,5.5,6.0,{white:light,iris:voidc,cheek:pink});for(let i=0;i<4;i++)d3Star(g,light,Math.cos(i*2.4)*10,39,Math.sin(i*2.4)*9,2.5,1);}
 else if(v===3){d3O(g,voidc,0,22,0,7,12,7);d3O(g,aqua,0,31,1,8,8,7);d3Face(g,31,7,3,3.9,3.7,{white:light,iris:navy});for(const s of [-1,1]){const a=d3Body(g);a.position.set(s*3,23,0);d3L(a,navy,s*15,10,0,14,24,s*-1.04,-.85);d3L(a,pink,s*15,-3,0,9,16,s*-1.85,-.8);d3Star(a,aqua,s*19,12,6,5,1.2);d3Star(a,light,s*10,5,5,2.6,1);d3Star(a,light,s*26,18,3,2.1,1);d3Chain(g,pink,[[s*3,36,0],[s*6,44,-1],[s*10,47,-2]],1.4);l.push(a);}}
 else if(v===4){d3O(g,voidc,0,18,-4,12,13,21);d3O(g,navy,0,23,6,12,12,15);d3O(g,blue,0,26,17,12,11,12);d3O(g,aqua,0,21,25,8,6,9);d3O(g,voidc,0,23,32,4.2,2.7,2.8);for(const s of [-1,1]){d3L(g,navy,s*9,37,16,5.3,12,s*-.45,-.1);d3L(g,pink,s*9,38,19,2.3,7,s*-.45);d3Eye(g,s*5.8,27,26,3.2,3.3,light,voidc,s*.25);for(let i=0;i<2;i++){d3Leg(g,l,voidc,s*8,17,-14+i*25,s*5,4,3.8,blue);d3Star(g,aqua,s*12,19,-14+i*25,2.8,1);}}for(let i=0;i<3;i++){d3P(g,'drop',i===1?aqua:blue,(i-1)*7,30,-29,7,21,8,Math.PI*(.83+(i-1)*.15),i===1);}}
 else{d3O(g,navy,0,27,0,12,13,11);d3O(g,aqua,0,29,6,11,11,7,0,true);d3Face(g,29,12,3.8,4.1,5.1,{white:light,iris:voidc});for(let i=0;i<3;i++){const a=i*2.09;let p=d3P(g,'torus',i%2?pink:blue,0,26,0,19+i*3,19+i*3,19+i*3,a);p.rotation.set(a,.8+a*.3,a);d3Star(g,i%2?pink:aqua,Math.cos(a)*20,26+Math.sin(a)*20,0,3.7);}d3P(g,'drop',blue,1,12,-5,7,16,6,Math.PI*.85);}
}
/* Four ultimate guardians, each authored as its own body plan. The ornament
   geometry is intentionally broad, not tiny noise, so the silhouettes read at phone scale. */
function d3GuardianBranch(g,c,points,r){for(let i=1;i<points.length;i++)d3Link(g,c,points[i-1],points[i],r*(1-(i-1)/points.length*.7));}
function d3ElderGrove(g,l){
 const bark='#5c4534',barkHi='#9e784c',wood='#c1a472',dark='#304734',fern='#75954d',moss='#a7b85f',bud='#e7ca82';
 // Gnarled tree creature: broad root skirt, crooked hollow trunk, crown of individual growths.
 for(let i=0;i<7;i++){const a=i*2*Math.PI/7,root=d3Body(g);root.position.set(Math.cos(a)*12,19,Math.sin(a)*11);d3GuardianBranch(root,bark,[[0,0,0],[Math.cos(a)*15,-7,Math.sin(a)*15],[Math.cos(a)*30,-14,Math.sin(a)*28],[Math.cos(a)*37,-17,Math.sin(a)*37]],9);d3O(root,barkHi,Math.cos(a)*29,-14,Math.sin(a)*25,7,4,7);l.push(root);}
 d3P(g,'curl',bark,0,44,0,29,43,23,-.24);d3P(g,'curl',barkHi,-13,51,0,10,43,12,.27);d3P(g,'curl',barkHi,13,52,-2,10,39,11,-.37);d3O(g,dark,0,65,10,21,26,15);
 d3O(g,bark,0,65,16,23,23,13);d3P(g,'plate',wood,0,67,25,17,21,5.8);d3P(g,'plate',barkHi,0,70,28,13,16,4);
 for(const s of [-1,1]){d3Eye(g,s*8.3,76,30,6.2,3.4,'#f2e4a2','#446644',s*.30,true);d3P(g,'curl',bark,s*10,82,29,4,9,3,s*-.82);d3GuardianBranch(g,bark,[[s*8,62,30],[s*12,49,28],[s*7,41,21]],3);}
 d3P(g,'gem',dark,0,69,33,3.8,6,2);d3GuardianBranch(g,dark,[[-9,58,30],[-3,55,33],[4,55,33],[9,58,30]],2.1);d3P(g,'gem',bud,0,35,23,7,10,5,0,true);
 for(const s of [-1,1]){const arm=d3Body(g);arm.position.set(s*25,72,0);d3GuardianBranch(arm,bark,[[0,0,0],[s*16,-6,0],[s*20,-29,6],[s*30,-40,15]],10.2);d3O(arm,barkHi,s*30,-40,15,11,8,12);for(let i=0;i<4;i++)d3P(arm,'curl',wood,s*30+(i-1.5)*5,-46,20,2.9,8,3,Math.PI+(i-1.5)*.16);d3O(arm,fern,s*9,4,-1,14,10,12);d3L(arm,moss,s*20,3,6,6,12,s*-.8,-.5);d3Mushroom(arm,s*8,5,8,.42,'#b96850');l.push(arm);}
 // The canopy is a visible asymmetrical crown, not a humanoid helmet.
 for(let i=0;i<7;i++){const a=i*2.399,x=Math.cos(a)*(23+i%2*7),z=Math.sin(a)*20,y=98+(i%3)*8;d3GuardianBranch(g,bark,[[0,79,0],[x*.65,y-10,z*.65],[x,y,z]],5.8);d3O(g,dark,x,y,z,16,10.5,13);d3O(g,fern,x-3,y+4,z+1,13,10,11);d3O(g,moss,x+4,y+7,z-4,9,6.5,8);for(let j=0;j<3;j++)d3L(g,j===0?moss:fern,x+(j-1)*9,y-7,z+8,4.6,11,(j-1)*.45+.25,.3);}
 d3GuardianBranch(g,wood,[[0,86,-4],[-9,111,-8],[-6,126,-12],[4,132,-8]],4.8);d3L(g,moss,8,129,-7,7,12,-.65,-.35);d3Mushroom(g,-21,18,16,.55,'#b95e58');d3Mushroom(g,21,59,2,.40,'#b95e58');
 return 148;
}
function d3MagmaHeart(g,l){
 const coal='#382b35',stone='#5d4141',iron='#926052',copper='#d1a177',lava='#ff793d',hot='#ffe6a3';
 // A living volcanic foundry: molten core, dark angular containment shell, segmented hammer arms.
 d3O(g,coal,0,48,0,31,36,27);d3P(g,'drop',lava,0,56,6,26,34,24,.06,true);d3P(g,'drop',hot,0,51,22,18,26,12,-.04,true);
 for(let i=1;i<7;i++){const a=i*2*Math.PI/7,seg=d3Body(g);seg.position.set(Math.sin(a)*28,52+4*Math.sin(i*2),Math.cos(a)*20);seg.rotation.y=a;seg.rotation.z=Math.sin(a)*.22;d3P(seg,'plate',coal,0,0,0,12,31,8);d3P(seg,'plate',stone,0,4,4,10,24,4);d3P(seg,'plate',iron,0,13,6.3,8,10,2);d3P(seg,'gem',lava,0,-9,7,3,12,1.4,0,true);}
 d3O(g,coal,0,86,6,22,17,17);d3P(g,'plate',stone,0,89,18,19,15,5);d3P(g,'plate',iron,0,97,20,16,5,3);d3P(g,'gem',hot,0,87,24,13,4,3,0,true);d3P(g,'plate',coal,0,81,22,12,4,4);
 for(const s of [-1,1]){d3P(g,'curl',coal,s*14,107,1,8,17,6,s*-.55);d3P(g,'gem',lava,s*16,101,13,4.7,8,3,s*.2,true);d3Leg(g,l,coal,s*15,25,0,s*12,10,10,iron);const arm=d3Body(g);arm.position.set(s*33,65,0);d3P(arm,'rock',coal,s*2,0,0,18,16,15);d3P(arm,'plate',iron,s*4,7,7,14,10,7,s*-.3);d3GuardianBranch(arm,coal,[[s*4,0,0],[s*15,-15,0],[s*20,-25,7]],10);d3O(arm,hot,s*21,-26,10,11,11,11,0,true);d3P(arm,'bevel',coal,s*22,-34,11,16,18,14);d3P(arm,'plate',iron,s*22,-34,22,13,11,5);for(let i=0;i<3;i++)d3P(arm,'gem',lava,s*22+(i-1)*7,-34,27,2.6,6.5,1.4,0,true);l.push(arm);}
 // Three exhaust chimneys differentiate side/rear views.
 for(let i=0;i<3;i++){const x=(i-1)*15,y=91+(i===1?8:0);d3P(g,'cyl',coal,x,y,-18,5.5,28,5.5,-.18*(i-1));d3P(g,'bevel',iron,x,y+12,-18,7,4.4,7);d3O(g,lava,x,y+15,-18,4.5,1.8,4.5,0,true);d3P(g,'drop',hot,x,y+24,-18,3.3,6,3.3,.12*i,true);}
 return 131;
}
function d3PaleSovereign(g,l){
 const ink='#29263c',royal='#554667',velvet='#80638d',bone='#dccdb4',old='#a89e9e',gold='#c6b58a',spirit='#abe7d5';
 // Floating crown regalia, broad mantle and shredded funeral vestment. No knight silhouette.
 d3P(g,'bell',ink,0,38,0,32,37,21,Math.PI);d3P(g,'taper',royal,0,50,0,25,47,18,Math.PI);d3P(g,'plate',velvet,0,38,17,19,30,5);d3P(g,'plate',gold,0,38,21,11,28,1.4);d3P(g,'plate',royal,0,39,22,8.5,24,1);d3P(g,'gem',spirit,0,52,25,5,9,3,0,true);
 for(let i=0;i<8;i++){const a=i*.785;const t=d3Body(g);t.position.set(Math.sin(a)*20,23,Math.cos(a)*14);t.rotation.y=a;d3P(t,'cloth',i%2?velvet:royal,0,-5,0,8,16,4,Math.PI);d3P(t,'curl',ink,0,-17,0,4,11,3,Math.PI);l.push(t);}
 for(const s of [-1,1]){d3P(g,'plate',ink,s*24,76,-3,15,20,10,s*-.55);d3P(g,'plate',velvet,s*25,80,2,12,15,8,s*-.58);d3P(g,'plate',gold,s*26,82,8,9,10,2,s*-.6);d3Skull(g,s*25,73,13,.62,bone,spirit,s*.2);d3P(g,'cloth',royal,s*22,44,-16,15,38,5,Math.PI+s*.1);}
 d3Skull(g,0,89,5,1.65,bone,spirit);d3P(g,'plate',gold,0,104,4,17,6,12);d3P(g,'bevel',ink,0,101,3,18,4,13);for(let i=0;i<7;i++){const a=(i-3)*.47;d3P(g,'curl',gold,Math.sin(a)*16,108+Math.cos(a)*5,Math.cos(a)*9,3.3,12+(i===3?4:0),3.1,-a);d3P(g,'gem',spirit,Math.sin(a)*18,119+Math.cos(a)*5,Math.cos(a)*9,2.7,4.6,2.4,0,true);}d3P(g,'gem',spirit,0,104,18,4.1,5.8,2,0,true);
 for(const s of [-1,1]){const a=d3Body(g);a.position.set(s*29,66,0);d3P(a,'cloth',royal,s*4,-9,0,10,17,7,s*.25+Math.PI);d3GuardianBranch(a,old,[[0,0,0],[s*8,-15,5],[s*17,-20,13]],4.6);d3O(a,bone,s*17,-20,13,5.6,5,5.6);for(let i=0;i<4;i++)d3P(a,'curl',bone,s*17+(i-1.5)*2.6,-23,17,1.4,4,1.5,2.4);l.push(a);
 if(s===1){d3P(a,'cyl',gold,s*17,0,13,2,100,2);d3P(a,'gem',bone,s*17,50,13,6,10,6);d3P(a,'torus',gold,s*17,58,13,12,12,12);d3P(a,'gem',spirit,s*17,59,13,6,11,5.5,0,true);for(let i=0;i<3;i++)d3P(a,'gem',gold,s*17+(i-1)*9,60+(i===1?11:2),13,2.7,5,2.7);}
 else{d3P(a,'gem',spirit,s*19,-10,18,6,9,6,0,true);const r=d3P(a,'torus',gold,s*19,-10,18,10,10,10);r.rotation.y=.45;}}
 return 133;
}
function d3Unmade(g,l){
 const black='#242b4b',navy='#4a5584',violet='#7e6bb4',aqua='#91e7df',pink='#e3a8e3',gold='#eee9bb';
 // Void entity: a detached constellation of fractured mask segments and orbiting blades.
 d3P(g,'gem',black,0,62,0,24,31,20);d3P(g,'gem',violet,0,64,5,18,26,17,.06);d3P(g,'gem',aqua,0,63,13,13,20,13,.10,true);
 d3P(g,'plate',black,0,92,8,18,15,9);d3P(g,'plate',navy,0,94,15,16,13.2,5);d3P(g,'gem',aqua,0,105,18,5,9,3,0,true);d3O(g,black,0,91,19,12,8,5);d3Eye(g,0,92,22,9.4,5.9,gold,black,0,true);
 for(const s of [-1,1]){d3P(g,'gem',violet,s*17,96,5,6,18,6,s*-.36);d3P(g,'gem',pink,s*19,100,9,3,13,3,s*-.38,true);d3P(g,'gem',navy,s*12,78,14,4,11,4,s*.46);}
 for(let i=0;i<2;i++){const r=d3P(g,'torus',i?pink:aqua,0,61,-3,34+i*11,34+i*11,34+i*11,0,true);r.rotation.set(.35+i*.63,.28-i*.7,i*.52);}
 for(let i=0;i<6;i++){const a=i*Math.PI/3,seg=d3Body(g);seg.position.set(Math.sin(a)*40,61+Math.cos(a)*41,Math.cos(a*2)*8);seg.rotation.z=-a;d3P(seg,'gem',black,0,0,0,9,18,9);d3P(seg,'gem',navy,0,2,5,7.3,13,5.1);d3P(seg,'gem',i%2?pink:aqua,0,0,9,4.1,11,2.3,0,true);d3P(seg,'gem',gold,0,20,0,2.7,5.7,2.7,0,true);l.push(seg);}
 for(const s of [-1,1]){const a=d3Body(g);a.position.set(s*36,67,0);d3P(a,'gem',navy,s*4,0,-4,8,18,9,s*.31);d3P(a,'gem',violet,s*13,-23,2,7,14,7,s*-.4);d3P(a,'gem',aqua,s*15,-40,8,5.7,11,5,s*.20,true);for(let j=0;j<3;j++)d3P(a,'gem',j%2?pink:gold,s*15+(j-1)*5,-49,7,2,6,2,(j-1)*.23,true);l.push(a);}
 d3P(g,'gem',violet,0,23,0,8,14,8,.2);d3P(g,'gem',aqua,0,7,0,4,9,4,.2,true);return 131;
}
function d3Boss(g,l,k,rank){
 if(rank===3)return [d3ElderGrove,d3MagmaHeart,d3PaleSovereign,d3Unmade][k](g,l);
 const p=DELVE_3D_PALETTES[k],v=rank-1;
 if(k===0){const bark='#634936',wood='#ac8050',leaf='#719b52',moss='#9db968',deep='#3e583a',glow='#e3df9c';
 if(v===1){d3Moss(g,l,4);g.scale.set(2.1,2.2,2.45);
 for(const s of [-1,1]){d3Chain(g,wood,[[s*5,31,17],[s*15,43,12],[s*22,43,6]],3.1);d3H(g,wood,s*19,46,9,2.6,8,s*.5);d3L(g,glow,s*19,35,0,4.5,10,s*-.8);for(let i=0;i<4;i++){d3H(g,wood,s*(10+i%2*4),28+i*2,13-i*6,3,9,s*-.66);d3L(g,i%2?leaf:deep,s*13,22+i*2,11-i*6,6,12,s*-.90,-.3);}d3H(g,wood,s*6.5,13,29,2.1,6,Math.PI);d3O(g,deep,s*6,25.7,24.5,4.7,1.7,2.6,s*.39);}
 d3O(g,bark,0,14,25,9,4,8);d3O(g,'#35272b',0,15,31,6.5,1.3,2);return 110;}
 d3P(g,'taper',bark,0,34,0,24,61,19);d3O(g,wood,0,52,4,23,24,17);d3O(g,deep,0,65,0,30,17,22);d3O(g,bark,0,76,8,17,19,15);d3O(g,wood,0,77,14,15,15,11);d3Face(g,79,23,5.4,2.9,7.6,{white:glow,iris:deep},.32);d3Fierce(g,83,24,7.5,7,bark);d3Chain(g,bark,[[-8,71,23],[0,72,25],[8,71,23]],1.8);d3P(g,'gem',glow,0,45,20,7,11,4,0,true);
 for(const s of [-1,1]){d3Leg(g,l,bark,s*11,28,2,s*11,13,9,wood);const a=d3Body(g);a.position.set(s*26,58,0);d3O(a,deep,0,4,0,17,14,16);d3O(a,moss,0,10,-2,15,8,15);d3Chain(a,bark,[[0,0,0],[s*8,-18,3],[s*13,-32,11]],9);d3O(a,wood,s*13,-33,13,12,9,13);for(let i=0;i<3;i++)d3H(a,wood,s*13+(i-1)*7,-40,17,3.5,8,Math.PI);l.push(a);d3Chain(g,wood,[[s*8,87,0],[s*20,103,1],[s*33,113,-6]],4.3);d3Chain(g,wood,[[s*19,100,0],[s*14,113,5],[s*10,119,7]],3.2);for(let i=0;i<4;i++)d3L(g,i%2?moss:leaf,s*(12+i*6),96+i%2*11,-9+i*3,6,11,s*-.55,-.4);}
 if(v===2){for(let i=0;i<8;i++){const a=i*.785;d3O(g,i%2?leaf:deep,Math.cos(a)*27,104+i%2*9,Math.sin(a)*20,17,14,13);d3Mushroom(g,Math.cos(a)*24,66,Math.sin(a)*18,.36,'#d08e60');}d3P(g,'gem','#e7efae',0,112,15,8,13,7,0,true);for(let j=0;j<5;j++){d3Chain(g,j%2?wood:bark,[[j*7-14,70,22],[j*8-16,56,26],[j*9-18,42-j%2*8,17]],3.2);}for(let j=0;j<5;j++){let a=j*1.257;d3Chain(g,bark,[[0,15,0],[Math.cos(a)*30,4,Math.sin(a)*26],[Math.cos(a)*39,1,Math.sin(a)*37]],6);}return 132;}return 122;
 }else if(k===1){const coal='#38323e',iron='#9a614c',copper='#d6a06d',lava='#ff8a48',hot='#ffdf90';
 if(v===2){d3O(g,coal,0,49,0,32,40,26);d3O(g,lava,0,53,11,31,34,21,0,true);d3O(g,hot,0,51,27,17,22,8,0,true);for(let i=0;i<10;i++){const a=i*2.399;d3P(g,'rock',i%2?coal:iron,Math.cos(a)*27,52+Math.sin(a)*31,Math.sin(a*2)*20,13,12,12,(i-4)*.1);}d3O(g,coal,0,87,4,18,17,15);d3Face(g,90,17,6,2.7,8,{white:hot,iris:'#753647',glow:true},.35);d3Fierce(g,94,18,8,7,coal);d3P(g,'rock',iron,0,86,15,6,4,4);for(const s of [-1,1]){d3Leg(g,l,coal,s*14,24,0,s*10,10,10,iron);const a=d3Body(g);a.position.set(s*32,64,0);d3Chain(a,coal,[[0,0,0],[s*10,-17,1],[s*17,-32,9]],12);d3O(a,lava,s*16,-29,11,12,12,10,0,true);d3P(a,'rock',iron,s*19,-38,12,15,12,15);l.push(a);d3H(g,coal,s*14,108,0,7,15,s*-.42);}return 120;}
 const knight=v===1;d3P(g,'bevel',coal,0,36,0,22,35,19);d3P(g,'bevel',iron,0,59,0,26,37,20);d3O(g,coal,0,57,17,19,17,7);for(let i=0;i<5;i++)d3O(g,lava,0,46+i*5.8,23,15-i*.8,1.7,1.5,0,true);
 d3P(g,'bevel',iron,0,88,0,16,23,15);d3O(g,coal,0,87,12,15,7,6);d3O(g,hot,0,87,17,12,2.2,1.6,0,true);if(knight){d3L(g,copper,0,105,0,6,16,.05,-.4);for(const s of [-1,1]){d3P(g,'gem',copper,s*14,59,19,7,17,3,s*.2);d3H(g,iron,s*13,97,10,4,13,s*.35);}d3L(g,'#673a43',0,37,-19,26,39,Math.PI,.12);}
 for(const s of [-1,1]){d3Leg(g,l,coal,s*12,27,1,s*5,11,9,iron);const a=d3Body(g);a.position.set(s*25,65,0);d3P(a,'bevel',iron,0,0,0,15,22,15);d3P(a,'bevel',copper,0,8,0,14,6,14);d3P(a,'bevel',coal,s*2,-21,0,9,26,10);d3O(a,iron,s*2,-36,4,11,11,11);l.push(a);d3H(g,copper,s*12,103,-2,4.5,12,s*-.4);if(s===1){d3P(a,'cyl','#594036',0,-29,4,3,57,3);if(knight){d3P(a,'gem',lava,0,11,4,9,38,5,0,true);d3O(a,copper,0,-6,4,15,3,3);}else{d3P(a,'bevel',iron,0,-55,4,18,19,15);d3O(a,lava,0,-55,16,15,2,2,0,true);}}else if(knight){d3O(a,coal,-2,-22,11,14,20,5);d3P(a,'gem',copper,-2,-22,15,11,17,3);}}
 return knight?126:115;
 }else if(k===2){const bone='#d9cbb4',old='#ada6aa',ink='#363049',purple='#77658b',spirit='#b1e2d4';
 if(v===1){for(const s of [-1,1]){d3Leg(g,l,ink,s*11,27,0,s*6,10,8,old);d3P(g,'gem',old,s*11,26,10,8,15,3);}d3P(g,'bevel',ink,0,39,0,22,29,17);d3P(g,'bevel',old,0,59,0,22,27,18);d3P(g,'gem',spirit,0,62,19,5,9,2,0,true);d3L(g,purple,0,48,-16,21,35,Math.PI);}
 else{d3P(g,'bell',ink,0,28,0,v===2?33:24,35,22,Math.PI);d3P(g,'taper',purple,0,41,0,21,46,17);d3O(g,ink,0,63,0,22,21,16);}
 if(v===2){d3L(g,ink,0,46,-18,34,45,Math.PI);for(const s of [-1,1]){d3L(g,purple,s*27,72,-7,15,24,s*-.6,-.42);d3H(g,bone,s*28,90,-1,4,12,s*-.55);}d3P(g,'gem',spirit,0,46,19,7,12,3,0,true);}
 for(let i=0;i<(v===1?2:5);i++){let y=49+i*4.5;for(const s of [-1,1])d3Link(g,bone,[s*3,y,15],[s*(15-i*.8),y+3,13],2.4);}
 d3Skull(g,0,88,3,1.64,bone,spirit);d3Fierce(g,99,18,7,6,ink);d3O(g,ink,0,97,-2,18,10,14);if(v===1){d3O(g,old,0,99,-1,17,11,13);d3O(g,ink,0,92,17,13,3.1,2.8);d3O(g,spirit,0,92,20,10,1.2,1.6,0,true);}for(let i=0;i<5;i++){let a=(i-2)*.48;d3H(g,v===2?'#d7b98b':purple,Math.sin(a)*16,105+Math.cos(a)*5,Math.cos(a)*6,3.7,10,-a);if(v===2)d3P(g,'gem',spirit,Math.sin(a)*16,115+Math.cos(a)*5,Math.cos(a)*6,2.4,5,2.4,0,true);}
 for(const s of [-1,1]){d3L(g,purple,s*20,69,-4,13,22,s*-.65,-.5);d3O(g,old,s*21,71,0,11,9,10);const a=d3Body(g);a.position.set(s*20,62,0);d3Chain(a,bone,[[0,0,0],[s*5,-14,2],[s*9,-29,8]],4.5);d3O(a,bone,s*9,-29,8,5,7,5);l.push(a);if(s===1){d3P(a,'cyl','#655264',8,-6,8,2.4,100,2.4);if(v===0){d3Chain(a,old,[[8,44,8],[21,51,8],[36,48,8],[46,35,8]],4);d3P(a,'gem',spirit,37,45,8,6,13,3,-.55,true);}else{d3P(a,'gem',spirit,8,49,8,7,24,3,.05,true);d3O(a,bone,8,29,8,11,2,3);}}else if(v===2){d3Star(a,spirit,-11,-23,13,10,3);}}
 return v===2?132:124;
 }else{const dark='#303452',blue='#707fc0',aqua='#88e5d9',pink='#d698e5',light='#edf7dc';
 if(v===1){d3O(g,dark,0,48,0,25,26,25);d3O(g,blue,0,65,-2,25,21,24);d3O(g,dark,0,49,22,22,13,11);d3O(g,pink,0,49,28,18,8,4,0,true);for(let i=-3;i<=3;i++){d3H(g,light,i*5,54,30,2.5,6,Math.PI);d3H(g,light,i*5,42,29,2.1,5,0);}d3Eye(g,0,72,18,10,10,light,dark,0,true);for(const s of [-1,1]){let a=d3Body(g);a.position.set(s*15,54,0);d3L(a,blue,s*22,7,-1,20,37,s*-1.0,-.75);d3L(a,pink,s*21,-11,0,13,26,s*-1.75,-.65);d3Star(a,aqua,s*27,12,8,7);l.push(a);d3H(g,pink,s*17,89,-2,5,15,s*-.45,true);}d3Chain(g,blue,[[0,35,-16],[0,23,-29],[0,13,-43]],7);return 107;}
 if(v===2){d3P(g,'gem',dark,0,54,0,22,33,22);d3P(g,'gem',pink,0,59,9,16,25,16,.12,true);d3O(g,dark,0,88,3,19,14,15);d3O(g,blue,0,88,-2,20,15,14);for(let i=-1;i<=1;i++){d3Eye(g,i*10,89+(i===0?5:0),16,i===0?5.5:4,5,light,dark,0,true);}for(let i=0;i<7;i++){const a=i*2.399;d3P(g,'gem',i%2?blue:aqua,Math.cos(a)*31,52+Math.sin(a)*34,Math.cos(i*1.4)*13,8,14,9,a*.45,i%2===0);}for(const t of [-1,1]){const a=d3Body(g);a.position.set(t*38,67,0);d3P(a,'gem',blue,0,0,0,11,22,12,t*.45);d3P(a,'gem',pink,t*8,-26,4,7,15,7,t*.2,true);d3P(a,'gem',aqua,t*12,-44,8,6,12,6,t*.3,true);l.push(a);d3H(g,light,t*12,108,0,4.5,14,t*-.5,true);d3Chain(g,blue,[[t*15,77,-9],[t*27,91,-12],[t*37,106,-8]],2.7);}
 const ring=d3P(g,'torus',aqua,0,83,-9,29,29,29,0,true);ring.rotation.set(.2,.2,.3);d3Star(g,light,0,116,0,7);return 129;}
 d3P(g,'gem',dark,0,58,0,29,36,24);d3O(g,blue,0,62,6,26,26,20);d3O(g,v===0?aqua:pink,0,62,19,21,20,13,0,true);d3Eye(g,0,64,29,13,14,light,dark,0,true);for(let i=0;i<3;i++){let q=d3P(g,'torus',i%2?pink:aqua,0,60,0,36+i*8,36+i*8,36+i*8,0,true);q.rotation.set(i*.83,.3+i*.42,i*.38);}
 for(const s of [-1,1]){let a=d3Body(g);a.position.set(s*36,56,0);d3P(a,'gem',blue,0,5,0,10,22,12,s*.23);d3P(a,'gem',aqua,0,-23,0,8,14,8,s*-.25,true);l.push(a);d3P(g,'gem',pink,s*23,92,-2,8,17,8,s*-.42,true);d3P(g,'gem',blue,s*20,22,0,8,14,8,s*.35);}
 if(v===2){for(let i=0;i<5;i++){let a=i*1.257;d3Star(g,i%2?pink:aqua,Math.sin(a)*38,60+Math.cos(a)*48,8,5.8);}d3P(g,'gem',light,0,111,0,8,14,8,0,true);return 126;}return 113;
 }
}
/* Species accents that read from the game camera, separate from boss regalia. */
function d3SpeciesFinish(g,l,k,v){
 if(k===0){const bark='#624b34',wood='#b59260',leaf='#75974b',lime='#c1d282';
  if(v===0){for(const s of [-1,1]){d3L(g,leaf,s*15,28,-4,5,9,s*-.7,-.35);d3L(g,lime,s*12,31,-1,3,5,s*.4,-.75);}d3Mushroom(g,-9,29,-8,.24,'#d08064');}
  if(v===1){for(const s of [-1,1]){d3P(g,'plate',bark,s*8,22,-2,9,4.6,15,s*-.10);d3P(g,'plate',leaf,s*9,25,-2,7.8,3.5,12,s*-.12);d3P(g,'gem',lime,s*11,27,-3,2.7,2,7,s*-.18);}d3P(g,'plate',wood,0,18,21,6,4.8,6);}
  if(v===2){for(const s of [-1,1])d3P(g,'curl',wood,s*8,15,5,2.7,13,2.8,s*.28);d3P(g,'gem','#e5c68b',0,20,10,3.5,5.2,2);}
  if(v===3){for(let i=0;i<12;i++){const a=i*Math.PI/6;let q=d3P(g,'plate','#cfab8b',Math.cos(a)*13,23,Math.sin(a)*12,2.1,.65,8);q.rotation.y=-a+Math.PI/2;}d3Mushroom(g,8,25,-10,.23,'#c76b62');}
  if(v===4){for(const s of [-1,1]){d3P(g,'curl',wood,s*11,30,10,3.4,10,3.2,s*-.6);d3P(g,'plate',leaf,s*10,19,-4,5.6,5.7,11,s*.1);}}
  if(v===5){for(let i=0;i<4;i++)d3P(g,'plate',leaf,Math.sin(i*.8)*4,17,-21+i*11,7.8,4.1,6.5);}
 }else if(k===1){const coal='#44323b',copper='#b58057',lava='#ff884e',hot='#ffdfa0';
  if(v===0){for(const s of [-1,1])d3P(g,'curl',hot,s*9,29,0,4,11,4,s*-.65,true);d3P(g,'gem',coal,0,7,13,5.6,4,3.7);}
  if(v===1){for(const s of [-1,1]){d3P(g,'curl',coal,s*10,45,-4,4,9,4,s*-.6);d3L(g,copper,s*12,29,3,3,6,s*.6);}}
  if(v===2){for(let i=0;i<4;i++)d3P(g,'gem',lava,0,27,-13+i*8,2.8,3.4,3.7,0,true);}
  if(v===3){for(let i=0;i<3;i++){const a=i*2.399;d3P(g,'curl',i===1?lava:coal,Math.cos(a)*11,35+i%2*4,Math.sin(a)*9,5.5,10,4.8,(i-1)*.4,i===1);}}
  if(v===4){for(const s of [-1,1])d3P(g,'plate',copper,s*9,21,-3,7,6,10,s*.2);d3P(g,'gem',hot,0,23,28,2.4,3,2,0,true);}
  if(v===5){for(const s of [-1,1])d3P(g,'blade',copper,s*22,10,34,3.4,7.6,3.7,s*-.54);d3P(g,'gem',lava,0,32,-21,3,8,3,0,true);}
 }else if(k===2){const bone='#d6c8ad',ink='#39334a',spirit='#b5e1d4',velvet='#87799a';
  if(v===0){for(const s of [-1,1])d3P(g,'cloth',velvet,s*8,12,-5,5,13,2,Math.PI+s*.25);d3P(g,'gem',spirit,0,20,14,2.8,5.4,1.4,0,true);}
  if(v===1){for(const s of [-1,1]){d3P(g,'plate',velvet,s*10,28,2,4,4.5,4,s*-.3);d3P(g,'gem',bone,s*10,30,5,2.5,3.5,1.4);}d3P(g,'plate',ink,0,12,4,6,4,2);}
  if(v===2){for(let i=0;i<l.length;i++){const a=l[i],s=i===0?-1:1;for(let j=0;j<3;j++)d3L(a,j===1?bone:ink,s*(10+j*5),5+j*5,6,1.7,8,s*-.76,-.65);}}
  if(v===3){for(const s of [-1,1])d3P(g,'curl',bone,s*11,16,20,3.6,10,3.6,s*.75);d3P(g,'gem',spirit,0,28,-5,4.3,4.7,3,0,true);}
  if(v===4){for(const s of [-1,1])d3P(g,'plate',bone,s*11,29,6,4,10,3,s*.2);d3P(g,'gem',spirit,0,14,10,3,7,2,0,true);}
  if(v===5){for(let i=0;i<3;i++)d3P(g,'curl',bone,0,18,-13+i*8,2.7,7,3.2,.1);}
 }else{const navy='#414c82',light='#f0e7bd',aqua='#9ee8df',pink='#dca9db';
  if(v===0){for(const s of [-1,1])d3P(g,'gem',pink,s*13,30,5,3.3,6,4,s*.65,true);d3P(g,'gem',aqua,0,10,11,4,5,2,0,true);}
  if(v===1){for(const s of [-1,1])d3P(g,'gem',navy,s*13,17,-7,7,6,9,s*.25);d3P(g,'gem',light,0,18,22,2.1,3.9,1.3,0,true);}
  if(v===2){for(let j=0;j<8;j++){const a=j*.785;d3P(g,'gem',j%2?aqua:pink,Math.cos(a)*15,23,Math.sin(a)*15,2.1,4.5,2.1,0,true);}for(let i=0;i<5;i++){const a=i*1.257;d3Star(g,light,Math.sin(a)*14,38,Math.cos(a)*11,1.8,1);}}
  if(v===3){for(let i=0;i<l.length;i++){const a=l[i],s=i===0?-1:1;for(let j=0;j<4;j++)d3P(a,'gem',j%2?pink:aqua,s*(10+j*4.5),j*4.7,7,1.5,2.8,1.2,s*.35,true);}}
  if(v===4){for(const s of [-1,1])d3P(g,'gem',pink,s*9,24,-8,3.8,5,6,s*.4,true);}
  if(v===5){d3P(g,'gem',aqua,0,46,0,4.5,6,4.5,0,true);d3P(g,'gem',pink,0,6,0,2.5,5.5,3,0,true);}
 }
}
function d3Creature(kind,variant,rank=0,champion=false){
 const root=new THREE.Group(),large=rank>0;d3Shadow(root,large?104:55,large?76:39);
 const body=d3Body(root),limbs=[];variant=((variant%6)+6)%6;let height=48,motion='walk';
 if(large){height=d3Boss(body,limbs,kind,Number(rank));if(kind===3)motion=rank===2?'wing':rank===3?'orbit':'float';else if(kind===2&&rank===3)motion='float';}
 else {([d3Moss,d3Ember,d3Crypt,d3Rift][kind])(body,limbs,variant);d3SpeciesFinish(body,limbs,kind,variant);if(kind===2&&variant===2||kind===3&&variant===3)motion='wing';else if(kind===1&&variant===3||kind===2&&[0,4].includes(variant)||kind===3&&[0,2,5].includes(variant))motion='float';}
 if(champion){const crown=d3P(body,'torus','#e7bf73',0,height+6,0,13,13,13,0,true);crown.rotation.x=Math.PI/2;for(let i=0;i<3;i++)d3H(body,'#e7bf73',(i-1)*9,height+9,0,2,5,0,true);height+=12;}
 root.userData={body,limbs,large,kind,variant,height,motion};return root;
}
/* Merge static parts within each articulation by material; models are cached and
   reused by independent animation groups, not rebuilt for every spawned mob. */
function d3Batch(g){
 for(const c of [...g.children])if(c.isGroup)d3Batch(c);
 const buckets=new Map();
 for(const c of g.children)if(c.isMesh&&c.material!==delve3D.shadowMat){const list=buckets.get(c.material)||[];list.push(c);buckets.set(c.material,list);}
 for(const [mat,parts] of buckets){if(parts.length<2)continue;const pos=[],norm=[],p=new THREE.Vector3(),n=new THREE.Vector3(),m3=new THREE.Matrix3();
 for(const c of parts){c.updateMatrix();m3.getNormalMatrix(c.matrix);const geo=c.geometry,a=geo.attributes.position,b=geo.attributes.normal,index=geo.index,count=index?index.count:a.count;for(let j=0;j<count;j++){const i=index?index.getX(j):j;p.fromBufferAttribute(a,i).applyMatrix4(c.matrix);n.fromBufferAttribute(b,i).applyMatrix3(m3).normalize();pos.push(p.x,p.y,p.z);norm.push(n.x,n.y,n.z);}}
 const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));geo.setAttribute('normal',new THREE.Float32BufferAttribute(norm,3));geo.computeBoundingSphere();for(const c of parts)g.remove(c);g.add(new THREE.Mesh(geo,mat));}
}
function d3CloneModel(source){const map=new Map();function copy(o){const c=o.isMesh?new THREE.Mesh(o.geometry,o.material):new THREE.Group();c.position.copy(o.position);c.quaternion.copy(o.quaternion);c.scale.copy(o.scale);map.set(o,c);for(const child of o.children)c.add(copy(child));return c;}
 const root=copy(source);root.userData={...source.userData};for(const key of ['body','head','cloak','weapons','offhand'])if(source.userData[key])root.userData[key]=map.get(source.userData[key]);for(const key of ['limbs','arms','legs'])if(source.userData[key])root.userData[key]=source.userData[key].map(o=>map.get(o));return root;}
function d3CachedCreature(k,v,r,c){const key='mob:'+k+':'+v+':'+r+':'+c,d=delve3D;if(!d.models.has(key)){const model=d3Creature(k,v,r,c);d3Batch(model);d.models.set(key,model);}return d3CloneModel(d.models.get(key));}
