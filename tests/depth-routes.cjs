// Every later floor keeps four straight approaches through the new landmarks.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),THREE=require('three');
const source=name=>fs.readFileSync('src/'+name+'.js','utf8');
const html=fs.readFileSync('index.html','utf8');
const rng=html.match(/const rng=\([^\n]+?\)=>\{[^\n]*?\};/)?.[0];assert(rng);
const env={THREE};vm.createContext(env);
vm.runInContext(`
 let kind=1,stage=1;
 const zoneNumber=()=>kind,zoneStage=()=>stage,biomeIndex=()=>kind;
 const zoneFloorCount=k=>[5,10,20,20][k];
 ${source('zone-layout').match(/function zoneVisualBand\([^\n]+/)[0]}
 ${rng}
`,env);
for(const name of ['environment-composition','environments','combat-3d','combat-environment-3d'])vm.runInContext(source(name),env);
const routes=vm.runInContext(`
 let checked=0;
 for(kind=1;kind<4;kind++)for(stage=1;stage<=zoneFloorCount(kind);stage++){
  const scenery=worldScenery(kind,0,0,880,880);
  for(const [u,v] of [[1,0],[-1,0],[0,1],[0,-1]]){
   for(let r=0;r<=340;r+=5){
    const x=r*u,y=r*v,p={x,y};
    resolveWorldCollisions(p,scenery);
    if(Math.hypot(p.x-x,p.y-y)>.001)throw Error('Obstructed entry route '+[kind,stage,x,y]);
   }
   checked++;
  }
 }
 const shader={uniforms:{},vertexShader:'#include <beginnormal_vertex>\\n#include <begin_vertex>',
  fragmentShader:'#include <map_fragment>\\n#include <normal_fragment_maps>\\n#include <tonemapping_fragment>'};
 const floor=new THREE.MeshStandardMaterial();
 d3PaintGroveFloor(floor,d3GroveGroundUniforms());floor.onBeforeCompile(shader);
 ({checked,fragment:shader.fragmentShader})
`,env);
assert.equal(routes.checked,200);
for(const mask of ['woodlandWeights','foundryWeights','cryptWeights','riftWeights']){
 // A definition and one call. Albedo and relief share this calculation.
 assert.equal(routes.fragment.split(mask+'()').length,3,mask);
}
assert(routes.fragment.includes('texture2D(normalMap,groundUV)'));
const samplers=[...routes.fragment.matchAll(/uniform sampler2D ([^;]+);/g)].flatMap(m=>m[1].split(','));
assert.equal(samplers.length,6);
console.log('Open cardinal routes across all 50 later floors and shared albedo/relief lookup passed.');
