"""Validate cloth relief against the actual posed native cape surface."""
import bpy,math,sys,statistics
from mathutils.bvhtree import BVHTree
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
scene=bpy.context.scene
rig.hide_set(False);rig.hide_viewport=False
for track in rig.animation_data.nla_tracks:track.mute=True
for kit,act,attack in [('wayfarer','bow advance','bow draw'),('oathbound','shield advance','shield riposte'),('riftwarden','staff advance','staff cast')]:
    cape=next(o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')==kit and o.name.startswith(kit+' cloak • double-sided'))
    threads=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')==kit and o.name.startswith(kit+' cape •')]
    assert len(threads)>=15,(kit,len(threads))
    for o in [cape]+threads:o.hide_set(False);o.hide_viewport=False
    for o in threads:
        for v in o.data.vertices:
            assert 1<=len(v.groups)<=4,(o.name,len(v.groups))
            assert abs(sum(g.weight for g in v.groups)-1)<.001,(o.name,v.index)
            assert all(o.vertex_groups[g.group].name.startswith(('cloth.cape.','cloth.hem.')) for g in v.groups)
    samples=[];motion=set()
    for label,frame in [(act,1),(act,12),(act,21),(attack,6),(attack,14),(attack,20)]:
        action=bpy.data.actions['Armory • '+label];rig.animation_data.action=action
        if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
        frame=max(action.frame_range[0],min(action.frame_range[1],frame));scene.frame_set(int(frame));bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get();deps.update()
        posed=cape.evaluated_get(deps);tree=BVHTree.FromObject(cape,deps)
        skin=posed.to_mesh();motion.add(tuple(round(c,5) for i in range(0,len(skin.vertices),max(1,len(skin.vertices)//12)) for c in skin.vertices[i].co));posed.to_mesh_clear()
        inv=posed.matrix_world.inverted()
        distances=[]
        for ob in threads:
            obj=ob.evaluated_get(deps);me=obj.to_mesh()
            for i in range(0,len(me.vertices),max(1,len(me.vertices)//24)):
                point=inv@obj.matrix_world@me.vertices[i].co
                hit,normal,index,d=tree.find_nearest(point)
                assert d is not None and math.isfinite(d)
                distances.append(d)
            obj.to_mesh_clear()
        distances.sort();p95=distances[int(len(distances)*.95)];largest=max(distances)
        print('EMBROIDERY',kit,label,frame,'p95',round(p95,5),'max',round(largest,5),'samples',len(distances),flush=True)
        assert p95<.009 and largest<.024,(kit,label,frame,p95,largest)
        samples.append(largest)
    assert len(motion)>=3,(kit,'cape did not actually deform',len(motion))
    print('VALIDATED',kit,len(threads),'weighted relief meshes in',len(motion),'distinct deformed poses, worst',max(samples),flush=True)
print('Every evaluated cloth embellishment remained attached to the original articulated cape across locomotion and weapon poses.')
