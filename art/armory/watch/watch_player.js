// Ash Branch. Optional one-handed ready stance for a native hero clone.
// The baked samples use the rig's original joint names and parent spaces.
// Install once at actor creation, before the first pose enters the mixer.
const D3_SWORD_WATCH=/*BAKED_WATCH*/null;
function d3SwordWatch(root){
  const u=root?.userData,previous=u?.clips?.get('drawn weapon');
  if(!previous||u.sculpture!=='hero'||u.labor||u.action||u.swordWatch||!D3_SWORD_WATCH)return false;
  const map=new Map();
  const normalized=name=>name.replace(/[^a-zA-Z0-9_]/g,'');
  u.rig.traverse(o=>{if(o.isBone)map.set(normalized(o.name),o);});
  // Use the same binding names as the glTF actions. ActionMixer can then
  // blend a departing sword shoulder with the incoming running track.
  const jointNames=new Map();
  for(const track of previous.getClip().tracks){
    const name=track.name.slice(0,track.name.lastIndexOf('.'));
    jointNames.set(normalized(name),name);
  }
  const bytes=Uint8Array.from(atob(D3_SWORD_WATCH.curves),c=>c.charCodeAt(0));
  const words=new DataView(bytes.buffer);
  const tracks=[];
  const duration=8/3;
  let offset=0;
  for(const [joint,field,count] of D3_SWORD_WATCH.bones){
    const key=normalized(joint),bone=map.get(key);
    if(!bone)return false;
    const name=jointNames.get(key)||bone.name;
    const rotation=field==='q',n=rotation?4:3,values=new Float32Array(n*count);
    const times=Float32Array.from({length:count},(_,i)=>i*duration/Math.max(count-1,1));
    for(let i=0;i<values.length;i++,offset+=2)values[i]=words.getInt16(offset,true)/(rotation?32767:20000);
    if(rotation){
      for(let i=0;i<values.length;i+=4){
        const norm=Math.hypot(values[i],values[i+1],values[i+2],values[i+3]);
        for(let j=0;j<4;j++)values[i+j]/=norm;
      }
      tracks.push(new THREE.QuaternionKeyframeTrack(name+'.quaternion',times,values));
    }else tracks.push(new THREE.VectorKeyframeTrack(name+'.position',times,values));
  }
  if(offset!==bytes.length)return false;
  const clip=new THREE.AnimationClip('Ash Branch • drawn weapon',duration,tracks);
  const action=u.mixer.clipAction(clip);
  u.clips.set('drawn weapon',action);u.swordWatch=true;
  return true;
}

