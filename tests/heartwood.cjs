// Load both tiers through the shipping decoder. Protect all three guardians’ bone
// attachments, root-space proportions and in-game eye sightlines.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const vm=require('node:vm'),zlib=require('node:zlib'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p));
const asset=p=>read('assets/sculpture/'+p);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const meta=JSON.parse(asset('manifest.json')).guardians;
const gz=asset('guardians.glb.gz');assert.equal(sha(gz),meta.sha256);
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
for(const species of ['root_sentinel','bramble_warden','elder_grove']){
  const clips=doc.animations.filter(a=>a.name.startsWith(species+' • '));
  assert.deepEqual(clips.map(a=>a.name.split(' • ')[1]).sort(),['attack','idle','invocation','stagger','travel']);
  for(const clip of clips){
    assert(clip.channels.length>30);
    for(const c of clip.channels){
      assert(doc.nodes[c.target.node].name.startsWith(species+'_'),'foreign bone in '+clip.name);
      const {input,output}=clip.samplers[c.sampler];
      const times=data(input);
      assert(times.length>=2&&times[0]===0&&times.at(-1)>0);
      assert(data(output).every(Number.isFinite));
    }
  }
}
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

function checkGuardian({species,centerX,bounds,high,low,slots,extraCanopy,hasJaw=false}){
  const meshes=doc.nodes.filter(n=>n.mesh!=null&&n.name.startsWith(species+' '));
  assert.equal(meshes.length,extraCanopy?5:3);
  const near=[],far=[],face=[],sprays=[],min=[Infinity,Infinity,Infinity],max=min.map(x=>-x);
  for(const n of meshes){
    const lod=n.extras?.sculpture_lod;
    const joints=doc.skins[n.skin].joints.map(i=>doc.nodes[i].name);
    assert(joints.every(s=>s.startsWith(species+'_')));
    const foliage=/canopy|leaf blades/.test(n.name);
    for(const p of doc.meshes[n.mesh].primitives){
      const {POSITION,JOINTS_0,WEIGHTS_0,COLOR_0}=p.attributes;
      const vertices=data(POSITION),weights=data(WEIGHTS_0),ids=data(JOINTS_0);
      const count=vertices.length/3,indices=data(p.indices);
      assert.equal(doc.accessors[COLOR_0].count,count);
      assert(vertices.every(Number.isFinite)&&indices.every(i=>i<count));
      assert.equal(indices.length%3,0);
      assert.equal(count*4,weights.length);assert.equal(count*4,ids.length);
      for(let j=0;j<count;j++){
        let sum=0;
        for(let a=4*j;a<4*j+4;a++){
          assert(weights[a]>=0&&ids[a]<joints.length);sum+=weights[a];
          if(foliage&&weights[a])assert.equal(joints[ids[a]],species+'_crown');
        }
        assert(Math.abs(sum-1)<1e-4,'bad skin sum '+sum);
        for(let i=0;i<3;i++){
          min[i]=Math.min(min[i],vertices[j*3+i]);
          max[i]=Math.max(max[i],vertices[j*3+i]);
        }
      }
      if(!extraCanopy&&!lod&&!hasJaw){
        // The smaller antler sprays are in the shared layer on both tiers.
        const crown=joints.indexOf(species+'_crown');
        const tips=[];
        for(let i=0;i<indices.length;i+=3){
          if(ids[indices[i]*4]===crown)tips.push(indices[i],indices[i+1],indices[i+2]);
        }
        if(tips.length)sprays.push({vertices,indices:tips});
      }
      const material=doc.materials[p.material].name;
      if(hasJaw&&material.endsWith('eye catchlight')){
        const skull=joints.indexOf(species+'_head');
        assert(ids.every((bone,i)=>!weights[i]||bone===skull),'loose Warden catchlight');
      }
      if(hasJaw&&lod&&material.endsWith('moss and leaves')){
        for(const name of ['head','neck','body']){
          const joint=joints.indexOf(species+'_'+name);
          assert(ids.some((bone,i)=>bone===joint&&weights[i]>.95),'lost mantle layer on '+name);
        }
      }
      if(hasJaw&&lod&&material.includes('ivory')){
        const jaw=joints.indexOf(species+'_jaw'),head=joints.indexOf(species+'_head');
        assert(jaw>=0&&head>=0,'missing jaw control');
        assert(ids.some((bone,i)=>bone===jaw&&weights[i]>.95),'lower root tusks lost jaw binding');
        assert(ids.some((bone,i)=>bone===head&&weights[i]>.95),'upper canines lost skull binding');
      }
      (lod==='near'?near:lod==='far'?far:face).push({vertices,indices,foliage,material});
    }
  }
  // The bounding box controls foot registration, contact shadow and body
  // scale. Match the previous master to within one fixed-grid position step.
  [...min,...max].forEach((v,i)=>assert(Math.abs(v-bounds[i])<1/16384,'shift in '+species+' reach '+i+': '+v));
  assert.equal(face.length,3);
  const eyes=face.find(p=>p.material.endsWith('eye catchlight')).vertices;
  for(const [tier,budget] of [[near,high],[far,low]]){
    const triangles=[...tier,...face].reduce((a,p)=>a+p.indices.length/3,0);
    assert(triangles<=budget);
    assert.equal(tier.length,slots);
    if(hasJaw)assert.equal(tier.filter(p=>p.material.includes('ivory')).length,1);
    const leaves=hasJaw?tier.filter(p=>p.material.endsWith('moss and leaves')):extraCanopy?tier.filter(p=>p.foliage):sprays;
    assert.equal(leaves.length,1);
    for(const side of [-1,1]){
      const center=[0,0,0];let n=0;
      for(let i=0;i<eyes.length;i+=3)if(side*(eyes[i]-centerX)>0){
        n++;for(let j=0;j<3;j++)center[j]+=eyes[i+j];
      }
      assert(n>=12);
      for(const angle of [-55,-30,0,30,55]){
        assert(clear(center.map(v=>v/n),leaves[0],angle*Math.PI/180),'foliage covers the eyes at '+angle);
      }
    }
  }
}
checkGuardian({
  species:'elder_grove',centerX:0,high:55032,low:30514,slots:7,extraCanopy:true,
  bounds:[-1.980896,-.016418,-1.261230,2.065979,4.910217,1.096558]
});
checkGuardian({
  species:'root_sentinel',centerX:3.75,high:27670,low:15736,slots:5,extraCanopy:false,
  bounds:[2.789246,.025635,-.368652,4.554443,2.945862,.357178]
});
checkGuardian({
  species:'bramble_warden',centerX:-3.75,high:30431,low:15683,slots:6,extraCanopy:false,hasJaw:true,
  bounds:[-4.474854,-.006958,-1.783081,-3.034485,2.160645,1.614075]
});
console.log('Heartwood guardian bounds, mobile sightlines, weights, budgets and all 15 animation bindings passed.');
