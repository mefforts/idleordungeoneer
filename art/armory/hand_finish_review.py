"""Actual native hand/gauntlet audit; do not edit the authored master."""
import bpy,sys,re,json,math
from pathlib import Path
from mathutils import Vector
scene=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
rig.hide_set(False);rig.hide_viewport=False
for track in rig.animation_data.nla_tracks:track.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def vec(v):return [round(x,5) for x in v]
for b in rig.data.bones:
 if re.search(r'hand|finger|thumb|index|middle|ring|pinky|little|palm|wrist',b.name,re.I):
  print('HAND BONE',b.name,vec(b.head_local),vec(b.tail_local),b.parent.name if b.parent else '-')
for o in list(bpy.data.objects):
 if o.type in ('CAMERA','LIGHT'):bpy.data.objects.remove(o,do_unlink=True)
 elif o.type=='MESH' and (re.search(r'palm|hand|thumb|finger|phalanx|knuckle|gauntlet|nail|metacarpal|index|middle|pinky|ring finger|glove',o.name,re.I) or str(o.get('equip_slot','')).startswith('hands')):
  pts=[o.matrix_world@v.co for v in o.data.vertices]
  bb=[[round(min(p[i] for p in pts),5) for i in range(3)],[round(max(p[i] for p in pts),5) for i in range(3)]]
  groups=[x.name for x in o.vertex_groups]
  print('HAND MESH',json.dumps([o.name,o.get('asset_set'),o.get('equip_slot'),len(pts),bb,groups]))
b=rig.data.bones.get('hand.R') or next(x for x in rig.data.bones if re.search('hand.*R$',x.name,re.I))
target=(b.head_local+b.tail_local)*.5
print('HAND TARGET',vec(target),b.name)
cd=bpy.data.cameras.new('Hand anatomy');cam=bpy.data.objects.new('Hand anatomy',cd);scene.collection.objects.link(cam);scene.camera=cam;cd.type='ORTHO';cd.ortho_scale=.29
def area(name,color,power,offset,size):
 l=bpy.data.lights.new(name,'AREA');l.color=color;l.energy=power;l.shape='DISK';l.size=size
 o=bpy.data.objects.new(name,l);scene.collection.objects.link(o);o.location=target+Vector(offset);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
area('Warm key',(1,.84,.72),9,(-.27,-.40,.39),.32)
area('Soft cool fill',(.70,.84,1),4,(.29,-.32,.10),.40)
area('Edge',(.66,.82,1),10,(.15,.36,.29),.27)
world=bpy.data.worlds.new('Hand studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.18,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55;scene.world=world
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True;scene.render.resolution_x=560;scene.render.resolution_y=680;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
for name,kit,az in [('bare-front','bare',0),('bare-side','bare',1.25),('bare-back','bare',3.14),('oathbound-hand','oathbound',.25),('wayfarer-hand','wayfarer',.25),('riftwarden-hand','riftwarden',.25),('oathbound-back','oathbound',3.14),('wayfarer-back','wayfarer',3.14),('riftwarden-back','riftwarden',3.14)]:
 for o in bpy.data.objects:
  if o.type!='MESH' or not o.get('asset_set'):continue
  show=o.get('asset_set')=='base' or (o.get('asset_set')==kit and str(o.get('equip_slot','')).split('.')[0] in ('hands','shoulders'))
  o.hide_render=not show;o.hide_viewport=not show;o.hide_set(not show)
 cam.location=target+Vector((math.sin(az)*.7,-math.cos(az)*.7,.04));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(name+'.jpg'));bpy.ops.render.render(write_still=True)

# Actual combat grip rather than a staged hand pose.
for kit,label,slot,side in [('oathbound','shield riposte','longsword','R'),('riftwarden','staff cast','staff','R'),('wayfarer','bow draw','bow','L')]:
 action=bpy.data.actions['Armory • '+label];rig.animation_data.action=action
 if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
 start,end=action.frame_range;scene.frame_set(round(start+(end-start)*.48));bpy.context.view_layer.update()
 posed=rig.pose.bones['hand.'+side];target=rig.matrix_world@posed.head.lerp(posed.tail,.55)
 for o in bpy.data.objects:
  if o.type=='LIGHT':
   offset={'Warm key':(-.27,-.40,.39),'Soft cool fill':(.29,-.32,.10),'Edge':(.15,.36,.29)}.get(o.name,(.2,-.3,.3))
   o.location=target+Vector(offset);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
  if o.type!='MESH' or not o.get('asset_set'):continue
  show=o.get('asset_set')=='base' or (o.get('asset_set')==kit and str(o.get('equip_slot','')).split('.')[0]=='hands') or (o.get('asset_set')=='weapons' and o.get('equip_slot')==slot)
  o.hide_render=not show;o.hide_viewport=not show;o.hide_set(not show)
 cd.ortho_scale=.34
 cam.location=target+Vector((-.36,-.63,.19));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/(kit+'-actual-grip.jpg'));bpy.ops.render.render(write_still=True)
