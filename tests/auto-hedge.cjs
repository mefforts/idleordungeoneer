// Regression for steering across offset Walking Hedge openings. Use the
// game's own swept contact test, planner, dash and moving fronts. The arena
// contains only the hedge and a fixed engagement target. No gear bonuses.
const fs=require('node:fs'),assert=require('node:assert/strict'),{parse}=require('acorn');
const read=name=>fs.readFileSync('src/'+name+'.js','utf8');
function select(name,...functions){
 const body=read(name);
 const selected=parse(body,{ecmaVersion:'latest'}).body.filter(n=>n.type==='FunctionDeclaration'&&functions.includes(n.id.name));
 assert.equal(selected.length,functions.length,name);
 return selected.map(n=>body.slice(n.start,n.end)).join('\n');
}
function scene(){
 const p=game.player;
 function start(horizontal,offset=0,cooldown=0){
  Object.assign(p,{x:0,y:0,dashTime:0,dashCooldown:cooldown,dashGuard:0,invuln:0,dashSerial:0,hp:120,maxHp:120});
  const e={type:'walkingHedge',owner:{},arena:{top:-700,bottom:700,left:-700,right:700},serial:horizontal?0:1,age:0,playerHits:new Map()};
  assert.ok(setupWalkingHedge(e));
  Object.assign(game,{themedEvents:[e],camX:0,camY:0,viewWidth:490,viewHeight:640});
  if(horizontal)p.x=offset;else p.y=offset;
  return e;
 }
 const count=(horizontal,offset,cooldown,fps,blocked=false)=>{
  const e=start(horizontal,offset,cooldown),goal={x:p.x+(horizontal?0:68),y:p.y+(horizontal?68:0),range:68};
  const dt=.55/fps,collide=q=>{if(blocked)q[horizontal?'x':'y']=offset;};
  let dir,until=0,hits=0;
  for(;e.age<6;){
   p.dashCooldown=Math.max(0,p.dashCooldown-dt);p.dashGuard=Math.max(0,p.dashGuard-dt);
   if(e.age>=until&&p.dashTime<=0){
    const fields=Array.from({length:9},(_,i)=>autoBattleThreats(i*.08));
    const choice=autoBattlePlan({start:{x:p.x,y:p.y},speed:playerMoveSpeed(),goal:autoBattleRefugeGoal()||goal,
     previous:dir,fields,bodyRisk:()=>0,collide,canDash:!p.dashCooldown,profile:AUTO_BATTLE_PROFILES.balanced});
    dir=choice.dir;until=e.age+.12;
    if(choice.dash){p.vx=dir.x;p.vy=dir.y;dash();}
   }
   const old=walkingHedgeFields(e),from={x:p.x,y:p.y};
   const distance=dt*(p.dashTime>0?650:playerMoveSpeed());
   p.x+=distance*dir.x;p.y+=distance*dir.y;collide(p);
   p.dashTime-=dt;e.age+=dt;
   for(const f of walkingHedgeFields(e)){
    if(e.playerHits.has(f.key)||!movingGateContains(p,from,old[f.waveIndex],f))continue;
    if(p.dashGuard<=0)hits++;
    e.playerHits.set(f.key,Infinity);
   }
  }
  return {hits,dashes:p.dashSerial};
 };
 return {start,count,goal:autoBattleRefugeGoal,p,game};
}
const prelude=`
 const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),game={player:{},status:'running',enemies:[],hazards:[],hostileShots:[]};
 const playerMoveSpeed=()=>175,zoneVisualBand=()=>3,encounterClear=()=>true,burst=()=>{},noteDelveVowDash=()=>{};
 const themedProjectileShapes=()=>[];
`;
const source=[prelude,select('dungeoneering','segmentDistance'),select('combat-expansion','segmentsDistance','insideRect'),
 select('themed-encounters','themedField','themedGate','themedFields'),select('delve-update','dash'),read('dash-counters'),
 read('player-hitbox'),read('travelling-mechanics'),read('auto-battle')].join('\n');
const {start,count,goal,p,game}=require('node:vm').compileFunction(source+'\nreturn ('+scene.toString()+')()',['assert'])(assert);
// The caster is absent, as in cleanup after a kill. Only the visible front
// can provide a destination, and the instant a front passes it is released.
for(const horizontal of [true,false]){
 const event=start(horizontal,80);
 assert.equal(goal(),null,'distant wall took over pursuit');
 event.age=.58;
 game.camX=1000;assert.equal(goal(),null,'hidden gap');
 game.camX=0;const go=goal();
 assert.ok(go?.interaction,'steer into the approaching opening');
 assert.equal(horizontal?go.x:go.y,event.hedge.waves[0].gap);
 assert.equal(horizontal?go.y:go.x,0,'maintain position along the direction of travel');
 assert.equal(event.playerHits.size,0);assert.equal(p.dashSerial,0);
 event.playerHits.set('hedge0',Infinity);
 assert.equal(goal(),null,'already hit');
 event.playerHits.clear();event.hedge.waves[0].retired=true;
 assert.equal(goal(),null,'retired');
 event.hedge.waves[0].retired=false;event.age=1.1;
 assert.equal(goal(),null,'trailing edge has passed');
 event.age=2.0;
 const next=goal();assert.equal(horizontal?next.x:next.y,event.hedge.waves[1].gap);
 event.done=true;assert.equal(goal(),null,'completed attack');
}

// Both axes, a repeated offset after the front has passed, and ordinary
// decision timing at phone and desktop cadence. Dash starts on cooldown.
for(const fps of [25,60])for(const horizontal of [true,false]){
 for(const offset of [-80,80]){
  const result=count(horizontal,offset,1.4,fps);
  assert.equal(result.hits,0,'walk through three achievable gaps');
  assert.equal(result.dashes,0,'reachable gaps do not require a dash');
 }
 const trapped=count(horizontal,110,3.2,fps,true);
 assert.ok(trapped.hits>=2,'blocked approaches must still be hit');
 assert.ok(trapped.dashes<=1,'cooldown still limits evasion');
}
console.log('Walking Hedge: released openings, visibility, cadence, blocked paths and cooldowns passed');
