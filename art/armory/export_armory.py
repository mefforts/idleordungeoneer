import bpy,os,math,json,sys
from mathutils import Quaternion
import numpy as np
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');boss='Regent' in rig.name;scene=bpy.context.scene
combat='--combat' in sys.argv[sys.argv.index('--')+1:];assert not (combat and boss)
rig.animation_data.action=None
for p in rig.pose.bones:p.rotation_quaternion=Quaternion();p.location=(0,0,0);p.scale=(1,1,1)
bpy.context.view_layer.update()
GEAR={}
for o in bpy.data.objects:
    if o.type=='MESH' and o.get('asset_set') in ('base','weapons','oathbound','riftwarden','wayfarer','regent'):
        GEAR.setdefault((o['asset_set'],o['equip_slot']),[]).append(o)
portrait=None
if rig.get("vigil_portrait_v2") and ('base','head') in GEAR:
    import runpy
    from pathlib import Path
    portrait=runpy.run_path(str(Path(__file__).resolve().with_name("vigil_finish.py")))
    portrait["prepare"](GEAR[('base','head')])
# Distinct, actual sculpt meshes for the play camera. The full inspection
# export remains much denser and has identical slot names, materials, weights,
# facial/cloth/hand bones and authored motion. Budget each constituent shape
# before joining to keep thin edging, folds, eyes and disconnected fasteners.
def combat_budget(k):
    group,slot=k
    if group=='base':return {'body':6500,'head':4700,'hair':3100}[slot]
    if group=='weapons':return {'bow':4700,'glaive':2800,'greatsword':2600,'longsword':2500,'shield':1700,'staff':2500}[slot]
    return {'boots':1450,'chest':2200,'cloak':2250,'hands':650,'headgear':2400,'legs':360,'neck':560,'shoulders':850,'waist':1500}[slot.split('.')[0]]
def reduce_constituents(obs,k):
    counts=[]
    for o in obs:o.data.calc_loop_triangles();counts.append(len(o.data.loop_triangles))
    # Every original separate part retains a small, real surface. Protect
    # weapon strings, eye margins, high-frequency bone weights and jewelry.
    floor=[]
    for o,n in zip(obs,counts):
        name=o.name.lower()
        if ('string' in name or 'nocked arrow' in name) and k==('weapons','bow'):minimum=min(n,160)
        elif k==('base','head') and rig.get('portrait_vow') and 'eye reflection' in name:minimum=min(n,12 if 'split' in name else 29)
        elif k==('base','head') and any(x in name for x in ('lash margin','wetline','iris','eye reflection','mouth opening','brow','alar recess')):minimum=min(n,110)
        elif any(x in name for x in ('finger','thumb','pinky','phalanx')):minimum=min(n,45)
        elif k[1]=='cloak' and 'cloak • double-sided tailored textile' in name:minimum=min(n,1000)
        elif k[1]=='cloak' and 'scarf' in name and 'double-sided tailored textile' in name:minimum=min(n,240)
        elif k[1]=='cloak' and 'cape •' in name:minimum=min(n,24)
        else:minimum=min(n,20 if n>120 else 10)
        floor.append(minimum)
    budget=max(combat_budget(k),sum(floor)+80)
    remaining=max(0,budget-sum(floor));strength=np.array([max(0,n-f)**.84 for n,f in zip(counts,floor)]);total=max(1,float(strength.sum()))
    for o,n,f,w in zip(obs,counts,floor,strength):
        target=min(n,max(f,int(f+remaining*w/total)))
        if n<=target or n<25:continue
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
        dec=o.modifiers.new('Combat camera retained contour','DECIMATE');dec.ratio=max(.01,target/n);dec.use_collapse_triangulate=True
        while list(o.modifiers).index(dec)>0:bpy.ops.object.modifier_move_up(modifier=dec.name)
        bpy.ops.object.modifier_apply(modifier=dec.name)
    bpy.ops.object.select_all(action='DESELECT')
stats={}
for k,obs in GEAR.items():
    stitched=any('cape •' in o.name for o in obs)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.hide_set(False);o.hide_render=False;o.hide_viewport=False
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        for md in list(o.modifiers):
            if md.type!='ARMATURE':bpy.ops.object.modifier_apply(modifier=md.name)
        # Preserve the fine string and nocked arrow, while simplifying the
        # larger laminated limb, wrap and collar surfaces individually.
        if not combat and k==('weapons','bow') and 'string' not in o.name.lower() and not o.name.startswith('Arrow'):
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
    if combat:reduce_constituents(obs,k)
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
    if k==('base','head'):ratio=.74
    elif k==('base','hair'):ratio=.39
    elif k[1]=='cloak' and stitched:ratio=.55
    elif k[1] in ('cloak','waist') or k==('regent','body'):ratio=.39
    elif k[0]=='base':ratio=.42
    if combat:ratio=1.
    if ratio<.99:
        dec=ob.modifiers.new('Export mobile LOD','DECIMATE');dec.ratio=ratio
        while list(ob.modifiers).index(dec)>0:bpy.ops.object.modifier_move_up(modifier=dec.name)
        bpy.ops.object.modifier_apply(modifier=dec.name)
    if 'Pigment' in ob.data.color_attributes:ob.data.color_attributes.active_color=ob.data.color_attributes['Pigment']
    if portrait and k==('base','head'):portrait["finish"](ob,combat)
    ob.data.calc_loop_triangles();stats[ob.name]={'triangles':len(ob.data.loop_triangles),'vertices':len(ob.data.vertices)}
    print('Batched', 'combat' if combat else 'inspection', ob.name,stats[ob.name],flush=True)
bpy.ops.object.select_all(action='DESELECT');rig.hide_set(False);rig.select_set(True);bpy.context.view_layer.objects.active=rig
for o in rig.children:
    if o.type=='MESH' and o.get('asset_set'):o.select_set(True)
name='Mourning-Regent' if boss else 'Oathbound'
kw=dict(filepath=sys.argv[sys.argv.index('--')+1],export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_extras=True,export_apply=False,export_yup=True)
props=bpy.ops.export_scene.gltf.get_rna_type().properties
if 'export_vertex_color' in props:kw['export_vertex_color']='MATERIAL'
bpy.ops.export_scene.gltf(**kw)
with open(sys.argv[sys.argv.index('--')+1]+'.mesh.json','w') as f:json.dump(stats,f,indent=2)
