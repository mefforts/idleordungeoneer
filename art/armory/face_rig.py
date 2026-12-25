"""Oathbound expression study: fitted eyelid closure, brow posing and labial corners.
All controls remain independently editable alongside the existing skull and equipment.
"""
import bpy, math, os, sys
from mathutils import Vector,Quaternion
from math import exp,sqrt
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
scene=bpy.context.scene
rig.animation_data.action=None
for p in rig.pose.bones:p.rotation_quaternion=Quaternion();p.location=(0,0,0);p.scale=(1,1,1)
bpy.ops.object.select_all(action='DESELECT')
rig.hide_set(False);rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
bones=rig.data.edit_bones
for s,side in [(-1,'L'),(1,'R')]:
    cx,cz=s*.0375,1.6823+(s==1)*.0006
    # Local Y is the blink axis perpendicular to the tilted canthus line;
    # closure scales about the actual eye opening, preserving both canthi.
    slope=s*.0041/.0218
    b=bones.new('face.eye.'+side);b.head=(cx,-.064,cz);b.tail=b.head+Vector((-slope,0,1)).normalized()*.018
    b.align_roll(Vector((0,-1,0)));b.parent=bones['head']
    for name,x,y,z in [('brow.inner',s*.025,-.065,1.702),('brow.outer',s*.051,-.056,1.705),('mouth',s*.018,-.062,1.611)]:
        b=bones.new('face.'+name+'.'+side);b.head=(x,y,z);b.tail=(x,y,z+.014);b.align_roll(Vector((0,-1,0)));b.parent=bones['head']
bpy.ops.object.mode_set(mode='OBJECT')
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def g(x,c,r):return exp(-((x-c)/r)**2)
def add_weights(o,i,weights):
    total=sum(weights.values())
    if total>1:weights={k:v/total for k,v in weights.items()};total=1
    if total<.99999:weights['head']=1-total
    for name,w in weights.items():
        if w<.00001:continue
        group=o.vertex_groups.get(name) or o.vertex_groups.new(name=name);group.add([i],w,'REPLACE')
for o in bpy.data.objects:
    if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='head':continue
    skull='craniofacial sculpture' in o.name
    eyes=any(x in o.name for x in ('corneal eye','Jade iris','eye reflection','lash margin','Lower wetline'))
    brow='Intent brow' in o.name
    mouth='mouth opening' in o.name
    if not (skull or eyes or brow or mouth):continue
    for v in o.data.vertices:
        x,y,z=v.co;s=-1 if x<0 else 1;side='L' if s<0 else 'R';cx=s*.0375;cz=1.6823+(s==1)*.0006
        u=(x-cx)/.0218;center=cz+s*u*.0041
        height=.0075 if z>=center else .005
        r=sqrt(u*u+((z-center)/height)**2)
        if eyes:w={'face.eye.'+side:1.}
        elif brow:
            k=smooth((abs(x)-.024)/.026)
            w={'face.brow.inner.'+side:1-k,'face.brow.outer.'+side:k}
        elif mouth:
            k=smooth((abs(x)-.002)/.019)
            w={'face.mouth.'+side:k}
        else:
            # Craniofacial orbital loops: full weight on lid boundary, fall off
            # across tarsal creases and cheek/brow planes rather than moving the skull.
            forward=smooth((-y-.035)/.018)
            eye=smooth((2.15-r)/1.02)*forward
            k=smooth((abs(x)-.024)/.026)
            bw=.87*g(z,1.704,.011)*g(abs(x),.041,.030)*forward*(1-eye)
            mw=.85*g(z,1.611,.012)*g(abs(x),.021,.016)*smooth((abs(x)-.002)/.019)*forward
            w={'face.eye.'+side:eye,'face.brow.inner.'+side:bw*(1-k),'face.brow.outer.'+side:bw*k,'face.mouth.'+side:mw}
            if sum(w.values())<.00001:continue
        for group in o.vertex_groups:group.remove([v.index])
        add_weights(o,v.index,w)
print('Facial rig constructed:',[b.name for b in rig.data.bones if b.name.startswith('face.')],flush=True)
# Rest state untouched; independent controls saved in native master.
rig.animation_data.action=bpy.data.actions.get('Idle • drawn weapon');scene.frame_set(1)
out=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
