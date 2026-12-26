"""Exercise the actual evaluated face rig after sculpt refinement.
No render substitutes: measure posed Blender mesh vertices in bind-bone space.
"""
import bpy,math,json
from mathutils import Vector
from collections import defaultdict

scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert rig.get('visage_finish_v2')
rig.hide_set(False);rig.hide_viewport=False
if rig.animation_data:
    for t in rig.animation_data.nla_tracks:t.mute=True
    rig.animation_data.action=None
scene.frame_set(0)
for p in rig.pose.bones:p.matrix_basis.identity()
meshes=[o for o in scene.objects if o.type=='MESH' and o.get('asset_set')=='base' and o.get('equip_slot')=='head']
assert len(meshes)>=11
for o in meshes:o.hide_set(False);o.hide_viewport=False
bpy.context.view_layer.update()

def sample(o):
    dg=bpy.context.evaluated_depsgraph_get()
    ev=o.evaluated_get(dg)
    m=ev.to_mesh()
    tf=rig.matrix_world.inverted()@ev.matrix_world
    pts=[tf@v.co for v in m.vertices]
    ev.to_mesh_clear()
    assert len(pts)==len(o.data.vertices),o.name
    assert all(math.isfinite(x) for p in pts for x in p),o.name
    return pts

refs=defaultdict(list)
for o in meshes:
    groups={g.index:g.name for g in o.vertex_groups}
    for v in o.data.vertices:
        weights={groups[g.group]:g.weight for g in v.groups if g.weight>1e-6}
        if any(n.startswith('face.') for n in weights):
            assert abs(sum(weights.values())-1)<.002,(o.name,v.index,weights)
        for name,w in weights.items():
            if name.startswith('face.') and w>.995:
                refs[name].append((o,v.index))
for side in ('L','R'):
    assert len(refs['face.eye.'+side])>=20
base={o.name:sample(o) for o in meshes}
report={}
def axis_span(points,bone):
    m=rig.data.bones[bone].matrix_local.inverted()
    p=[(m@q).y for q in points]
    return max(p)-min(p)
for side in ('L','R'):rig.pose.bones['face.eye.'+side].scale.y=.025
bpy.context.view_layer.update()
blink={o.name:sample(o) for o in meshes}
for side in ('L','R'):
    bone='face.eye.'+side
    items=refs[bone]
    # Measure the corneal, iris, highlight and lash geometry separately from
    # blended skull vertices, which legitimately deform across the socket.
    pts=[(o,i) for o,i in items if 'craniofacial sculpture' not in o.name]
    assert len(pts)>20,(bone,len(pts))
    b=axis_span([base[o.name][i] for o,i in pts],bone)
    a=axis_span([blink[o.name][i] for o,i in pts],bone)
    assert b>.003 and a/b<.15,(bone,b,a)
    report[bone]={'count':len(pts),'neutral':round(b,7),'blink':round(a,7),'ratio':round(a/b,5)}
# A real focus expression; both brows and corners are independent.
for p in rig.pose.bones:p.matrix_basis.identity()
for side in ('L','R'):
    for name,d in [('brow.inner',-.003),('brow.outer',.002),('mouth',.0025)]:
        rig.pose.bones['face.'+name+'.'+side].location.y=d
bpy.context.view_layer.update()
focus={o.name:sample(o) for o in meshes}
for side in ('L','R'):
    for name in ('brow.inner','brow.outer','mouth'):
        b='face.'+name+'.'+side
        weighted=[]
        for o in meshes:
            g=o.vertex_groups.get(b)
            if g:
                for v in o.data.vertices:
                    if any(k.group==g.index and k.weight>.5 for k in v.groups):
                        weighted.append((focus[o.name][v.index]-base[o.name][v.index]).length)
        assert weighted and max(weighted)>.0008,(b,len(weighted),max(weighted,default=0))
        report[b]={'count':len(weighted),'max_movement':round(max(weighted),7)}
for p in rig.pose.bones:p.matrix_basis.identity()
bpy.context.view_layer.update()
print('VISAGE ACTUAL DEFORM',json.dumps(report,sort_keys=True),flush=True)
