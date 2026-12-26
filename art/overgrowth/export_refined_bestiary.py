"""Export refined existing regular native masters without reconstructing the art.
The previous core/face triangle budgets and independent action names remain.
"""
import bpy,bmesh,sys,math
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
rigs=[r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')]
forest={'mossling':(7700,5000),'moss_beetle':(8000,5000),'walking_sapling':(9700,5000),'capling':(7900,5000),'bramble_hound':(10500,5000),'root_crawler':(9800,5000)}
crypt={'shade':(11500,4500),'bone_thrall':(16500,4300),'grave_moth':(14200,1800),'bone_scarab':(12400,1600),'shroudling':(11200,4300),'grave_crawler':(16100,1700)}
names={r['creature'] for r in rigs};assert names==set(forest) or names==set(crypt)
is_forest=names==set(forest);budgets=forest if is_forest else crypt
assert all(r.get('regular_finish_v1') for r in rigs)
scene=bpy.context.scene
def tris(o):
    o.data.calc_loop_triangles();return len(o.data.loop_triangles)
def activate(o):
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.hide_viewport=False;o.select_set(True);bpy.context.view_layer.objects.active=o
def reduce(o,cap,cleanup=True):
    if tris(o)>cap:
        activate(o);md=o.modifiers.new('Silhouette conserving runtime reduction','DECIMATE');md.ratio=max(.003,cap/tris(o));md.use_collapse_triangulate=True
        while list(o.modifiers).index(md)>0:bpy.ops.object.modifier_move_up(modifier=md.name)
        bpy.ops.object.modifier_apply(modifier=md.name)
    if cleanup:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.dissolve_degenerate(bm,dist=.0000003,edges=list(bm.edges));bm.to_mesh(o.data);bm.free()
    o.data.validate(verbose=False);o.data.update()
def join(parts):
    assert parts
    activate(parts[0])
    for p in parts:p.hide_set(False);p.hide_viewport=False;p.hide_render=False;p.select_set(True)
    if len(parts)>1:bpy.ops.object.join()
    return bpy.context.view_layer.objects.active
def isface(p):
    if not is_forest:return bool(p.get('detail_face'))
    return len(p.data.materials)==1 and any(x in p.data.materials[0].name for x in ('polished eyes','dark recess and mouth','eye catchlight'))
export=[]
for rig in rigs:
    key=rig['creature'];rig.location=(0,0,0);rig.hide_set(False);rig.hide_viewport=False;rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    parts=[p for p in rig.children_recursive if p.type=='MESH']
    scene.frame_set(0);bpy.context.view_layer.update()
    export.append(rig)
    for group,items,cap in [('core',[p for p in parts if not isface(p)],budgets[key][0]),('face',[p for p in parts if isface(p)],budgets[key][1])]:
        if not items:continue
        detail=[p for p in items if p.get('fitted_finish')]
        body=[p for p in items if not p.get('fitted_finish')]
        # Preserve raised details in the near version; reserve budget rather
        # than grow total geometry, and decimate the distance copy normally.
        original=sum(tris(p) for p in items)
        detailcap=round(cap*.23)
        if sum(tris(p) for p in detail)>detailcap:
            d=join(detail);reduce(d,detailcap);detail=[d]
        dt=sum(tris(p) for p in detail);assert dt<cap*.30
        if body:
            o=join(body)
            if group=='core' or not is_forest:reduce(o,cap-dt)
            if detail:
                o=join([o,*detail])
        else:o=join(detail)
        o.name=key+' '+group+' skinned sculpture'
        if 'Pigment' in o.data.color_attributes:o.data.color_attributes.active_color=o.data.color_attributes['Pigment']
        export.append(o)
        print('REFINED EXPORT',key,group,original,'=>',tris(o),'reserve',dt,flush=True)
        if group=='core':
            assert tris(o)<=cap+100,(key,tris(o),cap)
            o['sculpture_lod']='near';low=o.copy();low.data=o.data.copy();o.users_collection[0].objects.link(low)
            low.name=key+' distance sculpture';low['sculpture_lod']='far';reduce(low,round(cap*(.42 if is_forest else .43)))
            export.append(low)
            print('REFINED DISTANCE',key,tris(low),flush=True)
    assert len(rig.animation_data.nla_tracks)==3
    for tr in rig.animation_data.nla_tracks:tr.mute=False
for m in bpy.data.materials:
    if not m.use_nodes:continue
    nd=m.node_tree.nodes;bs=nd.get('Principled BSDF')
    if bs is None:continue
    imgs=[n for n in nd if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
    if imgs:
        m.node_tree.links.new(imgs[0].outputs['Color'],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
    m.use_backface_culling=False
bpy.ops.object.select_all(action='DESELECT')
for o in export:o.hide_set(False);o.hide_viewport=False;o.select_set(True)
props=bpy.ops.export_scene.gltf.get_rna_type().properties
args=dict(filepath=str(out),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,export_skins=True,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=87 if is_forest else 88,export_yup=True)
if 'export_vertex_color' in props:args['export_vertex_color']='ACTIVE'
bpy.ops.export_scene.gltf(**args)
