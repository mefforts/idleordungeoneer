const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const read=key=>fs.readFileSync(path.join(__dirname,'../src',key+'.js'),'utf8');
const game={enemies:[],totems:[],themedEvents:[]},data={hudLayout:{side:'right'}};
let zone=0,stage=1,band=1,reads=0;
const env={game,data,Math,MECHANIC_RULES:{palette:{}},BALANCE_CONFIG:{combat:{}},
  zoneNumber:()=>zone,zoneStage:()=>stage,zoneVisualBand:()=>band,biomeIndex:()=>zone%4,
  rng(x,y,seed=0){const n=Math.sin(x*127.1+y*311.7+seed*71.7)*43758.5453;return n-Math.floor(n);}};
vm.runInNewContext(['environments','environment-composition','encounters','combat-expansion',
 'encounter-damage','elite-behaviors','enemy-positioning'].map(read).join('\n'),env);
const world=env.worldScenery;
env.worldScenery=(...args)=>{reads++;return world(...args);};
let points=0,blocked=0,routes=0,closed=0,seed=42;
const random=()=>((seed=seed*16807%2147483647)/2147483647);
for(zone of [0,1,2,3,12,37,98,315])for(band of [1,2,3]){
 stage=band*2-1;
 const clear=env.enemyPlanClearance();
 function point(x,y,r){
  const direct=env.encounterClear(x,y,r);
  assert.equal(clear(x,y,r),direct,[zone,band,x,y,r].join(' '));
  points++;if(!direct)blocked++;
 }
 // Check tile corners from both sides including the origin and negative cells.
 for(const x of [-1040,-260,0,260,2080])for(const y of [-780,0,260])for(const offset of [-1e-6,0,1e-6])point(x+offset,y-offset,12);
 // Check strict ellipse boundaries, including objects authored into landmark sites.
 for(const o of world(zone%4,0,0,1000,1000)){
  if(o.decal)continue;
  const d=env.environmentProp(o.kind,o.index);if(!d.rx)continue;
  const r=12+random()*5;
  for(const offset of [-1e-6,0,1e-6])point(o.x+d.rx*o.s+r+offset,o.y-4*o.s,r);
 }
 for(let i=0;i<32;i++){
  const a={x:random()*16000-8000,y:random()*16000-8000},distance=[0,21.99,22.01,260,500,900,3107,7975][i%8],angle=random()*Math.PI*2;
  const b={x:a.x+Math.cos(angle)*distance,y:a.y+Math.sin(angle)*distance},r=[12,13.8,18,22][i%4];
  const direct=env.eliteRouteClear(a,b,r);
  assert.equal(env.eliteRouteClear(a,b,r,clear),direct,[zone,band,i].join(' '));
  routes++;if(!direct)closed++;
 }
}
assert.ok(blocked>0&&blocked<points&&closed>0&&closed<routes);
// Each plan owns its data. A traversal beyond 64 tiles evicts the oldest entry.
const old=env.enemyPlanClearance();reads=0;
for(let i=0;i<65;i++)old(i*260,0,12);
assert.equal(reads,65);old(64*260+1,1,12);assert.equal(reads,65);
old(1,1,12);assert.equal(reads,66);
env.enemyPlanClearance()(1,1,12);assert.equal(reads,67);
// Recorded Wave 5: a guard 3,107 units from the player behind a pillar.
// Compare the chosen destination, movement and retry clock with direct queries.
zone=0;band=2;stage=3;
const cached=env.enemyPlanClearance;
function replay(useCache){
 env.enemyPlanClearance=useCache?cached:()=>env.encounterClear;
 Object.assign(game,{frame:1169.36,viewWidth:490,viewHeight:1060.41,camX:-441.926,camY:-7108.501,player:{x:-433.648,y:-7118.537}});
 const e={x:-384.99864527,y:-4012.11257837,rad:19.693913,hp:348.47,speed:89.891,elite:true,champion:true,
  enemyPosition:{serial:4,role:'guard',angle:1.44784435,nextPlanAt:0,support:null,goal:{x:-494.94,y:-6896.85}}};
 game.enemies=[e];reads=0;
 const positions=[];
 for(let i=0;i<5;i++){
  const step=e.speed*.55/30,move=env.enemyPositionStep(e,0,-step,step);
  e.x+=move.x;e.y+=move.y;game.frame+=.55/30;
  positions.push([e.x,e.y,e.enemyPosition.goal,e.enemyPosition.nextPlanAt]);
 }
 return {positions,reads};
}
const before=replay(false),after=replay(true);
assert.deepEqual(after.positions,before.positions);
assert.ok(after.reads<before.reads/3,JSON.stringify({before:before.reads,after:after.reads}));
console.log({points,blocked,routes,closed,directReads:before.reads,cachedReads:after.reads});
