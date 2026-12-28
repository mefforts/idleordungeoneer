// Restore exactly the bytes used by the standalone game. Check that the
// recumbent knight remains dark and the five amber tapers stay distinct.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p));
const asset=p=>read('assets/sculpture/'+p);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(asset('manifest.json')).landmarks;
const gz=asset('landmarks.glb.gz');assert.equal(sha(gz),meta.sha256);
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
function data(i){
  const a=doc.accessors[i],v=doc.bufferViews[a.bufferView];
  const size=({VEC2:2,VEC3:3,SCALAR:1})[a.type],T=({5126:Float32Array,5123:Uint16Array,5125:Uint32Array})[a.componentType];
  assert(size&&T&&!v.byteStride);
  return new T(glb.buffer,glb.byteOffset+offset+(v.byteOffset||0)+(a.byteOffset||0),size*a.count);
}

assert.equal(packed.toString("ascii",0,4),"BGL3");
assert.equal(meta.sharedImageCount,packed.readUInt32LE(8));
assert.equal(doc.nodes.filter(n=>n.extras?.landmark).length,19);

function readMesh(tier){
  return doc.meshes[tier.mesh].primitives.map(p=>{
    const material=doc.materials[p.material];
    const e=material.emissiveFactor||[0,0,0],light=e.some(x=>x>.08);
    if(light) assert(e[0]>.8&&e[1]>.16&&e[2]<.05);
    assert(!material.extras?.vigilFire);
    const v=data(p.attributes.POSITION),paint=data(p.attributes.COLOR_0),faces=data(p.indices);
    assert.equal(v.length,paint.length);
    assert(v.every(Number.isFinite)&&paint.every(c=>c>=0&&c<=1));
    assert(faces.length>=3&&faces.length%3===0&&faces.every(i=>i<v.length/3));
    return {light,v,faces,paint,material};
  });
}
function box(parts){
  const lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x);
  for(const {v} of parts) for(let i=0;i<v.length;i++){
    const k=i%3;
    lo[k]=Math.min(lo[k],v[i]);hi[k]=Math.max(hi[k],v[i]);
  }
  return [...lo,...hi];
}
function checkLight(parts){
  const lights=parts.filter(p=>p.light);
  assert.equal(lights.length,1);
  const [x0,y0,z0,x1,y1,z1]=box(lights);
  assert(y0>.54&&y1>.91&&x1-x0>.31&&z1-z0>.17);
  assert(Math.abs(x1+x0)<.17&&Math.abs(z1+z0)<.17);
  // Split at disconnected geometric islands, welding per-face normals at
  // matching positions. Include indexed vertices only.
  const {v,faces}=lights[0],sets=new Map();
  const point=i=>[v[3*i],v[3*i+1],v[3*i+2]];
  const key=i=>point(i).join(',');
  for(let i=0;i<faces.length;i+=3){
    const keys=[key(faces[i]),key(faces[i+1]),key(faces[i+2])];
    const combined=new Set(keys);
    for(const k of keys) for(const x of sets.get(k)||[]) combined.add(x);
    for(const k of combined) sets.set(k,combined);
  }
  const flames=[...new Set(sets.values())];
  assert.equal(flames.length,5);
  const centers=flames.map(group=>{
    const points=[...group].map(k=>k.split(',').map(Number));
    return [0,1,2].map(i=>points.reduce((s,p)=>s+p[i],0)/points.length);
  });
  // At each projected center, is an amber face in front of the bell,
  // wax, neighboring candles and chain?
  const counts=[];
  for(const angle of [-.22,0,.22]){
    const c=Math.cos(angle),s=Math.sin(angle),u=Math.cos(Math.PI*.18),d=Math.sin(Math.PI*.18);
    const project=(x,y,z)=>[x*c+z*s,y*u-(z*c-x*s)*d,y*d+(z*c-x*s)*u];
    const probes=centers.map(p=>({pos:project(...p),depth:-Infinity,amber:false}));
    for(const part of parts){
      const points=[];
      for(let i=0;i<part.v.length;i+=3) points.push(project(part.v[i],part.v[i+1],part.v[i+2]));
      for(let i=0;i<part.faces.length;i+=3){
        const [x,y,z]=points[part.faces[i]],[a,b,h]=points[part.faces[i+1]],[e,f,k]=points[part.faces[i+2]];
        const det=(a-x)*(f-y)-(e-x)*(b-y);
        if(det<1e-10) continue;
        for(const q of probes){
          const [X,Y]=q.pos;
          const m=((X-x)*(f-y)-(Y-y)*(e-x))/det,n=((Y-y)*(a-x)-(X-x)*(b-y))/det;
          if(m<0||n<0||m+n>1) continue;
          const depth=z+m*(h-z)+n*(k-z);
          if(depth>q.depth){q.depth=depth;q.amber=part.light;}
        }
      }
    }
    counts.push(probes.filter(q=>q.amber).length);
  }
  console.log('Visible taper centers at three camera yaws',counts);
  assert(Math.min(...counts)>=3);
}
for(const spec of [
  {key:"fallen_effigy",box:[-.92960,.00019,-.62030,.91491,.67089,.59680],near:9800,far:3332},
  {key:"votive_candles",box:[-.51716,.00093,-.39121,.51716,.96739,.39140],near:5000,far:1700}
]){
  const root=doc.nodes.find(n=>n.extras?.landmark===spec.key);
  assert(root.extras.procession>=50);
  const children=root.children.map(i=>doc.nodes[i]);
  assert.deepEqual(children.map(n=>n.extras.sculpture_lod).sort(),["far","near"]);
  for(const node of children){
    const lod=node.extras.sculpture_lod,parts=readMesh(node),bounds=box(parts);
    const total=parts.reduce((n,p)=>n+p.faces.length/3,0);
    console.log(spec.key,lod,total,'triangles',parts.length,'draws',bounds.map(x=>x.toFixed(4)));
    assert(total<=spec[lod]&&total>=spec[lod]*.65);
    assert.equal(parts.length,4);
    bounds.forEach((n,i)=>assert(Math.abs(n-spec.box[i])<(lod==='near' ? .014 : .042),spec.key+' envelope '+lod+' '+i));
    if(spec.key==='fallen_effigy'){
      assert(parts.every(p=>!p.light));
      const velvet=parts.find(p=>p.material.name==='Requiem • Faded pall');
      assert(velvet&&velvet.paint.some(x=>x<.04)&&velvet.paint.some(x=>x>.1));
    }else checkLight(parts);
  }
}
