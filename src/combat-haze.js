/* Bounded, world-anchored light/haze volumes over the existing native
   environment. At most one instanced draw, never part of the combat overlay. */
const D3_HAZE_CAP=3;
const D3_HAZE_STYLES=[
 {color:0xffe5a7,opacity:.125,top:.34,bottom:1},
 {color:0x9a6b4e,opacity:.15,top:1,bottom:.32},
 {color:0xc7dcff,opacity:.115,top:.32,bottom:1},
 {color:0x9acbf7,opacity:.12,top:.48,bottom:.78}
];
function d3HazeMesh(d,kind){
 if(d.volumeHaze?.userData.kind===kind)return d.volumeHaze;
 if(d.volumeHaze){d.scene.remove(d.volumeHaze);d.volumeHaze.geometry.dispose();d.volumeHaze.material.dispose();d.volumeHaze.dispose();}
 const spec=D3_HAZE_STYLES[kind],geometry=new THREE.CylinderGeometry(spec.top,spec.bottom,1,20,5,true);
 geometry.setAttribute('volumeOpacity',new THREE.InstancedBufferAttribute(new Float32Array(D3_HAZE_CAP),1).setUsage(THREE.DynamicDrawUsage));
 const material=new THREE.ShaderMaterial({
  defines:kind===0||kind===2?{SKY_SHAFT:1}:{},
  uniforms:{hazeColor:{value:new THREE.Color(spec.color)},hazeStrength:{value:spec.opacity},hazeTime:{value:0},hazeKind:{value:kind}},
  vertexShader:`
attribute float volumeOpacity;
#ifdef SKY_SHAFT
 varying vec4 vShaft;
#else
 varying vec3 vHazeLocal,vHazeView,vHazeNormal,vHazeWorld;
#endif
varying float vHazeOpacity;
void main(){
 vHazeOpacity=volumeOpacity;
 mat3 im=mat3(instanceMatrix);
 vec4 world=modelMatrix*instanceMatrix*vec4(position,1.);
 vec4 view=viewMatrix*world;
#ifdef SKY_SHAFT
 // The combat camera is orthographic. A ray from the camera position
 // would brighten one wall of the cone simply by panning across it.
 mat3 axes=mat3(modelViewMatrix)*im;
 vec2 across=vec2(axes[1].y,-axes[1].x);
 vec2 side=vec2(dot(axes[0].xy,across),dot(axes[2].xy,across));
 side*=inversesqrt(max(dot(side,side),.00001));
 vShaft=vec4(dot(position.xz,side),length(position.xz),position.y+.5,
             dot(instanceMatrix[3].xyz,vec3(.017,.009,.011)));
 // Keep foreshortened shafts faint when looking almost down the beam.
 vHazeOpacity*=smoothstep(15.,134.,length(across));
#else
 vec3 invScale=vec3(dot(im[0],im[0]),dot(im[1],im[1]),dot(im[2],im[2]));
 vHazeLocal=position;vHazeWorld=world.xyz;vHazeView=-view.xyz;
 vHazeNormal=normalMatrix*im*(normal/max(vec3(.00001),invScale));
#endif
 gl_Position=projectionMatrix*view;
}`,
  fragmentShader:`
uniform vec3 hazeColor;
uniform float hazeStrength,hazeTime,hazeKind;
#ifdef SKY_SHAFT
 varying vec4 vShaft;
#else
 varying vec3 vHazeLocal,vHazeView,vHazeNormal,vHazeWorld;
#endif
varying float vHazeOpacity;
void main(){
#ifdef SKY_SHAFT
 // A soft veil, interrupted by leaves, and a narrower companion ray.
 // Their edges and parting stay anchored. Only the dust drifts in time.
 float u=vShaft.z,r=vShaft.x/max(.1,vShaft.y);
 float a=sin(9.8*u+vShaft.w),b=sin(16.3*u-.7*a+.53*vShaft.w);
 float dust=sin(5.4*r-10.6*u+b+.14*hazeTime);
 float x=r-.10*a-.05*b;
 float edge=1.-smoothstep(.39,.93,abs(r));
 float core=1.-smoothstep(.05,.68+.125*b,abs(x+.20));
 float wisp=1.-smoothstep(0.,.39-.08*a,abs(x-.43));
 float veil=smoothstep(0.,.40-.11*r,u)*(1.-smoothstep(.58+.11*r,1.,u));
 float density=(.39+.53*core+(.35+.14*b)*wisp)*(.92+.125*a+.112*dust);
 float alpha=hazeStrength*vHazeOpacity*edge*veil*density;
#else
 float along=clamp(vHazeLocal.y+.5,0.,1.);
 float chord=pow(smoothstep(.0,.88,abs(dot(normalize(vHazeNormal),normalize(vHazeView)))),1.65);
 float endFade=smoothstep(0.,.30,along)*(1.-smoothstep(.57,1.,along));
 // The optical chord fades to zero along the volume silhouette. Uneven
 // density is anchored in world space, only the fine grain moves slowly.
 vec3 p=vHazeWorld*vec3(.042,.025,.034);
 float grain=.5+.24*sin(p.x+p.y*.87+sin(p.z*.92+hazeTime*.19))
                  +.20*cos(p.z*1.23-p.y*.64+sin(p.x*.71-hazeTime*.13));
 float density=hazeKind>.5&&hazeKind<1.5?mix(.55,1.18,grain):mix(.67,1.08,grain);
 float alpha=hazeStrength*vHazeOpacity*chord*endFade*density;
#endif
 if(alpha<.002)discard;
 gl_FragColor=vec4(hazeColor,alpha);
 #include <colorspace_fragment>
}`,
  transparent:true,depthWrite:false,depthTest:true,side:THREE.FrontSide,blending:kind===1?THREE.NormalBlending:THREE.AdditiveBlending,toneMapped:false
 });
 const mesh=new THREE.InstancedMesh(geometry,material,D3_HAZE_CAP);mesh.count=0;mesh.frustumCulled=false;mesh.renderOrder=2;mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
 mesh.userData={kind,keys:[],world:[]};d.scene.add(mesh);d.volumeHaze=mesh;return mesh;
}
function d3HazeCandidates(d,kind,stage,w,h){
 const list=[],camX=game.camX,camY=game.camY;
 if(kind===0||kind===2){
  const seed=zoneNumber()*17+zoneStage()*41;
  // A wide camera can straddle a 3 by 3 set of sites. Consider all of
  // them before reducing to two or three beams, so a nearer ground site
  // cannot suddenly displace a shaft whose tip is still on screen.
  const frames=environmentGroundFrames(kind,stage,seed,camX,camY,w,h,9);
  for(const f of frames){
   const c=Math.cos(f.rot),s=Math.sin(f.rot),p=(x,y,height)=>new THREE.Vector3(f.cx+x*f.flip*c-y*s,height,(f.cy+x*f.flip*s+y*c)*DELVE_3D_Z);
   const offsets=kind===0?[[-86,-48,-174,-142,164,31],[112,117,188,37,145,26]]:[[-97,-49,-144,-186,193,29],[104,124,154,-16,181,27]];
   for(let i=0;i<offsets.length;i++){
    const [x,y,tx,ty,top,radius]=offsets[i],bottom=p(x,y,8),upper=p(tx,ty,top);
    list.push({key:f.gx+':'+f.gy+':'+i,bottom,upper,radius});
   }
  }
 }else{
  const lamps=kind===1?d.foundryLamps:d.riftLamps;
  if(lamps?.visible)for(const light of lamps.children){
   if(light.intensity<=0||!light.userData.authoredEmitter)continue;
   const p=light.position.clone(),angle=Math.sin(p.x*.021+p.z*.014)*.75;
   const top=p.clone().add(new THREE.Vector3(13+12*angle,kind===1?92:126,16-8*angle));
   list.push({key:'emitter:'+p.x.toFixed(2)+':'+p.z.toFixed(2),bottom:p,upper:top,radius:kind===1?21:18});
  }
  // The Firmament's light-pool budget intentionally omits distant fixtures.
  // Cold haze may still be anchored to actual visible carved or quartz
  // landmarks; use their real world transform, never a screen-space cone.
  if(kind===3&&!list.length){
   for(const [key,model] of d.propMap){
    const name=model.userData.sculptureLandmark;
    if(!['crystal_pinnacle','crystal_arch','armillary','star_dais','moon_marker','split_spire','astral_obelisk','split_column'].includes(name)||model.userData.occluding||!model.visible)continue;
    const height=model.userData.visualHeight||model.userData.height||65;
    const p=d3EmitterPosition(model,new THREE.Vector3(0,height*.52,0)),angle=Math.sin(p.x*.021+p.z*.014)*.75;
    list.push({key:'rift-landmark:'+key,bottom:p,upper:p.clone().add(new THREE.Vector3(13+12*angle,116,16-8*angle)),radius:19});
   }
  }
 }
 if(kind===0||kind===2){
  // Cull against the projected shaft, including its raised tip. The
  // ground midpoint can leave the frame while the light is still visible.
  const c=Math.cos(DELVE_3D_ELEVATION);
  return list.filter(q=>{
   const x0=q.bottom.x,x1=q.upper.x,y0=q.bottom.z/DELVE_3D_Z-q.bottom.y*c,y1=q.upper.z/DELVE_3D_Z-q.upper.y*c;
   const dx=Math.abs((x0+x1)*.5-camX),dy=Math.abs((y0+y1)*.5-camY);
   q.edge=Math.max(dx-w*.5-Math.abs(x1-x0)*.5,dy-h*.5-Math.abs(y1-y0)*.5)-q.radius;
   return q.edge<36;
  }).sort((a,b)=>a.edge-b.edge||a.key.localeCompare(b.key));
 }
 return list.filter(q=>{
  const x=(q.bottom.x+q.upper.x)*.5,y=(q.bottom.z+q.upper.z)*.5/DELVE_3D_Z;
  return Math.abs(x-camX)<w/2+110&&Math.abs(y-camY)<h/2+145;
 }).sort((a,b)=>Math.hypot(a.bottom.x-camX,a.bottom.z/DELVE_3D_Z-camY)-Math.hypot(b.bottom.x-camX,b.bottom.z/DELVE_3D_Z-camY)||a.key.localeCompare(b.key));
}
function d3UpdateHazeVolumes(d,kind,stage,w,h,enabled){
 if(!enabled||d.gpuQuality===0){if(d.volumeHaze){d.volumeHaze.count=0;d.volumeHaze.visible=false;}return;}
 const obj=d3HazeMesh(d,kind),max=d.gpuQuality===1?2:D3_HAZE_CAP,candidates=d3HazeCandidates(d,kind,stage,w,h),volumes=candidates.slice(0,max);
 const transform=new THREE.Object3D(),axis=new THREE.Vector3(0,1,0),opacity=obj.geometry.attributes.volumeOpacity;
 obj.visible=volumes.length>0;obj.count=volumes.length;obj.userData.keys=[];obj.userData.world=[];
 for(let i=0;i<volumes.length;i++){
  const q=volumes[i],direction=q.upper.clone().sub(q.bottom);
  transform.position.copy(q.bottom).add(q.upper).multiplyScalar(.5);
  transform.quaternion.setFromUnitVectors(axis,direction.clone().normalize());
  transform.scale.set(q.radius,direction.length(),q.radius);transform.updateMatrix();obj.setMatrixAt(i,transform.matrix);
  // Bounded clearance around the actual adventurer keeps the art from
  // washing out the combat. No circle, ring, or new hazard footprint.
  const player=game.player,dist=Math.hypot(q.bottom.x-player.x,q.bottom.z/DELVE_3D_Z-player.y);
  // Ease through a slot exchange when a wider view spans multiple sites.
  const reserve=candidates[max]?.edge;
  const weight=reserve===undefined?1:THREE.MathUtils.smoothstep(reserve-q.edge,0,32);
  opacity.setX(i,weight*(.35+.65*THREE.MathUtils.smoothstep(dist,35,110)));
  obj.userData.keys.push(q.key);obj.userData.world.push(transform.position.toArray());
 }
 obj.instanceMatrix.needsUpdate=true;opacity.needsUpdate=true;
 obj.material.uniforms.hazeTime.value=reducedMotion()?0:game.frame;
}
