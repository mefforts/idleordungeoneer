"""Fit and verify the actual existing native sculpt master without rebuilding rigs."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root),str(root.parent)]
from guardian_finish import finish_guardian
out=Path(sys.argv[sys.argv.index('--')+1])
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'creature' in o]
assert {r['creature'] for r in rigs}=={'root_sentinel','bramble_warden','elder_grove'}
scene=bpy.context.scene
for rig in rigs:
    parts=[o for o in rig.children_recursive if o.type=='MESH']
    assert parts
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    assert finish_guardian(rig,parts)
    growth=[p for p in parts if p.get('fitted_growth')]
    assert len(growth)>=3
    original=sorted(a.name for a in bpy.data.actions if a.name.startswith(rig['creature']+' • '))
    assert len(original)==5,(rig.name,original)
    poses=set()
    for label in original:
        a=bpy.data.actions[label];rig.animation_data.action=a
        if hasattr(a,'slots') and len(a.slots):rig.animation_data.action_slot=a.slots[0]
        scene.frame_set(int(a.frame_range[0]+.56*(a.frame_range[1]-a.frame_range[0])))
        deps=bpy.context.evaluated_depsgraph_get();deps.update()
        signature=[]
        for p in growth:
            ev=p.evaluated_get(deps)
            assert len(ev.data.vertices)==len(p.data.vertices)
            signature.append(tuple(round(q,5) for q in ev.data.vertices[0].co))
        poses.add(tuple(signature))
        print('FITTED GROWTH POSE',rig['creature'],label,len(growth),flush=True)
    assert len(poses)>=3,(rig.name,len(poses))
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    for track in rig.animation_data.nla_tracks:track.mute=True
scene.frame_set(0)
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('REFINED NATIVE MASTER',out,flush=True)
