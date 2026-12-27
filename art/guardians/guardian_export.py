"""Shared export for playable regional guardians, authored in Blender 5.

Keep editable components and actions in the compressed native gallery. Only
the disposable export scene is joined and reduced to near and far geometry.
"""
from pathlib import Path
import bpy
import bmesh

CATALOGS={
    'emberGuardians':('cinder_guard','ash_knight','magma_heart'),
    'cryptGuardians':('crypt_keeper','spectral_knight'),
    'riftGuardians':('rift_watcher','star_eater','unmade'),
}
CLIPS=('idle','travel','attack','invocation','stagger')


def reset(rig):
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()


def action(rig, label, frames, pose):
    """Keyframe the full pose, calling pose(frame, normalized_time)."""
    assert label in CLIPS and frames[0]==0 and frames[-1]>0
    name=rig['creature']+' • '+label
    assert name not in bpy.data.actions,name
    data=rig.animation_data_create()
    clip=bpy.data.actions.new(name)
    clip.use_fake_user=True
    data.action=clip
    for frame in frames:
        reset(rig)
        pose(frame,frame/frames[-1])
        for bone in rig.pose.bones:
            for field in ('location','rotation_euler','scale'):
                bone.keyframe_insert(data_path=field,frame=frame,group=bone.name)
    for layer in clip.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for point in curve.keyframe_points:
                        point.interpolation='BEZIER'
                        point.handle_left_type=point.handle_right_type='AUTO_CLAMPED'
    data.action=None
    reset(rig)
    return clip


def _rigs(catalog, partial):
    wanted=CATALOGS[catalog]
    rigs={o['creature']:o for o in bpy.context.scene.objects
          if o.type=='ARMATURE' and o.get('creature') in wanted}
    assert rigs and (partial or set(rigs)==set(wanted)),(catalog,set(rigs))
    return [rigs[name] for name in wanted if name in rigs]


def _prepare(rigs):
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_start=0
    for rig in rigs:
        k=rig['creature']
        data=rig.animation_data_create()
        data.action=None
        for track in data.nla_tracks:
            track.mute=True
        for label in CLIPS:
            name=k+' • '+label
            clip=bpy.data.actions.get(name)
            assert clip is not None,name
            if not data.nla_tracks.get(name):
                track=data.nla_tracks.new()
                track.name=name
                track.mute=True
                strip=track.strips.new(name,0,clip)
                strip.name=name
        assert len(data.nla_tracks)==len(CLIPS),k
        reset(rig)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()


def _tris(o):
    return sum(len(p.vertices)-2 for p in o.data.polygons)


def _select(items):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in items:
        obj.hide_viewport=False
        obj.hide_render=False
        obj.hide_set(False)
        obj.select_set(True)
    bpy.context.view_layer.objects.active=items[0]


def _reduce(obj,limit):
    assert limit>0,(obj.name,limit)
    count=_tris(obj)
    if count>limit:
        _select([obj])
        modifier=obj.modifiers.new('Guardian contour reduction','DECIMATE')
        modifier.ratio=limit/count
        modifier.use_collapse_triangulate=True
        while obj.modifiers.find(modifier.name)>0:
            bpy.ops.object.modifier_move_up(modifier=modifier.name)
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    mesh=bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.dissolve_degenerate(mesh,dist=.0000003,edges=list(mesh.edges))
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.validate(verbose=False)
    obj.data.update()


def _join(items,name):
    assert items,name
    _select(items)
    if len(items)>1:
        bpy.ops.object.join()
    obj=items[0]
    obj.name=name
    return obj


def export(catalog, output, budgets=None, *, partial=False):
    """Export the open master. Budgets are (near, far), including shared detail."""
    rigs=_rigs(catalog,partial)
    _prepare(rigs)
    output=Path(output).resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    exports=[]
    materials=set()
    for rig in rigs:
        k=rig['creature']
        rig.location=(0,0,0)
        parts=[o for o in rig.children_recursive if o.type=='MESH']
        assert parts
        for part in parts:
            assert part.data.color_attributes.get('Pigment'),part.name
            for group in part.vertex_groups:
                assert group.name in rig.data.bones,(part.name,group.name)
            materials.update(part.data.materials)
        near,far=(budgets or {}).get(k,(30000,14000))
        detail=[p for p in parts if p.get('guardian_detail')]
        core=[p for p in parts if not p.get('guardian_detail')]
        shared=0
        exports.append(rig)
        if detail:
            face=_join(detail,k+' face skinned sculpture')
            shared=_tris(face)
            assert shared<far*.65,(k,shared,far)
            exports.append(face)
        high=_join(core,k+' core skinned sculpture')
        high['sculpture_lod']='near'
        _reduce(high,near-shared)
        low=high.copy()
        low.data=high.data.copy()
        high.users_collection[0].objects.link(low)
        low.name=k+' distance core'
        low['sculpture_lod']='far'
        _reduce(low,far-shared)
        exports.extend((high,low))
        print(k,'parts',len(parts),'bones',len(rig.data.bones),'near',_tris(high)+shared,
              'far',_tris(low)+shared,'shared',shared,flush=True)
        for track in rig.animation_data.nla_tracks:
            track.mute=False
    # Keep the authored vertex pigments multiplied by the region's albedo.
    for mat in materials:
        mat.use_backface_culling=False
        if not mat.node_tree:continue
        nodes=mat.node_tree.nodes
        bs=nodes.get('Principled BSDF')
        if not bs:continue
        for node in nodes:
            if node.type=='TEX_IMAGE' and node.image and '-color.' in node.image.name:
                mat.node_tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
                bs.inputs['Base Color'].default_value=(1,1,1,1)
                break
    _select(exports)
    bpy.ops.export_scene.gltf(
        filepath=str(output),export_format='GLB',use_selection=True,
        export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,
        export_skins=True,export_apply=False,export_normals=True,export_tangents=False,
        export_image_format='JPEG',export_jpeg_quality=81,export_yup=True,
        export_vertex_color='ACTIVE')
    assert output.is_file(),output


def write(catalog, master, output, budgets=None, *, partial=False):
    """Save a compressed native gallery first, then export from its working copy."""
    rigs=_rigs(catalog,partial)
    _prepare(rigs)
    for i,rig in enumerate(rigs):
        rig.location=((i-(len(rigs)-1)*.5)*4.5,0,0)
    master=Path(master).resolve()
    master.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False)
    export(catalog,output,budgets,partial=partial)
