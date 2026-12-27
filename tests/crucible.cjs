// Verify both tiers of the restored Embervault pair. Cast through the
// open hearth and along the suspended stream from the real approach angles.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p));
const asset=p=>read('assets/sculpture/'+p);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(asset('manifest.json')).foundry;
const gz=asset('foundry.glb.gz');assert.equal(sha(gz),meta.sha256);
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
  assert.equal(parts.length,5);
  const list=parts.map(p=>{
    const material=doc.materials[p.material],v=data(p.attributes.POSITION),rgb=data(p.attributes.COLOR_0),faces=data(p.indices);
    const e=material.emissiveFactor||[0,0,0],light=e[0]>.75&&e[1]>.02&&e[2]<.06;
    assert.equal(v.length,rgb.length);
    assert(v.every(Number.isFinite)&&rgb.every(c=>c>=0&&c<=1));
    // No unpainted vertices or per-loop accumulation on a shared swatch.
    for(let i=0;i<rgb.length;i+=3)assert(Math.max(rgb[i],rgb[i+1],rgb[i+2])>.005,'lost vertex pigment');
    assert(faces.every(i=>i<v.length/3));assert.equal(faces.length%3,0);
    return {light,v,faces};
  });
  assert.equal(list.filter(a=>a.light).length,2);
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
  box.forEach((v,i)=>assert(Math.abs(v-spec.box[i])<.011,'retain visual bounds '+spec.name+' '+lod+' '+i+' '+v));
  const center=bulb.slice(0,3).map((c,i)=>(c+bulb[i+3])/2);
  assert(Math.abs(center[0])<.08&&Math.abs(center[1]-spec.emitter)<.08&&center[2]>.11);
  return {list,total,lod,center};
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
  for(let i=-7;i<=7;i++)for(let j=-2;j<=2;j++){
    place(i*.043,.411+.017*j,.832*spec.bed,0);
    if(spec.name==='iron_furnace')place(i*.044,.903+.055*j,.44,1);
    else place(.011+.021*j,1.026+.073*i,.717,1);
  }
  const X=probes.map(p=>p.x),Y=probes.map(p=>p.y);
  const xmin=Math.min(...X),xmax=Math.max(...X),ymin=Math.min(...Y),ymax=Math.max(...Y);
  for(const {v,faces,light} of tier.list){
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
        if(q.hit===undefined||hit>q.hit){q.hit=hit;q.light=light}
      }
    }
  }
  const scores=[0,1].map(group=>{
    const rays=probes.filter(q=>q.group===group);
    return Math.round(100*rays.filter(q=>q.light).length/rays.length);
  });
  console.log(spec.name,tier.lod,tier.total,angle,'molten bed and core %',scores);
  return scores;
}
for(const spec of [
  {name:'iron_furnace',near:18500,far:6289,angles:[.16,-.16,-.22],width:.809,depth:.798,bed:1.,emitter:.92,
    box:[-1.278,.0008,-.96344,1.278,3.29149,.98952]},
  {name:'smelting_furnace',near:12752,far:5482,angles:[-.31,.12,.17],width:.79,depth:.784,bed:.75,emitter:1.0,
    box:[-1.08299,.00015,-.82676,1.08553,2.76082,.83213]}
]){
  const furnace=doc.nodes.find(n=>n.extras?.landmark===spec.name);
  assert(furnace?.extras?.coalwing);
  const tiers=furnace.children.map(i=>doc.nodes[i]);
  assert.deepEqual(tiers.map(t=>t.extras.sculpture_lod).sort(),['far','near']);
  for(const t of tiers){
    const tier=readTier(t,spec);
    for(const angle of spec.angles){
      const [bed,core]=sight(tier,spec,angle);
      assert(bed>=90,'expose the hot ingot bed');
      assert(core>=80,'retain a readable source of light');
    }
  }
}
