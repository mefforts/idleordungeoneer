"""Restore the mask, bramble ruff and shrine harness on the mounted Warden."""
from math import cos,sin,pi
from pathlib import Path
import sys
import bpy
from mathutils import Vector

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import sculpt_kit as sk
from sculpt_kit import mix,grade,clamp,smooth,gauss
from heartwood import carved

HEAD='head'
NECK='neck'
BODY='body'


def eyes(s,k):
    # The bowl turns out toward the ear. The inner corner rides up the ridge
    # of the nose and the outer corner curves back under a swept thorn brow.
    def layer(name,d,z,width,height,depth,material,top,bottom,slant=.23,slit=False):
        n=16;v=[];colors=[];faces=[]
        for j,r in enumerate([0,.66,1]):
            for i in range(n if j else 1):
                a=i*2*pi/n
                u=r*cos(a);t=r*sin(a)
                if not slit:t*=.58+.42*abs(sin(a))
                x=d+u*width
                zz=z+t*height+u*width*slant
                y=-1.199+.474*(x-.166)+1.73*(x-.209)**2+.36*(zz-1.144)
                v.append((s*x,y+depth-.019*(1-r*r),zz))
                colors.append(mix(top,bottom,clamp(.56-.5*t-.165*r)))
                b=1+i+n*(j-1);h=1+(i+1)%n+n*(j-1)
                if j:faces.append((0,b,h) if j==1 else (b-n,b,h,h-n))
        if s<0:faces=[f[::-1] for f in faces]
        sk.mesh('Warden '+k+' '+name,v,faces,material,HEAD,colors,closed=False)
    layer('dark eye socket',.19,1.16,.14,.096,.012,sk.MATTE(),'#100e21','#341926')
    layer('honey iris',.184,1.157,.112,.061,-.009,sk.GLOSS(),'#ff701e','#ffee66')
    layer('gold ring',.167,1.152,.065,.058,-.017,sk.GLOSS(),'#ffb726','#fff691',0,True)
    layer('slit pupil',.167,1.155,.022,.049,-.024,sk.MATTE(),'#170d23','#3c1c22',0,True)
    layer('white spark',.154,1.174,.017,.017,-.03,sk.GLINT(),'#fff7ca','#fffddd',0,True)


def skull():
    # Keep the original jaw pivot, tooth rows, muzzle and two great horns.
    # The pale mask sweeps back past the eyes into shorter red lacquer fins.
    for s,k in [(-1,'L'),(1,'R')]:
        def ridge(name,points,w,d,color,**kw):
            return carved(name+' '+k,[(s*x,y,z) for x,y,z in points],w,d,color,**kw)
        eyes(s,k)
        sk.ellipsoid('deep nostril '+k,(s*.057,-1.581,.872),(.027,.013,.017),
                     sk.MATTE(),'#0d0f1d',HEAD,n=8,m=5)
        ridge('inked lid',[(.069,-1.245,1.151),(.163,-1.203,1.227),
              (.259,-1.126,1.238),(.35,-.996,1.308)],
              [.007,.023,.026,.002],[.012,.019,.026,.001],'#2d1823',steps=7,sides=6)
        ridge('raised scorched brow',[(.046,-1.24,1.172),(.118,-1.18,1.248),
              (.221,-1.098,1.293),(.338,-.972,1.349),(.362,-.846,1.427)],
              [.005,.054,.066,.032,.002],[.005,.063,.059,.03,.002],
              '#a74b2d',steps=11,sides=8,normal=(0,-.86,.54))
        ridge('ashen rim',[(.058,-1.25,1.169),(.158,-1.197,1.244),
              (.263,-1.113,1.268),(.352,-.982,1.351)],
              [.002,.021,.023,.003],[.003,.023,.022,.001],
              '#ebb779',steps=8,sides=6,normal=(0,-.71,.73))
        ridge('porcelain cheek',[(.124,-1.273,1.033),(.188,-1.166,1.026),
              (.261,-1.09,1.052),(.342,-.975,1.095),(.44,-.86,1.126)],
              [.018,.082,.072,.046,.002],[.018,.065,.063,.049,.002],
              '#c69767',steps=11,sides=8,normal=(s*.35,-.84,.28))
        ridge('cheek scar',[(.156,-1.236,1.027),(.228,-1.17,1.003),
              (.298,-1.096,1.039),(.39,-.948,1.085)],
              [.002,.018,.016,.001],[.002,.015,.014,.001],'#802221',sides=5,steps=7)
        ridge('turned ear',[(.19,-.948,1.189),(.314,-.898,1.246),
              (.414,-.731,1.323),(.485,-.629,1.46)],
              [.026,.099,.06,.001],[.026,.062,.057,.002],
              '#4f2630',mat=sk.BARK(),steps=21,sides=15,normal=(.56*s,-.88,.21))
        ridge('mottled inner ear',[(.288,-.949,1.241),(.355,-.877,1.272),
              (.421,-.765,1.343),(.477,-.644,1.452)],
              [.006,.049,.032,.002],[.012,.036,.028,.002],
              '#922f27',mat=sk.BARK(),steps=15,sides=12,normal=(.61*s,-.75,.17))
        ridge('swept muzzle rim',[(.031,-1.525,.908),(.092,-1.414,.977),
              (.125,-1.286,1.065),(.168,-1.162,1.08)],
              [.002,.042,.048,.003],[.005,.029,.035,.003],
              '#dcb17b',mat=sk.BARK(),steps=23,sides=14,normal=(s*.39,-.26,.85))
        ridge('temple prong',[(.039,-1.18,1.224),(.069,-1.07,1.34),
              (.134,-.938,1.407),(.172,-.85,1.544)],
              [.009,.041,.054,.002],[.012,.046,.047,.002],
              '#943828',mat=sk.BARK(),steps=23,sides=13,normal=(s*.29,-.36,.92))
    carved('gold star of the shrine',[(0,-1.239,1.17),(0,-1.14,1.314),(-.009,-.993,1.391),
           (.017,-.887,1.431),(.006,-.803,1.53)],
           [.004,.023,.048,.02,.001],[.005,.023,.039,.017,.002],
           '#e6ae55',mat=sk.GLOSS(),steps=10,sides=6,normal=(0,-.52,.86))


def ruff(s,k):
    # Hollow pointed scales. Outer scarlet vanes fold back like a sweeping
    # mane, small cheek plumes open up the shadow at the base of each horn.
    # The folds are actual contour changes on both edges of the blades.
    groups={
        HEAD:[
            ((.193,-1.001,1.198),(.454,-.815,1.21),.082),
            ((.189,-1.001,1.132),(.492,-.814,1.053),.074),
            ((.203,-1.01,1.071),(.432,-.819,.94),.069),
            ((.172,-.998,1.009),(.372,-.807,.799),.074),
        ],
        NECK:[
            ((.19,-.82,1.292),(.466,-.544,1.487),.129),
            ((.202,-.833,1.212),(.527,-.626,1.308),.138),
            ((.21,-.839,1.103),(.491,-.6,1.087),.125),
            ((.204,-.819,1.001),(.44,-.607,.909),.137),
            ((.213,-.778,.923),(.368,-.642,.745),.081),
        ],
        BODY:[
            ((.184,-.643,1.274),(.452,-.312,1.553),.141),
            ((.228,-.643,1.222),(.58,-.318,1.431),.128),
            ((.255,-.622,1.16),(.622,-.287,1.304),.157),
            ((.282,-.647,1.086),(.626,-.334,1.17),.131),
            ((.287,-.622,.976),(.556,-.352,.947),.122),
        ],
    }
    for bone,strokes in groups.items():
        verts=[];faces=[];pig=[];uv=[]
        for j,(start,end,width) in enumerate(strokes):
            for layer in range(2):
                p=Vector((s*start[0],start[1],start[2]))
                q=Vector((s*end[0],end[1]+.019*sin(j*3+s),end[2]+.028*sin(j*3.72+s)))
                outward=Vector((.76*s,-.59,.36)).normalized()
                v=(q-p).normalized()
                side=v.cross(outward).normalized()
                outward=side.cross(v).normalized()
                if layer:
                    p+=outward*.025+side*.049
                    q=p.lerp(q,.82)+outward*.055+side*.048
                shade={'head':'#792132','neck':'#5c1425','body':'#471d26'}[bone]
                light=['#bd4524','#d6582b','#b33423','#952331','#8d2726'][j]
                if layer:light=mix(light,'#f78332',.22)
                off=len(verts)
                for i,(t,w) in enumerate([(0,.112),(.287,.79),(.53,1),(.784,.47),(1,.009)]):
                    mid=p.lerp(q,t)+outward*width*(.63*sin(pi*t)+.24*t*t)
                    mid+=side*(.19*width*sin(t*3.7+s+j))
                    for u,h in [(-1,-.06),(0,.33),(1,.017),(0,-.24)]:
                        val=w*width*(.71 if layer else 1.)
                        verts.append(mid+val*(side*u+outward*h))
                        uv.append((.43+.19*u,t*.68+.15))
                        c=mix(shade,light,clamp(.25+.68*t+.23*h+.061*u))
                        if i==4:c=mix(c,'#f0a54a',.14 if j<2 else .02)
                        pig.append(grade(c,.55 if h<-.2 else 1.))
                    if i:
                        a=off+(i-1)*4
                        for m in range(4):
                            z=(m+1)%4
                            faces.append((a+m,a+z,a+z+4,a+m+4))
                faces.extend([(off+3,off+2,off+1,off),tuple(off+16+h for h in range(4))])
        o=sk.mesh('overlapping briar mantle '+k+' '+bone,verts,faces,sk.MOSS(),bone,pig,uv)
        o['fitted_growth']=True


def harness():
    # The shoulders carry two worn rails of a shrine yoke. Its dark leather
    # pads are sunk into the chest between the neck and front leg controls.
    for s,k in [(-1,'L'),(1,'R')]:
        def arch(name,points,w,d,color,**kw):
            return carved(name+' '+k,[(s*x,y,z) for x,y,z in points],w,d,color,BODY,**kw)
        route=[(.071,-.594,1.338),(.184,-.591,1.439),(.392,-.572,1.339),
               (.487,-.587,1.146),(.54,-.568,.982),(.467,-.563,.859)]
        arch('split yoke',route,[.018,.071,.078,.082,.063,.012],[.023,.065,.084,.06,.044,.002],
             '#622328',mat=sk.BARK(),steps=21,sides=14)
        arch('hammered rim',[(x+s*.007,y-.064,z+.019) for x,y,z in route],
             [.009,.031,.031,.034,.024,.001],[.008,.032,.032,.036,.023,.001],
             '#b0733e',steps=12,sides=7)
        for i,(x,y,z) in enumerate([(.444,-.675,1.261),(.526,-.671,1.068)]):
            sk.ellipsoid('age darkened stud '+k+str(i),(s*x,y,z),(.039,.032,.043),
                         sk.GLOSS(),'#e3ac5e',BODY,n=8,m=5)
        arch('bramble reliquary',[(.41,-.67,1.191),(.514,-.7,1.153),(.576,-.635,1.146),(.594,-.47,1.143)],
             [.009,.043,.041,.003],[.013,.049,.036,.003],'#7b3023',mat=sk.BARK(),steps=13,sides=11)
        carved('gold along the pastern '+k,[(s*.488,-.63,.604),(s*.553,-.719,.513),
               (s*.531,-.782,.412),(s*.482,-.801,.315)],
               [.004,.027,.029,.006],[.006,.025,.021,.004],
               '#c88041','shinF'+k,steps=7,sides=5)
    # One knot of frayed red warp remains bound around a broken antler.
    sk.path('red temple wrap',[(-.29,-.661,1.532),(-.342,-.697,1.601),(-.412,-.63,1.611),
            (-.4,-.524,1.593),(-.312,-.508,1.588),(-.29,-.661,1.532)],
            [.042,.054,.051,.044,.048,.041],[.034,.042,.042,.047,.048,.033],
            sk.BARK(),'#9b2922',HEAD,n=12,steps=25,normal=(0,0,1),relief=.052)
    for j in range(2):
        carved('torn knot end '+str(j),[(-.414,-.622,1.602),(-.488,-.622,1.598),
               (-.553-j*.035,-.578,1.543),(-.586-j*.069,-.477,1.391-.09*j)],
               [.01,.043,.056,.001],[.011,.028,.031,.002],
               ['#c33825','#882024'][j],steps=8,sides=6)


def color(o):
    attr=o.data.color_attributes.get('Pigment')
    if not attr:return
    label=o.name
    material=o.data.materials[0]
    bark=material==sk.BARK()
    eyes=material==sk.CHITIN()
    green=material==sk.MOSS()
    if not (bark or eyes or green):return
    z0=o.bound_box[0][2]
    z1=o.bound_box[6][2]
    for v in o.data.vertices:
        x,y,z=v.co
        c=tuple(attr.data[v.index].color[:3])
        t=clamp((.24*c[0]+.694*c[1]+.066*c[2]-.012)/.21)
        vein=.5+.5*sin(19*x+2.27*cos(y*4)+z*7)
        if bark:
            base=mix('#1c1724','#372131',.25+.18*vein)
            rgb=mix(base,'#924e39',clamp(.71*t+.17*vein))
            if 'thorn' in label or 'spur' in label:
                h=clamp((z-z0)/max(.001,z1-z0))
                # A dense charred base, exposed pale wood around the break
                # and dark amber growth bands at the leading edge.
                split=.33+.18*vein+.08*sin(x*7+y*4)
                fade=smooth((h-split+.09)/.37)
                if 'fork' in label or 'broken' in label:fade=.44+.51*h
                raw=mix('#541f26','#c04c29',t)
                worn=mix('#865437','#e8c484',.17+.71*t+.1*vein+.13*h)
                rgb=mix(raw,worn,fade)
                rgb=grade(rgb,1-.41*gauss(h,split+.037,.035))
            elif 'tail' in label:
                rgb=mix(rgb,mix('#64152a','#d5652c',t),smooth((y-1.24)/.51))
            elif 'skull' in label or 'muzzle' in label:
                bridge=.71*gauss(x,.0,.089)*gauss(y,-1.27,.291)
                grey=mix('#77523a','#e8c99d',clamp(.31+.66*t))
                rgb=mix(rgb,grey,clamp(bridge+.54*gauss(y,-1.474,.147)))
            elif 'jaw' in label or 'cheek tendon' in label:
                rgb=mix(rgb,mix('#523438','#c8865a',t),.36)
            elif 'scute' in label or 'armor' in label:
                rgb=mix(rgb,mix('#732d28','#da6933',t),.55)
            elif 'limb' in label or 'claw' in label:
                rgb=mix(rgb,mix('#19192c','#544251',t),.59*.8)
            rgb=mix(c,rgb,.954)
        elif green:
            if 'bramble' in label:
                rgb=mix('#551831','#d4512c',clamp(.26+.64*t+.12*vein))
            else:rgb=mix('#222a33','#827950',t)
        else:rgb=mix('#140f20','#332d36',t)
        attr.data[v.index].color=(*rgb,1)
    o.data.update()


def sculpt():
    rig=next(o for o in bpy.data.objects if o.type=='ARMATURE' and o.get('creature')=='bramble_warden')
    assert rig.get('guardian_finish_version')==3 and not rig.get('briar_mane')
    sk.PREFIX=rig['creature'];sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PARTS=[]
    for m in bpy.data.materials:
        if m.node_tree:sk.MATS.setdefault(m.name,m)
    for o in list(rig.children_recursive):
        if o.type!='MESH':continue
        if any(n in o.name for n in ('wardens slit amber eye','hewn pointed orbital brow',
                 'dark nostril','lower facial mask chisel','long muzzle ridge')):
            mesh=o.data
            bpy.data.objects.remove(o,do_unlink=True)
            if not mesh.users:bpy.data.meshes.remove(mesh)
            continue
        color(o)
    skull()
    ruff(-1,'L')
    ruff(1,'R')
    harness()
    rig['briar_mane']=1
    for o in sk.PARTS:
        for g in o.vertex_groups:assert g.name in rig.data.bones,g.name
        for v in o.data.vertices:assert abs(sum(g.weight for g in v.groups)-1)<1e-5,o.name
    print('BRIAR MANE',len(rig.children_recursive),'native parts',flush=True)


if __name__=='__main__':
    sculpt()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[sys.argv.index('--')+1]).resolve()),
                                compress=True,relative_remap=False)
