"""Pack authoring image data and avoid shipping local machine paths."""
import bpy,os,sys
scene=bpy.context.scene
for image in bpy.data.images:
 if image.source=='FILE':
  if not image.packed_file:
   if not os.path.isfile(bpy.path.abspath(image.filepath)):raise RuntimeError('Missing authored image: '+image.name)
   image.pack()
  image.filepath='//textures/'+os.path.basename(image.filepath)
# All text blocks are project-generated/non-scripted; remove if any are not
# part of the model. This file is the model and its actions, not execution code.
for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
for o in bpy.data.objects:
 if o.type=='ARMATURE':
  o.name='Oathbound_Armature'
# Keep the stage and the currently selected oathbound loadout editable.
# Preview all original weapon variants and all armor slots by unhiding them.
for o in bpy.data.objects:
 if o.type!='MESH' or not o.get('asset_set'):continue
 kit=o.get('asset_set');slot=o.get('equip_slot')
 visible=kit=='base' and slot!='hair' or kit=='oathbound' or kit=='weapons' and slot in ('longsword','shield')
 o.hide_render=not visible;o.hide_viewport=False;o.hide_set(not visible)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
