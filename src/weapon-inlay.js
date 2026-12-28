// Split leaf. Dimensions are millimetres about each unposed weapon socket.
// The same fields fall inside the metal or laminate at both native LODs.
// Reserve the old amber and soul channels. A guard, arrow or fastening can
// share a material with the face, so a finish alone cannot locate the mark.
const D3_INLAY_SURFACES=Object.freeze({
 longsword:  [/^(Iron|Silver)$/,                         -436,273,31,45,.265],
 greatsword: [/^Blackiron$/,                             -436,514,33,80,.355],
 glaive:     [/^Blackiron$/,                             -389,980,30,74,.075],
 shield:     [/^(Blackiron|Silver)$/,                     436,-180,52,60,.080],
 staff:      [/^Soulglass • fractured observatory /,      -436,812,21,44,.070],
 bow:        [/^Bow • (aged walnut |weathered horn )/,    436,414,18,40,.080]
});

function d3InlayRank(weapon,tier,preview=false){
 // Learn only from the equipped, owned style in saved progression.
 // A pending purchase, a tier promotion and the base preview carry no rank.
 if(preview||weapon!==data.weaponType||!data.unlockedWeapons?.includes(weapon))return 0;
 const s=data.styles?.[styleForWeapon(weapon)];
 if(!s||s.tier!==tier||!Number.isInteger(s.weapon)||s.weapon<1)return 0;
 return Math.min(s.weapon,TIER_LIMITS[tier]?.weapon||0);
}
function d3InlayReturn(guard,t){
 // A raised or caught parry has not yet paid out. Only parryReturn writes
 // spent, including a human parry while automatic steering stays enabled.
 if(!guard||!(guard.caught>=0&&guard.spent>=guard.caught&&guard.spent<=guard.chargedUntil))return 0;
 const age=t-guard.spent;
 return age>=0&&age<.36?1-age/.36:0;
}
function d3InlayShow(root,rank,returnLight=0){
 root.userData.inlay?.value.set(rank,rank?returnLight:0);
}
function d3InlayMaterial(mat,slot,actor){
 const surface=D3_INLAY_SURFACES[slot];
 if(!surface||!surface[0].test(mat.name)||!mat.isMeshStandardMaterial||mat.userData.splitLeaf)return;
 const [,x,y,w,h,gap]=surface;
 const plate={value:new THREE.Vector4(x,y,1/w,1/h)};
 const cut={value:new THREE.Vector4(slot==='bow'?1:0,slot==='shield'?1:0,slot==='glaive'?.201:0,gap)};
 const power=actor.inlay||(actor.inlay={value:new THREE.Vector2()});
 const paint=mat.onBeforeCompile,cache=mat.customProgramCacheKey;
 mat.userData.splitLeaf=true;
 mat.onBeforeCompile=function(shader,renderer){
  paint.call(this,shader,renderer);
  if(!shader.vertexShader.includes('#include <begin_vertex>')||
     !shader.fragmentShader.includes('#include <emissivemap_fragment>'))return;
  shader.uniforms.inlayPlate=plate;
  shader.uniforms.inlayCut=cut;
  shader.uniforms.inlayPower=power;
  // Interpolate the bind position through skinning. The recurve moves
  // roughly 24 mm away from its grip at full draw. Its two leaves follow.
  const common='varying vec3 vInlay;\nuniform vec4 inlayCut;\n';
  shader.vertexShader=common+'uniform vec4 inlayPlate;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vec3 forgePoint=position*1000.-vec3(inlayPlate.x,913.,50.);
   float forgeY=mix(forgePoint.y,abs(forgePoint.y),inlayCut.x)-inlayPlate.y;
   vInlay=vec3((forgePoint.x-inlayCut.z*forgeY)*inlayPlate.z,forgeY*inlayPlate.w,forgePoint.z-.10*forgeY);`);
  // Etch in the physical surface before the light passes. The surroundings,
  // strike glint, dyes, existing emissive channels and tone curve still run.
  shader.fragmentShader=common+'uniform vec2 inlayPower;\n'+shader.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
  if(inlayPower.x>.5){
   float ix=abs(vInlay.x),iy=vInlay.y;
   float aa=clamp(.40*max(fwidth(vInlay.x),fwidth(iy)),.012,.265);
   // Shield curvature puts the outer skin above 99 mm and the leather
   // side below 82 mm once the height and crown slope are removed.
   float faceGate=mix(1.,step(92.,vInlay.z+10.92*ix),inlayCut.y);
   float mastery=smoothstep(2.,12.,inlayPower.x);
   float leaf=max(iy+.64*ix-.745,max(1.20*ix-iy-.92,.54*ix-iy-.60));
   float vein=iy+.35*ix-.165+.040*sign(vInlay.x);
   float lower=abs(iy+.89-.565*ix)-.092-.027*mastery;
   float crown=abs(iy-.935+.56*ix)-.082-.024*mastery;
   float border=min(inlayPower.x>=2.?lower:2.,inlayPower.x>=3.?crown:2.);
   float line=max(max(inlayCut.w-ix,ix-.92),min(max(leaf,.035-abs(vein)),border));
   float mark=1.-smoothstep(-aa,aa,line);
   float recess=1.-smoothstep(.078-aa,.078+aa,line);
   float mask=faceGate*(1.-smoothstep(.98,1.08,max(ix,abs(iy))));
   float gold=mix(smoothstep(-aa,aa,vein),step(crown,lower),step(border,leaf));
   vec3 enamel=mix(vec3(.034,.715,.636),vec3(1.,.661,.238),gold);
   float spark=inlayPower.y;
   float sweep=max(0.,1.-abs(iy-(1.-1.85*spark))*.92);
   vec3 fire=mix(vec3(.38,1.,.87),vec3(1.,.87,.52),gold);
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.015,.023,.036),recess*mask*.92);
   diffuseColor.rgb=mix(diffuseColor.rgb,enamel,mark*mask*.97);
   totalEmissiveRadiance*=1.-.91*recess*mask;
   totalEmissiveRadiance+=mask*mark*(enamel*(.18+.14*mastery)+fire*spark*(1.15+2.9*sweep));
  }`);
 };
 // All cuts share a program. Position, refinement and the pulse are uniforms.
 mat.customProgramCacheKey=function(){return cache.call(this)+':split-leaf-v1';};
 mat.needsUpdate=true;
}
