"""Generate native sculpt master and two runtime-quality variants.
Usage: blender -b -t 12 -P export_creatures.py -- /tmp/overgrowth
The six character rigs retain independent skin weights and named action tracks."""
import os,sys,math,json,struct
sys.path.insert(0,os.path.dirname(__file__))
import sculpt_kit as sk
from sculpt_kit import *
from mossling import build_mossling
from capling import build_capling
from beetle import build_beetle
from sapling import build_sapling
from hound import build_hound
from crawler import build_crawler
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/tmp/overgrowth'
clear()
rigs=[]
for fn in [build_mossling,build_beetle,build_sapling,build_capling,build_hound,build_crawler]:
    rig=fn();rigs.append((rig,list(sk.PARTS)));print('BUILT',rig['creature'],len(sk.PARTS),flush=True)
    # The animation data is kept as named NLA strips. Names are stable and
    # the tracks are attached to exactly one rig rather than across all rigs.
    for clip in [a for a in bpy.data.actions if a.name.startswith(rig['creature']+' • ')]:
        track=rig.animation_data.nla_tracks.new();track.name=clip.name
        strip=track.strips.new(clip.name,0,clip);strip.name=clip.name
        track.mute=True
    rig.animation_data.action=None
SC.render.fps=30
bpy.ops.wm.save_as_mainfile(filepath=out+'-master.blend',compress=True)
# Native master is detailed and editable. The mobile export joins the parts of
# each creature into one skinned object and applies a geometry-aware budget.
# Keep small anatomical features intact via independent material subsets.
for rig,parts in rigs:
    for group,meshparts in [('core',[p for p in parts if len(p.data.materials)!=1 or p.data.materials[0] not in [GLOSS(),MATTE(),GLINT()]]),('face',[p for p in parts if len(p.data.materials)==1 and p.data.materials[0] in [GLOSS(),MATTE(),GLINT()]])]:
        if not meshparts:continue
        bpy.ops.object.select_all(action='DESELECT')
        for ob in meshparts:ob.select_set(True)
        ob=meshparts[0];bpy.context.view_layer.objects.active=ob
        bpy.ops.object.join();ob.name=rig['creature']+' '+group+' skinned sculpture'
        # Preserve material ID and UV, armature binding through decimation.
        triangles=sum(max(0,len(p.vertices)-2) for p in ob.data.polygons)
        budget=({'mossling':7700,'moss_beetle':8000,'walking_sapling':9700,'capling':7900,'bramble_hound':10500,'root_crawler':9800}.get(rig['creature'],8500) if group=='core' else 5000)
        if group=='core' and triangles>budget:
            dec=ob.modifiers.new('Game surface reduction','DECIMATE');dec.ratio=budget/triangles;dec.use_collapse_triangulate=True
            bpy.ops.object.modifier_move_up(modifier=dec.name)
            bpy.ops.object.modifier_apply(modifier=dec.name)
        ob.data.validate(verbose=False);ob.data.update()
        print('OPTIMIZED',rig['creature'],group,triangles,'=>',sum(max(0,len(p.vertices)-2) for p in ob.data.polygons),flush=True)
        if group=='core':
            ob['sculpture_lod']='near'
            low=ob.copy();low.data=ob.data.copy();ob.users_collection[0].objects.link(low);low.name=rig['creature']+' distance sculpture';low['sculpture_lod']='far'
            bpy.ops.object.select_all(action='DESELECT');low.select_set(True);bpy.context.view_layer.objects.active=low
            dec=low.modifiers.new('Distance mesh reduction','DECIMATE');dec.ratio=.42;dec.use_collapse_triangulate=True
            bpy.ops.object.modifier_move_up(modifier=dec.name);bpy.ops.object.modifier_apply(modifier=dec.name);low.data.validate(verbose=False);low.data.update()
            print('DISTANCE',rig['creature'],sum(max(0,len(p.vertices)-2) for p in low.data.polygons),flush=True)

    for tr in rig.animation_data.nla_tracks:tr.mute=False
# Export texture directly; COLOR_0 remains the separately painted diffuse factor.
# Master retains the multiply shader network.
for m in sk.MATS.values():
    nd=m.node_tree.nodes;bs=nd.get('Principled BSDF')
    images=[n for n in nd if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
    if images:
        m.node_tree.links.new(images[0].outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Base Color'].default_value=(1,1,1,1)
    m.use_backface_culling=False
props=bpy.ops.export_scene.gltf.get_rna_type().properties
print('GLTF properties',[(p.identifier,[e.identifier for e in p.enum_items] if p.type=='ENUM' else '') for p in props if p.identifier in ['export_vertex_color','export_animation_mode','export_image_format','export_materials']],flush=True)
args=dict(filepath=out+'.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_extras=True,export_skins=True,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=87,export_yup=True)
if 'export_vertex_color' in props:args['export_vertex_color']='ACTIVE'
bpy.ops.export_scene.gltf(**args)
