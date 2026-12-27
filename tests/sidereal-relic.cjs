// Check the actual restored native catalog. The hand, tilted meridian and
// ecliptic must frame a negative space on each side of the visible blue core.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p));
const asset=p=>read('assets/sculpture/'+p);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(asset('manifest.json')).rift;
const gz=asset('rift.glb.gz');assert.equal(sha(gz),meta.sha256);
const packed=zlib.gunzipSync(gz);
const world=vm.createContext({
  atob,Uint8Array,ArrayBuffer,TextDecoder,DataView,
  packed:packed.buffer.slice(packed.byteOffset,packed.byteOffset+packed.length),
  document:{getElementById(){return {textContent:asset('shared-images.bin').toString('base64'),remove(){}}}}
});
vm.runInContext(read('src/combat-sculpture.js').toString(),world);
const glb=Buffer.from(vm.runInContext('d3SculptureRestore(packed)',world));
assert.equal(sha(glb),meta.restoredSha256);assert.equal(glb.length,meta.glbBytes);
const len=glb.readUInt32LE(12),doc=JSON.parse(glb.toString('utf8',20,20+len)),offset=28+len;
const arm=doc.nodes.find(o=>o.extras?.landmark==='armillary');
assert(arm?.extras?.sidereal);
const tiers=arm.children.map(i=>doc.nodes[i]);
assert.deepEqual(tiers.map(t=>t.extras.sculpture_lod).sort(),['far','near']);
function data(i){
  const a=doc.accessors[i],v=doc.bufferViews[a.bufferView];
  const size=({VEC3:3,SCALAR:1})[a.type],T=({5126:Float32Array,5123:Uint16Array,5125:Uint32Array})[a.componentType];
  assert(size&&T&&!v.byteStride);
  return new T(glb.buffer,glb.byteOffset+offset+(v.byteOffset||0)+(a.byteOffset||0),size*a.count);
}
function readTier(t){
  const parts=doc.meshes[t.mesh].primitives;
  assert.equal(parts.length,5);
  const list=parts.map(p=>{
    const material=doc.materials[p.material],v=data(p.attributes.POSITION),rgb=data(p.attributes.COLOR_0),faces=data(p.indices);
    const e=material.emissiveFactor||[0,0,0],light=e[1]>.35&&e[2]>.45;
    assert.equal(v.length,rgb.length);
    assert(v.every(Number.isFinite)&&rgb.every(c=>c>=0&&c<=1));
    assert(faces.every(i=>i<v.length/3));assert.equal(faces.length%3,0);
    return {light,v,faces};
  });
  assert.equal(list.filter(a=>a.light).length,2);
  const total=list.reduce((s,m)=>s+m.faces.length/3,0);
  const lod=t.extras.sculpture_lod;
  assert(total<=(lod==='near'?19000:6458));
  const bounds=pieces=>{
    const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
    for(const {v} of pieces)for(let j=0;j<v.length;j++){
      min[j%3]=Math.min(min[j%3],v[j]);max[j%3]=Math.max(max[j%3],v[j]);
    }
    return [...min,...max];
  };
  const box=bounds(list),bulb=bounds(list.filter(p=>p.light));
  const target=[-1.14204,.00283,-.73133,1.14491,3.30087,.73133];
  box.forEach((v,i)=>assert(Math.abs(v-target[i])<.004,'preserve authored visual extent'));
  const center=bulb.slice(0,3).map((c,i)=>(c+bulb[i+3])/2);
  assert(Math.abs(center[0])<.10&&Math.abs(center[1]-2.19)<.04&&Math.abs(center[2]-.146)<.04);
  return {list,total,lod,center};
}
// Orthographic rays against triangles on either side of the advancing player.
// Ratios include the runtime's bounded aspect blend for this 173.94-high prop.
function sight(tier,angle){
  const cos=Math.cos(angle),sin=Math.sin(angle),up=Math.cos(Math.PI*.18),down=Math.sin(Math.PI*.18);
  const project=(u,v,w)=>{
    const x=u*.897,z=w*1.005,depth=z*cos-x*sin;
    return [x*cos+z*sin,v*up-depth*down,v*down+depth*up];
  };
  const [x0,y0]=project(...tier.center),probes=[];
  for(let i=-4;i<=4;i++)for(let j=-5;j<=5;j++){
    if(Math.abs(i)/4+Math.abs(j)/5<=1)probes.push({x:x0+.047*i,y:y0+.051*j,zone:0});
    for(const side of [-1,1])probes.push({x:x0+side*(.528+.031*i),y:y0+.032*j,zone:side});
  }
  for(const {v,faces,light} of tier.list){
    const vertices=[];
    for(let i=0;i<v.length;i+=3)vertices.push(project(v[i],v[i+1],v[i+2]));
    for(let i=0;i<faces.length;i+=3){
      const [x,y,z]=vertices[faces[i]],[a,b,c]=vertices[faces[i+1]],[d,e,f]=vertices[faces[i+2]];
      const l=Math.min(x,a,d),r=Math.max(x,a,d),lo=Math.min(y,b,e),hi=Math.max(y,b,e);
      if(l>x0+.66||r<x0-.66||lo>y0+.26||hi<y0-.26)continue;
      const det=(a-x)*(e-y)-(d-x)*(b-y);
      if(Math.abs(det)<1e-10)continue;
      for(const q of probes){
        if(q.x<l||q.x>r||q.y<lo||q.y>hi)continue;
        const u=((q.x-x)*(e-y)-(q.y-y)*(d-x))/det;
        const v=((q.y-y)*(a-x)-(q.x-x)*(b-y))/det;
        if(u<0||v<0||u+v>1)continue;
        const hit=z+u*(c-z)+v*(f-z);
        if(q.hit===undefined||hit>q.hit){q.hit=hit;q.light=light}
      }
    }
  }
  const fractions=[0,-1,1].map(zone=>{
    const rays=probes.filter(q=>q.zone===zone);
    return rays.filter(q=>zone?q.hit===undefined:q.light).length/rays.length;
  });
  console.log(tier.lod,tier.total,angle,'core and clear left/right %',fractions.map(f=>Math.round(100*f)));
  assert(fractions[0]>=.9,'crystal must remain visible');
  assert(Math.min(...fractions.slice(1))>.45,'retain negative space on each side');
}
for(const t of tiers){
  const tier=readTier(t);
  for(const angle of [.03,.07,.21])sight(tier,angle);
}
