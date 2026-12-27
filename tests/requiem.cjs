// Restore the shipped Crypt gallery. Protect its proportions, material
// flags, double-tier budget and light visibility from the mobile viewpoint.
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
function readTier(t,spec){
  const parts=doc.meshes[t.mesh].primitives;
  assert.equal(parts.length,spec.fire?5:4);
  if(!spec.fire){
    const blocks=parts.find(p=>doc.materials[p.material].name==='Requiem • weathered moonstone');
    const m=doc.materials[blocks.material],stone=doc.materials.find(m=>m.name==='stone_hi');
    // Secondary sculpting reuses the existing gallery maps at both LODs.
    assert.deepEqual(m.normalTexture,stone.normalTexture);
    assert.deepEqual(m.pbrMetallicRoughness.baseColorTexture,stone.pbrMetallicRoughness.baseColorTexture);
    assert.deepEqual(m.pbrMetallicRoughness.metallicRoughnessTexture,stone.pbrMetallicRoughness.metallicRoughnessTexture);
    const uv=data(blocks.attributes.TEXCOORD_0),paint=data(blocks.attributes.COLOR_0);
    assert(uv.every(Number.isFinite)&&uv.some(c=>c<0)&&uv.some(c=>c>1));
    assert(paint.some(c=>c<.12)&&paint.some(c=>c>.5),'preserve the painted shading');
  }
  const list=parts.map(p=>{
    const material=doc.materials[p.material],v=data(p.attributes.POSITION),rgb=data(p.attributes.COLOR_0),faces=data(p.indices);
    const e=material.emissiveFactor||[0,0,0],light=e.some(c=>c>.08);
    assert.equal(material.extras?.vigilFire===true,spec.fire&&light);
    if(light){
      if(spec.fire)assert(e[1]>.3&&e[2]>e[1]&&e[0]<.28);
      else assert(e[0]>.8&&e[1]>.16&&e[2]<.05);
    }
    assert.equal(v.length,rgb.length);
    assert(v.every(Number.isFinite)&&rgb.every(c=>c>=0&&c<=1));
    // No unpainted vertices or per-loop accumulation on a shared swatch.
    for(let i=0;i<rgb.length;i+=3)assert(Math.max(rgb[i],rgb[i+1],rgb[i+2])>.005,'lost vertex pigment');
    assert(faces.every(i=>i<v.length/3));assert.equal(faces.length%3,0);
    return {light,v,faces};
  });
  assert.equal(list.filter(a=>a.light).length,spec.fire?2:1);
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
  assert(Math.abs(center[0])<.08&&Math.abs(center[1]-spec.emitter)<.08&&Math.abs(center[2]-spec.front)<.055);
  if(spec.fire)assert(bulb[1]>1.27&&bulb[4]>1.98,'restrict motion to the plume');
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
  if(spec.fire){
    for(let i=-4;i<=4;i++)for(let j=-3;j<=3;j++){
      place(.029*i,1.496+.026*j,.175,0);
      place(.07+.022*i,1.714+.021*j,-.024,1);
    }
  }else for(const side of [-1,1]){
    // Each jamb must have a visible candle above its lowest step.
    for(let i=-3;i<=3;i++)for(let j=-3;j<=3;j++){
      place(.892*side+i*.007,.617+.026*side+.012*j,.884,side<0?0:1);
    }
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
  console.log(spec.name,tier.lod,tier.total,angle,'visible light %',scores);
  return scores;
}
assert.equal(doc.materials.filter(m=>m.extras?.vigilFire).length,2);
for(const spec of [
  {name:'brazier',near:5100,far:1734,angles:[.19,-.08,.1,-.09],width:.995,depth:.949,
    fire:true,emitter:1.647,front:0,box:[-.40249,0,-.39796,.40249,2.003,.39796]},
  {name:'mausoleum',near:14800,far:5029,angles:[.12,.19,-.08],width:.928,depth:.629,
    fire:false,emitter:.554,front:.874,box:[-1.06435,.00033,-.98138,1.06352,3.37036,.98375]}
]){
  const landmark=doc.nodes.find(n=>n.extras?.landmark===spec.name);
  assert(landmark?.extras?.requiem);
  const tiers=landmark.children.map(i=>doc.nodes[i]);
  assert.deepEqual(tiers.map(t=>t.extras.sculpture_lod).sort(),['far','near']);
  for(const t of tiers){
    const tier=readTier(t,spec);
    for(const angle of spec.angles){
      const scores=sight(tier,spec,angle);
      assert(Math.min(...scores)>=(spec.fire?90:30),'retain the two exposed sources');
    }
  }
}
