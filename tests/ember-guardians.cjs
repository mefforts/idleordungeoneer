// Load both tiers through the shipping decoder. Protect all three guardians’ bone
// attachments, pressure tells, weapon arcs and sole registration.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p));
const asset=p=>read('assets/sculpture/'+p);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(asset('manifest.json')).emberGuardians;
const gz=asset('emberGuardians.glb.gz');assert.equal(sha(gz),meta.sha256);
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
  const size=({VEC3:3,VEC4:4,SCALAR:1})[a.type];
  const T=({5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array})[a.componentType];
  assert(size&&T&&!v.byteStride);
  return new T(glb.buffer,glb.byteOffset+offset+(v.byteOffset||0)+(a.byteOffset||0),size*a.count);
}

// Test a point just outside each visor at the normal 32.4-degree game
// elevation. Opaque brows, crests and weapons must not screen it at either LOD.
function clear(ray,part,azimuth){
  const t=32.4*Math.PI/180,s=Math.sin(azimuth),c=Math.cos(azimuth);
  function project(x,y,z){
    const d=c*z+s*x;
    return [c*x-s*z,Math.cos(t)*y-Math.sin(t)*d,Math.cos(t)*d+Math.sin(t)*y];
  }
  const [x,y,z]=project(...ray);
  const projected=[];
  for(let i=0;i<part.vertices.length;i+=3)projected.push(project(part.vertices[i],part.vertices[i+1],part.vertices[i+2]));
  for(let i=0;i<part.indices.length;i+=3){
    const [ax,ay,az]=projected[part.indices[i]], [bx,by,bz]=projected[part.indices[i+1]], [cx,cy,cz]=projected[part.indices[i+2]];
    const det=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);
    if(Math.abs(det)<1e-10)continue;
    const a=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/det,b=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/det;
    if(a>=0&&b>=0&&a+b<=1&&a*az+b*bz+(1-a-b)*cz>z+.001)return false;
  }
  return true;
}

const budgets={
  cinder_guard:{bounds:[-.98492,1.2735,2.56989],eye:[-.018,1.927,.593],bones:26,near:27600,far:12900,draws:8,tell:['needle','grip','vent0','vent1','vent2','vent3','vent4']},
  ash_knight:{bounds:[-.96399,1.20697,2.89142],eye:[.103,2.159,.567],bones:28,near:31100,far:14600,draws:8,tell:['plume','tailL','tailR','vent0','vent1','vent2','vent3','vent4']},
  magma_heart:{bounds:[-1.73706,1.73706,3.01563],eye:[0,2.035,.706],bones:24,near:39800,far:16800,draws:7,tell:['grateL','grateR','stack0','stack1','stack2']}
};
assert.deepEqual(doc.nodes.filter(n=>n.extras?.creature).map(n=>n.extras.creature).sort(),Object.keys(budgets).sort());
assert.deepEqual(doc.animations.map(a=>a.name).sort(),meta.clips.slice().sort());
assert.equal(doc.animations.length,15);
assert.equal(meta.bytes,gz.length);
assert.equal(doc.images.length,6);
assert(!/\/(?:tmp|workspace|home|Users|usr|var|mnt)\//.test(glb.toString('utf8',20,20+len)));
assert(doc.images.every(x=>x.bufferView!=null&&!x.uri));
assert(doc.materials.every(x=>x.name.startsWith('Embervault bestiary • ')));
let total=0;
for(const [species,limits] of Object.entries(budgets)){
  const nodes=doc.nodes.filter(n=>n.mesh!=null&&n.name.startsWith(species+' '));
  assert.equal(nodes.length,3);
  const skin=doc.skins[nodes[0].skin],joints=skin.joints.map(i=>doc.nodes[i].name);
  assert.equal(joints.length,limits.bones);
  assert(joints.every(n=>n.startsWith(species+'_')));
  const layers={},max=[-Infinity,-Infinity,-Infinity],min=max.map(n=>-n);
  for(const n of nodes){
    const key=n.extras?.sculpture_lod||'shared';
    assert(['near','far','shared'].includes(key)&&!layers[key]);
    assert.deepEqual(doc.skins[n.skin].joints,skin.joints);
    const parts=doc.meshes[n.mesh].primitives;
    const layer=layers[key]={geometry:[],tris:0,draws:parts.length,used:new Set(),heat:new Set()};
    for(const p of parts){
      const {POSITION,JOINTS_0,WEIGHTS_0,COLOR_0,NORMAL}=p.attributes;
      const xyz=data(POSITION),ids=data(JOINTS_0),wt=data(WEIGHTS_0),indices=data(p.indices),count=xyz.length/3;
      const material=doc.materials[p.material].name;
      assert.equal(count,doc.accessors[COLOR_0].count);
      assert(xyz.every(Number.isFinite)&&data(NORMAL).every(Number.isFinite));
      assert.equal(count*4,wt.length);
      assert.equal(count*4,ids.length);
      assert(indices.every(i=>i<count));
      assert.equal(indices.length%3,0);
      layer.geometry.push({vertices:xyz,indices});
      layer.tris+=indices.length/3;
      for(let i=0;i<count;i++){
        let sum=0;
        for(let j=4*i;j<(i+1)*4;j++){
          assert(wt[j]>=0&&ids[j]<joints.length);
          if(wt[j]>.001){
            const joint=joints[ids[j]];
            layer.used.add(joint);
            if(/ember|glowing/.test(material))layer.heat.add(joint);
          }
          sum+=wt[j];
        }
        assert(Math.abs(sum-1)<1e-4,'invalid skin weight on '+species);
        for(let j=0;j<3;j++){
          max[j]=Math.max(max[j],xyz[i*3+j]);
          min[j]=Math.min(min[j],xyz[i*3+j]);
        }
      }
    }
    total+=layer.tris;
  }
  assert(layers.shared.heat.has(species+'_head'),'missing visor on '+species);
  // A decimated sole may move two position grid units around zero.
  assert(Math.abs(min[1])<=2/16384,'raised rest pose '+species);
  [min[0],max[0],max[1]].forEach((v,i)=>assert(Math.abs(v-limits.bounds[i])<1/16384,'unexpected reach '+species));
  assert(max[1]>2.3&&max[1]<3.1,'unexpected height '+species);
  for(const key of ['near','far']){
    const core=layers[key];
    for(const azimuth of [-.53,0,.53]){
      for(const part of [...core.geometry,...layers.shared.geometry]){
        assert(clear(limits.eye,part,azimuth),'visor screened '+species+' '+key+' '+azimuth);
      }
    }
    assert(core.draws+layers.shared.draws<=limits.draws);
    assert(core.tris+layers.shared.tris<=limits[key]);
    for(const part of ['head','handL','handR','footL','footR',...limits.tell]){
      assert(core.used.has(species+'_'+part)||layers.shared.used.has(species+'_'+part),key+' lost '+species+' '+part);
    }
  }
  const clips=doc.animations.filter(a=>a.name.startsWith(species+' • '));
  assert.deepEqual(clips.map(a=>a.name.split(' • ')[1]).sort(),['attack','idle','invocation','stagger','travel']);
  for(const clip of clips){
    assert.equal(clip.channels.length,limits.bones*3);
    const motion=new Set();
    for(const c of clip.channels){
      const joint=doc.nodes[c.target.node].name;
      assert(joints.includes(joint),'foreign bone '+joint+' on '+clip.name);
      const sampler=clip.samplers[c.sampler],t=data(sampler.input),v=data(sampler.output);
      assert(t.length>=2&&t[0]===0&&t.at(-1)>0);
      assert(t.every((n,i)=>i===0||n>t[i-1]));
      assert(v.every(Number.isFinite));
      const stride=v.length/t.length;
      assert.equal(stride,c.target.path==='rotation'?4:3);
      if(v.some((n,i)=>Math.abs(n-v[i%stride])>.01))motion.add(joint);
      if(clip.name.endsWith('idle')||clip.name.endsWith('travel')){
        for(let k=0;k<stride;k++)assert(Math.abs(v[k]-v[v.length-stride+k])<.001,'loop seam '+clip.name+' '+joint);
      }
    }
    if(clip.name.endsWith('invocation'))for(const part of limits.tell){
      assert(motion.has(species+'_'+part),'missing pressure tell '+part+' on '+clip.name);
    }
    if(clip.name.endsWith('attack'))assert(motion.has(species+'_handR'),'sword or hammer is motionless');
    if(clip.name.endsWith('travel'))for(const k of ['L','R']){
      assert(motion.has(species+'_foot'+k),'missing heel roll on '+species);
    }
  }
  console.log(species,layers.near.tris+layers.shared.tris,layers.far.tris+layers.shared.tris,
    'triangles,',layers.near.draws+layers.shared.draws,'draws,',joints.length,'bones');
}
assert.equal(total,meta.triangles);
