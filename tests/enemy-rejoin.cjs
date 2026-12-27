const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const read=key=>fs.readFileSync(path.join(__dirname,'../src',key+'.js'),'utf8');
const game={viewWidth:490,viewHeight:1060.41,totems:[],themedEvents:[]};
const env={game,data:{hudLayout:{side:'right'}},Math,MECHANIC_RULES:{palette:{}},BALANCE_CONFIG:{combat:{}},
 zoneNumber:()=>0,zoneStage:()=>3,zoneVisualBand:()=>2,biomeIndex:()=>0,liveThemedLink:()=>true,
 rng(x,y,seed=0){const n=Math.sin(x*127.1+y*311.7+seed*71.7)*43758.5453;return n-Math.floor(n);}};
vm.runInNewContext(['environments','environment-composition','encounters','combat-expansion',
 'encounter-damage','elite-behaviors','enemy-positioning'].map(read).join('\n'),env);
// Reproduce final-enemy pursuit at two recorded positions twenty seconds apart. This ritual-raised Sapling hit the
// same side of a pillar each time even after the hero moved 1,000 units.
const scenes=[
 [-433.648149,-7118.537074,-441.926,-7108.501,-494.94032,-6896.85426],
 [-508.330299,-6111.262183,-509.88,-6137.174,-480.12254,-5882.99847]
];
function setup([x,y,cx,cy,gx,gy]){
 const e={x:-384.99864527,y:-4012.11257837,rad:19.693913,hp:348.47,speed:89.891,elite:true,champion:true,
  enemyPosition:{serial:4,role:'guard',angle:1.44784435,nextPlanAt:0,support:null,goal:{x:gx,y:gy}}};
 Object.assign(game,{phase:4,phaseKills:33,phaseTarget:34,frame:1169.36,camX:cx,camY:cy,player:{x,y},enemies:[e],themedEvents:[]});
 return e;
}
const step=89.891*.55/30,dist=e=>Math.hypot(e.x-game.player.x,e.y-game.player.y);
const advance=e=>env.enemyPositionStep(e,(game.player.x-e.x)*step/dist(e),(game.player.y-e.y)*step/dist(e),step);
const original=env.clearEnemyStep;
const progress=[];
for(const scene of scenes){
 const e=setup(scene),start=dist(e);
 env.clearEnemyStep=(actor,move)=>original(actor,move);
 for(let i=0;i<30;i++){
  const move=advance(e);assert.equal(Math.hypot(move.x,move.y),0);game.frame+=.55/30;
 }
 env.clearEnemyStep=original;
 const moving=setup(scene);let n=0;
 while(n<2000&&dist(moving)>300){
  const move=advance(moving);
  assert.ok(Math.hypot(move.x,move.y)<=step+1e-9,'ordinary step budget');
  for(let j=1;j<=5;j++)assert.ok(env.encounterClear(moving.x+move.x*j/5,moving.y+13+move.y*j/5,12),'terrain stays solid');
  moving.x+=move.x;moving.y+=move.y;game.frame+=.55/30;n++;
 }
 assert.ok(dist(moving)<=300);
 progress.push({steps:n,closer:Math.round(start-dist(moving))});
}
// Intervention is for distant pursuit only. At the support boundary, the
// first direct step and both failed axis slides still produce no movement.
const e=setup(scenes[0]),move=env.enemyStepToward(e,e.enemyPosition.goal,step);
const length=v=>Math.hypot(v.x,v.y);
game.player={x:e.x,y:e.y-440};
assert.equal(length(original(e,move,true)),0);
game.player.y-=1;
const side=original(e,move,true);
assert.ok(length(side)>0&&side.x*move.x+side.y*move.y>0);
assert.equal(length(original(e,move)),0);
const valid={x:1,y:1};assert.equal(original(e,valid,true),valid);
for(const state of [{phaseKills:32},{phase:3,phaseTarget:4,phaseKills:3},{phase:5,phaseTarget:0,phaseKills:0}]){
 const actor=setup(scenes[0]);Object.assign(game,state);assert.equal(length(advance(actor)),0);
}
const group=setup(scenes[0]);game.enemies.push({x:0,y:0,hp:15,summoned:true});
assert.equal(length(advance(group)),0);
const summon=setup(scenes[0]);summon.summoned=true;assert.equal(length(advance(summon)),0);
const paired=setup(scenes[0]);
game.themedEvents=[{owner:paired,partner:{}}];
assert.equal(length(advance(paired)),0);
const retreat=setup(scenes[0]);retreat.healingRetreat={totem:retreat.enemyPosition.goal};
assert.equal(length(advance(retreat)),0);
for(const change of [{charge:true},{stagger:1},{elite:false,champion:false},{boss:true}]){
 const actor=Object.assign(setup(scenes[0]),change),v=env.enemyPositionStep(actor,move.x,move.y,step);
 assert.equal(v.x,move.x);assert.equal(v.y,move.y);
}
console.log('Pillar recovery, speed, solid terrain, local combat, pair and retreat exclusions passed',progress);
