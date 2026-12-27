"""Appendable Blender action and compact combat tracks for Lantern Parry."""
import bpy, sys, json, math, struct, base64, hashlib
from pathlib import Path
from mathutils import Vector as V
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from lantern_pose import guard_poses, AshFall

out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True,exist_ok=True)
source=Path(bpy.data.filepath)
digest=hashlib.sha256(source.read_bytes()).hexdigest()
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==213 and len(bpy.data.actions)==21
for track in rig.animation_data.nla_tracks: track.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:
    p.matrix_basis.identity()
    p.rotation_mode='QUATERNION'
arm=AshFall(rig)
samples=guard_poses(arm)
worlds=[w for _,w in samples]
def spread(points):
    return max((p-points[0]).length for p in points)
def wrist(w,side):
    a,b,c=(w[k+'.'+side].translation for k in ['forearm','hand','middle.01'])
    return math.degrees((b-a).angle(c-b))
drift=max(spread([w['foot.'+s].translation for w in worlds]) for s in 'LR')
grip=max(spread([w['weapon.R'].inverted()@w[d+'.0'+str(j)+'.R'].translation for w in worlds])
         for d in ('index','middle','ring','little') for j in range(1,4))
reach=max(v[0] for a in arm.error.values() for v in a)
angle=max(wrist(w,s) for w in worlds for s in 'LR')
max_turn=max(2*math.degrees(math.acos(min(1,abs(a[k].to_quaternion().dot(b[k].to_quaternion())))))
             for (a,_),(b,_) in zip(samples,samples[1:]) for k in arm.names if not k.startswith('cloth.'))
tip=[w['weapon.R']@V((0,.958,0)) for w in worlds]
d=dict(footDrift=drift,gripDrift=grip,reachError=reach,wristDegrees=angle,maxStepDegrees=max_turn,guardTip=list(tip[28]),source=digest)
print(d,flush=True)
assert max(grip,drift,reach)<.00001 and angle<25 and max_turn<16 and tip[28].x>.20
action=bpy.data.actions.new("Lantern • sword ward")
action.use_fake_user=True
rig.animation_data.action=action
tracks=[]
data=bytearray()
for name in arm.names:
    if name=='root':continue
    bone=rig.pose.bones[name]
    rest=arm.local[name]
    for field in 'pq':
        rot=field=='q'
        def extract(v): return v.to_quaternion() if rot else v.translation
        def difference(a,b): return 1-abs(a.dot(b)) if rot else (a-b).length
        values=[extract(local[name]) for local,_ in samples]
        if all(difference(extract(rest),v)<.000001 for v in values):continue
        if rot:
            for a,b in zip(values,values[1:]):
                if a.dot(b)<0:b.negate()
        stride=4 if name.startswith('cloth.') else 2 if name.startswith(('index.','middle.','ring.','little.','thumb.')) else 1
        kept=[0] if max(difference(values[0],v) for v in values)<.000001 else list(range(0,65,stride))
        tracks.append([name,field,len(kept)])
        for i in kept:
            v=values[i]
            if rot:
                bone.rotation_quaternion=rest.to_quaternion().inverted()@v
                data.extend(struct.pack('<hhhh',*(round(c*32767) for c in (v.x,v.y,v.z,v.w))))
            else:
                bone.location=rest.inverted()@v
                data.extend(struct.pack('<hhh',*(round(c*20000) for c in v)))
            bone.keyframe_insert(data_path='rotation_quaternion' if rot else 'location',frame=i+1,group=name)
for layer in action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for c in bag.fcurves:
                for k in c.keyframe_points:k.interpolation='LINEAR'
assert tuple(action.frame_range)==(1.,65.)
rig.animation_data.action=None
bpy.data.libraries.write(str(out/'Lantern-Parry.blend'),{action},fake_user=True,compress=True)
assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
d.update(tracks=len(tracks),bytes=len(data),samples=len(samples))
(out/'audit.json').write_text(json.dumps(d,indent=2)+'\n')
encoded=json.dumps(dict(bones=tracks,curves=base64.b64encode(data).decode('ascii')),separators=(',',':'))
(out/'lantern-motion.js').write_text('// Lantern Parry on the Oathbound rig. See art/armory/parry/lantern_bake.py.\nconst D3_LANTERN_MOTION='+encoded+';\n')
