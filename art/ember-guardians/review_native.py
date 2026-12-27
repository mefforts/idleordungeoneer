"""Verify the reopened Blender master at its native frame rate, without saving.

Run in Blender background mode. Optionally put an export .glb path after --.
"""
from hashlib import sha256
from math import acos
from pathlib import Path
import sys

import bpy
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from gallery import BUDGET,ge


def inspect_meshes(rig):
    # Accumulate weighted local coordinates, grouped by joint, once. Evaluate
    # the linear skinning used in the game, including the split cloth weights.
    objects=0
    names=[]
    groups={bone.name:[] for bone in rig.pose.bones}
    for obj in rig.children_recursive:
        if obj.type!='MESH':continue
        assert obj.data.color_attributes.get('Pigment'),obj.name
        objects+=1
        for v in obj.data.vertices:
            total=sum(g.weight for g in v.groups)
            assert abs(total-1)<1e-4 and 0<len(v.groups)<=4,obj.name
            for g in v.groups:
                joint=obj.vertex_groups[g.group].name
                groups[joint].append((len(names),(*v.co,1.),g.weight))
            names.append(obj.name)
    assert objects>=150
    arrays=[]
    for joint,rows in groups.items():
        bone=rig.pose.bones[joint]
        assert rows,joint
        ids,xyz,w=zip(*rows)
        arrays.append((bone,bone.bone.matrix_local.inverted(),np.array(ids),np.array(xyz)*np.array(w)[:,None]))
    label=np.array(names)
    soles=[np.char.endswith(label,'splayed iron sole '+k) for k in ['L','R']]
    assert all(mask.any() for mask in soles)
    return label,arrays,soles


def review(rig):
    key=rig['creature']
    label,arrays,soles=inspect_meshes(rig)
    tracks=rig.animation_data.nla_tracks
    assert len(tracks)==len(ge.CLIPS)
    for track in tracks:track.mute=True
    piece={'ash_knight':'live edge','cinder_guard':'hammer striking face',
           'magma_heart':'impact shoe R'}[key]
    weapon=np.char.find(label,piece)>=0
    assert weapon.any()
    for clip in ge.CLIPS:
        action=bpy.data.actions[key+' • '+clip]
        rig.animation_data.action=action
        clearance=float('inf')
        planted=0.
        lifted=[0.,0.]
        turn=0.
        previous={}
        for frame in range(int(action.frame_range[1])+1):
            bpy.context.scene.frame_set(frame)
            height=np.zeros(len(label))
            for bone,inv,ids,verts in arrays:
                m=bone.matrix@inv
                height[ids]+=verts@np.array(m[2])
                q=bone.matrix.to_quaternion()
                if frame:
                    turn=max(turn,2*acos(min(1.,abs(previous[bone.name].dot(q)))))
                previous[bone.name]=q
            assert np.isfinite(height).all()
            low=height.argmin()
            assert height[low]>=-.003,(key,clip,frame,label[low],height[low])
            feet=[float(height[mask].min()) for mask in soles]
            planted=max(planted,abs(min(feet)))
            lifted=[max(a,b) for a,b in zip(lifted,feet)]
            if clip=='attack':
                clearance=min(clearance,float(height[weapon].min()))
        print(key,clip,'plant',round(planted,5),'step',*[round(v,4) for v in lifted],
              'peak angular step',round(turn,3),'strike clearance',round(clearance,4) if clip=='attack' else '-',flush=True)
        assert planted<.0001,(key,clip,planted)
        assert turn<.84,(key,clip,turn)
        if clip=='travel':assert min(lifted)>.086
        if clip=='attack':assert clearance<(.34 if key=='ash_knight' else .024)
    rig.animation_data.action=None
    ge.reset(rig)


def verify():
    rigs={o['creature']:o for o in bpy.data.objects if o.type=='ARMATURE'}
    assert rigs.keys()==BUDGET.keys()
    assert bpy.context.scene.render.fps==30
    images=[img for img in bpy.data.images if img.packed_file]
    assert len(images)==6
    for img in images:
        assert img.filepath.startswith('//../../ember-bestiary/materials/')
        source=HERE.parent/'ember-bestiary'/'materials'/img.name
        assert sha256(img.packed_file.data).digest()==sha256(source.read_bytes()).digest(),img.name
    for rig in rigs.values():review(rig)
    print('Verified Embervault gallery, 3 rigs, 15 actions, 6 packed images',flush=True)
    if '--' in sys.argv and sys.argv[-1]!='--':
        path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
        assert path.suffix=='.glb'
        ge.export('emberGuardians',path,BUDGET)


if __name__=='__main__':
    verify()
