"""Retain the native rig and sculpt; refine tailored cloth and packed surfaces.
Run with Blender on the refined native file: -- <generated maps> <out.blend>.
"""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
maps=Path(args[0]);out=args[1]
for path in sorted(maps.glob('*.png')):
    old=bpy.data.images.get(path.name)
    if old is None:
        print('not used:',path.name);continue
    new=bpy.data.images.load(str(path),check_existing=False)
    new.colorspace_settings.name=old.colorspace_settings.name
    new.pack();new.filepath='//textures/'+path.name
    old.name=path.name+'.previous';new.name=path.name
    for mat in bpy.data.materials:
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE' and node.image==old:node.image=new
    if old.users==0:bpy.data.images.remove(old)
    print('material:',path.name,new.size[:])
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
def getbone(n):return arm.data.bones[n]
def subdivide(obj):
    bpy.context.view_layer.objects.active=obj
    obj.hide_set(False);obj.select_set(True)
    m=obj.modifiers.new('Tailor sculpt surface','SUBSURF');m.levels=1;m.render_levels=1
    # Smooth the sewn garment in bind-space, before pose deformation.
    bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)
    obj.select_set(False)
def g(k,w):return math.exp(-.5*(k/w)**2)
for obj in bpy.data.objects:
    if obj.type!='MESH' or obj.get('asset_set')!='base' or obj.get('equip_slot')!='body':continue
    label=obj.name
    if 'Continuous sleeve' not in label and 'Continuous fitted leg' not in label and 'Tailored gambeson' not in label:continue
    subdivide(obj)
    for v in obj.data.vertices:
        p=v.co
        if 'Tailored gambeson' in label:
            x,y,z=p;rad=Vector((x,y*1.48,0));rad.normalize()
            # Waist tension from the belt and irregular bias lines toward underarm.
            a=math.atan2(y*1.48,x);dr=0
            for i,c in enumerate([.935,.977,1.018]):
                crease=z-c-.014*math.sin(a*2.0+i*1.1)-.009*math.cos(a*3.0+i)
                dr+=.0017*g(crease,.009)-.0012*g(crease+.012,.007)
            dr+=.0020*g(z-(1.31+.13*abs(x)),.028)*math.sin(a*3+z*15)
            v.co+=rad*dr
        else:
            sleeve='Continuous sleeve' in label;side='L' if label.endswith(' L') else 'R'
            b1=getbone(('upper_arm.' if sleeve else 'thigh.')+side);b2=getbone(('forearm.' if sleeve else 'shin.')+side)
            start,mid,end=b1.head_local,b1.tail_local,b2.tail_local
            axis=(end-start).normalized()
            front=Vector((0,-1,0));lateral=axis.cross(front).normalized()
            along=(p-mid).dot(axis);center=mid+axis*along
            radial=p-center
            if radial.length<.001:continue
            radial.normalize();angle=math.atan2(radial.dot(lateral),radial.dot(front))
            # Asymmetrical compression folds at the bending joint. Keep the
            # outer side relatively taut, with a less uniform ridge spacing.
            compression=.35+.65*(.5+.5*math.cos(angle+(1.8 if sleeve else -.4)))**1.4
            span=.055 if sleeve else .075;dr=0
            for i,c in enumerate([-.037,-.010,.023,.052] if sleeve else [-.051,-.016,.024,.062]):
                k=along-c-.012*math.sin(angle*1.5+i*.71)-.009*math.sin(angle*3-i*.65)
                dr+=((.0033 if sleeve else .0042)*g(k,.0085 if sleeve else .011)-.0018*g(k+.011,.007))*compression*g(along,span)
            cuff=(p-end).dot(axis)
            dr+=.0017*g(cuff+.026-.008*math.sin(angle*2),.008)-.0014*g(cuff+.035,.006)
            v.co+=radial*dr
    obj.data.update();print('tailored:',label,len(obj.data.vertices))

# The upper neck has overlap with the cranial surface in a neutral pose,
# but its old flared rear rim protruded through the jaw during rotation.
# Recontour the top into the lower skull's interior, and leave the
# sternocleidomastoid, throat and neck weights intact.
for obj in bpy.data.objects:
    if obj.type!='MESH':continue
    if 'Sculpted neck' in obj.name:
        for v in obj.data.vertices:
            x,y,z=v.co
            a=max(0,min(1,(z-1.554)/.036));a=a*a*(3-2*a)
            back=max(0,min(1,(y-.011)/.044))
            v.co.z+=.023*a*(.22+.78*back)
            v.co.y-=.019*a*back
            v.co.x*=1-.12*a
        obj.data.update()
    if 'Pinna •' in obj.name:
        pigment=obj.data.color_attributes.get('Pigment')
        for i,v in enumerate(obj.data.vertices):
            x,y,z=v.co;side=1 if x>0 else -1
            # Give the inner concha a more organic asymmetrical depression,
            # avoiding the concentric dish silhouette of the previous ear.
            zy=(z-1.655)/.025;yy=(y-.002)/.014
            r=math.sqrt(zy*zy+yy*yy)
            v.co.y+=.0021*zy*zy-.0018*zy
            # Bridge the antihelix into a rising fork and deepen the canal.
            fork=g(yy-.22-.4*zy,.18)*g(zy-.12,.53)
            canal=g(yy+.28,.25)*g(zy+.17,.25)
            v.co.x+=side*(.0017*fork-.0022*canal)
            if pigment:
                c=pigment.data[i].color
                depth=max(0,1-r)*.43+canal*.37
                pigment.data[i].color=(c[0]*(1-depth*.58),c[1]*(1-depth*.88),c[2]*(1-depth*.80),c[3])
        obj.data.update()
    if 'close crown and irregular hairline' in obj.name:
        pigment=obj.data.color_attributes.get('Pigment')
        for i,v in enumerate(obj.data.vertices):
            x,y,z=v.co;angle=math.atan2(x,y-.011)
            # Subdued undercut and fine striation in exposed gaps between
            # primary locks; no bright solid patch below the temple clumps.
            scale=.47+.10*math.sin(42*angle+18*z)+.055*math.cos(77*angle-24*z)
            if pigment:
                c=pigment.data[i].color
                pigment.data[i].color=(c[0]*scale,c[1]*scale,c[2]*scale,c[3])
            if z<1.752:
                radial=Vector((x,y-.011,0));radial.normalize()
                v.co+=radial*(.00055*math.sin(42*angle+18*z))
        obj.data.update()
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
