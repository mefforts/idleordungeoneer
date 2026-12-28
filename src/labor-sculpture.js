// Iron Vigil work tools. Native positions are quantized once during authoring.
// Use a dedicated d3SculptureHero clone. The visual phase never owns a reward.
function d3LaborMesh(kind, catalog) {
  const bytes=encoded=>Uint8Array.from(atob(encoded),s=>s.charCodeAt(0));
  const coords=new Int16Array(bytes(catalog.points).buffer);
  const geometry=new THREE.BufferGeometry();
  geometry.setAttribute('position',new THREE.BufferAttribute(Float32Array.from(coords,x=>x/32767),3));
  geometry.setAttribute('color',new THREE.BufferAttribute(Float32Array.from(bytes(catalog.pigment),x=>(x/255)**2.2),3));
  const faces=new Uint16Array(bytes(catalog.triangles).buffer);
  geometry.setIndex(new THREE.BufferAttribute(faces,1));
  geometry.addGroup(0,catalog.wood,0);
  geometry.addGroup(catalog.wood,faces.length-catalog.wood,1);
  geometry.computeVertexNormals();
  geometry.computeBoundingSphere();
  const materials=[
    new THREE.MeshStandardMaterial({name:'Iron Vigil • ash and oxblood',metalness:.05,roughness:.72,vertexColors:true}),
    new THREE.MeshStandardMaterial({name:'Iron Vigil • water-tempered steel',metalness:.55,roughness:.36,vertexColors:true})
  ];
  for(const material of materials)d3SculptureActorLight(material,true,true);
  const tool=new THREE.Mesh(geometry,materials);
  tool.name={scavenge:'Caravan • foxfire mattock',clean:'Caravan • sable fan',polish:'Caravan • facet chisel',ward:'Moon moth • swallow shuttle',rune:'Moon moth • star graver',wood:'Windfall • bearded axe',fletch:'Windfall • drawknife',mine:'Iron Vigil • stonecutter',forge:'Iron Vigil • cross-peen hammer'}[kind];
  tool.receiveShadow=true;
  tool.castShadow=true;
  const tip=new THREE.Object3D();
  tip.name='Working edge';
  tip.position.fromArray(catalog.tip);
  tool.add(tip);
  return {tool,tip};
}

function d3LaborClip(kind,catalog,bones) {
  const data=new Int16Array(Uint8Array.from(atob(catalog.curves),s=>s.charCodeAt(0)).buffer);
  let cursor=0;
  const channels=catalog.bones.map(([name,property,count])=>{
    const target=bones.get(name.replace(/[^a-zA-Z0-9_]/g,''));
    if(!target)throw new Error('Missing Oathbound pose target '+name);
    const rotation=property==='q';
    const size=rotation?4:3, divisor=rotation?32767:20000;
    const times=Float32Array.from({length:count},(_,i)=>i/Math.max(1,count-1));
    const values=new Float32Array(count*size);
    for(let i=0;i<values.length;i++)values[i]=data[cursor++]/divisor;
    if(rotation){
      for(let i=0;i<values.length;i+=4){
        const len=Math.hypot(values[i],values[i+1],values[i+2],values[i+3]);
        for(let j=0;j<4;j++)values[i+j]/=len;
      }
      return new THREE.QuaternionKeyframeTrack(target.uuid+'.quaternion',times,values);
    }
    return new THREE.VectorKeyframeTrack(target.uuid+'.position',times,values);
  });
  if(cursor!==data.length)throw new Error('Incomplete Iron Vigil pose catalog');
  return new THREE.AnimationClip('Iron Vigil • '+kind,1,channels);
}

function d3LaborPose(root,kind,phase) {
  if(!['mine','forge','wood','fletch','ward','rune','scavenge','clean','polish'].includes(kind)||!Number.isFinite(phase))return null;
  const u=root?.userData;
  if(!u?.rig||!u?.clips||u.sculpture!=='hero')return null;
  if(!u.labor){
    const bones=new Map();
    u.rig.traverse(o=>{if(o.isBone)bones.set(o.name.replace(/[^a-zA-Z0-9_]/g,''),o);});
    if(!bones.has('weaponR'))return null;
    u.labor={bones,items:new Map(),weapon:u.weapon};
    d3SculptureEquip(root,'labor');
  }
  const state=u.labor;
  const key='labor '+kind;
  if(!state.items.has(kind)){
    const data=D3_LABOR_CATALOG[kind]||D3_TIMBER_CATALOG[kind]||D3_WARDING_CATALOG[kind]||D3_SALVAGE_CATALOG[kind];
    const clip=d3LaborClip(kind,data,state.bones);
    const item=d3LaborMesh(kind,data);
    state.items.set(kind,item);
    state.bones.get('weaponR').add(item.tool);
    u.clips.set(key,u.mixer.clipAction(clip));
  }
  for(const [id,item] of state.items)item.tool.visible=id===kind;
  d3SculpturePose(root,key,phase-Math.floor(phase),false);
  return state.items.get(kind);
}

function d3LaborDispose(root) {
  const u=root?.userData;
  if(!u?.labor)return;
  for(const [id,item] of u.labor.items) {
    item.tool.removeFromParent();
    item.tool.geometry.dispose();
    for(const m of item.tool.material)m.dispose();
    const key='labor '+id;
    const action=u.clips.get(key);
    if(action){
      action.stop();
      u.mixer.uncacheAction(action.getClip(),u.rig);
      if(u.action===action){u.action=null;u.animation='';}
      u.clips.delete(key);
    }
  }
  const prior=u.labor.weapon;
  if(prior){
    const [weapon,tier]=prior.split(':');
    d3SculptureEquip(root,weapon,Number(tier)||1);
  }else u.weapon=prior;
  delete u.labor;
}
