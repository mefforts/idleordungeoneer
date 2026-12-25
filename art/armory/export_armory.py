import bpy,os,math,json,sys
from mathutils import Quaternion
import numpy as np
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');boss='Regent' in rig.name;scene=bpy.context.scene
rig.animation_data.action=None
for p in rig.pose.bones:p.rotation_quaternion=Quaternion();p.location=(0,0,0);p.scale=(1,1,1)
bpy.context.view_layer.update()
GEAR={}
for o in bpy.data.objects:
    if o.type=='MESH' and o.get('asset_set') in ('base','weapons','oathbound','riftwarden','wayfarer','regent'):
        GEAR.setdefault((o['asset_set'],o['equip_slot']),[]).append(o)
stats={}
for k,obs in GEAR.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.hide_set(False);o.hide_render=False;o.hide_viewport=False
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        for md in list(o.modifiers):
            if md.type!='ARMATURE':bpy.ops.object.modifier_apply(modifier=md.name)
        # Preserve the fine string and nocked arrow, while simplifying the
        # larger laminated limb, wrap and collar surfaces individually.
        if k==('weapons','bow') and 'string' not in o.name.lower() and not o.name.startswith('Arrow'):
            o.data.calc_loop_triangles();n=len(o.data.loop_triangles)
            if n>500:
                dec=o.modifiers.new('Mobile bow contour reduction','DECIMATE');dec.ratio=.33 if n>1400 else .50
                while list(o.modifiers).index(dec)>0:bpy.ops.object.modifier_move_up(modifier=dec.name)
                bpy.ops.object.modifier_apply(modifier=dec.name)
        # Preserve colour attributes of painted sclera/skin/hair during batched joins.
        if any(x.data.color_attributes.get('Pigment') for x in obs):
            ca=o.data.color_attributes.get('Pigment')
            if ca is None:
                ca=o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
                c=(1.,1.,1.,1.)
                if any(m and m.name.startswith('Regent • age-darkened articulated phalanx') for m in o.data.materials):c=(.43,.37,.27,1.)
                ca.data.foreach_set('color',np.tile(c,len(ca.data)).astype(np.float32))
            o.data.color_attributes.active_color=ca
        o.select_set(False)
    for o in obs:o.select_set(True)
    # prefer a painted object as active, if present
    bpy.context.view_layer.objects.active=obs[0]
    if len(obs)>1:bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active
    ob.name=('REGENT__'+k[1] if boss else ('BASE' if k[0]=='base' else ('WPN' if k[0]=='weapons' else 'EQ'))+'__'+k[0]+'__'+k[1]);ob['asset_set']=k[0];ob['equip_slot']=k[1]
    ratio=.53
    if k==('weapons','bow'):ratio=1.
    if k[1]=='headgear':ratio=.16
    if k[1].startswith('boots.'):ratio=.13
    if k==('base','head'):ratio=.52
    elif k==('base','hair'):ratio=.39
    elif k[1] in ('cloak','waist') or k==('regent','body'):ratio=.39
    elif k[0]=='base':ratio=.42
    if ratio<.99:
        dec=ob.modifiers.new('Export mobile LOD','DECIMATE');dec.ratio=ratio
        while list(ob.modifiers).index(dec)>0:bpy.ops.object.modifier_move_up(modifier=dec.name)
        bpy.ops.object.modifier_apply(modifier=dec.name)
    if 'Pigment' in ob.data.color_attributes:ob.data.color_attributes.active_color=ob.data.color_attributes['Pigment']
    ob.data.calc_loop_triangles();stats[ob.name]={'triangles':len(ob.data.loop_triangles),'vertices':len(ob.data.vertices)}
    print('Batched',ob.name,stats[ob.name],flush=True)
bpy.ops.object.select_all(action='DESELECT');rig.hide_set(False);rig.select_set(True);bpy.context.view_layer.objects.active=rig
for o in rig.children:
    if o.type=='MESH' and o.get('asset_set'):o.select_set(True)
name='Mourning-Regent' if boss else 'Oathbound'
kw=dict(filepath=sys.argv[sys.argv.index('--')+1],export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_extras=True,export_apply=False,export_yup=True)
props=bpy.ops.export_scene.gltf.get_rna_type().properties
if 'export_vertex_color' in props:kw['export_vertex_color']='MATERIAL'
bpy.ops.export_scene.gltf(**kw)
with open(sys.argv[sys.argv.index('--')+1]+'.mesh.json','w') as f:json.dump(stats,f,indent=2)
