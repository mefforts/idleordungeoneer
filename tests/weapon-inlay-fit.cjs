// Check occupied surfaces and skin weights on both compressed native
// catalogs. The visible front and back can be different materials.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..');
const source=id=>fs.readFileSync(path.join(root,'src',id+'.js'),'utf8');
const bytes=name=>fs.readFileSync(path.join(root,'assets/sculpture',name));
const manifest=JSON.parse(bytes('manifest.json'));
const app={atob,document:{getElementById:()=>({textContent:bytes('shared-images.bin').toString('base64'),remove(){}})}};
vm.createContext(app);
vm.runInContext(source('combat-sculpture').split('const D3_SCULPTURE_FLOORS')[0],app);
const surfaces=vm.runInContext(source('weapon-inlay')+'\nD3_INLAY_SURFACES;',app);

function catalog(id){
 const packed=zlib.gunzipSync(bytes(id+'.glb.gz'));
 const raw=app.d3SculptureRestore(packed.buffer.slice(packed.byteOffset,packed.byteOffset+packed.byteLength));
 const file=Buffer.from(raw),size=file.readUInt32LE(12);
 assert.equal(crypto.createHash('sha256').update(file).digest('hex'),manifest[id].restoredSha256);
 const doc=JSON.parse(file.toString('utf8',20,20+size));
 function read(index){
  const a=doc.accessors[index],view=doc.bufferViews[a.bufferView];
  const T={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType];
  const dim={SCALAR:1,VEC3:3,VEC4:4,MAT4:16}[a.type];
  assert(T&&dim&&!view.byteStride&&!a.sparse&&!a.normalized);
  return new T(raw,28+size+(view.byteOffset||0)+(a.byteOffset||0),dim*a.count);
 }
 return {doc,read};
}

function check({doc,read},slot,sign){
 const [eligible,x0,y0,w,h,channel]=surfaces[slot];
 const node=doc.nodes.find(n=>n.extras?.asset_set==='weapons'&&n.extras.equip_slot===slot);
 const skin=doc.skins[node.skin],joints=skin.joints.map(i=>doc.nodes[i].name);
 const socket=slot==='bow'||slot==='shield'?'weapon.L':'weapon.R';
 const bind=read(skin.inverseBindMatrices),offset=16*joints.indexOf(socket);
 const frame=[1,0,0,0,0,1,0,0,0,0,1,0,socket==='weapon.L'?-.436:.436,-.913,-.05,1];
 assert(offset>=0&&frame.every((v,i)=>Math.abs(bind[offset+i]-v)<.00001));
 const bone=slot==='bow'?(sign>0?'bow.limb.upper':'bow.limb.lower'):socket;
 const rays=[];
 for(const side of [-1,1])for(let i=0;i<7;i++)for(let j=0;j<11;j++){
  const v=(-.9+.173*j)*h;
  const u=side*(channel+.08+(.815-channel)*i/6)*w;
  const x=x0+u+(slot==='glaive'?.201*v:0),y=sign*(y0+v);
  rays.push({x,y,u,v});
 }
 for(const m of doc.meshes[node.mesh].primitives){
  const name=doc.materials[m.material].name,ids=read(m.indices);
  const pos=read(m.attributes.POSITION),index=read(m.attributes.JOINTS_0),weight=read(m.attributes.WEIGHTS_0);
  const verts=Array.from({length:pos.length/3},(_,i)=>{
   let influence=0;
   for(let j=4*i;j<4*i+4;j++)if(joints[index[j]]===bone)influence+=weight[j];
   return [pos[i*3]*1000,pos[i*3+1]*1000-913,pos[i*3+2]*1000-50,influence];
  });
  for(let t=0;t<ids.length;t+=3){
   const a=verts[ids[t]],b=verts[ids[t+1]],c=verts[ids[t+2]];
   if(Math.max(a[1],b[1],c[1])<sign*y0-h||Math.min(a[1],b[1],c[1])>sign*y0+h)continue;
   const x=b[0]-a[0],y=b[1]-a[1],s=c[0]-a[0],r=c[1]-a[1],det=x*r-y*s;
   if(Math.abs(det)<1e-7)continue;
   for(const ray of rays){
    const dx=ray.x-a[0],dy=ray.y-a[1],p=(dx*r-dy*s)/det,q=(dy*x-dx*y)/det;
    if(p<0||q<0||p+q>1)continue;
    const value=i=>a[i]*(1-p-q)+p*b[i]+q*c[i];
    const hit={name,z:value(2),weight:value(3)};
    if(!ray.front||hit.z>ray.front.z)ray.front=hit;
    if(!ray.back||hit.z<ray.back.z)ray.back=hit;
   }
  }
 }
 for(const ray of rays){
  const {front,back,u,v}=ray;
  assert(front&&back&&front.z>back.z,slot+' missing surface');
  const occupied=slot==='shield'?[front]:[front,back];
  for(const hit of occupied){
   assert(eligible.test(hit.name),slot+' reached '+hit.name);
   assert(hit.weight>.995,slot+' left '+bone);
  }
  if(slot==='shield'){
   const crown=.21*Math.abs(u)-.1*v;
   assert(front.z+crown>96&&back.z+crown<88,'shield engraving passed through the shell');
  }
 }
 return rays.length;
}

assert.equal(Object.keys(surfaces).length,6);
for(const name of ['hero','heroCombat']){
 const data=catalog(name);
 let total=0;
 for(const slot of Object.keys(surfaces))total+=check(data,slot,1);
 total+=check(data,'bow',-1);
 console.log(name,total,'inlay rays across six native weapons');
}
