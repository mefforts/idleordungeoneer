const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=name=>fs.readFileSync(path.join(__dirname,'../src',name+'.js'),'utf8');
const fn=(source,key)=>read(source).match(new RegExp('function '+key+'\\([^]*?\\n}'))[0];
const state={clamp:(n,a,b)=>Math.max(a,Math.min(n,b)),game:{scene:'mine'},$(){return {classList:{contains:k=>k==='hidden'}}},
 refreshUI(){},save(){},activeSkillCanAdvance(){return true},skillBuffs(){return []},data:{skillingBuffs:[]}};
vm.runInNewContext([fn('dungeoneering','activeFrameSeconds'),fn('testing','advanceActiveWork'),fn('skilling-bonuses','advanceSkillWork')].join('\n'),state);
const dt=state.activeFrameSeconds;
assert.equal(dt(1600,1000,false,true,null),.04);
assert.equal(dt(1600,1000,true,true,1480),.12);
assert.equal(dt(1000,900,true,true,1020),0);
assert.equal(dt(2400,1000,true,true,null),1);
assert.equal(dt(1801000,1000,true,false,null),0);
assert.equal(dt(1801000,0,true,true,null),0);
for(const hz of [4,8,12,20,30,60,120]){
 let payments=0;
 const g=state.game;
 Object.assign(g,{holdSkill:'mine',activeClockMs:0,holdAccum:0,activeHits:0});
 state.activeSkill=()=>{payments++;};
 let last=1000;
 for(let i=1;i<=hz*12;i++){
  const now=1000+i*1000/hz;
  state.advanceSkillWork(dt(now,last,true,true,1000),1);last=now;
 }
 assert(Math.abs(g.activeClockMs-12000)<.0001,hz+' Hz drift');
 assert.equal(payments,120,hz+' Hz work substeps');
}
console.log('4–120 Hz work clock, input boundaries, hidden and stalled frames, combat cap passed');
