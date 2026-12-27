"""The three broken hours. Original skinned guardians of the Firmament.
Run with Blender 5.1.2's Python module and pass -- then an output folder.
Keep the raw master in the build directory. For the repository, use
scripts/portable-gallery.py on the packed master and verify the textures.
Blender space uses Z up, -Y looking down the aisle towards the pilgrim.
"""
import sys, os, math, random
from pathlib import Path
from math import pi, sin, cos, sqrt, exp
import bpy
from mathutils import Matrix, Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE), str(HERE.parents[1]/'guardians')]
import rift_kit as rk
from rift_kit import sk, grade, mix, col, smooth, gauss, clamp, path, ellipsoid, loft, mixbone, plate
from rift_kit import CHITIN, METAL, PORCELAIN, LUMEN, GLASS, INK, SILK, LIGHT, VIOLET, SKIN
import guardian_export as ge

NIGHT='#18172f'
IVORY='#ffecd5'
BLUE='#373971'
VIOLET_INK='#47256b'
IRIS='#3cf5de'
GOLD='#e69e50'
GILT='#ffe3a0'
MAGENTA='#f72596'
RUBY='#7a124d'
TAU=2*pi
V=Vector

def bone(p,parent=None,axis=(0,0,.18)):
    return (p, tuple(V(p)+V(axis)), parent)

def keep(o):
    o['guardian_detail']=True
    return o

def quill(name,pts,rr,mat,pigment,parent,depth=.64,steps=9,n=7,**kw):
    return path(name,pts,rr,[depth*x for x in rr],mat,pigment,parent,n=n,steps=steps,**kw)

def relief(name,pts,rise,mat,colors,parent,axis=(0,-1,0),rings=None,center=None,sharp=False):
    # Each ring follows a hand-drawn perimeter. Recess and bevel widths are
    # specified independently so worn enamel catches a different edge to gold.
    if not rings:rings=[(.11,1),(.68,.76),(.93,.43),(1,0),(.90,-.39)]
    points=list(map(V,pts));n=len(points)
    center=V(center) if center is not None else sum(points,V())/n
    out=V(axis).normalized();verts=[];faces=[];pig=[];uv=[]
    for k,(r,h) in enumerate(rings):
        for j,p in enumerate(points):
            q=center.lerp(p,r)+rise*h*out
            verts.append(tuple(q));uv.append((j/n,1-r))
            value=1+.11*cos(TAU*j/n)+.078*sin(3.2*j+k*.45)
            pig.append(grade(colors[min(k,len(colors)-1)],value))
            if k:
                i=(k-1)*n+j;b=i+1 if j+1<n else i-j
                faces.append((i,b,b+n,i+n))
    faces+=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    return sk.mesh(name,verts,faces,mat,parent,pig,uv,smooth_face=not sharp)

def jewel(name,point,r,h,parent,color=MAGENTA,mat=None,axis=(0,-1,0),swing=0):
    normal=V(axis).normalized();right=V((1,0,0))
    if abs(right.dot(normal))>.8:right=V((0,1,0))
    up=normal.cross(right).normalized()
    right=up.cross(normal)
    vx=right*cos(swing)+up*sin(swing);vz=up*cos(swing)-right*sin(swing)
    p=V(point);pts=[p+r*vx,p+h*vz,p-r*vx,p-h*vz]
    relief(name+' collet',pts,.44*r,METAL(),[NIGHT,GOLD,GILT,'#ac653c',NIGHT],parent,axis,sharp=True)
    pts=[p.lerp(q,.69)+normal*r*.37 for q in pts]
    relief(name+' opal',pts,.42*r,mat or GLASS(),[mix(color,IVORY,.4),color,grade(color,.6),NIGHT],parent,axis,
           rings=[(.12,1),(.68,.53),(1,0),(.92,-.2)],sharp=True)

def north_star(name,point,w,h,parent,color=GILT,tilt=0,normal=(0,-1,0),mat=None):
    n=V(normal).normalized();u=V((1,0,0));up=n.cross(u).normalized();u=up.cross(n)
    p=V(point)
    star=[(w,0),(.22*w,.2*h),(0,h),(-.22*w,.2*h),(-w,0),(-w*.22,-.2*h),(0,-h),(.22*w,-.2*h)]
    pts=[p+u*(x*cos(tilt)-z*sin(tilt))+up*(z*cos(tilt)+x*sin(tilt)) for x,z in star]
    return relief(name,pts,.31*w,mat or METAL(),[color,grade(color,.65),grade(color,.42)],
                  parent,normal,rings=[(.13,1),(1,0),(.78,-.18)],sharp=True)

def watching_eye(pos,r,h,parent='eye',angle=.41):
    # Three nested lenticular shells. The iris changes pigment by distance
    # from its living edge. The star is a recessed pupil under two catchlights.
    origin=V(pos);vx=V((1,0,0));vz=V((0,sin(angle),cos(angle)));out=vx.cross(vz)
    def loc(x,y,depth):
        return origin+vx*x*r+vz*y*h+out*(depth*h)
    def lens(name,width,height,offset,bulge,palette,mat):
        v=[];f=[];cs=[];n=36;uv=[]
        rings=[(.04,1),(.31,.94),(.57,.80),(.81,.54),(.95,.21),(1,0),(.86,-.42)]
        for i,(size,z) in enumerate(rings):
            for j in range(n):
                a=j*TAU/n
                x=cos(a)*size;y=sin(a)*size
                drop=(1-.34*abs(x)**1.55)
                v.append(loc(x*width,y*height*drop+.067*x*x,offset+z*bulge))
                tint=grade(palette[i],.84-.30*y+.12*sin(a*11+size*2.4))
                cs.append(tint);uv.append((j/n,size))
                if i:
                    k=j+(i-1)*n;b=(j+1)%n+(i-1)*n
                    f.append((k,b,b+n,k+n))
        f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
        keep(sk.mesh(name,v,f,mat,parent,cs,uv))
    lens('Engraved orbit',1.31,1.32,-.27,.39,[GOLD,'#9a6d55',GOLD,'#2e193c','#593253',GILT,NIGHT],METAL())
    lens('Vitreous margin',1.17,1.18,-.12,.49,[NIGHT,NIGHT,'#253461',NIGHT,'#140f2b','#18172c',NIGHT],CHITIN())
    lens('Living hour',1,1,.10,.53,['#d9fff0','#baffdf',IRIS,'#0bad9f','#086d72','#152840',NIGHT],LUMEN())
    keep(north_star('Four-point pupil',loc(0,-.01,.621),r*.38,h*.81,parent,'#100f22',normal=out,mat=CHITIN()))
    for x,y,d,z in [(-.31,.36,.093,.653),(-.485,.18,.037,.573),(.30,-.42,.048,.576)]:
        keep(ellipsoid('Catchlight',loc(x,y,z),(d*r,d*r*.62,d*r),LIGHT(),'#fff7e6',parent,10,6))
    return loc

def orbit(name,center,radius,tilt,slope,width,parent,field='#265572',n=64):
    # Closed bronze channels with an enamel inset. The two pivots use
    # different axes so each hoop crosses behind the eye at a different yaw.
    center=V(center)
    mat=Matrix.Rotation(slope,3,'Y')@Matrix.Rotation(tilt,3,'X')
    profile=[(-.8,-.32),(-1,-.14),(-1,.18),(-.81,.28),(-.73,.23),
             (.73,.23),(.81,.28),(1,.18),(1,-.14),(.8,-.32)]
    colors=[NIGHT,GOLD,GILT,'#fff2ce',field,field,GILT,GOLD,'#925542','#44304a']
    v=[];f=[];cs=[];uv=[];m=len(profile)
    def ring(a):
        return mat@V((cos(a),sin(a),0))
    up=mat@V((0,0,1))
    for j in range(n):
        a=TAU*j/n;ray=ring(a)
        for k,(u,h) in enumerate(profile):
            v.append(center+(radius+h*width)*ray+u*width*up)
            cs.append(grade(colors[k],.88+.27*cos(a*3)+.12*sin(a*13+k)))
            uv.append((j/n,k/m))
            z=j*m+k;b=j*m+(k+1)%m
            f.append((z,b,(b+m)%(n*m),(z+m)%(n*m)))
    sk.mesh(name,v,f,METAL(),parent,cs,uv,smooth_face=False)
    return lambda a:(center+ring(a)*(radius+.29*width),ring(a))

def watch():
    center=(0,0,1.55)
    rig=sk.make_rig('rift_watcher',dict(root=bone((0,0,0)),body=bone(center,'root'),
        eye=bone((0,-.61,1.69),'body'),shell=bone(center,'body'),browL=bone((.23,-.6,1.76),'body'),
        browR=bone((-.23,-.6,1.76),'body'),meridian=bone(center,'root'),ecliptic=bone(center,'root'),
        coronet=bone((0,0,2.59),'root'),bob=bone((0,0,.55),'root')))
    # The hollow surveyor's body tapers along its spindle. Each overlapping
    # feather plate rides the body while the pair of crests flare in alarm.
    def mantle(p,a,t,g):
        return grade(mix(NIGHT,'#523883',.19+.53*t),.59+.45*gauss(t,.74,.25)+.1*cos(a*5))
    loft('Velvet undercoat',[(.80,0,.05,.05,.06),(.92,0,.05,.35,.41),(1.2,0,.035,.58,.56),
      (1.53,0,0,.665,.67),(1.84,0,.025,.62,.59),(2.09,0,.06,.41,.43),(2.22,0,.09,.06,.06)],
      CHITIN(),NIGHT,'body',32,26,paint=mantle)
    for tier,(n,r,z,height) in enumerate([(9,.53,1.24,.44),(12,.673,1.59,.56),(13,.65,1.93,.53)]):
        for i in range(n):
            a=(i+.5*(tier%2))*TAU/n
            if tier==2 and abs((a+pi)%TAU-pi)<.88:continue
            out=V((sin(a),-cos(a),0));side=V((cos(a),sin(a),0));up=V((0,0,1))
            p=V((0,0,z+.026*sin(a*3+tier)))+out*r
            wide=pi*r/n*1.32
            section=[(-1,0,-.058),(-.55,.37,-.054),(.5,.34,-.068),
                     (1,.04,-.037),(.75,-.28,.015),(.12,-.73,-.009 if tier==0 else .071),(-.74,-.28,.008)]
            pts=[p+wide*x*side+u*height*up+off*out for x,u,off in section]
            relief('Midnight covert',pts,.071,CHITIN(),['#74509c',BLUE,'#46325b','#b4885c',NIGHT],'shell',out)
            if tier and i%2==0:
                quill('Gilt barb',[p+out*.08+up*.09,p+out*.074-up*.045,pts[5]+out*.007],[.005,.014,.002],METAL(),GOLD,'shell',steps=5,n=5,normal=out)
    watching_eye((0,-.625,1.646),.466,.318)
    for sign,b in [(1,'browL'),(-1,'browR')]:
        def half(coords):return [(sign*x,y,z) for x,y,z in coords]
        quill('Lantern surround',half([(0,-.844,1.34),(.22,-.783,1.36),(.427,-.62,1.455),(.543,-.523,1.67),(.644,-.419,1.80)]),
            [.012,.046,.059,.04,.004],METAL(),GOLD,'body',n=8,steps=14)
        for index in range(3):
            # The tall pale blade begins at the nose, with two shorter fans
            # following its outer edge. The lower arc shades the vitreous.
            x=.013+.155*index;z=1.856+.07*index
            row=half([(x,-.774+index*.061,z),(.28+.078*index,-.715+.046*index,1.958+.02*index),
             (.544+.031*index,-.525+.05*index,1.90+.092*index),(.731+.065*index,-.397,2.096+.125*index)])
            widths=[[.04,.137,.083,.003],[.015,.076,.063,.004],[.006,.065,.056,.004]][index]
            quill('Horned owl crest',row,widths,PORCELAIN(),IVORY,b,.64,14,9,
               paint=lambda v,a,t,g:grade(mix('#b89485',IVORY,.38+.62*t),.88+.19*sin(a)+.09*cos(t*5)))
            if not index:
                quill('Eyebrow shadow',[(q[0],q[1]-.013,q[2]-.086) for q in row],
                   [.012,.065,.047,.003],CHITIN(),NIGHT,b,.56,12,7)
        relief('Skull carapace',half([(.0,-.65,1.944),(.11,-.49,2.13),(.43,-.33,2.079),(.585,-.42,1.88),(.32,-.611,1.883)]),
                .075,CHITIN(),['#785aad',BLUE,'#866374',GOLD,NIGHT],'body')
    relief('Owl bill',[(0,-.858,1.18),(-.151,-.808,1.346),(0,-.805,1.41),(.151,-.808,1.346)],.119,
           PORCELAIN(),[IVORY,'#f3c995',GOLD,'#63394a'],'body',sharp=True)
    north_star('Brow star',(0,-.573,2.113),.135,.174,'body',GILT,normal=(0,-.8,.64))
    for a in range(9):
        rad=a*TAU/9
        out=V((sin(rad),-cos(rad),.53)).normalized();cross=V((cos(rad),sin(rad),0))
        root=V((0,0,2.209))
        def apex(x,y,z):return V((sin(rad)*y,-cos(rad)*y,z))+cross*x
        crest=[apex(0,.077,2.256),apex(-.14,.339,2.153),apex(-.12,.49,2.057),apex(0,.546,1.992),apex(.12,.492,2.064),apex(.14,.336,2.156)]
        relief('Coronet lappet',crest,.061,CHITIN(),['#7555bd','#392e85','#322459',GILT,NIGHT],'body',out)
        quill('Milled seam',[root+out*.085,apex(.025,.31,2.205),apex(.012,.481,2.101),apex(0,.555,2.014)],[.004,.013,.012,.002],METAL(),GILT,'body',normal=out,steps=8,n=5)
    for side in [-1,1]:
        north_star('Tiny star',(.267*side,-.506,2.07),.038,.057,'body',GILT,normal=(0,-.74,.682))
    for name,r,angle,sl,w,field in [('meridian',1.115,.86,-1.169,.060,'#237888'),('ecliptic',1.20,.126,.471,.100,'#359fa1')]:
        point=orbit('Ruled '+name,(0,0,1.51),r,angle,sl,w,name,field)
        for i in range(8):
            a=TAU*(i+.3)/8
            p,n=point(a)
            if i%2==0:
                jewel('Astrolabe setting',p,.095,.131,name,MAGENTA,axis=n)
            else:
                north_star('Bearing',p+n*.005,.046,.061,name,GILT,normal=n)
    for sign in [-1,1]:
        # A split pin astride the moving arcs, with the plumb bob set below.
        pole=[(0,0,1.55+sign*f) for f in (.65,.73,.77,.83,.89,1,1.07)]
        quill('Cardinal spindle',pole,[.103,.105,.149,.067,.104,.025,.003],METAL(),GOLD,'body',steps=17,n=12)
    ring=orbit('Diadem',(0,0,2.66),.561,-.10,0,.043,'coronet',IVORY,52)
    for i in range(8):
        point,n=ring(i*pi/4)
        if i==6:jewel('Zenith',point,.121,.211,'coronet',MAGENTA,axis=n)
        else:north_star('Crown division',point,.044,.088,'coronet',GILT,normal=n)
    jewel('Lower bob',(0,0,.29),.116,.201,'bob','#c347ac',VIOLET())
    for side in [-1,1]:
        jewel('Sidereal pointer',(1.192*side,0,1.54+side*.47),.068,.138,'ecliptic','#d664dc',VIOLET())
    return rig

def pinion(sign,fore,parent):
    # True scalloped swallowtails. The membrane bows between the hardened
    # leading spar and the eyespot instead of folding as a single plane.
    if fore:
        outline=[(.44,1.66),(.57,2.13),(.87,2.65),(1.17,2.84),(1.38,2.83),(1.48,2.76),
         (1.376,2.685),(1.36,2.52),(1.431,2.45),(1.32,2.34),(1.29,2.16),(1.329,2.09),
         (1.205,2.02),(1.161,1.92),(1.179,1.798),(1.07,1.71),(.89,1.68),(.69,1.57)]
        center=(1.006,2.251);r=.206
    else:
        outline=[(.58,1.69),(.83,1.77),(1.161,1.65),(1.286,1.42),(1.271,1.29),(1.136,1.32),
          (1.099,1.203),(1.189,1.05),(1.067,1.015),(1.043,.86),(.953,.852),(.891,.729),
          (.882,.506),(.939,.29),(.826,.395),(.7,.64),(.585,.701),(.59,.853),(.45,.97),(.429,1.31)]
        center=(.892,1.368);r=.145
    def loc(x,z,off=0):
        y=.165+(x-.56)*.318+(z-1.72)*.31+.068*sin(6*x+z)-off
        return V((sign*x,y,z))
    start=loc(*center);v=[];f=[];uv=[];pig=[];weights=[]
    perimeter=[]
    for i,c in enumerate(outline):
        a,b,p,q=[V(outline[(i+k)%len(outline)]) for k in [-1,0,1,2]]
        for j in range(4):
            t=j/4.
            u=.5*(2*b+(-a+p)*t+(2*a-5*b+4*p-q)*t*t+(-a+3*b-3*p+q)*t*t*t)
            perimeter.append(u.lerp(b.lerp(p,t),.24))
    n=len(perimeter)
    for ri,a in enumerate([.028,.17,.32,.47,.56,.67,.755,.82,.89,.965,1,.974,.81,.64,.38,.12]):
        for j,u in enumerate(perimeter):
            x,z=V(center).lerp(u,a)
            d=math.hypot(x-center[0],z-center[1])/r
            wave=sin(6.3*j/n*7+sin(TAU*j/n)*1.5)
            off=(.021+.059*(1-a)+.022*a*wave)*(1 if ri<11 else -1)
            p=loc(x,z,off)
            hue=mix('#211942','#6d48b1',.61+.23*wave+.12*sin(z*10))
            hue=mix(hue,'#e43a93',.86*gauss(a,.875,.128)*(.77+.225*wave))
            hue=mix(hue,'#291739',.67*gauss(a,.963,.045))
            hue=mix(hue,'#f8b7ad',.72*gauss(a,1,.014))
            hue=mix(hue,'#191333',.9*gauss(d,0,.87))
            if x<.58:hue=mix(hue,'#161428',.55)
            v.append(p);uv.append((x*.7,z*.7));pig.append(hue)
            if ri:
                k=(ri-1)*n+j;b=(ri-1)*n+(j+1)%n
                f.append((k,b,b+n,k+n))
    f+= [tuple(range(n)),tuple(range(len(v)-n,len(v)))]
    sk.mesh('Velvet forewing' if fore else 'Swallowtail',v,f,SILK(),parent,pig,uv)
    def line(name,coords,width,mat=CHITIN(),tint='#221431',off=.064):
        quill(name,[loc(x,z,off) for x,z in coords],width,mat,tint,parent,.48,steps=max(8,3*len(coords)),n=6)
    if fore:
        line('Costa',outline[:6],[.024,.055,.038,.035,.031,.004])
        line('Gold piping',outline[:6],[.012,.021,.013,.01,.008,.003],METAL(),GILT,.088)
        for branch in [2,8,11,14]:
            tip=V(outline[branch])
            mid=V(center).lerp(tip,.56)
            line('Hollow vein',[(.505,1.761),(.815,1.986),mid,tip],[.033,.024,.02,.005])
    else:
        line('Tail spar',[(.496,1.44),(.72,1.101),(.802,.826),(.864,.532),(.939,.29)],[.019,.028,.033,.021,.002])
        line('Wing fork',[(.553,1.412),(.798,1.364),(1.126,1.54),(1.26,1.356)],[.018,.015,.012,.004])
        north_star('Tail light',loc(.806,.866,.077),.084,.132,parent)
    x,z=center
    points=[loc(x+r*cos(TAU*j/28),z+r*sin(TAU*j/28),.096) for j in range(28)]
    relief('Ocellus',points,.028,SILK(),['#271c53','#231946','#c17b76','#f7b572',NIGHT],parent,(0,-1,.256))
    north_star('Star on silk',loc(x,z,.153),r*.676,r*.855,parent,GILT,-sign*.18,(0,-1,.25))
    north_star('Stardust',loc(x-.215,z-.244,.109),.032,.052,parent,GILT,sign*.282)

def glutton():
    bones=dict(root=bone((0,0,0)),body=bone((0,0,1.61),'root'),
        eye=bone((0,-.55,1.99),'body'),jaw=bone((0,-.493,1.197),'body'),
        tongue=bone((0,-.61,1.27),'jaw'),tip=bone((0,-.966,1.245),'tongue'))
    for sign,side in [(1,'L'),(-1,'R')]:
        bones['fore'+side]=bone((.447*sign,.075,1.701),'body')
        bones['hind'+side]=bone((.43*sign,.076,1.49),'body')
        bones['frond'+side]=bone((.19*sign,-.08,2.076),'body')
        bones['claw'+side]=bone((.588*sign,-.116,1.438),'body')
    rig=sk.make_rig('star_eater',bones)
    loft('Nocturne',[(.712,0,.08,.11,.24),(.92,0,.086,.481,.375),(1.298,0,.067,.663,.49),
           (1.621,0,.09,.717,.546),(1.972,0,.067,.578,.585),(2.204,0,.048,.318,.38),(2.26,0,.03,.041,.038)],
           CHITIN(),NIGHT,'body',n=28,m=24,relief=.041)
    # The rear mantle has its own series of swept scales and the hidden
    # inner star of a consumed planisphere. Always readable on a turn.
    for k,(z,rr,n) in enumerate([(1.146,.531,7),(1.42,.646,8),(1.692,.67,9),(1.955,.527,8),(2.139,.362,6)]):
        for j in range(n):
            a=((j+.5)/n-.5)*3.49+.087*sin(4*k)
            x=sin(a);y=cos(a)
            u=V((x,y*.806,0));right=V((y,-x,0));top=V((0,0,1))
            joint=V((0,.079,z))+rr*u
            tip=joint+u*(.107+.032*sin(j*8.1))-.273*top-.062*right
            outline=[joint-.173*right,joint-.075*right+.118*top,joint+.162*right+.058*top,
                     joint+.139*right+.026*u-.133*top,tip,joint-.167*right+.044*u-.116*top]
            relief('Downy shingle',outline,.093,CHITIN(),
                   [mix('#593a7f','#b97c92',.36*k/4),'#3c2b60',NIGHT,'#241f40'],'body',u,
                   rings=[(.093,1),(.62,.84),(.92,.40),(1,0),(.733,-.53)])
    north_star('Drowned evening',(0,.734,1.76),.162,.248,'body',GILT,normal=(0,1,.23))
    # Tufts of ivory down follow the great eye and bend into the antennae.
    for j in range(-4,5):
        x=.075*j;q=abs(j)/4
        root=V((x,-.379,2.157-.127*q*q))
        tip=V((x*1.38+.061*(-1)**j,-.069-.064*sin(4*j),2.455-.196*q+.077*sin(5*j+.44)))
        quill('Moon tuft',[root,root.lerp(tip,.25)+V((0,-.046,.032)),root.lerp(tip,.68)+V((.021,.014,.042)),tip],
              [.051,.103,.062,.003],PORCELAIN(),IVORY,'body',.62,9,7,
              paint=lambda p,a,t,g:grade(mix('#653455','#ebcca4',smooth(t*1.6)),.79+.21*sin(a)))
    # The muzzle is inclined toward the common combat camera. Cheeks,
    # gums and teeth use the same tangent plane as the cavern of the mouth.
    center=V((0,-.682,1.361));angle=.50
    sideaxis=V((1,0,0));up=V((0,sin(angle),cos(angle)));out=sideaxis.cross(up)
    def snout(x,z,depth):return center+x*sideaxis+z*up+depth*out
    def gum(a):
        return snout(.493*cos(a)*(.92+.064*sin(a)),.43*sin(a)+.037*cos(2*a),.027+.044*sin(a))
    def hinge(v,t):return mixbone('jaw','body',clamp((v[2]-1.299)/.217))
    n=44;v=[];f=[];cs=[];uv=[];bind=[]
    section=[(.031,-.209,'#0e0913'),(.28,-.193,'#190e25'),(.57,-.141,'#2e132e'),(.77,-.044,'#610e32'),
             (.855,.035,'#9e2957'),(.923,.094,'#dc476e'),(.982,.075,'#6f1552'),(1.021,.032,'#2f153c'),
             (1.138,.015,'#441e53'),(1.30,-.071,'#20193e'),(1.25,-.17,NIGHT),(.6,-.262,NIGHT)]
    for i,(r,h,tint) in enumerate(section):
        for j in range(n):
            a=j*TAU/n
            p=center.lerp(gum(a),r)+(h+.016*sin(13*a)*r)*out
            v.append(p);uv.append((j/n,i/len(section)))
            cs.append(grade(tint,.92+.19*cos(a*16+i*.18)))
            bind.append(hinge(p,0))
            if i:
                k=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                f.append((k,b,b+n,k+n))
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    sk.mesh('Palate, gums and cloven lip',v,f,CHITIN(),bind,cs,uv)
    for row in [1,-1]:
        parent='body' if row==1 else 'jaw'
        for j in range(-4,5):
            a=pi*.50-j*.284
            start=center.lerp(gum(a if row>0 else -a),.917)+out*.071
            small=abs(j)
            length=([.099,.122,.296,.213,.111] if row>0 else [.117,.136,.149,.185,.117])[small]
            if not j and row<0:continue
            fat=(.081 if small==2 else .061)*(.84 if row<0 else 1)
            vx=sideaxis*math.copysign(1,j)
            tangent=(-up*row-vx*(.12+small*.09)).normalized()
            pts=[start-out*.013,start+out*.051+.17*length*tangent,start+out*.087+.52*length*tangent+vx*.019,
                 start+out*.07+.82*length*tangent+vx*.017,start+out*.024+length*tangent]
            quill('Porcelain fang',pts,[fat*.68,fat,fat*.77,fat*.41,.002],PORCELAIN(),IVORY,parent,.9,9,8,normal=out,
                paint=lambda p,a,t,g:grade(mix('#bd7048','#ffefd4',smooth(t*2.48)),.87+.18*sin(a)))
    # Continuous skinning in the center line of the curling tongue.
    r=[snout(0,.024,-.107),snout(.053,.029,.003),snout(.045,-.068,.113),snout(-.083,-.23,.216),
       snout(-.152,-.406,.231),snout(-.182,-.522,.187),snout(-.14,-.573,.198)]
    tongue=lambda p,t:mixbone('tongue','tip',clamp((t-.38)/.35))
    quill('Raspberry tongue',r,[.074,.11,.12,.103,.093,.055,.006],CHITIN(),'#da287c',tongue,.626,21,14,
          normal=(0,-.53,.85),paint=lambda p,a,t,g:grade(mix('#5e163b','#cd3c78',.16+.70*t),1+.15*sin(a)-.34*gauss(cos(a),0,.114)))
    watching_eye((0,-.515,1.988),.355,.262,angle=.524)
    for sign,side in [(1,'L'),(-1,'R')]:
        pinion(sign,True,'fore'+side)
        pinion(sign,False,'hind'+side)
        def pts(*items):return [(x*sign,y,z) for x,y,z in items]
        # Down along the chin and ivory ruff at the joint of each wing.
        for k in range(9):
            a=k*.31+.19
            base=V((.624*sin(a)*sign,-.189+.044*cos(a),1.533+.62*cos(a)))
            tip=base+V((sign*(.213*sin(a)+.087),-.15,-.225+.38*cos(a)))
            tip.x+=sign*.056*sin(a*8);tip.z+=.057*sin(a*9)
            quill('Cream ruff',[base+V((0,-.107,.026)),base.lerp(tip,.294)-V((0,.173,0)),base.lerp(tip,.71)+V((.04*sign,-.162,.053)),tip],
                   [.086,.153,.09,.004],PORCELAIN(),IVORY,'body',.78,10,8,
                   paint=lambda p,a,t,g:grade(mix('#613551','#ecc098',smooth(t*1.35)),.9+.22*sin(a)))
        for k in range(6):
            a=k*.32+.16
            start=snout(.535*sin(a)*sign,-.46*cos(a),-.022)
            tip=start+V((.085*sign+.035*sign*cos(4*a),-.002,-.191-.085*cos(a)))
            quill('Ruffle',[start-out*.04,start+out*.025,tip],[.04,.102,.004],CHITIN(),'#64376e','jaw',.68,8,7)
        quill('Silken brow',pts((.011,-.439,2.193),(.167,-.478,2.153),(.387,-.496,1.988),
              (.512,-.471,1.898),(.591,-.433,1.925)),[.035,.066,.066,.035,.003],CHITIN(),BLUE,'body',steps=13,n=8)
        twig='frond'+side
        quill('Feeler',pts((.202,-.093,2.073),(.285,-.103,2.281),(.523,-.079,2.502),(.6,-.059,2.725),(.559,-.104,2.83)),
               [.047,.071,.079,.039,.002],CHITIN(),'#58265f',twig,steps=14,n=9)
        for k in range(6):
            a=k/5
            stalk=V((sign*(.247+.339*sin(a*1.353)), -.122,2.274+.414*a))
            quill('Plum plume',[stalk,stalk+V((-.045*sign,-.039,.086)),stalk+V((-.077*sign,-.015,.183-.044*a))],
                  [.031,.058-.026*a,.002],SILK(),mix('#b83887','#875cc7',a),twig,.62,8,6)
        hand='claw'+side
        quill('Grasping foreleg',pts((.521,-.13,1.495),(.748,-.386,1.489),(.79,-.591,1.591),(.767,-.775,1.612)),
          [.092,.073,.112,.067],CHITIN(),BLUE,hand,steps=13,n=9)
        for j in range(3):
            x=.631+.098*j;z=1.658-.054*j
            quill('Little pincers',pts((.726,-.665,1.57),(x,-.74,z),(x+.021,-.818,z-.035),(x-.01,-.852,z-.149)),
             [.035,.069,.054,.001],PORCELAIN(),IVORY,hand,.93,8,7)
    return rig

def midnight_mantle(sign,side):
    # Faulds are hollow gilded ridges, split around the breast crystal.
    p='body'
    def width(points):
        return [(x*sign,y,z) for x,y,z in points]
    origin=V((0,0,1.789))
    for step,(x,z,r) in enumerate([(.166,1.327,.62),(.253,1.545,.79),(.315,1.788,.92),(.38,2.047,1)]):
        pts=[(-.223,-.373,-.091),(-.169,-.396,.109),(.030,-.31,.209),(.279,-.183,.337),(.233,-.217,.013),
             (.31,-.197,-.20),(.067,-.322,-.142),(-.128,-.45,-.327)]
        row=width([(x+a*r,y*r-.071,z+c*r) for a,y,c in pts])
        relief('Vesper rib',row,.073,CHITIN(),['#544885','#232445','#73629e','#d5a572',NIGHT],p,(sign*.43,-1,.07))
        quill('Graven trim',[row[-3],row[-2],row[-1]], [.007,.019,.003],METAL(),GOLD,p,steps=7,n=5)
        if step==2:
            north_star('Northern hours',(sign*.372,-.479,1.813),.06,.081,p)
    # Shoulder armor is a curved surface under a curled moonstone shell.
    pauldron='shoulder'+side
    pivot=V((.83*sign,0,2.041))
    core=width([(.505,-.015,1.837),(.701,-.025,2.239),(.934,-.009,2.386),(1.174,0,2.24),
                (1.374,.018,1.976),(1.413,-.046,1.676),(1.212,-.101,1.785),(.916,-.144,1.69),(.764,-.146,1.773)])
    relief('Vault beneath the crescent',core,.317,CHITIN(),['#3a3263','#443877',GOLD,'#7c567b',NIGHT],pauldron,
           (sign*.094,-.971,.136),rings=[(.084,1),(.416,.949),(.786,.72),(.947,.409),(1,.13),(.879,-.40),(.4,-.775)])
    cap=width([(.561,-.13,2.118),(.633,-.092,2.377),(.811,-.042,2.49),(1.164,-.015,2.373),
               (1.375,-.064,2.146),(1.432,-.152,1.68),(1.294,-.264,1.89),(1.138,-.333,2.006),
               (.926,-.412,1.986),(.804,-.417,2.11),(.723,-.371,2.067),(.704,-.373,1.94)])
    normal=V((sign*.237,-.91,.344)).normalized()
    tympanum=relief('High moonstone',cap,.226,PORCELAIN(),['#f5e7e7','#cac6da','#ded4d8',GOLD,'#975a36','#594377'],pauldron,
         normal,rings=[(.085,1),(.366,.957),(.766,.728),(.954,.36),(1,.096),(.915,-.421)],center=(sign*.934,-.279,2.224))
    outer=width([(.626,-.22,2.357),(.748,-.159,2.451),(.923,-.128,2.49),(1.19,-.099,2.356),
                 (1.373,-.114,2.113),(1.43,-.161,1.677)])
    quill('Gold welt',outer,[.009,.034,.029,.017,.022,.002],METAL(),GILT,pauldron,n=7,steps=19)
    quill('Crescent rim',[q for q in cap[5:10]],
          [.002,.013,.025,.025,.008],METAL(),GILT,pauldron,steps=11,n=7)
    scallop=width([(.783,-.417,1.938),(.87,-.452,2.001),(1.118,-.397,1.976),(1.248,-.325,1.857),
       (1.18,-.253,1.739),(1.113,-.262,1.59),(1,-.267,1.707),(.852,-.318,1.775)])
    relief('Twilight cartouche',scallop,.145,CHITIN(),['#47418b','#352661','#eab278','#6a4a76',NIGHT],pauldron,normal)
    north_star('Armorial star',(sign*1.032,-.549,1.869),.112,.172,pauldron,GILT,sign*.19,normal)
    jewel('Gem pin',(.799*sign,-.526,2.109),.095,.15,pauldron,color=MAGENTA,axis=normal)
    # Map cracks onto the actual curved shell. Break the seam into two
    # branches, healed with narrow gilt solder after the final sundering.
    tree=rk.surface_tree(tympanum)
    for points in [[(.812,2.149),(.921,2.23),(.966,2.216),(1.016,2.251),(1,2.309),(1.09,2.392)],
                   [(.964,2.221),(.945,2.161),(1.032,2.095),(1.068,2.022)],
                   [(1.012,2.249),(1.176,2.24),(1.245,2.288)]]:
        curve=[]
        for x,z in points:
            v=V((sign*x,-1.3,z))
            point,n,idx,d=tree.ray_cast(v,V((0,1,0)))
            if point is not None:curve.append(point+normal*.006)
        if len(curve)>2:
            quill('Kintsugi',curve,[.003]+[.009]*(len(curve)-2)+[.002],METAL(),GOLD,pauldron,n=5,steps=len(curve)*2)
    for i in range(3):
        n=1-i*.13
        row=width([(.825,.05+.033*i,2.444-.084*i),(.921,.236+i*.044,2.458-.026*i),
                   (1.204,.297+.1*i,2.194-.152*i),(1.30,.227+.104*i,1.87-.156*i),
                   (1.087,.252+.103*i,1.947-.141*i),(.831,.139+i*.081,1.78-.178*i),(.64,.15+.11*i,2.148-.118*i)])
        relief('Falling moon',row,.138,CHITIN(),['#534179','#372a63','#7467a6',GOLD,NIGHT],pauldron,
              (sign*.247,.9,.255))
    # Inner pinion coils toward the collar, clear of the pupil.
    quill('Turned porcelain',width([(.751,-.042,2.379),(.637,-.14,2.311),(.573,-.351,2.117),
          (.647,-.429,1.928),(.736,-.362,1.811)]),[.021,.12,.089,.057,.001],PORCELAIN(),IVORY,pauldron,steps=17,n=9)
    rk.shard('Lunar fragment',(sign*.66,-.013,1.414),(sign*.736,-.021,1.59),.066,.06,pauldron,hue='#8666c9',seed=3)

def moon_hand(sign,side):
    limb='wrist'+side;hand='palm'+side
    def pts(row):return [(sign*x,y,z) for x,y,z in row]
    forearm=pts([(.928,.017,1.339),(1.014,-.074,1.261),(1.055,-.188,1.113),(1.109,-.286,.964),
                 (1.137,-.391,.862),(1.108,-.45,.796)])
    quill('Severed forearm',forearm,[.132,.225,.208,.17,.143,.102],CHITIN(),BLUE,limb,.99,18,13)
    for j,(x,y,z,r) in enumerate([(.977,-.04,1.295,.208),(1.093,-.241,1.032,.192)]):
        points=pts([(x-.127,y,z+.07),(x-.074,y-.018,z+.032),(x,y-.032,z),(x+.032,y-.053,z-.05)])
        quill('Cuff ring',points,[r*.774,r,r*.91,r*.69],METAL(),GOLD,limb,.91,6,14,
              paint=lambda p,a,t,g:grade(mix('#593241',GILT,gauss(t,.42,.25)),.90+.15*sin(a)))
    for j in range(3):
        base=V((1.071*sign,-.327-.113*j,1.247-.147*j))
        cap=pts([(-.2,.037,.071),(-.04,-.063,.103),(.159,-.029,.091),(.214,.042,-.173),(.134,-.035,-.13),
                   (.056,-.09,-.223),(-.168,.027,-.116)])
        row=[base+V(v) for v in cap]
        relief('Split cuff',row,.108,PORCELAIN() if j==1 else CHITIN(),
               [IVORY,'#d3bfd1',GILT,GOLD,NIGHT] if j==1 else ['#665398',BLUE,GILT,GOLD,NIGHT],limb)
    jewel('Cuff jewel',(1.044*sign,-.524,1.21),.053,.091,limb)
    base=pts([(1.105,-.404,.943),(1.133,-.491,.74),(1.054,-.58,.617),(1.087,-.622,.571)])
    quill('Palm',base,[.104,.205,.184,.132],CHITIN(),NIGHT,hand,.651,11,11)
    for j in range(4):
        thumb=j==3;key='claw'+side+str(j)
        if thumb:
            rail=pts([(.995,-.542,.753),(.847,-.579,.758),(.763,-.682,.69),(.758,-.796,.648),(.789,-.859,.61)])
            tip=pts([(.852,-.91,.588),(.959,-.989,.523)])
        else:
            q=j-1;cx=1.079+.123*q;z=.628+.035*abs(q)
            rail=pts([(cx,-.595,z+.126),(cx+.037*q,-.683,z),(cx+.082*q,-.704,z-.103),(cx+.095*q-.013,-.685,z-.214),
                      (cx+.106*q-.047,-.717,z-.283)])
            tip=pts([(cx+.193*q-.162,-.819,z-.42),(cx+.204*q-.239,-.922,z-.452)])
        quill('Finger phalanges',rail,[.051,.08,.067,.061,.058],CHITIN(),BLUE,key,.91,13,7)
        for i in [1,3]:
            a=V(rail[i]);up=V(rail[i-1]).lerp(a,.7);last=a.lerp(V(rail[i+1]),.37)
            quill('Knuckle ring',[up,a,last],[.063,.086 if i==1 else .075,.056],METAL(),GOLD,key,.969,4,8)
        quill('Sickle nail',rail[-2:]+tip,[.046,.065,.036,.001],PORCELAIN(),IVORY,key,.79,10,7)
    for i in range(2):
        x=1.073+(.13*i-.063);z=.784+.029*i
        quill('Vambrace rail',pts([(x,-.583,z+.141),(x+.077,-.639,z+.107),(x+.075,-.679,z-.109)]),
              [.005,.041,.009],METAL(),GOLD,hand,steps=7,n=6)

def unmade():
    bones=dict(root=bone((0,0,0)),body=bone((0,0,1.88),'root'),head=bone((0,0,2.29),'body'),
               eye=bone((0,-.386,2.611),'head'),aureole=bone((0,0,3.649),'root'),
               wake=bone((0,0,1.086),'root'),tip=bone((0,0,.716),'wake'),heart=bone((0,-.524,1.94),'body'))
    for sign,side in [(1,'L'),(-1,'R')]:
        bones['shoulder'+side]=bone((.753*sign,0,2.146),'root')
        bones['wrist'+side]=bone((.988*sign,0,1.322),'root')
        bones['palm'+side]=bone((1.119*sign,-.399,.874),'wrist'+side)
        for i in range(4):
            bones['claw'+side+str(i)]=bone(((1.079+.124*(i-1))*sign,-.632,.639) if i!=3 else (.955*sign,-.508,.732),'palm'+side)
    rig=sk.make_rig('unmade',bones)
    loft('Unfastened cuirass',[(1.09,0,.042,.035,.035),(1.357,0,.056,.258,.268),(1.72,0,.016,.41,.405),
        (2.036,0,.078,.564,.394),(2.286,0,.039,.374,.264),(2.482,0,.043,.113,.149)],
        CHITIN(),NIGHT,'body',n=26,m=22,relief=.026)
    for i in range(4):
        z=1.484+.214*i;w=.238+.067*i
        # Layered dorsal tassets leave a glint in the silhouette on retreat.
        relief('Dorsal quillons',[(0,.268,z+.143),(w,.26,z+.165),(w*.847,.263,z-.042),
              (0,.377,z-.354),(-w*.847,.263,z-.042),(-w,.26,z+.165)],.219,CHITIN(),
              ['#504077',BLUE,'#976581',GOLD,NIGHT],'body',(0,1,.20))
    for j in range(4):
        r=.953-.124*j;z=1.017-j*.218
        a=V((.044*sin(j*2),-.147,z));key='wake' if j<2 else 'tip'
        p=[a+V((x,y,h))*r for x,y,h in [(-.259,.041,.213),(-.12,-.098,.089),(.037,-.081,.134),
                (.282,.064,.27),(.159,-.074,.023),(-.066,-.118,-.201),(-.114,-.068,-.037)]]
        relief('Fractured time',p,.049,CHITIN(),['#715aa2','#453578','#8d6da2',GOLD,NIGHT],key)
        if j%2==0:north_star('Loose spark',a+V((-.054,-.159,.054)),.04,.072,key)
    north_star('Keel',(0,-.46,1.251),.118,.179,'body')
    for sign,side in [(1,'L'),(-1,'R')]:
        midnight_mantle(sign,side)
        moon_hand(sign,side)
        for j in range(4):
            x=.361-.044*j;z=1.13-.192*j+.12*sin(j*3+sign);key='wake' if j==0 else 'tip'
            p=V(((x+.117*sin(j+sign))*sign,.026*cos(j*5+sign),z))
            rk.shard('Loose blade',p,p+V((.109*sign,.08,.139-.022*j)),.042,.034,key,'#b467bb',j*2)
    jewel('Meridian',(0,-.574,1.911),.253,.359,'heart',MAGENTA,VIOLET(),axis=(0,-1,.192))
    # A living eye sits in layered maxillae. The horn pair grows from the
    # temples into long broken violet crystal blades framing a separate halo.
    loft('Visor lining',[(2.121,0,-.02,.035,.089),(2.258,0,-.01,.251,.233),(2.559,0,0,.448,.398),
        (2.772,0,.03,.411,.372),(3.038,0,.069,.251,.251),(3.177,0,.031,.054,.053)],CHITIN(),NIGHT,'head',n=23,m=19)
    watching_eye((0,-.40,2.641),.282,.209,angle=.48)
    for sign,side in [(1,'L'),(-1,'R')]:
        def profile(row):return [(sign*x,y,z) for x,y,z in row]
        crown=profile([(0,-.431,2.906),(.087,-.344,3.154),(.157,-.296,2.987),(.265,-.209,3.117),
            (.294,-.216,2.89),(.487,-.122,3.001),(.432,-.202,2.758),(.571,-.103,2.539),
            (.387,-.289,2.532),(.211,-.428,2.774)])
        relief('Broken coronet',crown,.102,CHITIN(),['#746598','#34325d','#9b86a3',GILT,NIGHT],'head')
        quill('Crown ridge',profile([(.023,-.453,2.904),(.217,-.417,2.862),(.346,-.342,2.744),(.529,-.198,2.611)]),
              [.011,.038,.037,.005],METAL(),GILT,'head',n=7,steps=11)
        cheek=profile([(.0,-.467,2.307),(.069,-.461,2.413),(.263,-.419,2.497),(.39,-.271,2.604),
                       (.37,-.319,2.395),(.205,-.392,2.32),(.119,-.39,2.139)])
        relief('Swept viaduct',cheek,.079,PORCELAIN(),['#aa97bf','#655782','#d4bbcc',GOLD,NIGHT],'head')
        quill('Cowl',profile([(.168,-.221,2.556),(.412,-.119,2.748),(.521,.039,2.995)]),
              [.134,.134,.002],METAL(),GOLD,'head',n=9)
        p0=(.443*sign,.018,2.679)
        rk.shard('Violet sickle',p0,(.615*sign,-.021,3.496),.123,.117,'head','#b370fd',
             seed=9,profile=[(0,.45),(.14,.93),(.34,1.14),(.53,.89),(.69,.59),(.86,.31),(1.,.008)],
             bend=(.273*sign,-.09,.043))
        rk.shard('Twin point',p0,(.794*sign,-.031,3.107),.084,.066,'head','#d28afc',seed=2,bend=(.022,-.008,.015))
        for k in range(3):
            j=.076*k
            row=profile([(.02,.292,3.113-j),(.259,.217,3.016-j),(.446,.12,2.741-j),(.272,.268,2.737-j),
                         (.339,.249,2.569-j),(.024,.407,2.647-j)])
            relief('Nape',row,.11,CHITIN(),['#55498c',BLUE,NIGHT,GOLD,NIGHT],'head',(0,1,.056))
    jewel('The hour',(0,-.352,3.076),.098,.178,'head',MAGENTA)
    dial=orbit('Kintsugi dial',(0,.039,3.649),1.035,-.276,0,.063,'aureole','#f8d6c5',64)
    for i in range(12):
        p,no=dial(TAU*i/12)
        if i==9:jewel('Broken hour',p,.16,.216,'aureole',MAGENTA,axis=no)
        else:north_star('Toll',p,.058 if i%3 else .138,.071 if i%3 else .132,'aureole',GILT,normal=no)
    return rig

def animate(rig):
    kind=rig['creature']
    # Z-up bones use local Y along the bone. A positive local Z displacement
    # projects forward towards the player. Keys include windup, hit and settle.
    def motion(f,t):
        wave=sin(TAU*t);swing=cos(TAU*t)
        loop=label in ('idle','travel')
        hit=gauss(t,.39,.132)*sin(pi*t) if label=='attack' else 0
        gather=gauss(t,.67,.23)*sin(pi*t) if label=='invocation' else 0
        turn=gauss(t,.23,.2)*sin(pi*t) if label=='stagger' else 0
        dive=gauss(t,.84,.105)*sin(pi*t) if label=='invocation' else 0
        walk=label=='travel';up=(.082 if walk else .057)*wave if loop else .015*wave
        pitch=.028*wave+.119*walk+.298*hit-.26*gather+.42*dive-.38*turn
        def key(n,rot=(0,0,0),p=(0,0,0),s=(1,1,1)):sk.pose(rig,n,rot,p,s)
        key('root',(pitch,.056*wave,.047*swing-.16*turn),
            (0,up+.23*gather-.089*turn,.231*hit+.22*dive-.27*turn))
        key('body',(-.024*swing,.065*wave,-.05*wave))
        opening=1+.25*gather+.16*hit-.22*turn
        if label=='idle':opening-=.77*gauss(t,.75,.035)
        key('eye',(0,.039*wave,0),(.035*wave,0,0),(1,opening,1))
        if kind=='rift_watcher':
            key('coronet',(.044*wave,-.17*wave+.32*gather,0),(0,.052*swing+.07*gather,0))
            key('ecliptic',(.042*wave,.10*swing+.082*gather,-.08*swing-.163*gather))
            key('meridian',(-.057*wave,-.17*swing-.29*gather,.096*swing+.13*turn))
            key('bob',(.10*wave,.17*swing,.09*wave+.21*hit))
            key('shell',(.024*swing,.052*swing,0),(0,0,0),(1+.035*wave,1,1+.035*wave))
            for sign,part in [(-1,'R'),(1,'L')]:
                key('brow'+part,(0,0,sign*(.096*swing-.28*hit+.25*gather-.25*turn)),(0,.022*swing+.037*gather,0))
        elif kind=='star_eater':
            flutter=sin((4 if walk else 2)*pi*t) if loop else wave
            key('jaw',(-.015+.383*hit-.16*gather+.151*turn+.069*wave,0,0),(0,.025*wave,-.017*wave))
            key('tongue',(.104*swing-.24*hit+.099*gather,.126*wave,.032*swing),(0,.012*wave,.062*hit-.119*turn))
            key('tip',(.224*wave+.25*hit,.09*swing,-.240*swing))
            for sign,side in [(1,'L'),(-1,'R')]:
                key('fore'+side,(.055*wave,sign*(.257*flutter+.385*gather-.49*hit),sign*(.084*wave-.218*turn)))
                key('hind'+side,(-.023*wave,sign*(.25*swing+.232*gather-.238*hit),-sign*(.069*wave+.207*hit)))
                key('claw'+side,(.147*wave+.227*gather,.147*sign*swing,-.267*sign*hit),(0,.061*swing,.083*hit))
                key('frond'+side,(.11*wave-.24*turn,sign*.064*swing,sign*(.12*wave-.24*gather)))
        elif kind=='unmade':
            key('aureole',(-.039*wave,.098*wave+.18*gather,.079*swing-.27*turn),(0,.062*wave+.086*gather,0))
            key('heart',(0,.071*wave,0),(0,.014*wave,.077*gather),(1+.17*gather,1+.14*gather,1+.11*gather))
            key('head',(-.082*swing-.38*hit,.202*wave,.046*swing),(0,.042*swing+.077*gather,.108*hit))
            key('wake',(.087*swing,.157*wave+.237*gather,.205*wave),(0,.079*swing,0))
            key('tip',(.121*wave,.256*swing,.26*swing),(0,.054*wave,0))
            for sign,side in [(1,'L'),(-1,'R')]:
                lead=hit if sign==1 else gauss(t,.551,.125)*sin(pi*t) if label=='attack' else 0
                key('shoulder'+side,(.044*swing-.18*gather,sign*.071*wave,-sign*(.109*swing+.24*gather)),
                    (sign*(.056*swing+.096*gather),.082*wave+.04*lead,.119*lead-.119*gather))
                key('wrist'+side,(.075+.16*swing+.411*lead+.164*gather,sign*(.14*wave-.913*lead),sign*(.096*wave+.12*lead)),
                   (sign*(.079*swing+.31*gather-.61*lead),.083*wave+.17*gather+.246*lead,.627*lead+.163*gather))
                key('palm'+side,(-.119*swing-.27*lead,sign*.141*swing,sign*(.169*wave+.15*gather-.332*lead)))
                for j in range(4):
                    curl=.117*sin(t*TAU+j*.531)+.816*lead-.31*gather
                    key('claw'+side+str(j),(-curl*.46,.037*wave,sign*curl*(1 if j!=3 else -1)))
    for label,frames in [('idle',list(range(0,73,6))+[51,57]),('travel',list(range(0,43,6))),
                         ('attack',[0,4,7,11,14,20,26,30]),('invocation',[0,8,14,22,26,30,34,37,42]),
                         ('stagger',[0,3,5,8,12,16,20])]:
        ge.action(rig,label,sorted(frames),motion)

def build(out):
    sk.clear()
    random.seed(29)
    bpy.context.preferences.filepaths.save_version=0
    rig=watch();animate(rig)
    rig=glutton();animate(rig)
    rig=unmade();animate(rig)
    ge.write('riftGuardians',out/'Broken-Hours.blend',out/'riftGuardians.glb',
             {'rift_watcher':(18700,10500),'star_eater':(34200,15900),'unmade':(41300,19000)})

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if len(args)!=1:raise SystemExit('Usage: constellation.py -- BUILD_DIRECTORY')
    path=Path(args[0]).resolve()
    path.mkdir(exist_ok=True,parents=True)
    build(path)
