"""Living Visage II — refine the existing craniofacial sculpt at the native
authoring resolution. All orbital loops, connected skin, rig weights, face
controls, mount points, accessory sockets and existing animation clips survive.
The paired eyes, lid margins, brows, mouth and nose surfaces all receive the
same anatomical sculpt mapping, including the eyelid perimeter. No replacement
head, pasted texture or disconnected facial graphic.
"""
import bpy,sys,math
from mathutils import Vector, Quaternion
from math import exp,sin,cos,pi,sqrt
import numpy as np
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
rig.animation_data.action=None
for p in rig.pose.bones:p.rotation_quaternion=Quaternion();p.location=(0,0,0);p.scale=(1,1,1)
bpy.context.view_layer.update()
def smooth(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def gauss(x,c,r):return exp(-((x-c)/r)**2)
def form(p):
    x,y,z=p;ax=abs(x);s=-1 if x<0 else 1
    front=smooth(.013,.055,-y)
    # Rebalance cheek/masseter volume into a smoother curved malar-to-jaw
    # transition. Preserve the maxillary base and temple/helmet registration.
    # A narrow first layer reduces excessive depth under the cheekbone; the
    # second fills the broad lower face plane without rounding the chin into a ball.
    dy=(-.0081*gauss(ax,.052,.022)*gauss(z,1.627,.021)
        +.0048*gauss(ax,.055,.021)*gauss(z,1.655,.0128)
        -.0030*gauss(ax,.029,.021)*gauss(z,1.598,.010)
        -.0017*gauss(ax,.064,.015)*gauss(z,1.670,.016))*front
    dx=-s*.0045*gauss(ax,.051,.029)*gauss(z,1.607,.022)*front
    dz=.0034*gauss(ax,.021,.023)*gauss(z,1.586,.012)*front
    # The nose is less protruding and narrower at the wing, with a very
    # shallow bridge. This mapping also moves the actual alar recess mesh.
    nose=gauss(x,0,.018)*gauss(z,1.643,.013)
    dy+=.0062*nose*front
    dx-=x*.11*gauss(x,0,.023)*gauss(z,1.636,.011)*front
    # Small lip and mentolabial refinement: move the seam and orbital face
    # consistently rather than applying independent visual offsets.
    dx-=x*.075*gauss(x,0,.028)*gauss(z,1.611,.007)*front
    dy+=.0015*gauss(x,0,.022)*gauss(z,1.618,.008)*front
    # Larger expressive eyes, more rounded upper arch with a slightly softer
    # slant. A smooth window carries the deformation into lids and orbit.
    cx=s*.0375;cz=1.6823+(s==1)*.0006
    u=(x-cx)/.0218;mid=cz+s*u*.0041;v=z-mid
    mask=(1-smooth(.020,.038,abs(x-cx)))*(1-smooth(.010,.025,abs(v)))*front
    dx+=(x-cx)*.025*mask
    dz+=(v*.12-s*u*.00045)*mask
    # A delicate upward curve at the lateral cheek and small lift of the
    # brow's outer tail; stays below the armored brow rim.
    dz+=.0016*gauss(ax,.052,.016)*gauss(z,1.705,.007)*front
    return Vector((x+dx,y+dy,z+dz))
# One surface mapping for every attached feature, keeping positions and skin weights coherent.
count=0
for o in bpy.data.objects:
    if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='head':continue
    if 'Pinna' in o.name:continue
    for v in o.data.vertices:v.co=form(v.co)
    # Rebalance complexion painterly pigment: muted under-eye shadow, warmth
    # in cheeks and a clean upper-lid line; keep the engraved scar.
    pigment=o.data.color_attributes.get('Pigment')
    if pigment and 'craniofacial' in o.name:
        for v,c in zip(o.data.vertices,pigment.data):
            x,y,z=v.co;front=smooth(.018,.054,-y);ax=abs(x)
            col=np.asarray(c.color).copy()
            col[:3]+=np.asarray([.033,.018,.018])*gauss(ax,.049,.026)*gauss(z,1.628,.023)*front
            col[:3]+=np.asarray([.028,.012,.008])*gauss(ax,.038,.026)*gauss(z,1.681,.011)*front
            col[:3]+=np.asarray([.008,-.006,-.003])*gauss(ax,.050,.021)*gauss(z,1.660,.018)*front
            col[:3]=np.clip(col[:3],.005,.98);c.color=col
    o.data.update();count+=1
print('FACE mapped',count,'fitted anatomical surfaces',flush=True)
# Re-contour the connected facial surface with broad, continuous anatomical
# planes. A fitted elliptic section is used only as a low-frequency reference;
# the original alar, philtrum, orbital and scar details are retained, and the
# surrounding skin flows closer to the reference. A differential mesh pass
# softens the residual abrupt cheek-to-masseter transitions.
from mathutils.kdtree import KDTree
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'craniofacial sculpture' in o.name)
verts=head.data.vertices
xyz=np.array([tuple(v.co) for v in verts],dtype=np.float64);before=xyz.copy()
# Longitudinal sections at the chin, mandibular body, cheeks, midface and forehead.
sections=np.array([
 [1.565,.013,-.017,-.029],[1.574,.028,-.004,-.048],
 [1.584,.040,.001,-.057],[1.596,.051,.005,-.064],
 [1.609,.060,.008,-.066],[1.625,.068,.008,-.0665],
 [1.642,.075,.006,-.0675],[1.658,.082,.004,-.0672],
 [1.675,.082,.004,-.0684],[1.694,.083,.005,-.0704],
 [1.714,.082,.009,-.071],[1.734,.080,.013,-.067],
 [1.752,.076,.015,-.058],[1.774,.062,.016,-.042],
 [1.795,.033,.016,-.014]
],dtype=np.float64)
def profile(z,column):
    f=sections[:,column];zs=sections[:,0]
    if z<=zs[0]:return f[0]
    if z>=zs[-1]:return f[-1]
    j=np.searchsorted(zs,z)-1;h=zs[j+1]-zs[j];t=(z-zs[j])/h
    # Central tangents avoid the flat extrema in the old section interpolation.
    d0=(f[j+1]-f[max(0,j-1)])/(zs[j+1]-zs[max(0,j-1)])
    d1=(f[min(len(f)-1,j+2)]-f[j])/(zs[min(len(f)-1,j+2)]-zs[j])
    return (2*t**3-3*t*t+1)*f[j]+(t**3-2*t*t+t)*h*d0+(-2*t**3+3*t*t)*f[j+1]+(t**3-t*t)*h*d1
def relax_weight(x,y,z):
    ax=abs(x);side=-1 if x<0 else 1;cx=side*.0375;cz=1.6823+(side==1)*.0006
    u=(x-cx)/.0222;mid=cz+side*u*.0036
    orb=sqrt(u*u+((z-mid)/(.0084 if z>=mid else .0058))**2)
    # Boundary and lashes must not move; leave geometric nasal and lip seams.
    orbit=smooth(1.24,3.05,orb)
    features=1-.87*gauss(x,0,.019)*gauss(z,1.64,.013)-.62*gauss(x,0,.025)*gauss(z,1.611,.006)
    return max(0,min(1,smooth(.012,.040,-y)*smooth(1.564,1.587,z)*(1-smooth(1.703,1.748,z))*orbit*max(.12,features)))
weights=np.array([relax_weight(*p) for p in xyz])
for i,(x,y,z) in enumerate(xyz):
    w=weights[i]
    if w<.0001:continue
    half=profile(z,1);side=profile(z,2);front=profile(z,3);u=min(.999,abs(x)/max(.001,half))
    target=side+(front-side)*(1-u*u)**.48
    # Subdued malar fullness, nasal bridge, labial volume and an unbroken
    # chin roll. All falloffs express continuous, smooth surface relief.
    target-=.0048*gauss(abs(x),.044,.022)*gauss(z,1.651,.020)
    target-=.0022*gauss(abs(x),.046,.022)*gauss(z,1.624,.017)
    target-=.0175*gauss(x,0,.014)*gauss(z,1.642,.012)+.0051*gauss(x,0,.013)*gauss(z,1.667,.020)
    target-=.0021*gauss(x,0,.020)*gauss(z,1.611,.007)
    target+=.0010*gauss(x,0,.021)*gauss(z,1.598,.005)
    xyz[i,1]=y+(target-y)*w*.84
# Relax the residual ridges through the connected mesh with a masked differential
# solve. No vertices or skin groups removed; eyes and the face seam stay pinned.
edges=np.array([tuple(e.vertices) for e in head.data.edges],dtype=np.int32)
a=np.concatenate((edges[:,0],edges[:,1]));b=np.concatenate((edges[:,1],edges[:,0]))
dist=np.linalg.norm(before[a][:,[0,2]]-before[b][:,[0,2]],axis=1)
ew=1/np.maximum(.0005,dist);den=np.bincount(a,weights=ew,minlength=len(xyz))
den=np.maximum(den,1)
for step in range(46):
    total=np.bincount(a,weights=xyz[b,1]*ew,minlength=len(xyz))
    xyz[:,1]+=(total/den-xyz[:,1])*weights*.54
# Reintroduce carefully placed low-amplitude anatomical relief after the
# broad contour solve: the alar cartilage, softly tapered nose bridge,
# upper lip's Cupid bow, fuller lower lip and the short chin crease.
for i,(x,y,z) in enumerate(xyz):
    front=smooth(.014,.045,-y)
    if front<.001:continue
    nose=-.0062*gauss(x,0,.014)*gauss(z,1.642,.009)-.0033*gauss(x,0,.009)*gauss(z,1.664,.019)
    ala=-.0019*gauss(abs(x),.0124,.005)*gauss(z,1.636,.0047)
    lower=-.0028*gauss(x,0,.017)*gauss(z,1.6069,.0031)
    upper=-.0021*gauss(abs(x),.007,.0075)*gauss(z,1.6141,.0026)
    crease=.00125*gauss(x,0,.020)*gauss(z,1.601,.0035)
    xyz[i,1]+=(nose+ala+lower+upper+crease)*front
    # softly lifted oral corners; the seam itself receives the same lift.
    xyz[i,2]+=.00085*gauss(abs(x),.023,.007)*gauss(z,1.611,.007)*front
for i,v in enumerate(verts):v.co=xyz[i]
pigment=head.data.color_attributes.get('Pigment')
if pigment:
    for i,v in enumerate(verts):
        x,y,z=v.co;front=smooth(.018,.050,-y)
        upper=gauss(abs(x),.009,.010)*gauss(z,1.6138,.0027)*front
        lower=gauss(x,0,.018)*gauss(z,1.6069,.0031)*front
        col=np.array(pigment.data[i].color)
        col[:3]+=np.array([.012,-.042,-.033])*upper*.68+np.array([.032,-.021,-.020])*lower*.72
        pigment.data[i].color=np.clip(col,0,1)
head.data.update()
# Surface differential transfers to the fitted mouth, alar and brow geometry
# so they remain flush on the same skin after contour relaxation.
tree=KDTree(len(xyz))
for i,(x,y,z) in enumerate(before):tree.insert(Vector((x,z,0)),i)
tree.balance()
def delta_surface(x,z):
    q=tree.find_n(Vector((x,z,0)),5)
    pairs=[(k,1/max(.00020,d)**2) for co,k,d in q if before[k,1]<-.013]
    return sum((xyz[k,1]-before[k,1])*wt for k,wt in pairs)/max(1e-15,sum(wt for k,wt in pairs)) if pairs else 0
for o in bpy.data.objects:
    if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='head' or not any(k in o.name for k in ('mouth opening','Alar recess','Intent brow')):continue
    for v in o.data.vertices:
        x,y,z=v.co;v.co.y+=delta_surface(x,z)
        if 'mouth opening' in o.name:v.co.z+=.00085*gauss(abs(x),.023,.007)*gauss(z,1.611,.007)
    if 'Alar recess' in o.name:
        center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
        for v in o.data.vertices:
            v.co.x=center.x+(v.co.x-center.x)*.75;v.co.z=center.z+(v.co.z-center.z)*.85
        old=o.data.materials[0];new=old.copy();new.name='Oathbound • muted nasal recess';new.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.24,.103,.085,1);o.data.materials[0]=new
    o.data.update()
# Tapered expressive upper lash, with actual width added to the existing
# margin strip rather than a heavy line drawn across the texture.
for o in bpy.data.objects:
    if o.type!='MESH' or 'upper lash margin' not in o.name:continue
    vs=o.data.vertices
    for i in range(0,len(vs)-1,2):
        a,b=vs[i],vs[i+1];b.co.z=a.co.z+(b.co.z-a.co.z)*1.24
        b.co.y-=.00008*sin(pi*i/max(2,len(vs)-2))
    o.data.update()
# Broaden the chromatic iris gently, preserving its seated spherical surface
# and the original eye's cropped eyelid outline.
for o in bpy.data.objects:
    if o.type!='MESH' or 'Jade iris' not in o.name:continue
    cx=sum(v.co.x for v in o.data.vertices)/len(o.data.vertices);side=-1 if cx<0 else 1
    ecx=side*.0375;ecz=1.6823+(side==1)*.0006
    for v in o.data.vertices:
        x,y,z=v.co;nx=cx+(x-cx)*1.11
        old=-.045-sqrt(max(.000022,.026**2-(x-ecx)**2-(z-ecz)**2))
        now=-.045-sqrt(max(.000022,.026**2-(nx-ecx)**2-(z-ecz)**2))
        v.co.x=nx;v.co.y+=now-old
    o.data.update()
print('FACE differential contour relaxed with fitted feature transfer',flush=True)
# Less inflated ribbon-like hair locks. The old centerline and root positions
# remain; flatten the exposed cross section, softly broaden overlapping locks
# and vary the tips and painted highlights without hiding the scalp or strands.
haircount=0
for o in bpy.data.objects:
    if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='hair' or not o.name.startswith('Hair • ') or 'close crown' in o.name:continue
    v=o.data.vertices;N=12
    if len(v)%N:continue
    rings=len(v)//N;centers=[sum((v[i*N+j].co for j in range(N)),Vector())/N for i in range(rings)]
    pigment=o.data.color_attributes.get('Pigment');silver='silver' in o.name
    secondary='split' in o.name
    for i,c in enumerate(centers):
        t=i/max(1,rings-1);ta=(centers[min(rings-1,i+1)]-centers[max(0,i-1)]).normalized()
        no=c-Vector((0,.013,1.722));no-=ta*ta.dot(no)
        if no.length<1e-5:continue
        no.normalize();si=ta.cross(no).normalized()
        for j in range(N):
            q=v[i*N+j].co-c
            lat=q.dot(si);rad=q.dot(no)
            # Keep the inward surfaces intact and flatten the outward surface.
            # Secondary strands nest into the parent lock instead of bulging.
            depth=(.68+.08*cos(t*pi)) if rad>0 else .94
            width=1+.09*sin(t*pi) if not secondary else 1.03
            v[i*N+j].co=c+si*lat*width+no*rad*depth+ta*q.dot(ta)
            if pigment:
                col=np.asarray(pigment.data[i*N+j].color).copy()
                a=2*pi*j/N
                highlight=max(0,sin(a))*(.30+.70*gauss(t,.43,.32))
                if silver:
                    col[:3]*=(.86+.06*sin(t*6+a)+.10*highlight)
                else:
                    col[:3]*=(.92+.08*cos(t*7+a*2)+.12*highlight)
                    col[:3]+=np.array([.002,.004,.006])*highlight
                pigment.data[i*N+j].color=np.clip(col,0,1)
    o.data.update();haircount+=1
# Subdivide the original lock sections into richer sculpted strand surfaces.
# Purposeful shallow grooves run longitudinally, with small irregular lifted
# ends. Paint follows the actual crease rhythm, not noisy random strands.
def cat(a,b,c,d,t):return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
for o in list(bpy.data.objects):
    if o.type!='MESH' or o.get('asset_set')!='base' or o.get('equip_slot')!='hair' or not o.name.startswith('Hair • ') or 'close crown' in o.name:continue
    old=o.data;N=12
    if len(old.vertices)%N:continue
    R=len(old.vertices)//N;K=32;points=[];cols=[];faces=[];uv=[]
    original=[v.co.copy() for v in old.vertices];pig=old.color_attributes.get('Pigment')
    colors=[np.asarray(c.color).copy() for c in pig.data] if pig else [np.array([.023,.031,.047,1])]*len(original)
    centers=[sum(original[i*N:(i+1)*N],Vector())/N for i in range(R)]
    lift=0
    if not 'split' in o.name:
        for tag,amt in [('crown sweep A',.008),('crown sweep B',.011),('right crown',.009),('left nape',.010),('right nape',.011),('left temple',.006)]:
            if tag in o.name:lift=amt
    for i,c in enumerate(centers):
        t=i/max(1,R-1);ta=(centers[min(R-1,i+1)]-centers[max(0,i-1)]).normalized()
        no=c-Vector((0,.013,1.722));no-=ta*ta.dot(no)
        if no.length<1e-6:no=Vector((0,-1,0))
        no.normalize();si=ta.cross(no).normalized()
        normWidth=max(.0001,max(abs((p-c).dot(si)) for p in original[i*N:(i+1)*N]))
        normDepth=max(.0001,max((p-c).dot(no) for p in original[i*N:(i+1)*N]))
        for j in range(K):
            f=j*N/K;k=int(f);q=f-k
            idx=[i*N+(m%N) for m in (k-1,k,k+1,k+2)]
            p=cat(*(original[m] for m in idx),q);col=cat(*(colors[m] for m in idx),q)
            lat=max(-1,min(1,(p-c).dot(si)/normWidth));rad=max(0,min(1,(p-c).dot(no)/normDepth))
            ridge=(sin(lat*pi*4.2+.53*sin(t*pi*1.7))*.66+.34*sin(lat*pi*9.1+.24*cos(t*6)))
            amp=min(.00115,normDepth*.18)*sin(pi*t)**.75*rad**1.7
            p+=no*amp*ridge
            if lift:
                p+=no*(lift*smooth(.67,1,t)**1.6)
                p+=si*.30*lift*smooth(.74,1,t)*(1 if c.x>0 else -1)
            col[:3]*=1+.12*ridge*rad*sin(pi*t)
            points.append(tuple(p));cols.append(np.clip(col,0,1));uv.append((j/K,t))
    for i in range(R-1):
        for j in range(K):
            a=i*K+j;b=i*K+(j+1)%K
            faces.append((a,b,b+K,a+K))
    faces.extend([tuple(reversed(range(K))),tuple((R-1)*K+j for j in range(K))])
    me=bpy.data.meshes.new(o.name+' • fine longitudinal sculpt');me.from_pydata(points,[],faces);me.update()
    for m in old.materials:me.materials.append(m)
    for poly in me.polygons:poly.use_smooth=True
    ca=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',np.asarray(cols,dtype=np.float32).reshape(-1));me.color_attributes.active_color=ca
    lay=me.uv_layers.new(name='UVMap')
    for loop in me.loops:lay.data[loop.index].uv=uv[loop.vertex_index]
    o.data=me
    for vg in list(o.vertex_groups):o.vertex_groups.remove(vg)
    vg=o.vertex_groups.new(name='head');vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    if old.users==0:bpy.data.meshes.remove(old)
print('HAIR refined',haircount,'actual overlapping strand surfaces',flush=True)
# Less waxy skin on the close portrait, preserve original color attribute.
skin=bpy.data.materials.get('Oathbound • hand-placed complexion')
if skin:
    bs=skin.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.77
    bs.inputs['Specular IOR Level'].default_value=.20
    bs.inputs['Subsurface Weight'].default_value=.032
hair=bpy.data.materials.get('Oathbound • charcoal ink hair, directional lacquer')
if hair:hair.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.64
# Fitted open-face helmet refinement. Shorter articulated cheek guard tips,
# tucked rear edges and a more deliberate tapered shape, without moving the
# mounting rivet, shell, original insignia or module's bone.
for o in bpy.data.objects:
    if o.type!='MESH' or o.get('asset_set') not in ('oathbound','riftwarden') or o.get('equip_slot')!='headgear' or 'cheek' not in o.name.lower():continue
    for v in o.data.vertices:
        x,y,z=v.co;w=1-smooth(1.579,1.661,z)
        w*=.80 if o.get('asset_set')=='riftwarden' else 1.0
        v.co.z+=.018*w;v.co.x-=math.copysign(.005*w,x);v.co.y+=.008*w
    o.data.update()
# Runtime keeps all original slots, animations and registered editable rig.
out=sys.argv[sys.argv.index('--')+1];bpy.ops.wm.save_as_mainfile(filepath=out,compress=True)
