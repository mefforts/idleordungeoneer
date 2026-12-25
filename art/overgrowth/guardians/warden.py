"""Bramble Warden, a low predatory giant with individually articulated root
limbs, heavy jaws, asymmetric thorn armor and directional russet foliage."""
import os,sys
_helper=os.path.join(os.path.dirname(__file__),'../overgrowth');sys.path.insert(0,_helper if os.path.exists(_helper+'/sculpt_kit.py') else os.path.dirname(os.path.dirname(__file__)))
from sculpt_kit import *
import sculpt_kit as sk
from mathutils import Matrix
def build_warden():
    bones={'root':((0,0,0),(0,0,.24),None),'body':((0,.12,.88),(0,-.44,1.0),'root'),'neck':((0,-.43,1.02),(0,-.78,1.13),'body'),'head':((0,-.78,1.13),(0,-1.18,.88),'neck'),'jaw':((0,-.94,.94),(0,-1.42,.75),'head'),'tail1':((0,1.06,.82),(0,1.33,.96),'body'),'tail2':((0,1.33,.96),(.28,1.52,1.20),'tail1'),'tail3':((.28,1.52,1.20),(.35,1.72,1.53),'tail2')}
    legs={}
    for s,k in [(-1,'L'),(1,'R')]:
        a=(s*.31,-.50,1.03);b=(s*.45,-.51,.58);c=(s*.40,-.75,.19);d=(s*.43,-.97,.055)
        legs['F'+k]=[a,b,c,d]
        a=(s*.27,.79,.83);b=(s*.32,.55,.48);c=(s*.30,.88,.19);d=(s*.35,.70,.049)
        legs['B'+k]=[a,b,c,d]
        for side in ['F','B']:
            n=side+k;a,b,c,d=legs[n]
            bones['leg'+n]=(a,b,'body');bones['shin'+n]=(b,c,'leg'+n);bones['paw'+n]=(c,d,'shin'+n)
            for j in range(3):
                p=(d[0]+s*(j-1)*.087,d[1]-.035,.072);q=(p[0]+s*(j-1)*.022,p[1]-.10-(.026 if j==1 else 0),.026)
                bones['toe'+n+str(j)]=(p,q,'paw'+n)
    rig=make_rig('bramble_warden',bones)
    def bark(v,a,t,g):return grade(mix('#2d261f','#866847',.32+.34*t+.18*sin(a*3+t*13)),.72+.45*(1-g))
    # Deep scapula, powerful chest, sculpted abdomen, feline waist and hips.
    path('massive continuous predatory thorax',[(0,-.79,1.03),(0,-.59,1.02),(0,-.25,.98),(0,.13,.89),(0,.48,.82),(0,.75,.86),(0,1.04,.83)],[.19,.385,.37,.275,.236,.30,.12],[.20,.40,.356,.26,.215,.285,.125],BARK(),'#78583b','body',steps=104,n=72,normal=(0,0,1),relief=.25,paint=bark)
    for s in [-1,1]:
        path('broad modeled scapula '+str(s),[(s*.13,-.66,1.11),(s*.28,-.49,1.22),(s*.39,-.34,.98),(s*.30,-.48,.67)],[.13,.21,.185,.097],[.10,.15,.14,.070],BARK(),'#77583a','body',steps=70,n=46,normal=(s*.8,0,.6),relief=.23,paint=bark)
        path('haunch sculpted muscle volume '+str(s),[(s*.12,.44,.94),(s*.25,.71,1.0),(s*.32,.84,.78),(s*.23,.63,.47)],[.11,.176,.163,.083],[.089,.13,.121,.062],BARK(),'#715234','body',steps=64,n=42,normal=(s*.8,0,.6),relief=.26,paint=bark)
        # Curved root ribbons follow the rib cage and physically overlap.
        for j in range(4):
            y=-.56+j*.25;z=1.22-.055*j
            p=(s*.13,y,z);q=(s*.36-(.055 if j>1 else 0),y+.17,z-.30)
            leaf('heavy rib bark armor '+str(s)+'.'+str(j),p,q,.12-.012*j,BARK(),['#a58656','#79593a','#967447','#684b32'][j],'body',bend=(s*.075,.032,.043),normal=(s*.70,0,.55),lobe=1,step=37,n=22,thickness=.034)
            path('sculpted bark grain ribbon '+str(s)+'.'+str(j),[p,Vector(p).lerp(Vector(q),.30)+Vector((s*.061,-.021,.032)),Vector(p).lerp(Vector(q),.66)+Vector((s*.064,.009,.032)),q],[.030,.048,.036,.003],[.024,.037,.027,.002],BARK(),'#a17b50','body',steps=39,n=21,normal=(s*.75,0,.5),relief=.25)
        # Weathered shoulder stone seized by root fibers, not mechanical metal.
        leaf('shoulder shale armor '+str(s),(s*.15,-.55,1.37),(s*.42,-.26,.91),.13,STONE(),'#716e5f','body',bend=(s*.099,.012,.042),normal=(s*.73,-.15,.7),lobe=1,step=36,n=22,thickness=.045)
        leaf('haunch rough armor '+str(s),(s*.13,.55,1.10),(s*.34,.94,.70),.12,BARK(),'#8f6841','body',bend=(s*.071,.022,.034),normal=(s*.72,0,.6),lobe=1,step=34,n=18,thickness=.030)
    path('forward massive neck and throat',[(0,-.40,1.04),(0,-.63,1.14),(0,-.83,1.14),(0,-1.0,1.0)],[.29,.32,.28,.18],[.277,.30,.26,.16],BARK(),'#634a34',lambda v,t:mixbone('body','neck',(t-.13)/.62),steps=73,n=54,normal=(0,0,1),relief=.25,paint=bark)
    # A predatory head with deep eye sockets, differentiated skull, muzzle,
    # dark base of nose and lower jaw that opens on its own bone.
    path('angular sculpted skull muzzle',[(0,-.72,1.15),(0,-.88,1.16),(0,-1.07,1.06),(0,-1.26,.94),(0,-1.46,.90),(0,-1.57,.86)],[.16,.270,.24,.163,.105,.071],[.19,.237,.208,.126,.082,.061],BARK(),'#927351','head',steps=90,n=62,normal=(0,0,1),relief=.16,paint=bark)
    path('sweeping independent jaw',[(0,-.87,1.0),(0,-1.04,.89),(0,-1.25,.77),(0,-1.47,.79)],[.19,.19,.134,.083],[.12,.10,.073,.047],BARK(),'#644932','jaw',steps=65,n=44,normal=(0,0,1),relief=.18,paint=bark)
    path('worn mineral nose',[(0,-1.46,.886),(0,-1.54,.87),(0,-1.60,.854)],[.088,.107,.059],[.066,.064,.047],CHITIN(),'#302a24','head',steps=35,n=36,normal=(0,0,1),relief=.02)
    for s,k in [(-1,'L'),(1,'R')]:
        ellipsoid('dark nostril '+k,(s*.057,-1.579,.871),(.028,.014,.016),MATTE(),'#1a1813','head',n=20,m=12)
        # Angle the whole iris/socket assembly onto the sculpted cheek plane.
        x=s*.175;y=-1.109;z=1.145;start=len(sk.PARTS);eye('wardens slit amber eye '+k,x,y,z,.061,.031,'head','#e4a23b','#211a11')
        R=Matrix.Rotation(s*.57,3,'Z');c=Vector((x,y,z))
        for ob in sk.PARTS[start:]:
            for v in ob.data.vertices:v.co=c+R@(v.co-c)
        leaf('hewn pointed orbital brow '+k,(s*.057,-1.28,1.221),(s*.275,-.89,1.25),.070,BARK(),'#a78959','head',bend=(s*.038,-.04,.036),normal=(s*.42,-.52,1),lobe=1,step=37,n=20,thickness=.025)
        leaf('lower facial mask chisel '+k,(s*.16,-1.26,1.09),(s*.24,-.86,.87),.083,BARK(),'#83613c','head',bend=(s*.046,-.024,.026),normal=(s*.86,-.44,.15),lobe=1,step=35,n=17,thickness=.031)
        leaf('long muzzle ridge '+k,(s*.11,-1.16,1.13),(s*.052,-1.54,.90),.048,BARK(),'#a98454','head',bend=(s*.038,-.025,.021),normal=(s*.3,-.3,1),lobe=1,step=34,n=17,thickness=.022)
        fissure('long dark snarl crease '+k,[(s*.085,-1.53,.795),(s*.14,-1.37,.803),(s*.192,-1.17,.876),(s*.167,-.999,.922)],.022,'head','#211b15')
        for j in range(4):
            y=-1.43+.108*j;x=s*(.102+.018*j);z=.825+.023*j
            path('upper ivory tooth '+k+str(j),[(x,y,z),(x+s*.012,y-.014,z-.062-(.04 if j==1 else 0)),(x-s*.01,y+.019,z-.105-(.06 if j==1 else 0))],[.029,.025,.002],[.022,.017,.002],CREAM(),'#c4a67b','head',steps=25,n=19,normal=(0,-1,0),relief=.055)
        for j in range(3):
            y=-1.38+.111*j;x=s*(.102+.017*j);z=.78+.021*j
            path('lower root tusk '+k+str(j),[(x,y,z),(x+s*.013,y-.018,z+.045),(x+s*.003,y-.038,z+.080+(j==1)*.035)],[.023,.016,.002],[.017,.012,.002],CREAM(),'#af8857','jaw',steps=20,n=17,normal=(0,-1,0),relief=.09)
        # Face horns grow from the skull and flow into the silhouette.
        branch=[Vector(p) for p in [(s*.14,-.82,1.23),(s*.26,-.74,1.44),(s*.35,-.61,1.66),(s*.44,-.49,1.92),(s*.43,-.44,2.08+(s<0)*.08)]]
        path('tall skull thorn horn '+k,branch,[.113,.098,.074,.047,.002],[.082,.073,.060,.037,.002],BARK(),'#8a6846','head',steps=66,n=31,normal=(0,0,1),relief=.30,paint=bark)
        for j in range(2):
            p=cat(branch,.25+j*.32);q=p+Vector((s*(.19+.035*j),-.075+.03*j,.18+.05*j))
            twig('head thorn fork '+k+str(j),[p,p.lerp(q,.31)+Vector((s*.02,0,.02)),p.lerp(q,.72),q],.047-.01*j,'#9b7148','head',n=18)
        # Thin torn muzzle cheek root scar, actual modeled curves.
        for j in range(3):
            p=(s*(.12+.043*j),-1.16+.065*j,1.04+.052*j);q=(s*(.28+.022*j),-.78+.07*j,.91+.033*j)
            path('sweeping cheek tendon '+k+str(j),[p,Vector(p).lerp(Vector(q),.30)+Vector((s*.018,.005,.022)),Vector(p).lerp(Vector(q),.68)+Vector((s*.027,.021,.014)),q],[.027,.041,.032,.004],[.020,.030,.023,.003],BARK(),'#9d7950','head',steps=37,n=19,relief=.24)
    # Powerful articulated front limbs and shorter, jointed rear limbs.
    rng=random.Random(794)
    for s,k in [(-1,'L'),(1,'R')]:
        for side in ['F','B']:
            name=side+k;a,b,c,d=map(Vector,legs[name]);front=side=='F';m=1.15 if front else .84
            p=a.lerp(b,.46)+Vector((s*.052,.015,.029));q=b.lerp(c,.55)+Vector((s*.038,-.015,.012))
            path('powerful layered limb '+name,[a,p,b,q,c,d],[v*m for v in [.17,.182,.124,.099,.087,.113]],[v*m for v in [.139,.135,.099,.077,.061,.060]],BARK(),'#6f4f33',lambda v,t:mixbone('leg'+name,'shin'+name,(t-.30)/.28) if t<.67 else mixbone('shin'+name,'paw'+name,(t-.73)/.23),steps=84,n=48,normal=(0,-1,.2),relief=.26,paint=bark)
            for j in range(3):
                aa=a.lerp(b,.12+j*.17)+Vector((s*.032,-.07,.025));bb=b.lerp(c,.16+j*.18)+Vector((s*.039,-.05,-.013))
                path('spiraling limb root '+name+str(j),[aa,aa.lerp(bb,.31)+Vector((s*.095,.015,.031)),aa.lerp(bb,.70)+Vector((s*.060,-.025,.007)),bb],[.054*m,.062*m,.044*m,.005],[.041*m,.043*m,.033*m,.004],BARK(),['#957343','#805b38','#a7824c'][j],'leg'+name,steps=45,n=26,relief=.25)
            leaf('massive scute on wrist '+name,b+Vector((s*.055,-.058,.105)),c+Vector((s*.039,-.058,.065)),.095*m,BARK(),'#a48252','shin'+name,bend=(s*.060,-.064,.005),normal=(s*.62,-.75,.1),lobe=1,step=34,n=19,thickness=.035)
            for j in range(3):
                n='toe'+name+str(j);p,q=map(Vector,bones[n][:2]);path('articulated root claw '+n,[p,p.lerp(q,.38)+Vector((s*.012,0,.035)),p.lerp(q,.75)+Vector((0,0,.016)),q],[.056*m,.052*m,.037*m,.003],[.041*m,.044*m,.028*m,.002],BARK(),'#927049',n,steps=29,n=21,normal=(0,0,1),relief=.19)
                path('mineral tipped claw '+n,[p.lerp(q,.49)+Vector((0,0,.021)),q+Vector((0,0,.014)),q+Vector((s*(j-1)*.008,-.06,.002))],[.034*m,.025*m,.001],[.025*m,.019*m,.001],CREAM(),'#b08c5a',n,steps=18,n=15,normal=(0,0,1),relief=.08)
    # Bramble canopy/shoulder crown: longer irregular forked thorns and russet
    # ivy leaves, all stems actually rooted into the fur-like sculpt.
    for j,(s,y,spread,rise,lean) in enumerate([(-1,-.56,.33,.62,-.07),(1,-.44,.31,.48,.05),(-1,-.24,.43,.35,.10),(1,-.12,.38,.52,.13),(-1,.04,.42,.51,.21),(1,.28,.39,.24,.24),(-1,.50,.33,.38,.21),(1,.68,.28,.26,.16)]):
        z=1.39-.17*gauss(y,.43,.45);x=s*(.08+.10*(j%3)/2)
        branch=[Vector(p) for p in [(x,y,z-.07),(x+s*.12,y+.07,z+.27*rise),(x+s*spread*.70,y+.12+lean*.40,z+.64*rise),(x+s*spread,y+.21+lean*.72,z+.90*rise),(x+s*spread*.82,y+.25+lean,z+rise)]]
        path('branch crown major thorn '+str(j),branch,[.095,.085,.061,.039,.002],[.073,.066,.046,.028,.002],BARK(),'#8a6845','neck' if y<-.33 else 'body',steps=49,n=26,normal=(0,0,1),relief=.26,paint=bark)
        for k in range(2):
            p=cat(branch,.37+k*.22);q=p+Vector((s*(.11+.03*k),-.07,.12+.045*k))
            twig('broken shoulder thorn '+str(j)+'.'+str(k),[p,p.lerp(q,.28),p.lerp(q,.69)+Vector((s*.018,0,.009)),q],.031+.006*k,'#9b7550','neck' if y<-.33 else 'body',n=15)
        for k in range(4):
            p=cat(branch,.07+k*.12);end=p+Vector((s*(.13+.065*rng.random()),.08+.12*rng.random(),-.045-.06*rng.random()));bone='neck' if y<-.33 else 'body'
            twig('living bramble petiole '+str(j)+'.'+str(k),[p,p.lerp(end,.25),p.lerp(end,.6),end],.017,'#977046',bone,n=12)
            leaf('burnt copper bramble leaf '+str(j)+'.'+str(k),end,end+Vector((s*.16,.095*sin(k),.025)),.071,MOSS(),['#b46b36','#8e492a','#ad8748','#786e39'][(j+k)%4],bone,bend=(0,0,.036),normal=(0,0,1),lobe=3,step=23,n=13,thickness=.007)
        mossier('hanging damp roots moss '+str(j),branch[0],branch[0]+Vector((s*.18,.09,-.22)),.061,'#59653a','neck' if y<-.33 else 'body',bend=(s*.027,.018,.035),normal=(s*.5,0,.8),segments=25)
    # A single sinuous articulated tail curls upward, unlike the small hound's
    # short straight branch tail. Each thorn follows the nearby tail bone.
    tailpts=[Vector(p) for p in [(0,.97,.84),(0,1.17,.88),(.06,1.34,.99),(.25,1.47,1.17),(.38,1.59,1.43),(.33,1.74,1.62),(.21,1.76,1.67)]]
    path('sinuous root tail',tailpts,[.113,.127,.105,.087,.059,.034,.002],[.087,.095,.086,.066,.046,.026,.002],BARK(),'#7c5b3d',lambda v,t:mixbone('tail1','tail2',(t-.18)/.30) if t<.58 else mixbone('tail2','tail3',(t-.58)/.36),steps=90,n=37,normal=(0,0,1),relief=.25,paint=bark)
    for j in range(6):
        t=.18+j*.12;p=cat(tailpts,t);q=p+Vector((.12*sin(j),.075,.17+.035*sin(j)));bone='tail1' if t<.38 else 'tail2' if t<.67 else 'tail3'
        path('tail sharp spur '+str(j),[p,p.lerp(q,.30)+Vector((.025,0,.035)),p.lerp(q,.72),q],[.040,.036,.019,.001],[.032,.028,.014,.001],BARK(),'#a47d4c',bone,steps=27,n=17,normal=(0,0,1),relief=.20)
    for j in range(4):
        x=-.15+.085*j;y=.49+.06*sin(j);z=1.06+.02*sin(j)
        mushroom('dorsal shelf fungus '+str(j),x,y,z,.065+.013*(j%3),.085+.027*j,'body','#9b6c43')
    def toes(n,a):
        for j in range(3):pose(rig,'toe'+n+str(j),(.18*a,0,.045*(j-1)*a))
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(.018*sin(a),0,.020*sin(a)),location=(0,0,.016*sin(a)));pose(rig,'neck',(.048*sin(a-.4),.035*cos(a),.025*sin(a)));pose(rig,'head',(.038*sin(a),-.025*cos(a),.02*sin(a)));pose(rig,'jaw',(.028*(1+sin(a*2)),0,0));pose(rig,'tail1',(.041*sin(a),0,.12*sin(a)));pose(rig,'tail2',(.055*sin(a-.4),0,.19*sin(a-.3)));pose(rig,'tail3',(.07*sin(a-.7),0,.21*sin(a-.6)))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.071*sin(a*2),0,.032*sin(a)),location=(0,0,.05*abs(sin(a))));pose(rig,'neck',(-.061*cos(a*2),0,0));pose(rig,'head',(.037*sin(a*2),0,0));pose(rig,'jaw',(.065,0,0));pose(rig,'tail1',(.10*sin(a),0,.15*sin(a)));pose(rig,'tail2',(.12*sin(a-.5),0,.19*sin(a-.3)));pose(rig,'tail3',(.11*sin(a-.8),0,.18*sin(a-.6)))
        for s,k in [(-1,'L'),(1,'R')]:
            for side in ['F','B']:
                w=sin(a+(pi if ((s>0)==(side=='F')) else 0));name=side+k
                pose(rig,'leg'+name,(.39*w,0,s*.055*w));pose(rig,'shin'+name,(-.50*max(0,w),0,0));pose(rig,'paw'+name,(.24*max(0,w),0,0));toes(name,max(0,w))
    def attack(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.37)/.55));pose(rig,'body',(-.12*a+.26*h,0,.11*a-.25*h),location=(0,-.075*h,-.04*a));pose(rig,'neck',(.18*a-.29*h,0,.09*a-.21*h));pose(rig,'head',(-.15*a+.21*h,0,-.08*a+.16*h));pose(rig,'jaw',(.59*a-.46*h,0,0));pose(rig,'tail1',(.20*a,0,.15*a));pose(rig,'tail2',(-.16*h,0,.24*h));pose(rig,'tail3',(.13*a,0,.18*h))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'legF'+k,(-.22*a+.27*h,0,s*.06*a));pose(rig,'shinF'+k,(-.15*a-.08*h,0,0));toes('F'+k,.4*a)
    def invocation(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.60)/.4));pose(rig,'body',(-.15*a+.15*h,0,0),location=(0,0,-.07*a));pose(rig,'neck',(-.29*a+.18*h,0,0));pose(rig,'head',(-.14*a+.13*h,0,0));pose(rig,'jaw',(.49*a-.35*h,0,0));pose(rig,'tail1',(.18*a,0,.10*a));pose(rig,'tail2',(.25*a,0,.10*a));pose(rig,'tail3',(.12*a,0,.12*a))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'legF'+k,(-.16*a,0,s*.08*a));pose(rig,'shinF'+k,(-.19*a,0,0));toes('F'+k,.6*a)
    def stagger(i,t):
        a=sin(pi*t);pose(rig,'body',(.13*a,0,.13*a),location=(0,0,-.03*a));pose(rig,'neck',(.18*a,0,-.23*a));pose(rig,'head',(.16*a,0,-.15*a));pose(rig,'jaw',(.18*a,0,0));pose(rig,'tail1',(.08*a,0,.18*a));pose(rig,'tail2',(.19*a,0,.20*a))
    for name,fn,frames in [('idle',idle,[0,15,30,45,60]),('travel',travel,[0,6,12,18,24,30,36]),('attack',attack,[0,5,11,17,23,30,36]),('invocation',invocation,[0,10,20,30,40,52,60]),('stagger',stagger,[0,5,10,15,20,25])]:anim(rig,name,frames,fn)
    return rig
