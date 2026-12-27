"""The Magma Heart. A furnace golem with a double-acting grate and drop hammers."""
from forge import *



def heartbeat():
    # A chamber built around two asymmetrical lobes and a low molten point.
    # The brass doors move independently. The cracked crucible breathes inside.
    shape=[(0,.725),(-.187,.843),(-.35,1.029),(-.466,1.282),(-.46,1.438),
           (-.378,1.562),(-.219,1.597),(-.102,1.548),(0,1.443),
           (.115,1.553),(.29,1.586),(.401,1.512),(.465,1.356),(.401,1.121),
           (.226,.897)]
    n=len(shape);pts=[];colors=[];faces=[]
    for j,(r,y,c) in enumerate([(1,-.483,'#611520'),(.933,-.565,'#e22d0c'),(.79,-.628,'#ff790e'),
           (.64,-.671,'#ffb12a'),(.476,-.7,'#ffe375'),(.32,-.715,'#ffdc66'),(.14,-.722,'#ffed96')]):
        for i,(x,z) in enumerate(shape):
            flake=sin(3.5*i+1.4*j)
            pts.append((x*r+.006*flake,y-.01*flake,1.177+(z-1.177)*r))
            colors.append(grade(c,.81+.2*sin(i+j*2)))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                faces.append((a,a+n,b+n,b))
    faces.append(tuple(range(n)))
    pts.append((0,-.731,1.168))
    colors.append(col('#fff7a0'))
    for i in range(n):faces.append((6*n+(i+1)%n,6*n+i,7*n))
    keep(sk.mesh('the living crucible',pts,faces,glow(),'heart',colors))
    for i,(x,z) in enumerate([(-.224,1.268),(.179,1.324),(.089,1.02),(-.134,1.087)]):
        keep(plate('fire shard '+str(i) ,'heart',-.721,[(x-.022,z-.03),(x+.024,z-.067),(x+.009,z+.052)],
                   '#fffcd7',hot,.012))
    for s,k in SIDES:
        bone='grate'+k
        # The door's short upper and longer lower arc pivot away from the gem.
        seam('crucible lip '+k,bone,[(.012*s,-.468,.656),(.29*s,-.526,.88),(.44*s,-.545,1.064),
             (.493*s,-.536,1.311),(.454*s,-.539,1.524),(.315*s,-.552,1.628),(.13*s,-.568,1.599),(.027*s,-.584,1.49)],
             [.035,.076,.069,.078,.092,.068,.068,.023],COPPER,brass,n=11,steps=25)
        for i,(y,z,dx,dz) in enumerate([(-.623,.908,.24,.15),(-.672,1.153,.296,.048),(-.65,1.388,.217,-.036)]):
            x=.457-.044*abs(1-i)
            outline=[(s*(x+.029),y+.09,z+.111),(s*(x-.083),y+.014,z+.074),
                     (s*(x-dx),y-.033,z+dz),(s*(x-.137),y,z-.062),
                     (s*x,y+.105,z-.09)]
            cast('iron fang '+k+str(i),bone,outline,'#443344',iron,.048,rim='#da8746')
        for i in range(3):
            boss('grate catch '+k+str(i),bone,(s*[.319,.47,.423][i],-.615,[.923,1.195,1.52][i]),
                 (.034,.028,.034),GOLD,brass,n=10,m=6)
    plate('heart lock','chest',-.555,[(-.118,.73),(-.05,.812),(0,.841),(.098,.753),(0,.59)],
          SLATE,iron,.05,rim=GOLD)


def skull():
    # Low tilted visor, with one ember suspended like a diamond in the slit.
    turn('mantled skull','head',[(1.755,0,-.173,.239,.21,.55),(1.836,0,-.19,.394,.325,.77),
          (2.061,0,-.17,.472,.414,1),(2.257,0,-.12,.425,.353,1.13),
          (2.347,0,-.108,.307,.301,1.05),(2.394,0,-.084,.132,.19,.92)],IRON,iron,28)
    keep(lens('black visor','head',0,-.576,2.035,.421,.141,PITCH,black,tilt=.038,power=.21))
    keep(lens('furnace slit','head',0,-.609,2.03,.346,.078,'#ff7812',glow,tilt=.033,power=1))
    keep(lens('white hot horizon','head',0,-.616,2.037,.31,.043,'#ffed82',hot,tilt=.033))
    keep(plate('a single pupil','head',-.67,[(-.067,2.037),(0,2.128),(.067,2.037),(0,1.928)],
         '#4c1d20',black,.014))
    keep(plate('vertical pupil slit','head',-.689,[(-.019,2.035),(0,2.091),(.019,2.035),(0,1.977)],
         '#fffad8',hot,.006))
    plate('lower air intake','head',-.53,[(-.313,1.955),(-.217,1.846),(0,1.766),
          (.208,1.849),(.31,1.949),(0,1.907)],'#262233',iron,.075,rim=COPPER)
    for s,k in SIDES:
        cast('burnished brow '+k,'head',[(0,-.624,2.126),(.23*s,-.553,2.166),(.43*s,-.439,2.199),
             (.449*s,-.404,2.303),(.221*s,-.476,2.35),(0,-.508,2.286)],
             '#783d31',iron,.085,rim=GOLD)
        cast('jaw shield '+k,'head',[(s*.292,-.469,1.791),(s*.396,-.449,1.884),
             (s*.461,-.386,2.151),(s*.356,-.576,2.135),(s*.262,-.604,1.937)],
             '#443144',iron,.06,rim=COPPER)
        # Split horn sheath with three exposed growth bands and chipped inner tip.
        horn=[(.286*s,-.101,2.158),(.416*s,-.104,2.292),(.551*s,-.068,2.353),
              (.647*s,-.023,2.51),(.624*s,.03,2.594),(.565*s,.046,2.703)]
        if s<0:
            horn[-1]=(-.596,.034,2.643)
        def horncolor(v,a,t,g):
            c=mix('#301f2d','#965032',.17+.64*t)
            c=mix(c,'#e7a860',smooth((t-.513)/.203))
            return grade(c,.81+.29*cos(4*a)+.17*g-.39*gauss(t,.64,.025))
        sk.path('quenched ram horn '+k,horn,[.098,.174,.145,.09,.053,.048 if s<0 else .002],
          [.114,.144,.121,.104,.051,.047 if s<0 else .002],iron(),IRON,'head',steps=21,n=17,paint=horncolor)
        cast('horn socket '+k,'head',[(s*.318,-.37,2.176),(s*.447,-.293,2.366),
             (s*.534,-.126,2.401),(s*.386,-.222,2.113)],COPPER,brass,.051,rim='#f4be58')
        seam('hot horn seam '+k,'head',[(s*.321,-.326,2.164),(s*.412,-.254,2.241),
           (s*.524,-.214,2.339),(s*.577,-.161,2.391)],[.003,.032,.023,.002],'#ff6e16',glow)
        # A hand-drilled bronze staple sits over the crack on the sawed horn.
        if s<0:
            for i,(x,y,z) in enumerate([(-.562,-.184,2.377),(-.592,-.157,2.424)]):
                seam('brazed repair '+str(i),'head',[(x+.067,y+.008,z+.054),
                    (x,y-.025,z+.013),(x-.048,y+.025,z-.044)],.014,'#ffcb7a',brass)
    for j in range(3):
        x=.111*(j-1)
        seam('cranial weld '+str(j),'head',[(x,-.453,2.295),(x,-.346,2.35),(x,-.196,2.392),
             (x,.012,2.388),(x,.184,2.31)],[.007,.019,.022,.025,.009],
             '#79534a' if j!=1 else '#996948',brass,normal=(0,0,1))
    cast('poured chevron','head',[(0,-.633,2.072),(-.109,-.618,2.196),(0,-.438,2.38),(.109,-.618,2.196)],
          '#da8743',brass,.029,rim=GOLD)
    keep(plate('visor rune','head',-.666,[(0,2.138),(-.046,2.216),(0,2.29),(.043,2.212)],'#ffb530',glow,.008))


def cauldron():
    # Enclosing armour has a high sternum, rounded lower vault and cut waist.
    sk.loft('basalt bellows',[(.481,0,.024,.243,.209),(.68,0,.023,.464,.34),(.873,0,.027,.549,.423),
       (1.247,0,.042,.651,.516),(1.496,0,.01,.732,.461),(1.648,0,-.033,.773,.434),
       (1.797,0,-.051,.633,.355),(1.945,0,-.05,.347,.29)],coal(),SLATE,'chest',n=29,m=25,paint=charred)
    ring('lower smoke catch','hips',0,.05,.63,.516,.378,.172,'#765044',brass,22)
    ring('copper gorget','chest',0,-.039,1.792,.584,.442,.172,'#9a5938',brass,24)
    for side,k in SIDES:
        # Overlapping armour cups follow the bulge of the pressure vessel.
        for j,a in enumerate([-.735,.009,.86,1.41]):
            def flank(t,h,r):
                return (side*cos(t)*r,sin(t)*r*.83+.05,h)
            shape=[flank(a,.633,.431),flank(a-.327,.817,.588),flank(a-.388,1.261,.676),
                   flank(a-.396,1.602,.692),flank(a,1.773,.729),flank(a+.341,1.636,.697),
                   flank(a+.319,1.107,.67),flank(a+.27,.825,.575)]
            norm=(side*cos(a),sin(a),.14)
            cast('boiler stave '+k+str(j),'chest',shape,'#463144' if j%2 else '#503638',iron,.105,norm,
                 peak=flank(a,1.279,.793),rim='#9e6545')
            seam('casting fault '+k+str(j),'chest',[flank(a+.075,.799,.575),flank(a-.023,1.022,.752),
                 flank(a+.067,1.284,.807),flank(a+.038,1.52,.757)],
                 [.005,.019,.041,.004],FIRE,glow,n=7,steps=11,normal=norm)
            boss('stave fastening '+k+str(j),'chest',flank(a,1.599,.766),(.046,.049,.057),GOLD,brass)
    for j,x in enumerate([-.368,0,.368]):
        b='stack'+str(j);h=2.442 if j!=1 else 2.611
        cx=x*1.12
        turn('smoke stack '+str(j),b,[(1.32,x,.315,.161,.162,.52),(1.73,x,.39,.192,.186,.91),
             (1.911,x,.452,.133,.133,.68),(h-.174,cx,.488,.131,.131,1),
             (h-.04,cx,.488,.168,.168,.84),(h,cx,.488,.145,.145,.86)],'#49353b',iron,17)
        for n in range(2):
            ring('crown hoop '+str(j)+str(n),b,cx,.488,h-.058-.163*n,.177-.029*n,.177-.029*n,.068,GOLD if not n else COPPER,brass)
        boss('stack mouth '+str(j),b,(cx,.488,h),(.135,.131,.03),'#ef4611',glow)
        lick('exhaled glass '+str(j),'fire'+str(j),(cx,.488,h),.404 if j==1 else .341,.117,
             [.068,-.067,.109][j],-1 if j else 1)
        lick('exhaust tongue '+str(j),'fire'+str(j),(cx-.038,.432,h),.246,.061,-.092,-1)


def hammer(s,k):
    arm='arm'+k;fore='fore'+k;hand='hand'+k
    a=(s*.695,0,1.567);b=(s*1.083,.08,1.19)
    sk.path('great deltoid '+k,[a,(s*.887,.02,1.583),(s*1.028,.056,1.431),b],
         [.193,.323,.268,.18],[.191,.306,.207,.168],coal(),IRON,arm,n=19,steps=15,paint=charred)
    boss('shoulder pin '+k,arm,(s*.982,-.223,1.562),(.218,.161,.242),COPPER,brass)
    # Interlocking spatulate pauldrons. A split rim cups the main barrel.
    cast('bell pauldron '+k,arm,[(s*.506,-.12,1.797),(s*.739,-.18,1.983),(s*1.021,-.079,1.93),
         (s*1.246,-.173,1.702),(s*1.285,-.223,1.577),(s*.988,-.406,1.655),
         (s*.71,-.388,1.515)],'#584359',iron,.141,(0,-.69,.72),rim='#dfa054')
    cast('shoulder deflector '+k,arm,[(s*.757,-.392,1.609),(s*.94,-.406,1.696),(s*1.221,-.29,1.582),
         (s*1.141,-.321,1.411),(s*.876,-.389,1.31)],RUST,iron,.054,rim=COPPER)
    cast('sun maker seal '+k,arm,[(s*.856,-.454,1.525),(s*.958,-.471,1.633),
         (s*1.053,-.442,1.535),(s*.945,-.467,1.433)],GOLD,brass,.04,rim='#f6d386')
    cast('tricep scale '+k,arm,[(s*.693,.095,1.839),(s*.871,.246,1.863),
         (s*1.092,.245,1.691),(s*1.225,.205,1.44),(s*1.015,.295,1.362),(s*.782,.298,1.581)],
         '#574252',iron,.128,(0,1,.33),rim='#a86841')
    for u,v in [(.857,1.701),(1.081,1.549)]:
        boss('tricep rivet '+k,arm,(s*u,.345,v),(.029,.021,.029),GOLD,brass,n=10,m=6)
    cast('pauldron shield '+k,arm,[(s*.735,-.286,1.645),(s*.772,-.268,1.887),
         (s*.914,-.259,1.914),(s*1.113,-.318,1.723),(s*.977,-.384,1.729)],
         '#36283c',iron,.071,(0,-.69,.72),rim='#a16143')
    seam('ironmaster stamp '+k,arm,[(s*.826,-.355,1.744),(s*.868,-.358,1.874),
        (s*.943,-.36,1.8)],[.004,.026,.004],COPPER,brass)
    if s==1:
        for i in range(2):
            seam('edge scuff '+str(i),arm,[(1.184-.04*i,-.28,1.709+.017*i),
                 (1.108-.049*i,-.346,1.713+.04*i),(.981-.041*i,-.397,1.757+.032*i)],
                 [.003,.009,.001],'#f0bf89',brass)
    boss('elbow mandrel '+k,fore,b,(.216,.188,.22),'#382439',iron)
    sk.path('forearm ram '+k,[b,(s*1.179,.021,1.134),(s*1.234,-.107,.984),(s*1.262,-.19,.831)],
        [.134,.176,.181,.216],[.164,.174,.181,.218],brass(),COPPER,fore,n=14,steps=12)
    for j in [-1,1]:
        seam('finger tendon '+k+str(j),fore,[(s*(1.063+j*.099),-.084,1.34),
             (s*(1.17+j*.112),-.153,1.131),(s*(1.243+j*.147),-.286,.955)],
             [.024,.071,.058],'#302a3f',iron,n=10)
    x=s*1.269
    turn('paired drop hammer '+k,hand,[(.298,x,-.247,.302,.206,.47),(.339,x,-.247,.366,.271,.79),
         (.437,x,-.247,.387,.303,.87),(.833,x,-.191,.369,.286,1.1),(.96,x,-.177,.31,.243,.98),
         (1.018,x,-.174,.27,.205,.79)],'#4d3541',iron,20,.039,.56)
    ring('impact shoe '+k,hand,x,-.242,.353,.397,.303,.133,'#995942',brass,16)
    # Negative impression left by each casting blow, visible as the hammer lifts.
    cast('underside of the die '+k,hand,[(x+u,-.242+v,.307) for u,v in
         [(-.28,-.125),(-.143,-.24),(.18,-.211),(.315,-.051),(.263,.165),
          (.102,.226),(-.133,.224),(-.294,.127)]],PURPLE,iron,.047,(0,0,-1),rim=COPPER)
    cast('engraved billet '+k,hand,[(x+u,-.242+v,.251) for u,v in
        [(0,-.166),(-.208,.007),(0,.163),(.202,.008)]],'#854329',brass,.018,(0,0,-1),rim='#cf8445')
    cast('fresh cast '+k,hand,[(x+u,-.242+v,.228) for u,v in
        [(0,-.101),(-.127,.007),(0,.098),(.121,.008)]],'#f6741c',glow,.016,(0,0,-1))
    ring('heated wrist '+k,hand,x,-.173,.982,.269,.249,.161,'#e86214',glow,17)
    ring('counterweight flange '+k,hand,x,-.168,1.069,.284,.246,.076,GOLD,brass,17)
    for j in [-1,1]:
        boss('press side boss '+k+str(j),hand,(x+j*.328,-.214,.628),(.095,.198,.212),'#956246',brass)
        boss('press hub '+k+str(j),hand,(x+j*.392,-.214,.628),(.061,.112,.109),PURPLE,iron)
    # Raised spent-blow cheeks and a counterweight at the back.
    for i in [-1,1]:
        u=x+i*.306
        cast('counterweight '+k+str(i),hand,[(u,-.405,.867),(u+i*.035,-.338,.801),
             (u+i*.031,-.397,.52),(u-i*.044,-.479,.381),(u-i*.074,-.473,.61)],
             '#302133',iron,.067,(i*.67,-.8,0),rim='#a26a4a')
        boss('hub rivet '+k+str(i),hand,(x+i*.449,-.211,.63),(.019,.053,.055),GOLD,brass)
    plate('counterdie '+k,hand,.09,[(x-.216,.421),(x-.258,.691),(x-.127,.91),
        (x+.137,.91),(x+.25,.664),(x+.187,.455)],'#382635',iron,.06,
        normal=(0,1,0),rim='#b5764a')
    for i in range(3):
        seam('exhaust port '+k+str(i),hand,[(x-.119,.117,.563+.092*i),
             (x,.152,.596+.092*i),(x+.119,.117,.563+.092*i)],[.009,.022,.006],'#d44914',glow)
    shape=[(-.323,.665),(-.23,.853),(.183,.903),(.313,.728),(.277,.512),(.093,.416),(-.241,.468)]
    cast('hammer die '+k,hand,[(x+s*u,-.504+(z-.65)*.11,z) for u,z in shape],'#65352b',iron,.07,rim=GOLD)
    for j in [-1,0,1]:
        u=x+j*.181
        outline=[(u,.485),(u-.071,.66),(u,.787),(u+.071,.657)]
        keep(plate('maul slot '+k+str(j),hand,-.576,outline,'#ff8120',glow,.026))
        keep(plate('maul light '+k+str(j),hand,-.606,[(u,.558),(u-.026,.661),(u,.739),(u+.026,.661)],
                   '#ffde79',hot,.008))


def legs(s,k):
    thigh='thigh'+k;shin='shin'+k
    sk.path('banked haunch '+k,[(s*.229,0,.725),(s*.303,.025,.679),(s*.429,-.039,.563),
         (s*.508,-.094,.497)],[.17,.229,.283,.213],[.16,.22,.268,.202],coal(),PURPLE,thigh,n=17,steps=12,paint=charred)
    turn('weight bearing shin '+k,shin,[(.171,s*.478,-.025,.169,.194,.59),(.272,s*.463,-.024,.187,.172,.81),
        (.442,s*.463,-.013,.245,.229,.92),(.541,s*.451,-.047,.202,.206,1.2)],IRON,iron,17)
    cast('cupped knee '+k,shin,[(s*.213,-.226,.549),(s*.45,-.33,.702),(s*.69,-.232,.522),
         (s*.637,-.253,.373),(s*.434,-.326,.279),(s*.268,-.233,.394)],'#6c4838',iron,.083,rim=GOLD)
    cast('knee guard '+k,shin,[(s*.321,-.311,.532),(s*.456,-.39,.632),(s*.572,-.332,.518),
         (s*.49,-.38,.483),(s*.443,-.392,.406)],'#443546',iron,.043,rim='#bb7a41')
    for i in [-1,1]:
        boss('knee rivet '+k+str(i),shin,(s*(.45+i*.126),-.321,.502),(.025,.026,.025),GOLD,brass,n=10,m=6)
    boot(k,s,(s*.497,-.056,.2),1.31)


def controls():
    bones={'hips':((0,0,.59),(0,0,.85),None),'chest':((0,0,.78),(0,0,1.74),'hips'),
           'head':((0,-.075,1.79),(0,-.167,2.269),'chest'),
           'heart':((0,-.388,1.181),(0,-.54,1.19),'chest')}
    for s,k in SIDES:
        define_walk(bones,s,k,(s*.231,0,.659),(s*.478,-.112,.496),(s*.497,-.056,.2),
           (s*.53,-.438,.091),(s*.67,0,1.588),(s*1.083,.08,1.19),
           (s*1.24,-.176,.986),(s*1.262,-.219,.43))
        bones['grate'+k]=((s*.48,-.465,.813),(s*.48,-.457,1.505),'chest')
    for j,x in enumerate([-.368,0,.368]):
        h=2.442 if j!=1 else 2.611
        b='stack'+str(j)
        bones[b]=((x,.378,1.733),(x*1.12,.488,h),'chest')
        bones['fire'+str(j)]=((x*1.12,.488,h),(x*1.12,.488,h+.391),b)
    return sk.make_rig('magma_heart',bones)


def motion(rig,clip,t):
    phase=t*TAU
    walking=clip=='travel'
    step=sin(phase) if walking else 0
    breath=sin(phase) if clip in ('idle','travel') else 0
    # The right maul rolls back before a crushing inward strike. Invocation
    # opens both doors and draws the opposing presses apart in anticipation.
    hit=clip=='attack'
    magic=clip=='invocation'
    recoil=clip=='stagger'
    def pulse(center,width):
        return (sin(pi*smooth(clamp((t-center)/width*.5+.5))))**2
    load=pulse(.407,.426) if hit else 0
    strike=pulse(.773,.285) if hit else 0
    hiss=smooth(t/.766)*(1-.38*smooth((t-.816)/.184)) if magic else 0
    recoil=pulse(.291,.498) if recoil else 0
    pressure=.04*breath+.115*load-.19*strike+.49*hiss
    bend(rig,'chest',-.024*breath-.106*strike+.113*load+.061*hiss+.157*recoil,
         -.032*step+.035*load+.079*recoil,.087*step-.155*load+.19*strike,
         shift=(.032*step,.028*load-.055*strike,.012*breath+.025*abs(step)-.146*strike))
    bend(rig,'head',.023*breath+.015*step-.17*strike+.125*hiss+.202*recoil,
        -.04*step-.11*recoil,-.03*breath+.103*load-.135*strike)
    beat=1+.028*sin(phase*2)+.095*hiss-.044*recoil
    bend(rig,'heart',shift=(0,-.09*hiss,0),scale=(beat,beat,beat))
    for s,k in SIDES:
        lead=max(0,s*step)
        gait(rig,s,k,t,walking,.228,.116,.278)
        side=1 if s==1 else .207
        bend(rig,'arm'+k,.173*step*s-.049*breath-.963*load*side-.331*strike*side-.352*hiss,
             -s*(.038*breath+.635*load*side+.386*hiss-.085*strike*side+.223*recoil),
             s*(-.032*lead+.107*hiss))
        bend(rig,'fore'+k,-.146*step*s-.801*load*side+.133*strike*side-.316*hiss,
             s*(.046*breath-.25*load*side+.13*strike*side+.111*recoil),
             shift=(0,-.04*strike*side,-.154*strike*side))
        bend(rig,'hand'+k,.028*breath+.345*load*side-.093*strike*side+.114*hiss,
             .033*s*step, s*(.034*breath+.161*load*side-.12*strike*side))
        bend(rig,'grate'+k,0,s*pressure,-s*(.114+pressure)*.28)
    for j in range(3):
        plume=1+.149*sin(phase*3+j*1.31)+hiss*.56
        bend(rig,'stack'+str(j),.019*breath+.085*hiss,(j-1)*(.021*breath+.154*hiss),
             .035*step,shift=(0,0,.041*breath+.104*hiss))
        bend(rig,'fire'+str(j),.097*sin(phase*2+j),.165*cos(phase*2+j),0,
          scale=(.9+.1*plume,plume,.9+.1*plume))


def build():
    rig=controls()
    cauldron();skull();heartbeat()
    for s,k in SIDES:
        legs(s,k);hammer(s,k)
    animate(rig,motion,(72,32,30,48,22))
    return rig
