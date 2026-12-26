const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),THREE=require('three');
const ctx={THREE,DELVE_3D_Z:1/.5877852523};vm.createContext(ctx);
vm.runInContext(fs.readFileSync('src/combat-environment-3d.js','utf8'),ctx);
const test=vm.runInContext(`
const u=d3GroveGroundUniforms(), shader={uniforms:{},vertexShader:'#include <project_vertex>',fragmentShader:'#include <opaque_fragment>'};
if(!d3AttachStageField(shader,u))throw Error('stage field absent');
for(const name of ['groveStage','foundryStage','cryptStage','riftStage']){
 if(shader.uniforms[name]!==u[name])throw Error('stale stage value');
}
u.groveStage.value=3;
if(shader.uniforms.groveStage.value!==3)throw Error('stage changes did not propagate');
if(!shader.vertexShader.includes('modelMatrix*styledWorld')||!shader.vertexShader.includes('instanceMatrix*styledWorld'))throw Error('field lacks native/instanced world transform');
if(!shader.fragmentShader.includes('bgWorldLight')||!shader.fragmentShader.includes('return vec3(1.)'))throw Error('classic fallback is not neutral');
const glsl=d3CoherentLightGLSL();
if(/camera|gl_FragCoord|elapsed|timeUniform/i.test(glsl))throw Error('lighting field swims with camera/time');
({definition:glsl.length,uniforms:Object.keys(shader.uniforms).length})
`,ctx);
assert.equal(test.uniforms,4);console.log('Shared native actor, instanced scenery and floor field is world anchored and live across all four stages',test);
