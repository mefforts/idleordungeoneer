/* Build an anime-styled thin swept surface from the actual skinned weapon
   vertex positions. No effect geometry influences hits, reach, aim or damage.
   A single persistent, depth-tested mesh has a bounded mobile vertex budget. */
const D3_BLADE_TRAIL_CAP=11,D3_BLADE_TRAIL_LIFE=.135;
const D3_BLADE_TRAIL_STYLE={
 sword:{slot:'longsword',base:.34,color:0xffbe6d,edge:0xfff2c8},
 shield:{slot:'longsword',base:.38,color:0xf7ac71,edge:0xffefd0},
 greatsword:{slot:'greatsword',base:.29,color:0xffba73,edge:0xfff5da},
 polearm:{slot:'glaive',base:.68,color:0x8cdacb,edge:0xe4fff3}
};
function d3BladeTrailMesh(d){
 if(d.bladeTrail)return d.bladeTrail;
 const n=(D3_BLADE_TRAIL_CAP-1)*6,g=new THREE.BufferGeometry();
 g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3).setUsage(THREE.DynamicDrawUsage));
 g.setAttribute('trailUV',new THREE.BufferAttribute(new Float32Array(n*2),2).setUsage(THREE.DynamicDrawUsage));
 g.setDrawRange(0,0);
 const m=new THREE.ShaderMaterial({
  uniforms:{bodyColor:{value:new THREE.Color()},edgeColor:{value:new THREE.Color()}},
  vertexShader:`
 attribute vec2 trailUV;varying vec2 vTrail;
 void main(){vTrail=trailUV;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}
`,
  fragmentShader:`
 uniform vec3 bodyColor,edgeColor;varying vec2 vTrail;
 void main(){
  float u=clamp(vTrail.x,0.,1.),age=clamp(vTrail.y,0.,1.);
  // Narrow ivory blade edge, a colored middle and a dissolving inner edge.
  float head=1.-smoothstep(.12,1.,age);
  float body=smoothstep(.02,.34,u)*(1.-smoothstep(.87,1.,u));
  float outer=smoothstep(.73,.93,u)*(1.-smoothstep(.97,1.,u));
  float secondary=exp(-pow((u-.57)/.055,2.))*.11;
  float alpha=clamp((body*.46+outer*.67+secondary)*head,0.,.79);
  if(alpha<.006)discard;
  gl_FragColor=vec4(mix(bodyColor,edgeColor,outer*.88+secondary),alpha);
  #include <colorspace_fragment>
 }
`,
 transparent:true,depthTest:true,depthWrite:false,side:THREE.DoubleSide,toneMapped:false
 });
 const mesh=new THREE.Mesh(g,m);mesh.name='native-blade-motion-ribbon';mesh.frustumCulled=false;mesh.renderOrder=4;mesh.visible=false;d.scene.add(mesh);
 d.bladeTrail={mesh,root:null,style:'',bone:null,tip:null,samples:[],lastAttack:0,lastTime:-1};return d.bladeTrail;
}
function d3ClearBladeTrail(d){
 const q=d.bladeTrail;if(!q)return;q.samples.length=0;q.mesh.visible=false;q.mesh.geometry.setDrawRange(0,0);q.lastAttack=0;q.lastTime=-1;
}
function d3ActualBladeTip(root,style){
 const u=root.userData,weapon=D3_BLADE_TRAIL_STYLE[style];
 if(!weapon||!u?.rig||u.sculpture!=='hero')return null;
 let bone=u.rig.getObjectByName('weapon.R');if(!bone)u.rig.traverse(o=>{if(o.isBone&&o.name.replace(/[^a-z]/gi,'').toLowerCase()==='weaponr')bone=o;});
 if(!bone?.isBone)return null;
 root.updateMatrixWorld(true);
 const grip=bone.getWorldPosition(new THREE.Vector3()),axis=bone.localToWorld(new THREE.Vector3(0,1,0)).sub(grip).normalize(),v=new THREE.Vector3(),seen=new Set();let best=null;
 // Sample the already authored visible slot, not a guessed shaft length.
 // The maximum positive projection is a real native blade vertex.
 for(const slot of u.slots||[]){
  if(!slot.visible||slot.userData.asset_set!=='weapons'||slot.userData.equip_slot!==weapon.slot)continue;
  slot.traverseVisible(m=>{
   if(!m.isSkinnedMesh||seen.has(m)||!m.geometry?.attributes.position)return;seen.add(m);
   const count=m.geometry.attributes.position.count,step=Math.max(1,Math.floor(count/600));
   for(let i=0;i<count;i+=step){
    m.getVertexPosition(i,v);m.localToWorld(v);
    const along=v.clone().sub(grip).dot(axis);
    if(!best||along>best.along)best={mesh:m,index:i,along};
   }
  });
 }
 if(!best||best.along<9||best.along>180)return null;
 return {bone,mesh:best.mesh,index:best.index,length:best.along};
}
function d3BladeSample(root,tip,style,time){
 root.updateMatrixWorld(true);
 const point=tip.mesh.getVertexPosition(tip.index,new THREE.Vector3());tip.mesh.localToWorld(point);
 const grip=tip.bone.getWorldPosition(new THREE.Vector3()),base=grip.clone().lerp(point,D3_BLADE_TRAIL_STYLE[style].base);
 return {base,point,time};
}
function d3UpdateBladeTrail(d,paused){
 const root=d.player,p=game.player,style=data.weaponType,config=D3_BLADE_TRAIL_STYLE[style],t=game.frame,attack=p.attackPose||0;
 if(!config||!root?.userData?.rig||paused||reducedMotion()||p.hp<=0||p.dashTime>0||!Number.isFinite(t)){
  d3ClearBladeTrail(d);return;
 }
 if(!attack&&!d.bladeTrail)return;
 const q=d3BladeTrailMesh(d);
 if(q.root!==root||q.style!==style){
  d3ClearBladeTrail(d);q.root=root;q.style=style;q.tip=d3ActualBladeTip(root,style);q.mesh.material.uniforms.bodyColor.value.set(config.color);q.mesh.material.uniforms.edgeColor.value.set(config.edge);
 }
 if(!q.tip){d3ClearBladeTrail(d);return;}
 if(t<q.lastTime||t-q.lastTime>.25||attack>q.lastAttack+.035)q.samples.length=0;
 if(attack>0&&t!==q.lastTime){
  const a=d3BladeSample(root,q.tip,style,t),prev=q.samples.at(-1);
  if(prev&&a.point.distanceTo(prev.point)>105)q.samples.length=0;
  if(!prev||a.point.distanceTo(prev.point)>.40||a.base.distanceTo(prev.base)>.40)q.samples.push(a);
 }
 q.lastAttack=attack;q.lastTime=t;
 const cap=d.gpuQuality===0?6:d.gpuQuality===1?8:D3_BLADE_TRAIL_CAP;
 q.samples=q.samples.filter(s=>t-s.time<D3_BLADE_TRAIL_LIFE).slice(-cap);
 const g=q.mesh.geometry,pos=g.attributes.position,uv=g.attributes.trailUV;let n=0;
 const put=(s,outer)=>{
  const age=Math.max(0,Math.min(1,(t-s.time)/D3_BLADE_TRAIL_LIFE));
  // The older strip narrows around the actual blade tip; no ground stamp.
  const v=outer?s.point:s.base.clone().lerp(s.point,age*.57);
  pos.setXYZ(n,v.x,v.y,v.z);uv.setXY(n,outer?1:0,age);n++;
 };
 for(let i=1;i<q.samples.length;i++){
  const a=q.samples[i-1],b=q.samples[i];
  if(a.point.distanceToSquared(b.point)<.04)continue;
  put(a,false);put(a,true);put(b,true);put(a,false);put(b,true);put(b,false);
 }
 g.setDrawRange(0,n);pos.needsUpdate=true;uv.needsUpdate=true;q.mesh.visible=n>0;
}
