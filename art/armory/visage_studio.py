"""True native head/face review, closer than the wardrobe contact sheet."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');rig.hide_set(False);rig.hide_viewport=False
for track in rig.animation_data.nla_tracks:track.mute=True
rig.animation_data.action=None
for bone in rig.pose.bones:bone.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
for o in list(scene.objects):
    if o.type in ['LIGHT','CAMERA']:bpy.data.objects.remove(o,do_unlink=True)
camdata=bpy.data.cameras.new('Visage studio');cam=bpy.data.objects.new('Visage studio',camdata);scene.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=.345
target=Vector((0,-.005,1.689))
def area(name,color,power,pos,size):
    light=bpy.data.lights.new(name,'AREA');light.color=color;light.energy=power;light.shape='DISK';light.size=size
    o=bpy.data.objects.new(name,light);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm planar key',(1,.84,.71),13,(-.46,-.59,1.96),.36)
area('Soft daylight fill',(.70,.84,1),4,(.42,-.62,1.78),.45)
area('Cold hair edge',(.58,.79,1),15,(.44,.46,1.93),.32)
world=bpy.data.worlds.new('Visage stage');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.18,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5;scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=True
scene.render.resolution_x=690;scene.render.resolution_y=740;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92
for label,kit,az in [('face-front','bare',0),('face-three-quarter','bare',.56),('face-profile','bare',1.43),('oathbound-face','oathbound',.33),('wayfarer-face','wayfarer',.33),('riftwarden-face','riftwarden',.33)]:
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.get('asset_set'):continue
        a=o['asset_set'];slot=o.get('equip_slot');show=(a=='base' and (slot!='hair' or kit=='bare')) or (a==kit and slot=='headgear')
        o.hide_render=not show;o.hide_viewport=not show;o.hide_set(not show)
    camdata.ortho_scale=.345 if kit=='bare' else .410
    cam.location=target+Vector((math.sin(az)*.68,-math.cos(az)*.68,.015))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True)
    print('VISAGE REVIEW',label,flush=True)
print('FACIAL CONTROLS',[b.name for b in rig.pose.bones if any(q in b.name.lower() for q in ('eye','brow','lip','mouth','lid','jaw'))],flush=True)
