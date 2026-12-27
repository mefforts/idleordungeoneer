"""Carve the Root Sentinel on the Elder's existing packed gallery."""
from math import sin, cos, pi, sqrt
from pathlib import Path
import sys
import bpy
from mathutils import Vector

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import sculpt_kit as sk
from sculpt_kit import mix,grade,clamp,gauss,smooth
from heartwood import carved

X=-.027
HEAD='head'
CROWN='crown'
CHEST='spine'


def visor():
    # A young guardian with a dark hollow under its bark hood. The whole
    # chiseled front and its wet eyes track one another in every action.
    sk.loft('hollow under the young bark',[
        (1.783,X,-.019,.104,.094),(1.891,X,-.035,.199,.154),
        (2.02,X,-.052,.247,.187),(2.146,X,-.033,.267,.18),
        (2.256,X,-.004,.219,.15),(2.381,X,.018,.093,.106),
        (2.423,X+.023,.037,.021,.039)],sk.BARK(),'#482d28',HEAD,n=53,m=40,relief=.102,
        paint=lambda p,a,t,g:mix('#201827','#714c38',clamp(.32+.24*sin(5*a+t*11)+.34*t-.38*g)))
    sk.loft('blue black mask',[(1.903,X,-.139,.082,.074),(1.966,X,-.155,.167,.095),
        (2.082,X,-.14,.231,.131),(2.188,X,-.128,.213,.102),(2.226,X,-.132,.051,.061)],
        sk.MATTE(),'#111523',HEAD,n=20,m=10,relief=.014)
    for s,k in [(-1,'L'),(1,'R')]:
        def coord(w,y,z):return (X+s*w,y,z+s*.006)
        def ridge(name,pts,w,d,base,**kwargs):
            return carved(name+' '+k,[coord(*p) for p in pts],w,d,base,**kwargs)
        # A slanted, broad oval with a luminous gold rim and green pupil.
        # Flatten the lower edge and let the upper lid cast a real shadow.
        def eye(name,w,z,r,h,depth,mat,ramp,lean=.18):
            n=17;verts=[];colors=[];faces=[]
            for ring,f in enumerate((0,.58,.84,1)):
                for i in range(n if ring else 1):
                    a=i*2*pi/n
                    u=cos(a)*f;v=sin(a)*f
                    d=w+r*u
                    zz=z+h*v*(1-.16*abs(u))+lean*u*r
                    yy=-.293+.227*(d-.117)+1.42*(d-.084)**2+.19*(zz-2.069)
                    verts.append(coord(d,yy-.014*(1-f*f)+depth,zz))
                    colors.append(mix(ramp[0],ramp[1],clamp(.5-.5*v-.19*f)))
                    if ring:
                        j=1+(ring-1)*n+i;q=1+(ring-1)*n+(i+1)%n
                        faces.append((0,j,q) if ring==1 else (j-n,j,q,q-n))
            if s<0:faces=[f[::-1] for f in faces]
            sk.mesh(k+' '+name,verts,faces,mat,HEAD,colors,closed=False)
        eye('socket ring',.122,2.063,.111,.102,.016,sk.MATTE(),('#151120','#392729'))
        eye('amber rain eye',.118,2.068,.086,.076,-.004,sk.GLOSS(),('#e37e1d','#fff268'))
        eye('gold pollen ring',.114,2.062,.061,.062,-.009,sk.GLOSS(),('#fff7af','#ffcf2d'),0)
        eye('jade pupil',.112,2.071,.045,.052,-.013,sk.GLOSS(),('#082329','#186b43'),0)
        eye('deep pupil',.105,2.079,.029,.04,-.018,sk.MATTE(),('#070e21','#141a25'),0)
        eye('cold catchlight',.09,2.096,.018,.018,-.022,sk.GLINT(),('#ffffff','#fffadc'),0)
        # Overlapping split ridges trace a bellflower shape around the visor.
        ridge('carved bark brow',[(.004,-.271,2.151),(.088,-.262,2.181),(.186,-.212,2.217),
             (.244,-.123,2.28),(.317,-.074,2.294)],
             [.011,.066,.061,.034,.001],[.018,.061,.056,.027,.002],
             '#ac7647',steps=10,sides=9)
        ridge('brow edge',[(.026,-.29,2.128),(.084,-.316,2.144),(.18,-.269,2.176),(.249,-.148,2.234)],
             [.002,.014,.017,.002],[.003,.011,.012,.001],'#ffdc84',steps=7,sides=5)
        ridge('cheek plate',[(.063,-.233,1.831),(.161,-.21,1.932),(.215,-.177,2.023),(.25,-.135,2.133)],
             [.003,.059,.038,.009],[.002,.052,.041,.004],'#cb8f55',steps=10,sides=8)
        ridge('mossy ear',[(.16,-.029,1.962),(.251,-.027,2.023),(.342,.044,2.111),(.396,.116,2.22)],
             [.024,.089,.049,.002],[.046,.055,.039,.001],'#638653',mat=sk.MOSS(),steps=15,sides=11)
        ridge('lobed temple',[(.199,-.139,2.021),(.274,-.099,2.086),(.294,-.053,2.221),(.371,.013,2.286)],
             [.021,.057,.059,.001],[.023,.04,.039,.001],'#85563a',mat=sk.BARK(),steps=17,sides=12)
        ridge('laced chin',[(.014,-.25,1.812),(.089,-.242,1.881),(.169,-.225,1.951),(.201,-.183,2.024)],
             [.003,.039,.042,.008],[.002,.037,.03,.003],'#905037',steps=8,sides=7)
        ridge('cheek fray',[(.02,-.268,1.931),(.081,-.262,1.913),(.148,-.223,1.928)],
             [.004,.014,.007],[.002,.014,.008],'#d88639',steps=5,sides=5)
        ridge('sprout of the brow',[(.001,-.232,2.176),(.075,-.222,2.276),(.139,-.141,2.343),(.179,-.075,2.47)],
             [.007,.051,.034,.001],[.009,.035,.024,.001],'#558135',steps=8,sides=7)
        ridge('leaf ridge',[(.021,-.256,2.223),(.08,-.25,2.281),(.124,-.19,2.319),(.171,-.095,2.444)],
             [.001,.01,.009,.001],[.002,.009,.006,.001],'#a7ba5c',steps=7,sides=5)
    carved('keel of the bellflower',[(X,-.067,2.475),(X-.025,-.155,2.36),(X,-.23,2.22),
           (X,-.299,2.104),(X,-.312,2.014)],
           [.002,.047,.039,.022,.002],[.002,.035,.038,.019,.002],
           '#dcab62',steps=12,sides=8)
    carved('lower mask prow',[(X,-.272,1.994),(X,-.31,1.93),(X,-.281,1.84),(X,-.209,1.773)],
           [.012,.048,.044,.004],[.017,.035,.036,.004],'#c58a53',steps=10,sides=8)
    carved('air slit',[(X-.022,-.328,1.946),(X,-.347,1.921),(X+.028,-.334,1.949)],
           [.004,.009,.003],[.006,.008,.003],'#39212b',sides=5,steps=5)


def spring(buds):
    # Small fans of shoot, open leaf and bud. The lateral stems are anchored
    # to the ends of the original forks. Favor fresh shoots on one side.
    outline=[(0,0),(-.79,.2),(-1,.49),(-.66,.724),(-.43,.817),(0,1),
             (.33,.805),(.73,.757),(.91,.41),(.67,.207),(0,.38),(0,.741)]
    # Low shadows of pine and eucalyptus sit under the pale outer leaves.
    dark=['#163934','#1d5434','#326132','#184937']
    light=['#589053','#76a83c','#8fa742','#70a454']
    v=[];p=[];faces=[]
    for k,s in [('L',-1),('R',1)]:
        for i in range(3):
            for j in range(3):
                base=buds[k,i,j]
                for l in range(3):
                    phase=(k=='R')*1.34+i*2.172+j*1.492+l*1.22
                    end=Vector((s*[.093,.038,.156][l],[-.166,-.117,-.032][l],[-.09,.114,.02][l]))
                    end+=Vector((.036*cos(phase),.049*sin(phase),.041*cos(phase*2)))
                    if i==2 and l==1:end.x*=-.62
                    if j==1 and l==0:end.y=.109
                    if k=='R' and i==0 and j==0:end.z-=.049
                    normal=Vector((s*.21,-.79,.71+.31*sin(phase))).normalized()
                    side=end.cross(normal).normalized()
                    normal=side.cross(end).normalized()
                    width=[.065,.051,.072][l]*(1+.12*sin(phase*2))
                    a=len(v)
                    for h,(w,t) in enumerate(outline):
                        point=base+end*t+side*width*w+normal*width*(.46*sin(t*pi)-.24*t*t-.26*abs(w))
                        v.append(point)
                        q=(i+l+(k=='L'))%4
                        c=mix(dark[q],light[q],clamp(.84*t+.19*w+.16*(l==1)))
                        if h>9:c=mix(c,'#c2b550',.215)
                        p.append(c)
                    for f in [(0,1,10),(1,2,10),(2,11,10),(2,3,11),(3,4,11),(4,5,11),
                              (5,6,11),(6,7,11),(7,8,11),(8,10,11),(8,9,10),(9,0,10)]:
                        faces.append(tuple(a+b for b in f))
    # Keep the old canopy extremities, on which in-game scale depends.
    for axis,lo,hi in ((0,-.9607544,.794),(1,None,.36865234),(2,None,2.9458618)):
        low=min(pt[axis] for pt in v);high=max(pt[axis] for pt in v)
        for pt in v:
            if lo is not None:pt[axis]+=(lo-low)*smooth((low+.34-pt[axis])/.34)
            pt[axis]+=(hi-high)*smooth((pt[axis]-high+.341)/.341)
    sk.mesh('spring oak folded shoots',v,faces,sk.MATTE(),CROWN,p,closed=False)
    for s,k in [(-1,'L'),(1,'R')]:
        branch=[(s*.178+X,.021,2.242),(s*.292+X,.012,2.392),
                (s*.477+X,.059,2.495),(s*.59+X,.11,2.658)]
        carved('bough highlight '+k,branch,[.023,.041,.022,.001],[.017,.034,.023,.001],
               '#ba7949',CROWN,steps=9,sides=7)


def sap():
    # A warm germinating acorn in a curled, green cradle. It will become the
    # brass lantern carried by the much older tree at the end of the route.
    sk.loft('shadow between the husks',[(1.172,0,-.203,.016,.01),
        (1.277,0,-.231,.093,.044),(1.431,0,-.24,.135,.056),
        (1.571,0,-.207,.087,.05),(1.641,0,-.186,.02,.019)],
        sk.MATTE(),'#171326',CHEST,n=14,m=8,relief=.06)
    sk.loft('sun in the seed',[(1.254,0,-.268,.003,.008),(1.337,0,-.286,.058,.047),
        (1.425,0,-.293,.082,.055),(1.511,0,-.255,.016,.023)],
        sk.GLOSS(),'#ffb639',CHEST,n=14,m=10,relief=.044,
        paint=lambda p,a,t,g:mix('#ca441b','#fff67a',gauss(t,.56,.42)*(.61+.19*cos(a*4))))
    for s,k in [(-1,'L'),(1,'R')]:
        def rib(label,pts,w,d,color,**kw):
            return carved(label+' '+k,[(s*x,y,z) for x,y,z in pts],w,d,color,CHEST,**kw)
        rib('shell of the seed',[(.001,-.221,1.172),(.067,-.285,1.312),(.111,-.263,1.445),(.19,-.193,1.536)],
            [.004,.025,.043,.001],[.008,.027,.043,.002],'#40805b',sides=7,steps=8)
        rib('split cotyledon',[(.006,-.293,1.462),(.047,-.285,1.515),(.13,-.243,1.563),(.15,-.177,1.677)],
            [.004,.045,.046,.001],[.007,.042,.026,.002],'#749536',sides=7,steps=7)
        rib('deep brass seam',[(.02,-.211,1.129),(.149,-.258,1.306),(.207,-.229,1.442),(.333,-.186,1.51)],
            [.004,.018,.029,.001],[.003,.019,.019,.001],'#d19449',sides=5,steps=7)
        rib('shrine sash',[(-.019,-.223,1.586),(.144,-.232,1.633),(.218,-.125,1.708),(.212,.041,1.743),(.125,.132,1.746),(-.018,.178,1.737)],
            [.023,.047,.067,.053,.047,.036],[.024,.04,.053,.049,.037,.022],'#80212a',sides=7,steps=10)
        rib('worn sash hem',[(.0,-.234,1.574),(.087,-.274,1.595),(.142,-.275,1.618),
            (.2,-.212,1.655),(.222,-.156,1.682)],
            [.005,.009,.012,.01,.002],[.004,.009,.009,.008,.002],'#ce6445',sides=5,steps=8)
    # Pin the woven cloth across its two overlapping folds.
    sk.ellipsoid('acorn keeper seal',(0,-.261,1.587),(.039,.018,.049),
                 sk.GLOSS(),'#cc914b',CHEST,n=8,m=5)
    for j in range(2):
        carved('ends of the oath braid '+str(j),[(.17,-.18,1.691),(.258,-.19,1.635),
               (.344,-.182-.016*j,1.569),(.42-.14*j,-.165,1.351-.045*j)],
               [.013,.057,.038,.002],[.011,.03,.03,.003],
               ['#a4292b','#5e1826'][j],CHEST,sides=6,steps=7)
    # The existing fungi grow from an old broken shoulder plate. A lifted
    # edge is visible even when the camera is above the rear of the arm.
    sk.path('lichen shelf',[(-.372,.072,1.531),(-.428,-.038,1.632),
        (-.482,-.072,1.704),(-.54,-.093,1.831)],
        [.047,.089,.049,.004],[.038,.069,.038,.004],sk.BARK(),'#715139',
        'armL',n=12,steps=11,relief=.21)
    for j in range(4):
        q=j*.047
        sk.leaf('shoulder moss curl '+str(j),(-.334-q,-.048,1.646),
                (-.441-q,-.144+j*.028,1.814-.018*j),
                .035,sk.MOSS(),['#7b9c42','#466839','#8caa4f','#45683f'][j],'armL',
                bend=(-.014,-.028,.028),normal=(0,-.91,.44),step=10,n=8,thickness=.009)
    sk.ellipsoid('pin of the oath',(.222,-.22,1.659),(.042,.024,.041),
                 sk.GLOSS(),'#ffb649',CHEST,n=8,m=5)


def bark(o):
    pigment=o.data.color_attributes.get('Pigment')
    if not pigment:return
    wood=o.data.materials[0]==sk.BARK()
    stone=o.data.materials[0]==sk.STONE()
    green=o.data.materials[0]==sk.MOSS()
    fungus='small shelf fungus' in o.name
    cap=o.data.materials[0]==sk.CAP()
    if not (wood or stone or green or fungus):return
    for v in o.data.vertices:
        x,y,z=v.co
        if fungus:
            # Lift and widen the asymmetrical shelf clustering and bring it
            # toward the front edge of the shoulder without moving the limb.
            h=smooth((z-1.584)/.23)
            v.co.x-=.151*h+.027
            v.co.y-=.203*h+.031
            v.co.z+=.068*h
        c=tuple(pigment.data[v.index].color[:3])
        t=clamp((.23*c[0]+.694*c[1]+.076*c[2]-.025)/.285)
        if wood:
            moss=clamp(.76*gauss(z,.463,.27)+.57*gauss(x,-.45,.19)*gauss(z,1.616,.23))
            vein=.5+.5*cos(18*x-3.91*sin(z*2.68)+7*y)
            shadow=mix('#251925','#172433',clamp(.84*moss+.11*sin(x*7+z*3)+.22))
            light=mix('#a0613a','#407559',moss)
            if any(w in o.name for w in ('antler','bough','root cable','shoulder','lamina','toe')):
                light=mix(light,'#ca8a50',.45)
            rgb=mix(shadow,light,clamp(.79*t+.19*vein))
            rgb=mix(c,rgb,.955)
        elif stone:rgb=mix('#143433','#447365',t)
        elif green:rgb=mix('#12362c','#8fc850',t)
        elif cap:rgb=mix('#8d241b','#ef812a',clamp(t+.18))
        else:rgb=mix('#cd9e6f','#ffe1a4',t)
        pigment.data[v.index].color=(*rgb,1)
    o.data.update()


def sculpt():
    rig=next(o for o in bpy.data.objects if o.type=='ARMATURE' and o.get('creature')=='root_sentinel')
    assert rig.get('guardian_finish_version')==3 and not rig.get('spring_watch')
    sk.PREFIX=rig['creature'];sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PARTS=[]
    for m in bpy.data.materials:
        if m.node_tree:sk.MATS.setdefault(m.name,m)
    buds={}
    for o in list(rig.children_recursive):
        if o.type!='MESH':continue
        label=o.name.split(' • ')[1]
        if 'leaf petiole' in label:
            t=label.split()[-1];key=t[0],int(t[1]),int(t[-1])
            buds[key]=sum((v.co for v in o.data.vertices[-9:]),Vector())/9
        if o.vertex_groups.get('root_sentinel_head') or any(part in label for part in
                ('heartstone','greenstone crest','heartwood hollow','living crown leaf','carved plate edge')):
            mesh=o.data
            bpy.data.objects.remove(o,do_unlink=True)
            if not mesh.users:bpy.data.meshes.remove(mesh)
            continue
        bark(o)
    assert len(buds)==18
    visor();spring(buds);sap()
    rig['spring_watch']=1
    for o in sk.PARTS:
        for v in o.data.vertices:assert abs(sum(g.weight for g in v.groups)-1)<1e-5,o.name
    print('SPRING WATCH',len(rig.children_recursive),'native parts',flush=True)


if __name__=='__main__':
    sculpt()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve()),
                                compress=True,relative_remap=False)
