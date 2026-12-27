// The earring, crown pigment material, head joint, and every other piece of
// equipment stay with the native rig. Only the selected lock surface changes.
const D3_CREST_CACHE=new WeakMap();
function d3HairGeometry(base,encoded){
 const binary=atob(encoded),raw=Uint8Array.from(binary,c=>c.charCodeAt(0));
 const bytes=new DataView(raw.buffer),sections=bytes.getUint16(0,true);
 const count=bytes.getUint16(2,true),triangles=bytes.getUint16(4,true);
 if(count>16000||triangles>30000||sections>64||6+2*sections+11*count!==raw.length)throw Error('Invalid haircut table');
 const positions=new Float32Array(3*count),normals=new Float32Array(3*count);
 const colors=new Float32Array(3*count),indices=new Uint16Array(3*triangles);
 const weights=new Float32Array(4*count),bones=new Uint16Array(4*count);
 const head=base.attributes.skinIndex.getX(0);
 let start=0,w=0;
 for(let k=0;k<sections;k++){
  const rows=raw[6+k*2],cols=raw[7+k*2]&127,reverse=!!(raw[7+k*2]&128);
  const push=(a,b,c,flip=reverse)=>{
   indices[w++]=flip?c:a;indices[w++]=b;indices[w++]=flip?a:c;
  };
  if(rows<2||cols<3||start+rows*cols>count)throw Error('Invalid haircut section');
  for(let i=0;i<rows-1;i++){
   const row=start+i*cols;
   for(let j=0;j<cols;j++){
    const a=row+j,b=row+(j+1)%cols;
    push(a,b,b+cols);push(a,b+cols,a+cols);
   }
  }
  for(let end=reverse?1:0;end<=1;end++){
   const p=start+(rows-1)*cols*end;
   for(let j=1;j<cols-1;j++)push(p,p+j,p+j+1,!!end===reverse);
  }
  start+=rows*cols;
 }
 if(start!==count||w!==indices.length)throw Error('Incomplete haircut surface');
 for(let i=0,p=6+2*sections;i<count;i++,p+=11){
  const j=i*3;
  positions[j]=bytes.getInt16(p,true)/65536;
  positions[j+1]=bytes.getInt16(p+2,true)/65536+1.75;
  positions[j+2]=bytes.getInt16(p+4,true)/65536;
  let x=bytes.getInt8(p+6)/127,y=bytes.getInt8(p+7)/127;
  const z=1-Math.abs(x)-Math.abs(y),t=Math.max(-z,0);
  x+=x>=0?-t:t;y+=y>=0?-t:t;
  const inv=1/Math.hypot(x,y,z);
  normals[j]=x*inv;normals[j+1]=y*inv;normals[j+2]=z*inv;
  for(let d=0;d<3;d++)colors[j+d]=(raw[p+8+d]/255)**2;
  bones[i*4]=head;weights[i*4]=1;
 }
 const geo=new THREE.BufferGeometry();
 geo.setIndex(new THREE.BufferAttribute(indices,1));
 for(const [key,array,size] of [['position',positions,3],['normal',normals,3],['color',colors,3],['skinIndex',bones,4],['skinWeight',weights,4]]){
  geo.setAttribute(key,new THREE.BufferAttribute(array,size));
 }
 geo.computeBoundingBox();geo.computeBoundingSphere();
 return geo;
}
function d3HairFit(root,spec,combat=false){
 const style=spec.look?.hair;
 if(spec.helmet||!Number.isInteger(style)||style<1||style>5||typeof D3_CREST_CUTS==='undefined')return;
 const encoded=D3_CREST_CUTS[style]?.[combat?1:0];if(!encoded)return;
 const hair=root.userData.slots.find(s=>s.visible&&s.userData.asset_set==='base'&&s.userData.equip_slot==='hair');
 if(!hair)return;
 hair.traverse(mesh=>{
  if(!mesh.isSkinnedMesh||!mesh.material?.name.toLowerCase().includes('charcoal ink hair'))return;
  const base=mesh.geometry;
  let variants=D3_CREST_CACHE.get(base);
  if(!variants){variants=new Map();D3_CREST_CACHE.set(base,variants);}
  if(!variants.has(style))variants.set(style,d3HairGeometry(base,encoded));
  mesh.geometry=variants.get(style);
  mesh.boundingBox=mesh.boundingSphere=null;
 });
}
