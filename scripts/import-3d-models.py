"""Build an editable Blender mesh library from the game's render geometry."""
import bpy, json, sys, math
from mathutils import Vector
source, destination = sys.argv[sys.argv.index('--')+1:]
data = json.load(open(source, encoding='utf8'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
for collection in list(bpy.data.collections):
    if collection.name == "Collection" and not collection.objects:
        bpy.data.collections.remove(collection)
materials, collections = {}, {}
def material(color, glow):
    key = (color, glow)
    if key not in materials:
        rgb = [int(color[i:i+2],16)/255 for i in (1,3,5)]
        # Blender shader input is linear; the web material color is sRGB.
        linear = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
        m = bpy.data.materials.new(('Luminous ' if glow else 'Material ')+color)
        m.diffuse_color = (*linear,1)
        m.use_nodes = True
        p=m.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value=(*linear,1)
        p.inputs["Roughness"].default_value=.7
        if glow:
            p.inputs["Emission Color"].default_value=(*linear,1)
            p.inputs["Emission Strength"].default_value=.5
        materials[key] = m
    return materials[key]
counts={}; categories=list(dict.fromkeys(m['category'] for m in data['models']))
for row in data['models']:
    cat=row['category']
    if cat not in collections:
        c=bpy.data.collections.new(cat);scene.collection.children.link(c);collections[cat]=c
    collection=collections[cat]
    count=counts.get(cat,0);counts[cat]=count+1
    root=bpy.data.objects.new(row['name'],None);collection.objects.link(root)
    root.empty_display_size=.45;root.location=(count*4.9,-categories.index(cat)*5.8,0)
    root['source']='Idle or Dungeoneer / original v12.1 3D browser geometry'
    for i,part in enumerate(row['parts']):
        name=f"{row['name']} · {part['name']} {i+1:02d}"
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(part['verts'],[],part['faces']);mesh.update()
        if part.get('smooth'):
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
        obj=bpy.data.objects.new(name,mesh);collection.objects.link(obj);obj.parent=root
        obj.data.materials.append(material(part['color'],part['glow']))
scene.world.color=(.12,.12,.12)
# Initial Material Color view for the editable library.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='SOLID'
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.region_3d.view_distance=56
            area.spaces.active.region_3d.view_location=Vector((12,-18,0))
bpy.ops.wm.save_as_mainfile(filepath=destination)
print('Saved',len(data['models']),'editable model studies')
