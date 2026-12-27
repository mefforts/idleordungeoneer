"""Cinder Guard. The stoker carries a sickle-handled hammer to free slag."""
from forge import *


VENTS=[(.993,.254),(1.103,.281),(1.213,.293),(1.323,.274),(1.433,.225)]


def helmet():
    # A slightly crushed kettle. One chimney has already been patched with a sleeve.
    turn('kettle','head',[(1.691,0,-.102,.224,.212,.39),(1.748,0,-.147,.318,.279,.68),
         (1.824,0,-.148,.368,.302,.87),(2.041,0,-.149,.402,.34,.94),
         (2.176,0,-.123,.348,.304,1.11),(2.278,0,-.071,.233,.209,1.08),
         (2.318,0,-.064,.107,.125,1.02)],'#914534',iron,23,.074,.67)
    for s,k in SIDES:
        cast('cheek shutter '+k,'head',[(s*.193,-.43,1.691),(s*.293,-.38,1.686),
          (s*.416,-.289,1.842),(s*.376,-.327,2.075),(s*.263,-.478,2.029),
          (s*.306,-.473,1.824)],'#573a3e',iron,.051,rim='#cf8640')
        boss('cheek pin '+k,'head',(s*.348,-.403,1.89),(.024,.028,.026),GOLD,brass,n=10,m=6)
        turn('chimney horn '+k,'head',[(2.052,s*.246,-.089,.101,.109,.41),(2.158,s*.293,-.091,.123,.112,.87),
             (2.25,s*.324,-.069,.106,.087,.96),(2.382,s*.398,-.03,.072,.078,1.12),
             (2.458 if s>0 else 2.406,s*.436,-.007,.066,.061,.92)],COPPER,brass,15,.023,.69)
        ring('pipe fitting '+k,'head',s*.344,-.047,2.302,.125,.127,.066,'#50353c',iron,16)
        ring('pipe lip '+k,'head',s*.435,-.008,2.43 if s>0 else 2.393,.094,.087,.056,GOLD,brass,13)
        boss('smouldering bore '+k,'head',(s*.439,-.003,2.461 if s>0 else 2.417),
             (.072,.071,.018),'#ff6a13',glow,n=12,m=6)
        # Each stack wears a short, flickering pilot light, rising with pressure.
        z=2.461 if s>0 else 2.417
        lick('pilot light '+k,'pilot'+k,(s*.439,-.003,z),.108,.046,-.051*s,s)
    # Raised visor with a hollow slit set deeply under a winged brow.
    keep(lens('visor','head',0,-.473,1.922,.346,.148,PITCH,black,tilt=.011,power=-.86,deep=.041))
    keep(lens('molten horizon','head',0,-.511,1.927,.271,.064,FIRE,glow,tilt=.022,deep=.021))
    keep(lens('white horizon','head',0,-.538,1.927,.228,.035,'#fce79c',hot,tilt=.021,deep=.018))
    keep(plate('gaze','head',-.565,[(-.054,1.925),(-.018,1.994),(.022,1.925),(-.018,1.856)],PITCH,black,.008))
    keep(plate('pupil','head',-.579,[(-.032,1.927),(-.018,1.968),(-.008,1.927),(-.018,1.89)],
         '#fff79e',hot,.004))
    seam('beaten metal brim','head',[(-.401,-.284,2.031),(-.292,-.44,2.065),(-.104,-.516,2.04),
         (.043,-.539,2.009),(.267,-.458,2.067),(.412,-.287,2.023)],
         [.026,.066,.055,.056,.068,.028],'#b35730',brass,n=11,steps=16)
    # Dented sealing strip on one side. Three old chisel nicks interrupt the brass.
    seam('turned return','head',[(-.384,-.281,2.078),(-.284,-.446,2.119),(-.097,-.515,2.095),
         (.044,-.533,2.056),(.283,-.439,2.123),(.399,-.277,2.079)],
         [.009,.013,.014,.015,.013,.008],'#df9750',brass,n=7,steps=17)
    for i in range(3):
        seam('tool nick '+str(i),'head',[(.113+.047*i,-.454,2.134),(.15+.052*i,-.427,2.193),
            (.158+.052*i,-.398,2.217)],[.002,.011,.002],'#4c262c',iron,n=5)
    plate('stoker faceplate','head',-.447,[(-.261,1.812),(-.165,1.701),(0,1.658),(.158,1.706),
          (.257,1.811),(.05,1.772)],'#482938',iron,.065,rim='#c88344')
    seam('cap weld','head',[(.023,-.503,2.024),(.024,-.432,2.174),(.014,-.253,2.292),
         (0,-.08,2.318),(0,.163,2.235),(0,.238,2.043)],
         [.009,.03,.027,.031,.026,.015],'#c98247',brass,n=7,steps=15,normal=(1,0,0))
    for j in range(3):
        boss('crown rivet '+str(j),'head',(-.174+.066*j,-.428-.023*j,2.133),(.021,.018,.019),
             '#ebb474',brass,n=9,m=5)


def body():
    turn('kiln','chest',[(.575,0,0,.263,.247,.46),(.733,0,.02,.437,.341,.73),
         (.952,0,.011,.527,.41,.98),(1.223,0,.023,.556,.465,1.06),(1.395,0,.054,.521,.409,1.03),
         (1.572,0,.031,.499,.372,.97),(1.71,0,.03,.391,.32,.93),(1.797,0,0,.304,.251,.71)],
         '#824031',iron,24,.03,.88)
    ring('broad neck guard','chest',0,-.043,1.702,.427,.364,.156,'#66383a',iron,20)
    ring('fired neck seam','chest',0,-.043,1.717,.439,.384,.065,'#d58942',brass,20)
    ring('oxhide belt','hips',0,0,.766,.469,.381,.178,'#41202a',leather,20)
    ring('clinker catch','hips',0,0,.861,.508,.407,.092,COPPER,brass,20)
    plate('belt plate','hips',-.396,[(-.152,.801),(-.126,.684),(.103,.668),
         (.144,.797),(.057,.865),(-.108,.865)],COPPER,brass,.047,rim=GOLD)
    plate('belt buckle','hips',-.454,[(-.066,.767),(-.011,.818),(.057,.757),(-.014,.714)],IRON,iron,.019)
    keep(lens('recess','chest',0,-.418,1.219,.355,.341,PITCH,black,tilt=.005,power=-.84,deep=.043))
    pressure_grille(VENTS,-.465)
    for s,k in SIDES:
        seam('cast arch '+k,'chest',[(.005*s,-.432,.892),(.228*s,-.458,.941),(.335*s,-.457,1.075),
             (.346*s,-.456,1.274),(.281*s,-.443,1.457),(.177*s,-.424,1.533),(.002*s,-.408,1.581)],
             [.027,.038,.046,.047,.046,.048,.035],'#ba6335',brass,steps=19,n=10)
        for j in [0,2,4]:
            z,w=VENTS[j]
            boss('vent pin '+k+str(j),'chest',(s*(w+.044),-.483,z+.033),(.024,.029,.022),
                 GOLD,brass,n=10,m=6)
        cast('side plate '+k,'chest',[(s*.286,-.339,1.495),(s*.416,-.283,1.558),
            (s*.518,-.173,1.324),(s*.493,-.161,.966),(s*.451,-.244,.861),
            (s*.348,-.345,1.041),(s*.379,-.398,1.242)],
            '#442638',iron,.047,(s*.71,-.69,0),rim='#ae6740')
        for j in range(2):
            boss('flank stud '+k+str(j),'chest',(s*(.417-.013*j),-.32,1.061+.348*j),
                 (.026,.028,.026),GOLD,brass,n=9,m=5)
        # Thick heat-resistant leather hanging over the hip. The gusset
        # follows the thigh and the two layers flex about the belt seam.
        cast('split apron '+k,'apron'+k,[(s*.082,-.349,.736),(s*.15,-.356,.478),
             (s*.271,-.31,.51),(s*.386,-.266,.462),(s*.523,-.165,.604),(s*.451,-.168,.816),
             (s*.289,-.317,.799)],'#842e26',leather,.047,rim='#ca6f39')
        seam('belt suspension '+k,'hips',[(s*.363,-.293,.892),(s*.395,-.296,.785),
             (s*.408,-.274,.668)],[.02,.044,.024],'#ce8743',brass)
        seam('apron welt '+k,'apron'+k,[(s*.124,-.366,.544),(s*.27,-.359,.576),
            (s*.373,-.304,.531),(s*.486,-.218,.624)],
            [.004,.014,.014,.004],'#e89b55',leather,n=7)
        for i in range(3):
            seam('mended seam '+k+str(i),'apron'+k,[(s*(.182+.047*i),-.392,.691),
                (s*(.199+.047*i),-.394,.645)],[.007,.011],'#da9b61',leather,n=6,steps=3)
        # Bellows hose with exposed copper collars, swept around the back.
        seam('bellows hose '+k,'chest',[(s*.113,.358,1.52),(s*.193,.53,1.407),(s*.365,.5,1.26),
             (s*.482,.334,1.094),(s*.506,.114,1.038)],
             [.076,.087,.081,.077,.061],'#543037',coal,n=12,steps=14)
        for i,(x,y,z) in enumerate([(.171,.508,1.432),(.457,.37,1.131)]):
            boss('nozzle '+k+str(i),'chest',(s*x,y,z),(.104,.106,.099),COPPER,brass,n=12,m=7)
    cast('bellows door','chest',[(-.214,.403,1.43),(-.211,.434,.952),(0,.394,.865),
        (.199,.412,.957),(.216,.418,1.43),(0,.366,1.542)],'#482538',iron,.147,(0,1,.03),rim=COPPER)
    for j in range(3):
        z=1.054+j*.126
        seam('back slit '+str(j),'chest',[(-.127,.49,z),(0,.565,z+.048),(.119,.492,z)],
             [.007,.034,.011],FIRE,glow)


def bell(s,k):
    a='arm'+k;fore='fore'+k
    x=s*.635
    boss('rounded shoulder '+k,a,(x,.058,1.505),(.281,.271,.253),'#633134',iron,n=18,m=10)
    turn('bell '+k,a,[(1.227,s*.701,.004,.204,.237,.54),(1.289,s*.707,.001,.227,.253,.88),
         (1.426,s*.68,.034,.247,.271,.93),(1.577,x,.039,.262,.289,1.1),(1.667,x,.032,.224,.243,.92)],
         '#743832',iron,18)
    ring('flared cap '+k,a,x,.037,1.641,.281,.291,.114,'#c77c3e',brass,18)
    ring('inner flange '+k,a,x,.036,1.716,.227,.213,.102,'#724135',iron,18)
    # Sunken cap with an old keyway and two opposing lugs.
    ring('keyway surround '+k,a,x,.036,1.772,.159,.158,.037,'#492d31',iron,13)
    boss('valve head '+k,a,(x,.036,1.796),(.079,.077,.036),'#d4914a',brass,n=10,m=6)
    seam('valve slot '+k,a,[(x-.053,-.009,1.819),(x,.036,1.832),(x+.053,.08,1.819)],
         [.009,.015,.008],'#462334',iron,n=7,normal=(0,0,1))
    for i in [-1,1]:
        boss('lug '+k+str(i),a,(x+.138*i,.034,1.775),(.057,.04,.039),'#a76239',brass,n=10,m=6)
    if s<0:
        # A pressure gauge and moving bronze needle explain the ignition tell.
        boss('clock housing',a,(-.681,-.23,1.528),(.195,.117,.201),'#c48549',brass,n=18,m=12)
        lens('clock well',a,-.68,-.358,1.546,.149,.146,'#eaba71',brass,tilt=.035,power=-1,deep=.017)
        for i in range(5):
            u=i*pi*.24
            boss('graduation '+str(i),a,(-.68+.119*cos(u),-.371+.033*sin(u),1.546+.117*sin(u)),
                 (.011,.015,.018),'#7a2c21' if i==0 else '#473040',iron,n=8,m=5)
        plate('gauge needle','needle',-.393,[(-.686,1.52),(-.701,1.556),(-.69,1.672),(-.659,1.546)],
             '#8c1318',iron,.013)
        boss('needle pivot',a,(-.68,-.409,1.546),(.026,.03,.026),PURPLE,iron,n=9,m=6)
    else:
        cast('braced bell',a,[(.446,-.203,1.573),(.602,-.244,1.681),(.823,-.188,1.596),
             (.909,-.092,1.462),(.741,-.26,1.293),(.557,-.241,1.379)],'#44263b',iron,.1,rim='#df984c')
        plate('diamond stamp',a,-.338,[(.578,1.491),(.678,1.597),(.762,1.494),(.657,1.395)],
              '#c18445',brass,.037,rim=GOLD)
    p=(s*.749,-.031,1.236)
    q=(s*(.853 if s>0 else .762),-.367,.905)
    sk.path('upper arm '+k,[(x,.069,1.507),(s*.702,.071,1.326),p],
        [.172,.191,.157],[.167,.17,.152],coal(),PITCH,a,n=14,steps=9,paint=charred)
    sk.path('long glove '+k,[p,(s*.753,-.158,1.097),q],
        [.142,.19,.13],[.135,.191,.132],iron(),'#382439',fore,n=14,steps=11)
    boss('elbow '+k,fore,p,(.162,.161,.172),'#6f3834',iron)
    cast('vambrace '+k,fore,[(s*.561,-.318,1.178),(s*.694,-.266,1.32),
         (s*.892,-.227,1.211),(s*.924,-.364,.997),(s*.726,-.459,.933)],
         '#6b3837',iron,.069,(0,-1,.31),rim=COPPER)
    ring('wrist '+k,fore,s*(.828 if s>0 else .762),-.31,1.051 if s>0 else .991,.194,.187,.093,'#d0823c',brass,15)


def mallet():
    x=.922;y=-.55;b='handR'
    seam('hammer haft',b,[(.656,-.365,1.301),(.781,-.412,1.126),(.855,-.492,.854),
         (.901,-.512,.574),(.939,-.557,.265)], [.065,.063,.068,.07,.089],'#573036',leather,n=12,steps=11)
    boss('haft pommel',b,(.66,-.369,1.297),(.094,.084,.108),'#d0803d',brass)
    ring('haft collar',b,.895,-.525,.636,.096,.093,.091,'#d5803b',brass,14)
    turn('slag hammer',b,[(.173,x,y,.228,.142,.43),(.213,x,y,.267,.199,.89),
         (.302,x,y,.289,.211,.91),(.46,x,y,.269,.188,1.07),(.561,x,y,.249,.163,1.08),
         (.621,x,y,.129,.125,.79)],'#453047',iron,16,.043,.47)
    for s,k in SIDES:
        cast('hammer striking face '+k,b,[(x+s*.23,y-.194,.172),(x+s*.266,y-.221,.315),
            (x+s*.238,y-.167,.539),(x+s*.212,y+.152,.533),(x+s*.24,y+.176,.248),
            (x+s*.209,y+.157,.163)],'#905340',brass,.119,(s,0,0),rim='#e1a351')
        cast('hammer ferrule '+k,b,[(x+s*.207,y-.157,.173),(x+s*.213,y-.23,.354),
             (x+s*.169,y-.177,.514),(x+s*.113,y-.191,.541),(x+s*.126,y-.233,.211)],
             '#61313a',iron,.044,rim='#c8793d')
    plate('hammer stamp',b,-.751,[(.758,.403),(.901,.515),(1.085,.411),(.933,.383)],'#6f3b33',brass,.026,rim='#c47735')
    plate('cast mark',b,-.792,[(.887,.438),(.919,.477),(.953,.438),(.919,.404)],GOLD,brass,.008)
    keep(lens('split face',b,x,-.789,.339,.236,.05,'#ff7421',glow,power=-.41))
    keep(lens('edge of the hammer',b,x,-.802,.341,.216,.017,'#ffda74',hot,power=-.25))


def anchors(s):
    return ((s*.214,0,.794),(s*.312,-.085,.457),(s*.318,-.009,.179),
            (s*.353,-.39,.087),(s*.465,.02,1.509),(s*.749,-.031,1.236),
            (s*(.812 if s>0 else .762),-.367,.905),(s*.827,-.49,.721))


def controls():
    bones={'hips':((0,0,.61),(0,0,.84),None),
           'chest':((0,0,.799),(0,0,1.703),'hips'),'head':((0,-.108,1.707),(0,-.142,2.174),'chest')}
    for s,k in SIDES:
        define_walk(bones,s,k,*anchors(s))
        z=2.461 if s>0 else 2.417
        bones['pilot'+k]=((s*.439,-.003,z),(s*.439,-.003,z+.14),'head')
        bones['apron'+k]=((s*.269,-.307,.781),(s*.291,-.322,.46),'hips')
    bones['grip']=((-.76,-.529,.852),(-.755,-.559,.712),'handL')
    bones['needle']=((-.68,-.37,1.546),(-.68,-.37,1.65),'armL')
    for j,(z,w) in enumerate(VENTS):
        bones['vent'+str(j)]=((0,-.485,z+.063),(0,-.493,z+.02),'chest')
    return sk.make_rig('cinder_guard',bones)


def motion(rig,label,t):
    phase=t*TAU
    walk=label=='travel'
    step=sin(phase) if walk else 0
    breath=sin(phase) if label in ('idle','travel') else 0
    # The raised hand calls up pressure. The other hand swings the mallet.
    load=pulse(t,.415,.446) if label=='attack' else 0
    blow=pulse(t,.786,.297) if label=='attack' else 0
    heat=smooth(t/.776)*(1-.23*smooth((t-.845)/.155)) if label=='invocation' else 0
    stun=pulse(t,.32,.47) if label=='stagger' else 0
    bend(rig,'chest',-.033*breath+.146*load-.154*blow+.092*heat+.143*stun,
        .054*step-.073*load+.123*blow+.151*stun,
        .095*step-.249*load+.307*blow-.141*heat,
        shift=(-.027*step,.022*load-.062*blow,.019*breath+.025*abs(step)-.066*blow))
    bend(rig,'head',-.075+.048*breath-.115*blow-.092*heat+.266*stun,-.052*step-.132*stun,
         -.046*breath+.155*load-.242*blow+.101*heat)
    for s,k in SIDES:
        gait(rig,s,k,t,walk,.233,.1,.28)
        bend(rig,'apron'+k,-.388*max(0,step*s)-.154*heat,.052*step)
        pilot=.42+.18*sin(phase*3+s)+.91*heat+.46*load
        bend(rig,'pilot'+k,.086*sin(phase*2+s),.307*cos(phase*2+s),scale=(.94,pilot,.97))
        hammer=1 if s>0 else 0
        mitt=1-hammer
        bend(rig,'arm'+k,.241*step*s-.031*breath-.704*load*hammer-.288*blow*hammer-.639*heat*mitt+.174*load*mitt,
             -s*(.043*breath+.356*load+.281*heat-.202*blow*hammer+.292*stun),
             s*(.06*step+.167*heat+.173*load))
        bend(rig,'fore'+k,-.128*step*s-.932*load*hammer+.207*blow*hammer-.895*heat*mitt-.48*load*mitt,
             s*(.034*breath-.156*load+.138*stun))
        bend(rig,'hand'+k,.029*breath-.56*load*hammer+.13*blow*hammer+.345*heat*mitt,
             s*(.033*step-.341*heat*mitt),s*(.04*breath+.224*load-.148*blow),
             shift=(.031*hammer,0,.057*hammer-.066*blow*hammer))
    bend(rig,'grip',.104*breath+.758*heat-.184*stun)
    bend(rig,'needle',0,-.88+.19*breath+1.865*heat+1.21*load-.388*blow)
    for j in range(5):
        damp=.112*breath+.071*step
        bend(rig,'vent'+str(j),damp -1.287*heat-.259*load+.465*blow+.544*stun)


def build():
    rig=controls()
    body();helmet();mallet()
    for s,k in SIDES:
        hip,knee,heel,*_=anchors(s)
        strut(s,k,(hip,knee,heel),[.147,.161,.137])
        x=s*.308
        plate('knee '+k,'shin'+k,-.21,[(x-.151,.498),(x,.593),(x+.16,.484),
              (x+.12,.332),(x,.294),(x-.131,.339)],'#814236',iron,.079,rim='#c78447')
        plate('knee patch '+k,'shin'+k,-.29,[(x-.046,.444),(x,.496),(x+.046,.444),(x,.381)],
              '#653439',iron,.016,rim='#bc6439')
        boot(k,s,heel,1.035)
        bell(s,k)
        glove(s,k,(s*(.823 if s>0 else .758),-.457,.913 if s>0 else .826),.964 if s>0 else 1.09,s<0)
    animate(rig,motion,(74,30,32,48,20))
    return rig
