"""Landmarks of The Overgrowth. All scenery has custom modeled surface
contours, real canopy leaves, lived-in carved ornament and baked pigment."""
from sculpt_kit import *
import sculpt_kit as sk
from mathutils import Matrix
WOOD='#7a5638';LEAF=['#37472b','#475c32','#64763c','#7d8745','#969552','#ac8d46']
def begin(name):
    rig=make_rig(name,{'body':((0,0,0),(0,0,1),None)})
    return rig
def finish(rig):
    # A static landmark needs no skin. Keep the curated mesh objects separate
    # in the native master, then merge by material for the actual GPU build.
    rig['landmark']=rig['creature'];del rig['creature']
    bpy.context.view_layer.update()
    return rig
def rootpath(name,pts,r,color=WOOD,mat=None,n=20,steps=32):
    return path(name,pts,[r,r*.83,r*.51,r*.003],[r*.80,r*.65,r*.37,r*.002],mat or BARK(),color,'body',steps=steps,n=n,normal=(0,0,1),relief=.23)
def rock(name,center,axes,seed=0,base='#797a69',slope=0):
    # Sculpted layered stone with chipped planes and restrained axial seams,
    # irregular contour at each height. Distinct stone texture comes through.
    rng=random.Random(seed);x,y,z=center;rx,ry,rz=axes;secs=[]
    for i,(k,r) in enumerate([(-1,.38),(-.87,.75),(-.43,.98),(.08,1),(.46,.96),(.80,.78),(1,.31)]):
        secs.append((z+rz*k,x+slope*k*rx*.38+rng.uniform(-.09,.09)*rx,y+rng.uniform(-.065,.065)*ry,max(.008,rx*r),max(.008,ry*r*rng.uniform(.88,1.12))))
    def shape(xx,yy,zz,a,t):
        q=.89+.07*sin(a*3+seed)+.038*sin(a*7-t*6+seed)+.04*cos(a*4+t*8)
        return (x+(xx-x)*q,y+(yy-y)*q,zz+.027*rz*sin(a*4+t*14+seed))
    def paint(v,a,t,g):return grade(mix('#475044',base,.29+.67*t),.81+.23*sin(a*3+t*5+seed)**2+.11*(1-g))
    return loft(name,secs,STONE(),base,'body',n=38,m=32,sculpt=shape,relief=.09,paint=paint)
def bevel_block(name,center,size,seed=0,base='#858578',rot=0):
    # Curved bevel around time-worn masonry, not a simple cube and not a sphere.
    x,y,z=center;w,d,h=size;rng=random.Random(seed);vs=[];fs=[];uv=[];cs=[];N=24;M=12
    for i in range(M+1):
        t=i/M;zz=z+h*(t-.5);fac=.91+.09*min(1,t*8,(1-t)*8)
        for j in range(N):
            a=j/N*2*pi;ca,sa=cos(a),sin(a);xx=w*.5*(1 if ca>=0 else -1)*abs(ca)**.18*fac;yy=d*.5*(1 if sa>=0 else -1)*abs(sa)**.18*fac
            chip=1-.075*(.5+.5*sin(a*7.0+seed+t*12))**8;xx*=chip;yy*=chip
            # Rotation is in x/z plane: broken blocks lean naturally.
            px=x+xx*cos(rot)-(zz-z)*sin(rot);pz=z+xx*sin(rot)+(zz-z)*cos(rot)
            vs.append((px,y+yy,pz+.012*h*sin(a*5+seed+t*8)));uv.append((j/N,t));cs.append(grade(base,.73+.27*t+.15*cos(a*4+t*6+seed)**2))
    for i in range(M):
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,b+N,a+N))
    fs.extend([tuple(reversed(range(N))),tuple(M*N+j for j in range(N))]);ob=mesh(name,vs,fs,STONE(),'body',cs,uv)
    # Horizontal stone caps need planar UVs rather than a collapsed sidewall
    # strip, particularly important when viewed from an elevated game camera.
    lay=ob.data.uv_layers.active
    for poly in ob.data.polygons:
        if len(poly.vertices)>=N:
            for loop in poly.loop_indices:
                p=ob.data.vertices[ob.data.loops[loop].vertex_index].co
                lay.data[loop].uv=((p.x-x)/w+.5,(p.y-y)/d+.5)
    return ob
def leaf_spray(label,clusters,seed,palette=LEAF,per=120):
    # A single mesh for the individually sculpted leaves. Deliberately variable
    # leaf orientations and asymmetrical clumps make a convincing canopy at
    # far distance while maintaining individual veins at review distance.
    rng=random.Random(seed);vs=[];fs=[];uv=[];cs=[]
    for c,scale,tint in clusters:
        c=Vector(c);scale=Vector(scale)
        for i in range(per):
            phi=rng.uniform(0,2*pi);dz=rng.uniform(-1,1);r=sqrt(1-dz*dz);direction=Vector((r*cos(phi),r*sin(phi),dz));rad=rng.uniform(.48,1.02)**.37
            p=c+Vector((direction.x*scale.x,direction.y*scale.y,direction.z*scale.z))*rad
            # leaves around the outside orient upward or along branch direction.
            v=(direction*.68+Vector((rng.uniform(-.8,.8),rng.uniform(-.8,.8),rng.uniform(-.38,.65)))).normalized()
            if v.length<.1:v=Vector((1,0,.1))
            normal=Vector((rng.uniform(-.50,.50),rng.uniform(-.50,.50),rng.uniform(.55,1)))
            side=v.cross(normal).normalized()
            if side.length<.1:side=v.cross(Vector((1,0,0))).normalized()
            no=side.cross(v).normalized();length=rng.uniform(.085,.19)*(sum(scale)/1.25)**.38;w=length*rng.uniform(.25,.46);bend=rng.uniform(-.045,.055)
            # 9 vertices: midrib, asymmetrical edges, cusp at end.
            local=[(0,0,0),(.21,-.72,0),(.22,0,.14),(.27,.66,.015),(.63,-1,-.09),(.59,0,.27),(.64,.87,-.035),(1,0,bend/length),(.78,.42,-.01)]
            start=len(vs);base=palette[max(0,min(len(palette)-1,tint+rng.choice([-1,0,0,0,1,2])))]
            for j,(u,vv,zz) in enumerate(local):
                q=p+v*(u*length)+side*(vv*w)+no*(zz*length);vs.append(tuple(q));uv.append(((vv+1)*.5,u))
                cs.append(grade(base,(.73+.27*u+.13*(1-abs(vv))+.17*rng.random())*(.79+.23*max(0,direction.z))))
            for a,b,d in [(0,1,2),(0,2,3),(1,4,2),(2,4,5),(2,5,3),(3,5,6),(4,7,5),(5,7,8),(5,8,6),(6,8,7)]:fs.append((start+a,start+b,start+d))
    return mesh(label,vs,fs,MOSS(),'body',cs,uv,closed=False,smooth_face=True)
def fern(name,x,y,z,scale=1,seed=1):
    # Ferns have actual separate gently curled pinnate leaflets with veins,
    # a branching rachis and broad asymmetrical foliage.
    rng=random.Random(seed)
    for j in range(7):
        a=j*2.399+rng.uniform(-.19,.19);length=scale*rng.uniform(.24,.57);rise=scale*rng.uniform(.21,.45);v=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
        def pos(t):return Vector((x,y,z))+v*(length*t)+Vector((0,0,rise*(sin(pi*.74*t))+.03*t))
        pts=[pos(0),pos(.32),pos(.70),pos(1)]
        rootpath(name+' stem '+str(j),pts,.012*scale,'#6c8545',MOSS(),n=9,steps=19)
        for i in range(1,10):
            t=i/10;p=pos(t);w=(.15*scale)*(sin(pi*t**.76))**.7;d=v*.06*scale
            for s in [-1,1]:
                tip=p+side*(s*w)+d+Vector((0,0,.026*scale*(.4+t)))
                leaf(name+' leaflet '+str(j)+'.'+str(i)+'.'+str(s),p,tip,w*.26,MOSS(),LEAF[(j+i)%4+1],'body',bend=(0,0,.018*scale),normal=(0,0,1),lobe=1,step=7,n=6,thickness=.003*scale)
def moss_tufts(name,anchors,seed=10,n=5):
    rng=random.Random(seed)
    for j,(x,y,z,scale) in enumerate(anchors):
        for i in range(n):
            a=i*2.399+rng.uniform(-.3,.3);s=scale*rng.uniform(.85,1.2);p=(x+.038*s*cos(a),y+.035*s*sin(a),z)
            end=(p[0]+cos(a)*.09*s,p[1]+sin(a)*.085*s,p[2]-.02*s+.025*s*rng.random())
            mossier(name+str(j)+'.'+str(i),p,end,.032*s,LEAF[(i+j)%5],'body',bend=(.012*s*cos(a),.012*s*sin(a),.027*s),normal=(0,0,1),segments=11)
def ivy(name,points,scale=1,seed=12,shade=0):
    rng=random.Random(seed);pts=[Vector(p) for p in points];rootpath(name+' root vine',pts,.025*scale,'#817248',BARK(),n=12,steps=38)
    for i in range(15):
        t=.10+.055*i;p=cat(pts,t);a=i*2.399;side=Vector((cos(a)*.085*scale,sin(a)*.060*scale,.022*scale))
        if rng.random()<.15:continue
        leaf(name+' ivy blade '+str(i),p,p+side+Vector((.02*scale,-.015*scale,-.055*scale)),.040*scale,MOSS(),LEAF[2+(i+shade)%3],'body',bend=(.01*scale,-.017*scale,.009*scale),normal=(0,-.4,1),lobe=2,step=12,n=8,thickness=.0045*scale)
def oak(twisted=False):
    name='twisted_oak' if twisted else 'ancient_oak';rig=begin(name);s=1 if twisted else -1;rng=random.Random(851 if twisted else 196)
    # Branching trunk with sculpted buttresses and visually separate sapwood.
    if twisted:
        pts=[(0,0,.03),(-.21,.07,.63),(-.42,.12,1.20),(-.26,.03,1.79),(.23,-.05,2.18),(.52,.04,2.77)]
        radii=[.43,.31,.27,.26,.17,.02]
    else:
        pts=[(0,0,.02),(-.055,.032,.61),(.045,.09,1.16),(-.10,.02,1.86),(-.21,.04,2.48),(-.08,.11,2.94)]
        radii=[.50,.36,.31,.285,.19,.025]
    trunk=path('ancient sculpted trunk',pts,radii,[r*.87 for r in radii],BARK(),'#725239','body',steps=105,n=64,normal=(0,-1,.15),relief=.33,paint=lambda v,a,t,g:grade(mix('#4e3b2c','#a07d51',.40+.40*t+.1*sin(a*5+t*9)),.76+.41*(1-g)))
    for j in range(8):
        angle=j*2*pi/8+.16*sin(j*2);dx,dy=cos(angle),sin(angle);n=1+.18*sin(j*3)
        rootpath('sculpted spreading buttress '+str(j),[(dx*.21,dy*.21,.79+.16*sin(j*2)),(dx*.40,dy*.41,.30),(dx*.69*n,dy*.69*n,.14),(dx*1.01*n,dy*1.01*n,.008)],.18+.03*sin(j*.8),'#826342',n=26,steps=50)
        for l in range(2):
            a=angle+l*.32-.16
            rootpath('secondary exposed root '+str(j)+'.'+str(l),[(dx*.40,dy*.40,.13),(dx*.64,dy*.65,.093),(cos(a)*.86,sin(a)*.86,.065),(cos(a)*1.17,sin(a)*1.17,.006)],.071,'#76563b',n=15,steps=26)
    # Long distinct twisting grain ridges wrap around trunk and disappear
    # underneath the branch junctions. Give the eye a sense of age and scale.
    for j in range(9):
        a=j*2*pi/9;coords=[]
        for i in range(4):
            t=i/3*.81+.05;c=cat([Vector(q) for q in pts],t);rr=cat(radii,t);b=a+.21*sin(t*7+j*.15)+(1.9*t if twisted else .45*t)
            coords.append(tuple(c+Vector((cos(b)*rr*.96,sin(b)*rr*.85,0))))
        rootpath('raised bark seam '+str(j),coords,.037+.011*sin(j),'#ad8254',n=11,steps=46)
    # Hollow tree eye: nested torn heartwood recess with asymmetric outer lip.
    hollow=(-.12,-.27,.84) if not twisted else (-.27,-.235,1.02)
    # Actually carve into the trunk, not a decal. A dark heartwood cutter
    # gives the hole depth and a visibly shaded interior wall.
    cutter=ellipsoid('hollow operation',(hollow[0],hollow[1]-.035,hollow[2]),(.145,.17,.235),MATTE(),'#2d271e','body',n=36,m=22)
    cutter.modifiers.clear();cutter.vertex_groups.clear()
    bpy.context.view_layer.objects.active=trunk
    bo=trunk.modifiers.new('Carved ancient tree hollow','BOOLEAN');bo.object=cutter;bo.operation='DIFFERENCE';bo.solver='EXACT'
    if hasattr(bo,'material_mode'):bo.material_mode='TRANSFER'
    bpy.ops.object.modifier_move_up(modifier=bo.name)
    bpy.ops.object.modifier_apply(modifier=bo.name)
    sk.PARTS.remove(cutter);bpy.data.objects.remove(cutter,do_unlink=True)
    for sign in [-1,1]:
        x,y,z=hollow
        rootpath('split hollow timber lip '+str(sign),[(x,y+.025,z+.28),(x+sign*.17,y-.03,z+.13),(x+sign*.15,y-.02,z-.12),(x+sign*.025,y+.02,z-.23)],.069,'#a07a4c',n=20,steps=36)
    clusters=[];main=[
        (1,1.15,.10,1.73),(-1,-.55,.80,1.91),(-1,-.92,-.37,2.04),(1,.56,-.79,2.15),(1,.34,.96,2.26),(-1,-.59,.17,2.54),(1,.76,.28,2.65)]
    if twisted:main=[(1,1.18,.1,1.72),(-1,-1.19,.20,1.86),(1,.89,-.64,2.20),(1,1.11,.54,2.43),(-1,-.58,.85,2.34),(1,.49,.07,2.73)]
    for i,(sg,x,y,z) in enumerate(main):
        t=.42+(i%4)*.087;c=cat([Vector(q) for q in pts],t);end=Vector((x,y,z));mid=c.lerp(end,.45)+Vector((.03*sg,.03,.10));tip=end+Vector((.15*sg,.10,.25+(.10 if i%2 else 0)))
        rootpath('major reaching bough '+str(i),[c,mid,end,tip],.16+.035*(i%3),'#806041',n=29,steps=50)
        for j in range(3):
            a=i*1.7+j*2.05;start=mid.lerp(end,.30+j*.22);branchend=end+Vector((cos(a)*(.37+.08*rng.random()),sin(a)*(.33+.10*rng.random()),.18+.20*rng.random()))
            rootpath('forked crown branch '+str(i)+'.'+str(j),[start,start.lerp(branchend,.45)+Vector((0,.04,.08)),start.lerp(branchend,.75)+Vector((.045,0,.035)),branchend],.052+.009*(j%2),'#856342',n=13,steps=29)
            if twisted and i==1 and j==2:continue
            shade=(i+j)%3+(1 if twisted else 0);clusters.append((branchend,(.37+.14*rng.random(),.33+.17*rng.random(),.21+.16*rng.random()),shade))
        clusters.append((tip,(.42,.42,.31),2+(i%2)))
    # Crown tops built from leaf clusters rather than primitive cloud spheres.
    clusters.extend([(tuple(Vector(pts[-1])+Vector((-.32,.10,.01))),(.42,.47,.32),2),(tuple(Vector(pts[-1])+Vector((.27,-.11,.08))),(.42,.40,.28),3)])
    leaf_spray('densely sculpted leaf canopy',clusters,731 if twisted else 412,palette=LEAF if not twisted else ['#3e4b2f','#566536','#777d3b','#a39952','#b3944f','#bfa768'],per=113)
    # Hanging moss and ferns. Each blade has a real closed folded surface.
    for j in range(14):
        t=.20+(j%7)*.09;c=cat([Vector(q) for q in pts],t);rr=cat(radii,t);a=j*2.399;p=c+Vector((cos(a)*rr*.93,sin(a)*rr*.86,.015))
        for l in range(3):
            end=p+Vector((.035*cos(a+l),.032*sin(a+l),-.18-.06*(l%2)))
            mossier('hanging moss '+str(j)+'.'+str(l),p,end,.043,LEAF[(j+l)%4],'body',bend=(.015*cos(a),.02*sin(a),.035),normal=(cos(a),sin(a),.2),segments=17)
    for j,(x,y) in enumerate([(-.65,-.22),(.47,-.43),(.44,.66)]):fern('root fern '+str(j),x,y,.035,.58,109+j)
    for j,(x,y) in enumerate([(-.33,-.37),(.31,-.42),(.27,-.51),(.38,-.55)]):mushroom('root shelf fungus '+str(j),x,y,.025,.075+j%2*.025,.12+j%3*.04,'body',['#9e603a','#ba7850','#926448'][j%3])
    return finish(rig)
def shrine():
    rig=begin('weathered_shrine')
    bevel_block('ancient fractured foundation',(0,0,.13),(1.78,.91,.24),17,'#77796b')
    bevel_block('carved raised threshold',(0,-.12,.30),(1.53,.73,.15),94,'#9b9b82')
    # Masonry arranged as distinct voussoirs: broken top and slumped footing.
    for s in [-1,1]:
        for j in range(4):
            x=s*(.67-.014*j)+.012*sin(j*5);z=.42+.31*j
            bevel_block('interlocked column '+str(s)+'.'+str(j),(x,0,z),(.36+.02*(j%2),.44,.295),17+j+s,'#828678' if j%2 else '#72796d',rot=.025*sin(j*4+s))
        bevel_block('ornamental impost '+str(s),(s*.62,0,1.53),(.48,.53,.17),20+s,'#a7a491')
        path('carved border column '+str(s),[(s*.68,-.232,.39),(s*.68,-.232,.78),(s*.68,-.232,1.18),(s*.62,-.232,1.44)],[.026,.025,.024,.013],[.014,.015,.014,.008],STONE(),'#b2aa92','body',steps=28,n=9,normal=(0,-1,0),relief=.05)
        for l in range(3):
            z=.51+l*.30;leaf('worn leaf carving '+str(s)+'.'+str(l),(s*.68,-.247,z-.08),(s*.68,-.24,z+.12),.058,STONE(),'#969782','body',bend=(s*.018,-.014,0),normal=(0,-1,0),lobe=1,step=13,n=9,thickness=.012)
    # Opening arch with 9 wedge stones, not one oversized solid block.
    for i in range(9):
        if i in [4,5]:continue
        a=pi*i/8;r=.64;x=r*cos(a);z=1.54+r*sin(a);bevel_block('broken voussoir '+str(i),(x,0,z),(.36,.43,.29),51+i,'#8c907e',rot=a-pi/2)
    bevel_block('fallen keystone',(-.18,-.27,.42),(.41,.27,.23),87,'#95967f',rot=.23)
    # Root has cracked the right-hand masonry; ivy droops off the cornice.
    for s in [-1,1]:
        ivy('living root over masonry '+str(s),[(s*.75,-.13,.05),(s*.82,-.27,.41),(s*.57,-.26,.93),(s*.70,-.22,1.46)],.95,seed=10+s,shade=1)
    ivy('ancient arch hanging ivy',[(.65,-.15,1.75),(.48,-.255,1.62),(.50,-.29,1.35),(.34,-.28,1.12)],.82,seed=10)
    moss_tufts('threshold moss',[(-.63,-.26,.36,1.0),(.45,.16,.37,.85),(.64,.06,1.62,.85),(-.61,.07,1.61,.93)],n=6)
    fern('shrine foreground fern',-.76,-.43,.025,.85,70);fern('shrine side fern',.65,.31,.025,.65,71)
    for j in range(3):mushroom('shrine red fungus '+str(j),.67+.065*j,-.33+.02*j,.05,.055+.015*j,.09+.03*j,'body','#a35e44')
    return finish(rig)
def menhir(rooted=False):
    rig=begin('rooted_menhir' if rooted else 'standing_stone')
    b=1.16 if rooted else .92
    rock('buried worn stone base',(0,0,.15),(.47,.37,.17),60,'#676f60')
    bevel_block('worn pedestal',(0,-.025,.25),(.59,.44,.14),41,'#9b9b85')
    loft('hewn tapering standing stone',[(.28,0,0,.29,.19),(.42,-.015,.008,.29,.19),(.70,-.02,.015,.245,.165),(1.0,.015,.005,.24,.16),(1.35*b,-.045,0,.19,.125),(1.55*b,-.09,-.02,.15,.10),(1.67*b,-.11,-.02,.035,.035)],STONE(),'#84877a','body',n=48,m=48,relief=.13,sculpt=lambda x,y,z,a,t:(x+.014*sin(a*5+t*9),y+.009*cos(a*7+t*11),z+.012*sin(a*3+t*7)),paint=lambda v,a,t,g:grade(mix('#575f54','#a1a08b',.38+.39*t),.77+.24*cos(a*3+t*5)**2+.11*(1-g)))
    # Original carved knot/eye emblem: quiet weathered icon, no glowing hazard.
    x=-.04;z=1.00*b
    for s in [-1,1]:
        path('stone incision half '+str(s),[(x,-.166,z-.17),(x+s*.095,-.181,z-.065),(x+s*.102,-.185,z+.06),(x,-.151,z+.16)],[.010,.017,.017,.006],[.005,.008,.008,.004],MATTE(),'#40473f','body',steps=24,n=8,normal=(0,-1,0),relief=0)
        leaf('raised timeworn emblem '+str(s),(x,-.181,z-.068),(x+s*.042,-.181,z+.068),.022,STONE(),'#a9a58c','body',bend=(s*.009,-.010,0),normal=(0,-1,.1),lobe=1,step=16,n=10,thickness=.006)
    for i in range(3):
        z=.47+i*.09
        path('faded lower inscription '+str(i),[(-.081,-.186,z+.012),(-.028,-.192,z),(.024,-.185,z+.014),(.071,-.175,z-.006)],[.005,.008,.008,.003],[.004,.006,.006,.002],MATTE(),'#4b5144','body',steps=15,n=7,normal=(0,-1,0))
    if rooted:
        for j in range(4):
            a=j*1.5;rootpath('thick root climbing monolith '+str(j),[(cos(a)*.60,sin(a)*.47,.015),(cos(a)*.29,sin(a)*.25,.26),(cos(a+.45)*.21,sin(a+.45)*.18,.67),(cos(a+.9)*.16,sin(a+.9)*.16,1.30+.13*j)],.11+.018*j,'#806142',n=20,steps=48)
        ivy('clinging ivy around menhir',[(-.22,-.13,.06),(-.26,-.18,.45),(-.10,-.19,.84),(-.18,-.15,1.41)],.76,seed=55)
    else:
        rootpath('exposed root below standing stone',[(-.42,.17,.025),(-.31,.08,.11),(-.17,-.22,.21),(.09,-.30,.025)],.074,'#79593f')
    moss_tufts('pedestal moss',[(-.29,-.18,.27,1),(.22,.12,.21,.9),(.11,-.14,.29,1.2)],n=8);fern('fern at stone base',.32,-.19,.02,.65,56)
    mushroom('stone base fungus',-.34,-.11,.02,.076,.13,'body','#ba754a')
    return finish(rig)
def boulder():
    rig=begin('moss_boulder');rock('main sculpted granite',(0,0,.30),(.56,.42,.36),912,'#767d6c',.35)
    rock('chipped granite at left',(-.36,-.03,.20),(.34,.31,.22),772,'#626b5d',-.20)
    rock('split granite at right',(.35,.06,.17),(.28,.28,.20),332,'#919282',.15)
    for j in range(6):
        x=-.26+j*.099;y=-.16+.055*sin(j*3);z=.59-.16*(x/.55)**2
        moss_tufts('boulder hanging bryophyte '+str(j),[(x,y,z,.94),(x,y-.06,z-.055,.76)],seed=80+j,n=5)
        mossier('draping moss '+str(j),(x,y-.015,z),(x+.025,y-.095,z-.16),.053,LEAF[(j%3)+1],'body',bend=(0,-.031,.015),normal=(0,-1,.3),segments=18)
    fissure('large fractured rock fissure',[(-.18,-.30,.51),(-.12,-.38,.43),(-.20,-.37,.34),(-.12,-.34,.21)],.015,'body','#303b33')
    fern('granite fern',.35,-.30,.02,.76,61);fern('granite small fern',-.40,.20,.02,.59,62)
    for j in range(3):mushroom('lichen fungus '+str(j),-.34+j*.07,-.32,.02,.051+.014*j,.095+.02*j,'body','#a77455')
    return finish(rig)
def heartwood(name,center,axis,radius,seed=1,depth=.015):
    # Radial growth ring surface. Concentric rings are deliberately irregular
    # and have actual subtle relief and split radial cracks, not perfect toruses.
    c=Vector(center);no=Vector(axis).normalized();u=no.cross(Vector((0,0,1)))
    if u.length<.1:u=no.cross(Vector((0,1,0)))
    u.normalize();v=no.cross(u).normalized();vs=[];fs=[];cs=[];uv=[];N=80;M=43
    for i in range(M+1):
        t=max(.001,i/M)
        for j in range(N):
            a=j/N*2*pi;rr=radius*t*(1+.045*sin(a*5+seed)+.025*cos(a*9));off=.018*sin(a*3+seed)*t
            g=(.5+.5*cos(t*2*pi*11+sin(a*4+t*7)*.7+sin(a*7)*.3))**7
            p=c+(u*cos(a)+v*sin(a))*rr+no*(depth*(g-.45)+off*.3)
            vs.append(tuple(p));uv.append((j/N,t))
            hue=mix('#6f4e34','#d2a677',.63-.38*g+.28*t);crack=(.5+.5*cos(a*6+seed+.12*sin(t*9)))**22*smooth((t-.52)/.45)
            cs.append(grade(hue,(.90+.10*sin(a*3+t*7))*(1-.47*crack)))
    for i in range(M):
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N;fs.append((a,a+N,b+N,b))
    return mesh(name,vs,fs,BARK(),'body',cs,uv,closed=False)
def stump():
    rig=begin('hollow_stump')
    # Carved shell with a hollow, contorted broken lip and an exposed core.
    vs=[];fs=[];cs=[];uv=[];M=25;N=72
    for layer in range(2):
        for i in range(M+1):
            t=i/M
            for j in range(N):
                a=j/N*2*pi;top=.52+.10*sin(a*3+.6)+.078*cos(a*7)+.055*sin(a*11-.2)
                radius=(.39-.08*t+.015*sin(t*8))*(1+.11*sin(a*5+t*2)+.07*cos(a*8)+.10*grain(a,t))
                if layer:radius*=.68-.07*sin(t*4);zz=.06+(top-.06)*t
                else:zz=top*t
                x=radius*cos(a)+.04*sin(t*2);y=radius*.86*sin(a)+.02*t
                vs.append((x,y,zz));uv.append((j/N,t))
                cs.append(grade('#86603d' if not layer else '#64452e',(.83+.27*t+.23*(1-grain(a,t)))*(.9 if layer else 1)))
    span=(M+1)*N
    for layer in range(2):
        off=layer*span
        for i in range(M):
            for j in range(N):
                a=off+i*N+j;b=off+i*N+(j+1)%N;fs.append((a,b,b+N,a+N) if layer==0 else (a,a+N,b+N,b))
    for i in [0,M]:
        for j in range(N):
            a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,b+span,a+span))
    mesh('hollow torn bark shell',vs,fs,BARK(),'body',cs,uv)
    heartwood('exposed center of broken tree',(.035,.01,.075),(0,0,1),.21,47,.012)
    for j in range(7):
        a=j*2.399;r=.72+.09*sin(j)
        rootpath('gripping root buttress '+str(j),[(cos(a)*.22,sin(a)*.18,.40),(cos(a)*.38,sin(a)*.31,.16),(cos(a)*.57,sin(a)*.47,.060),(cos(a)*r,sin(a)*r*.84,.004)],.13,'#9b7047',n=20,steps=36)
    for j in range(5):
        a=j*2.399;z=.24+.10*sin(j*2);x=.30*cos(a);y=.27*sin(a)
        leaf('peeling splinter '+str(j),(x,y,z-.12),(x*1.05,y*1.06,z+.17),.055,BARK(),'#ba8f5b','body',bend=(x*.12,y*.12,.015),normal=(cos(a),sin(a),.15),lobe=1,step=18,n=12,thickness=.015)
    for j in range(5):
        a=-.7+j*.56;mushroom('fan fungus '+str(j),.32*cos(a),.29*sin(a),.15+.05*sin(j),.075+.012*j,.04+.016*(j%2),'body',['#b07d4b','#8e4d3a','#bc8b5e'][j%3])
    moss_tufts('stump moss',[(-.27,-.03,.49,.9),(-.05,.25,.51,1),(.25,.14,.46,.83),(-.31,-.09,.11,.95)],n=9)
    fern('old stump fern',-.37,-.18,.025,.72,27)
    return finish(rig)
def log():
    rig=begin('fallen_log');a=Vector((-.62,.03,.22));b=Vector((.60,-.06,.21))
    # Irregular curved fallen trunk, with rings visible on the severed end.
    path('fallen trunk continuous sculpt', [a,(-.35,.025,.24),(0,-.015,.25),(.34,-.04,.23),b],[.215,.243,.223,.203,.183],[.205,.227,.204,.195,.177],BARK(),'#7c5839','body',steps=70,n=54,normal=(0,0,1),relief=.27)
    heartwood('old exposed growth rings front',a+Vector((-.004,0,0)),(-1,0,0),.205,18,.009)
    heartwood('cracked growth rings rear',b+Vector((.005,0,0)),(1,0,0),.174,88,.010)
    for j in range(8):
        angle=j*2.399;d=Vector((0,cos(angle),sin(angle)))
        start=a+d*.18;tip=start+Vector((-.11-.045*(j%3),d.y*.017,d.z*.017))
        leaf('ragged split bark outer lip '+str(j),a+Vector((.22,0,0))+d*.218,tip,.047,BARK(),'#a57d50','body',bend=d*.029,normal=tuple(d),lobe=1,step=20,n=13,thickness=.015)
    rootpath('broken fork remnant',[(.08,-.03,.38),(.18,-.19,.46),(.30,-.28,.54),(.35,-.30,.65)],.10,'#805b3a',n=22,steps=33)
    for j in range(5):
        x=-.43+j*.20;y=.055+.04*sin(j);z=.46-.02*j
        moss_tufts('fallen trunk moss '+str(j),[(x,y,z,.95),(x,y-.08,z-.028,.8)],n=7,seed=45+j)
    for i in range(4):mushroom('trunk shelf fungus '+str(i),-.35+.20*i,-.21,.22,.070+.019*(i%3),.06+.027*i,'body',['#b68757','#a46847','#bd915e'][i%3])
    fern('log foreground fern',.33,.31,.02,.68,83);fern('log rear fern',-.44,-.26,.02,.56,84)
    rock('lodged bark covered rock',(.48,.15,.09),(.17,.15,.11),27,'#6c7768')
    return finish(rig)
def fern_colony():
    rig=begin('woodland_ferns')
    for j,(x,y,z,scale) in enumerate([(-.28,.02,.018,.85),(.15,-.12,.018,1.12),(.42,.14,.015,.70),(-.03,.28,.02,.64)]):fern('woodland fern stand '+str(j),x,y,z,scale,85+j*11)
    moss_tufts('ferns floor moss',[(-.22,.19,.02,1),(.13,-.29,.02,1),(.30,.24,.025,1.2)],n=8)
    for j in range(3):rock('pebble between fern '+str(j),(-.42+.26*j,-.21+.07*j,.045),(.08,.06,.05),116+j,'#767f6e')
    return finish(rig)
def fungi_colony():
    rig=begin('toadstool_colony')
    positions=[(-.22,-.06,.13,.47,'#8f443d'),(.14,.08,.20,.51,'#af7656'),(.35,-.10,.12,.32,'#a65b42'),(-.42,.12,.11,.25,'#c19667'),(-.12,.25,.10,.29,'#8e5d44'),(.04,-.26,.10,.18,'#a15e43'),(-.33,-.22,.08,.21,'#a96f51')]
    for j,(x,y,r,h,base) in enumerate(positions):
        mushroom('toadstool colony '+str(j),x,y,.015,r,h,'body',base)
        # Distinct real cap patches fitted to the cap curvature.
        for k in range(4+j%3):
            a=k*2.399+j*.67;rr=r*(.25+.14*(k%3));c=(x+.11*r+cos(a)*rr,y+sin(a)*rr*.90,.015+h+r*(.51-.28*(rr/r)**2))
            ellipsoid('cap cream tuft '+str(j)+'.'+str(k),c,(r*.064,r*.053,r*.020),CREAM(),'#cbb79a','body',n=12,m=7)
    fern('fungal grove fern',.43,.18,.02,.71,92)
    moss_tufts('fungal ground moss',[(-.31,.20,.02,.8),(.24,-.21,.019,.9),(.32,.12,.02,1)],n=8)
    return finish(rig)
def root_tangle():
    rig=begin('root_tangle');rng=random.Random(917)
    # Tangled exposed roots arch, interlock and twist around a knotted heart.
    for j in range(6):
        a=j*2.399;z=.36+.20*sin(j*1.7);radius=.67+.095*sin(j)
        p=(cos(a)*radius,sin(a)*radius*.79,.008);b=(cos(a)*.41,sin(a)*.38,.17+.10*sin(j));c=(cos(a+.57)*.27,sin(a+.57)*.26,z);end=(cos(a+.98)*.14,sin(a+.98)*.15,.045)
        rootpath('gnarled arched root '+str(j),[p,b,c,end],.095+.015*(j%3),'#805e3e',n=23,steps=45)
        for l in range(2):
            offset=a+(-.22 if l==0 else .34)
            rootpath('threading rootlet '+str(j)+'.'+str(l),[b,(cos(offset)*.49,sin(offset)*.41,.13),(cos(offset+.2)*.63,sin(offset+.2)*.51,.06),(cos(offset)*.77,sin(offset)*.64,.004)],.038,'#9a744a',n=13,steps=25)
    for j in range(3):
        a=j*2.09
        rootpath('knotted central briar '+str(j),[(cos(a)*.30,sin(a)*.24,.06),(cos(a+.7)*.19,sin(a+.7)*.18,.31),(cos(a+1.4)*.10,sin(a+1.4)*.09,.42),(cos(a+2.4)*.22,sin(a+2.4)*.19,.12)],.084,'#9d7951',n=20,steps=33)
    moss_tufts('root tangle moss',[(-.18,-.09,.30,1),(.17,.07,.34,.96),(.14,-.28,.14,.8)],n=7)
    fern('root tangle fern',.49,-.21,.02,.59,93)
    for j in range(3):mushroom('root knot fungi '+str(j),-.40+.08*j,-.16+.025*j,.02,.06,.10,'body','#9f6743')
    return finish(rig)
def plinth():
    rig=begin('moss_plinth')
    bevel_block('sunken foundation',(0,0,.12),(1.04,.78,.23),97,'#666f61')
    bevel_block('hewn plinth lower footing',(0,-.005,.275),(.87,.65,.16),77,'#9a9c8a')
    bevel_block('ancient pedestal body',(0,0,.48),(.64,.52,.30),83,'#858c7b')
    bevel_block('sculpted pedestal cap',(0,0,.68),(.83,.66,.14),79,'#acac92',rot=.022)
    bevel_block('tilted central slab',(0,.02,.79),(.65,.53,.10),34,'#7a8373',rot=-.045)
    # Quiet sculpted ornamental recessed shape framed by subtle relief.
    for s in [-1,1]:
        path('border incision '+str(s),[(0,-.270,.38),(s*.157,-.285,.42),(s*.157,-.284,.55),(0,-.271,.59)],[.007,.010,.010,.007],[.004,.007,.007,.003],MATTE(),'#424b43','body',steps=24,n=8,normal=(0,-1,0))
        leaf('original carved sprig motif '+str(s),(0,-.282,.40),(s*.111,-.282,.56),.036,STONE(),'#b1aa91','body',bend=(s*.017,-.014,0),normal=(0,-1,0),lobe=1,step=17,n=11,thickness=.010)
    ivy('plinth clinging root',[(-.39,-.21,.02),(-.33,-.30,.25),(-.24,-.288,.43),(-.32,-.22,.75)],.77,seed=32)
    for j in range(5):moss_tufts('stone cap moss '+str(j),[(-.26+j*.13,-.17+.03*sin(j),.845,.9)],n=7,seed=70+j)
    fern('plinth root fern',.38,.29,.018,.65,96)
    for j in range(4):mushroom('plinth base fungus '+str(j),.37+.045*sin(j),-.27+.08*j,.015,.060+.013*(j%3),.10+.024*j,'body','#ad7253')
    return finish(rig)
