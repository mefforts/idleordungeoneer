"""Ash Knight. A brigadier of the old furnace host, bearing a tempered falchion.

The cape runs from the two shoulder hooks to the charred twin tails. Shoulder
weights follow the clavicle, the hem streams and settles after the sword strike.
"""
from forge import *

INK='#232033'
SHEEN='#494259'
POMPEII='#85312a'
BRONZE='#b27043'
VENTS=[(1.205,.163),(1.313,.19),(1.421,.203),(1.529,.185),(1.637,.152)]


def mantle():
    # Each wing of the mantle is built from two cloth surfaces. Raised pleats
    # continue through the frayed edge and the lining has its own darker dye.
    m,n=22,24
    for s,k in SIDES:
        points=[];faces=[];uv=[];colors=[];weights=[]
        def cloth(u,t):
            split=gauss(u,.34,.043)*.192+gauss(u,.784,.031)*.124+gauss(u,.086,.032)*.078
            wear=.041*sin(u*34+s)+.011*sin(66*u)+.066*sin(u*7.3+2*s)
            hem=.254+.151*u+.044*s+split+wear
            x=s*((u-.11)*(.544+.291*t)+.023+.14*t**3+.033*sin(t*4.5+u*6.3+s)*t)
            z=1.878*(1-t)+(.15+.192*u+.08*s)*t+(hem-.15-.192*u-.08*s)*t**6
            z-=.155*(1-u)*(1-t)**4+.106*u**3*(1-t)
            fall=sin(5.33*pi*u+t*2.71+s*.42)+.411*sin(13*pi*u+t*3.61)
            y=.319+.714*t**1.23-.24*u*u+.139*sin(t*4.05)+.083*fall*(.23+.77*t)
            if s<0:y+=.063
            return x,y,z,fall
        for side in range(2):
            for i in range(m+1):
                t=i/m
                for j in range(n+1):
                    u=j/n
                    x,y,z,fold=cloth(u,t)
                    points.append((x,y-.021*side,z))
                    dye=mix('#581624','#a32d23',clamp(.46+.35*sin(u*1.72+t*4.2)+.18*fold))
                    if not side:
                        motif=.248+.083*max(0,1-abs(u-.329)*3.14)
                        if .04<u<.637 and min(abs(t-motif),abs(t-motif-.108))<.018:
                            dye=mix(dye,'#e0aa63',.88)
                    if side:dye=mix(dye,'#282035',.69)
                    if j in (1,n-1) or i==m-2:dye=mix(dye,'#ec974a',.67)
                    if i>m-2:dye=mix(dye,'#201728',.79)
                    colors.append(grade(dye,.92+.23*fold+.105*cos(t*16+u*11)))
                    uv.append((.68*u,1.42*t))
                    lead=smooth((t-.05)/.47)
                    tail=smooth((t-.459)/.405)
                    weights.append({'chest':1-lead,'cape'+k:lead*(1-tail),'tail'+k:lead*tail})
                    if i and j:
                        a=len(points)-1
                        faces.append((a-n-2,a-n-1,a,a-1))
        span=(m+1)*(n+1)
        for a,step,repeat in [(0,1,n),(m*(n+1),1,n),(0,n+1,m),(n,n+1,m)]:
            for i in range(repeat):
                b=a+i*step
                faces.append((b,b+step,b+step+span,b+span))
        sk.mesh('singed cape '+k,points,faces,leather(),weights,colors,uv)


def helm():
    # The back of the head tapers to a long, undercut neck guard.
    turn('basinet','head',[(1.887,0,-.154,.178,.186,.42),(1.996,0,-.11,.247,.226,.74),
         (2.094,0,-.11,.321,.28,.87),(2.292,0,-.067,.342,.311,.99),
         (2.416,0,-.041,.265,.266,1.04),(2.506,0,-.012,.132,.176,1.17)],
         SHEEN,iron,24,.049,.77)
    keep(lens('visor slit','head',0,-.398,2.154,.328,.144,PITCH,black,tilt=.018,power=-.53))
    keep(lens('amber line','head',0,-.445,2.158,.266,.052,'#ff6b18',glow,tilt=.014,power=.68))
    keep(lens('white flame','head',0,-.465,2.158,.227,.024,'#ffe992',hot,tilt=.021))
    for s,k in SIDES:
        # A forked ruby gaze converges at the beak.
        keep(lens('watchfire '+k,'head',.103*s,-.507,2.16,.069,.049,'#ffd855',hot,s*.022,.018,power=.31))
        keep(plate('slit pupil '+k,'head',-.548,[(.087*s,2.161),(.102*s,2.207),
             (.12*s,2.159),(.103*s,2.111)],PITCH,black,.01))
        cast('knife brow '+k,'head',[(.008*s,-.502,2.191),(.186*s,-.437,2.251),
             (.322*s,-.282,2.278),(.343*s,-.198,2.393),(.113*s,-.361,2.43),
             (.006*s,-.385,2.379)],'#523444',iron,.071,rim=BRONZE)
        cast('crenel '+k,'head',[(.159*s,-.41,1.94),(.278*s,-.329,1.983),
            (.341*s,-.234,2.232),(.262*s,-.403,2.196),(.175*s,-.439,2.053)],
            INK,iron,.078,rim='#af6d42')
        boss('sun stud '+k,'head',(s*.279,-.377,2.089),(.029,.026,.028),GOLD,brass,n=10,m=6)
        # Paired brass spurs. Their upward sweep is intentionally slimmer than
        # the flared chimney tops and the ram horns of the other guardians.
        sk.path('ear spur '+k,[(s*.194,-.067,2.187),(s*.303,-.024,2.296),
             (s*.363,.051,2.453),(s*.43,.132,2.63)],[.069,.083,.044,.001],
             [.066,.09,.047,.001],brass(),BRONZE,'head',steps=14,n=12,
             paint=lambda v,a,t,g:grade(mix('#703531','#f9c76b',t),.82+.23*sin(a*3)+.16*g))
        cast('temple vane '+k,'head',[(s*.232,-.302,2.142),(s*.329,-.285,2.353),
             (s*.483,-.241,2.438),(s*.403,-.319,2.203),(s*.342,-.327,2.093)],
             BRONZE,brass,.045,rim='#f5c465')
    plate('bevor','head',-.431,[(0,1.847),(-.173,1.964),(-.239,2.097),(-.071,2.058),
          (.064,2.058),(.233,2.097),(.163,1.961)],INK,iron,.076,rim=BRONZE)
    cast('beak','head',[(0,-.539,2.061),(-.061,-.523,2.209),(0,-.364,2.454),
         (.064,-.52,2.215)],'#ac6040',brass,.057,rim=GOLD)
    for i in [-1,0,1]:
        x=.059*i
        seam('breathing slit '+str(i),'head',[(x*.74,-.476,1.943),(x,-.514,1.994),
             (x,-.491,2.039)],[.004,.013,.004],'#a43f22',glow,n=6)
    # A fluted brass spine and a wind-bent, layered plume of scarlet ash.
    seam('fluted spine','head',[(0,-.392,2.342),(0,-.273,2.466),(0,-.074,2.525),
         (0,.217,2.387),(0,.257,2.207)],[.051,.059,.072,.064,.029],GOLD,brass,
         n=11,steps=14,normal=(1,0,0))
    for i,(x,y,z,w) in enumerate([(-.047,.68,2.64,.103),(-.127,.71,2.448,.064),
          (.147,.787,2.287,.077),(-.048,.602,2.198,.069)]):
        def dye(v,a,t,g):
            p=mix('#671e2b','#c23c1f',clamp(.7*sin(pi*t)+.33*g+.11*sin(a*8)))
            return grade(mix(p,'#f5a64d',smooth((t-.671)/.31)),.84+.2*sin(3*a+t*7))
        sk.path('crest feather '+str(i),[(0,-.133,2.453),(x*.43,-.065,2.624-i*.049),
            (x*.93,.162,2.785-i*.119),(x*1.1,.431,2.792-i*.134),(x,y,z)],
            [.048,w,w*.89,w*.69,.002],[.039,.115,.104,.063,.002],leather(),POMPEII,
            lambda v,t:sk.mixbone('head','plume',clamp(t*2.1-.16)),n=12,
            steps=17,normal=(1,0,0),relief=.21,paint=dye)


def breastplate():
    sk.loft('sinew',[(.727,0,.014,.171,.125),(.919,0,.044,.322,.254),
         (1.087,0,.052,.289,.253),(1.345,0,.051,.357,.251),(1.621,0,.03,.435,.301),
         (1.753,0,.06,.458,.264),(1.93,0,.014,.176,.192)],
         coal(),INK,'chest',n=22,m=18,paint=charred)
    ring('belt','hips',0,.011,.945,.353,.301,.161,'#4e1c2b',leather,19)
    ring('belt hem','hips',0,.011,.88,.371,.31,.06,BRONZE,brass,19)
    ring('cuirass base','chest',0,.019,1.099,.327,.291,.146,'#633340',iron,19)
    ring('tabard hook','chest',0,.038,1.813,.348,.281,.145,POMPEII,leather,18)
    ring('standing collar','chest',0,.038,1.882,.29,.247,.104,BRONZE,brass,17)
    keep(lens('boiler recess','chest',0,-.294,1.417,.272,.332,PITCH,black,tilt=-.006,power=-.61))
    pressure_grille(VENTS,-.347,('#fe5815','#ffd363'))
    plate('belt plate','hips',-.298,[(-.112,.925),(-.084,1.018),(0,1.058),
         (.105,.989),(.109,.891),(0,.813)],'#bf7946',brass,.061,rim='#edc26b')
    plate('rubellite','hips',-.369,[(-.043,.951),(0,1.019),(.039,.954),(0,.886)],POMPEII,iron,.023,rim=GOLD)
    for s,k in SIDES:
        # Two long brass flanges preserve the bright verticals of the older armour.
        cast('rerebrace '+k,'chest',[(s*.134,-.266,1.021),(s*.349,-.173,1.291),
             (s*.44,-.124,1.693),(s*.363,-.203,1.783),(s*.211,-.289,1.717),
             (s*.269,-.33,1.399),(s*.201,-.328,1.226)],
             '#302b42',iron,.107,(s*.411,-.914,.007),rim='#b16d43')
        cast('gilt flange '+k,'chest',[(s*.093,-.341,1.075),(s*.295,-.368,1.342),
             (s*.304,-.382,1.565),(s*.285,-.372,1.74),(s*.177,-.383,1.709),
             (s*.255,-.425,1.491),(s*.233,-.412,1.314)],
             '#bf7041',brass,.058,rim='#e9ae5a')
        seam('chased ridge '+k,'chest',[(s*.237,-.435,1.639),(s*.274,-.468,1.494),
             (s*.259,-.452,1.352),(s*.163,-.401,1.148)],
             [.005,.014,.012,.003],'#ffe09b',brass,n=7)
        cast('scarf '+k,'chest',[(s*.003,-.298,1.717),(s*.297,-.222,1.734),
             (s*.456,-.121,1.827),(s*.377,.024,1.921),(s*.14,-.156,1.817),(.006,-.246,1.785)],
             '#932e2a',leather,.054,rim='#ce5432')
        # Three tassets with chased edges, riveted over a forked side-skirt.
        cast('mantle pennon '+k,'skirt'+k,[(s*.095,-.271,.951),(s*.137,-.301,.565),
             (s*.291,-.235,.472),(s*.324,-.225,.626),(s*.482,-.091,.566),
             (s*.361,-.064,.95)],POMPEII,leather,.071,rim='#c5683d')
        for i in range(3):
            x=.239+.025*i;z=.87-.068*i;y=-.278-.018*i
            cast('tasset '+k+str(i),'skirt'+k,[(s*(x-.088),y,z+.098),(s*(x+.104),y+.12,z+.128),
                (s*(x+.182),y+.217,z+.063),(s*(x+.148),y+.121,z-.041),
                (s*(x+.04),y-.015,z-.121),(s*(x-.115),y,z-.06)],
                INK if i!=1 else '#493348',iron,.06,(s*.407,-.88,.02),rim=BRONZE)
        boss('tasset fastening '+k,'skirt'+k,(s*.268,-.323,.889),(.021,.022,.022),GOLD,brass,n=9,m=5)
    # A low pointed heraldic tabard. Its hem follows its own control so that
    # it can lift as the knees bend and settle after each swing.
    cast('front tabard','tabard',[(-.13,-.287,.951),(-.157,-.355,.715),(-.112,-.398,.539),
         (-.024,-.411,.483),(.154,-.376,.617),(.114,-.342,.725),(.132,-.313,.94)],
         '#872333',leather,.056,rim='#d67c42')
    plate('pennon mark','tabard',-.431,[(0,.566),(-.061,.673),(.003,.806),(.047,.674)],
         BRONZE,leather,.021,rim='#d6a157')


def legs(s,k):
    hip,knee,heel,*_=anchors(s)
    strut(s,k,(hip,knee,heel),[.117,.147,.122],shin_width=.112)
    x=knee[0]
    cast('greave '+k,'shin'+k,[(x-s*.12,-.155,.556),(x+s*.011,-.237,.654),
         (x+s*.11,-.138,.533),(x+s*.119,-.123,.258),(x+s*.016,-.214,.174),
         (x-s*.052,-.178,.283)],'#49384a',iron,.079,rim='#c9874e')
    cast('poleyn '+k,'shin'+k,[(x,-.224,.681),(x+s*.121,-.162,.533),
         (x,-.26,.397),(x-s*.127,-.171,.532)],INK,iron,.087,rim=BRONZE)
    plate('knee rivet '+k,'shin'+k,-.304,[(x-.04,.54),(x,.593),(x+.041,.54),(x,.489)],GOLD,brass,.019)
    boot(k,s,heel,.849)


def arms(s,k):
    *_,a,b,c,e=anchors(s)
    bone='arm'+k
    boss('round pauldron '+k,bone,(s*.494,.021,1.663),(.268,.24,.234),
         '#47293b',iron,n=16,m=9)
    # The raised shoulder fans taper to the upper arm, with a matte shadow
    # between the copper guard and the oxblood lining.
    for j in range(3):
        x=.544+.039*j;z=1.756-.119*j;y=-.188-.03*j
        cast('shoulder sweep '+k+str(j),bone,[(s*(x-.238),y,z-.015),(s*(x-.133),y+.03,z+.16),
            (s*(x+.128),y+.089,z+.102),(s*(x+.274),y+.11,z+.129),
            (s*(x+.187),y+.009,z-.039),(s*(x+.074),y-.074,z-.132),
            (s*(x-.091),y-.073,z-.05)],
            [SHEEN,'#743437',INK][j],iron,.102,(0,-.85,.53),rim=['#d7924b','#ab6038','#cd9046'][j])
    boss('mantle clasp '+k,bone,(s*.446,-.271,1.729),(.076,.047,.074),GOLD,brass,n=11,m=7)
    cast('reversed shoulder plate '+k,bone,[(s*.316,.19,1.689),(s*.412,.152,1.819),
         (s*.613,.113,1.841),(s*.784,.106,1.801),(s*.693,.169,1.615),
         (s*.564,.249,1.536),(s*.39,.207,1.581)],SHEEN,iron,.087,(0,1,.15),rim=BRONZE)
    boss('rear clasp '+k,bone,(s*.514,.308,1.695),(.036,.024,.039),GOLD,brass,n=9,m=6)
    seam('scorched band '+k,bone,[(s*.477,-.312,1.685),(s*.556,-.342,1.739),
         (s*.654,-.303,1.743),(s*.764,-.192,1.812)],
         [.003,.021,.013,.002],'#935339',brass,n=7)
    sk.path('bicep '+k,[a,(s*.559,.061,1.537),b],[.163,.186,.138],[.152,.166,.116],
            coal(),INK,bone,n=12,steps=11,paint=charred)
    fore='fore'+k
    boss('couter '+k,fore,b,(.166,.164,.155),'#82432e',iron)
    sk.path('forearm '+k,[b,Vector(b).lerp(Vector(c),.38),c],[.126,.168,.098],[.129,.161,.079],
            iron(),INK,fore,n=12,steps=9)
    mid=Vector(c).lerp(Vector(b),.33)
    boss('gauntlet rim '+k,fore,mid,(.147,.136,.148),BRONZE,brass,n=13,m=8)
    glove(s,k,e,.793)


def shield():
    # Oxhide backing, thick faceted rim and a returned central ridge.
    b='handL';x=-.641;y=-.739
    outline=[(-.323,1.254),(-.216,1.437),(-.062,1.419),(.002,1.52),
          (.154,1.422),(.284,1.467),(.302,1.169),(.222,.92),(.022,.614),
          (-.131,.803),(-.259,.961)]
    # One continuous rim, ridge, sunk copper field and backing. Both previous
    # armour tiers are carried through to the side profile of the shield.
    pts=[];pigments=[];faces=[];uv=[];n=len(outline)
    for j,(r,d,color) in enumerate([(.84,.069,'#4f272d'),(.992,.031,'#281d2b'),
         (1,-.016,'#996035'),(.956,-.049,'#ffcd6c'),(.891,-.055,'#b7793c'),
         (.868,-.039,INK),(.775,-.047,'#463147'),(.753,-.069,'#d18444'),
         (.693,-.08,'#834035'),(.46,-.126,'#692631'),(.107,-.163,'#4a1d2b')]):
        for i,(u,z) in enumerate(outline):
            v=1.14+(z-1.14)*r
            pts.append((x+u*r,y+.81*(u*r)**2+d,v))
            pigments.append(grade(color,.93+.12*sin(i*2.63+j*.78)+.08*(v-1.14)))
            uv.append((u*r+.42,v))
            if j:
                a=(j-1)*n+i;c=(j-1)*n+(i+1)%n
                faces.append((a,c,c+n,a+n))
    faces.extend([tuple(range(n)),tuple(reversed(range(len(pts)-n,len(pts))))])
    sk.mesh('heater shield',pts,faces,iron(),b,pigments,uv)
    cast('diamond boss',b,[(x-.166,-.845,1.171),(x,-.816,1.423),(x+.163,-.844,1.177),(x,-.816,.806)],
         '#a76a3d',brass,.098,peak=(x,-.958,1.137),rim='#fdce70')
    cast('shield crystal',b,[(x-.087,-.917,1.16),(x,-.881,1.306),(x+.083,-.917,1.171),
         (x,-.882,.924)],'#402133',iron,.069,peak=(x,-.994,1.154),rim='#f19948')
    keep(plate('shield spark',b,-.997,[(x-.032,1.156),(x,1.219),(x+.033,1.164),(x,1.081)],'#ffaa33',glow,.014))
    for s,k in SIDES:
        boss('shield rivet '+k,b,(x+s*.167,-.777,1.372),(.023,.024,.023),GOLD,brass,n=9,m=5)
        seam('shield chase '+k,b,[(x+s*.19,-.777,1.29),(x+s*.182,-.813,1.221),
             (x+s*.146,-.827,1.074),(x+s*.082,-.794,.867)],[.006,.013,.013,.004],'#d5924a',brass)
    seam('leather shield loop',b,[(x-.14,-.646,1.126),(x,-.423,1.052),(x+.134,-.641,1.164)],
         [.048,.039,.052],'#683134',leather,n=10,steps=11,normal=(0,0,1))


def weapon():
    # The glowing fuller and live edge follow the same curved blade all the
    # way to the point. Near and far share these strips and the guard's ember.
    b='handR';x=.825;y=-.557
    seam('grip',b,[(x-.043,y,.835),(x-.012,y,1.067),(x+.019,y,1.236),(x+.051,y,1.42)],
        [.046,.057,.051,.071],'#602634',leather,n=10,steps=11)
    boss('pommel',b,(x-.046,y,.821),(.085,.074,.092),BRONZE,brass,n=12,m=8)
    seam('quillons',b,[(x-.174,y,1.507),(x-.127,y,1.382),(x+.048,y,1.324),
         (x+.249,y,1.358),(x+.322,y,1.439)],
         [.002,.048,.073,.065,.004],BRONZE,brass,n=10,steps=14)
    plate('guard',b,-.613,[(x-.102,1.413),(x+.048,1.522),(x+.231,1.403),
          (x+.093,1.257),(x+.001,1.254)],'#542f3b',iron,.073,rim='#d59245')
    keep(plate('guard stone',b,-.692,[(x+.011,1.389),(x+.062,1.466),(x+.111,1.399),
          (x+.06,1.304)],'#f8801c',glow,.021))
    blade=[(.883,1.329,.069),(.897,1.479,.106),(.923,1.611,.088),
           (.951,1.791,.105),(.994,1.983,.138),(1.037,2.119,.152),
           (1.114,2.324,.093),(1.169,2.559,.004)]
    def edge(title,side,start,end,depth,pigment,mat,bright=False):
        pts=[];faces=[];colors=[];uv=[]
        for j,(cx,z,w) in enumerate(blade):
            for r in [start,end]:
                u=r*w
                pts.append((cx+u,y+side*(depth+.051*(1-abs(r)))*(1-.92*(j==7)),z-.186*u))
                c=mix(pigment,'#ffd469' if bright else '#d89751',smooth((j-3)/5))
                colors.append(grade(c,(.85+.15*sin(2.15*j))*(1.13 if r>0 else .82)))
                uv.append((r*.45,z))
            if j:faces.append((2*j-2,2*j-1,2*j+1,2*j))
        ob=sk.mesh(title,pts,faces,mat(),b,colors,uv,closed=False,smooth_face=False)
        if bright:keep(ob)
    for s,k in SIDES:
        edge('blade spine '+k,s,-1,-.5,.002,SHEEN,iron)
        edge('blade bed '+k,s,-.5,.7,.002,'#a14927',brass)
        edge('live edge '+k,s,.7,1,.002,'#ff9524',glow,True)
        edge('fuller '+k,s,-.374,.49,.01,'#ff6515',glow,True)
        edge('freshly poured '+k,s,-.055,.203,.017,'#ffe57c',hot,True)
    # Solid back and leading edges, visible when the blade turns in a cut.
    for r in [-1,1]:
        pts=[];faces=[]
        for j,(cx,z,w) in enumerate(blade):
            pts.extend((cx+r*w,y+a*.002*(1-.92*(j==7)),z-.186*r*w) for a in [-1,1])
            if j:faces.append((j*2-2,j*2-1,j*2+1,j*2))
        sk.mesh('bevel '+str(r),pts,faces,brass(),b,[col('#af7246')]*len(pts),closed=False)
    for j in [3,5]:
        x,z,w=blade[j]
        keep(plate('ruin '+str(j),b,y-.071,[(x-.048,z),(x+.007,z+.081),(x+.033,z),(x-.016,z-.086)],
             '#fff087',hot,.011))


def anchors(s):
    return ((s*.192,.036,.88),(s*.248,-.082,.517),(s*.276,.014,.151),
            (s*.298,-.271,.055),(s*.373,.041,1.679),(s*.677,.039,1.247),
            (s*(.767 if s>0 else .621),-.369,1.078),(s*(.807 if s>0 else .645),-.501,1.04))


def controls():
    bones={'hips':((0,0,.784),(0,0,1.066),None),'chest':((0,.026,1.04),(0,.021,1.831),'hips'),
        'head':((0,-.097,1.857),(0,-.112,2.328),'chest'),
        'plume':((0,-.101,2.496),(0,.538,2.712),'head'),
        'tabard':((0,-.286,.955),(0,-.364,.514),'hips')}
    for s,k in SIDES:
        define_walk(bones,s,k,*anchors(s))
        bones['skirt'+k]=((s*.236,-.24,.926),(s*.293,-.22,.564),'hips')
        bones['cape'+k]=((s*.262,.259,1.81),(s*.31,.552,1.143),'chest')
        bones['tail'+k]=((s*.31,.552,1.143),(s*.381,.921,.355),'cape'+k)
    for j,(z,w) in enumerate(VENTS):
        bones['vent'+str(j)]=((0,-.367,z+.067),(0,-.379,z+.019),'chest')
    return sk.make_rig('ash_knight',bones)


def motion(rig,label,t):
    phase=t*TAU
    walk=label=='travel'
    step=sin(phase) if walk else 0
    breath=sin(phase) if label in ('idle','travel') else 0
    load=pulse(t,.408,.449) if label=='attack' else 0
    hit=pulse(t,.771,.281) if label=='attack' else 0
    rec=pulse(t,.859,.144) if label=='attack' else 0
    summon=smooth(t/.744)*(1-.353*smooth((t-.799)/.201)) if label=='invocation' else 0
    stun=pulse(t,.284,.49) if label=='stagger' else 0
    bend(rig,'chest',-.023*breath-.12*hit+.109*load+.065*summon+.171*stun,
         .04*step-.065*load+.088*hit+.091*stun,
         .109*step+.374*load-.416*hit-.172*summon,
         shift=(-.02*step,.013*breath-.127*hit,.016*breath+.034*abs(step)-.066*hit))
    bend(rig,'head',-.049+.021*breath-.153*hit-.094*summon+.192*stun,
         .032*breath-.167*stun,-.032*step-.274*load+.341*hit+.124*summon)
    bend(rig,'plume',.059*breath+.115*step+.292*load-.331*hit+.171*rec+.19*summon,
         .101*step-.079*summon,.1*sin(phase*2)-.39*load+.416*rec)
    bend(rig,'tabard',-.068-.207*abs(step)-.193*summon-.133*hit,.131*step-.177*hit)
    for s,k in SIDES:
        gait(rig,s,k,t,walk,.303,.147,.312)
        bend(rig,'skirt'+k,-.364*max(0,s*step)-.151*hit,.085*step)
        wave=sin(phase+s*.78) if label in ('idle','travel') else 0
        bend(rig,'cape'+k,.049+.057*wave+.164*abs(step)+.105*load+.26*hit+.249*summon,
             -.088*s-.092*step-s*(.109*summon+.075*hit),.055*wave-.16*load+.211*rec)
        bend(rig,'tail'+k,.066*sin(phase-.71*s)+.111*step*s+.138*load+.164*rec+.094*summon,
             .071*wave-s*(.186*summon+.197*rec),.088*wave+.239*stun)
    bend(rig,'armR',.248*step-.023*breath-.795*load-.354*hit-.937*summon+.285*stun,
         -.131*step-.403*load+.311*hit-.261*summon-.222*stun,
         .053*breath+.321*load-.093*hit)
    bend(rig,'foreR',-.16*step-.363*load+.426*hit-.415*summon,
         -.193*load+.32*hit-.31*summon,.222*load-.184*hit)
    bend(rig,'handR',.031*breath+.432*load+2.087*hit+.841*rec+.928*summon+.416*stun,
         .148*load+.312*hit+.067*rec+.352*summon,.429*load+.157*hit-.498*rec)
    bend(rig,'armL',-.196*step-.052*breath-.176*load+.459*hit-.431*summon-.137*stun,
         .053*breath-.177*load+.327*hit+.55*summon+.299*stun,-.046*step+.173*load)
    bend(rig,'foreL',.122*step-.384*load-.357*summon-.075*hit,.17*hit-.167*summon,.214*load)
    bend(rig,'handL',-.09+.05*breath+.507*load-.189*hit+.628*summon,.224*stun,-.104*step-.129*hit)
    for j in range(5):
        bend(rig,'vent'+str(j),.086*breath-.91*summon-.437*load+.558*hit+.404*stun)


def build():
    rig=controls()
    mantle();breastplate();helm()
    for s,k in SIDES:
        legs(s,k);arms(s,k)
    weapon();shield()
    animate(rig,motion,(68,32,34,51,22))
    return rig
