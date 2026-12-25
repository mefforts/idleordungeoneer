from sculpt_kit import *
def build_mossling():
    bones={
        'root':((0,0,0),(0,0,.18),None),
        'body':((0,0,.25),(0,0,.66),'root'),
        'head':((0,0,.54),(0,0,.89),'body'),
        'sprout':((.02,.03,.91),(.07,.02,1.17),'head'),
    }
    for s,k in [(-1,'L'),(1,'R')]:
        bones.update({f'arm{k}':((s*.28,-.01,.58),(s*.39,-.04,.34),'body'),f'hand{k}':((s*.39,-.04,.34),(s*.4,-.09,.17),f'arm{k}'),f'leg{k}':((s*.16,0,.24),(s*.20,-.02,.09),'root'),f'foot{k}':((s*.20,-.02,.09),(s*.22,-.17,.06),f'leg{k}')})
    rig=make_rig('mossling',bones)
    # Broad, integrated pear torso; sculpted root channels flow upward and split
    # around the belly. The warm bark face remains a separate organic growth plane.
    def torso_sculpt(x,y,z,a,t):
        g=grain(a,t);r=.008*sin(a*5+z*17)+.006*g
        return (x+r*cos(a),y+r*sin(a),z)
    loft('living root torso',[(.09,0,0,.11,.12),(.16,0,.025,.25,.20),(.28,-.02,.03,.34,.26),(.44,0,.04,.39,.29),(.64,.015,.04,.36,.27),(.82,.01,.04,.25,.20),(.92,0,.03,.05,.04)],BARK(),'#62452e','body',n=54,m=46,sculpt=torso_sculpt,relief=.07)
    def face_sculpt(x,y,z,a,t):
        if sin(a)<-.05:
            front=max(0,-sin(a))**2
            socket=gauss(abs(x),.137,.078)*gauss(z,.72,.08)
            brow=gauss(abs(x),.15,.13)*gauss(z,.81,.055)
            nose=gauss(x,0,.065)*gauss(z,.625,.105)
            cheek=gauss(abs(x),.22,.09)*gauss(z,.63,.067)
            mouth=gauss(x,0,.10)*gauss(z,.55,.026)
            y+=front*(.030*socket-.027*brow-.043*nose-.022*cheek+.020*mouth)
        return (x,y,z)
    def facepaint(v,a,t,g):
        x,y,z=v;base=mix('#866041','#c19765',.35+.30*t);front=max(0,-sin(a))**2
        rim=gauss(abs(x),.14,.10)*gauss(z,.72,.095)
        return grade(base,.82+.21*t+.15*(1-g)-.24*rim*front)
    loft('hand-shaped broad face mask',[(.45,0,-.087,.05,.08),(.51,0,-.115,.18,.14),(.60,0,-.14,.27,.205),(.70,.005,-.13,.29,.22),(.80,0,-.105,.26,.19),(.88,.02,-.05,.18,.15),(.94,.03,-.015,.04,.04)],BARK(),'#9d7445','head',n=64,m=52,relief=.04,sculpt=face_sculpt,paint=facepaint)
    # Big eyes: expressive but not childish. The asymmetrical bark brow gives shape
    # even from an elevated gameplay camera.
    for s in [-1,1]:
        x=s*.128;y=-.322;z=.719+(.008 if s<0 else 0)
        eye('green forest eye '+str(s),x,y,z, .089,.097,'head','#7e953a','#142116',look=-s*.006)
        path('thick upper orbital bark '+str(s),[(s*.035,-.333,z+.079),(s*.085,-.358,z+.117),(s*.16,-.350,z+.119),(s*.238,-.306,z+.074)],[.019,.034,.031,.011],[.017,.024,.024,.009],BARK(),'#735034','head',steps=18,n=14,relief=.12)
        path('lower orbital ridge '+str(s),[(s*.039,-.318,z-.058),(s*.12,-.365,z-.106),(s*.208,-.321,z-.076)],[.008,.017,.007],[.009,.015,.006],BARK(),'#987040','head',steps=16,n=10)
        for j in range(3):
            fissure('orbital grain '+str(s)+str(j),[(s*(.20+.01*j),-.302,.69-j*.025),(s*(.235+.008*j),-.278,.68-j*.034),(s*.25,-.242,.65-j*.035),(s*.258,-.22,.64-j*.035)],.004,'head')
    for s in [-1,1]:
        for j in range(3):
            a=(s*(.22+.010*j),-.16-.015*j,.78-j*.06)
            b=(s*(.31+.011*j),-.27+.034*j,.65-j*.075)
            leaf('curved cheek wood layer '+str(s)+'.'+str(j),a,b,.040+j*.006,BARK(),['#af865b','#87643d','#987344'][j],'head',bend=(s*.031,-.015,.021),normal=(s*.55,-1,.18),lobe=1,step=20,n=12,thickness=.013)
    # A small crooked lip and nose channels under the moss fringe, sculpted rather than painted smile.
    fissure('crooked quiet mouth',[(-.075,-.329,.548),(-.02,-.351,.538),(.028,-.35,.548),(.074,-.319,.556)],.011,'head','#412b20')
    path('nose bridge roots',[(-.014,-.337,.73),(0,-.367,.64),(.022,-.365,.59),(.042,-.334,.582)],[.026,.038,.032,.01],[.016,.023,.023,.007],BARK(),'#b7804d','head',steps=20,n=16)
    # Crown crest, intentional hand-laid split bark plates.
    crown=[
      ((-.25,-.13,.74),(-.11,-.36,.88),.104,(-.09,-.022,.075),'#9a6d42'),
      ((-.13,-.17,.84),(-.025,-.36,.79),.082,(-.06,-.07,.10),'#b28554'),
      ((-.005,-.09,.96),(.12,-.34,.82),.10,(.025,-.05,.03),'#9d6d42'),
      ((.10,-.01,.89),(.29,-.28,.77),.089,(.06,-.04,.035),'#7d5336'),
    ]
    for j,(a,b,w,c,m) in enumerate(crown):
        leaf('crown oak scute '+str(j),a,b,w,BARK(),m,'head',bend=c,normal=(0,-1,.25),lobe=1,step=23,n=14,thickness=.024)
        pos=Vector(a);end=Vector(b);d=end-pos
        path('raised crown grain '+str(j),[tuple(pos+d*.18+Vector(c)*.65),tuple(pos+d*.42+Vector(c)*1.09),tuple(pos+d*.68+Vector(c)*.82),tuple(pos+d*.90+Vector(c)*.35)],[.006,.008,.006,.001],[.004,.005,.003,.001],BARK(),'#c39760','head',steps=15,n=7,relief=.10)
    # Left-right anatomical root arms, wrapped with articulated bark shells.
    for s,k in [(-1,'L'),(1,'R')]:
        armbone=lambda v,t,k=k:mixbone('arm'+k,'hand'+k,(t-.35)/.34)
        path('arm muscle root '+k,[(s*.29,0,.61),(s*.40,-.025,.46),(s*.42,-.056,.29),(s*.41,-.106,.19)],[.102,.092,.067,.061],[.082,.081,.063,.058],BARK(),'#805230',armbone,steps=30,n=24,relief=.18)
        for j in range(3):
            a=(s*(.27+j*.035),-.075,.57-j*.055);b=(s*(.46-j*.015),-.12,.42-j*.089)
            leaf('overlapping arm plate '+k+str(j),a,b,.069-j*.008,BARK(),['#a06c40','#865535','#9b6b43'][j],armbone(tuple(a),.12+j*.30) if False else ('arm'+k if j<2 else 'hand'+k),bend=(s*.045,-.035,.01),normal=(s*.35,-1,.1),step=19,n=12,thickness=.018)
        for j in range(3):
            a=s*(.36+.032*j);endx=a+s*(.024-.015*j)
            twig('curved root finger '+k+str(j),[(a,-.116,.22),(endx,-.151,.14),(endx-s*.01,-.188,.105),(endx-s*.031,-.20,.13)],.028-j*.003,'#93623a','hand'+k,n=13)
        twig('short thumb '+k,[(s*.347,-.092,.23),(s*.329,-.15,.18),(s*.341,-.171,.16)],.031,'#8c5c37','hand'+k)
        # Weight-bearing trunk leg and flared three-root foot.
        path('root leg '+k,[(s*.15,.03,.27),(s*.17,-.005,.16),(s*.205,-.012,.078),(s*.205,-.027,.027)],[.092,.086,.072,.076],[.089,.077,.068,.061],BARK(),'#715033',lambda v,t,k=k:mixbone('leg'+k,'foot'+k,(t-.45)/.5),steps=24,n=18,relief=.17)
        for j in range(3):
            a=s*.20+(j-1)*.045;endx=a+(j-1)*.045
            path('root toe '+k+str(j),[(a,-.037,.075),(endx,-.130,.052),(endx+(j-1)*.018,-.200,.026),(endx+(j-1)*.026,-.231,.014)],[.053,.046,.028,.005],[.041,.032,.018,.006],BARK(),'#a17448','foot'+k,steps=22,n=16,relief=.16,normal=(0,0,1))
        twig('rear heel root '+k,[(s*.205,.0,.075),(s*.24,.11,.04),(s*.29,.16,.018)],.041,'#785235','foot'+k)
    # Layered oak mantle, broad distinct plates instead of a uniform ball shell.
    for row in range(3):
        count=[9,8,6][row];startz=[.73,.55,.37][row];endz=[.53,.31,.14][row]
        for j in range(count):
            a=(-.12+j*2*pi/count+row*.25);x=cos(a);y=sin(a)
            if y<-.30 and row<2:continue
            start=(x*(.27-row*.015),.06+y*.22,startz+.035*cos(a*3))
            end=(x*(.40-row*.025),.06+y*.32,endz+.035*sin(a*2))
            leaf('mantle bark lamella '+str(row)+'.'+str(j),start,end,.087+row*.006,BARK(),['#7d5435','#65452f','#956540','#704c31'][j%4],'body',bend=(x*.039,y*.042,.008),normal=(x,y,.20),lobe=1,step=22,n=12,thickness=.022)
    # Moss hood, layered chin beard and moss patches. Each patch has a broad
    # draped organic shape plus smaller sculpted fern-like tips.
    for row in range(4):
        number=[11,13,10,7][row]
        for j in range(number):
            a=-pi/2+(j-(number-1)/2)*.23+row*.07;d=Vector((cos(a),sin(a),0))
            startz=.58-row*.073+.035*sin(j*1.53+row*2.3)
            r=.275+row*.018;start=(d.x*r,d.y*r-.025,startz)
            end=(d.x*(r+.022)+.014*sin(j*2.7),d.y*(r+.05)-.045,startz-.098-.041*sin(j*2.2+row))
            base=['#59672a','#64783a','#6c7931','#455b2a','#869244'][j%5]
            mossier('moss beard frond '+str(row)+'.'+str(j),start,end,.041+row*.003+.010*sin(j*2.5+row),base,'body',bend=(d.x*.021,d.y*.034,.018),normal=(d.x,d.y,-.15),segments=24)
            if (j+row)%3==0:
                p=Vector(start);e=Vector(end);q=(p+e)*.5
                leaf('beard fern tip '+str(row)+'.'+str(j),tuple(q),tuple(q+(e-p)*.64+Vector((.017,0,-.012))),.021,MOSS(),'#89984a','body',bend=(0,-.010,0),normal=(d.x,d.y,0),step=10,n=7,thickness=.009)
    for row in range(3):
        count=[10,11,10][row]
        for j in range(count):
            a=.05+j*pi/(count-1);x=cos(a);y=sin(a);z=.84-row*.10+.027*sin(j*2.17)
            p=(x*(.20+row*.045),.07+y*(.195+row*.024),z)
            q=(x*(.31+row*.016),.09+y*.30,z-.10- row*.008)
            mossier('moss mantle tuft '+str(row)+'.'+str(j),p,q,.065,['#73833c','#556b36','#687d36','#8b9749'][j%4],'body',bend=(x*.032,y*.022,.018),normal=(x,y,.25),segments=22)
            for side in [-1,1]:
                p1=Vector(p)*.62+Vector(q)*.38
                leaf('split moss leaflet '+str(row)+'.'+str(j)+'.'+str(side),tuple(p1),tuple(Vector(q)+Vector((-y*side*.038,x*side*.038,-.021))),.025,MOSS(),['#7b8c42','#607331'][side%2],'body',bend=(x*.012,y*.01,0),normal=(x,y,.1),lobe=1,step=10,n=7,thickness=.009)
    for j in range(12):
        a=.12+j*pi/11;x=cos(a);y=sin(a);p=(x*.15,.03+y*.12,.91+.025*sin(j*1.7));q=(x*.27,.03+y*.23,.82+.025*sin(j*1.3))
        mossier('crown moss hood '+str(j),p,q,.062,['#748d39','#5c7430','#536c31','#8b9e49'][j%4],'head',bend=(x*.018,y*.014,.04),normal=(x,y,.55),segments=22)
    # Tiny, asymmetrical forest epiphytes: cap, gills and aerial twig sprout.
    for j,(x,y,z,r,h) in enumerate([(-.22,.14,.78,.062,.095),(-.10,.235,.82,.073,.11),(-.32,.07,.66,.045,.071)]):
        mushroom('mantle fungus '+str(j),x,y,z,r,h,'body','#a36542')
    twig('old broken crown twig',[(-.06,.037,.85),(-.16,.035,.98),(-.21,.026,1.07)],.055,'#906437','head')
    twig('old crown fork',[(-.15,.034,.98),(-.23,.10,1.01),(-.28,.13,1.05)],.027,'#a67548','head')
    twig('sprout main',[(.02,.015,.89),(.052,.027,1.02),(.11,.037,1.14)],.036,'#977049','sprout')
    leaf('large spring leaf',(.081,.033,1.09),(-.10,.04,1.225),.067,MOSS(),'#8aa047','sprout',bend=(-.028,-.013,.044),normal=(0,-.3,1),lobe=1,step=24,n=12,thickness=.011)
    leaf('young copper leaf',(.09,.04,1.115),(.23,.085,1.235),.049,MOSS(),'#a7b54b','sprout',bend=(.014,.01,.028),normal=(0,-.2,1),lobe=1,step=20,n=12,thickness=.009)
    # Animator-controlled, loopable body movement with overlapping roots.
    def idle(i,t):
        a=t*2*pi;pose(rig,'body',(.025*sin(a),.015*cos(a),.02*sin(a)),location=(0,0,.009*sin(a)),scale=(1+.018*sin(a),1,1-.012*sin(a)))
        pose(rig,'head',(.018*cos(a),.04*sin(a*.999),.012*sin(a)))
        pose(rig,'sprout',(.065*sin(a-.6),.10*cos(a),.06*sin(a)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.025*sin(a+s),0,s*.04*sin(a)));pose(rig,'hand'+k,(.018*cos(a),0,s*.025*cos(a)))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.06,0,.04*sin(a)),location=(0,0,.032*abs(sin(a))),scale=(1,1,1-.018*abs(sin(a))))
        pose(rig,'head',(-.035,.046*sin(a),-.025*sin(a)));pose(rig,'sprout',(.14*sin(a-.9),.09*cos(a),.12*sin(a)))
        for s,k in [(-1,'L'),(1,'R')]:
            wave=sin(a+s*pi/2);pose(rig,'leg'+k,(wave*.42,0,s*.04));pose(rig,'foot'+k,(max(0,-wave)*.24,0,0));pose(rig,'arm'+k,(-wave*.36,0,s*.06));pose(rig,'hand'+k,(wave*.18,0,0))
    def attack(i,t):
        a=sin(pi*t);hit=sin(pi*clamp((t-.35)/.55));pose(rig,'body',(-.18*a+.36*hit,0,.10*sin(t*pi*2)),location=(0,0,.035*a));pose(rig,'head',(.16*a-.16*hit,0,-.08*a));pose(rig,'sprout',(.27*a-.4*hit,0,.15*hit))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(-.72*a-.55*hit,0,s*.45*a));pose(rig,'hand'+k,(.35*a,0,s*.12*a))
    for name,fn,frames in [('idle',idle,[0,12,24,36,48]),('travel',travel,[0,5,10,15,20,25,30]),('attack',attack,[0,6,12,18,24,30])]:anim(rig,name,frames,fn)
    return rig
