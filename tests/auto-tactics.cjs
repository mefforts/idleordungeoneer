/* Real predictor, hurtbox and beam planner in deterministic headless scenarios.
   Browser tests separately cover live input, settings, retries and combat. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),{performance}=require('node:perf_hooks');
const env={Math,performance,console};vm.createContext(env);
const prelude=`
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const segmentDistance=(px,py,ax,ay,bx,by)=>{const dx=bx-ax,dy=by-ay,t=clamp(((px-ax)*dx+(py-ay)*dy)/Math.max(.001,dx*dx+dy*dy),0,1);return Math.hypot(px-ax-dx*t,py-ay-dy*t);};
function segmentsDistance(ax,ay,bx,by,cx,cy,dx,dy){const orient=(x1,y1,x2,y2,x3,y3)=>(x2-x1)*(y3-y1)-(y2-y1)*(x3-x1),o1=orient(ax,ay,bx,by,cx,cy),o2=orient(ax,ay,bx,by,dx,dy),o3=orient(cx,cy,dx,dy,ax,ay),o4=orient(cx,cy,dx,dy,bx,by);if(o1*o2<0&&o3*o4<0)return 0;return Math.min(segmentDistance(ax,ay,cx,cy,dx,dy),segmentDistance(bx,by,cx,cy,dx,dy),segmentDistance(cx,cy,ax,ay,bx,by),segmentDistance(dx,dy,ax,ay,bx,by));}
const insideRect=(p,r,m=0)=>p.x>=r.left-m&&p.x<=r.right+m&&p.y>=r.top-m&&p.y<=r.bottom+m;
const bodyDistance=(e,x,y)=>Math.max(0,Math.hypot(e.x-x,e.y-y)-e.rad);
const bodyPoint=e=>({x:e.x,y:e.y,r:e.rad});
const game={player:{x:0,y:0},enemies:[],hazards:[],themedEvents:[],hostileShots:[]};
const data={cleared:0,autoBattleProfile:'balanced'},enemyMovementFactor=()=>1,enemyChargeHalfWidth=e=>e.rad;
const isReflectCast=c=>c?.type==='reflect',GRAVE_PULSE={minimumSpacing:35};
function themedFields(e,age){return e.fields(age);}
function themedProjectileShapes(e,age){return e.projectiles?.(age)||[];}
`;
vm.runInContext(prelude,env);
for(const file of ['player-hitbox','delve-vows','auto-battle'])vm.runInContext(fs.readFileSync('src/'+file+'.js','utf8'),env);
const output=vm.runInContext(`
 const zero={x:0,y:0},empty=()=>Array.from({length:9},()=>[]),profile=AUTO_BATTLE_PROFILES.balanced,point=(x,y,range=3)=>({x,y,range,interaction:true});
 function plan(extra={}){return autoBattlePlan({start:zero,speed:175,goal:point(180,0),previous:null,fields:empty(),bodyRisk:()=>0,collide:()=>{},canDash:true,profile,...extra});}
 function check(ok,label){if(!ok)throw Error(label);}
 const atRest={...zero,hp:120,maxHp:120},learnt={margin:0,risk:1};
 const forecast=(extra={},at=zero,t=.2)=>autoBattleContactForecast(atRest,[{x:0,y:-14,rad:12,speed:0,contact:0,stagger:0,...extra}],false,learnt)(at,t);
 check(playerCircleContains(0,-58,17,atRest)&&forecast({y:-58})===0,'torso hazard is not a body collision');
 check(meleeContact({x:0,y:-14,rad:12},atRest)&&forecast()>42,'contact at upper edge should be recognized');
 check(!meleeContact({x:0,y:-15,rad:12},atRest)&&forecast({y:-15})<42,'near miss should have a lower cost');
 check(forecast({x:50,y:0})===0&&forecast({y:50})===0,'lateral and lower clearance');
 check(forecast({contact:.6})===0&&forecast({stagger:.4})===0,'inactive contact cooldown');
 check(forecast({y:-40,speed:120},zero,.25)>42&&forecast({y:-40,speed:120,cast:{}},zero,.25)===0,'chase prediction');
 const pursuit=plan();check(pursuit.dir.x>.96&&!pursuit.dash,'routine pursuit should not spend dash');
 const circle={f:{shape:'circle',x:0,y:0,r:75},weight:112},fields=Array.from({length:9},()=>[circle]);
 const flee=plan({fields,goal:point(0,0)});check(flee.dash&&flee.peak<75,'imminent circular hazard should warrant a dash: '+JSON.stringify(flee));
 const wall=q=>{if(q.x>16&&q.x<64&&q.y>-20&&q.y<60){const choices=[[q.x-16,'x',16],[64-q.x,'x',64],[q.y+20,'y',-20],[60-q.y,'y',60]].sort((a,b)=>a[0]-b[0]);q[choices[0][1]]=choices[0][2];}};
 let pos={...zero},prev=null,steps=0;
 for(;steps<18&&pos.x<130;steps++){const r=plan({start:pos,previous:prev,collide:wall,canDash:false});prev=r.dir;pos=autoBattleMove(pos,r.dir,175*.12,wall).q;}
 check(pos.x>=130,'swept planner failed to route around obstacle '+JSON.stringify(pos));
 // Actual scene collision ellipses form a broad barrier larger than the
 // local movement beam. The waypoint graph must go around without making
 // a diagonal through a collider or spending the player's dash.
 const barriers=[{x:100,y:0,rx:54,ry:87},{x:199,y:25,rx:42,ry:69}];
 const destination={x:300,y:0,range:20,label:'Keep range'};
 const route=autoBattleTerrainRoute(zero,destination,barriers);
 check(route&&route.path.length>=2,'no route around broadly blocked terrain');
 const pts=[zero,...route.path];for(let i=1;i<pts.length;i++)check(autoBattleRouteSegment(pts[i-1],pts[i],barriers),'route intersects scenery '+JSON.stringify(pts));
 check(JSON.stringify(route)===JSON.stringify(autoBattleTerrainRoute(zero,destination,barriers)),'terrain route is not deterministic');
 check(!autoBattleTerrainRoute(zero,{...destination,y:400},barriers),'unobstructed path should stay direct');
 check(!autoBattleTerrainRoute(zero,{...destination,label:'Counter rune',interaction:true},barriers),'urgent mechanic must not be delayed by long route');
 check(!autoBattleTerrainRoute(zero,{...destination,dashAny:true},barriers),'dash counter should not be rerouted');
 const ellipseCollision=q=>{for(const o of barriers){const dx=q.x-o.x,dy=q.y-o.y,d=Math.hypot(dx/o.rx,dy/o.ry);if(d<1){if(d<.001)q.x=o.x+o.rx;else{q.x=o.x+dx/d;q.y=o.y+dy/d;}}}};
 let walker={...zero},way=null,navPrev=null,walkSteps=0;
 for(;walkSteps<95&&Math.hypot(walker.x-destination.x,walker.y-destination.y)>destination.range+10;walkSteps++){
  way=autoBattleTerrainRoute(walker,destination,barriers,way);
  const goal=way?{...destination,x:way.point.x,y:way.point.y,routePoint:way.point}:destination;
  const decision=plan({start:walker,goal,previous:navPrev,collide:ellipseCollision,canDash:false});
  navPrev=decision.dir;walker=autoBattleMove(walker,decision.dir,175*.12,ellipseCollision).q;
 }
 check(Math.hypot(walker.x-destination.x,walker.y-destination.y)<=destination.range+10,'guided beam stuck '+JSON.stringify({walker,walkSteps}));
 // A real two-enemy stall on Floor 3 wave 5, seed 42. The first
 // tangent was 4.96 units away, within the planner's hold radius.
 const cornerStart={x:-111.98,y:-6351.31},pursued={x:-448.88,y:-4061.63,range:68.88,label:'Engage'};
 const rocks=[{x:-134.8667,y:-6348.4883,rx:22.6594,ry:15.627},{x:-166.2421,y:-6121.6927,rx:24.5309,ry:15.1352}];
 const avoidRocks=rocks=>q=>{for(const o of rocks){const x=q.x-o.x,y=q.y-o.y,d=Math.hypot(x/o.rx,y/o.ry);if(d<1){q.x=o.x+x/d;q.y=o.y+y/d;}}};
 const avoid=avoidRocks(rocks);
 for(const speed of [145,175,220])for(const ranged of [false,true]){
  const goal=ranged?{...pursued,range:194,label:'Keep range'}:pursued;
  let pos=cornerStart,prev=null,route=null;
  for(let i=0;i<8;i++){
   const target=i<3?goal:{...goal,x:-407.87,y:-3245.55};
   route=autoBattleTerrainRoute(pos,target,rocks,route);
   if(i===1)check(route&&Math.hypot(route.point.x-pos.x,route.point.y-pos.y)>14,'hold-sized corner');
   if(route){
    const path=[pos,...route.path];
    for(let j=1;j<path.length;j++)check(autoBattleRouteSegment(path[j-1],path[j],rocks),'corner handoff cuts a collider');
   }
   const nav=route?{...target,...route.point,routePoint:route.point}:target;
   const step=plan({start:pos,speed,goal:nav,previous:prev,collide:avoid});
   check(!step.dash,'routine handoff spent dash');
   prev=step.dir;pos=autoBattleMove(pos,prev,speed*.12,avoid).q;
  }
  check(pos.y-cornerStart.y>100,'stopped at a reachable corner '+JSON.stringify({speed,ranged,pos}));
 }
 // Seed 42, Floor 1 wave 5 with a Staff. A 5.66px tangent here
 // admits a shorter lead but no full 25px exit clears both rocks.
 const pinch=[{x:1818,y:3650.4258,rx:28.3066,ry:16.0097},{x:1731,y:3629.914,rx:41.4031,ry:17.0295}];
 const through=avoidRocks(pinch),echo={x:-12.6086,y:-215.0267,range:238.8,label:'Keep range'};
 for(const speed of [145,175,220])for(const elapsed of [.12,.125,.14]){
  let p={x:1799.8011,y:3664.5577},prev=null,route=null;
  for(let i=0;i<10;i++){
   route=autoBattleTerrainRoute(p,echo,pinch,route);
   const path=[p,...(route?.path||[])];
   for(let j=1;j<path.length;j++)check(autoBattleRouteSegment(path[j-1],path[j],pinch),'tight exit cuts a collider');
   const goal=route?{...echo,...route.point,routePoint:route.point}:echo;
   const step=plan({start:p,speed,goal,previous:prev,collide:through});
   check(!step.dash,'tight exit spent dash');
   prev=step.dir;p=autoBattleMove(p,prev,speed*elapsed,through).q;
  }
  check(p.y<3550,'staff held at tight corner '+JSON.stringify({speed,elapsed,p}));
 }
 const counter=plan({goal:{...point(68,10),dashPoint:{x:68,y:10},dashRadius:25}});
 check(counter.dash&&counter.counter&&counter.dir.x>.8,'counter dash did not cross visible point');
 const seeded=plan({goal:{...point(0,0),dashAny:true}});check(seeded.dash&&seeded.counter,'attached seed should use guard dash');
 const keepRange=plan({start:{x:100,y:0},goal:{x:0,y:0,range:100},canDash:false});
 check(keepRange.dir.x===0&&keepRange.dir.y===0,'ranged idle should not oscillate at ideal spacing');
 data.autoBattleProfile='reaver';check(autoBattleProfile()===profile,'locked profile active');data.cleared=15;check(autoBattleProfile()===AUTO_BATTLE_PROFILES.reaver,'earned profile not active');data.cleared=0;normalizeAutoBattle();check(data.autoBattleProfile==='balanced','locked profile survives normalization');
 game.hazards=[{wave:true,shape:'ring',x:0,y:0,inner:20,r:37,waveSpeed:140,life:5,delay:.10}];
 const old=JSON.stringify(game.hazards),a=autoBattleThreats(0),b=autoBattleThreats(.45);
 check(a[0].f.r<b[0].f.r&&b[0].f.inner>a[0].f.inner&&JSON.stringify(game.hazards)===old,'moving rings did not advance read-only');
 game.hazards=[];game.hostileShots=[{x:120,y:0,vx:-210,vy:0,rad:8,life:2}];
 const projectile=autoBattleThreats(.4)[0].f;check(projectile.b.x<40&&projectile.b.x>30&&projectile.a.x>projectile.b.x,'shot projection not time-aware');
 game.enemies=[{cast:{type:'ground',targets:[{x:10,y:10,r:50}],windup:.55}},{cast:{type:'reflect',shapes:[{shape:'circle',x:0,y:0,r:50}],windup:.1}}];game.hostileShots=[];
 check(autoBattleThreats(0).length===1&&autoBattleThreats(.5)[0].weight>autoBattleThreats(0)[0].weight,'reflect is not a hazard and urgency should increase');
 const dense=Array.from({length:9},(_,j)=>Array.from({length:64},(_,i)=>({f:{shape:'segment',a:{x:Math.cos(i)*160-j*5,y:Math.sin(i)*160},b:{x:Math.cos(i)*160-j*5+12,y:Math.sin(i)*160+14},width:14},weight:94})));
 const timings=[];let result;
 for(let i=0;i<8;i++){const now=performance.now();result=plan({fields:dense,canDash:true});timings.push(performance.now()-now);}
 check(JSON.stringify(result)===JSON.stringify(plan({fields:dense,canDash:true})),'planner is nondeterministic');
 ({pursuit:pursuit.dir,evade:flee.dir,route:{steps,pos},counter:counter.dir,terrainRoute:{waypoints:route.path.length,walkSteps,walker},medianDenseMs:timings.sort((a,b)=>a-b)[4]})
`,env);
assert.ok(output.route.steps<=18);console.log('Tactical planner: time-aware threats, swept obstacle route, dash landing, real counter crossing, ranged spacing, doctrine unlock/migration and deterministic pursuit passed.',JSON.stringify(output));
