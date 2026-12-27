const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),THREE=require('three');
const ctx={THREE,DELVE_3D_Z:1/.5877852523};vm.createContext(ctx);
for(const source of ['combat-environment-3d','combat-sculpture'])vm.runInContext(fs.readFileSync('src/'+source+'.js','utf8'),ctx);
const test=vm.runInContext(`
const u=d3GroveGroundUniforms(),delve3D={groundUniforms:u};
const stub=()=>({uniforms:{},vertexShader:'#include <project_vertex>',fragmentShader:'#include <opaque_fragment>\\n#include <map_fragment>\\n#include <tonemapping_fragment>'});
const shader=stub();
if(!d3AttachStageField(shader,u))throw Error('stage field absent');
const names=['groveStage','foundryStage','cryptStage','riftStage','fixtureCount','fixtureLamps','fixtureTints'];
function liveField(s){
 for(const name of names)if(s.uniforms[name]!==u[name])throw Error('stale stage value '+name);
 if(!s.fragmentShader.includes('bgWorldLight')||!s.fragmentShader.includes('return vec3(1.)'))throw Error('classic fallback is not neutral');
}
liveField(shader);
u.groveStage.value=3;u.fixtureLamps.value[0].x=87;u.fixtureCount.value=1;
if(shader.uniforms.groveStage.value!==3||shader.uniforms.fixtureLamps.value[0].x!==87||shader.uniforms.fixtureCount.value!==1)throw Error('stage changes did not propagate');
if(!shader.vertexShader.includes('modelMatrix*styledWorld')||!shader.vertexShader.includes('instanceMatrix*styledWorld'))throw Error('field lacks native/instanced world transform');
const glsl=d3CoherentLightGLSL();
if(/camera|gl_FragCoord|elapsed|timeUniform/i.test(glsl))throw Error('lighting field swims with camera/time');
for(const role of ['hero','creature','prop','floor','portrait']){
 const mat=new THREE.MeshStandardMaterial(),s=stub();
 if(role==='floor')d3PaintGroveFloor(mat,u);
 else if(role==='prop')d3SculptureEnvironmentLight(mat);
 else d3SculptureActorLight(mat,role!=='portrait',role==='hero');
 mat.onBeforeCompile(s);
 if(role==='portrait'){
  if(s.uniforms.fixtureCount||s.fragmentShader.includes('bgPaintSurface'))throw Error('arena leaked into inspection');
 }else{
  liveField(s);
  if(role==='floor'){
   if(!s.fragmentShader.includes('bgShadeTint(groveStage')||!s.fragmentShader.includes('bgFixtureBounce(vTerrainWorld)'))throw Error('ground lacks the shared palette');
  }else if(!s.fragmentShader.includes('gl_FragColor.rgb=bgPaintSurface(')||!s.fragmentShader.includes('directionalLights[0].direction'))throw Error('inconsistent key and contour on '+role);
 }
}
({definition:glsl.length,uniforms:Object.keys(shader.uniforms).length})
`,ctx);
assert.equal(test.uniforms,7);console.log('World lighting, sun and fixture identity across actors, scenery and terrain. Inspection stays independent.',test);
// Use the real renderer chunks to verify one PCF lookup shared by the
// terrain grade and directional lighting, including the raised flagstones.
const pc=vm.runInContext(`
const terrain=new THREE.MeshStandardMaterial(),approach=d3GroveApproach(new THREE.Texture());
d3PaintGroveFloor(terrain,u);
const shaders=[terrain,approach.material].map(m=>{
 const q={...THREE.ShaderLib.standard,uniforms:{}};
 m.onBeforeCompile(q);return q.fragmentShader;
});
const receiving=shaders.every(source=>
 source.includes('float bgSun=1.;')&&source.includes('bgSun=( directLight.visible && receiveShadow )')&&
 source.includes('directLight.color *= bgSun;')&&
 source.split('getShadow( directionalShadowMap').length===2&&
 source.split('bgCastColor(').length===3);
const [earth,stone]=shaders;
const order=earth.indexOf('soil*=bgCastColor(')<earth.indexOf('floorLinear=soil*exposure+')&&
 stone.includes('gl_FragColor.rgb*=bgCastColor(bgShade,bgSun);');
const actor=new THREE.MeshStandardMaterial(),a=stub();
d3SculptureActorLight(actor,true,true);actor.onBeforeCompile(a);
({receiving,order,actor:a.fragmentShader.includes('bgCastColor')})
`,ctx);
assert(pc.receiving&&pc.order&&!pc.actor,'shadow sampling or receiver scope changed');
console.log('Cast pigment shares the native directional shadow lookup across terrain and the Grove approach.');
// Changing quality must retune both receivers even within one site.
const tiers=vm.runInContext(`
const levels=[2,0,1,2];
const castLevels=levels.map(gpuQuality=>{
 delve3D.gpuQuality=gpuQuality;
 d3UpdateGroundSites(delve3D,0,1,390,844,false);
 return u.groundCast.value;
});
const shared=[terrain,approach.material].every(m=>{
 const q={...THREE.ShaderLib.standard,uniforms:{}};
 m.onBeforeCompile(q);
 return q.uniforms.groundCast===u.groundCast;
});
({castLevels,shared})
`,ctx);
assert(tiers.shared);
const [high,low,medium,recovered]=tiers.castLevels;
assert(high===1&&recovered===high&&low>=0&&low<medium&&medium<high);
