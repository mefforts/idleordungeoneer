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
