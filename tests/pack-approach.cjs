// Real pursuit functions, deterministic fixed-step traces. No browser or GPU.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const source=f=>fs.readFileSync(path.join(__dirname,'../src',f+'.js'),'utf8');
const game={player:{x:0,y:0},enemies:[],eliteRecruits:new Map(),themedEvents:[]};
const env={game,clamp:(n,a,b)=>Math.min(b,Math.max(a,n)),liveThemedLink:t=>!!t.active};
const segment=source('dungeoneering').match(/function segmentDistance\([^]*?\n}/)[0];
vm.runInNewContext('Math.random=()=>{throw Error("unexpected RNG")};\n'+segment+'\n'+source('player-hitbox')+'\n'+source('enemy-positioning'),env);
const create=(overrides={})=>({x:0,y:-160,rad:14,hp:20,speed:70,...overrides});
const {packApproachGrid:grid,packPursuer:ordinary,packApproachStep:move,playerCircleContains:contact}=env;
const unit=create();
game.enemies=[unit];assert.equal(grid(),null);
assert(ordinary(unit));
for(const key of ['boss','bossElite','elite','champion','uncommon','totem','cast','charge','eliteTask','healingRetreat','summoned','stagger']){
 assert(!ordinary(create({[key]:1})),key);
}
for(const key of ['hp','speed'])assert(!ordinary(create({[key]:0})));
game.eliteRecruits.set(unit,{});assert(!ordinary(unit));game.eliteRecruits.clear();
const partner=create(),third=create(),pair={active:true,owner:unit,partner};
game.enemies=[unit,partner,third];
for(const mode of ['event','cast']){
 game.themedEvents=mode==='event'?[pair]:[];unit.cast=mode==='cast'?{themed:pair}:null;
 const g=grid();assert.deepEqual([...g.indices.keys()],[third]);
 for(const actor of game.enemies){const q=move(actor,0,1,1,g);assert(q.x===0&&q.y===1);}
}
game.themedEvents=[];
function trace(count,steps,reverse=false){
 const actors=game.enemies=Array.from({length:count},()=>create());
 const order=reverse?[...actors].reverse():actors;
 let hit=0,first=0,closest=Infinity;
 for(let i=0;i<steps;i++){
  const g=grid();let overlap=Infinity;
  for(const e of order){
   const length=Math.hypot(e.x,e.y)||1,step=e.speed/60;
   const q=move(e,-e.x/length*step,-e.y/length*step,step,g);
   assert(Math.hypot(q.x,q.y)<=step+1e-8,'invalid step or speed boost');
   e.x+=q.x;e.y+=q.y;
  }
  if(i===steps-1){
   for(const e of actors)for(const o of actors)if(o!==e)overlap=Math.min(overlap,Math.hypot(e.x-o.x,e.y-o.y));
   closest=overlap;
  }
  hit=actors.filter(e=>contact(e.x,e.y,e.rad+5)).length;
  if(hit&&!first)first=i+1;
 }
 return {first,hit,closest,positions:actors.map(e=>[e.x,e.y])};
}
const group=trace(12,260);
assert.deepEqual(group,trace(12,260,true),'step order changed the result');
const {first,hit,closest}=group;
console.log({first,hit,closest});
assert(first>0&&first<140&&hit>=2,'pack failed to close on hero');
assert(closest>14,'silhouettes stacked at the anchor');
assert(trace(2,220).hit===2,'both pursuers must remain dangerous');
trace(192,10);
