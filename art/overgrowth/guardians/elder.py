"""Elder Grove: an ancestral rooted titan, sculpted like a living old-growth
tree whose trunk, canopy, roots, hands and face each have their own anatomy."""
import os,sys
_helper=os.path.join(os.path.dirname(__file__),'../overgrowth');sys.path.insert(0,_helper if os.path.exists(_helper+'/sculpt_kit.py') else os.path.dirname(os.path.dirname(__file__)))
from sculpt_kit import *
from grove import leaf_spray,LEAF,rock
import sculpt_kit as sk
from mathutils import Matrix
def build_elder():
    bones={'root':((0,0,0),(0,0,.24),None),'body':((0,.06,.52),(0,.02,1.72),'root'),'spine':((0,.02,1.70),(-.04,.035,2.72),'body'),'head':((-.04,.035,2.68),(-.06,-.02,3.22),'spine'),'crown':((-.06,.04,3.2),(-.10,.04,4.25),'head')}
    limb={};rootpts={}
    for j in range(8):
        a=j*2.399;rr=1.08+.16*sin(j*1.7);p=Vector((cos(a)*.31,sin(a)*.29,.72));b=Vector((cos(a)*.64,sin(a)*.61,.28));c=Vector((cos(a)*rr,sin(a)*rr*.87,.02));rootpts[j]=p,b,c
        bones['rootleg'+str(j)]=(p,b,'root');bones['roottip'+str(j)]=(b,c,'rootleg'+str(j))
    for s,k in [(-1,'L'),(1,'R')]:
        sh=(s*.56,.02,2.56);el=(s*.92,-.035,1.98);wr=(s*1.12,-.23,1.34);ha=(s*1.20,-.30,1.10);limb[k]=sh,el,wr,ha
        bones['arm'+k]=(sh,el,'spine');bones['fore'+k]=(el,wr,'arm'+k);bones['hand'+k]=(wr,ha,'fore'+k)
        for j in range(4):
            a=(ha[0]+s*(j-1.5)*.069,ha[1]-.032,ha[2]+.02);b=(a[0]+s*(.085+.009*j),a[1]-.058,a[2]-.25+.026*j);c=(b[0]-s*.046,b[1]-.16,b[2]-.11)
            bones['digit'+k+str(j)]=(a,b,'hand'+k);bones['tip'+k+str(j)]=(b,c,'digit'+k+str(j))
        a=(ha[0]-s*.14,ha[1]-.09,ha[2]+.10);b=(a[0]-s*.13,a[1]-.085,a[2]-.156);c=(b[0]+s*.048,b[1]-.10,b[2]-.065)
        bones['thumb'+k]=(a,b,'hand'+k);bones['thumbtip'+k]=(b,c,'thumb'+k)
    rig=make_rig('elder_grove',bones)
    def paint(v,a,t,g):return grade(mix('#382e24','#96774f',.38+.33*t+.14*sin(a*3+t*11)),.73+.42*(1-g))
    def rp(label,points,r,bone,color='#806244',n=26,steps=52):
        return path(label,points,[r,r*.84,r*.47,.002],[r*.82,r*.68,r*.38,.002],BARK(),color,bone,steps=steps,n=n,normal=(0,0,1),relief=.26,paint=paint)
    # Heavy weathered continuous trunk. Body has a twisted taper rather
    # than a collection of obvious separate volumes.
    loft('ancient continuous twisted trunk',[(.20,0,.025,.34,.25),(.40,-.02,.055,.53,.41),(.68,-.03,.045,.46,.35),(.98,.045,.06,.39,.31),(1.24,.08,.055,.345,.30),(1.56,.055,.035,.40,.335),(1.89,.015,.02,.51,.37),(2.20,-.02,.025,.67,.40),(2.43,-.03,.03,.67,.35),(2.65,-.035,.03,.44,.27),(2.82,-.07,.02,.22,.17),(2.99,-.04,.02,.14,.135)],BARK(),'#826344',lambda v,t:mixbone('body','spine',(t-.38)/.42),n=92,m=110,relief=.31,paint=paint,sculpt=lambda x,y,z,a,t:(x+.033*sin(a*3+t*11),y+.018*cos(a*7+t*9),z+.019*sin(a*5+t*7)))
    # Many independent massive exposed roots spread into a broad living base.
    for j,(p,b,c) in rootpts.items():
        a=j*2.399;mid=p.lerp(b,.51)+Vector((cos(a+.23)*.084,sin(a+.23)*.078,.07));q=b.lerp(c,.62)+Vector((cos(a-.1)*.055,sin(a-.1)*.042,.05))
        path('living root buttress '+str(j),[p,mid,b,q,c],[.21,.20,.145,.098,.003],[.16,.16,.122,.082,.003],BARK(),'#7c5a3a',lambda v,t,j=j:mixbone('rootleg'+str(j),'roottip'+str(j),(t-.33)/.37),steps=69,n=38,normal=(0,0,1),relief=.31,paint=paint)
        for l in range(2):
            end=c+Vector((cos(a+l*.4-.2)*.15,sin(a+l*.4-.2)*.14,.008))
            rp('root branchlet '+str(j)+'.'+str(l),[b,b.lerp(c,.53)+Vector((cos(a)*.07,sin(a)*.065,.02)),c.lerp(end,.45),end],.070,'roottip'+str(j),'#94734a',n=17,steps=32)
        # Broad buttress tendon continues up into trunk and weaves around a
        # lower torso root, preserving a visually unified trunk base.
        p2=Vector((cos(a+.15)*.23,sin(a+.15)*.23,1.55+.16*sin(a)))
        rp('ascending trunk root '+str(j),[p2,Vector((cos(a+.2)*.35,sin(a+.2)*.30,1.13)),p+Vector((cos(a)*.09,sin(a)*.07,.10)),b+Vector((0,0,.028))],.145,'body','#a07b4b',n=32,steps=62)
    # Chest root musculature: thick vines curve around the sternum and
    # separate ancient shoulder planes. The central heart is a restrained
    # luminous amber/green interior, not a combat marker.
    heartmat=material('Elder Grove • living green heartwood',.78,0,.055)
    loft('deep heartwood enclosed cavity',[(1.52,0,-.307,.10,.045),(1.72,.00,-.338,.195,.064),(1.94,-.012,-.37,.25,.080),(2.13,-.028,-.38,.22,.061),(2.28,-.038,-.296,.075,.033)],MATTE(),'#332a20','spine',n=56,m=55,relief=.05)
    leaf('ancient luminous heartwood seed',(-.01,-.365,1.57),(-.035,-.37,2.23),.145,heartmat,'#6f8a44','spine',bend=(.035,-.028,.012),normal=(0,-1,.12),lobe=1,step=56,n=27,thickness=.05)
    for s in [-1,1]:
        for j in range(3):
            p=(s*(.032+j*.030),-.409+j*.006,1.72+j*.055);q=(s*(.047+j*.026)-.026,-.405+j*.007,2.13-j*.035)
            path('heartwood fine threaded grain '+str(s)+'.'+str(j),[p,Vector(p).lerp(Vector(q),.32)+Vector((s*.027,-.017,.014)),Vector(p).lerp(Vector(q),.7)+Vector((s*.029,-.014,.013)),q],[.014,.020,.013,.002],[.009,.014,.010,.002],heartmat,'#a5b657','spine',steps=37,n=15,normal=(0,-1,.15),relief=.12)
        rp('great chest arch root '+str(s),[(s*.10,-.29,1.37),(s*.25,-.39,1.70),(s*.35,-.40,2.08),(s*.51,-.23,2.43)],.16,'spine','#95734b',n=40,steps=66)
        rp('twisting under-chest root fiber '+str(s),[(s*.08,-.26,1.15),(s*.20,-.33,1.48),(s*.31,-.34,1.64),(s*.37,-.29,1.87)],.102,'body','#8d6942',n=29,steps=48)
        for j in range(4):
            z=2.03+j*.155;aa=(s*.16,-.27,z+.13);bb=(s*.57,-.11,z-.035)
            leaf('ancient layered shoulder bark '+str(s)+'.'+str(j),aa,bb,.13-.01*j,BARK(),['#9a7749','#77583b','#b08a59','#8b6945'][j],'spine',bend=(s*.069,-.067,.031),normal=(s*.48,-.7,.4),lobe=1,step=42,n=24,thickness=.04)
        for j in range(3):
            z=1.17+j*.18;leaf('splintered flank bark '+str(s)+'.'+str(j),(s*.24,-.14,z+.15),(s*.39,-.11,z-.11),.082,BARK(),'#98744a','body',bend=(s*.042,-.040,.02),normal=(s*.75,-.45,.1),lobe=1,step=32,n=18,thickness=.031)
    # Jagged bark lip around the inset seed, with a woven split-root cage.
    # The living surface is recessed and lit through irregular narrow cracks.
    for s in [-1,1]:
        for j in range(3):
            h=1.70+j*.17
            rp('heart scar bark lip '+str(s)+'.'+str(j),[(s*.12,-.38,h-.10),(s*.16,-.42,h-.035),(s*.13,-.432,h+.05),(s*.07,-.397,h+.15)],.044+.008*(j%2),'spine','#967044',n=20,steps=38)
    for j in range(4):
        h=1.62+.145*j
        path('living split heart cage '+str(j),[(-.13,-.388,h+.06),(-.075,-.432,h+.125),(.026,-.446,h+.03),(.12,-.395,h+.12)],[.021,.029,.023,.004],[.014,.022,.016,.003],BARK(),'#937445','spine',steps=37,n=20,relief=.2,paint=paint)
    # Age-ravaged humanoid face sculpted directly from the trunk. Curved face
    # ridges and a deep beard of root fibers frame the eyes.
    loft('elder weathered facial heartwood',[(2.52,-.045,-.035,.11,.105),(2.65,-.06,-.095,.23,.155),(2.81,-.071,-.11,.29,.18),(2.99,-.073,-.095,.32,.19),(3.14,-.075,-.055,.27,.18),(3.28,-.10,-.03,.17,.13),(3.41,-.11,.01,.065,.065)],BARK(),'#a17e55','head',n=86,m=82,relief=.21,paint=paint,sculpt=lambda x,y,z,a,t:(x+.016*sin(a*5+t*7),y+.015*cos(a*4+t*9),z))
    for s,k in [(-1,'L'),(1,'R')]:
        x=-.072+s*.138;z=3.035+s*.013
        eye('elder narrow luminous eye '+k,x,-.269,z,.070,.024,'head','#aebc58','#233828')
        leaf('aged heavy orbital brow '+k,(x-s*.071,-.277,z+.035),(x+s*.129,-.193,z+.067),.064,BARK(),'#a08354','head',bend=(s*.030,-.048,.006),normal=(0,-1,.3),lobe=1,step=38,n=23,thickness=.036)
        leaf('elder brow long torn crest '+k,(x-s*.039,-.214,z+.235),(x+s*.12,-.139,z+.054),.061,BARK(),'#96704a','head',bend=(s*.028,-.042,.01),normal=(s*.4,-.8,.35),lobe=1,step=38,n=21,thickness=.030)
        leaf('elder sweeping cheek bone '+k,(x+s*.088,-.165,z+.013),(x-s*.036,-.224,z-.25),.086,BARK(),'#b18e60','head',bend=(s*.043,-.066,.021),normal=(s*.45,-.8,.14),lobe=1,step=44,n=25,thickness=.035)
        for j in range(3):
            p=(x+s*(.046+.018*j),-.201,z-.025-j*.038);q=(x+s*(.052-.012*j),-.174,z-.25-.05*j)
            rp('carved old cheek ridge '+k+str(j),[p,Vector(p).lerp(Vector(q),.32)+Vector((s*.035,-.026,.008)),Vector(p).lerp(Vector(q),.68)+Vector((s*.027,-.027,.013)),q],.042-.005*j,'head','#96744f',n=19,steps=44)
        path('elder carved lower eyelid '+k,[(x-s*.067,-.278,z-.013),(x-s*.02,-.290,z-.033),(x+s*.026,-.284,z-.029),(x+s*.071,-.254,z-.012)],[.015,.020,.017,.005],[.009,.014,.012,.003],BARK(),'#9a7851','head',steps=35,n=19,normal=(0,-1,0),relief=.16,paint=paint)
        # Splintered side head branches form the ancient crown's silhouette.
        b1=Vector((x+s*.068,.018,z+.035));b2=b1+Vector((s*.30,.087,.20));b3=b1+Vector((s*.47,.16,.33));b4=b1+Vector((s*.59,.20,.40))
        rp('elder woody temple branch '+k,[b1,b2,b3,b4],.105,'head','#8d6945',n=28,steps=51)
    path('elder heavy carved nose crest',[(-.082,-.247,3.23),(-.06,-.301,3.09),(-.049,-.347,2.94),(-.077,-.278,2.90)],[.037,.059,.076,.032],[.026,.042,.045,.024],BARK(),'#b89a67','head',steps=48,n=39,relief=.15)
    fissure('elder severe mouth seam',[(-.211,-.218,2.78),(-.115,-.272,2.73),(.017,-.280,2.74),(.097,-.226,2.79)],.017,'head','#2b241d')
    # A network of hanging root fibers makes a deliberate flowing beard.
    for j in range(11):
        x=(j-5)*.044-.07;z=2.84-.017*abs(j-5);length=.36+.13*gauss(j,5,3)+.045*sin(j*3)
        p=(x,-.253,z);q=(x*.78-.015,-.24-.05*sin(j*.7),z-length)
        rp('split flowing root beard '+str(j),[p,Vector(p).lerp(Vector(q),.26)+Vector((.014*sin(j),-.063,.014)),Vector(p).lerp(Vector(q),.66)+Vector((.029*sin(j*2),-.045,.012)),q],.055+.014*gauss(j,5,3),'head',['#806042','#9f7b51','#b18e5f'][j%3],n=23,steps=52)
        if j%2==0:mossier('beard moss clinging '+str(j),Vector(p)+Vector((.005,-.026,-.10)),Vector(q)+Vector((.012,-.021,-.01)),.038,'#62733d','head',bend=(0,-.027,.015),normal=(0,-1,.2),segments=25)
    # Articulated massive arms with overlapping roots and long fingers.
    for s,k in [(-1,'L'),(1,'R')]:
        sh,el,wr,ha=map(Vector,limb[k])
        path('great weighted sculpted arm '+k,[sh,sh.lerp(el,.47)+Vector((s*.100,-.015,.033)),el,el.lerp(wr,.49)+Vector((s*.091,-.04,-.021)),wr,ha],[.255,.285,.205,.235,.129,.142],[.196,.208,.171,.181,.104,.103],BARK(),'#765637',lambda v,t:mixbone('arm'+k,'fore'+k,(t-.29)/.28) if t<.67 else mixbone('fore'+k,'hand'+k,(t-.72)/.25),steps=104,n=62,relief=.29,paint=paint)
        for j in range(4):
            p=sh+Vector((s*(.065+.06*j),-.066,.10-.035*j));q=sh.lerp(el,.81)+Vector((s*(.07+.06*j),-.025,.02-.034*j))
            leaf('heavy splintered shoulder shell '+k+str(j),p,q,.15-.015*j,BARK(),['#8b6946','#ad8856','#745338','#987448'][j],'arm'+k,bend=(s*.12,-.079,.045),normal=(s*.62,-.6,.6),lobe=1,step=45,n=25,thickness=.048)
        for j in range(4):
            p=el.lerp(wr,.08)+Vector((s*.11*cos(j*2),-.14+.03*j,.033));q=el.lerp(wr,.93)+Vector((s*.13*sin(j*2),-.070,-.025));mid=p.lerp(q,.51)+Vector((s*(.18-.029*j),.05*sin(j),.026))
            rp('forearm intertwined giant root '+k+str(j),[p,p.lerp(mid,.46),mid,q],.094-.008*j,'fore'+k,['#9a7647','#6a4c33','#ad8754','#826241'][j],n=34,steps=61)
        leaf('aged stone bound into wrist '+k,el.lerp(wr,.11)+Vector((s*.12,-.16,.02)),wr+Vector((s*.025,-.14,.02)),.105,STONE(),'#888b76','fore'+k,bend=(s*.06,-.036,.024),normal=(s*.42,-.8,.25),lobe=1,step=37,n=23,thickness=.034)
        loft('giant intricately knotted palm '+k,[(ha.z-.08,ha.x,ha.y-.043,.13,.076),(ha.z+.02,ha.x,ha.y,.159,.104),(ha.z+.142,ha.x-s*.035,ha.y+.03,.139,.102),(wr.z+.035,wr.x,wr.y,.116,.086)],BARK(),'#937249','hand'+k,n=55,m=48,relief=.24,paint=paint)
        for j in range(4):
            n='digit'+k+str(j);p,b,c=map(Vector,(bones[n][0],bones[n][1],bones['tip'+k+str(j)][1]))
            path('elder long curved finger '+n,[p,p.lerp(b,.42)+Vector((s*.024,-.014,.014)),b,b.lerp(c,.60)+Vector((s*.018,-.009,.014)),c],[.059,.060,.044,.031,.003],[.047,.045,.035,.023,.002],BARK(),'#937347',lambda v,t:mixbone(n,'tip'+k+str(j),(t-.36)/.34),steps=53,n=31,relief=.25,paint=paint)
            path('dark cracked hardwood claw '+n,[b.lerp(c,.43),c,c+Vector((-s*.046,-.027,-.043))],[.032,.023,.002],[.024,.017,.001],CREAM(),'#a78253','tip'+k+str(j),steps=27,n=18,relief=.12)
            leaf('carved knot on knuckle '+n,p+Vector((0,-.036,.034)),p.lerp(b,.73)+Vector((0,-.037,.01)),.037,BARK(),'#ae905b',n,bend=(s*.016,-.025,.006),normal=(0,-1,.12),lobe=1,step=24,n=14,thickness=.016)
        p,b,c=map(Vector,(bones['thumb'+k][0],bones['thumb'+k][1],bones['thumbtip'+k][1]))
        path('elder articulated thumb '+k,[p,p.lerp(b,.48)+Vector((s*.015,-.012,.008)),b,b.lerp(c,.58),c],[.079,.067,.056,.041,.003],[.060,.053,.044,.030,.002],BARK(),'#8c6945',lambda v,t:mixbone('thumb'+k,'thumbtip'+k,(t-.36)/.34),steps=48,n=31,relief=.23,paint=paint)
    # Sweeping live, moss-hung crown physically branches from the back and
    # head. A richly irregular leafy canopy gives the boss an iconic silhouette.
    rng=random.Random(4826);clusters=[]
    branches=[(-1.32,.17,3.42),(-1.13,.54,3.78),(-.69,.61,4.06),(-.40,-.10,4.34),(.56,.42,4.10),(1.05,.30,3.83),(1.33,-.07,3.60),(.88,-.52,3.37)]
    for i,end in enumerate(branches):
        end=Vector(end);s=-1 if end.x<0 else 1;p=Vector((s*.12,.07,3.15+.09*(i%3)));mid=p.lerp(end,.43)+Vector((s*.07,.065,.10));tip=end+Vector((s*.12,.11,.17+.07*sin(i)))
        rp('living crown bough '+str(i),[p,mid,end,tip],.16+.03*(i%3),'crown','#8b6948',n=39,steps=75)
        for j in range(3):
            a=i*1.7+j*2.05;start=mid.lerp(end,.34+j*.17);branchend=end+Vector((cos(a)*(.24+.09*rng.random()),sin(a)*(.26+.09*rng.random()),.13+.22*rng.random()))
            rp('forked elder crown shoot '+str(i)+'.'+str(j),[start,start.lerp(branchend,.40)+Vector((0,.044,.06)),start.lerp(branchend,.74)+Vector((.04,0,.02)),branchend],.069-.008*j,'crown','#8c6a43',n=22,steps=43)
            clusters.append((branchend,(.29+.13*rng.random(),.27+.13*rng.random(),.15+.11*rng.random()),(i+j)%3+1))
        clusters.append((tip,(.38,.34,.22),2+i%2))
        if i%2==0:
            for j in range(4):
                p=mid.lerp(end,.60+.09*j)+Vector((.03*sin(j),.04*cos(j),.03));q=p+Vector((s*.025,.03*sin(j),-.29-.10*sin(j*1.7)))
                mossier('crown hanging moss strand '+str(i)+'.'+str(j),p,q,.047+.007*j,['#697c3e','#8a8f4b','#5f7138'][j%3],'crown',bend=(s*.029,.023,.028),normal=(0,-.5,.6),segments=26)
    crown=leaf_spray('dense living canopy individually sculpted blades',clusters,2296,palette=['#35492a','#4f6532','#667b3c','#869148','#a3a052','#b4a460'],per=91)
    crown.vertex_groups[0].name='elder_grove_crown'
    # Moss over old growth joints and shelf fungi anchor the monster in forest.
    for i in range(28):
        s=-1 if i%2 else 1;x=s*(.43+.047*(i%6));y=-.015+.09*sin(i*2.1);z=2.50+.14*sin(i*1.7);end=(x+s*.094,y-.041,z-.24-.09*(i%3))
        mossier('draping shoulder moss '+str(i),(x,y,z),end,.068,['#62743b','#85934c','#6b7b42','#9a9748'][i%4],'arm'+('L' if s<0 else 'R'),bend=(s*.027,.027,.04),normal=(s*.5,-.55,.5),segments=26)
    for j in range(8):
        a=j*2.399;p=(cos(a)*.38,sin(a)*.35,.55+.09*sin(j*2));q=(p[0]+cos(a)*.18,p[1]+sin(a)*.18,p[2]-.22)
        for l in range(3):mossier('base root moss '+str(j)+'.'+str(l),Vector(p)+Vector((.04*sin(l),.03*cos(l),.01)),Vector(q)+Vector((.035*cos(l),.035*sin(l),-.035*l)),.06,'#71843d','body',bend=(.02*cos(a),.026*sin(a),.019),normal=(cos(a),sin(a),.5),segments=22)
    for j in range(6):
        x=-.45+.10*j;y=-.31+.024*sin(j);z=.55+.04*sin(j*3)
        mushroom('lower trunk shelf fungus '+str(j),x,y,z,.085+.015*(j%3),.09+.021*j,'body',['#a76a43','#bd8a55','#94603c'][j%3])
    for j in range(4):mushroom('arm shelf fungus '+str(j),-.57-.045*j,.045+.025*j,2.43+.026*j,.072+.021*(j%3),.095+.018*j,'armL','#996244')
    def fingers(k,a):
        for j in range(4):pose(rig,'digit'+k+str(j),(.25*a,0,.09*sin(j)*a));pose(rig,'tip'+k+str(j),(.40*a,0,0))
        pose(rig,'thumb'+k,(.24*a,0,.10*a));pose(rig,'thumbtip'+k,(.25*a,0,0))
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(.014*sin(a),0,.017*sin(a)));pose(rig,'spine',(.021*sin(a-.3),0,.018*sin(a)),location=(0,0,.016*sin(a)));pose(rig,'head',(.028*sin(a-.6),.021*cos(a),-.027*sin(a)));pose(rig,'crown',(.043*sin(a-.8),.023*cos(a),.033*sin(a-.3)))
        for j in range(8):pose(rig,'rootleg'+str(j),(.018*sin(a+j*.8),0,.014*cos(a+j)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.035*sin(a),0,s*.020*sin(a)));pose(rig,'fore'+k,(.045*sin(a),0,0));fingers(k,.20+.13*sin(a+s))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.037*sin(a*2),0,.035*sin(a)));pose(rig,'spine',(.050*sin(a*2),0,.042*sin(a)),location=(0,0,.025*abs(sin(a))));pose(rig,'head',(-.034*cos(a),0,-.04*sin(a)));pose(rig,'crown',(.065*sin(a-.4),.03*cos(a),.052*sin(a-.5)))
        for j in range(8):
            v=sin(a-j*.81);pose(rig,'rootleg'+str(j),(.13*v,0,.10*v));pose(rig,'roottip'+str(j),(-.20*max(0,v),0,.072*v))
        for s,k in [(-1,'L'),(1,'R')]:
            v=sin(a+(pi if s>0 else 0));pose(rig,'arm'+k,(-.16*v,0,s*.05*v));pose(rig,'fore'+k,(.15+.10*v,0,0));fingers(k,.25)
    def attack(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.34)/.57));pose(rig,'body',(-.07*a+.15*h,0,-.19*a+.28*h));pose(rig,'spine',(-.13*a+.21*h,0,-.29*a+.46*h));pose(rig,'head',(.12*a-.15*h,0,.15*a-.20*h));pose(rig,'crown',(.12*a-.21*h,0,.13*a-.15*h));pose(rig,'armR',(-.79*a+.70*h,0,-.85*a+1.18*h));pose(rig,'foreR',(.54*a-.80*h,0,.19*h));pose(rig,'handR',(.24*a-.32*h,0,0));fingers('R',.7*a-.4*h);pose(rig,'armL',(.24*a,0,.28*a));fingers('L',.50*a)
        for j in range(8):pose(rig,'rootleg'+str(j),(.035*a-.068*h,0,.06*sin(j)*a))
    def invocation(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.63)/.37));pose(rig,'body',(-.06*a+.08*h,0,0));pose(rig,'spine',(-.14*a+.14*h,0,0));pose(rig,'head',(-.20*a+.16*h,0,0));pose(rig,'crown',(.15*a-.11*h,.05*sin(t*4*pi)*a,.05*sin(t*4*pi)*a))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(-.42*a+.17*h,0,s*(-1.09*a+.57*h)));pose(rig,'fore'+k,(.60*a,0,s*.19*a));pose(rig,'hand'+k,(-.24*a,0,0));fingers(k,.28-.22*a)
        for j in range(8):pose(rig,'rootleg'+str(j),(.095*a,0,.052*sin(j)*a));pose(rig,'roottip'+str(j),(-.115*a,0,0))
    def stagger(i,t):
        a=sin(pi*t);pose(rig,'body',(.08*a,0,.07*a));pose(rig,'spine',(.16*a,0,.14*a));pose(rig,'head',(.15*a,0,.18*a));pose(rig,'crown',(.22*a,0,.14*a))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.16*a,0,s*.17*a));pose(rig,'fore'+k,(.18*a,0,0));fingers(k,.60*a)
    for name,fn,frames in [('idle',idle,[0,15,30,45,60]),('travel',travel,[0,6,12,18,24,30,36]),('attack',attack,[0,5,11,17,23,30,36]),('invocation',invocation,[0,10,20,30,40,52,60]),('stagger',stagger,[0,5,10,15,20,25])]:anim(rig,name,frames,fn)
    return rig
