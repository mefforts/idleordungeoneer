"""Arrange the editable Blender sculpt authorship files in a review gallery.
Usage: blender -b SOURCE.blend -P arrange_master.py -- OUT.blend
The separate runtime GLBs are always exported with modules at the origin."""
import bpy,sys,os
from mathutils import Vector,Quaternion
from math import pi
args=sys.argv[sys.argv.index('--')+1:];out=os.path.abspath(args[0]);sc=bpy.context.scene
creatures=[o for o in bpy.data.objects if o.get('creature')]
landmarks=[o for o in bpy.data.objects if o.get('landmark')]
roots=sorted(creatures or landmarks,key=lambda o:o.get('creature',o.get('landmark','')))
guardian_gallery=any(o.get('creature')=='elder_grove' for o in creatures)
cols=3 if creatures else 4;dx=3.75 if guardian_gallery else 2.6 if creatures else 4.15;dy=2.6 if creatures else 4.0
for i,ob in enumerate(roots):
    ob.location=((i%cols-(cols-1)*.5)*dx,(i//cols-(len(roots)//cols-1)*.5)*dy,0)
    # Native master's tracks are muted in rest; select and unmute a named
    # NLA track when editing one creature's animation.
    if ob.animation_data:
        for track in ob.animation_data.nla_tracks:track.mute=True
for image in bpy.data.images:
    if image.source=='FILE':
        if not image.packed_file:image.pack()
        image.filepath='//../materials/'+os.path.basename(image.filepath)
# Neutral studio and cameras are part of the editable gallery, not runtime.
world=bpy.data.worlds.new('Overgrowth gallery world');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.18,.22,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55;sc.world=world
def light(name,xyz,target,energy,color,size):
    ob=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));sc.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.energy=energy;ob.data.color=color;ob.data.shape='DISK';ob.data.size=size
light('Warm key',(-4,-6,8),(0,0,.65),1700 if creatures else 3600,(1,.86,.69),7)
light('Cool edge',(5,5,7),(0,0,.65),1800 if creatures else 3300,(.57,.79,1),6)
light('Face fill',(3,-5,5),(0,0,.65),700 if creatures else 1800,(.8,.91,1),5)
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.028));ground=bpy.context.object;ground.name='Gallery floor • not exported'
mat=bpy.data.materials.new('Gallery charcoal');mat.diffuse_color=(.035,.043,.051,1);ground.data.materials.append(mat)
camdata=bpy.data.cameras.new('Gallery camera');cam=bpy.data.objects.new('Gallery camera',camdata);sc.collection.objects.link(cam);sc.camera=cam;camdata.type='ORTHO'
cam.location=(.0,-13 if guardian_gallery else -11 if creatures else -16,7.5 if guardian_gallery else 10 if creatures else 17);cam.rotation_euler=(Vector((0,0,1.75 if guardian_gallery else .65 if creatures else 1.0))-cam.location).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=12.7 if guardian_gallery else 8.9 if creatures else 17.4
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.resolution_x=1500;sc.render.resolution_y=1000;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.region_3d.view_distance=13 if guardian_gallery else 9 if creatures else 18;sp.region_3d.view_location=(0,0,1.75 if guardian_gallery else .7);sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
            sp.shading.type='MATERIAL';sp.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
