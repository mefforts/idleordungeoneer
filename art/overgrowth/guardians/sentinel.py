"""Root Sentinel: the first guardian of the Overgrowth.
Living wooden anatomy, armored with carved hard bark and weathered stone."""
import os,sys
_helper=os.path.join(os.path.dirname(__file__),'../overgrowth');sys.path.insert(0,_helper if os.path.exists(_helper+'/sculpt_kit.py') else os.path.dirname(os.path.dirname(__file__)))
from sculpt_kit import *
from mathutils import Matrix
def build_sentinel():
    bones={'root':((0,0,0),(0,0,.23),None),'hips':((0,.05,.85),(0,.04,1.13),'root'),'spine':((0,.04,1.1),(0,.02,1.67),'hips'),'neck':((0,.00,1.65),(-.02,-.015,1.90),'spine'),'head':((-.02,-.015,1.89),(-.028,-.035,2.22),'neck'),'crown':((-.02,.015,2.20),(-.055,.03,2.6),'head')}
    L={}
    for s,k in [(-1,'L'),(1,'R')]:
        sh=(s*.34,.01,1.60);el=(s*.55,-.005,1.18);wr=(s*.59,-.16,.84);hand=(s*.63,-.18,.73);hip=(s*.16,.03,.92);knee=(s*.22,-.07,.46);ank=(s*.28,.05,.15);toe=(s*.32,-.24,.028)
        L[k]=sh,el,wr,hand,hip,knee,ank,toe
        bones['arm'+k]=(sh,el,'spine');bones['fore'+k]=(el,wr,'arm'+k);bones['hand'+k]=(wr,hand,'fore'+k)
        bones['thigh'+k]=(hip,knee,'hips');bones['shin'+k]=(knee,ank,'thigh'+k);bones['foot'+k]=(ank,toe,'shin'+k)
        for j in range(4):
            a=(hand[0]+s*(j-1.5)*.044,hand[1]-.035,hand[2]);b=(a[0]+s*(.055+.009*j),a[1]-.04,a[2]-.17+.014*j);c=(b[0]-s*.025,b[1]-.075,b[2]-.080)
            bones['digit'+k+str(j)]=(a,b,'hand'+k);bones['tip'+k+str(j)]=(b,c,'digit'+k+str(j))
        a=(hand[0]-s*.089,hand[1]-.065,hand[2]+.045);b=(a[0]-s*.09,a[1]-.051,a[2]-.065);c=(b[0]+s*.022,b[1]-.058,b[2]-.047)
        bones['thumb'+k]=(a,b,'hand'+k);bones['thumbtip'+k]=(b,c,'thumb'+k)
    rig=make_rig('root_sentinel',bones)
    def paint(v,a,t,g):return grade(mix('#322b22','#92744e',.37+.30*t+.15*sin(a*4+t*12)),.73+.4*(1-g))
    def sculpture(x,y,z,a,t):
        # Distinct back/pectoral/lat contours swept off center, like root fibers
        # pulled over a real organic rib cage.
        front=max(0,-sin(a));back=max(0,sin(a));q=gauss(z,1.49,.16)
        return (x+.017*sin(t*11+a*4),y-front*q*.038*(.45+.55*cos(a*2)**2)+back*.024*gauss(z,1.38,.26),z+.008*sin(a*6+t*7))
    loft('sculpted heavy trunk torso',[(.70,0,.025,.12,.09),(.84,0,.05,.23,.17),(1.01,0,.035,.23,.17),(1.18,.025,.02,.21,.17),(1.36,.015,.01,.29,.20),(1.54,0,.015,.36,.205),(1.67,-.025,.025,.32,.185),(1.77,-.02,.02,.18,.125),(1.86,-.02,.01,.11,.09)],BARK(),'#8b6a48',lambda v,t:mixbone('hips','spine',(t-.13)/.48),n=76,m=76,sculpt=sculpture,relief=.24,paint=paint)
    # Body structure follows the direction of muscle and wood growth. Layered
    # asymmetrical bark plates, twisting chest and back tendons.
    for s in [-1,1]:
        path('living outer pectoral root '+str(s),[(s*.06,-.18,1.23),(s*.16,-.21,1.37),(s*.25,-.21,1.54),(s*.33,-.08,1.65)],[.065,.102,.115,.063],[.048,.061,.060,.045],BARK(),'#9d794d','spine',steps=54,n=32,relief=.21)
        path('dorsal sculpted root cable '+str(s),[(s*.10,.12,.93),(s*.15,.165,1.19),(s*.22,.19,1.44),(s*.26,.10,1.68)],[.074,.077,.11,.048],[.05,.055,.065,.04],BARK(),'#7d5d40','spine',steps=46,n=28,relief=.23)
        for i in range(3):
            z=1.24+i*.14
            leaf('irregular chest cuirass scute '+str(s)+'.'+str(i),(s*.04,-.19,z+.1),(s*.28,-.12,z-.02),.087+.009*i,BARK(),['#aa8655','#805c3b','#b58f5d'][(i+(s>0))%3],'spine',bend=(s*.025,-.053,.022),normal=(s*.24,-.95,.25),lobe=1,step=28,n=19,thickness=.024)
            fissure('carved plate edge '+str(s)+'.'+str(i),[(s*.046,-.245,z+.09),(s*.113,-.26,z+.037),(s*.212,-.219,z-.005),(s*.25,-.18,z-.035)],.011,'spine','#3a3025')
        # Through the lower abdomen curling bark replaces a fake belt.
        for i in range(4):
            z=.99+i*.075
            leaf('abdomen tapered root strip '+str(s)+'.'+str(i),(s*.13,-.16,z+.07),(s*.055,-.198,z-.014),.045,BARK(),'#94734f','hips' if i<2 else 'spine',bend=(s*.016,-.028,.01),normal=(s*.32,-.9,.2),step=20,n=13,thickness=.017)
        for i in range(3):
            a=s*(.17+.055*i);leaf('hip flared bark guard '+str(s)+'.'+str(i),(a,-.08,.97),(a+s*.07,-.12,.72-.025*i),.073,BARK(),['#957247','#73563e','#ac8552'][i],'hips',bend=(s*.045,-.031,.01),normal=(s*.66,-.8,0),lobe=1,step=24,n=14,thickness=.024)
    # The exposed heartwood crest is a muted stone inset, not a neon power orb.
    path('dark heartwood hollow',[(0,-.195,1.18),(0,-.245,1.34),(0,-.249,1.56),(0,-.19,1.65)],[.023,.072,.068,.006],[.014,.028,.028,.004],MATTE(),'#332b25','spine',steps=32,n=24,relief=.02)
    leaf('fragment of ancient greenstone crest',(0,-.249,1.28),(-.014,-.250,1.56),.061,STONE(),'#737e5a','spine',bend=(.006,-.014,0),normal=(0,-1,0),lobe=1,step=32,n=18,thickness=.016)
    for j in range(3):
        z=1.33+.085*j
        fissure('ancient unreadable heartstone chisel mark '+str(j),[(-.034,-.275,z+.023),(.008,-.282,z-.012),(.033,-.262,z+.029)],.008,'spine','#2f3a29')
        path('irregular chest roots over heartstone '+str(j),[(-.09,-.221,z-.035),(-.033,-.277,z+.020),(.026,-.28,z-.009),(.081,-.221,z+.02)],[.016,.022,.019,.003],[.013,.016,.014,.002],BARK(),'#957347','spine',steps=27,n=16,relief=.19)
    # Neck merges into sharply sculpted non-human stern face. The important
    # planes are the elongated brow, eye socket, cheekbones and jawline.
    path('thick intertwined neck',[(0,.01,1.72),(-.015,.02,1.82),(-.025,-.005,1.93)],[.13,.145,.11],[.11,.13,.085],BARK(),'#715139','neck',steps=38,n=35,relief=.22)
    loft('angular continuous wooden mask',[(1.79,-.015,-.015,.07,.07),(1.87,-.025,-.045,.125,.10),(1.98,-.028,-.07,.175,.113),(2.085,-.035,-.055,.205,.137),(2.20,-.035,-.035,.175,.12),(2.28,-.065,-.025,.109,.09),(2.38,-.07,.005,.024,.024)],BARK(),'#a37d50','head',n=64,m=62,relief=.16,paint=paint,sculpt=lambda x,y,z,a,t:(x+.010*sin(a*4+t*8),y+.008*cos(a*5+t*7),z))
    for s,k in [(-1,'L'),(1,'R')]:
        x=-.032+s*.096;z=2.09+s*.009
        eye('sentinel narrowed amber eye '+k,x,-.174,z,.049,.020,'head','#acbe53','#18271d')
        leaf('stern angled upper brow '+k,(x-s*.053,-.186,z+.022),(x+s*.105,-.123,z+.069),.039,BARK(),'#987449','head',bend=(s*.019,-.038,.018),normal=(0,-1,.3),lobe=1,step=28,n=16,thickness=.028)
        leaf('defined cheekbone '+k,(x+s*.07,-.108,z+.005),(x-s*.028,-.149,z-.19),.067,BARK(),'#b38d5e','head',bend=(s*.032,-.043,.012),normal=(s*.4,-.9,.1),lobe=1,step=30,n=15,thickness=.025)
        leaf('outer jaw bark guard '+k,(s*.125-.029,-.057,2.02),(s*.053-.02,-.1,1.835),.048,BARK(),'#7b5939','head',bend=(s*.022,-.047,0),normal=(s*.63,-.7,0),lobe=1,step=25,n=13,thickness=.020)
        fissure('old facial weathering '+k,[(x+s*.065,-.116,z+.12),(x+s*.052,-.166,z+.085),(x+s*.073,-.166,z+.03),(x+s*.05,-.15,z-.07)],.0085,'head','#473729')
        branch=[Vector(p) for p in [(s*.103-.03,.015,2.21),(s*.19-.05,.08,2.36),(s*.37-.045,.115,2.47),(s*.49-.035,.10,2.65),(s*.47-.035,.09,2.89-.09*(s>0))]]
        path('antler main bough '+k,branch,[.079,.072,.053,.032,.002],[.061,.057,.044,.028,.002],BARK(),'#8d6b45','crown',steps=47,n=26,normal=(0,-1,.2),relief=.24)
        # All forks and leaf stems begin on actual boughs.
        for i in range(3):
            p=cat(branch,.24+i*.19);q=p+Vector((s*(.145+.05*(i%2)),.085+.025*i,.19+.07*(i%2)));mid=p.lerp(q,.55)+Vector((s*.045,.015,.01))
            twig('crown living branch fork '+k+str(i),[p,p.lerp(mid,.48),mid,q],.039-.006*i,'#8c6845','crown',n=18)
            for j in range(3):
                a=p.lerp(q,.52+j*.19);b=a+Vector((s*.10,.05*sin(j*2),.07+.043*j))
                twig('crown leaf petiole '+k+str(i)+'.'+str(j),[a,a.lerp(b,.30),a.lerp(b,.75),b],.009,'#95834b','crown',n=9)
                leaf('living crown leaf '+k+str(i)+'.'+str(j),b,b+Vector((s*.13,.035*cos(j),.045)),.052,MOSS(),['#85934b','#968948','#637b3e'][j],'crown',bend=(0,0,.022),normal=(0,-.2,1),lobe=1,step=19,n=10,thickness=.005)
    path('long angular nose crest',[(-.039,-.17,2.24),(-.025,-.204,2.14),(-.017,-.222,2.035),(-.042,-.174,2.014)],[.023,.036,.040,.016],[.020,.029,.032,.012],BARK(),'#b69261','head',steps=37,n=29,relief=.13)
    fissure('stern fissure under mask',[(-.12,-.148,1.938),(-.065,-.172,1.929),(.017,-.176,1.928),(.08,-.147,1.935)],.008,'head','#2b241d')
    for j in range(5):
        s=-1 if j%2 else 1;x=(j-2)*.047
        leaf('ragged elongated jaw mask '+str(j),(x,-.151,1.985+.015*cos(j)),(x*.64,-.125,1.805+.026*sin(j)),.035,BARK(),['#92714b','#a58357','#7d5f40'][j%3],'head',bend=(s*.013,-.031,.009),normal=(0,-1,.2),lobe=1,step=23,n=14,thickness=.021)
    # High-resolution hero-like limb joints, root fingers and curved nails.
    rng=random.Random(721)
    for s,k in [(-1,'L'),(1,'R')]:
        sh,el,wr,ha,hip,knee,ank,toe=map(Vector,L[k])
        path('massive sculpted arm '+k,[sh,sh.lerp(el,.46)+Vector((s*.054,-.018,.015)),el,el.lerp(wr,.48)+Vector((s*.058,-.025,-.018)),wr,ha],[.138,.157,.103,.128,.073,.075],[.122,.145,.083,.103,.060,.065],BARK(),'#7b5b3d',lambda v,t:mixbone('arm'+k,'fore'+k,(t-.29)/.26) if t<.67 else mixbone('fore'+k,'hand'+k,(t-.72)/.24),steps=76,n=45,relief=.23,paint=paint)
        path('raised brachial tendon '+k,[sh+Vector((s*.032,-.09,.025)),sh.lerp(el,.54)+Vector((s*.070,-.124,.02)),el+Vector((s*.033,-.07,.033)),el.lerp(wr,.16)+Vector((s*.025,-.072,.01))],[.055,.076,.044,.014],[.034,.048,.029,.009],BARK(),'#a38456','arm'+k,steps=43,n=25,relief=.20)
        for j in range(3):
            p=sh+Vector((s*(.045+.05*j),-.035,.13-.03*j));q=sh.lerp(el,.75)+Vector((s*(.045+.055*j),-.024,.015-.02*j))
            leaf('sculpted shoulder layered slab '+k+str(j),p,q,.09+.02*j,BARK(),['#ad8758','#806243','#997347'][j],'arm'+k,bend=(s*.083,-.040,.036),normal=(s*.65,-.5,.7),lobe=1,step=35,n=19,thickness=.033)
        for j in range(3):
            p=el.lerp(wr,.10+j*.21)+Vector((s*.048,-.045,.02));q=el.lerp(wr,.54+j*.19)+Vector((s*.043,-.035,-.03))
            leaf('heavy forearm lamina '+k+str(j),p,q,.075,BARK(),['#99784f','#bd935e','#815d3c'][j],'fore'+k,bend=(s*.045,-.042,.02),normal=(s*.4,-1,0),lobe=1,step=27,n=15,thickness=.027)
        loft('knotted root palm '+k,[(ha.z-.04,ha.x,ha.y-.025,.080,.045),(ha.z+.01,ha.x,ha.y,.103,.068),(ha.z+.071,ha.x-s*.017,ha.y+.015,.090,.068),(wr.z+.01,wr.x,wr.y,.062,.049)],BARK(),'#9b784c','hand'+k,n=40,m=29,relief=.17)
        for j in range(4):
            n='digit'+k+str(j);aa,bb,cc=map(Vector,(bones[n][0],bones[n][1],bones['tip'+k+str(j)][1]))
            path('articulated carved finger '+n,[aa,aa.lerp(bb,.45)+Vector((s*.019,-.009,.004)),bb,bb.lerp(cc,.51),cc],[.036,.032,.026,.021,.004],[.030,.028,.024,.018,.003],BARK(),'#a08053',lambda v,t:mixbone(n,'tip'+k+str(j),(t-.36)/.32),steps=34,n=21,relief=.19)
            path('hardwood nail '+n,[bb.lerp(cc,.45),cc,cc+Vector((-s*.02,-.02,-.025))],[.019,.014,.001],[.013,.009,.001],CREAM(),'#997447','tip'+k+str(j),steps=17,n=13,relief=.08)
        aa,bb,cc=map(Vector,(bones['thumb'+k][0],bones['thumb'+k][1],bones['thumbtip'+k][1]))
        path('articulated thumb '+k,[aa,aa.lerp(bb,.46),bb,bb.lerp(cc,.64),cc],[.044,.041,.032,.026,.003],[.037,.036,.029,.021,.003],BARK(),'#9d784f',lambda v,t:mixbone('thumb'+k,'thumbtip'+k,(t-.37)/.27),steps=31,n=22,relief=.16)
        path('heavy root leg '+k,[hip,hip.lerp(knee,.49)+Vector((s*.048,.014,.010)),knee,knee.lerp(ank,.6)+Vector((s*.035,.015,-.01)),ank],[.149,.141,.102,.084,.085],[.119,.109,.085,.067,.067],BARK(),'#75543b',lambda v,t:mixbone('thigh'+k,'shin'+k,(t-.33)/.32),steps=69,n=39,relief=.27,paint=paint)
        leaf('knee sculpted bark protection '+k,knee+Vector((s*.028,-.067,.13)),knee+Vector((0,-.078,-.095)),.085,BARK(),'#a58354','shin'+k,bend=(s*.012,-.038,.025),normal=(0,-1,.2),lobe=1,step=24,n=16,thickness=.024)
        for j in range(4):
            p=ank+Vector((s*(j-1.5)*.040,-.025,-.048));q=toe+Vector((s*(j-1.5)*.078,-.025*sin(j*2),0));r=p.lerp(q,.53)+Vector((s*.021,-.030,.04))
            path('splayed root digit foot '+k+str(j),[p,r,q],[.055,.046,.003],[.040,.033,.002],BARK(),'#a57c4c','foot'+k,steps=30,n=23,normal=(0,0,1),relief=.22)
    # Asymmetrical weathered inlays and a network of overlapping muscular
    # root fibers, winding physically around the thigh/forearm contours.
    for s,k in [(-1,'L'),(1,'R')]:
        sh,el,wr,ha,hip,knee,ank,toe=map(Vector,L[k])
        for j in range(3):
            p=el.lerp(wr,.10)+Vector((s*.065*cos(j*2),-.082+.021*j,.025));q=el.lerp(wr,.91)+Vector((s*.058*sin(j*2),-.050,-.015))
            mid=p.lerp(q,.50)+Vector((s*(.13-.023*j),.026*sin(j),.018))
            path('interwoven forearm spiral root '+k+str(j),[p,p.lerp(mid,.55),mid,q],[.052,.044,.038,.006],[.037,.034,.029,.004],BARK(),['#a17c4e','#684d33','#8a6845'][j],'fore'+k,steps=43,n=25,relief=.24)
        for j in range(2):
            p=hip+Vector((s*.062,-.069,.01));q=knee+Vector((s*.025,-.054,-.04));mid=p.lerp(q,.5)+Vector((s*(.089+.035*j),.025*sin(j*3),.012))
            path('spiraling thigh root '+k+str(j),[p,p.lerp(mid,.49),mid,q],[.052,.061,.047,.009],[.039,.041,.034,.006],BARK(),['#795b3d','#a37d50'][j],'thigh'+k,steps=43,n=26,relief=.23)
        # Stone inserted into the root plate. Broad facets communicate aged
        # armor, with dark bark shoulders beneath them rather than floating pieces.
        if s<0:
            leaf('left shoulder carved stone inlay',sh+Vector((s*.02,-.105,.13)),sh.lerp(el,.49)+Vector((s*.085,-.142,.07)),.085,STONE(),'#777c6e','arm'+k,bend=(s*.05,-.025,.016),normal=(s*.4,-.8,.5),lobe=1,step=28,n=18,thickness=.025)
        leaf('root-bound knee stone '+k,knee+Vector((s*.018,-.145,.105)),knee+Vector((0,-.131,-.10)),.052,STONE(),'#8c8c76','shin'+k,bend=(s*.008,-.017,.005),normal=(0,-1,.1),lobe=1,step=23,n=14,thickness=.018)
    # Broken diagonal foliage scutes and curled beard fibers.
    for j in range(4):
        p=(-.11+j*.067,-.137,1.921-.009*j);q=(p[0]*.7,-.15,1.765-.018*(j%2))
        path('short carved mask beard fiber '+str(j),[p,Vector(p).lerp(Vector(q),.32)+Vector((.01,-.025,0)),Vector(p).lerp(Vector(q),.69)+Vector((-.015,-.025,0)),q],[.030,.035,.023,.002],[.023,.027,.017,.002],BARK(),'#977551','head',steps=31,n=17,relief=.21)
    # Hanging vegetation and damaged bark rather than a symmetric costume.
    for i in range(26):
        s=-1 if i%2 else 1;x=s*(.23+.05*(i%4));y=.075+.06*sin(i*3);z=1.58+.10*sin(i*1.7)
        mossier('shoulder moss fronds '+str(i),(x,y,z),(x+s*.095,y-.045,z-.19-.07*(i%3)),.057,['#526b35','#728343','#8c944d','#61733a'][i%4],'arm'+('L' if s<0 else 'R'),bend=(s*.023,.01,.024),normal=(s*.65,-.2,.5),segments=20)
    for j in range(3):mushroom('shoulder small shelf fungus '+str(j),-.32-.04*j,.07+.03*j,1.56+.045*j,.062+.013*j,.085+.022*j,'armL','#a2744f')
    def fingers(k,a):
        for j in range(4):pose(rig,'digit'+k+str(j),(.25*a,0,.10*sin(j)*a));pose(rig,'tip'+k+str(j),(.40*a,0,0))
        pose(rig,'thumb'+k,(.22*a,0,.08*a));pose(rig,'thumbtip'+k,(.25*a,0,0))
    def idle(i,t):
        a=2*pi*t;pose(rig,'spine',(.022*sin(a),0,.019*sin(a)),location=(0,0,.016*sin(a)));pose(rig,'head',(.037*sin(a-.3),.018*cos(a),-.019*sin(a)));pose(rig,'crown',(.035*sin(a-.6),0,.022*sin(a)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.06*sin(a),0,s*.021*sin(a)));pose(rig,'fore'+k,(.05*sin(a),0,0));fingers(k,.22+.13*sin(a+s))
    def travel(i,t):
        a=2*pi*t;pose(rig,'hips',(0,0,.036*sin(a)),location=(0,0,.034*abs(sin(a))));pose(rig,'spine',(.06*sin(a*2),0,.055*sin(a)));pose(rig,'head',(-.04*cos(a),0,-.04*sin(a)));pose(rig,'crown',(.045*sin(a-.5),0,.045*sin(a-.3)))
        for s,k in [(-1,'L'),(1,'R')]:
            w=sin(a+(pi if s>0 else 0));pose(rig,'thigh'+k,(.40*w,0,s*.04*w));pose(rig,'shin'+k,(-.48*max(0,w),0,0));pose(rig,'foot'+k,(.24*max(0,w),0,0));pose(rig,'arm'+k,(-.31*w,0,s*.075*w));pose(rig,'fore'+k,(.24+.17*w,0,0));fingers(k,.25)
    def attack(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.33)/.60));pose(rig,'hips',(-.07*a+.11*h,0,-.22*a+.35*h));pose(rig,'spine',(-.16*a+.23*h,0,-.32*a+.58*h));pose(rig,'head',(.10*a-.15*h,0,.14*a-.19*h));pose(rig,'crown',(.11*a-.17*h,0,.07*a-.10*h));pose(rig,'armR',(-.84*a+.64*h,0,-.85*a+1.15*h));pose(rig,'foreR',(.60*a-.91*h,0,.17*h));pose(rig,'handR',(.24*a-.37*h,0,0));fingers('R',.65*a-.28*h);pose(rig,'armL',(.24*a,0,.19*a));fingers('L',.55*a)
    def invocation(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.62)/.38));pose(rig,'spine',(-.12*a+.07*h,0,0));pose(rig,'head',(-.16*a+.12*h,0,0));pose(rig,'crown',(.12*a,0,.03*sin(t*4*pi)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(-.40*a+.15*h,0,s*(-1.10*a+.48*h)));pose(rig,'fore'+k,(.57*a,0,s*.18*a));pose(rig,'hand'+k,(-.22*a,0,0));fingers(k,.30-.22*a)
    def stagger(i,t):
        a=sin(pi*t);pose(rig,'hips',(.11*a,0,.08*a));pose(rig,'spine',(.18*a,0,.12*a));pose(rig,'head',(.20*a,0,.16*a));pose(rig,'crown',(.21*a,0,.1*a))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.22*a,0,s*.24*a));pose(rig,'fore'+k,(.18*a,0,0));fingers(k,.60*a)
    for name,fn,frames in [('idle',idle,[0,15,30,45,60]),('travel',travel,[0,6,12,18,24,30,36]),('attack',attack,[0,5,11,17,23,30,36]),('invocation',invocation,[0,10,20,30,40,52,60]),('stagger',stagger,[0,5,10,15,20,25])]:anim(rig,name,frames,fn)
    return rig
