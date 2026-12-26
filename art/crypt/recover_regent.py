"""Recover an editable native starting point directly from the project's own
verified Regent GLB when the original high-resolution master is unavailable.
Preserve imported armature, material maps, and actions; do not rebuild a proxy.
"""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
source=Path(sys.argv[sys.argv.index('--')+1]);out=Path(sys.argv[sys.argv.index('--')+2]);out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(source))
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
parts=[o for o in rig.children_recursive if o.type=='MESH'];assert parts
def vector(v):return [round(x,6) for x in v]
inventory={'rig':rig.name,'scale':vector(rig.scale),'bones':[{'name':b.name,'head':vector(b.head_local),'tail':vector(b.tail_local),'parent':b.parent.name if b.parent else None} for b in rig.data.bones],
 'parts':[],'actions':[{'name':a.name,'range':vector(a.frame_range),'slots':[s.identifier for s in getattr(a,'slots',[]) ]} for a in bpy.data.actions],
 'tracks':[{'name':t.name,'strips':[{'name':st.name,'action':st.action.name if st.action else None} for st in t.strips]} for t in rig.animation_data.nla_tracks]}
for o in parts:
    smooth=[sum(p.use_smooth for p in o.data.polygons),len(o.data.polygons)]
    coords=[o.matrix_world@v.co for v in o.data.vertices]
    inventory['parts'].append({'name':o.name,'extras':dict(o.items()),'vertices':len(o.data.vertices),'materials':[(m.name if m else None) for m in o.data.materials],
    'bounds':[vector(Vector([min(v[i] for v in coords) for i in range(3)])),vector(Vector([max(v[i] for v in coords) for i in range(3)]))],
    'groups':[g.name for g in o.vertex_groups],'colors':[(a.name,a.domain,a.data_type) for a in o.data.color_attributes],'smooth':smooth})
(out/'inventory.json').write_text(json.dumps(inventory,indent=2,default=str))
# Keep an editable recovered master with only the project's packed contents.
for image in bpy.data.images:
    if image.source=='FILE' and not image.packed_file:image.pack()
    if image.packed_file:
        filename=Path(image.filepath).name
        if not filename or not Path(filename).suffix:
            filename=Path(image.name).name+('.jpg' if image.file_format=='JPEG' else '.png')
        image.filepath='//textures/'+filename
for a in bpy.data.actions:a.use_fake_user=True
for tr in rig.animation_data.nla_tracks:tr.mute=True
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pale-Sovereign-Recovered.blend'),compress=True)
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
for label,az,detail in [('sovereign-front',0,False),('sovereign-threequarter',.55,False),('sovereign-face',.32,True)]:
    focus=target if not detail else Vector((target.x,target.y,low.z+(high.z-low.z)*.83))
    camdata.ortho_scale=size*(1.16 if not detail else .43)
    cam.location=focus+Vector((math.sin(az)*2.6,-math.cos(az)*2.6,.20))*size;cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/(label+'.jpg'));bpy.ops.render.render(write_still=True)
    print('REGENT REVIEW',label,flush=True)
