"""Carve the Grove Elder in the original v3 gallery, preserving the three rigs.

Run in Blender on Overgrowth-Guardians.blend from before this pass.
Pass the new .blend filename after --. The resulting packed gallery remains
editable, and is the source for subsequent --native exports.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt
import random
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sculpt_kit as sk
from sculpt_kit import mix, grade, clamp, gauss, smooth

RNG = random.Random(672311)
X = -.055  # the head grows slightly off the spine
HEAD = 'head'
CHEST = 'spine'
CROWN = 'crown'


def carved(name, route, widths, depths, color, bone=HEAD, *, mat=None, steps=7,
           sides=7, normal=(0, -1, .05), cut=.10):
    """One sculpted section of a ridge, folded over at the light-facing edge."""
    def paint(p, a, t, g):
        shine = (.5 + .5 * sin(a + .5))**3
        return grade(color, .46 + .66 * shine + .14 * sin(pi*t) - .26 * g)
    return sk.path(name, route, widths, depths, mat or sk.MATTE(), color, bone,
                   steps=steps, n=sides, normal=normal, relief=cut, paint=paint)


def mask():
    # The cheekbones spread out as the wood bends toward the light. The back
    # and temples roll in tightly under the fork of the living crown.
    sk.loft('hollowed ash mask', [
        (2.53,X,-.12,.13,.125), (2.69,X,-.178,.32,.211),
        (2.87,X,-.195,.382,.252), (3.035,X,-.165,.423,.239),
        (3.154,X,-.135,.395,.242), (3.28,X,-.07,.303,.226),
        (3.43,X,-.006,.143,.177), (3.51,X-.05,.03,.066,.071)
    ], sk.BARK(), '#514036', HEAD, n=45, m=36, relief=.18,
        paint=lambda p,a,t,g: mix('#221b25','#987259',clamp(.34+.29*sin(3*a+9*t)-.4*g+.28*t)))
    for s, side in [(-1,'West'),(1,'East')]:
        def xyz(d,y,z): return (X+s*d, y, z+.01*s)
        def ridge(label, coords, w, d, color, **adapt):
            return carved(side+' '+label, [xyz(*p) for p in coords], w, d, color, **adapt)
        # Extend each eyebrow up and back as a continuation of the temple.
        ridge('bark coronet',[(.05,-.398,3.18),(.202,-.325,3.29),(.362,-.224,3.35),(.486,-.111,3.55)],
              [.025,.102,.075,.002],[.016,.095,.062,.002],'#855642',sides=9,steps=11,mat=sk.BARK())
        ridge('carved brow',[(.054,-.413,3.114),(.143,-.455,3.167),(.299,-.38,3.213),
                              (.403,-.308,3.305),(.483,-.212,3.397)],
              [.021,.076,.089,.049,.001],[.024,.074,.067,.024,.002],'#d7a972',sides=10,steps=11)
        ridge('raised brow edge',[(.052,-.461,3.101),(.172,-.511,3.142),(.273,-.461,3.168),(.393,-.334,3.245)],
              [.007,.018,.014,.002],[.013,.019,.012,.001],'#f5c586',steps=8,sides=5)
        ridge('canthus',[(.079,-.447,3.047),(.194,-.461,2.943),(.319,-.36,2.957),(.426,-.265,3.115)],
              [.012,.036,.043,.006],[.015,.036,.026,.005],'#9e7857',steps=10)
        ridge('winter cheek',[(.13,-.399,2.764),(.257,-.387,2.888),(.387,-.258,3.035),(.453,-.113,3.177)],
              [.003,.091,.071,.001],[.001,.069,.069,.001],'#c09263',sides=9,steps=10)
        ridge('cheek fissure',[(.155,-.43,2.815),(.245,-.453,2.899),(.34,-.397,2.98),(.39,-.303,3.074)],
              [.002,.009,.016,.001],[.002,.008,.012,.001],'#4a2c2b',sides=5)
        ridge('ears of the ash',[(.285,-.131,2.907),(.409,-.085,3.014),(.548,.012,3.16),(.665,.089,3.297)],
              [.082,.105,.052,.002],[.053,.075,.038,.003],'#7b5641',mat=sk.BARK(),sides=12,steps=13)
        # A beveled inset almond in four nested, slanted surfaces. Lift the
        # lower lid toward the camera while keeping the pupils fixed to bone.
        def lens(label, center, height, width, depth, mat, hues, slant=.28, ellipse=False):
            v=[]; pigment=[]; faces=[]; n=18
            def point(u,t,r):
                d = center[0]+u*width
                z = center[1]+height*t+slant*u*width
                y = -.497+.74*(d-.145)**2+.29*(d-.145)+.235*(z-3.04)+depth
                v.append(xyz(d,y-.019*(1-r*r),z))
                pigment.append(mix(hues[0],hues[1],clamp(.48-.5*t-.32*r)))
            point(0,0,0)
            for k,r in enumerate([.7,1]):
                for i in range(n):
                    a=i*2*pi/n
                    t=sin(a) if ellipse else sin(a)*(.62+.38*abs(sin(a)))
                    point(cos(a)*r, t*r, r)
                    j=1+i; h=1+(i+1)%n
                    faces.append((0,j,h) if k==0 else (j,j+n,h+n,h))
            if s<0: faces=[f[::-1] for f in faces]
            sk.mesh(side+' '+label,v,faces,mat,HEAD,pigment,closed=False)
        lens('blackened eye socket',(.205,3.047),.117,.195,.03,sk.MATTE(),('#180f1b','#442327'))
        lens('emerald sclera',(.197,3.044),.079,.14,-.008,sk.GLOSS(),('#9bd556','#effa83'))
        lens('amber iris',(.178,3.042),.071,.066,-.017,sk.GLOSS(),('#ff8d24','#fff795'),0,True)
        lens('old pupil',(.172,3.047),.053,.031,-.022,sk.MATTE(),('#19201a','#33251d'),0,True)
        lens('lantern catchlight',(.159,3.071),.026,.024,-.029,sk.GLINT(),('#fffad8','#ffffff'),0,True)
        ridge('fork of the brow',[(.042,-.438,3.164),(.104,-.371,3.316),(.105,-.268,3.421),(.25,-.174,3.58)],
              [.005,.055,.053,.002],[.005,.045,.056,.002],'#ae8358')
        # Split beard. The long silver planes wrap over darker receding roots.
        for j in range(5):
            d=.039+j*.068; z=2.872-.028*abs(j-2)
            h=[.586,.51,.474,.448,.382][j]+.047*sin(5*j+1.7*s)
            y=-.498+.84*d*d
            ridge('torn silver heartwood '+str(j),[(d,y,z),(d+.018,y-.05,z-.103),
                  (d+.034,y-.017,z-.52*h),(d-.014,y+.022,z-.82*h),
                  (d-.05+.046*sin(j),y+.037+.048*cos(j),z-h)],
                  [.034,.081,.073,.041,.001],[.047,.073,.06,.036,.002],
                  ['#e6cca2','#d3ae84','#c5a47a','#a2845d','#7a5d46'][j],steps=11,sides=8)
            if j in (0,2,3):
                ridge('beard grain '+str(j),[(d,y-.11,z-.07),(d+.04,y-.096,z-.34*h),
                      (d+.018,y-.074,z-.655*h),(d-.018,y-.015,z-.84*h)],
                      [.003,.012,.014,.001],[.003,.013,.011,.001],'#6f4a3c',steps=8,sides=5)
        ridge('split moustache',[(.018,-.512,2.895),(.121,-.57,2.873),(.219,-.538,2.795),
                                 (.312,-.443,2.791),(.411,-.397,2.831)],
              [.019,.06,.064,.035,.001],[.027,.069,.049,.035,.001],'#f3d8a8',sides=9,steps=12)
    carved('heartwood nose',[(X,-.337,3.328),(X,-.447,3.164),(X+.006,-.528,3.006),
                            (X-.006,-.556,2.901),(X,-.493,2.869)],
           [.019,.046,.063,.094,.018],[.02,.053,.069,.063,.023],'#ca9d67',steps=12,sides=10)
    carved('old oath',[(X-.115,-.563,2.748),(X,-.601,2.784),(X+.112,-.557,2.752)],
           [.004,.021,.002],[.004,.012,.001],'#33222a',steps=8,sides=6)
    carved('gold forehead seam',[(X,-.397,3.263),(X-.026,-.342,3.356),(X,-.24,3.423),(X+.026,-.139,3.51)],
           [.012,.027,.021,.003],[.007,.018,.018,.001],'#ffcb65',mat=sk.GLOSS(),steps=8,sides=6)


def lantern(heart):
    # The same brass acorn and blackened ribs that guard the trailhead, seated
    # within the split of the sternum. The whole socket follows the spine.
    sk.loft('burned hollow',[(1.372,0,-.29,.02,.02),(1.59,0,-.337,.217,.135),
            (1.936,0,-.34,.32,.193),(2.155,0,-.328,.255,.14),(2.344,0,-.268,.052,.03)],
            sk.MATTE(),'#211827',CHEST,n=17,m=11,relief=.087)
    sk.loft('honey glass',[(1.544,0,-.441,.008,.03),(1.66,0,-.503,.105,.11),
            (1.839,0,-.505,.161,.13),(1.941,0,-.499,.169,.153),(2.015,0,-.48,.149,.136)],
            heart,'#ff9d28',CHEST,n=23,m=29,relief=.012,
            paint=lambda p,a,t,g: mix('#f44b12','#fff8a4',gauss(t,.57,.42)*(.81+.18*sin(a*6))))
    sk.loft('ribbed acorn cup',[(1.954,0,-.51,.181,.156),(2.013,0,-.503,.196,.162),
            (2.095,0,-.47,.143,.138),(2.164,0,-.427,.036,.03)],sk.GLOSS(),'#9b5929',CHEST,
            n=18,m=7,relief=.142,paint=lambda p,a,t,g:mix('#632d22','#e5a647',clamp(1.3*t-.34*g)))
    for j in (-2,-1,0,1,2):
        a=j*.57
        carved('hammered cap scale '+str(j),[(sin(a)*rx,y-cos(a)*ry,z) for rx,y,ry,z in [
            (.04,-.458,.038,2.151),(.139,-.49,.145,2.102),(.186,-.508,.171,2.045),(.179,-.51,.165,1.964)]],
            [.01,.048,.053,.001],[.011,.016,.029,.002],'#d29752',CHEST,mat=sk.GLOSS(),sides=6,steps=6,
            normal=(sin(a),-cos(a),.01))
    for s in [-1,1]:
        carved('bent stem collar '+str(s),[(s*.012,-.343,1.302),(s*.153,-.463,1.576),
              (s*.283,-.472,1.925),(s*.244,-.421,2.138),(s*.387,-.312,2.379)],
              [.017,.049,.066,.044,.002],[.009,.051,.052,.041,.002],'#854228',CHEST,steps=11,sides=8)
        carved('gilded lantern rib '+str(s),[(s*.012,-.493,1.535),(s*.073,-.603,1.698),
              (s*.089,-.63,1.853),(s*.112,-.621,2.011)],
              [.006,.014,.011,.022],[.008,.013,.012,.019],'#6c351d',CHEST,steps=7,sides=6)
        carved('carved yoke '+str(s),[(s*.005,-.461,2.124),(s*.136,-.491,2.196),
              (s*.427,-.355,2.338),(s*.584,-.209,2.564)],
              [.012,.042,.075,.001],[.008,.061,.052,.002],'#a46437',CHEST,steps=8,sides=7)
    sk.ellipsoid('brass terminal',(0,-.499,1.541),(.043,.053,.062),sk.GLOSS(),'#db9356',CHEST,n=8,m=6)


def wrist(s,k):
    # Cast inward onto all surfaces bound to this elbow. The band must close
    # behind the arm, pick up the raised stone and taper into the deep clefts.
    from mathutils.bvhtree import BVHTree
    points=[];faces=[]
    for ob in sk.RIG.children_recursive:
        if ob.type!='MESH' or not ob.vertex_groups.get('elder_grove_fore'+k):continue
        start=len(points)
        points.extend(v.co.copy() for v in ob.data.vertices)
        ob.data.calc_loop_triangles()
        faces.extend(tuple(start+i for i in t.vertices) for t in ob.data.loop_triangles)
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    n=20
    section=[(-.038,-.029,'#422521'),(-.034,.017,'#743821'),(-.019,.026,'#cc8042'),
             (.008,.027,'#95512c'),(.023,.032,'#ebbb71'),(.03,-.027,'#60331c')]
    for j in range(2):
        center=Vector((s*[1.12,1.048][j],[-.214,-.092][j],[1.407,1.818][j]))
        verts=[];colors=[];faces=[]
        for i in range(n):
            a=i*2*pi/n
            axis=Vector((s*sin(a),-cos(a),0))
            origin=center+Vector((0,0,.038*sin(a+.5*j)))
            surface=tree.ray_cast(origin+.6*axis,-axis,.6)[0]
            assert surface is not None,(k,j,i)
            for dz,dr,pigment in section:
                verts.append(surface+dr*axis+Vector((0,0,dz)))
                colors.append(grade(pigment,.82+.15*sin(3*a)+.19*cos(a)))
            for h in range(len(section)):
                p=len(section)*i
                q=len(section)*((i+1)%n)
                r=(h+1)%len(section)
                faces.append((p+h,p+r,q+r,q+h))
        sk.mesh('weathered splint band '+k+str(j),verts,faces,sk.GLOSS(),'fore'+k,colors)


def bound_wood():
    for s,k in [(-1,'L'),(1,'R')]:
        wrist(s,k)
        carved('grain of the shoulder '+k,[(s*.515,-.154,2.48),(s*.69,-.217,2.46),
              (s*.823,-.206,2.356),(s*.977,-.192,2.176)],
              [.012,.053,.051,.003],[.02,.037,.026,.002],'#a77d51','arm'+k,steps=9,sides=6)
        # A mossy rope of heartwood winds around the branching spine, with
        # light-catching scars along its ridges when the owner turns away.
        carved('shoulder root '+k,[(s*.50,.174,2.52),(s*.352,.346,2.42),
               (s*.127,.418,2.131),(s*.075,.424,1.844),(s*.226,.353,1.496)],
               [.01,.12,.088,.073,.005],[.033,.064,.073,.036,.007],
               '#846346',CHEST,steps=11,sides=6,normal=(0,1,0))
        carved('fork of the ash '+k,[(s*.163,-.077,3.221),(s*.39,-.104,3.426),
               (s*.68,-.041,3.551),(s*.854,.064,3.54),(s*1.132,.112,3.69)],
               [.027,.063,.044,.033,.001],[.034,.052,.041,.027,.001],
               '#92684c',CROWN,steps=12,sides=7)
    # Roots rise from the left collar, dip through the bough, then pull a
    # single torn streamer down under the shaded shoulder of the canopy.
    carved('gateway knot',[(-.708,.105,3.54),(-.762,-.059,3.464),
           (-.776,-.095,3.365),(-.747,-.075,3.297),(-.778,.091,3.211)],
           [.015,.046,.06,.048,.024],[.022,.04,.048,.039,.001],
           '#995335',CROWN,steps=10,sides=7)
    for j in range(2):
        d=.04*j
        carved('worn red silk '+str(j),[(-.76+d,-.04,3.353),(-.807+d,-.057,3.203),
               (-.847-d,-.126,3.038),(-.903+d,-.256,2.936),(-.938+d,-.279,2.824-.092*j)],
               [.013,.044,.055,.032,.002],[.006,.018,.022,.016,.001],
               ['#be2826','#7b1626'][j],CROWN,steps=11,sides=5,normal=(.35,-1,.07))


def pigmented(o):
    # Wet indigo hollows alternate with long red-brown ridges. Preserve the
    # existing grain, lichen, cuticle, shelf fungi and fitted skin weights.
    m=o.data.materials[0]
    attr=o.data.color_attributes.get('Pigment')
    if not attr or m not in (sk.BARK(),sk.MOSS(),sk.STONE()):return
    label=o.name
    is_arm=any(q in label for q in ('arm','shoulder','palm','finger','thumb'))
    for v in o.data.vertices:
        x,y,z=v.co
        c=tuple(attr.data[v.index].color[:3])
        lum=.21*c[0]+.72*c[1]+.07*c[2]
        t=clamp((lum-.028)/.24)
        if m==sk.BARK():
            # Follow the twist of the trunk, and the main knuckle ridges.
            edge=gauss(x,.12*sin(z*3),.46)*gauss(z,1.84,.64)*smooth((-y-.11)/.21)
            vein=.5+.5*sin(x*21+3.4*sin(z*2.43)+y*9)
            cold=.78*gauss(z,.18,.75)+.59*gauss(z,3.56,.57)+.19*vein
            ink=mix('#2e1a26','#182136',clamp(cold))
            dry=mix('#ab7046','#617479',clamp(cold))
            rgb=mix(ink,dry,clamp(.68*t+.25*vein))
            if is_arm:rgb=mix(rgb,mix('#321e26','#ba8256',t),.31)
            if 'shell' in label or 'knuckle' in label:rgb=mix(rgb,mix('#462729','#c78d59',t),.42)
            rgb=mix(rgb,mix('#723027','#e77d31',t),edge*.72)
            rgb=mix(rgb,c,.084)
        elif m==sk.STONE():rgb=mix('#192e3b','#46776a',t)
        else:rgb=mix('#15282c','#699463',t)
        attr.data[v.index].color=(*rgb,1)
    o.data.update()


def stretch(o, i):
    # Open a crescent of sky between the forks. Pull the low, frontmost fork
    # away from the eyes so the cheek outline reads from both travel angles.
    shift=[(-.061,-.057,-.122),(-.23,-.094,-.106),(-.233,.019,.071),(-.017,.107,.026),
           (.149,.129,.004),(.164,.154,-.071),(.142,.083,.039),(.132,.238,.557)][i]
    for v in o.data.vertices:
        x,y,z=v.co
        progress=smooth((abs(x)+.61*(z-3.2)-.31)/.76)
        v.co+=Vector(shift)*progress
    o.data.update()


def canopy(tips, box):
    # Each spray grows out of an actual sculpted twig. Main leaves spread
    # around a longitudinal fold. Smaller secondary blades occupy their gaps.
    # Index pairs survive alternation into the distance mesh without erasing
    # entire branches or the bright outer strip of the canopy.
    outline=[(0,0),(-.47,.23),(-1,.24),(-.62,.395),(-.92,.688),(-.33,.581),
             (0,1),(.27,.606),(.91,.76),(.631,.426),(.95,.257),(.407,.243),(0,.413)]
    colors=[('#401e39','#ae372e','#ef833a'),('#622238','#d33021','#ff9a3b'),
            ('#54202c','#cc3322','#ff982e'),('#6c2229','#e35721','#ffb84c'),
            ('#49172e','#b72c21','#f98731'),('#4f1731','#db4222','#ffa344'),
            ('#4d2236','#c04427','#f58033'),('#381d33','#ab3227','#ec662e')]
    verts=[];faces=[];uv=[];pigment=[]
    for i,anchors in enumerate(tips):
        s=-1 if i<4 else 1
        for k,p in enumerate(anchors):
            dark,mid,light=colors[i]
            # Apex, two angled shelves of leaves, and the trailing skirt.
            for j in range(40):
                tier=(j//2)%4
                a=(j//8)*pi*.4+.53*tier+.43*k+.82*i+RNG.uniform(-.3,.3)+.19*(j%2)
                tilt=[.841,.289,-.105,-.534][tier]+RNG.uniform(-.169,.169)
                outward=Vector((cos(a)+.325*s,sin(a),0)).normalized()
                u=Vector((-outward.y,outward.x,0))
                along=outward*cos(tilt)+Vector((0,0,sin(tilt)))
                normal=along.cross(u)
                roll=RNG.uniform(-.55,.55)
                width=u*cos(roll)+normal*sin(roll)
                normal=along.cross(width)
                length=RNG.uniform(.257,.385)*(1 if j%2==0 else .72)
                half=length*RNG.uniform(.32,.49)
                # Base overlaps the inner leaves on this twig. Crowns have
                # stronger lift toward the back and a longer outer flourish.
                base=p+outward*RNG.uniform(.006,.092)
                base+=Vector((s*.043,.018,(.051-tier*.027)+RNG.uniform(-.024,.044)))
                if j%2:base+=along*.106
                shade=RNG.uniform(-.051,.045)+.04*cos(k*3+i)
                off=len(verts)
                for h,(w,v) in enumerate(outline):
                    curl=((1-abs(w))*.052-.13*v*v+.085*sin(pi*v)+(.043 if h==12 else 0))
                    pt=base+width*(w*half)+along*(v*length)+normal*(curl*length)
                    verts.append(pt)
                    lightness=clamp(.33+shade+.365*v-.142*tier+.071*w+.068*(h==12)+.15*(j%2))
                    c=mix(dark,mid,lightness*2) if lightness<.5 else mix(mid,light,(lightness-.5)*2)
                    pigment.append(c)
                    uv.append((.45+.19*w,.149+.722*v))
                for h in range(12):faces.append((off+12,off+(h+1)%12,off+h))
    lo,hi=box
    for axis in range(3):
        # Preserve the original root-space bounds which drive height, contact
        # and cast-shadow scale. Only adjust foliage near an extremum.
        low=min(p[axis] for p in verts);high=max(p[axis] for p in verts)
        for p in verts:
            if axis!=2:
                p[axis]+=(lo[axis]-low)*smooth((low+.49-p[axis])/.49)
            p[axis]+=(hi[axis]-high)*smooth((p[axis]-high+.437)/.437)
    leaf=sk.mesh('dense living canopy • sunset maple',verts,faces,sk.MOSS(),CROWN,pigment,uv,closed=False)
    leaf['folded_blade_size']=13


def sculpt():
    rig=next(o for o in bpy.data.objects if o.type=='ARMATURE' and o.get('creature')=='elder_grove')
    assert rig.get('guardian_finish_version')==3 and not rig.get('heartwood')
    sk.RIG=rig;sk.PREFIX=rig['creature'];sk.COL=rig.users_collection[0];sk.PARTS=[]
    for mat in bpy.data.materials:
        if mat.node_tree:sk.MATS.setdefault(mat.name,mat)
    tips=[[None]*4 for _ in range(8)]
    for o in list(rig.children_recursive):
        if o.type!='MESH':continue
        name=o.name.split(' • ')[1]
        head=any(g.name=='elder_grove_head' for g in o.vertex_groups)
        if 'dense living canopy' in name:
            box=Vector(o.bound_box[0]),Vector(o.bound_box[6])
        if 'ancient luminous heartwood' in name:heart=o.data.materials[0]
        if ((head and 'temple branch' not in name)
            or any(t in name for t in ['dense living canopy','heartwood','heart scar','split heart'])):
            mesh=o.data;bpy.data.objects.remove(o,do_unlink=True)
            if not mesh.users:bpy.data.meshes.remove(mesh)
            continue
        if any(t in name for t in ['crown bough','crown shoot','crown hanging']):
            tags=name.split()[-1].split('.')
            i=int(tags[0]);stretch(o,i)
            if 'hanging' not in name:
                sides=39 if 'bough' in name else 22
                tips[i][3 if 'bough' in name else int(tags[1])]=sum((v.co for v in o.data.vertices[-sides:]),Vector())/sides
        pigmented(o)
    mask()
    lantern(heart)
    bound_wood()
    canopy(tips,box)
    rig['heartwood']=1
    for o in sk.PARTS:
        for v in o.data.vertices:
            assert abs(sum(g.weight for g in v.groups)-1)<1e-5,o.name
    print('HEARTWOOD',len(rig.children_recursive),'native parts',flush=True)


if __name__=='__main__':
    sculpt()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve()),
                                compress=True,relative_remap=False)
