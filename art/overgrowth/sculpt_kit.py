"""Original low-distance, artist-directed creature sculpt tools for Blackglass.
Meshes are shaped from anatomical contour sections and curved volumes, with
intentional relief and painted pigment. Blender native master retains every part."""
import bpy,bmesh,math,random,os,sys
from mathutils import Vector
from math import sin,cos,pi,sqrt,exp
from collections import defaultdict
random.seed(27)
SC=bpy.context.scene
RIG=None;COL=None;PARTS=[];PREFIX=''
MATS={}
TEXDIR=os.path.join(os.path.dirname(__file__),'materials')
def srgb(hex):
    s=hex.lstrip('#');rgb=[int(s[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4 for c in rgb)
def col(c):
    return srgb(c) if isinstance(c,str) else tuple(c)
def mix(a,b,t):
    a,b=col(a),col(b);return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def grade(c,f):
    return tuple(max(0,min(1,x*f)) for x in col(c))
def clamp(x,a=0,b=1):return min(b,max(a,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def gauss(x,c,w):return exp(-((x-c)/w)**2)
def cat(vals,t):
    n=len(vals);q=clamp(t)*(n-1);i=min(n-2,int(q));u=q-i
    a,b,c,d=[vals[max(0,min(n-1,j))] for j in (i-1,i,i+1,i+2)]
    return .5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
def sample(xs,ys,x):
    if x<=xs[0]:return ys[0]
    if x>=xs[-1]:return ys[-1]
    i=next(j for j in range(len(xs)-1) if xs[j]<=x<=xs[j+1]);t=(x-xs[i])/(xs[i+1]-xs[i])
    # Smooth Hermite with monotonic slopes, avoids swelling between hand placed contours.
    def slope(j):
        if j==0:return (ys[1]-ys[0])/(xs[1]-xs[0])
        if j==len(xs)-1:return (ys[j]-ys[j-1])/(xs[j]-xs[j-1])
        a=(ys[j]-ys[j-1])/(xs[j]-xs[j-1]);b=(ys[j+1]-ys[j])/(xs[j+1]-xs[j])
        return 0 if a*b<=0 else 2*a*b/(a+b)
    h=xs[i+1]-xs[i]
    return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h*slope(i)+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*h*slope(i+1)
def clear():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    for c in list(bpy.data.collections):
        if c.users==0 or c.name=='Collection':
            try:bpy.data.collections.remove(c)
            except:pass
def material(name,rough=.8,metal=0,emission=0,texture=None):
    if name in MATS:return MATS[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nd=m.node_tree.nodes;link=m.node_tree.links
    bs=nd.get('Principled BSDF');bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    pigment=nd.new('ShaderNodeVertexColor');pigment.layer_name='Pigment';link.new(pigment.outputs['Color'],bs.inputs['Base Color'])
    if texture:
        imgpath=os.path.join(TEXDIR,texture+'-color.png');normalpath=os.path.join(TEXDIR,texture+'-normal.png')
        if os.path.exists(imgpath):
            tex=nd.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(imgpath,check_existing=True);tex.image.pack();tex.extension='REPEAT'
            mult=nd.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1
            link.new(pigment.outputs['Color'],mult.inputs[1]);link.new(tex.outputs['Color'],mult.inputs[2]);link.new(mult.outputs[0],bs.inputs['Base Color'])
            nm=nd.new('ShaderNodeTexImage');nm.image=bpy.data.images.load(normalpath,check_existing=True);nm.image.colorspace_settings.name='Non-Color';nm.image.pack()
            normal=nd.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.92 if texture=='bark' else .90
            link.new(nm.outputs['Color'],normal.inputs['Color']);link.new(normal.outputs['Normal'],bs.inputs['Normal'])
    if emission:link.new(pigment.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=emission
    m.diffuse_color=(.2,.3,.16,1);MATS[name]=m;return m
BARK=lambda:material('Overgrowth • carved weathered wood',.84,texture='bark')
MOSS=lambda:material('Overgrowth • moss and leaves',.90,texture='moss')
CREAM=lambda:material('Overgrowth • fleshy mushroom & ivory',.78,texture='fiber')
CAP=lambda:material('Overgrowth • weathered mushroom cap',.82,texture='cap')
STONE=lambda:material('Overgrowth • moss-weathered stone',.92,texture='stone')
CHITIN=lambda:material('Overgrowth • deep burnished cuticle',.72,.045,texture='bark')
GLOSS=lambda:material('Overgrowth • polished eyes',.22,.03)
MATTE=lambda:material('Overgrowth • dark recess and mouth',.9)
GLINT=lambda:material('Overgrowth • eye catchlight',.24,0,.13)
def make_rig(prefix,bones):
    global RIG,COL,PARTS,PREFIX
    PREFIX=prefix;PARTS=[];COL=bpy.data.collections.new(prefix+' • sculpt master');SC.collection.children.link(COL)
    arm=bpy.data.armatures.new(prefix+' skeleton');RIG=bpy.data.objects.new('OG_'+prefix,arm);COL.objects.link(RIG);RIG['creature']=prefix;RIG.show_in_front=True
    bpy.context.view_layer.objects.active=RIG;RIG.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for k,(head,tail,parent) in bones.items():
        b=arm.edit_bones.new(prefix+'_'+k);b.head=head;b.tail=tail
        if parent:b.parent=arm.edit_bones[prefix+'_'+parent]
    bpy.ops.object.mode_set(mode='OBJECT');RIG.select_set(False)
    for b in RIG.pose.bones:b.rotation_mode='XYZ'
    return RIG
def mesh(name,verts,faces,mat,weights,colors,uv=None,closed=True,smooth_face=True):
    me=bpy.data.meshes.new(PREFIX+' '+name);me.from_pydata(verts,[],faces);me.update()
    if closed:
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new(PREFIX+' • '+name,me);COL.objects.link(ob);me.materials.append(mat)
    for p in me.polygons:p.use_smooth=smooth_face
    ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    for i,c in enumerate(colors):ca.data[i].color=(*c,1)
    me.color_attributes.active_color=ca
    if uv is not None:
        lay=me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            coords=[uv[me.loops[i].vertex_index] for i in p.loop_indices]
            seam=max(q[0] for q in coords)-min(q[0] for q in coords)>.50
            for i,q in zip(p.loop_indices,coords):lay.data[i].uv=((q[0]+1 if seam and q[0]<.25 else q[0]),q[1])
    if isinstance(weights,str):weights=[{weights:1} for _ in verts]
    groups=defaultdict(list)
    for i,w in enumerate(weights):
        total=sum(w.values())
        for key,val in w.items():
            if val>.0001:groups[key].append((i,val/total))
    for key,items in groups.items():
        vg=ob.vertex_groups.new(name=PREFIX+'_'+key)
        for i,val in items:vg.add([i],val,'REPLACE')
    md=ob.modifiers.new('Weighted creature skeleton','ARMATURE');md.object=RIG;md.use_deform_preserve_volume=True;ob.parent=RIG
    PARTS.append(ob);return ob
def grain(theta,t,depth=1):
    # Grain follows a longitudinal surface; long irregular ridges rather than uniform noise.
    u=theta+sin(t*8.3+theta*2)*.083+sin(t*17.7-theta)*.031
    ridge=(.5+.5*cos(u*13+sin(t*7.4)*.7))**9
    secondary=(.5+.5*cos(u*26+sin(t*13)*.7))**7
    return depth*(.60*ridge+.26*secondary+.14*sin(theta*6+t*24))
def loft(name,sections,mat,base,weights='body',n=40,m=35,sculpt=None,relief=.015,paint=None):
    # sections: z, x-center, y-center, transverse radii. Body front is -Y.
    zs=[r[0] for r in sections];fields=list(zip(*[r[1:] for r in sections]));verts=[];faces=[];colors=[];uv=[];w=[]
    for i in range(m+1):
        t=i/m;z=zs[0]+(zs[-1]-zs[0])*t;cx,cy,rx,ry=[sample(zs,field,z) for field in fields]
        for j in range(n):
            a=2*pi*j/n;g=grain(a,t);rr=1+relief*(sin(a*3+t*8)*.28+g*.7);x=cx+max(.001,rx)*cos(a)*rr;y=cy+max(.001,ry)*sin(a)*rr
            v=(x,y,z)
            if sculpt:v=sculpt(x,y,z,a,t)
            verts.append(v);uv.append((j/n,t))
            c=paint(v,a,t,g) if paint else grade(base,.77+.30*t+.28*(1-g)+.07*sin(a*3+t*6))
            colors.append(c);w.append(weights(v,t) if callable(weights) else {weights:1})
    for i in range(m):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple(m*n+j for j in range(n))])
    return mesh(name,verts,faces,mat,w,colors,uv)
def path(name,points,widths,depths,mat,base,bone='body',steps=20,n=14,normal=(0,-1,0),relief=.10,paint=None):
    # Curved anatomical cross sections with stable transport frame and deliberately
    # longitudinal carved relief. Each section blends continuous skin weights.
    pts=[Vector(p) for p in points];verts=[];faces=[];colors=[];uv=[];weights=[];prev=None
    for i in range(steps+1):
        t=i/steps;p=cat(pts,t);tan=(cat(pts,min(1,t+.003))-cat(pts,max(0,t-.003))).normalized()
        no=Vector(normal)-tan*Vector(normal).dot(tan)
        if no.length<.02:no=Vector((1,0,0))-tan*tan.x
        if no.length<.02:no=Vector((0,0,1))-tan*tan.z
        no.normalize();side=tan.cross(no).normalized()
        if prev is not None and side.dot(prev)<0:side=-side;no=-no
        prev=side;w=max(.0009,cat(widths,t));d=max(.0009,cat(depths,t))
        for j in range(n):
            a=2*pi*j/n;g=grain(a,t);r=1+relief*(g-.25);p1=p+side*(w*cos(a)*r)+no*(d*sin(a)*r);v=tuple(p1)
            verts.append(v);uv.append((j/n,t));colors.append(paint(v,a,t,g) if paint else grade(base,.74+.23*t+.35*(1-g)+.12*sin(a+t*3)))
            weights.append(bone(v,t) if callable(bone) else {bone:1})
    for i in range(steps):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;faces.append((a,b,b+n,a+n))
    faces += [tuple(reversed(range(n))),tuple(steps*n+j for j in range(n))]
    return mesh(name,verts,faces,mat,weights,colors,uv)
def ellipsoid(name,center,axes,mat,base,bone='body',n=28,m=16,rot=None,paint=None):
    c=Vector(center);verts=[];faces=[];colors=[];uv=[]
    def add(t,a):
        phi=pi*t;v=Vector((axes[0]*sin(phi)*cos(a),axes[1]*sin(phi)*sin(a),axes[2]*cos(phi)))
        if rot:v=rot@v
        p=tuple(v+c);verts.append(p);uv.append((a/(2*pi),1-t));colors.append(paint(p,a,t,0) if paint else grade(base,.88+.15*(1-t)))
    add(0,0)
    for i in range(1,m):
        for j in range(n):add(i/m,2*pi*j/n)
    bottom=len(verts);add(1,0)
    for j in range(n):faces.append((0,1+j,1+(j+1)%n))
    for i in range(m-2):
        for j in range(n):
            k=1+i*n+j;l=1+i*n+(j+1)%n;faces.append((k,l,l+n,k+n))
    for j in range(n):faces.append((bottom,1+(m-2)*n+(j+1)%n,1+(m-2)*n+j))
    return mesh(name,verts,faces,mat,bone,colors,uv)
def leaf(name,start,end,width,mat,base,bone='body',bend=(0,0,0),normal=(0,-1,0),lobe=0,step=14,n=10,thickness=.015):
    # Sculpted closed leaf / bark scute: cusped edges, raised central vein,
    # underside thickness and irregular taper. Each leaf is a genuine mesh.
    p0,p1=Vector(start),Vector(end);curve=Vector(bend);v=p1-p0;side=v.cross(Vector(normal)).normalized()
    if side.length<.01:side=v.cross(Vector((1,0,0))).normalized()
    no=side.cross(v).normalized();vs=[];fs=[];colors=[];uv=[]
    for i in range(step+1):
        t=i/step;center=p0+v*t+curve*(sin(pi*t));w=width*(max(.005,sin(pi*(t**.85)))**.72)*(.90+.10*cos(t*15+2*lobe))
        for j in range(n):
            a=j/n*2*pi;u=cos(a);th=sin(a)
            variation=1+lobe*.12*sin(t*6*pi)*abs(u)**3
            # top face folds along a longitudinal midrib, bottom surface is subdued.
            y=th*thickness*(.20+.8*sin(pi*t))+max(0,th)*width*.24*(1-abs(u))
            p=center+side*w*u*variation+no*y;vs.append(tuple(p));uv.append((j/n,t))
            factor=.62+.35*t+.25*max(0,th)+.18*(1-abs(u))+.08*sin(t*23+j*.6)
            colors.append(grade(base,factor))
    for i in range(step):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;fs.append((a,b,b+n,a+n))
    fs.extend([tuple(reversed(range(n))),tuple(step*n+j for j in range(n))])
    return mesh(name,vs,fs,mat,bone,colors,uv)
def twig(name,points,r,base,bone='body',n=12):
    return path(name,points,[r,r*.70,r*.38,.001],[r*.78,r*.58,r*.32,.001],BARK(),base,bone,steps=18,n=n,relief=.18)
def fissure(name,points,width,bone,base='#35291e'):
    return path(name,points,[width*.2,width,width*.45,.0008],[width*.2,width*.45,width*.3,.0007],MATTE(),base,bone,steps=12,n=6,relief=0)
def eye(name,x,y,z,w,h,bone,iris='#a8b84a',pupil='#15251c',look=0):
    # Orbital shape is recessed, not eyeballs stuck on the body.
    ellipsoid(name+' • socket',(x,y+.016,z),(w*1.11,.025,h*1.10),MATTE(),'#33271d',bone,n=20,m=10)
    ellipsoid(name+' • cornea',(x,y-.001,z),(w,.033,h),GLOSS(),'#241e14',bone,n=20,m=10)
    # Convex radially painted iris, built in the actual x-z optic plane.
    def disc(label,rx,rz,depth,outward,mat,base,radial=False):
        n=36 if radial else 24;rings=7 if radial else 4;vs=[];fs=[];colors=[];uv=[]
        for i in range(rings+1):
            r=max(.002,i/rings)
            for j in range(n):
                a=j/n*2*pi
                px=x+look+rx*r*cos(a);pz=z+rz*r*sin(a);py=y-outward-depth*(1-r*r)**.75
                vs.append((px,py,pz));uv.append((.5+.5*r*cos(a),.5+.5*r*sin(a)))
                if radial:
                    fibre=.72+.26*cos(a*29+.5*sin(a*7))**2+.13*cos(a*13)
                    factor=fibre*(.83+.21*gauss(r,.49,.28)-.47*smooth((r-.73)/.25))
                    c=grade(mix(base,'#c8ad50',.16*gauss(r,.43,.22)),factor)
                else:c=base
                colors.append(col(c))
        for i in range(rings):
            for j in range(n):
                a=i*n+j;b=i*n+(j+1)%n;fs.append((a,a+n,b+n,b))
        return mesh(name+' • '+label,vs,fs,mat,bone,colors,uv,closed=False)
    disc('iris radially painted',w*.84,h*.85,.013,.026,GLOSS(),iris,True)
    disc('optic pupil',w*.42,h*.46,.005,.040,GLOSS(),pupil)
    ellipsoid(name+' • soft upper glint',(x+look-w*.17,y-.046,z+h*.20),(w*.125,.004,h*.105),GLINT(),'#f8f1d5',bone,n=12,m=7)
    ellipsoid(name+' • secondary glint',(x+look+w*.22,y-.043,z-h*.15),(w*.065,.003,h*.055),GLINT(),'#b7d5c9',bone,n=10,m=6)
def mushroom(name,x,y,z,r,h,stem_bone,cap_color='#963f37'):
    path(name+' • curved stem',[(x,y,z),(x+.04*r,y,z+h*.4),(x+.11*r,y,z+h*.86)], [r*.22,r*.20,r*.30],[r*.22,r*.20,r*.30],CREAM(),'#c8b09b',stem_bone,steps=14,n=16,relief=.04)
    # Radial profile from center upper dome to lip, underside curled toward stem.
    rings=[(0.015,.51),(.30,.49),(.64,.39),(.88,.20),(1.0,.02),(.95,-.045),(.70,-.025),(.26,.04),(.015,.08)]
    vs=[];fs=[];cs=[];uv=[];N=40
    for i,(rad,zz) in enumerate(rings):
        for j in range(N):
            a=j/N*2*pi;q=1+.030*sin(a*5+.4)+.017*cos(a*9);vx=x+.11*r+r*rad*cos(a)*q;vy=y+r*.90*rad*sin(a)*q;vz=z+h+r*zz+r*.035*sin(a*3)*rad
            vs.append((vx,vy,vz));uv.append((j/N,i/(len(rings)-1)));cs.append(grade(cap_color if i<5 else '#cfb6a0',.81+.2*(1-rad)+.09*sin(a*5)))
    for i in range(len(rings)-1):
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,b+N,a+N))
    fs += [tuple(reversed(range(N))),tuple((len(rings)-1)*N+j for j in range(N))]
    ob=mesh(name+' • asymmetric cap',vs,fs,CAP(),stem_bone,cs,uv);ob.data.materials.append(CREAM())
    for p in ob.data.polygons:
        if sum(ob.data.vertices[i].co.z for i in p.vertices)/len(p.vertices)<z+h+r*.015:p.material_index=1
    for j in range(18):
        a=j*2*pi/18;leaf(name+' • underside lamella',(x+.11*r+cos(a)*r*.29,y+sin(a)*r*.26,z+h+.018*r),(x+.11*r+cos(a)*r*.87,y+sin(a)*r*.78,z+h-.02*r),r*.027,CREAM(),'#8e6f5b',stem_bone,bend=(0,0,-r*.033),normal=(0,0,-1),thickness=r*.012,step=7,n=6)
def mixbone(a,b,t):return {a:1-smooth(t),b:smooth(t)}
def setup_studio():
    world=bpy.data.worlds.new('Dark forest studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.11,.16,.19,1);world.node_tree.nodes['Background'].inputs[1].default_value=.40;SC.world=world
    def light(name,xyz,energy,color,size,target=(0,0,.6)):
        ob=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));SC.collection.objects.link(ob);ob.location=xyz;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.energy=energy;ob.data.color=color;ob.data.shape='DISK';ob.data.size=size
    light('Amber canopy key',(2.5,-3.4,4),220,(1,.86,.69),3.1);light('Cool forest edge',(-3,1.6,2.5),280,(.53,.81,1),2.3);light('Soft face fill',(-1.8,-2.9,1.3),79,(.77,.88,1),2)
    ground=bpy.data.materials.new('Studio charcoal');ground.diffuse_color=(.036,.045,.052,1)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.025));ob=bpy.context.object;ob.name='Studio floor';ob.data.materials.append(ground)
    ca=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',ca);SC.collection.objects.link(cam);SC.camera=cam;ca.type='ORTHO'
    SC.render.engine='CYCLES';SC.cycles.device='CPU';SC.cycles.samples=24;SC.cycles.use_denoising=False;SC.render.resolution_x=SC.render.resolution_y=800;SC.render.resolution_percentage=100;SC.render.image_settings.file_format='PNG'
    SC.view_settings.view_transform='AgX';SC.view_settings.look='AgX - Medium High Contrast'
    return cam
def camera(cam,xyz,target,scale):
    cam.location=xyz;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
def render(cam,filename,xyz,target,scale,size=800):
    camera(cam,xyz,target,scale);SC.render.resolution_x=SC.render.resolution_y=size;SC.render.filepath=filename;bpy.ops.render.render(write_still=True)
def pose(rig,k,angles=(0,0,0),location=(0,0,0),scale=(1,1,1)):
    b=rig.pose.bones[rig['creature']+'_'+k];b.rotation_euler=angles;b.location=location;b.scale=scale
def anim(rig,name,frames,fn):
    if not rig.animation_data:rig.animation_data_create()
    a=bpy.data.actions.new(rig['creature']+' • '+name);a.use_fake_user=True;rig.animation_data.action=a
    for i in frames:
        for b in rig.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
        fn(i,i/frames[-1])
        for b in rig.pose.bones:
            b.keyframe_insert(data_path='rotation_euler',frame=i,group=b.name);b.keyframe_insert(data_path='location',frame=i,group=b.name);b.keyframe_insert(data_path='scale',frame=i,group=b.name)
    for fc in a.fcurves:
        for key in fc.keyframe_points:key.interpolation='BEZIER'
    rig.animation_data.action=None
    for b in rig.pose.bones:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
    return a

def mossier(name,start,end,width,base,bone='body',bend=(0,0,0),normal=(0,-1,0),segments=22):
    # Fern-frond contour with true lobed margins, folded central ridge and a
    # separate underside. Builds readable moss silhouettes without cards.
    p0,p1=Vector(start),Vector(end);v=p1-p0;curve=Vector(bend);no=Vector(normal)-v.normalized()*Vector(normal).dot(v.normalized())
    if no.length<.02:no=Vector((0,0,1))-v.normalized()*v.normalized().z
    no.normalize();side=v.normalized().cross(no).normalized();verts=[];faces=[];colors=[];uv=[]
    rows=segments+1;cols=7
    for layer in range(2):
        for i in range(rows):
            t=i/segments;center=p0+v*t+curve*sin(pi*t);width_t=width*max(.035,sin(pi*t**.68))**.67
            for j in range(cols):
                u=(j/(cols-1)-.5)*2;edge=1-.46*(.5+.5*cos(t*2*pi*5+.7))*(abs(u)**3)
                fold=width_t*.32*(1-abs(u)) + width_t*.12*cos(t*2*pi*4)
                p=center+side*(width_t*u*edge)+no*(fold+(width*.11 if layer==0 else -width*.10))
                verts.append(tuple(p));uv.append(((u+1)*.5,t))
                colors.append(grade(base,(.70+.32*t+.25*(1-abs(u))+.10*cos(t*2*pi*5))*(1 if layer==0 else .65)))
    for layer in range(2):
        off=layer*rows*cols
        for i in range(rows-1):
            for j in range(cols-1):
                a=off+i*cols+j;b=a+1;c=b+cols;d=a+cols;faces.append((a,b,c,d) if layer==0 else (d,c,b,a))
    off=rows*cols
    for i in range(rows-1):
        for j in [0,cols-1]:
            a=i*cols+j;b=a+cols;faces.append((a,b,b+off,a+off))
    for i in [0,rows-1]:
        for j in range(cols-1):
            a=i*cols+j;b=a+1;faces.append((a,a+off,b+off,b))
    return mesh(name,verts,faces,MOSS(),bone,colors,uv)
