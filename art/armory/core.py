"""Model surgery helpers. All original names/slot metadata and pre-existing action tracks are retained."""
import bpy,bmesh,math,os,random
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi,sqrt,exp
import numpy as np
scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
IS_BOSS='Regent' in rig.name
C=bpy.data.collections.new('Sculpture III • artist-directed replacement surfaces')
scene.collection.children.link(C)
def mat(name,col,rough=.75,metal=0,emission=0,vertex=False):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
    nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    if emission:bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=emission
    if vertex:
        a=nt.nodes.new('ShaderNodeVertexColor');a.layer_name='Pigment';nt.links.new(a.outputs['Color'],bs.inputs['Base Color'])
    return m
def mesh(name,verts,faces,material,set_,slot,weights=None,uv=None,colors=None,closed=False):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    if closed:
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(name,me);C.objects.link(ob);ob['asset_set']=set_;ob['equip_slot']=slot;ob['set']=set_;ob['slot']=slot
    me.materials.append(bpy.data.materials[material] if isinstance(material,str) else material)
    for p in me.polygons:p.use_smooth=True
    if uv is not None:
        lay=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for i in p.loop_indices:lay.data[i].uv=uv[me.loops[i].vertex_index]
    if colors is not None:
        lay=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');lay.data.foreach_set('color',np.asarray(colors,dtype=np.float32).reshape(-1));me.color_attributes.active_color=lay
    bind(ob,weights or 'head')
    return ob
def bind(ob,weights):
    for vg in list(ob.vertex_groups):ob.vertex_groups.remove(vg)
    if isinstance(weights,str):weights=[{weights:1.}]*len(ob.data.vertices)
    elif callable(weights):weights=[weights(v.co) for v in ob.data.vertices]
    groups={}
    for i,w in enumerate(weights):
        for n,k in w.items():
            if k>.00001:groups.setdefault(n,[]).append((i,k))
    for n,items in groups.items():
        vg=ob.vertex_groups.new(name=n)
        for i,k in items:vg.add([i],float(k),'REPLACE')
    if not any(m.type=='ARMATURE' for m in ob.modifiers):
        md=ob.modifiers.new('Shared character skeleton','ARMATURE');md.object=rig;md.use_deform_preserve_volume=True
    ob.parent=rig
    for m in ob.modifiers:
        if m.type=='ARMATURE':m.use_deform_preserve_volume=True
def erase(predicate):
    gone=[o for o in bpy.data.objects if o.type=='MESH' and predicate(o)]
    for o in gone:bpy.data.objects.remove(o,do_unlink=True)
    return len(gone)
def gauss(x,c,w):return exp(-((x-c)/w)**2)
def mix(a,b,t):return a*(1-t)+b*t
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def hermite(values,t):
    n=len(values);f=max(0,min(n-1,t*(n-1)));i=min(n-2,int(f));u=f-i
    a,b,c,d=[values[max(0,min(n-1,j))] for j in (i-1,i,i+1,i+2)]
    return .5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
def interp_nonuniform(xs,ys,x):
    # monotonic piecewise Hermite interpolation, preventing accidental ring overshoot.
    if x<=xs[0]:return ys[0]
    if x>=xs[-1]:return ys[-1]
    j=next(i for i in range(len(xs)-1) if xs[i]<=x<=xs[i+1]);h=xs[j+1]-xs[j];t=(x-xs[j])/h
    d=(ys[j+1]-ys[j])/h
    def slope(i):
        if i==0:return (ys[1]-ys[0])/(xs[1]-xs[0])
        if i==len(xs)-1:return (ys[-1]-ys[-2])/(xs[-1]-xs[-2])
        l=(ys[i]-ys[i-1])/(xs[i]-xs[i-1]);r=(ys[i+1]-ys[i])/(xs[i+1]-xs[i])
        return 0 if l*r<=0 else 2*l*r/(l+r)
    m0=slope(j);m1=slope(j+1)
    return (2*t**3-3*t*t+1)*ys[j]+(t**3-2*t*t+t)*h*m0+(-2*t**3+3*t*t)*ys[j+1]+(t**3-t*t)*h*m1
def pathmesh(name,pts,width,depth,material,set_,slot,weight,steps=24,n=12,normal=(0,-1,0),section=None):
    ps=[Vector(p) for p in pts];vs=[];fs=[];uv=[];last=None
    for i in range(steps+1):
        t=i/steps;p=hermite(ps,t);ta=(hermite(ps,min(1,t+.002))-hermite(ps,max(0,t-.002))).normalized()
        no=Vector(normal);no=(no-ta*no.dot(ta))
        if no.length<.01:no=Vector((1,0,0))-ta*ta.x
        no.normalize();si=ta.cross(no).normalized()
        if last is not None and si.dot(last)<0:si=-si;no=-no
        last=si
        w=max(.00015,hermite(width,t));d=max(.00015,hermite(depth,t))
        for j in range(n):
            a=j/n*2*pi;u,v=section[j] if section else (cos(a),sin(a));vs.append(tuple(p+w*u*si+d*v*no));uv.append((j/n,t))
    for i in range(steps):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;fs.append((a,b,b+n,a+n))
    fs += [tuple(reversed(range(n))),tuple(steps*n+j for j in range(n))]
    return mesh(name,vs,fs,material,set_,slot,weight,uv,closed=True)
def ellipsoid(name,center,axes,material,set_,slot,weight,seg=24,rows=12,rot=None):
    vs=[];fs=[];uv=[];c=Vector(center)
    for i in range(rows+1):
        phi=pi*i/rows
        for j in range(seg):
            a=2*pi*j/seg;p=Vector((axes[0]*max(.0001,sin(phi))*cos(a),axes[1]*max(.0001,sin(phi))*sin(a),axes[2]*-cos(phi)))
            if rot:p=rot@p
            vs.append(tuple(c+p));uv.append((j/seg,i/rows))
    for i in range(rows):
        for j in range(seg):
            a=i*seg+j;b=i*seg+(j+1)%seg;fs.append((a,b,b+seg,a+seg))
    fs += [tuple(reversed(range(seg))),tuple(rows*seg+j for j in range(seg))]
    return mesh(name,vs,fs,material,set_,slot,weight,uv,closed=True)
def rest():
    rig.animation_data.action=None
    for p in rig.pose.bones:
        p.rotation_mode='QUATERNION';p.rotation_quaternion=Quaternion();p.location=(0,0,0);p.scale=(1,1,1)
    bpy.context.view_layer.update()
def add_bones(specs):
    rest();bpy.ops.object.select_all(action='DESELECT');rig.hide_set(False);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
    for name,head,tail,parent,normal in specs:
        b=rig.data.edit_bones.new(name);b.head=head;b.tail=tail;b.parent=rig.data.edit_bones[parent] if parent else None
        if normal is not None:b.align_roll(Vector(normal))
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,*_ in specs:rig.pose.bones[n].rotation_mode='QUATERNION'
    rig.select_set(False)
