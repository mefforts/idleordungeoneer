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
   // Slightly different hand cuts on opposing sides of the fuller.
   float hand=sign(vInlay.x);
   float bend=.29*ix*(1.-ix);
   float leaf=max(iy+.70*ix-.75-bend,max(1.26*ix-iy-.94,.59*ix-iy-.64-bend*.36));
   float vein=iy+.38*ix-.17+.044*hand-.43*bend;
   float lower=abs(iy+.89-.565*ix)-.092-.021*mastery;
   float crown=abs(iy-.918+.57*ix)-.082-.019*mastery;
   float border=min(inlayPower.x>=2.?lower:2.,inlayPower.x>=3.?crown:2.);
   float line=max(max(inlayCut.w-ix,ix-.92),min(max(leaf,.030-abs(vein)),border));
   vec2 slope=vec2(dFdx(line),dFdy(line));
   float spark=inlayPower.y;
   if(faceGate>.5&&ix<1.08&&abs(iy)<1.08){
    float mask=1.-smoothstep(.99,1.08,max(ix,abs(iy)));
    float mark=1.-smoothstep(-.009-aa,-.009+aa,line);
    float recess=1.-smoothstep(.075-aa,.075+aa,line);
    float gold=mix(smoothstep(-aa,aa,vein),step(crown,lower),step(border,leaf));
    // A rolled inner fillet and a countersunk outer lip catch light in
    // opposite directions. Subpixel cuts average out at fighting distance.
    float detail=1.-smoothstep(.042,.195,aa);
    float rim=max(0.,1.-abs(line-.032)*15.5)*detail;
    float rolled=max(0.,1.-abs(line+.062)*12.)*detail;
    slope*=inversesqrt(max(.00012,dot(slope,slope)));
    normal=normalize(normal+vec3(slope*(.29*rolled-.42*rim),0.));
    float facet=ix-.55+.43*iy+.034*hand;
    float fine=1.-smoothstep(.010,.037,aa);
    float grain=fract(iy*17.3+ix*2.9+1.7*ix*iy+.36*hand)-.5;
    float lit=smoothstep(-.075-aa,.045+aa,facet);
    float glint=max(0.,1.-abs(facet)*22.)*detail*smoothstep(-.05,.23,iy);
    // Tempered brass has an amber undercut. The lower face keeps a
    // weathered green oxide. Preserve a little of the original pigment.
    vec3 enamel=mix(vec3(.017,.115,.100),vec3(.358,.186,.060),gold);
    enamel*=.62+.47*lit+.16*grain*fine+.075*mastery+.083*hand;
    enamel+=vec3(.36,.242,.105)*glint;
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.013,.014,.016),recess*mask*.91);
    diffuseColor.rgb=mix(diffuseColor.rgb,enamel,mark*mask*.92);
    roughnessFactor=mix(roughnessFactor,.63-.10*gold-.16*rolled,recess*mask);
    metalnessFactor=mix(metalnessFactor,.27+.35*gold+.20*rolled,recess*mask);
    totalEmissiveRadiance*=1.-.994*recess*mask;
    vec3 fire=mix(vec3(.26,.91,.73),vec3(1.,.81,.45),gold);
    float sweep=max(0.,1.-abs(iy-(1.-1.85*spark))*.92);
    totalEmissiveRadiance+=mask*mark*(enamel*.029+fire*spark*(1.08+2.8*sweep));
   }
   // Brief reflection running toward the point. It follows exactly the
   // same steel, wood or glass and fades as the paid return expires.
   if(spark>0.){
    float travel=max(0.,1.-abs(iy-(2.60-3.20*spark)));
    float trace=max(0.,1.-3.8*abs(ix-.59));
    totalEmissiveRadiance+=faceGate*travel*trace*spark*vec3(.62,.71,.48);
   }
  }`);
 };
 // All cuts share a program. Position, refinement and the pulse are uniforms.
 mat.customProgramCacheKey=function(){return cache.call(this)+':split-leaf-v2';};
 mat.needsUpdate=true;
}
