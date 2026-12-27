"""Generate twelve original Overgrowth landmarks, save a detailed native master,
and export a draw-call-batched mobile geometry catalog with material textures."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from sculpt_kit import *
import sculpt_kit as sk
from grove import *
out=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/tmp/overgrowth-grove'
modules=[]
if bpy.data.filepath and any(o.get('landmark') for o in bpy.data.objects):
    for root in bpy.data.objects:
        if root.get('landmark'):
            root.location=(0,0,0);root.rotation_euler=(0,0,0);root.scale=(1,1,1);modules.append((root,[o for o in root.children if o.type=='MESH']))
    bpy.context.view_layer.update()
    sk.MATS={m.name:m for m in bpy.data.materials if m.name.startswith('Overgrowth • ')}
else:
    clear();modules=[]
    for fn in [oak,shrine,menhir,boulder,lambda:oak(True),stump,log,lambda:menhir(True),fern_colony,fungi_colony,root_tangle,plinth]:
        rig=fn();parts=list(sk.PARTS);name=rig['landmark'];root=bpy.data.objects.new('Grove '+name,None);sk.COL.objects.link(root);root['landmark']=name
        # Static props have no per-vertex skin; convert from master sculpt helpers.
        for ob in parts:ob.modifiers.clear();ob.vertex_groups.clear();ob.parent=root
        bpy.data.objects.remove(rig,do_unlink=True)
        modules.append((root,parts));print('BUILT',name,len(parts),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=out+'-master.blend',compress=True)
budget={'ancient_oak':32000,'twisted_oak':30000,'weathered_shrine':11000,'standing_stone':7500,'moss_boulder':8000,'hollow_stump':9000,'fallen_log':10000,'rooted_menhir':9000,'woodland_ferns':8500,'toadstool_colony':10000,'root_tangle':7500,'moss_plinth':9000}
for root,parts in modules:
    name=root['landmark'];canopy=[p for p in parts if 'densely sculpted leaf canopy' in p.name];other=[p for p in parts if p not in canopy]
    if name=='weathered_shrine' and root.get('scarlet_vow'):
        from gate_lod import prepare_gate
        prepare_gate(root,parts)
        continue
    if name=='woodland_ferns' and root.get('moon_bracken'):
        from bracken_lod import prepare_bracken
        prepare_bracken(root,parts)
        continue
    for label,meshparts in [('contours',other),('canopy',canopy)]:
        if not meshparts:continue
        # Allocate a share of the existing gate budget to its chased
        # bronze, folded prayer strips and hanging glass. Avoid collapsing
        # the fine suspended parts into the older, dense stonework.
        ornaments=[p for p in meshparts if p.get('votive_ironwork')]
        meshparts=[p for p in meshparts if not p.get('votive_ironwork')]
        reserve=0
        if ornaments:
            assert name=='weathered_shrine' and label=='contours'
            bpy.ops.object.select_all(action='DESELECT')
            for part in ornaments:part.select_set(True)
            fit=ornaments[0];bpy.context.view_layer.objects.active=fit;bpy.ops.object.join()
            nt=sum(max(0,len(p.vertices)-2) for p in fit.data.polygons)
            if nt>2550:
                dec=fit.modifiers.new('Retain the chased fittings','DECIMATE');dec.ratio=2550/nt;dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name)
            reserve=sum(max(0,len(p.vertices)-2) for p in fit.data.polygons)
            assert 1500<reserve<=2600
        bpy.ops.object.select_all(action='DESELECT')
        for ob in meshparts:ob.select_set(True)
        ob=meshparts[0];bpy.context.view_layer.objects.active=ob;bpy.ops.object.join();ob.name=name+' '+label+' sculpture';ob.parent=root
        triangles=sum(max(0,len(p.vertices)-2) for p in ob.data.polygons)
        target=(budget[name]-20500 if canopy and label=='contours' else 20500 if canopy else budget[name])
        target-=reserve
        if triangles>target and label!='canopy':
            dec=ob.modifiers.new('Game surface reduction','DECIMATE');dec.ratio=target/triangles;dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name)
        if ornaments:
            fit.select_set(True);ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join()
            print('RESERVED LANTERN ARCH TRIANGLES',reserve,flush=True)
        # Preserve canopy density and the folded blade silhouette. Rebuild
        # each 10-triangle native leaf as 6 triangles, retaining its shaped
        # boundary, raised center, UV and individual pigment. No billboard.
        if label=='canopy' and not ob.get('spray_groups'):
            old=ob.data;verts=[];faces=[];colors=[];uv=[]
            pigment=old.color_attributes['Pigment'];uvs=old.uv_layers.active
            uvby=[(0,0)]*len(old.vertices)
            for loop in old.loops:uvby[loop.vertex_index]=tuple(uvs.data[loop.index].uv)
            for blade in range(len(old.vertices)//9):
                i=blade*9;b=len(verts)
                for j in [0,1,4,7,6,3,5]:
                    verts.append(tuple(old.vertices[i+j].co));colors.append(tuple(pigment.data[i+j].color));uv.append(uvby[i+j])
                for j in range(6):faces.append((b+j,b+(j+1)%6,b+6))
            me=bpy.data.meshes.new(name+' dense distance foliage');me.from_pydata(verts,[],faces);me.update();me.materials.append(old.materials[0])
            pv=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=pv
            for i,c in enumerate(colors):pv.data[i].color=c
            lay=me.uv_layers.new(name='UVMap')
            for loop in me.loops:lay.data[loop.index].uv=uv[loop.vertex_index]
            for poly in me.polygons:poly.use_smooth=True
            ob.data=me
        ob['sculpture_lod']='near';ob.data.validate(verbose=False);ob.data.update()
        # Distance mesh uses the same actual surface and painted UVs. Keep
        # every sculpted canopy layer represented, using a deterministic
        # spatially interleaved leaf sample rather than any flat billboard.
        lo=ob.copy();lo.data=ob.data.copy();ob.users_collection[0].objects.link(lo);lo.name=ob.name+' • distance';lo['sculpture_lod']='far'
        if label=='canopy' and ob.get('spray_groups'):
            from crown_lod import lower_crown
            lo.data=lower_crown(ob.data,ob['spray_groups'],name)
        elif label=='canopy':
            me=ob.data;verts=[];faces=[];colors=[];uv=[]
            pigment=me.color_attributes['Pigment'];uvs=me.uv_layers.active
            uvby=[(0,0)]*len(me.vertices)
            for l in me.loops:uvby[l.vertex_index]=tuple(uvs.data[l.index].uv)
            for blade in range(0,len(me.vertices)//7,2):
                i=blade*7;b=len(verts)
                for j in range(7):verts.append(tuple(me.vertices[i+j].co));colors.append(tuple(pigment.data[i+j].color));uv.append(uvby[i+j])
                for j in range(6):faces.append((b+j,b+(j+1)%6,b+6))
            lowMesh=bpy.data.meshes.new(name+' retained distance leaf geometry');lowMesh.from_pydata(verts,[],faces);lowMesh.update();lowMesh.materials.append(me.materials[0])
            pv=lowMesh.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');lowMesh.color_attributes.active_color=pv
            for i,c in enumerate(colors):pv.data[i].color=c
            lay=lowMesh.uv_layers.new(name='UVMap')
            for l in lowMesh.loops:lay.data[l.index].uv=uv[l.vertex_index]
            for poly in lowMesh.polygons:poly.use_smooth=True
            lo.data=lowMesh
        else:
            bpy.ops.object.select_all(action='DESELECT');lo.select_set(True);bpy.context.view_layer.objects.active=lo
            dec=lo.modifiers.new('Distance silhouette preservation','DECIMATE');dec.ratio=.38 if label=='contours' else .45;dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name)
        lo.data.validate(verbose=False);lo.data.update()
        print('LOD',name,label,sum(max(0,len(p.vertices)-2) for p in lo.data.polygons),flush=True)
        print('OPTIMIZED',name,label,triangles,'=>',sum(max(0,len(p.vertices)-2) for p in ob.data.polygons),flush=True)
for m in sk.MATS.values():
    nd=m.node_tree.nodes;bs=nd.get('Principled BSDF');imgs=[n for n in nd if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('-color.png')]
    if imgs:m.node_tree.links.new(imgs[0].outputs['Color'],bs.inputs['Base Color']);bs.inputs['Base Color'].default_value=(1,1,1,1)
    m.use_backface_culling=False
bpy.ops.object.select_all(action='DESELECT')
for root,_ in modules:
    root.select_set(True)
    for ob in root.children:ob.select_set(True)
bpy.ops.export_scene.gltf(use_selection=True,filepath=out+'.glb',export_format='GLB',export_animations=False,export_extras=True,export_skins=False,export_apply=False,export_normals=True,export_tangents=False,export_image_format='JPEG',export_jpeg_quality=85,export_yup=True,export_vertex_color='ACTIVE')
