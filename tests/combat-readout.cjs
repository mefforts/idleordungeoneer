// The camera scales the world while the touch rail and labels stay at CSS size.
// Test the same group of incoming, returned and ordinary hits on either side.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const world={};
vm.createContext(world);
const reports=vm.runInContext(fs.readFileSync('src/combat-3d.js','utf8')+`
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),records=[];
let quiet=false;
const canvas={clientWidth:390},data={hudLayout:{}},reducedMotion=()=>quiet;
const ctx={save(){},restore(){},measureText(t){return {width:t.length*parseFloat(this.font.slice(4))*.62};},strokeText(){},
 fillText(text,x,y){records.push({text,color:this.fillStyle,x,y});}};
const player={x:0,y:0},game={player,camX:0,camY:0,viewWidth:260,viewHeight:552,floaters:[]};
const enemy={rad:14},source={x:13,y:-46,r:12,enemy};
delve3D={facePosition:{x:-6,y:-71,r:16},actorMap:new Map(),actorFaces:[source],
 healthLayout:new Map([[enemy,{x:22,y:-72,half:13,tag:0,source}]])};
function place(width,height,zoom,side,still){
 quiet=still;canvas.clientWidth=width;game.viewWidth=width/zoom;game.viewHeight=height/zoom;data.hudLayout.side=side;
 const returned={x:13,y:-29,text:'✦ 22',life:.8};
 d3MarkDamage(returned,enemy,false,true);
 game.floaters=[{x:0,y:-90,text:'Parried',life:.8,impact:{parry:true,head:95}},
  {x:0,y:-31,text:'-12',life:.8,impact:{incoming:true,head:41}},returned];
 const field=d3DamagePlaces(),blocked=field.reserved.slice();
 const point=d3ShieldPlace(field,{source:enemy},13,-33,.2,30*field.unit);
 const boxes=field.reserved.length-1;
 records.length=0;for(const o of game.floaters)d3DrawDamage(field,o);
 const initial=records.splice(0);
 for(const o of game.floaters){o.y-=8;o.life-=.25;d3DrawDamage(field,o);}
 const snapshot={initial,point,rest:records.slice(),areas:field.reserved.slice(boxes,boxes+4),blocked};
 game.floaters=[];if(d3DamagePlaces()!==null)throw Error('Idle allocations');
 return snapshot;
}
place`,world);
const overlap=(a,b)=>Math.abs(a.x-b.x)<a.half+b.half&&Math.abs(a.y-b.y)<a.h+b.h;
let count=0;
for(const side of ['left','right'])for(const quiet of [false,true]){
 for(const [w,h,z] of [[320,568,1.25],[390,844,1.8],[430,932,1.54],[1024,768,1],[844,390,1.42]]){
  const {initial,rest,areas,blocked}=reports(w,h,z,side,quiet);
  assert.equal(initial.length,3);assert.equal(initial[1].text,'−12');assert.equal(initial[1].color,'#ff9079');
  assert.equal(initial[2].color,'#96fff1');assert.equal(initial[0].color,initial[2].color);
  assert.equal(areas.length,4);
  for(let i=0;i<areas.length;i++){
   const box=areas[i];
   for(const other of [...blocked,...areas.slice(0,i)])assert(!overlap(box,other),JSON.stringify({w,h,z,side,i,box,other}));
   if(i===0)continue;
   assert.equal(initial[i-1].x,rest[i-1].x);
   if(quiet)assert.equal(initial[i-1].y,rest[i-1].y);
   else assert(rest[i-1].y<initial[i-1].y);
  }
  count++;
 }
}
console.log(count,'combat layouts with both HUD hands and reduced motion passed.');
