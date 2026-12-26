"""Native recovered/refined Sovereign contact sheet."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rig=next(o for o in scene.objects if o.type=='ARMATURE')
parts=[o for o in rig.children_recursive if o.type=='MESH']
for tr in rig.animation_data.nla_tracks:tr.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
for o in list(scene.objects):
    if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
# Review the actual imported mesh and native skin, not generated concept art.
points=[o.matrix_world@v.co for o in parts for v in o.data.vertices]
low=Vector([min(v[i] for v in points) for i in range(3)]);high=Vector([max(v[i] for v in points) for i in range(3)])
size=max(high[i]-low[i] for i in range(3));target=(low+high)/2
camdata=bpy.data.cameras.new('Sovereign review');cam=bpy.data.objects.new('Sovereign review',camdata);scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO'
def area(name,co,p,pos,sz):
    data=bpy.data.lights.new(name,'AREA');data.color=co;data.energy=p;data.shape='DISK';data.size=sz
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
area('Warm planar light',(1,.85,.67),size*size*140,target+Vector((-1.3,-1.5,1.6))*size,size*.65)
area('Cold edge',(.48,.69,1),size*size*100,target+Vector((1.1,.85,.55))*size,size*.48)
area('Soft frontal fill',(.76,.88,1),size*size*30,target+Vector((.6,-1.6,.5))*size,size*.94)
world=bpy.data.worlds.new('Sovereign studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.18,1);world.node_tree.nodes['Background'].inputs[1].default_value=.35;scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=True;scene.render.resolution_x=600;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
# glTF importer maps Y-up to Z-up. The character faces -Y in native coordinates.
for label,az,detail,pose in [('sovereign-front',0,False,None),('sovereign-threequarter',.55,False,None),('sovereign-face',.32,True,None),('sovereign-invocation',.40,False,'Regent • invocation'),('sovereign-cleave',.55,False,'Regent • oath cleave')]:
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    if pose:
        a=bpy.data.actions[pose];rig.animation_data.action=a
        if hasattr(a,'slots') and len(a.slots):rig.animation_data.action_slot=a.slots[0]
        scene.frame_set(round(a.frame_range[0]+.54*(a.frame_range[1]-a.frame_range[0])))
    else:scene.frame_set(0)
    bpy.context.view_layer.update()
    focus=target if not detail else Vector((target.x,target.y,low.z+(high.z-low.z)*.83))
    camdata.ortho_scale=size*(1.16 if not detail else .43)
    cam.location=focus+Vector((math.sin(az)*2.6,-math.cos(az)*2.6,.20))*size;cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True)
    print('REGENT REVIEW',label,flush=True)
