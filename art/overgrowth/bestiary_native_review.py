"""Neutral native review of existing regular forest and crypt bestiary sculpts."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rigs={o["creature"]:o for o in bpy.data.objects if o.type=="ARMATURE" and "creature" in o}
assert len(rigs)==6,tuple(rigs)
inventory={name:[{'name':p.name,'vertices':len(p.data.vertices),'material':[m.name for m in p.data.materials if m]} for p in rig.children_recursive if p.type=='MESH'] for name,rig in rigs.items()}
(out/'inventory.json').write_text(json.dumps(inventory,indent=2))
def add_area(name,color,energy,pos,target,size):
    data=bpy.data.lights.new(name,'AREA');data.color=color;data.energy=energy;data.shape='DISK';data.size=size
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();return ob
for o in list(scene.objects):
    if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
camdata=bpy.data.cameras.new('Guardian review camera');cam=bpy.data.objects.new('Guardian review camera',camdata);scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO'
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.025));floor=bpy.context.object;floor.name='Neutral review stage'
mat=bpy.data.materials.new('Neutral studio');mat.diffuse_color=(.047,.061,.078,1);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=mat.diffuse_color;bs.inputs['Roughness'].default_value=.84;floor.data.materials.append(mat)
world=bpy.data.worlds.new('Neutral guardian stage');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.11,.14,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.45;scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.resolution_x=460;scene.render.resolution_y=520;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
for name,rig in rigs.items():
    parts=[o for o in rig.children_recursive if o.type=='MESH']
    assert parts
    for other in rigs.values():
        for o in other.children_recursive:
            if o.type=='MESH':o.hide_render=other!=rig;o.hide_viewport=other!=rig;o.hide_set(other!=rig)
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    action=next(a for a in bpy.data.actions if a.name.startswith(name+' • ') and a.name.endswith('idle'))
    rig.animation_data.action=action
    if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
    scene.frame_set(int((action.frame_range[0]+action.frame_range[1])/2))
    deps=bpy.context.evaluated_depsgraph_get();deps.update()
    points=[]
    for o in parts:points.extend(o.evaluated_get(deps).matrix_world@Vector(v) for v in o.evaluated_get(deps).bound_box)
    low=Vector(tuple(min(v[i] for v in points) for i in range(3)));high=Vector(tuple(max(v[i] for v in points) for i in range(3)));target=(low+high)/2
    size=max(high.x-low.x,high.y-low.y,high.z-low.z);target.z=low.z+(high.z-low.z)*.49
    for o in list(scene.objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
    add_area('Warm angular key',(1,.80,.54),size*size*180, target+Vector((-1.2,-1.25,1.5))*size,target,size*.63)
    add_area('Cool edge',(.46,.70,1),size*size*100,target+Vector((1.3,.85,.85))*size,target,size*.70)
    add_area('Soft frontal fill',(.72,.83,1),size*size*35,target+Vector((.35,-1.6,.3))*size,target,size)
    camdata.ortho_scale=size*1.20
    for label,az in [('front',.42)]:
        cam.location=target+Vector((math.sin(az)*2.4,-math.cos(az)*2.4,.48))*size
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(name+'-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
        print('BESTIARY REVIEW',name,label,flush=True)
