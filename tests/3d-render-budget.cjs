const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const env={Math,document:{hidden:false}};vm.createContext(env);vm.runInContext(fs.readFileSync('src/combat-3d.js','utf8'),env);
const result=vm.runInContext(`
 const sizes=[];
 for(const q of [0,1,2])for(const [w,h,dpr] of [[390,844,3],[1366,936,1],[2560,1440,2],[320,500,1]]){
  const [x,y]=d3RenderSize(w,h,dpr,q);sizes.push({q,w,h,x,y,pixels:x*y,cap:D3_RENDER_BUDGETS[q].pixels,ratio:x/y/(w/h)});
 }
 const d={gpuQuality:2,gpuFrameMs:16.7,gpuSlowSince:0,gpuFastSince:0,lastFrameTime:1};
 let t=1;
 for(let i=0;i<90;i++){t+=65;d3UpdateBudget(d,t,false);}
 const low=d.gpuQuality;
 for(let i=0;i<150;i++){t+=65;d3UpdateBudget(d,t,true);}
 const paused=d.gpuQuality;
 for(let i=0;i<900;i++){t+=16.7;d3UpdateBudget(d,t,false);}
 ({sizes,low,paused,recovery:d.gpuQuality})
`,env);
for(const s of result.sizes){assert.ok(s.pixels<=s.cap&&s.x<=2048&&s.y<=2048);assert.ok(Math.abs(s.ratio-1)<.02);}
assert.equal(result.low,0);assert.equal(result.paused,0);assert.equal(result.recovery,2);
console.log('Adaptive render budget: resolution caps, sustained-load downshift, pause immunity and gradual recovery passed.',JSON.stringify(result));
