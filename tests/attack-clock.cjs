const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const src=fs.readFileSync(path.join(__dirname,'../src/dungeoneering.js'),'utf8');
const {WEAPON_TYPES}=require('../src/game-data.json'),{equipment}=require('../src/balance-config.json');
const game={},state={game,clamp:(v,a,b)=>Math.max(a,Math.min(v,b)),attackCooldown:()=>interval,attack:()=>{if(!inReach)return false;hits++;return true;}};
let interval,hits,inReach;
const fn=name=>src.match(new RegExp('function '+name+'\\([^]*?\\n}'))[0];
vm.runInNewContext(fn('tickAttackClock')+'\n'+fn('activeFrameSeconds'),state);
assert.match(fn('tickCombat'),/tickAmmunition\(dt\);\s*tickAttackClock\(dt\)/);
const tick=state.tickAttackClock;
function reset(id='sword',rank=0){
 interval=WEAPON_TYPES[id].cooldown/(1+equipment.speedPerRank*rank);
 game.attackTimer=interval;hits=0;inReach=true;
}
function near(actual,want,where){assert.ok(Math.abs(actual-want)<1e-7,where+' expected '+want+' got '+actual);}
function lane(id,rank,hz,rate){
 reset(id,rank);
 let elapsed=0,previous=1000;
 for(let i=0;i<Math.ceil((hz||60)*120);i++){
  const now=previous+(hz?1000/hz:[16.67,17,39,110,8,15,21,10,32,16.6][i%10]);
  const dt=state.activeFrameSeconds(now,previous,false,true,null);previous=now;
  // Same cap and substeps as the foreground combat clock.
  let left=dt*(rate||[.125,.25,.5,.55,1,1,1,2,1,.5][i%10]);
  while(left>0){
   const step=Math.min(.09,left);tick(step);elapsed+=step;left-=step;
  }
 }
 const label=[id,rank,hz||'jitter',rate||'mixed'].join(' ');
 assert.equal(hits,Math.floor((elapsed+1e-9)/interval),label);
 near((hits+1)*interval-game.attackTimer,elapsed,label);
 return hits;
}
let trials=0;
for(const id of ['sword','shield'])for(const hz of [4,15,24,25,30,45,59.94,60,90,120,144,240,0]){
 for(const rate of [.5,.55,1,0]){
  const base=lane(id,0,hz,rate),faster=lane(id,1,hz,rate);
  assert.ok(faster>=base);if(hz>=25)assert.ok(faster>base,id+" "+hz+" Hz at "+rate+"×");
  trials+=2;
 }
}
// At high game speed the clock is still invoked once per combat substep.
for(const rate of [3,60]){lane('sword',1,25,rate);trials++;}
// Unavailable targets or ammo never shorten the first full cooldown.
reset();inReach=false;
for(let i=0;i<1000;i++)tick(.09);
assert.equal(hits,0);assert.equal(game.attackTimer,0);
inReach=true;tick(0);assert.equal(hits,0);tick(.04);
assert.equal(hits,1);near(game.attackTimer,interval,'return after gap');
for(let i=0;i<21;i++)tick(.04);
assert.equal(hits,1);tick(.04);assert.equal(hits,2);
// A failed attack on the crossing frame discards the fractional credit.
game.attackTimer=.001;inReach=false;tick(.09);assert.equal(game.attackTimer,0);
inReach=true;tick(.02);near(game.attackTimer,interval,'failed attack');
game.attackTimer=-500;tick(.02);near(game.attackTimer,interval,'legacy overdue timer');
console.log(trials+' sword/shield cadence trials, 4–240 Hz, variable time rates, missed targets, no banked attacks passed');
