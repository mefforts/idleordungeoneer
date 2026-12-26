"""Studio contact sheet for the existing hero, with bind-space geometry inventory."""
import bpy, sys, os, json
from mathutils import Vector
from pathlib import Path

scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
rig.hide_set(False);rig.hide_viewport=False
for track in rig.animation_data.nla_tracks:track.mute=True
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
inventory=[]
for o in bpy.data.objects:
    if o.type!='MESH' or not o.get('asset_set'):continue
    a=[o.matrix_world @ v.co for v in o.data.vertices]
    if not a:continue
    inventory.append(dict(name=o.name,set=o.get('asset_set'),slot=o.get('equip_slot'),vertices=len(a),
      min=[round(min(v[k] for v in a),4) for k in range(3)],max=[round(max(v[k] for v in a),4) for k in range(3)],
      materials=[m.name for m in o.data.materials if m],groups=[g.name for g in o.vertex_groups]))
(out/'inventory.json').write_text(json.dumps(inventory,indent=2))
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=True
scene.render.resolution_x=560;scene.render.resolution_y=700;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=87
cam=scene.camera;cam.data.type='ORTHO';cam.data.ortho_scale=2.22
for kit,weapon,pose,frame in [('wayfarer','bow','bow stance',15),('oathbound','longsword','shield stance',14),('riftwarden','staff','staff stance',14)]:
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.get('asset_set'):continue
        a,slot=o.get('asset_set'),o.get('equip_slot')
        show=(a=='base' and slot!='hair') or a==kit or (a=='weapons' and (slot==weapon or kit=='oathbound' and slot=='shield'))
        o.hide_render=not show;o.hide_viewport=not show
    action=bpy.data.actions['Armory • '+pose];rig.animation_data.action=action
    if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
    scene.frame_set(frame);bpy.context.view_layer.update()
    for label,loc in [('front',(2.2,-5.8,2.05)),('back',(-2.4,5.8,2.15))]:
        cam.location=loc;cam.rotation_euler=(Vector((0,0,.94))-cam.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(kit+'-'+label+'.jpg'));bpy.ops.render.render(write_still=True)
        print('CONTACT',kit,label,flush=True)
