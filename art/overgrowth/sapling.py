from sculpt_kit import *
def build_sapling():
    # Lean, wind-twisted silhouette; the bone structure follows the living trunk.
    bones={'root':((0,0,0),(0,0,.14),None),'body':((0,.02,.37),(.03,.01,.93),'root'),'head':((.015,-.03,.96),(-.035,-.015,1.28),'body'),'crown':((-.035,0,1.23),(-.08,.015,1.60),'head')}
    limb={}
    for s,k in [(-1,'L'),(1,'R')]:
        sh=(s*.15,.015,.94);el=(s*.34,-.015,.69+.035*s);wr=(s*.44,-.12,.46+.06*s);hand=(s*.47,-.17,.39+.06*s)
        hip=(s*.10,.01,.44);knee=(s*.14,-.055,.22);heel=(s*.19,.025,.075);tip=(s*.21,-.18,.018)
        limb[k]=sh,el,wr,hand,hip,knee,heel,tip
        bones['arm'+k]=(sh,el,'body');bones['fore'+k]=(el,wr,'arm'+k);bones['hand'+k]=(wr,hand,'fore'+k)
        bones['thigh'+k]=(hip,knee,'root');bones['shin'+k]=(knee,heel,'thigh'+k);bones['foot'+k]=(heel,tip,'shin'+k)
    rig=make_rig('walking_sapling',bones)
    def twist(x,y,z,a,t):
        return (x+.018*sin(z*12+a*2),y+.009*cos(z*17+a*4),z+.008*sin(a*4+t*12))
    def bodypaint(v,a,t,g):
        return grade(mix('#453121','#866447',.25+.5*t+.14*sin(a*3+t*6)),.76+.40*(1-g))
    loft('twisted contiguous trunk',[(.30,-.015,.025,.065,.078),(.40,-.015,.013,.142,.112),(.54,.016,.015,.113,.093),(.69,.046,.021,.11,.105),(.82,.07,.017,.172,.128),(.93,.023,.015,.215,.125),(1.02,-.018,.015,.108,.085),(1.10,-.035,.01,.071,.068)],BARK(),'#846345','body',n=60,m=56,sculpt=twist,relief=.21,paint=bodypaint)
    # Intertwining buttress muscles and pointed bark collar.
    for s in [-1,1]:
        path('interlocking trunk rib '+str(s),[(s*.065,-.053,.38),(s*.114,-.078,.54),(s*.045+.05,-.104,.70),(s*.113+.03,-.12,.83),(s*.177,-.043,.95)],[.039,.065,.057,.070,.027],[.030,.041,.038,.037,.014],BARK(),'#806041','body',steps=42,n=24,relief=.24)
        for j in range(3):
            z=.57+j*.115
            leaf('carved layered trunk flake '+str(s)+'.'+str(j),(s*.045+.04,-.126,z+.125),(s*.123+.02,-.112,z-.012),.044,BARK(),['#aa875c','#73573e','#c6a16f'][j],'body',bend=(s*.025,-.023,.015),normal=(s*.4,-.8,.2),lobe=1,step=22,n=12,thickness=.018)
        fissure('black twisting hollow '+str(s),[(s*.045,-.132,.76),(s*.075,-.143,.68),(s*.029+.05,-.118,.58),(s*.047,-.102,.48)],.014,'body','#34251c')
        leaf('shoulder bark shell '+str(s),(s*.09,-.025,.99),(s*.26,-.02,.80),.072,BARK(),'#9c794f','arm'+('L' if s<0 else 'R'),bend=(s*.044,-.043,.019),normal=(s*.6,-.8,.2),lobe=1,step=23,n=13,thickness=.023)
    # Twisted asymmetrical carved mask, elongated crown and sharp cheek planes.
    loft('face continuous weathered heartwood',[(.90,-.018,-.006,.055,.064),(.98,-.02,-.025,.10,.095),(1.08,-.02,-.04,.146,.107),(1.18,-.032,-.023,.149,.118),(1.29,-.044,-.02,.106,.089),(1.36,-.065,-.012,.065,.052),(1.41,-.081,-.008,.013,.013)],BARK(),'#b28b61','head',n=60,m=48,relief=.125,sculpt=twist,paint=lambda v,a,t,g:grade(mix('#745439','#b89970',.68-.18*t),.83+.26*(1-g)))
    for s,k in [(-1,'L'),(1,'R')]:
        x=-.029+s*.070;z=1.175+s*.009
        eye('angular moss amber lantern '+k,x,-.132,z,.038,.047,'head','#c0ac42','#1f2719')
        leaf('angular frowning upper brow '+k,(x-s*.036,-.126,z+.057),(x+s*.073,-.091,z+.032),.033,BARK(),'#8e6c4c','head',bend=(s*.019,-.044,.019),normal=(0,-1,.3),lobe=1,step=22,n=13,thickness=.016)
        leaf('sweeping cheek plane '+k,(x+s*.045,-.089,z+.004),(x-s*.022,-.11,z-.102),.040,BARK(),'#ad8a58','head',bend=(s*.020,-.031,-.003),normal=(s*.35,-1,0),lobe=1,step=25,n=13,thickness=.019)
        leaf('torn bark ear '+k,(x+s*.045,-.005,z+.025),(x+s*.157,.018,z+.124+.03*s),.050,BARK(),'#997145','head',bend=(s*.019,-.009,-.012),normal=(s*.4,-1,0),lobe=1,step=20,n=12,thickness=.014)
    path('severe hooked ridgeline nose',[(-.031,-.125,1.249),(-.021,-.152,1.173),(-.019,-.175,1.126),(-.041,-.141,1.112)],[.017,.027,.034,.016],[.014,.022,.029,.009],BARK(),'#bc9364','head',steps=30,n=22,relief=.10)
    fissure('crooked dark mouth',[(-.107,-.112,1.058),(-.066,-.137,1.041),(.010,-.145,1.049),(.047,-.116,1.074)],.012,'head','#211b14')
    path('jaw carved lip',[(-.11,-.10,1.044),(-.06,-.138,1.021),(.003,-.135,1.024),(.049,-.107,1.056)],[.006,.021,.017,.003],[.008,.012,.010,.002],BARK(),'#a8865e','head',steps=26,n=16,relief=.07)
    # Long arms with continuous weighted skin, distinct root tendons, bony knuckles.
    for s,k in [(-1,'L'),(1,'R')]:
        sh,el,wr,ha,hip,knee,heel,tip=map(Vector,limb[k])
        path('long branch with flexed elbow '+k,[sh,sh.lerp(el,.47)+Vector((s*.034,-.015,.01)),el,el.lerp(wr,.5)+Vector((s*.032,-.005,-.012)),wr,ha],[.086,.076,.054,.076,.043,.034],[.078,.063,.052,.053,.036,.028],BARK(),'#7f5e3d',lambda v,t:mixbone('arm'+k,'fore'+k,(t-.30)/.25) if t<.65 else mixbone('fore'+k,'hand'+k,(t-.73)/.22),steps=48,n=28,relief=.25)
        for j in range(2):
            p=el.lerp(wr,.15+j*.31)+Vector((s*.021,-.037,.012));q=el.lerp(wr,.66+j*.25)+Vector((s*.014,-.02,-.009))
            leaf('forearm overlapping splinter '+k+str(j),p,q,.034,BARK(),'#a98959','fore'+k,bend=(s*.019,-.018,.008),normal=(s*.3,-.9,0),lobe=1,step=19,n=10)
        for j in range(4):
            p=ha+Vector((s*(j-1.5)*.017,-.012,0));q=p+Vector((s*(.065+.012*j),-.021-.011*j,-.071+.009*j));r=q+Vector((-s*.021,-.038,-.025))
            path('carved root claw '+k+str(j),[p,p.lerp(q,.5)+Vector((s*.022,0,.006)),q,r],[.021,.017,.012,.001],[.018,.016,.010,.001],BARK(),'#9c784b','hand'+k,steps=23,n=12,relief=.17)
        path('knotted articulated root leg '+k,[hip,hip.lerp(knee,.5)+Vector((s*.022,.019,0)),knee,knee.lerp(heel,.52)+Vector((s*.025,.01,0)),heel],[.077,.067,.050,.044,.049],[.071,.066,.045,.039,.044],BARK(),'#71543b',lambda v,t:mixbone('thigh'+k,'shin'+k,(t-.33)/.28),steps=40,n=23,relief=.22)
        for j in range(4):
            p=heel+Vector((s*(j-1.5)*.021,-.010,-.018));q=tip+Vector((s*(j-1.5)*.047,-.012*sin(j*2),0));r=p.lerp(q,.53)+Vector((s*.018,-.03,.021))
            path('splayed root toe '+k+str(j),[p,r,q],[.035,.026,.002],[.025,.021,.002],BARK(),'#926d46','foot'+k,steps=24,n=16,normal=(0,0,1),relief=.20)
    # Signature russet crown: branches interlock and carry distinctly shaped leaves.
    branches=[[(-.05,.013,1.30),(-.17,.038,1.42),(-.25,.08,1.52),(-.35,.1,1.48)],[(-.04,.02,1.34),(.055,.076,1.50),(.20,.125,1.56),(.29,.13,1.50)],[(-.053,-.005,1.33),(-.10,-.049,1.52),(-.055,-.025,1.62),(-.025,-.02,1.67)],[(-.033,.05,1.32),(.01,.19,1.45),(-.08,.26,1.54),(-.17,.23,1.58)]]
    rng=random.Random(572)
    for i,br in enumerate(branches):
        twig('windbent crown bough '+str(i),br,.048,'#85603a','crown',n=19)
        for j in range(6):
            p=Vector(br[1]).lerp(Vector(br[-1]),.14+.15*j);angle=i*1.6+j*2.05;delta=Vector((cos(angle)*(.10+.02*rng.random()),sin(angle)*.11,.04+.11*rng.random()))
            end=p+delta;twig('crown petiole '+str(i)+'.'+str(j),[p,p.lerp(end,.25),p.lerp(end,.58),end],.010,'#9e6e36','crown')
            a=end; b=end+delta.normalized()*(.12+.055*rng.random())+Vector((0,0,.025))
            leaf('russet maple blade '+str(i)+'.'+str(j),a,b,.065+.012*rng.random(),MOSS(),['#b35f28','#d1943e','#877c37','#a64a25','#b98837'][(j+i)%5],'crown',bend=(.015*sin(angle),.025*cos(angle),.02),normal=(0,-.5,1),lobe=3,step=25,n=12,thickness=.004)
    for i in range(11):
        s=-1 if i%2 else 1;z=.80+.21*(i%5)/4;x=s*(.058+.026*(i%3));y=.075+.045*sin(i)
        mossier('moss weathering in shoulder crevices '+str(i),(x,y,z),(x+s*.074,y-.02,z-.115),.036,['#666f36','#8b8c42','#5d6c38'][i%3],'body',bend=(s*.02,.024,.01),normal=(s*.4,1,.3),segments=16)
    mushroom('small autumn fungi',-.15,.075,.86,.048,.065,'body','#a35f32')
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(.025*sin(a),0,.036*sin(a)));pose(rig,'head',(.033*sin(a-.5),.025*cos(a),-.020*sin(a)));pose(rig,'crown',(.08*sin(a-.7),.06*cos(a),.045*sin(a)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.03*sin(a),0,s*.030*sin(a)));pose(rig,'fore'+k,(-.04*sin(a),0,0))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.045*sin(a*2),0,.061*sin(a)),location=(0,0,.027*(.5+.5*cos(a*2))));pose(rig,'head',(-.025*cos(a),0,-.041*sin(a)));pose(rig,'crown',(.095*sin(a-.7),.07*cos(a),.06*sin(a-.4)))
        for s,k in [(-1,'L'),(1,'R')]:
            v=sin(a+(pi if s>0 else 0));pose(rig,'thigh'+k,(.40*v,0,s*.04*v));pose(rig,'shin'+k,(-.53*max(0,v),0,0));pose(rig,'foot'+k,(.27*max(0,v),0,0));pose(rig,'arm'+k,(-.33*v,0,s*.08*v));pose(rig,'fore'+k,(.15+.12*v,0,0));pose(rig,'hand'+k,(-.12*v,0,0))
    def attack(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.32)/.52));pose(rig,'body',(-.12*a+.18*h,0,-.40*a+.68*h));pose(rig,'head',(.10*a-.16*h,0,.15*a-.22*h));pose(rig,'crown',(.21*a-.26*h,0,.11*a-.18*h));pose(rig,'armR',(-.65*a+.52*h,0,-.82*a+1.11*h));pose(rig,'foreR',(.48*a-.72*h,0,.11*h));pose(rig,'handR',(.3*a-.4*h,0,0));pose(rig,'armL',(.24*a,0,.23*a))
    for name,fn,frames in [('idle',idle,[0,12,24,36,48]),('travel',travel,[0,5,10,15,20,25,30]),('attack',attack,[0,6,12,18,24,30])]:anim(rig,name,frames,fn)
    return rig
