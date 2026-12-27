// Restore the shipped Grove gallery. Protect its proportions, material
// flags, double-tier budget and light visibility from the mobile viewpoint.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p));
const asset=p=>read('assets/sculpture/'+p);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(asset('manifest.json')).grove;
const gz=asset('grove.glb.gz');assert.equal(sha(gz),meta.sha256);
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
  const size=({VEC3:3,SCALAR:1})[a.type],T=({5126:Float32Array,5123:Uint16Array,5125:Uint32Array})[a.componentType];
  assert(size&&T&&!v.byteStride);
  return new T(glb.buffer,glb.byteOffset+offset+(v.byteOffset||0)+(a.byteOffset||0),size*a.count);
}
function readTier(t,spec){
  const parts=doc.meshes[t.mesh].primitives;
  assert.equal(parts.length,6);
  const list=parts.map(p=>{
    const material=doc.materials[p.material],v=data(p.attributes.POSITION),rgb=data(p.attributes.COLOR_0),faces=data(p.indices);
    const e=material.emissiveFactor||[0,0,0],light=e.some(c=>c>.08);
    if(light)assert(e[0]>.75&&e[1]>.27&&e[2]<.08);
    if(material.name.endsWith('stone')||material.name.endsWith('wood')){
      assert(material.normalTexture&&material.pbrMetallicRoughness.baseColorTexture,'missing Grove texture maps');
      assert(doc.accessors[p.attributes.TEXCOORD_0]?.count===v.length/3);
    }
    assert.equal(v.length,rgb.length);
    assert(v.every(Number.isFinite)&&rgb.every(c=>c>=0&&c<=1));
    // No unpainted vertices or per-loop accumulation on a shared swatch.
    for(let i=0;i<rgb.length;i+=3)assert(Math.max(rgb[i],rgb[i+1],rgb[i+2])>.005,'lost vertex pigment');
    assert(faces.every(i=>i<v.length/3));assert.equal(faces.length%3,0);
    const cloth=material.name.endsWith('Torn pennant');
    if(cloth)assert(rgb.some((c,i)=>i%3===0&&c>.28&&rgb[i+1]<.08),'lost scarlet dye');
    return {light,cloth,v,faces};
  });
  assert.equal(list.filter(a=>a.light).length,1);
  const total=list.reduce((s,m)=>s+m.faces.length/3,0);
  const lod=t.extras.sculpture_lod;
  assert(total<=spec[lod]);
  const bounds=pieces=>{
    const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
    for(const {v} of pieces)for(let j=0;j<v.length;j++){
      min[j%3]=Math.min(min[j%3],v[j]);max[j%3]=Math.max(max[j%3],v[j]);
    }
    return [...min,...max];
  };
  const box=bounds(list),bulb=bounds(list.filter(p=>p.light));
  box.forEach((v,i)=>assert(Math.abs(v-spec.box[i])<.018,'retain visual bounds '+spec.name+' '+lod+' '+i+' '+v));
  const center=bulb.slice(0,3).map((c,i)=>(c+bulb[i+3])/2);
  assert(Math.abs(center[0]+.096)<.03&&Math.abs(center[1]-1.334)<.04&&Math.abs(center[2]-.286)<.03);
  const fabric=bounds(list.filter(p=>p.cloth));
  assert(fabric[0]<-1.05&&fabric[3]>.9&&fabric[4]-fabric[1]>.7,'cloth should frame both jambs');
  return {list,total,lod};
}
// Width and depth scale compensate for the bounded aspect blend in the
// three-dimensional scenery loader. These are world-space camera rays.
function sight(tier,spec,angle){
  const cos=Math.cos(angle),sin=Math.sin(angle),up=Math.cos(Math.PI*.18),down=Math.sin(Math.PI*.18);
  const project=(u,v,w)=>{
    const x=u*spec.width,z=w*spec.depth,d=z*cos-x*sin;
    return [x*cos+z*sin,v*up-d*down,v*down+d*up];
  };
  const probes=[];
  function place(u,v,w,group){
    const [x,y]=project(u,v,w);
    probes.push({x,y,group});
  }
  for(let i=-4;i<=4;i++)for(let j=-4;j<=4;j++){
    place(-.096+i*.019,1.315+j*.02,.395,0);
    place(-.866+i*.021,1.067+j*.037,.454,1);
    place(.636+i*.021,1.067+j*.037,.488,2);
  }
  const X=probes.map(p=>p.x),Y=probes.map(p=>p.y);
  const xmin=Math.min(...X),xmax=Math.max(...X),ymin=Math.min(...Y),ymax=Math.max(...Y);
  for(const {v,faces,light,cloth} of tier.list){
    const vertices=[];
    for(let i=0;i<v.length;i+=3)vertices.push(project(v[i],v[i+1],v[i+2]));
    for(let i=0;i<faces.length;i+=3){
      const [x,y,z]=vertices[faces[i]],[a,b,c]=vertices[faces[i+1]],[d,e,f]=vertices[faces[i+2]];
      const l=Math.min(x,a,d),r=Math.max(x,a,d),lo=Math.min(y,b,e),hi=Math.max(y,b,e);
      if(l>xmax||r<xmin||lo>ymax||hi<ymin)continue;
      const det=(a-x)*(e-y)-(d-x)*(b-y);
      if(det<1e-10)continue;
      for(const q of probes){
        if(q.x<l||q.x>r||q.y<lo||q.y>hi)continue;
        const u=((q.x-x)*(e-y)-(q.y-y)*(d-x))/det;
        const v=((q.y-y)*(a-x)-(q.x-x)*(b-y))/det;
        if(u<0||v<0||u+v>1)continue;
        const hit=z+u*(c-z)+v*(f-z);
        if(q.hit===undefined||hit>q.hit){q.hit=hit;q.light=light;q.cloth=cloth}
      }
    }
  }
  const scores=[0,1,2].map(group=>{
    const rays=probes.filter(q=>q.group===group);
    return Math.round(100*rays.filter(q=>group?q.cloth:q.light).length/rays.length);
  });
  console.log(spec.name,tier.lod,tier.total,angle,'acorn and pennant visibility %',scores);
  return scores;
}
const spec={name:'weathered_shrine',near:10907,far:3866,width:.903,depth:.744,
  box:[-1.10557,.00712,-.61659,.95098,2.33048,.81843]};
const gate=doc.nodes.find(n=>n.extras?.landmark===spec.name);
assert(gate?.extras?.scarlet_vow);
const tiers=gate.children.map(i=>doc.nodes[i]);
assert.deepEqual(tiers.map(t=>t.extras.sculpture_lod).sort(),['far','near']);
for(const t of tiers){
  const tier=readTier(t,spec);
  for(const angle of [.11,-.18,.21]){
    const [glass,left,right]=sight(tier,spec,angle);
    assert(glass>=82&&Math.min(left,right)>=65,'retain the acorn and both pennants');
  }
}
