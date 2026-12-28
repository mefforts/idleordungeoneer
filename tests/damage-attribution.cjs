// Follow living targets through a crossing pack, camera scales and a moving
// guard marker. A hit never transfers to a replacement with matching stats.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const walk=vm.runInNewContext(fs.readFileSync('src/combat-3d.js','utf8')+`
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const canvas={clientWidth:390},data={hudLayout:{}};
const hero={x:-70,y:44},game={player:hero,camX:0,camY:0,viewWidth:260,viewHeight:552,floaters:[]};
const model={userData:{height:43},scale:{y:1}};
let output,still,stem;
const reducedMotion=()=>still;
const ctx={
 save(){},restore(){},beginPath(){},moveTo(x,y){stem={x,y};},lineTo(){},stroke(){},strokeText(){},
 measureText(text){return {width:text.length*parseFloat(this.font.slice(4))*.62};},
 fillText(text,x,y){output={text,x,y,alpha:this.globalAlpha,color:this.fillStyle,stem};}
};
function record(o,field){
 output=stem=null;
 const before=field.reserved.length;
 d3DrawDamage(field,o);
 const box=field.reserved[before];
 const blocked=box&&field.reserved.slice(0,before).filter(q=>
  Math.abs(q.x-box.x)<q.half+box.half&&Math.abs(q.y-box.y)<q.h+box.h);
 return {...output,blocks:blocked?blocked.map(q=>q.weight):[]};
}
function walk(width,height,zoom,side,quiet,fps,mode){
 still=quiet;canvas.clientWidth=width;data.hudLayout.side=side;
 game.viewWidth=width/zoom;game.viewHeight=height/zoom;
 const dir=side==='left'?-1:1;
 hero.x=-dir*69;
 const e={rad:14,hp:86,maxHp:100},other={...e,hp:100};
 const rows=[],cache=new WeakMap();
 delve3D={facePosition:{x:-dir*71,y:-29,r:16},actorMap:new Map([[e,model],[other,model]])};
 let o,last;
 for(let i=0;i<.79*fps;i++){
  const age=i/fps,s=mode==='still'?0:age;
  e.x=(59-111*s)*dir;e.y=17+81*s;
  const source={x:e.x,y:e.y-28,r:10,enemy:e,hp:86,maxHp:100};
  const faces=[{x:(76-40*s)*dir,y:-67+s*75,r:14,enemy:other,hp:100,maxHp:100},
   {x:(29+35*s)*dir,y:-114+139*s,r:16,enemy:{},hp:100,maxHp:100},
   {x:(96+23*s)*dir,y:-135+135*s,r:15,enemy:{},hp:100,maxHp:100}];
  if(!i){
   o={x:e.x,y:e.y-15,text:'14',life:.8};
   d3MarkDamage(o,e,false);game.floaters=[o];
   if(mode==='burst')for(let n=0;n<12;n++){
    const extra={x:o.x,y:o.y,text:String(10+n),life:o.life};
    d3MarkDamage(extra,e,false);game.floaters.push(extra);
   }
  }
  // A replacement with the same shape, maximum HP and damage must never
  // acquire the receipt of the departed actor.
  const gone=mode==='remove'&&age>=.25;
  if(gone)faces[0].hp=86;
  delve3D.actorFaces=gone?faces:[source,...faces];
  delve3D.healthLayout=d3HealthLayout(delve3D.actorFaces,delve3D.facePosition,cache);
  const bar=delve3D.healthLayout.get(e);
  o.y=2-32*age;o.life=.8-age;
  if(mode==='delayed'&&age<.2)continue;
  const field=d3DamagePlaces(),unit=field.unit;
  if(mode==='hud'||mode==='burst'&&age>.18)field.reserved.push({x:35*dir,y:-40,half:11,h:8,weight:360,hud:true});
  if(mode==='shield')d3ShieldPlace(field,{source:e},e.x,e.y-26,-Math.PI/2,30*unit);
  const mark=record(o,field);
  const distance=q=>Math.hypot(q.x-mark.x,q.y-mark.y)/unit;
  rows.push({...mark,age,bar:bar?distance(bar):null,other:Math.min(...faces.map(distance)),
   shift:last?distance(last):0,drift:Math.abs(mark.x-source.x)/unit});
  last=mark;
  if(mode==='burst')for(const extra of game.floaters.slice(1)){
   extra.y=o.y;extra.life=o.life;
   const point=record(extra,field);
   if(!Number.isFinite(point.x+point.y))throw Error('Invalid burst layout');
  }
  if(o.x!==59*dir||o.y!==2-32*age||e.hp!==86||o.life!==.8-age)throw Error('A draw changed simulation data');
  if(o.impact.position===e||Object.values(o.impact).includes(e)||Object.values(o.impact.position).includes(e))throw Error('Reference retained');
 }
 return rows;
}
walk`);
function run(walk,assert,log){
 let count=0,maxOffset=0,peakStep=0;
 for(const side of ['left','right'])for(const still of [false,true])for(const fps of [25,60,120]){
  for(const [width,height,zoom] of [[320,568,1.25],[390,844,1.8],[430,932,1.54],[844,390,1.42],[1024,768,1]]){
   const samples=walk(width,height,zoom,side,still,fps,'pack');
   for(const q of samples){
    if(q.alpha<.5)continue;
    const details=JSON.stringify({width,side,fps,still,q});
    assert(q.bar<q.other&&q.bar<48,details);
    assert(!q.blocks.length,details);
    assert(q.shift*fps<310,details);
    maxOffset=Math.max(maxOffset,q.bar);peakStep=Math.max(peakStep,q.shift);
   }
   count++;
  }
 }
 const lane=(mode,quiet=false)=>walk(390,844,1.8,'right',quiet,60,mode);
 const fixed=lane('still',true);
 assert(fixed.every(q=>q.x===fixed[0].x&&q.y===fixed[0].y));
 const delayed=lane('delayed');
 assert(delayed[0].age===.2&&delayed[0].drift<1);
 const removed=lane('remove').filter(q=>q.age>=.25);
 assert(removed.every(q=>q.x===removed[0].x&&q.y===removed[0].y));
 assert(removed[0].alpha===1&&removed.at(-1).alpha===0);
 for(const side of ['left','right']){
  const hud=walk(390,844,1.8,side,false,60,'hud');
  assert(!hud.some(q=>q.alpha>.5&&q.blocks.includes(360)));
  const burst=walk(390,844,1.8,side,false,60,'burst');
  assert(!burst.some(q=>q.alpha>.5&&q.blocks.includes(360)));
 }
 const shield=lane('shield').filter(q=>q.alpha>.5);
 assert(shield.some(q=>q.stem));
 assert(!shield.some(q=>q.blocks.includes(240)||q.blocks.includes(150)));
 log({count,maxOffset,peakStep});
}
run(walk,assert,console.log);
