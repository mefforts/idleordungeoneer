"""Render the Salvage Stations add-on with the original modular armor."""

import bpy, sys, os
from pathlib import Path
from mathutils import Vector as V

out = Path(sys.argv[sys.argv.index("--") + 1])
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
with bpy.data.libraries.load(str(out / "Salvage-Stations.blend")) as (a, b):
    b.objects = [o for o in a.objects if any(name in o for name in ('foxfire mattock','sable fan','facet chisel'))]
    b.actions = [o for o in a.actions if o.startswith("Iron Vigil")]
assert len(b.objects) == len(b.actions) == 3
for o in b.objects:
    scene.collection.objects.link(o)
    o.parent = rig
    o.parent_type = "BONE"
    o.parent_bone = "weapon.R"
rig.hide_set(False)
rig.hide_viewport = False
for tr in rig.animation_data.nla_tracks:
    tr.mute = True
render = out / "review"
render.mkdir(parents=True, exist_ok=True)
scene.render.engine = "CYCLES"
scene.cycles.samples = int(os.environ.get("SALVAGE_SAMPLES", "7"))
scene.cycles.use_denoising = True
scene.render.threads_mode = "FIXED"
scene.render.threads=int(os.environ.get("SALVAGE_THREADS","1"))
scene.render.resolution_x = scene.render.resolution_y = int(os.environ.get("SALVAGE_RES", "520"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 93
cam = scene.camera
# Temporary workpiece guides are for checking registration from the chosen
# camera, never saved in the catalog or in the native source.
def guide(name,a,b,r,tone):
 a,b=V(a),V(b)
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=(b-a).length,location=(a+b)*.5)
 o=bpy.context.object
 o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 mat=bpy.data.materials.new(name)
 mat.diffuse_color=(*tone,1.)
 mat.use_nodes=True
 mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*tone,1.)
 o.data.materials.append(mat)
 return o
sys.path.insert(0,str(Path(__file__).resolve().parent))
from salvage_motion import (SOIL,FURROW,LOOP,FOUND,HINGE,PIVOT,lift,rotation,salvage,shard,HANDLE,brushing,vise,polish)
from salvage_bake import KINDS
import math
def workpiece(label,pieces):
 group=bpy.data.objects.new(label,None)
 scene.collection.objects.link(group)
 for o in pieces:o.parent=group
 return group
sample=workpiece("Bail and shard",[
 guide("Handle",(-.075,0,0),(.075,0,0),.014,(.36,.16,.03)),
 guide("Bail L",(-.068,0,0),(-.052,0,-.105),.009,(.51,.21,.05)),
 guide("Bail R",(.068,0,0),(.052,0,-.105),.009,(.51,.21,.05)),
 guide("Stud",(-.055,0,-.105),(.055,0,-.105),.011,(.63,.32,.09)),
 guide("Plate",(0,.020,-.201),(0,-.020,-.201),.102,(.063,.257,.213)),
 guide("Raised eye",(0,-.020,-.201),(0,-.026,-.201),.054,(.75,.46,.135))
])
surface=guide("Marl",(-.034,-.687,.03),(-.034,-.687,SOIL.z),.162,(.19,.09,.055))
tangent=rotation('x',124)@V((0,1,0))
shardGuide=workpiece("Plaque and tab",[
 guide("Tablet",(0,0,-.024),(0,0,0),.121,(.141,.257,.278)),
 guide("Seal",(0,0,-.001),(0,0,.0001),.068,(.61,.351,.156)),
 guide("Tab",(.104,0,-.014),HANDLE,.012,(.53,.194,.065)),
 guide("Support",HANDLE-tangent*.060,HANDLE+tangent*.060,.014,(.65,.4,.11))])
stone=workpiece("Lapidary vise",[
 guide("Spindle",(0,-.243,0),(0,-.078,0),.0145,(.3,.093,.049)),
 guide("Culet",(0,-.080,0),(0,-.038,0),.022,(.71,.44,.14)),
 guide("Crown",(0,-.042,0),(0,.006,0),.091,(.185,.61,.719)),
 guide("Upper",(0,.006,0),(0,.031,0),.075,(.298,.747,.824)),
 guide("Table",(0,.031,0),(0,.054,0),.057,(.617,.961,.97))])
frames=[
 ("polish-raise","polish","wayfarer",24,(-3.56,-3.256,1.68),(0,-.154,.96),2.04),
 ("polish-bite","polish","wayfarer",40,(-3.56,-3.256,1.68),(0,-.154,.96),2.04),
 ("polish-edge","polish","wayfarer",46,(-2.7,-3.72,2.596),(0,-.447,1.116),.724),
 ("polish-chisel","polish",None,40,(-2.096,-4.77,1.635),(-.101,-.455,1.21),.44),
 ("clean-start","clean","wayfarer",8,(-2.82,-4.04,1.69),(0,-.163,.973),2.062),
 ("clean-dust","clean","wayfarer",24,(-2.82,-4.04,1.69),(0,-.163,.973),2.062),
 ("clean-lift","clean","wayfarer",60,(-2.82,-4.04,1.69),(0,-.163,.973),2.062),
 ("clean-face","clean","wayfarer",40,(-1.7,-3.47,3.154),(0,-.363,1.058),.84),
 ("clean-fan","clean",None,48,(-3.14,-2.44,1.84),(-.194,-.349,1.144),.48),
 ("scavenge-raise","scavenge","wayfarer",15,(-2.66,-4.074,1.49),(0,-.20,.71),1.76),
 ("scavenge-draw","scavenge","wayfarer",32,(-2.66,-4.074,1.49),(0,-.20,.71),1.76),
 ("scavenge-lift","scavenge","wayfarer",52,(-2.66,-4.074,1.49),(0,-.20,.71),1.76),
 ("scavenge-front","scavenge","wayfarer",32,(1.3,-3.13,1.53),(0,-.20,.71),1.76),
 ("scavenge-rear","scavenge","wayfarer",32,(-2.55,3.45,1.82),(0,-.20,.71),1.84),
 ("scavenge-mattock","scavenge",None,32,(-2.43,-1.91,1.15),(-.118,-.608,.367),.716)
]
for label, kind, kit, fr, eye, target, scale in frames:
    if os.environ.get("SALVAGE_VIEWS") and label not in os.environ.get("SALVAGE_VIEWS", "").split(","):
        continue
    rest=fr/64
    if kind=='scavenge':
        f=lift(rest)
        sample.location=LOOP.lerp(FOUND,f)
        sample.rotation_mode='QUATERNION'
        sample.rotation_quaternion=rotation('z',HINGE)@rotation('x',PIVOT*f)
    for o in stone.children:o.hide_render=not(kit and kind=='polish')
    if kind=='polish':stone.matrix_world=vise(rest)
    for o in shardGuide.children:o.hide_render=not(kit and kind=='clean')
    if kind=='clean':shardGuide.matrix_world=shard(rest)
    for o in [*sample.children,surface]:o.hide_render=not(kit and kind=='scavenge')
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if o.get("asset_set"):
            group = o["asset_set"]
            slot = o.get("equip_slot")
            visible = bool(kit) and ((group == "base" and (slot!="hair" or kit=="wayfarer")) or (group == kit and (slot!="headgear" or kit!="wayfarer")))
        elif o.get("labor_kind"):
            visible = o["labor_kind"] == kind
        else:
            continue
        o.hide_render = not visible
        o.hide_viewport = not visible
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    a = bpy.data.actions["Iron Vigil • " + KINDS[kind]]
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    scene.frame_set(1 + fr)
    bpy.context.view_layer.update()
    tool = next(o for o in b.objects if o.get("labor_kind") == kind)
    contact = tool.matrix_world @ V(tool["contact"])
    print("NATIVE SALVAGE", kind, fr, contact, flush=True)
    if kind=="scavenge":
        assert (contact-salvage(rest)[0]@V(tool["contact"])).length<.0001
    if kind=='clean':
        assert (contact-brushing(rest)[0]@V(tool["contact"])).length<.0001
    if kind=='polish':
        assert (contact-polish(rest)[0]@V(tool["contact"])).length<.0001
    if kit:
        deps=bpy.context.evaluated_depsgraph_get()
        planes=[]
        for obj in scene.objects:
            if obj.type!='MESH' or obj.hide_render or not obj.get("asset_set"):continue
            o=obj.evaluated_get(deps)
            z=min([(o.matrix_world@v.co).z for v in o.data.vertices]+[1])
            if z<.12:planes.append((round(z,4),o.name))
        print('FLOOR',label,sorted(planes)[:12],flush=True)
    cam.location = eye
    cam.rotation_euler = (V(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    scene.render.filepath = str(render / (label + ".jpg"))
    bpy.ops.render.render(write_still=True)
