from sculpt_kit import *
def build_hound():
    # Quadruped anatomy: long thorax, muscular scapular area, narrow waist,
    # angular hocks, independent neck and jaw. No gameplay hitbox changes.
    bones={'root':((0,0,0),(0,0,.14),None),'body':((0,.16,.54),(0,-.34,.55),'root'),'neck':((0,-.34,.60),(0,-.56,.76),'body'),'head':((0,-.56,.76),(0,-.82,.65),'neck'),'jaw':((0,-.69,.64),(0,-.94,.60),'head'),'tail1':((0,.64,.52),(0,.84,.63),'body'),'tail2':((0,.84,.63),(.10,1.06,.86),'tail1')}
    legs={}
    for s,k in [(-1,'L'),(1,'R')]:
        for side,y in [('F',-.31),('B',.48)]:
            if side=='F':a=(s*.16,y,.58);b=(s*.20,y+.03,.32);c=(s*.20,y-.075,.07);d=(s*.215,y-.19,.015)
            else:a=(s*.15,y,.52);b=(s*.20,y-.12,.32);c=(s*.18,y+.09,.10);d=(s*.205,y-.01,.014)
            legs[side+k]=[a,b,c,d];bones['leg'+side+k]=(a,b,'body');bones['shin'+side+k]=(b,c,'leg'+side+k);bones['paw'+side+k]=(c,d,'shin'+side+k)
    rig=make_rig('bramble_hound',bones)
    def pelt(v,a,t,g):return grade(mix('#362a23','#70533b',.36+.4*(1-gauss(t,.55,.20))+.08*sin(a*3+t*7)),.62+.49*(1-g))
    path('continuous lupine ribcage and waist',[(0,-.53,.57),(0,-.38,.56),(0,-.11,.53),(0,.17,.49),(0,.38,.51),(0,.56,.52),(0,.66,.51)],[.10,.238,.235,.155,.167,.215,.080],[.105,.246,.216,.135,.148,.197,.095],BARK(),'#695138','body',steps=76,n=60,normal=(0,0,1),relief=.17,paint=pelt)
    for s in [-1,1]:
        path('sculpted shoulder blade '+str(s),[(s*.095,-.44,.65),(s*.172,-.31,.69),(s*.199,-.22,.54),(s*.142,-.30,.37)],[.075,.12,.115,.065],[.063,.095,.088,.046],BARK(),'#725639','body',steps=45,n=36,normal=(s*.7,0,.7),relief=.16)
        path('sculpted haunch fibers '+str(s),[(s*.092,.30,.55),(s*.170,.43,.58),(s*.185,.50,.43),(s*.135,.37,.31)],[.065,.118,.117,.062],[.055,.083,.078,.049],BARK(),'#644a34','body',steps=44,n=32,normal=(s*.8,0,.6),relief=.16)
        # Directional bark plates reinforce the muscle movements rather than
        # cover the body in regular geometric stripes.
        for j in range(4):
            y=-.36+.14*j;z=.66-.036*j
            leaf('overlapping rib scute '+str(s)+'.'+str(j),(s*.10,y,z),(s*.225,y+.11,z-.17),.055-.004*j,BARK(),['#9a754b','#86613d','#705039','#7a5b3b'][j],'body',bend=(s*.055,.018,.027),normal=(s*.8,0,.55),lobe=1,step=23,n=14,thickness=.019)
        for j in range(3):
            x=s*(.10+.055*j);y=.39+.016*j
            leaf('haunch carved fiber '+str(s)+'.'+str(j),(x,y,.66-.021*j),(x+s*.065,y+.12,.48-.04*j),.047,BARK(),['#896740','#795737','#ae8251'][j],'body',bend=(s*.034,.015,.01),normal=(s*.8,0,.6),lobe=1,step=20,n=13,thickness=.017)
    path('continuous neck with throat and scruff',[(0,-.25,.59),(0,-.40,.67),(0,-.56,.72),(0,-.66,.72)],[.185,.184,.158,.115],[.18,.177,.155,.11],BARK(),'#6e5038',lambda v,t:mixbone('body','neck',(t-.12)/.69),steps=44,n=40,normal=(0,0,1),relief=.19,paint=pelt)
    # Wedge and planar canine face, skull narrowing toward nose.
    path('sculpted wolf skull and muzzle',[(0,-.48,.76),(0,-.60,.77),(0,-.72,.726),(0,-.83,.674),(0,-.94,.658),(0,-.997,.663)],[.107,.175,.141,.091,.067,.040],[.11,.155,.122,.066,.054,.046],BARK(),'#9b7751','head',steps=56,n=50,normal=(0,0,1),relief=.10,paint=lambda v,a,t,g:grade(mix('#503723','#a7855b',.32+.52*(1-t)),.75+.35*(1-g)))
    path('separate lower muzzle',[(0,-.62,.664),(0,-.71,.626),(0,-.83,.60),(0,-.96,.617)],[.115,.105,.090,.053],[.052,.054,.043,.026],BARK(),'#7f5d40','jaw',steps=42,n=30,normal=(0,0,1),relief=.10)
    path('dark canine nose',[(0,-.916,.665),(0,-.966,.666),(0,-1.005,.66)],[.055,.075,.048],[.045,.053,.035],CHITIN(),'#362a24','head',steps=25,n=30,normal=(0,0,1),relief=.03)
    # Real slit nostrils, enamel fang curvature, carved mouth and brows.
    for s,k in [(-1,'L'),(1,'R')]:
        ellipsoid('nose nostril '+k,(s*.041,-.987,.674),(.020,.009,.012),MATTE(),'#171510','head',n=18,m=10)
        fissure('muzzle snarl crease '+k,[(s*.061,-.971,.619),(s*.084,-.89,.614),(s*.111,-.76,.642),(s*.090,-.66,.657)],.013,'head','#211912')
        for j in range(3):
            y=-.90+j*.075;x=s*(.067+.011*j);z=.622+.012*j
            path('ivory upper fang '+k+str(j),[(x,y,z),(x+s*.004,y-.007,z-.038-(.020 if j==1 else 0)),(x-s*.007,y+.012,z-.062-(.025 if j==1 else 0))],[.018,.012,.001],[.013,.010,.001],CREAM(),'#dec7a2','head',steps=16,n=13,normal=(0,-1,0),relief=.035)
        # Eyes on front-facing planes angled in toward the nose; brow scute
        # follows the expression and masks off the upper part of the iris.
        eye('golden hound eye '+k,s*.111,-.754,.778,.050,.030,'head','#d9ac38','#251c10')
        leaf('severe angular orbital ridge '+k,(s*.048,-.768,.821),(s*.171,-.646,.837),.055,BARK(),'#b58f5c','head',bend=(s*.025,-.026,.013),normal=(s*.33,-.65,1),lobe=1,step=25,n=14,thickness=.019)
        leaf('facial cheek fur scute '+k,(s*.126,-.68,.77),(s*.18,-.49,.60),.065,BARK(),'#7c5939','head',bend=(s*.047,-.020,.014),normal=(s*.9,-.4,.1),lobe=1,step=25,n=14,thickness=.022)
        # Tall closed angular ears constructed from pointed sculpt contours.
        loft('tall carved ear '+k,[(.79,s*.117,-.55,.049,.055),(.87,s*.142,-.55,.065,.048),(.95,s*.16,-.55,.051,.030),(1.045,s*.196,-.51,.035,.021),(1.115,s*.213,-.50,.003,.003)],BARK(),'#8e6843','head',n=30,m=28,relief=.15)
        leaf('inner shadow ear '+k,(s*.137,-.602,.83),(s*.211,-.522,1.105),.037,MATTE(),'#483326','head',bend=(s*.005,-.015,.004),normal=(0,-1,.25),lobe=1,step=22,n=12,thickness=.008)
    for s,k in [(-1,'L'),(1,'R')]:
        for side in ['F','B']:
            name=side+k;a,b,c,d=map(Vector,legs[name])
            p=a.lerp(b,.44)+Vector((s*.020,.025,.012));q=b.lerp(c,.57)+Vector((s*.008,0,0))
            path('articulated hock and tendon '+name,[a,p,b,q,c,d],[.098,.088,.065,.047,.043,.058],[.080,.066,.051,.035,.032,.032],BARK(),'#755136',lambda v,t:mixbone('leg'+name,'shin'+name,(t-.28)/.30) if t<.68 else mixbone('shin'+name,'paw'+name,(t-.76)/.24),steps=55,n=28,normal=(0,-1,0),relief=.19)
            leaf('leg long dorsal sheath '+name,p+Vector((s*.027,-.023,.008)),q+Vector((s*.025,-.016,-.003)),.037,BARK(),'#ac8050','leg'+name,bend=(s*.022,-.016,.007),normal=(s*.65,-.75,.15),lobe=1,step=22,n=13,thickness=.013)
            for j in range(3):
                x=d.x+s*(j-1)*.034;y=d.y-.033-.01*(j==1);z=.021
                path('root toe and nail '+name+str(j),[(x,d.y+.04,.050),(x,y+.018,z+.008),(x+s*.008,y-.025,z)],[.026,.024,.002],[.025,.017,.002],CREAM(),'#92714a','paw'+name,steps=18,n=13,normal=(0,0,1),relief=.12)
    path('thorned branch tail',[(0,.56,.535),(0,.72,.576),(.025,.85,.67),(.077,.97,.77),(.14,1.05,.88),(.22,1.075,.92)],[.079,.081,.063,.044,.025,.003],[.065,.072,.052,.038,.022,.003],BARK(),'#8c6942',lambda v,t:mixbone('tail1','tail2',(t-.31)/.45),steps=52,n=27,normal=(0,0,1),relief=.22)
    rng=random.Random(1482)
    # Varied, asymmetrical thorn mantle; mineral-wood thorns, bramble leaves,
    # real fern fibers folded against the spine and shoulders.
    for j in range(16):
        y=-.47+j*.071;z=.81-.11*gauss(y,.22,.26);s=-1 if j%2 else 1;x=s*(.035+.05*rng.random())
        p=(x,y,z-.015);q=(x+s*(.04+.035*rng.random()),y+.145+.04*rng.random(),z+.10+.10*rng.random())
        path('long bramble spine '+str(j),[p,Vector(p).lerp(Vector(q),.35)+Vector((s*.018,-.018,.049)),Vector(p).lerp(Vector(q),.72)+Vector((s*.022,-.014,.027)),q],[.036,.035,.019,.002],[.028,.026,.015,.002],BARK(),['#a27a4c','#745337','#91633c'][j%3],'neck' if y<-.31 else 'body',steps=23,n=16,normal=(0,0,1),relief=.18)
        for l in range(2):
            a=Vector(p)+Vector((s*.04*l,0,.015));b=a+Vector((s*(.13+.06*rng.random()),.06+.10*rng.random(),-.055-.05*rng.random()))
            mossier('bramble mantle fern '+str(j)+'.'+str(l),a,b,.036+.012*rng.random(),['#667339','#4b602e','#7b8340','#988345'][(j+l)%4],'neck' if y<-.31 else 'body',bend=(s*.019,0,.025),normal=(s*.5,0,1),segments=16)
    for j in range(5):
        p=(.01+j*.025,.71+j*.071,.63+j*.052);end=(p[0]-.04,p[1]+.10,p[2]+.12)
        leaf('tail thorn vane '+str(j),p,end,.035,BARK(),'#bb8b55','tail1' if j<2 else 'tail2',bend=(0,0,.02),normal=(-.6,0,1),lobe=1,step=17,n=10,thickness=.014)
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(.014*sin(a),0,.013*sin(a)),location=(0,0,.008*sin(a)));pose(rig,'neck',(.026*sin(a-.4),.048*cos(a),.014*sin(a)));pose(rig,'head',(.024*sin(a),-.035*cos(a),.020*sin(a)));pose(rig,'jaw',(.023*(1+sin(a*2)),0,0));pose(rig,'tail1',(.035*sin(a),0,.18*sin(a)));pose(rig,'tail2',(.05*sin(a-.3),0,.25*sin(a-.6)))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.050*sin(a*2),0,.023*sin(a)),location=(0,0,.026*abs(sin(a))));pose(rig,'neck',(-.045*cos(a*2),0,0));pose(rig,'head',(.025*sin(a*2),0,0));pose(rig,'jaw',(.048,0,0));pose(rig,'tail1',(.09*sin(a),0,.16*sin(a)));pose(rig,'tail2',(.12*sin(a-.5),0,.21*sin(a-.3)))
        for s,k in [(-1,'L'),(1,'R')]:
            for side in ['F','B']:
                w=sin(a+(pi if ((s>0)==(side=='F')) else 0));name=side+k
                pose(rig,'leg'+name,(.42*w,0,s*.045*w));pose(rig,'shin'+name,(-.56*max(0,w),0,0));pose(rig,'paw'+name,(.28*max(0,w),0,0))
    def attack(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.27)/.60));pose(rig,'body',(-.10*a+.21*h,0,0),location=(0,-.042*h,-.024*a));pose(rig,'neck',(.17*a-.23*h,0,0));pose(rig,'head',(-.13*a+.16*h,0,0));pose(rig,'jaw',(.50*a-.37*h,0,0));pose(rig,'tail1',(.22*a,0,.12*a));pose(rig,'tail2',(-.15*h,0,.23*h))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'legF'+k,(-.16*a+.22*h,0,0));pose(rig,'shinF'+k,(-.14*a,0,0))
    for name,fn,frames in [('idle',idle,[0,12,24,36,48]),('travel',travel,[0,5,10,15,20,25,30]),('attack',attack,[0,6,12,18,24,30])]:anim(rig,name,frames,fn)
    return rig
