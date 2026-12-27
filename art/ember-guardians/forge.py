"""Sculpting vocabulary for the three working guardians of the Embervault.

Use the existing ceramic, charcoal and obsidian surfaces of their region.
The armour is made of separately chased plates, overlapping the volumes
which flex and turn on the animation rig.
"""
from pathlib import Path
from math import sin,cos,pi,exp
import sys
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'art'/'overgrowth'),str(ROOT/'art'/'guardians')]
import sculpt_kit as sk
import guardian_export as ge
from sculpt_kit import grade,mix,clamp,gauss,col,smooth,pose

sk.TEXDIR=str(ROOT/'art/ember-bestiary/materials')
TAU=2*pi
SIDES=((-1,'L'),(1,'R'))
IRON='#434155'
PURPLE='#272436'
SLATE='#706276'
RUST='#933d2c'
COPPER='#bd6a37'
GOLD='#edb759'
BONE='#f1dba0'
PITCH='#180f22'
FIRE='#ff5612'


def surface(name,texture,roughness,metal,relief):
    m=sk.material('Embervault bestiary • '+name,roughness,metal,texture=texture)
    for node in m.node_tree.nodes:
        if node.type=='NORMAL_MAP':node.inputs['Strength'].default_value=relief
    return m


def iron():return surface('quenched dark carapace','obsidian',.51,.19,.27)
def brass():return surface('hand chased antique bronze','obsidian',.46,.39,.18)
def coal():return surface('charcoal volcanic skin','coal',.76,.04,.27)
def fired():return surface('pale fired ceramic','ceramic',.66,.055,.16)
def leather():return surface('burned oxblood leather','leather',.91,.02,.24)
def black():return sk.material('Embervault bestiary • deep cut recess',.92)
def glow():return sk.material('Embervault bestiary • glowing furnace core',.54,.0,emission=.33)
def hot():return sk.material('Embervault bestiary • white-hot ember',.41,.0,emission=.48)


def keep(obj):
    obj['guardian_detail']=True
    return obj


def cast(name,bone,outline,pigment=IRON,mat=iron,lift=.047,normal=(0,-1,0),peak=None,rim=None):
    """Convex forged panel with a raised ridge and a double-bevelled return."""
    corners=[Vector(p) for p in outline]
    n=len(corners)
    normal=Vector(normal).normalized()
    center=sum(corners,Vector())/n
    top=Vector(peak) if peak is not None else center+normal*lift
    pts=[top];colors=[grade(pigment,1.13)];faces=[]
    for u,v,c,w in ((.52,.67,pigment,1.),(.855,.45,pigment,.89),(.921,.47,pigment,1.06),
                    (1,0,pigment,.71),(.954,-.57,pigment,.42)):
        for i,pt in enumerate(corners):
            p=center.lerp(pt,u)+normal*(v*lift)
            if u<.75:p+=(top-center-normal*lift)*.53
            pts.append(p)
            heat=.98+.11*sin(3*i+p.z*7)+.074*sin(p.y*13+p.x*7)+.1*(pt.z-center.z)
            colors.append(grade(c,w*heat))
    pts.append(center-normal*lift*.68)
    colors.append(grade(pigment,.34))
    for i in range(n):
        j=(i+1)%n;faces.append((0,1+i,1+j))
        for row in range(4):
            a=1+row*n;b=a+n
            faces.append((a+i,b+i,b+j,a+j))
        faces.append((5*n+1,4*n+1+j,4*n+1+i))
    # Roll a separate four-sided edge into the enamel. It has its own closed
    # topology so distance reduction cannot spread bright metallic pigment
    # over the entire plate or erase the distinction between iron and bronze.
    if rim:
        start=len(pts)
        for u,v,q in [(.884,.498,.74),(.929,.522,1.29),(1.012,.045,.84),(.936,-.033,.56)]:
            for i,c in enumerate(corners):
                pts.append(center.lerp(c,u)+normal*lift*v)
                colors.append(grade(rim,q*(1+.09*sin(i*3+c.z*6.7))))
        for row in range(4):
            a=start+n*row
            b=start+n*((row+1)%4)
            for i in range(n):
                j=(i+1)%n
                faces.append((a+i,b+i,b+j,a+j))
    uv=[(.81*p.x+.38*p.y,.84*p.z+p.y*.29) for p in pts]
    return sk.mesh(name,[tuple(p) for p in pts],faces,mat(),bone,colors,uv)


def plate(name,bone,y,shape,pigment=IRON,mat=iron,lift=.044,**kw):
    return cast(name,bone,[(x,y,z) for x,z in shape],pigment,mat,lift,**kw)


def seam(name,bone,points,width,pigment=GOLD,mat=brass,depth=None,n=7,steps=None,normal=(0,-1,0)):
    w=[width]*len(points) if isinstance(width,(float,int)) else width
    d=depth or w
    return sk.path(name,points,w,d,mat(),pigment,bone,n=n,steps=steps or max(5,len(points)*2),normal=normal,relief=.038)


def boss(name,bone,p,axes,pigment=GOLD,mat=brass,n=14,m=8):
    return sk.ellipsoid(name,p,axes,mat(),pigment,bone,n=n,m=m)


def turn(name,bone,sections,pigment=IRON,mat=iron,n=18,flute=.04,power=.78):
    """Lathed profile. Each section is z, center x/y, radii x/y and shade."""
    pts=[];uv=[];faces=[];colors=[]
    for j,(z,x,y,a,b,q) in enumerate(sections):
        for i in range(n):
            angle=TAU*i/n
            bevel=lambda t:(-1 if t<0 else 1)*abs(t)**power
            c,s=cos(angle),sin(angle)
            chip=1-flute*(.31*sin(5*angle+x)+.27*sin(13*angle+z*.51)+.2*sin(6*angle))
            pts.append((x+bevel(c)*a*chip,y+bevel(s)*b*chip,z))
            colors.append(grade(pigment,q*(.96+.12*sin(angle*3+z)+.063*sin(8*angle+j*.7))))
            uv.append((i/n,z))
            if j:
                u=(j-1)*n+i;v=(j-1)*n+(i+1)%n
                faces.append((u,v,v+n,u+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))))
    return sk.mesh(name,pts,faces,mat(),bone,colors,uv)


def ring(name,bone,x,y,z,a,b,h,pigment=GOLD,mat=brass,n=18):
    return turn(name,bone,[(z+t*h,x,y,a*r,b*r,k) for t,r,k in
          [(-.5,.94,.46),(-.26,1,.76),(.23,1,1.13),(.5,.93,.84)]],pigment,mat,n,.017,.83)


def lens(name,bone,x,y,z,w,h,base,mat,slant=0,tilt=0,kept=False,power=.73,deep=.038):
    # Corneal bulge and sharpened canthi. The upward tilt keeps the eye open
    # to the same steep viewing angle as the gameplay camera.
    points=[(x,y-deep,z)];faces=[];colors=[col(base)];n=16
    for j,r in enumerate([.68,1.]):
        for i in range(n):
            a=i*TAU/n;u,v=r*cos(a),r*sin(a)*(.53+.47*abs(sin(a)))**power
            points.append((x+w*u,y-deep*(1-r*r)+tilt*v,z+h*v+slant*u))
            colors.append(grade(base,.94-.21*v-.14*r))
            p=1+j*n+i;q=1+j*n+(i+1)%n
            faces.append((0,p,q) if not j else (p-n,p,q,q-n))
    ob=sk.mesh(name,points,faces,mat(),bone,colors,closed=False)
    return keep(ob) if kept else ob


def lick(name,bone,p,h,w,lean,side=1):
    x,y,z=p
    def paint(v,a,t,g):
        temp=clamp(t*.94+.1*sin(3*a+t*5))
        return mix('#fff2a8','#f34309',temp)
    return sk.path(name,[(x,y,z),(x+.024*side,y-.01,z+.32*h),(x-.008*side,y+.02,z+.71*h),
                    (x+lean,y-.03,z+h)],[w*.55,w,w*.53,.001],[w*.65,w,w*.41,.001],
                    glow(),FIRE,bone,n=10,steps=11,paint=paint)


def charred(v,a,t,g):
    edge=clamp(.43+.23*cos(a*4.6+t*12)+.1*sin(v[2]*31)+.14*g)
    return grade(mix('#29212c','#764032',edge),.69+.52*sin(t*pi))


def define_walk(bones,s,k,hip,knee,heel,toe,shoulder,elbow,hand,end):
    bones['thigh'+k]=(hip,knee,'hips')
    bones['shin'+k]=(knee,heel,'thigh'+k)
    bones['foot'+k]=(heel,toe,'shin'+k)
    bones['arm'+k]=(shoulder,elbow,'chest')
    bones['fore'+k]=(elbow,hand,'arm'+k)
    bones['hand'+k]=(hand,end,'fore'+k)


def boot(k,s,heel,size=1.):
    x,y,z=heel
    def pt(a,b,c):return x+s*size*a,y+size*b,size*c
    b='foot'+k
    turn('splayed iron sole '+k,b,[(c*size,x+s*dx*size,y+dy*size,a*size,h*size,q)
        for c,dx,dy,a,h,q in [(0,.034,-.11,.21,.32,.38),(.049,.034,-.11,.232,.333,.84),
        (.076,.034,-.11,.225,.326,1.16),(.14,.03,-.11,.211,.302,.79),
        (.205,.03,-.055,.187,.23,.88),(.32,0,.034,.145,.168,.62)]],PURPLE,coal)
    for i,(a,w) in enumerate([(-.115,.074),(.03,.08),(.177,.068)]):
        # The toes have thick iron shoes. The inner edge travels under
        # the boot to avoid a black crescent when the foot rolls toward us.
        turn('toe cap '+k+str(i),b,[(size*c,x+s*size*(a+dx),y+dy*size,u*w*size,h*size,q)
            for c,dx,dy,u,h,q in [(.041,0,-.336,.88,.103,.49),(.071,0,-.339,1.04,.116,.85),
            (.116,-.004,-.352,1.03,.111,1.05),(.186,-.004,-.296,1.02,.111,.95),
            (.248,-.007,-.245,.84,.09,.86),(.255,-.007,-.217,.67,.077,.76)]],
            '#473846',iron,12,.022,.46)
        cast('toe guard '+k+str(i),b,[pt(a-w,-.43,.132),pt(a-.55*w,-.443,.155),
            pt(a+w*.76,-.434,.152),pt(a+w,-.374,.194),pt(a+w*.33,-.325,.24),
            pt(a-.41*w,-.311,.248),pt(a-w*.8,-.384,.183)],
            '#7f4b39',brass,.02,(0,-.73,.67),rim='#bf7843')
    ring('heel harness '+k,b,x,y+.088*size,.175*size,.182*size,.125*size,.092*size,'#9b643a',brass,16)
    seam('instep welt '+k,b,[pt(-.17,-.25,.18),pt(.02,-.287,.244),pt(.193,-.241,.17)],
        [.013,.046,.017],COPPER,brass,n=9)
    for a in [-.155,.164]:boss('heel pivot '+k,b,pt(a,.035,.16),(.042,.076,.075),GOLD,brass)

def bend(rig,bone,rx=0,ry=0,rz=0,shift=(0,0,0),scale=(1,1,1)):
    """Rotate a control about its anatomical pivot, in its parent rest axes."""
    from mathutils import Euler
    b=rig.pose.bones[rig['creature']+'_'+bone]
    rest=b.bone.matrix_local.to_3x3()
    inverse=rest.transposed()
    b.rotation_euler=(inverse@Euler((rx,ry,rz)).to_matrix()@rest).to_euler()
    b.location=inverse@Vector(shift)
    b.scale=scale


def gait(rig,s,k,t,walking,stride,lift,kick=.21):
    # Phase is shared with the upper body. The soles stay level for the
    # entire planted half of the stride. Counter-rotate the ankle about its
    # actual heel and solve the root correction from both bone lengths.
    wave=sin(t*TAU)*s if walking else 0.
    rising=max(0,s*cos(t*TAU)) if walking else 0.
    a=-wave*kick-.17*rising
    b=.042*wave+.386*rising
    def axis(bone):
        b=rig.data.bones[rig['creature']+'_'+bone+k]
        return b.tail_local-b.head_local
    thigh=axis('thigh')
    shin=axis('shin')
    def displaced(v,r):
        return v.y*(cos(r)-1)-v.z*sin(r),v.z*(cos(r)-1)+v.y*sin(r)
    y,z=displaced(thigh,a)
    q,r=displaced(shin,a+b)
    bend(rig,'thigh'+k,a,shift=(s*.02*rising,-wave*stride-y-q,lift*rising-z-r))
    bend(rig,'shin'+k,b)
    bend(rig,'foot'+k,-a-b-.135*rising*wave)


def glove(s,k,p,size=1,catch=False):
    """A four-fingered foundry mitten. The thumb opposes an articulated grip."""
    b='hand'+k;x,y,z=p
    def q(a,d,h):return x+s*a*size,y+d*size,z+h*size
    turn('mitten '+k,b,[(z+size*h,x+s*size*u,y+size*v,size*w,size*d,shade) for h,u,v,w,d,shade in
        [(-.18,.01,0,.123,.083,.67),(-.153,.018,.011,.176,.147,.77),(-.018,.017,.019,.192,.151,1),
         (.114,.005,.027,.173,.112,.97),(.187,0,.045,.134,.094,.72)]],PURPLE,coal,16)
    for j in [-1,0,1]:
        t=j*.102+.031
        c='grip' if catch else b
        h=-.016*abs(j)
        sk.path('flexed finger '+k+str(j),[q(t,.006,.116+h),q(t,-.101,.059+h),q(t,-.147,-.034),
            q(t,-.118,-.112+h),q(t,-.056,-.138+h)],
            [w*size for w in [.043,.064,.06,.052,.044]],[w*size for w in [.038,.059,.057,.049,.035]],
            iron(),'#413043',c,steps=8,n=9)
        cast('knuckle scale '+k+str(j),c,[q(t-.054,-.16,.082+h),q(t,-.16,.126+h),q(t+.05,-.16,.072+h),
             q(t+.05,-.191,-.016+h),q(t,-.202,-.052+h),q(t-.044,-.184,-.012+h)],
            '#965537',brass,.036*size,(0,-1,.33),rim='#d18748')
    sk.path('thumb '+k,[q(-.076,.029,.107),q(-.149,-.047,.073),q(-.146,-.151,.024),q(-.095,-.203,-.043)],
         [w*size for w in [.058,.071,.072,.052]],[w*size for w in [.061,.071,.068,.041]],
         iron(),'#513947',b,n=10,steps=9)
    boss('thumb button '+k,b,q(-.126,-.202,-.01),tuple(size*v for v in (.055,.032,.073)),
         COPPER,brass,n=10,m=6)


def pressure_grille(rows,y,materials=('#ff6013','#ffcd4e'),bright=True):
    """Five horizontal apertures, controlled by the hinged louvres between them."""
    for i,(z,w) in enumerate(rows):
        a='vent'+str(i)
        keep(lens('molten slit '+str(i),'chest',0,y,z,w,.052,materials[0],glow,tilt=.012,power=.13,deep=.037))
        if bright:
            keep(lens('hot interior '+str(i),'chest',-.012,y-.013,z+.001,.76*w,.026,
                 materials[1],hot,tilt=.014,power=.32,deep=.034))
        cast('opening valve '+str(i),a,[(-w,y-.018,z+.047),(-.81*w,y-.044,z+.069),
             (.78*w,y-.044,z+.069),(w,y-.018,z+.046),(.56*w,y-.047,z+.025),
             (-.44*w,y-.047,z+.023)],'#302336',iron,.039,(0,-1,-.13),rim='#6f4739')


def strut(s,k,points,widths,shin_width=.143):
    hip,knee,heel=points
    top='thigh'+k;bottom='shin'+k
    sk.path('thigh bellows '+k,[hip,Vector(hip).lerp(knee,.44),knee],widths,
            widths,coal(),PITCH,top,steps=10,n=13,paint=charred)
    boss('ball joint '+k,bottom,knee,(shin_width*1.11,shin_width,shin_width*1.1),'#713f38',iron)
    x,y,z=heel
    p=Vector(heel);q=Vector(knee)
    turn('shin '+k,bottom,[(v.z,v.x,v.y,shin_width*t,shin_width*h,c)
         for f,t,h,c in [(-.21,.79,.77,.44),(0,.94,.97,.68),(.3,.86,.91,.96),(.71,1.03,1.01,.89),
         (.93,.94,.91,.81),(1.12,.74,.72,.71)] for v in [p.lerp(q,f)]],'#2c2636',iron,16)
    ring('ankle cuff '+k,bottom,x,y,z+.058,shin_width*1.04,shin_width*1.04,.078,'#b76b39',brass,16)


def pulse(t,center,width):
    return sin(pi*smooth(clamp((t-center)/width*.5+.5)))**2


def animate(rig,motion,durations):
    for label,end in zip(ge.CLIPS,durations,strict=True):
        # Bake the analytical sole lock at all 30 Hz travel samples. Sparse
        # Bezier interpolation otherwise drops a toe at the plant transition.
        frames=list(range(end+1)) if label=='travel' else [round(end*i/16) for i in range(17)]
        ge.action(rig,label,frames,lambda frame,t:motion(rig,label,t))
