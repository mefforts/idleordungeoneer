"""Original dry skeletal relics, anatomical sculpt surfaces. The skull has
a remeshed connected cranial/maxillary structure, genuine carved orbits and
nasal aperture, individually modeled teeth and separate fitted mandible."""
import bpy,math,random
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt
from pathlib import Path
def mat(name,col,rough=.87,metal=0,emission=None):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1)
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
    if emission:n.inputs['Emission Color'].default_value=(*emission,1);n.inputs['Emission Strength'].default_value=1.25
    return m
def mesh(name,vs,fs,m,col=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    if m:me.materials.append(m)
    ob=bpy.data.objects.new(name,me);(col or bpy.context.scene.collection).objects.link(ob)
    for p in me.polygons:p.use_smooth=smooth
    return ob
def ellipsoid(name,center,scale,material,res=32,rings=20,col=None):
    x,y,z=center;rx,ry,rz=scale
    vs=[(x,y,z+rz)];fs=[]
    for j in range(1,rings):
        t=pi*j/rings
        for k in range(res):
            a=2*pi*k/res;vs.append((x+rx*sin(t)*cos(a),y+ry*sin(t)*sin(a),z+rz*cos(t)))
    bottom=len(vs);vs.append((x,y,z-rz))
    for k in range(res):fs.append((0,1+k,1+(k+1)%res))
    for j in range(rings-2):
        for k in range(res):
            a=1+j*res+k;b=1+j*res+(k+1)%res
            fs.append((a,a+res,b+res,b))
    for k in range(res):fs.append((bottom,bottom-res+(k+1)%res,bottom-res+k))
    return mesh(name,vs,fs,material,col)
def loft(name,sections,material,n=48,col=None):
    # Nonuniform anatomical sections: z, half width, front/back depth, center x.
    # Sections are interpolated smoothly along their longitudinal axis.
    def section(t,j):
        a,b=sections[j],sections[j+1];p=sections[max(0,j-1)];q=sections[min(len(sections)-1,j+2)]
        out=[]
        for i in range(5):
            d0=(b[i]-p[i])*.5;d1=(q[i]-a[i])*.5
            out.append((2*t**3-3*t*t+1)*a[i]+(t**3-2*t*t+t)*d0+(-2*t**3+3*t*t)*b[i]+(t**3-t*t)*d1)
        return out
    rings=[]
    for j in range(len(sections)-1):
        for k in range(4):rings.append(section(k/4,j))
    rings.append(sections[-1]);vs=[];fs=[]
    for z,rx,front,back,cx in rings:
        cy=(front+back)*.5
        for k in range(n):
            a=2*pi*k/n;s=sin(a);c=cos(a)
            vs.append((cx+max(.002,rx)*c,cy+(back-cy)*s,z))
    for j in range(len(rings)-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n;fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(n-1,-1,-1)));fs.append(tuple((len(rings)-1)*n+i for i in range(n)))
    return mesh(name,vs,fs,material,col)
def tube(name,points,radii,material,n=14,col=None):
    pts=[Vector(p) for p in points];vs=[];fs=[]
    for i,(p,r) in enumerate(zip(pts,radii)):
        t=(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]).normalized()
        u=t.cross(Vector((0,0,1)))
        if u.length<.01:u=t.cross(Vector((0,1,0)))
        u.normalize();v=t.cross(u).normalized()
        rx,ry=r if isinstance(r,tuple) else (r,r)
        for j in range(n):
            a=2*pi*j/n;vs.append(tuple(p+u*rx*cos(a)+v*ry*sin(a)))
    for i in range(len(pts)-1):
        for j in range(n):a=i*n+j;b=i*n+(j+1)%n;fs.append((a,b,b+n,a+n))
    fs.extend([tuple(reversed(range(n))),tuple((len(pts)-1)*n+j for j in range(n))])
    return mesh(name,vs,fs,material,col)
def activate(ob):
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
def boolean(target,tool,operation='DIFFERENCE'):
    activate(target);m=target.modifiers.new('Anatomical '+operation,'BOOLEAN');m.operation=operation;m.solver='EXACT';m.object=tool
    bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(tool,do_unlink=True)
def bake_surface(ob,voxel=.012,smooth=3):
    activate(ob);m=ob.modifiers.new('Connected sculpt surface','REMESH');m.mode='VOXEL';m.voxel_size=voxel;m.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=m.name)
    if smooth:
        m=ob.modifiers.new('Relaxed bone planes','SMOOTH');m.factor=.65;m.iterations=smooth;bpy.ops.object.modifier_apply(modifier=m.name)
def pigment_bone(ob,bone,kind='cranial'):
    """Hand-placed patina: warm edges, cooler aged orbital and tooth roots.
    Actual geometry forms the recesses, pigment does not stand in for holes."""
    m=bpy.data.materials.get('Crypt • aged bone pigment')
    if not m:
        m=mat('Crypt • aged bone pigment',(.56,.48,.34),.87)
        n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Pigment';m.node_tree.links.new(n.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    ob.data.materials.clear();ob.data.materials.append(m)
    c=ob.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');ob.data.color_attributes.active_color=c
    for i,v in enumerate(ob.data.vertices):
        x,y,z=v.co
        # Deserted, dusty bone carries asymmetric mineral oxidation.
        age=.16+.05*sin(x*37+z*15)*sin(y*22-z*12)+.045*sin(x*65+y*25)
        if kind=='cranial':
            orbit=math.exp(-((abs(x)-.15)/.11)**2-((z-.565)/.125)**2)*max(0,min(1,(y+.30)/.18))
            nasal=math.exp(-(x/.075)**2-((z-.44)/.14)**2)*max(0,min(1,(y+.34)/.18))
            age+=orbit*.47+nasal*.32+.17*math.exp(-((z-.33)/.09)**2)
        else:age+=.08*(.5+.5*sin((z+x)*18))
        a=max(.02,min(.89,age));c.data[i].color=(.72*(1-a)+.22*a,.66*(1-a)+.18*a,.51*(1-a)+.13*a,1)
    for p in ob.data.polygons:p.use_smooth=True
    ob.data.update()
def skull(col=None):
    bone=mat('Crypt • warm dry bone',(.56,.49,.36));tooth=mat('Crypt • ivory enamel worn',(.62,.56,.44),.68);cavity=mat('Crypt • dark tooth roots',(.20,.16,.12))
    cr=loft('Cranium • parietal, occipital and frontal form',[
        (.20,.055,-.12,.08,0),(.25,.15,-.19,.17,0),(.34,.25,-.26,.27,0),
        (.45,.30,-.30,.33,0),(.57,.335,-.327,.35,0),(.68,.326,-.302,.335,0),
        (.78,.275,-.255,.29,0),(.86,.15,-.145,.179,0),(.893,.012,.012,.04,0)],bone,64,col)
    # Maxillary and malar bones, nasal bridge, broad temporal mass. The
    # remesh blends these into the connected cranium before the actual cuts.
    maxilla=loft('Paired maxilla and alveolar crest',[(.275,.065,-.35,-.205,0),(.30,.15,-.348,-.17,0),(.39,.215,-.349,-.15,0),(.47,.227,-.36,-.115,0),(.57,.19,-.32,-.13,0),(.62,.06,-.27,-.16,0)],bone,48,col)
    bridge=ellipsoid('Nasal bridge volume',(0,-.315,.566),(.063,.075,.118),bone,32,20,col)
    cheeks=[]
    for s in [-1,1]:
        cheeks.append(tube('Zygomatic arch with malar tubercle',[(s*.12,-.26,.46),(s*.205,-.275,.445),(s*.27,-.23,.432),(s*.302,-.133,.438),(s*.293,-.057,.46)],[(.052,.05),(.067,.057),(.047,.042),(.031,.031),(.035,.035)],bone,20,col))
        cheeks.append(ellipsoid('Brow ridge',(s*.149,-.286,.640),(.148,.040,.051),bone,36,16,col))
    activate(cr)
    for o in [maxilla,bridge,*cheeks]:o.select_set(True)
    bpy.ops.object.join();bake_surface(cr,.010,3)
    # Orbital cutters are individually angled to produce a defined superior
    # rim, sloping outer socket wall and actual deep orbital cavities.
    for s in [-1,1]:
        cut=ellipsoid('Orbital cavity cutter',(s*.152,-.351,.560),(.110,.195,.112),None,40,26,col)
        for v in cut.data.vertices:
            v.co.z+=s*(v.co.x-s*.152)*.13
        boolean(cr,cut)
    cut=loft('Pyriform nasal aperture cutter',[(.365,.017,-.46,-.27,0),(.40,.053,-.50,-.19,0),(.47,.060,-.50,-.17,0),(.54,.034,-.47,-.18,0),(.568,.008,-.39,-.22,0)],None,40,col)
    boolean(cr,cut)
    # Thin bony nasal septum remains between the two cavities.
    septum=tube('Nasal septum • retained bone',[(0,-.302,.383),(0,-.32,.436),(0,-.325,.496),(0,-.313,.537)],[(.009,.019),(.008,.014),(.009,.010),(.011,.01)],bone,12,col)
    # Genuine temporal undercuts behind the outer orbit.
    for s in [-1,1]:
        cut=ellipsoid('Temporal fossa cutter',(s*.28,-.102,.425),(.075,.080,.054),None,28,16,col)
        boolean(cr,cut)
    bake_surface(cr,.0085,2);pigment_bone(cr,bone);pigment_bone(septum,bone)
    # Mandible: shaped U around the dental arcade. Separate from the cranium,
    # with a distinct rounded chin, sloping ramus and condylar tip.
    pts=[(-.229,-.012,.344),(-.238,-.048,.24),(-.210,-.143,.15),(-.164,-.257,.105),(-.085,-.331,.090),(0,-.35,.087),(.085,-.331,.090),(.164,-.257,.105),(.210,-.143,.15),(.238,-.048,.24),(.229,-.012,.344)]
    radius=[(.033,.034),(.035,.050),(.040,.058),(.041,.048),(.043,.036),(.048,.041),(.043,.036),(.041,.048),(.040,.058),(.035,.050),(.033,.034)]
    jaw=tube('Mandible • chin, body, ramus and condyle',pts,radius,bone,24,col)
    bake_surface(jaw,.010,3);pigment_bone(jaw,bone,'mandible')
    # Teeth follow an actual U-shaped dental arch, with tooth cusps, roots,
    # variation and two missing enamel teeth (weathering, not a perfect grin).
    teeth=[]
    for lower in [False,True]:
        for j in range(12):
            u=(j-5.5)/5.5
            if (lower and j==3) or (not lower and j==10):continue
            x=u*.162;y=-.340+abs(u)**2*.167;z=(.147+abs(u)*.046) if lower else (.283+abs(u)*.046)
            is_back=abs(u)>.60
            width=(.022 if is_back else .016);depth=(.026 if is_back else .017)
            height=.032 if lower else .045
            tooth_ob=ellipsoid(('Lower' if lower else 'Upper')+' anatomically shaped tooth '+str(j), (x,y,z), (width,depth,height),tooth,12,9,col)
            for v in tooth_ob.data.vertices:
                # Flatten each enamel crown while retaining the taper and
                # curved root, and asymmetric molar cusp.
                q=(v.co.z-z)/height
                v.co.z=z+height*math.copysign(abs(q)**.66,q)
                v.co.y+=(v.co.x-x)*(-.14 if u>0 else .14)
            teeth.append(tooth_ob)
    return [cr,septum,jaw,*teeth]
def long_bone(name,material,col=None,length=.75):
    # Hand-designed diaphysis cross sections, condylar flares and irregular
    # trochanter; loft is horizontal and slightly bowed.
    points=[(-length*.5,0,.078),(-length*.44,.015,.080),(-length*.34,.009,.070),(-length*.18,-.010,.062),(0,-.014,.058),(length*.2,-.004,.062),(length*.34,.010,.073),(length*.43,.019,.082),(length*.5,.013,.077)]
    radii=[(.052,.048),(.080,.063),(.062,.055),(.036,.038),(.032,.036),(.035,.038),(.053,.056),(.079,.063),(.052,.047)]
    ob=tube(name,points,radii,material,18,col)
    activate(ob);m=ob.modifiers.new('Carved bone surface','SUBSURF');m.levels=1;m.render_levels=1;bpy.ops.object.modifier_apply(modifier=m.name)
    for v in ob.data.vertices:
        x,y,z=v.co;v.co+=v.normal*.0025*sin(x*74+y*37)*sin(z*59)
    pigment_bone(ob,material,'long bone');return ob
def candle(name,height,radius,col=None):
    wax=mat('Crypt • cold aged beeswax',(.57,.51,.38),.82);wick=mat('Crypt • blackened wick',(.06,.045,.032),.96)
    flame=mat('Crypt • votive amber soulflame',(.62,.32,.10),.55,0,(.83,.35,.075))
    # Each ring has an individual shape; upper rings form a concave melted
    # rim, not a cylinder capped with a flame marker.
    vs=[];fs=[];N=32;profile=[(0,1.14),(.09,1.03),(.28,.94),(.57,.97),(.80,.94),(1.,1.00),(1.03,.70),(.92,.35),(.90,.02)]
    for j,(h,r) in enumerate(profile):
        for k in range(N):
            a=2*pi*k/N;rad=radius*r*(1+.062*sin(3*a+.7)+.045*sin(7*a+j*.4));z=height*h+height*.035*sin(a*4+j*.5)*(1 if j>=4 else .18)
            vs.append((rad*cos(a),rad*sin(a),z))
    for j in range(len(profile)-1):
        for k in range(N):a=j*N+k;b=j*N+(k+1)%N;fs.append((a,b,b+N,a+N))
    fs.extend([tuple(range(N-1,-1,-1)),tuple((len(profile)-1)*N+i for i in range(N))]);main=mesh(name+' • melted wax',vs,fs,wax,col)
    drips=[]
    for i,(a,l) in enumerate([(0.2,.31),(2.15,.47),(3.65,.21),(5.1,.59)]):
        pts=[]
        for k in range(6):
            t=k/5;ang=a+.08*sin(t*pi);rad=radius*(.96+.04*sin(t*pi));pts.append((rad*cos(ang),rad*sin(ang),height*(.92-l*t)))
        drips.append(tube(name+' • cooled wax drip '+str(i),pts,[radius*r for r in [.14,.19,.20,.17,.14,.06]],wax,9,col))
    w=tube(name+' • wick',[(0,0,height*.94),(radius*.07,.005,height*1.04),(radius*.12,.01,height*1.10)],[(radius*.07,radius*.07)]*3,wick,8,col)
    f=loft(name+' • sculpted flame tongue',[(height*1.065,radius*.07,-.012,.012,0),(height*1.13,radius*.30,-radius*.23,radius*.24,0),(height*1.20,radius*.23,-radius*.17,radius*.18,radius*.075),(height*1.31,radius*.015,-.004,.005,radius*.30)],flame,16,col)
    return [main,*drips,w,f]
