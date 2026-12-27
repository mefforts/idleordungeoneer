// Original fitted garments share the armature, weapons and lighting with
// the native hero. Decode byte tables with their hero level of detail, and
// create geometry only for a class the player actually selects.
const D3_REGALIA_CACHE=new WeakMap();
function d3RegaliaCatalog(type){
 if(type==='magic'&&typeof D3_MAGE_MESH!=='undefined')return D3_MAGE_MESH;
 if(type==='ranged'&&typeof D3_RANGER_MESH!=='undefined')return D3_RANGER_MESH;
 if(type==='melee'&&typeof D3_KNIGHT_MESH!=='undefined')return D3_KNIGHT_MESH;
 return null;
}
async function d3RegaliaUnpack(source){
 const binary=atob(source.data),compressed=new Uint8Array(binary.length);
 for(let i=0;i<binary.length;i++)compressed[i]=binary.charCodeAt(i);
 const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
 const src=new Uint8Array(await new Response(stream).arrayBuffer());
 const n=src[0]+256*src[1],header=2+7*n,vertices=(src.length-header)/16;
 if(!n||n>2048||vertices<=0||!Number.isInteger(vertices)||vertices>100000)throw Error('Invalid outfit table');
 // Undo the byte transpose of the sixteen-byte position, pigment and skin records.
 const raw=new Uint8Array(src.length);
 raw.set(src.subarray(0,header));
 for(let j=0;j<16;j++){
  const base=header+j*vertices;
  for(let i=0;i<vertices;i++)raw[header+16*i+j]=src[base+i];
 }
 source.raw=raw;
}
async function d3RegaliaPrepare(key){
 const catalogs=['magic','ranged','melee'].map(d3RegaliaCatalog).filter(Boolean);
 await Promise.all(catalogs.map(catalog=>{
  const source=catalog.detail[key==='heroCombat'?1:0];
  if(!source.ready)source.ready=d3RegaliaUnpack(source);
  return source.ready;
 }));
}
// The long coat, split tabard and short mantle can all pool on a knockdown.
// Include the upper rows of the cape where it folds under the falling shoulders.
// Project surplus length radially over the floor using the final skinned pose.
function d3RegaliaGround(mat){
 const before=mat.onBeforeCompile.bind(mat),key=mat.customProgramCacheKey();
 mat.onBeforeCompile=(shader,renderer)=>{
  before(shader,renderer);
  shader.vertexShader=shader.vertexShader.replace('#include <skinning_vertex>',`#include <skinning_vertex>
  if(transformed.y<.052){
   float slack=.052-transformed.y;
   float fold=.044*slack/(.044+slack);
   vec2 away=transformed.xz/max(.085,length(transformed.xz));
   transformed.xz+=away*((slack-fold)*.84);
   transformed.y=.052-fold;
  }`);
 };
 mat.customProgramCacheKey=()=>key+':pooled-train-2';
}
function d3RegaliaTable(catalog,rig,combat){
 const source=catalog.detail[combat?1:0];
 const canon=name=>name.replace(/[^a-zA-Z0-9]/g,'');
 const ids=new Map(rig.skeleton.bones.map((bone,i)=>[canon(bone.name),i]));
 const joints=source.bones.map(n=>ids.get(canon(n)));
 if(joints.some(i=>i==null))throw Error('Unmatched outfit joint');
 const raw=source.raw,view=new DataView(raw.buffer);
 const count=view.getUint16(0,true),colors=Object.keys(catalog.palette);
 if(count>2048)throw Error('Outfit panel limit exceeded');
 let p=2,offset=2+count*7;
 const groups=new Map();
 for(let i=0;i<count;i++){
  const mat=colors[raw[p++]],cols=raw[p++],rows=raw[p++],flags=raw[p++],tier=raw[p++];
  const du=raw[p++]/16,dv=raw[p++]/16,hat=!!(flags&4),wrap=!!(flags&1),flip=!!(flags&2);
  const key=mat+'|'+hat;
  if(!mat||cols<2||rows<2||flags>7||tier<1||tier>3||offset+16*cols*rows>raw.length)throw Error('Invalid outfit panel');
  if(!groups.has(key))groups.set(key,{mat,hat,panels:[],vertices:0,triangles:0});
  const g=groups.get(key);
  g.panels.push({cols,rows,p:offset,du,dv,wrap,flip,tier});
  g.vertices+=cols*rows;g.triangles+=2*(rows-1)*(cols-(wrap?0:1));
  offset+=cols*rows*16;
 }
 if(offset!==raw.length)throw Error('Incomplete outfit table');
 const data=[];
 for(const g of groups.values()){
  const n=g.vertices;
  if(n>65535)throw Error('Outfit region is too dense');
  const pos=new Float32Array(3*n),normalColor=new Float32Array(3*n),uv=new Float32Array(2*n);
  const bones=new Uint16Array(4*n),weights=new Float32Array(4*n),index=new Uint16Array(3*g.triangles);
  let v=0,k=0;
  const countAt=[0,0,0,0];
  // Sort each textile once. Additional ranks share the same attribute arrays
  // and draw a longer prefix of its triangles without extra material calls.
  g.panels.sort((a,b)=>a.tier-b.tier);
  for(const q of g.panels){
   let offset=q.p,span=q.cols-(q.wrap?0:1);
   for(let row=0;row<q.rows;row++)for(let col=0;col<q.cols;col++,v++,offset+=16){
    const j=3*v;
    pos[j]=view.getInt16(offset,true)/24576;
    pos[j+1]=view.getInt16(offset+2,true)/24576+1;
    pos[j+2]=view.getInt16(offset+4,true)/24576;
    uv[v*2]=q.du*col/span;uv[v*2+1]=q.dv*row/(q.rows-1);
    let remaining=255;
    for(let a=0;a<4;a++){
     const joint=joints[raw[offset+9+a]];
     if(joint===undefined)throw Error('Invalid outfit palette index');
     bones[v*4+a]=joint;
     if(a<3){
      normalColor[j+a]=(raw[offset+6+a]/255)**2;
      const w=raw[offset+13+a];remaining-=w;weights[v*4+a]=w/255;
     }else weights[v*4+a]=remaining/255;
    }
    if(remaining<0)throw Error('Invalid outfit binding');
    if(row===q.rows-1||col===span)continue;
    const b=col+1===q.cols?v+1-q.cols:v+1,d=v+q.cols,c=b+q.cols;
    index[k++]=v;index[k++]=q.flip?c:b;index[k++]=q.flip?b:c;
    index[k++]=v;index[k++]=q.flip?d:c;index[k++]=q.flip?c:d;
   }
   countAt[q.tier]=k;
  }
  const geo=new THREE.BufferGeometry();
  for(const [key,array,width] of [['position',pos,3],['color',normalColor,3],['uv',uv,2],['skinIndex',bones,4],['skinWeight',weights,4]]){
   geo.setAttribute(key,new THREE.BufferAttribute(array,width));
  }
  geo.setIndex(new THREE.BufferAttribute(index,1));geo.computeVertexNormals();geo.computeBoundingSphere();
  const stages=[];
  for(let i=1;i<=3;i++){
   const size=countAt[i]||countAt[i-1];
   countAt[i]=size;
   if(size===0)continue;
   if(size===k){stages[i]=geo;continue;}
   if(size===countAt[i-1]){stages[i]=stages[i-1];continue;}
   const variant=new THREE.BufferGeometry();
   for(const [name,attr] of Object.entries(geo.attributes))variant.setAttribute(name,attr);
   variant.setIndex(new THREE.BufferAttribute(index.subarray(0,size),1));
   variant.boundingSphere=geo.boundingSphere.clone();
   stages[i]=variant;
  }
  data.push({mat:g.mat,hat:g.hat,stages});
 }
 return data;
}
function d3RegaliaMaterial(u,key,palette,tier,combat,source){
 const [template]=palette[key],shade=new THREE.Color('#'+palette[key][tier]);
 const average={Cloth:0x3d4552,Brass:0x947047,Silver:0xa6abab,Leather:0x473029};
 const authored=new THREE.Color(average[template]);
 const metal=template==='Brass'||template==='Silver';
 // Keep the original embossing and weave. Normalize the dyed threads
 // independently of the armor slot which originally supplied this texture.
 if(source?.map){
  for(const c of ['r','g','b'])shade[c]/=Math.max(.015,authored[c]);
 }
 const mat=new THREE.MeshStandardMaterial({
  name:'Regalia '+key,color:shade,vertexColors:true,side:THREE.DoubleSide,
  map:source?.map||null,normalMap:source?.normalMap||null,
  roughness:metal?.38:.75,metalness:metal?.63:0
 });
 if(key==='glass'){
  mat.metalness=.22;mat.roughness=.24;
  mat.emissive.set('#'+palette[key][tier]).multiplyScalar(.28);
 }
 if(mat.normalMap)mat.normalScale.setScalar(metal?.41:.53);
 d3SculptureActorLight(mat,combat,true,u.response);
 u.ownedMaterials.add(mat);
 return mat;
}
// Only the matching open headpieces have room for the fitted temple locks.
// The existing cropped crown stays hidden, and the selected full haircut
// remains intact to resume when the player takes the headpiece off.
function d3RegaliaFringe(u,spec,combat,base,group,cache){
 if(!group||typeof D3_REGALIA_FRINGE==='undefined'||typeof d3HairGeometry!=='function')return;
 const hair=u.slots.find(o=>o.userData.asset_set==='base'&&o.userData.equip_slot==='hair');
 let template;
 hair?.traverse(o=>{if(o.isSkinnedMesh&&/charcoal ink hair/i.test(o.material?.name))template=o;});
 if(!template)return;
 if(!cache.has('fringe'))cache.set('fringe',d3HairGeometry(template.geometry,D3_REGALIA_FRINGE[combat?1:0]));
 const geo=cache.get('fringe');
 const mat=template.material.clone();
 d3SculptureHairTint(mat,spec.look.hairColor);
 d3SculptureActorLight(mat,combat,true,u.response);
 mat.color.multiplyScalar(combat?1.20:1.10);u.ownedMaterials.add(mat);
 const item=new THREE.SkinnedMesh(geo,mat);
 item.name='Fitted temple locks';item.userData.forelock=true;
 item.bind(base.skeleton,base.bindMatrix);item.frustumCulled=false;item.receiveShadow=true;
 u.shadowMeshes.push(item);group.add(item);
}
function d3RegaliaFit(root,spec,combat=false){
 const [type,rank]=spec.kit.split('_'),tier=Number(rank);
 const catalog=d3RegaliaCatalog(type);
 if(!catalog?.detail[combat?1:0]?.raw||!Number.isInteger(tier)||tier<1||tier>3)return;
 const u=root.userData;
 let base=null;
 const source=new Map();
 u.rig.traverse(o=>{
  if(!o.isSkinnedMesh)return;
  if(!base)base=o;
  if(o.material?.name)source.set(o.material.name,o.material);
 });
 if(!base)return;
 let cache=D3_REGALIA_CACHE.get(base.geometry);
 if(!cache){cache=new Map();D3_REGALIA_CACHE.set(base.geometry,cache);}
 if(!cache.has(type))cache.set(type,d3RegaliaTable(catalog,base,combat));
 const parts=cache.get(type),dyes=new Map(),groups=new Map();
 let trainDepth;
 if(catalog.train&&THREE.MeshDepthMaterial){
  trainDepth=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide});
  d3RegaliaGround(trainDepth);u.ownedMaterials.add(trainDepth);
 }
 for(const q of parts){
  const geo=q.stages[tier];
  if(!geo||q.hat&&!spec.helmet)continue;
  if(!dyes.has(q.mat)){
   const sample=source.get(catalog.palette[q.mat][0]);
   const mat=d3RegaliaMaterial(u,q.mat,catalog.palette,tier,combat,sample);
   if(catalog.train)d3RegaliaGround(mat);
   dyes.set(q.mat,mat);
  }
  const item=new THREE.SkinnedMesh(geo,dyes.get(q.mat));
  item.bind(base.skeleton,base.bindMatrix);
  if(trainDepth)item.customDepthMaterial=trainDepth;
  item.frustumCulled=false;item.receiveShadow=true;u.shadowMeshes.push(item);
  item.name='Regalia '+type+' '+q.mat;
  const slot=q.hat?'headgear':'chest';
  if(!groups.has(slot)){
   const group=new THREE.Group();
   group.userData={asset_set:type,equip_slot:slot,regalia:true};groups.set(slot,group);
  }
  groups.get(slot).add(item);
 }
 for(const slot of u.slots){
  if(catalog.replace.includes(slot.userData.equip_slot)&&slot.userData.asset_set!=='base')slot.visible=false;
 }
 if(spec.helmet&&(type==='magic'||type==='ranged'||type==='melee'))d3RegaliaFringe(u,spec,combat,base,groups.get('headgear'),cache);
 for(const group of groups.values()){u.rig.add(group);u.slots.push(group);}
}
