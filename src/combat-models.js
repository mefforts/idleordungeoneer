/* Deepwell bestiary: stylized sculptural silhouettes, warm outlines by material,
   individually authored species. All geometry is original and runs offline. */
function d3Geometries(){
 const lathe=p=>new THREE.LatheGeometry(p.map(([r,y])=>new THREE.Vector2(r,y)),20);
 const leaf=(()=>{const g=new THREE.BufferGeometry(),v=[],f=[];for(let i=0;i<=8;i++){const t=i/8,w=Math.sin(Math.PI*t)**.8;for(let j=-1;j<=1;j++)v.push(j*w,2*t-1,(1-Math.abs(j))*.22*w+.36*t*t);}for(let i=0;i<8;i++)for(let j=0;j<2;j++){let a=i*3+j;f.push(a,a+1,a+3,a+1,a+4,a+3);}g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(f);g.computeVertexNormals();return g;})();
 const bevel=lathe([[0,-.5],[.7,-.5],[.92,-.41],[1,-.26],[1,.26],[.92,.41],[.7,.5],[0,.5]]);
 return {box:new THREE.BoxGeometry(1,1,1),orb:new THREE.SphereGeometry(1,18,12),rock:new THREE.IcosahedronGeometry(1,1),gem:new THREE.OctahedronGeometry(1,0),cyl:new THREE.CylinderGeometry(1,1,1,12),cone:new THREE.ConeGeometry(1,1,10),taper:new THREE.CylinderGeometry(.56,1,1,12),torus:new THREE.TorusGeometry(1,.075,6,24),plane:new THREE.PlaneGeometry(1,1),bevel,leaf,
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
function d3Hero(){
 const root=new THREE.Group();d3Shadow(root,62,45);root.scale.setScalar(1.17);const body=d3Body(root),arms=[],legs=[];
 const steel='#afc9c8',edge='#e4d7a7',teal='#245853',dark='#25363d',leather='#624736',skin='#e8b58a',hair='#44312f',scarf='#d16c50';
 for(const s of [-1,1]){
  const l=d3Body(body);l.position.set(s*7,24,0);d3O(l,teal,0,-6,0,6,9,6);d3P(l,'bevel',leather,0,-15,0,6,10,6);d3O(l,dark,0,-21,3,6.1,4.3,10);d3P(l,'bevel',edge,0,-17,3,5.8,2,6.4);legs.push(l);
  const a=d3Body(body);a.position.set(s*13,45,0);d3O(a,dark,0,-8,0,5.5,10,5.6);d3O(a,steel,s*1,0,0,8.2,6.5,8);d3O(a,edge,s*2,1,1,7.5,3.4,7.7,s*.1);d3P(a,'bevel',steel,0,-17,0,5.6,9,5.8);d3O(a,leather,0,-24,0,4.8,4.4,4.8);arms.push(a);
 }
 d3O(body,leather,0,29,0,13,7,9.5);d3P(body,'bevel',teal,0,39,0,13.5,23,9.5);
 d3O(body,steel,0,42,4,11,10,7.5);d3P(body,'gem',edge,0,43,10,4,5.5,2);
 d3P(body,'bevel',leather,0,29,0,14,4.8,10.8);d3P(body,'bevel',edge,0,29,10,3.7,4.5,1.5);d3O(body,'#945b40',-11,26,5,4,6,5);
 const cloak=d3Body(body);cloak.position.set(0,44,-8);d3P(cloak,'leaf',scarf,0,-15,0,13,17,5,Math.PI);d3L(cloak,'#ef9a6d',0,-15,2,9,14,Math.PI);
 d3O(body,scarf,0,50,0,12.5,4.5,10);d3O(body,skin,0,61,1,11.8,12,10.5);
 for(const s of [-1,1]){d3O(body,skin,s*11.5,60,1,2.8,4,3.1);d3Eye(body,s*4.7,61,10,2.9,3.8,'#fff0d7','#2e686a',s*-.1);d3O(body,'#cb785e',s*7.7,56.7,9.5,2.5,1.15,.8);}
 d3O(body,'#d89973',0,57,11.5,2.2,2.2,1.7);d3O(body,'#673c3d',0,54.1,10.3,2.2,.65,.65);
 d3O(body,hair,0,67,-1.5,12.1,8,10.5);d3O(body,hair,-8,64,5,5.8,9,6,-.38);d3O(body,hair,6,67,7,6.5,5.2,5.5,-.4);
 d3L(body,'#85624a',-3,72,6,4.7,9,-.7,-.30);d3L(body,hair,2,73,1,4,9,.6,-.5);
 d3O(body,teal,0,68,-4,13,6.8,9.5);d3P(body,'bevel',edge,0,65,-4,13.1,2.5,9.5);d3O(body,edge,-10,67,4,2.4,3.2,2);
 const weapons=d3Body(arms[1]);weapons.position.set(0,-24,0);const offhand=d3Body(arms[0]);offhand.position.set(0,-18,4);
 root.userData={body,legs,arms,weapons,offhand,weapon:'',cloak};return root;
}
function d3EquipHero(root,weapon){
 const u=root.userData;if(u.weapon===weapon)return;u.weapon=weapon;u.weapons.clear();u.offhand.clear();const h=u.weapons,off=u.offhand,m='#dde9df',gold='#d8ad63',wood='#674938',dark='#355452';
 if(weapon==='staff'||weapon==='polearm'){
 d3P(h,'cyl',wood,0,10,0,2.2,69,2.2);d3P(h,'bevel',gold,0,39,0,4,8,4);
 if(weapon==='staff'){for(const s of [-1,1])d3Chain(h,gold,[[0,40,0],[s*10,47,0],[s*12,58,0],[s*6,64,0]],2.8);d3P(h,'gem','#88e4cf',0,55,0,7.5,12,7.5,.12,true);d3P(h,'torus',gold,0,55,0,13,13,13);}
 else{d3P(h,'gem',m,0,52,0,6.8,19,4);d3P(h,'gem',dark,0,47,3,2.8,9,1.5);}
 }else if(weapon==='bow'){const p=[];for(let i=0;i<=8;i++){const a=(i/8-.5)*2.5;p.push([Math.cos(a)*21-9,Math.sin(a)*29,0]);}d3Chain(h,gold,p,3);d3Bone(h,'#f5e7c2',p[0],p[8],.5);d3O(h,dark,12,0,0,4,6,4);}
 else{const l=weapon==='greatsword'?54:35,w=weapon==='greatsword'?7:4.2;d3P(h,'bevel',wood,0,0,0,2.6,10,2.6);d3O(h,gold,0,-6,0,3,3,3);d3O(h,gold,0,6,0,10,2.5,3);d3P(h,'gem',m,0,8+l*.48,0,w,l*.58,2.6);d3P(h,'gem','#8fb4b9',0,8+l*.48,2,w*.48,l*.45,1);if(weapon==='shield'||weapon==='sword'){d3O(off,wood,0,0,4,11,15,3);d3O(off,steelShield(),0,0,6,9.6,13.4,2.9);d3P(off,'gem',dark,0,0,9,7,11,1.6);d3P(off,'gem',gold,0,0,11,3.5,5.5,2);}}
}
function steelShield(){return '#d6c29a';}
const D3_SPECIES=[['Mossling','Moss Beetle','Walking Sapling','Capling','Bramble Hound','Root Crawler'],['Emberling','Ash Imp','Slag Beetle','Soot Wisp','Furnace Hound','Obsidian Crawler'],['Shade','Bone Thrall','Grave Moth','Bone Scarab','Shroudling','Grave Crawler'],['Riftling','Shard Crawler','Astral Jelly','Star Moth','Void Hound','Rift Wisp']];
const D3_BOSSES=[['Root Sentinel','Bramble Warden','The Elder Grove'],['Cinder Guard','Ash Knight','The Magma Heart'],['Crypt Keeper','Spectral Knight','The Pale Sovereign'],['Rift Watcher','Star Eater','The Unmade']];
function d3Moss(g,l,v){
 const bark='#725039',wood='#b58a54',green='#558447',moss='#83ac56',lime='#bed477',deep='#354d38';
 if(v===0){d3O(g,deep,0,15,0,19,14,15);d3O(g,moss,0,21,0,19,14,15);for(let i=0;i<9;i++){let a=i*2.399;d3O(g,i%2?green:lime,Math.cos(a)*13,24+(i%3)*3,Math.sin(a)*10,7,5,7);}d3L(g,lime,-4,39,0,6,11,.8,-.3);d3L(g,'#dce392',4,42,-2,5,9,-.7,-.4);d3Face(g,20,14,4.6,5.1,6.6,{iris:'#416442',cheek:'#d6bc7a'});for(const s of [-1,1]){d3O(g,bark,s*10,3,3,5.2,3.4,7.5);d3O(g,green,s*17,12,1,4.5,5,4.5);}}
 else if(v===1){d3O(g,deep,0,12,0,16.8,11,22);d3O(g,moss,0,19,-4,18,10,19);d3O(g,green,0,16,17,11,9,10);d3O(g,deep,0,22,-3,1.2,7.3,16);for(const s of [-1,1]){for(let i=0;i<3;i++)d3Leg(g,l,bark,s*12,10,-12+i*12,s*11,4,2.7,'#bda36b');for(let i=0;i<3;i++)d3O(g,lime,s*(7+i*2),25-(i===2?2:0),-11+i*9,3,1.5,4);d3Chain(g,wood,[[s*6,23,18],[s*11,32,22],[s*15,36,20]],2);d3L(g,lime,s*13,33,20,3.4,6,s*-.6);}d3Face(g,18,25,3.5,3.5,5.8,{white:'#e5edb1',iris:deep});}
 else if(v===2){d3P(g,'taper',bark,0,22,0,12,37,10);d3O(g,wood,0,33,5,10,15,8);for(let i=0;i<4;i++)d3O(g,deep,0,12+i*7,9,.75,3,1);d3Face(g,33,12.5,3.7,4.2,4.7,{white:'#f4e8b4',iris:deep});for(const s of [-1,1]){d3Leg(g,l,bark,s*6,12,0,s*8,6,4,wood);const a=d3Body(g);a.position.set(s*9,24,0);d3Chain(a,bark,[[0,0,0],[s*10,-2,2],[s*14,7,4]],3.2);d3L(a,moss,s*13,8,4,4,7,s*-.6);l.push(a);}for(let i=0;i<6;i++){let a=i*1.05;d3L(g,i%2?lime:green,Math.cos(a)*9,46+(i%3)*2,Math.sin(a)*7,6.1,11,-Math.cos(a)*.7,-Math.sin(a)*.65);}}
 else if(v===3){d3O(g,'#d4b28a',0,13,0,11,14,9);d3O(g,'#e8cba0',0,21,0,13,3.3,13);d3P(g,'cap','#b54f63',0,25,0,23,13,21,-.08);d3P(g,'cap','#d77c75',-2,27,-2,17,12,15,-.08);for(let i=0;i<10;i++){let a=i*2.399,r=6+i%3*5;d3O(g,'#f5dfb9',Math.cos(a)*r,36-r*.31,Math.sin(a)*r,2.8+i%2,1.4,2.5+i%2);}d3Face(g,15,9.5,3.7,4.4,4.6,{iris:'#753a53',cheek:'#db887d'});for(const s of [-1,1]){d3O(g,'#bd9473',s*8,3,4,5.5,3,6);d3O(g,'#e8cba0',s*10,12,0,4,6,3,s*.35);}}
 else if(v===4){d3O(g,bark,0,17,-6,12,12,20);for(let i=0;i<5;i++)d3L(g,i%2?moss:green,0,27,-15+i*6,9,10,i%2?.4:-.4,1);d3O(g,deep,0,22,15,12,12,11);d3O(g,wood,0,17,24,9,7,9);d3O(g,'#342b2c',0,20,31,5,3,3);for(const s of [-1,1]){d3L(g,green,s*9,34,14,5,10,s*-.5,-.3);d3Eye(g,s*5.8,24,24,3.3,2.1,'#dfecaa',deep,s*.4);d3O(g,deep,s*5.8,26,24.5,4,1.6,2.2,s*.35);for(let i=0;i<2;i++)d3Leg(g,l,bark,s*8,16,-16+i*25,s*5,3,3.6,wood);}d3Chain(g,bark,[[0,20,-23],[0,29,-31],[5,38,-36]],3.2);d3L(g,moss,5,40,-38,4.2,9,-.5);}
 else{for(let i=0;i<5;i++){const z=-24+i*11,y=8+Math.sin(i*.7)*6;d3O(g,bark,Math.sin(i*.8)*4,y,z,10.5,8.8,10);d3O(g,wood,Math.sin(i*.8)*4,y+5,z,8,4,8);d3L(g,i%2?lime:green,0,y+11,z,3.2,6,i%2?.6:-.6);for(const s of [-1,1])d3Leg(g,l,bark,s*7,y-1,z,s*8,1,2.4,wood);}d3O(g,deep,0,18,28,11,10,10);d3Face(g,20,36,3.7,3.2,4.7,{white:'#dbebbe',iris:'#39523a'});for(const s of [-1,1])d3H(g,wood,s*8,28,27,2.8,7,s*-.6);}
}
function d3Ember(g,l,v){
 const coal='#34313e',ash='#64505b',lava='#ff864b',hot='#ffe492',red='#c34f43',iron='#845b4e';
 if(v===0){d3P(g,'drop',red,0,20,0,16,22,14,.13);d3P(g,'drop',lava,0,21,5,12.5,17,10,-.17,true);d3P(g,'drop',hot,1,14,9,8,10,5,.19,true);d3H(g,lava,7,41,0,6,13,-.52,true);d3Face(g,18,14,4.2,5,5.6,{white:'#fff5d0',iris:'#663541',cheek:'#ffac63'});for(const s of [-1,1])d3O(g,coal,s*9,3,2,5.5,3,7);}
 else if(v===1){d3O(g,coal,0,15,0,10,11,9);d3O(g,ash,0,29,2,15,13,12);d3O(g,red,0,25,8,9,7,6);d3Face(g,29,12,4.2,3.5,6,{white:hot,iris:'#742f3d'},.31);for(const s of [-1,1]){d3H(g,iron,s*10,43,-1,4.8,11,s*-.46);d3L(g,red,s*12,34,0,4.4,8,s*-.95);d3Leg(g,l,coal,s*7,12,1,s*4,5,3.5,ash);let a=d3Body(g);a.position.set(s*9,17,0);d3Chain(a,ash,[[0,0,0],[s*8,-4,1],[s*9,-8,7]],3.7);d3Claw(a,hot,s*9,-8,7,.7);l.push(a);}d3Chain(g,red,[[0,9,-7],[8,9,-17],[10,17,-21]],2.8);d3P(g,'gem',lava,10,20,-22,4,6,3,0,true);}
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
function d3Boss(g,l,k,rank){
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
function d3Creature(kind,variant,rank=0,champion=false){
 const root=new THREE.Group(),large=rank>0;d3Shadow(root,large?104:55,large?76:39);
 const body=d3Body(root),limbs=[];variant=((variant%6)+6)%6;let height=48,motion='walk';
 if(large){height=d3Boss(body,limbs,kind,Number(rank));if(kind===3)motion=rank===2?'wing':'float';}
 else {([d3Moss,d3Ember,d3Crypt,d3Rift][kind])(body,limbs,variant);if(kind===2&&variant===2||kind===3&&variant===3)motion='wing';else if(kind===1&&variant===3||kind===2&&[0,4].includes(variant)||kind===3&&[0,2,5].includes(variant))motion='float';}
 if(champion){const crown=d3P(body,'torus','#e7bf73',0,height+6,0,13,13,13,0,true);crown.rotation.x=Math.PI/2;for(let i=0;i<3;i++)d3H(body,'#e7bf73',(i-1)*9,height+9,0,2,5,0,true);height+=12;}
 root.userData={body,limbs,large,kind,variant,height,motion};return root;
}
function d3Scenery(kind,o){
 const root=new THREE.Group(),g=d3Body(root),i=o.index%8,p=DELVE_3D_PALETTES[kind];d3Shadow(root,83,62);
 if(kind===0){const bark='#72543d',green='#43694d',leaf='#739b5f';
 if(i===0||i===4){d3Chain(g,bark,[[0,0,0],[-5,27,0],[2,52,0],[-5,82,0]],13);for(let j=0;j<5;j++){let a=j*1.257;d3Chain(g,bark,[[0,12,0],[Math.cos(a)*16,3,Math.sin(a)*16],[Math.cos(a)*29,1,Math.sin(a)*26]],5);d3Chain(g,bark,[[0,42,0],[Math.cos(a)*18,65,Math.sin(a)*19],[Math.cos(a)*29,78,Math.sin(a)*26]],6);d3O(g,j%2?leaf:green,Math.cos(a)*26,83+(j%2)*11,Math.sin(a)*21,24,18,22);d3O(g,'#92ae72',Math.cos(a)*22,98+(j%2)*10,Math.sin(a)*18,17,12,15);}d3O(g,leaf,-5,111,0,26,18,21);}
 else if(i===1||i===5){for(let j=0;j<5;j++){const a=j*2.399,r=7+j*4;d3Mushroom(g,Math.cos(a)*r,0,Math.sin(a)*r,.65+(j%3)*.43,i===1?'#ae5c64':'#bd8a52');}for(let j=0;j<8;j++){let a=j*2.399;d3L(g,leaf,Math.cos(a)*22,7,Math.sin(a)*21,4,9,-Math.cos(a)*.7);}}
 else if(i===2||i===6){for(let j=0;j<4;j++){let a=j*1.57;d3P(g,'rock','#6c7863',Math.cos(a)*16,9,Math.sin(a)*13,15,12,13,a*.2);d3O(g,green,Math.cos(a)*16,17,Math.sin(a)*13,12,4,10);}d3P(g,'rock','#969b77',0,37,0,16,34,13,.12);d3L(g,leaf,-11,31,9,5,18,.3);d3P(g,'gem','#d0dc89',0,46,12,3,8,2,0,true);}
 else{let a=d3P(g,'cyl',bark,0,9,0,11,62,11);a.rotation.z=Math.PI*.46;d3O(g,'#ba9765',29,9,0,3,9,9);for(let j=0;j<5;j++){d3O(g,green,-22+j*11,14,0,10,5,10);d3Mushroom(g,-22+j*10,1,11,.32+(j%3)*.16,'#db9c66');}}
 }else if(kind===1){const coal='#40343b',iron='#8d5e4d',copper='#c08e62',lava='#f69a4f';
 if(i===0||i===4){d3P(g,'bevel',coal,0,8,0,28,16,23);d3P(g,'bevel',iron,0,35,0,24,43,22);d3O(g,coal,0,31,18,16,17,6);d3O(g,lava,0,29,22,12,13,4,0,true);for(let j=0;j<4;j++)d3P(g,'bevel',coal,0,18+j*8,25,15,3.2,1.8);for(const s of [-1,1]){d3P(g,'cyl',coal,s*16,65,0,6.5,28,6.5);d3P(g,'bevel',copper,s*16,81,0,8,5,8);}}
 else if(i===1||i===5){for(let j=0;j<6;j++){let a=j*2.399;d3P(g,'rock',j%2?coal:iron,Math.cos(a)*18,9+j%3*6,Math.sin(a)*13,12,10+j%3*3,10);d3O(g,lava,Math.cos(a)*15,4,Math.sin(a)*15,8,2,7,0,true);}}
 else if(i===2||i===6){d3P(g,'bevel',coal,0,13,0,24,20,15);d3P(g,'bevel',iron,0,25,0,27,6,18);for(const s of [-1,1]){const a=d3P(g,'torus',copper,s*21,8,11,9,9,9);a.rotation.y=s*.08;d3O(g,coal,s*21,8,11,6,6,2);d3P(g,'rock',lava,s*11,34,0,12,9,10,0,true);}d3Bone(g,copper,[-23,17,0],[-46,12,1],3);}
 else{for(let j=0;j<5;j++){let a=j*2.399;d3P(g,'bevel',coal,Math.cos(a)*18,12+(j%3)*10,Math.sin(a)*16,9,24+j%3*20,9);d3P(g,'gem',iron,Math.cos(a)*18,24+(j%3)*20,Math.sin(a)*16,8,9,8);}}
 }else if(kind===2){const stone='#686579',old='#9a939f',shadow='#3d384e',bone='#d3c6af';
 if(i===0||i===4){d3P(g,'bevel',shadow,0,6,0,27,12,23);d3P(g,'bevel',stone,0,29,0,20,45,11);d3O(g,stone,0,52,0,20,16,11);d3O(g,shadow,0,45,9,14,14,3);d3Skull(g,0,47,12,.7,bone,'#a3d6c7');d3P(g,'gem','#c3b3df',0,66,0,5,8,4,0,true);}
 else if(i===1||i===5){d3P(g,'bevel',shadow,0,6,0,25,12,18);d3P(g,'bevel',old,0,15,0,23,10,16);d3Skull(g,0,20,2,.68,bone,'#8cc9c4');for(let j=0;j<4;j++){let a=j*1.57;d3P(g,'cyl',bone,Math.cos(a)*22,8,Math.sin(a)*17,2.5,15,2.5);d3P(g,'drop','#c7aafa',Math.cos(a)*22,18,Math.sin(a)*17,2.3,5,2.3,0,true);}}
 else if(i===2||i===6){d3Chain(g,shadow,[[0,0,0],[3,24,0],[-3,44,0],[4,67,0]],7);for(const s of [-1,1]){d3Chain(g,stone,[[0,32,0],[s*18,51,0],[s*29,47,2]],4);d3H(g,old,s*20,59,1,2.4,10,s*-.36);}}
 else{for(let j=0;j<5;j++){let a=j*2.399;d3P(g,'rock',stone,Math.cos(a)*21,6,Math.sin(a)*15,11,6,10);d3Bone(g,bone,[Math.cos(a)*20,9,Math.sin(a)*14],[Math.cos(a)*12,9,Math.sin(a)*7],2.1);}d3Skull(g,0,7,3,.6,bone,'#7a7c9e');}
 }else{const dark='#3c4866',stone='#6a8298',aqua='#89ddd7',pink='#b6a9da';
 if(i===0||i===4){for(let j=0;j<5;j++){let a=j*2.399;d3P(g,'gem',j%2?pink:aqua,Math.cos(a)*15,21+j%3*12,Math.sin(a)*12,9,25+j%3*9,8,(j-2)*.2,true);}d3P(g,'rock',dark,0,6,0,30,9,24);}
 else if(i===1||i===5){for(const s of [-1,1]){d3P(g,'bevel',dark,s*21,23,0,8,46,8);d3P(g,'gem',aqua,s*21,55,0,6,10,6,0,true);}const r=d3P(g,'torus',stone,0,37,0,22,22,22);d3P(g,'gem',pink,0,38,0,9,15,9,0,true);d3P(g,'bevel',dark,0,4,0,29,8,21);}
 else if(i===2||i===6){d3P(g,'bevel',dark,0,7,0,22,14,18);d3P(g,'bevel',stone,0,23,0,14,25,14);d3O(g,dark,0,41,0,12,12,12);d3O(g,aqua,0,41,0,8,8,8,0,true);for(let j=0;j<3;j++){const a=d3P(g,'torus',pink,0,41,0,18+j*4,18+j*4,18+j*4,0,true);a.rotation.set(j, j*.5,j*.7);}}
 else{for(let j=0;j<5;j++){let a=j*1.257;d3P(g,'rock',stone,Math.cos(a)*20,6,Math.sin(a)*17,10,6,9);d3P(g,'gem',j%2?pink:aqua,Math.cos(a)*20,15,Math.sin(a)*17,4,7,4,.1,true);}d3Star(g,aqua,0,6,0,8,1);}
 }
 root.scale.setScalar(o.s*(i===1?.85:1));root.rotation.y=(o.index*1.7+o.x*.003)%6.28;return root;
}
function d3Decal(k,o){const root=new THREE.Group(),p=DELVE_3D_PALETTES[k];for(let i=0;i<5;i++){const a=i*2.399+o.angle,r=7+i*3,x=Math.cos(a)*r,z=Math.sin(a)*r;if(k===0){d3L(root,i%2?'#77975e':'#43694d',x,4,z,2.5,5.5,Math.sin(a)*.8);if(i===2)d3Mushroom(root,x,0,z,.23,'#b6765d');}else if(k===3)d3P(root,'gem',i%2?p.trim:p.accent,x,4,z,3,5,3,a*.15,i%2===0);else d3P(root,'rock',i%2?p.stone:p.trim,x,2,z,5,2.5,4);}return root;}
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
 const root=copy(source);root.userData={...source.userData};for(const key of ['body','cloak','weapons','offhand'])if(source.userData[key])root.userData[key]=map.get(source.userData[key]);for(const key of ['limbs','arms','legs'])if(source.userData[key])root.userData[key]=source.userData[key].map(o=>map.get(o));return root;}
function d3CachedCreature(k,v,r,c){const key='mob:'+k+':'+v+':'+r+':'+c,d=delve3D;if(!d.models.has(key)){const model=d3Creature(k,v,r,c);d3Batch(model);d.models.set(key,model);}return d3CloneModel(d.models.get(key));}
function d3CachedScenery(k,o){const key='prop:'+k+':'+o.index%8,d=delve3D;if(!d.models.has(key)){const model=d3Scenery(k,{index:o.index%8,s:1,x:0});d3Batch(model);d.models.set(key,model);}const model=d3CloneModel(d.models.get(key));model.scale.setScalar(o.s*(o.index%8===1?.85:1));model.rotation.y=(o.index*1.7+o.x*.003)%6.28;return model;}
