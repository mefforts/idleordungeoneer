// Workshop geometry in metres, before the hero's yaw. Static parts sharing
// a finish also share a draw. Only moving assemblies get their own pivot.
function laborArtisan(name,angle,texture){
 const group=new THREE.Group(),ink=texture?.naturalWidth?new THREE.Texture(texture):null;
 if(ink){ink.colorSpace=THREE.SRGBColorSpace;ink.needsUpdate=true;ink.anisotropy=2;}
 group.userData.ink=ink;group.rotation.y=angle;group.name=name;
 const p=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),T=Math.PI*2;
 const up=p(0,1,0),out=p(0,0,1),base=p(),layers=new Map();
 function face(a,b,c,tint,finish='oak',gain=1,pivot='frame'){
  const tag=pivot+' '+finish;
  if(!layers.has(tag))layers.set(tag,{xyz:[],pigment:[],uv:[],finish,pivot});
  const l=layers.get(tag),dye=new THREE.Color(tint).multiplyScalar(gain);
  for(const v of [a,b,c]){
   l.xyz.push(v.x,v.y,v.z);l.pigment.push(dye.r,dye.g,dye.b);
   if(finish==='brass'||finish==='slate'){
    const x=.47+.88*v.x+.19*(v.z-.45),y=.08+v.y*.66+.24*(v.z-.45);
    l.uv.push((finish==='brass'?.5:0)+.016+.468*clamp(x,0,1),.016+.468*clamp(y,0,1));
   }
  }
 }
 function quad(a,b,c,d,...finish){face(a,b,c,...finish);face(c,d,a,...finish);}
 function join(rows,tint,finish='oak',pivot='frame',glaze=[],caps=true){
  const n=rows[0].length;
  for(let j=1;j<rows.length;j++){
   const u=rows[j-1],v=rows[j];
   for(let i=0;i<n;i++){
    const t=(i+1)%n;
    quad(u[i],v[i],v[t],u[t],typeof tint==='function'?tint(i,j):tint,finish,glaze[j-1]??1,pivot);
   }
  }
  if(!caps)return;
  const a=rows[0],b=rows.at(-1),c=typeof tint==='function'?tint(0,rows.length-1):tint;
  for(let i=1;i<n-1;i++){
   face(a[0],a[i],a[i+1],c,finish,.63,pivot);face(b[0],b[i+1],b[i],c,finish,1.12,pivot);
  }
 }
 function ring(center,width,depth,n=20,X=p(1,0,0),Z=out,offset=0){
  return Array.from({length:n},(_,i)=>center.clone().addScaledVector(X,Math.cos(T*i/n+offset)*width).addScaledVector(Z,Math.sin(T*i/n+offset)*depth));
 }
 function rod(a,b,r,tint,finish='oak',pivot='frame',end=r,n=8){
  const axis=b.clone().sub(a).normalize(),x=base.clone().crossVectors(axis,Math.abs(axis.y)>.93?out:up).normalize(),z=x.clone().cross(axis);
  join([ring(a,r,r,n,x,z),ring(b,end,end,n,x,z)],tint,finish,pivot);
 }
 function plank(x,y,z,w,h,d,tint,finish='oak',pivot='frame',lean=0){
  const bevel=Math.min(.008,w*.32,d*.32,h*.42);
  function row(v,k){
   const X=w-k,Z=d-k,b=bevel;
   return [[X-b,Z],[-X+b,Z],[-X,Z-b],[-X,-Z+b],[-X+b,-Z],[X-b,-Z],[X,-Z+b],[X,Z-b]].map(([u,t])=>p(x+u+lean*v,y+v,z+t));
  }
  join([row(-h,bevel*.5),row(-h+bevel,0),row(h-bevel,0),row(h,bevel*.5)],tint,finish,pivot,[.57,.89,1.36]);
 }
 function material(finish){
  const gold=finish==='brass',rock=finish==='slate';
  if(finish==='light')return new THREE.MeshBasicMaterial({side:THREE.DoubleSide,vertexColors:true});
  return new THREE.MeshStandardMaterial({side:THREE.DoubleSide,vertexColors:true,map:gold||rock?ink:null,roughness:gold?.4:rock?.68:.82,metalness:gold?.54:rock?.08:.015});
 }
 function finish(){
  for(const [tag,l] of layers){
   const geometry=new THREE.BufferGeometry();
   for(const [attr,arr,count] of [['position',l.xyz,3],['color',l.pigment,3],['uv',l.uv,2]])if(arr.length)geometry.setAttribute(attr,new THREE.Float32BufferAttribute(arr,count));
   geometry.computeVertexNormals();geometry.computeBoundingSphere();
   const mesh=new THREE.Mesh(geometry,material(l.finish));
   mesh.name=tag;mesh.castShadow=mesh.receiveShadow=l.finish!=='light';mesh.userData.pivot=l.pivot;
   group.add(mesh);
  }
  return group;
 }
 return {group,ink,p,up,out,T,face,quad,join,ring,rod,plank,finish};
}
function laborCurve(t,from,to){
 const f=clamp((t-from)/(to-from),0,1);return f*f*(3-2*f);
}
function laborReturn(t,keys){
 return laborCurve(t,keys[0],keys[1])-laborCurve(t,keys[1],keys[2]);
}
