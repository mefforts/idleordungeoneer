/* Export the exact browser-authored meshes for Blender editing.
   Usage: node scripts/export-3d-models.cjs /tmp/idle-models.json
   Then: blender -b --factory-startup --python scripts/import-3d-models.py -- /tmp/idle-models.json output.blend */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),THREE=require('three');
const filename=process.argv[2];if(!filename)throw Error('Specify an output JSON path');
const root=path.resolve(__dirname,'..');
const context={THREE,Math,Map,Set,console,environmentOnly:process.argv.includes('--environment-only'),charactersOnly:process.argv.includes('--characters-only')};vm.createContext(context);
for(const source of ['combat-3d','combat-models','combat-environment-3d'])vm.runInContext(fs.readFileSync(path.join(root,'src/'+source+'.js'),'utf8'),context);
const models=vm.runInContext(`delve3D={
 geo:d3Geometries(),
 mats:new Map(),shadowMat:new THREE.MeshBasicMaterial({transparent:true})
};
const entries=[]; const labels=['Overgrowth','Embervault','Crypt','Rift'];
if(!environmentOnly){
 for(const kit of ['',...Object.keys(D3_KITS)])entries.push({name:'Hero · '+(kit||'travel'),category:'Adventurer armor',model:d3Hero({equippedArmor:kit})});
 for(const weapon of ['sword','greatsword','polearm','shield','bow','staff'])for(let tier=1;tier<=3;tier++){const h=d3Hero();d3EquipHero(h,weapon,tier);const m=new THREE.Group();m.add(h.userData.weapons);h.userData.weapons.position.set(0,0,0);if(weapon==='shield'){m.add(h.userData.offhand);h.userData.offhand.position.set(-27,0,0);}entries.push({name:weapon+' · tier '+tier,category:'Weapons · '+weapon,model:m});}
 for(let hair=0;hair<6;hair++)entries.push({name:'Custom hair '+(hair+1),category:'Adventurer appearance',model:d3Hero({custom:{hair,eyes:hair%4,chest:hair%4,legs:hair%3,boots:hair%4}})});
}
for(let kind=0;kind<4;kind++){
 if(!environmentOnly){
 for(let variant=0;variant<6;variant++)entries.push({name:D3_SPECIES[kind][variant],category:labels[kind],model:d3Creature(kind,variant,false,false)});
 for(let rank=1;rank<=3;rank++)entries.push({name:D3_BOSSES[kind][rank-1],category:labels[kind]+' bosses',model:d3Creature(kind,0,rank,false)});
 entries.push({name:labels[kind]+' · Rare',category:labels[kind],model:d3Creature(kind,0,false,true)});
 }
 if(!charactersOnly)for(let i=0;i<12;i++)entries.push({name:D3_ENV_NAMES[kind][i],category:labels[kind]+' scenery',model:d3Scenery(kind,{index:i,s:1,x:0})});
 if(environmentOnly){for(let i=0;i<3;i++)entries.push({name:labels[kind]+' · Ground detail '+(i+1),category:labels[kind]+' decals',model:d3Decal(kind,{index:i,s:1,angle:0})});for(let i=0;i<6;i++)entries.push({name:labels[kind]+' · Dressing '+(i+1),category:labels[kind]+' dressing',model:d3DressingModel(kind,i,2)});}
}
entries.map(({name,category,model})=>{
 model.updateMatrixWorld(true);const parts=[];model.traverse(o=>{
  if(!o.isMesh||o.material===delve3D.shadowMat)return;
  const a=o.geometry.attributes.position,verts=[];
  for(let i=0;i<a.count;i++){const p=new THREE.Vector3().fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);verts.push([p.x/24,-p.z/24,p.y/24]);}
  const idx=o.geometry.index?Array.from(o.geometry.index.array):Array.from({length:a.count},(_,i)=>i),faces=[];
  for(let i=0;i<idx.length;i+=3)faces.push(idx.slice(i,i+3));
  const m=o.material;parts.push({name:o.geometry.type,verts,faces,smooth:!['BoxGeometry','OctahedronGeometry','IcosahedronGeometry'].includes(o.geometry.type),color:'#'+m.color.getHexString(),glow:m.emissiveIntensity>0});
 });return {name,category,parts};
})`,context);
fs.writeFileSync(filename,JSON.stringify({version:1,description:'Exact editable mesh studies from Idle or Dungeoneer v12.3 The Crafted Company',models}));
console.log('Exported',models.length,'models to',filename);
