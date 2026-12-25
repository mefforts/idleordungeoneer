from sculpt_kit import *
def build_crawler():
    # A centipede-like root-bound burrower. Its segments and thorns overlap
    # like a living armored root; its undulation is skeleton driven.
    centers=[-.48,-.23,.045,.30,.54,.76]
    bones={'root':((0,0,0),(0,0,.14),None),'body':((0,-.48,.25),(0,-.21,.27),'root'),'head':((0,-.48,.26),(0,-.75,.23),'body'),'jawL':((-.105,-.63,.21),(-.20,-.82,.16),'head'),'jawR':((.105,-.63,.21),(.20,-.82,.16),'head')}
    for j in range(1,len(centers)):bones['seg'+str(j)]=((0,centers[j]-.12,.25),(0,centers[j]+.14,.25),'body' if j==1 else 'seg'+str(j-1))
    legs={}
    for j in range(5):
        for s,k in [(-1,'L'),(1,'R')]:
            y=centers[j];r=[.17,.18,.19,.17,.145][j];a=(s*r,y,.23);b=(s*(r+.16),y+.045,.22+.03*sin(j));c=(s*(r+.28),y-.10+.055*j,.085);d=(s*(r+.29),y-.186+.052*j,.012);name=k+str(j)
            legs[name]=[a,b,c,d];parent='body' if j==0 else 'seg'+str(j)
            bones['leg'+name]=(a,b,parent);bones['shin'+name]=(b,c,'leg'+name);bones['tip'+name]=(c,d,'shin'+name)
    rig=make_rig('root_crawler',bones)
    # Uneven rows of woody armor with a shaded flexible cuticle beneath.
    for j,y in enumerate(centers):
        k='body' if j==0 else 'seg'+str(j)
        r=[.185,.21,.215,.19,.155,.105][j];h=[.17,.205,.204,.184,.145,.105][j];z=.22 if j<5 else .23
        def paint(v,a,t,g,j=j):return grade(mix('#41342a','#7d5138',.35+.35*t+.17*sin(a*4+j)),.78+.3*(1-g))
        path('flexible articulated root segment '+str(j),[(0,y-.15,z),(0,y-.08,z),(0,y+.055,z),(0,y+.16,z)],[r*.78,r,r*.95,r*.76],[h*.66,h,h*.94,h*.61],CHITIN(),'#634331',k,steps=29,n=40,normal=(0,0,1),relief=.13,paint=paint)
        # Central carapace is elongated organic pointed plate, not a sphere.
        leaf('raised central spine shield '+str(j),(0,y-.16,z+h*.65),(0,y+.21,z+h*.25),r*.83,BARK(),['#9c6942','#82563a','#9b7350'][j%3],k,bend=(.018*sin(j*2),-.015,h*.27),normal=(0,0,1),lobe=1,step=31,n=20,thickness=h*.11)
        for s in [-1,1]:
            p=(s*r*.23,y-.10,z+h*.82);q=(s*r*.92,y+.13,z+.06)
            leaf('side carapace lamina '+str(j)+'.'+str(s),p,q,r*.37,BARK(),['#88613d','#b5824b','#715136'][(j+(s>0))%3],k,bend=(s*r*.11,.011,h*.08),normal=(s*.67,0,.8),lobe=1,step=24,n=14,thickness=h*.105)
            # Sharp protrusions integrated into carapace edge.
            path('torn bark side thorn '+str(j)+'.'+str(s),[(s*r*.68,y+.04,z+h*.48),(s*r*1.10,y+.13,z+h*.40),(s*r*1.38,y+.20,z+.08)],[r*.17,r*.115,.001],[r*.13,r*.104,.001],BARK(),'#ad7650',k,steps=18,n=13,normal=(0,0,1),relief=.20)
            fissure('cracked armor seam '+str(j)+'.'+str(s),[(s*r*.12,y-.03,z+h*.98),(s*r*.31,y+.015,z+h*.88),(s*r*.48,y+.049,z+h*.71),(s*r*.57,y+.09,z+h*.54)],r*.036,k,'#35251c')
        if j%2==0:
            for l in range(5):
                s=-1 if l%2 else 1;p=(s*(.021+.018*l),y+.014*l,z+h*.99-.011*l);q=(p[0]+s*.10,p[1]+.055,z+h*.78)
                mossier('carapace lichen '+str(j)+'.'+str(l),p,q,.024,['#68763d','#909345','#596538'][l%3],k,bend=(s*.01,0,.029),normal=(0,0,1),segments=14)
    # Narrow head: armored wedge with tucked eyes, flat angular jaw and prongs.
    path('burrower wedge head',[(0,-.42,.25),(0,-.56,.245),(0,-.72,.22),(0,-.79,.185)],[.14,.20,.15,.07],[.13,.159,.112,.058],CHITIN(),'#68412d','head',steps=36,n=42,normal=(0,0,1),relief=.14)
    for s,k in [(-1,'L'),(1,'R')]:
        eye('small ember optical slit '+k,s*.118,-.755,.280,.041,.034,'head','#d77b30','#361b10')
        leaf('head brow chisel '+k,(s*.018,-.49,.402),(s*.161,-.745,.30),.069,BARK(),'#b37b47','head',bend=(s*.026,-.02,.036),normal=(s*.4,-.5,1),lobe=1,step=27,n=16,thickness=.022)
        leaf('burrowing cheek plate '+k,(s*.13,-.47,.29),(s*.192,-.73,.145),.053,CHITIN(),'#805436','head',bend=(s*.033,-.019,.007),normal=(s*.9,-.35,.3),lobe=1,step=25,n=13,thickness=.016)
        path('hooked rustwood claw '+k,[(s*.105,-.65,.197),(s*.19,-.74,.178),(s*.225,-.88,.145),(s*.17,-.99,.111),(s*.07,-1.015,.105)],[.055,.070,.056,.038,.002],[.046,.041,.032,.021,.002],BARK(),'#a46738','jaw'+k,steps=37,n=22,normal=(0,0,1),relief=.24)
        for j in range(3):
            y=-.79-.07*j;x=s*(.197-.006*j);z=.157-.014*j
            path('inside of thorn jaw '+k+str(j),[(x,y,z),(x-s*.034,y-.024,z+.005),(x-s*.058,y-.036,z+.006)],[.018,.014,.002],[.015,.011,.002],CREAM(),'#c69454','jaw'+k,steps=13,n=12,normal=(0,0,1),relief=.11)
        twig('hooked feeler '+k,[(s*.065,-.715,.305),(s*.095,-.758,.41),(s*.16,-.82,.475),(s*.18,-.89,.43)],.017,'#ab8753','head')
    for j in range(5):
        for s,k in [(-1,'L'),(1,'R')]:
            name=k+str(j);a,b,c,d=map(Vector,legs[name]);p=a.lerp(b,.55)+Vector((s*.014,.006,.024));q=b.lerp(c,.60)+Vector((s*.016,-.003,-.004))
            def weight(v,t,name=name):
                if t<.66:return mixbone('leg'+name,'shin'+name,(t-.30)/.32)
                return mixbone('shin'+name,'tip'+name,(t-.75)/.25)
            path('segmented digging limb '+name,[a,p,b,q,c,d],[.047,.060,.047,.034,.025,.002],[.040,.045,.041,.029,.021,.002],CHITIN(),'#654733',weight,steps=35,n=19,normal=(s*.3,-.4,.8),relief=.20)
            leaf('pointed leg blade '+name,p+Vector((s*.025,0,.023)),q+Vector((s*.022,-.014,.013)),.036,BARK(),'#9f6a3b','leg'+name,bend=(s*.012,.016,.011),normal=(s*.65,0,1),lobe=1,step=20,n=12,thickness=.014)
            path('digging foot point '+name,[c,c.lerp(d,.60),d],[.025,.021,.001],[.022,.014,.001],CREAM(),'#ba8951','tip'+name,steps=14,n=10,normal=(0,0,1),relief=.11)
    twig('forked tail primary root',[(.015,.77,.25),(.035,.90,.27),(.088,1.02,.31),(.10,1.11,.28)],.055,'#8f5b38','seg5',n=17)
    twig('forked tail secondary root',[(-.04,.76,.26),(-.07,.89,.31),(-.095,1.01,.36),(-.16,1.06,.37)],.041,'#7c5135','seg5',n=16)
    for j in [2,4]:mushroom('amber hitchhiker fungus '+str(j),.04,centers[j],.39-.025*j,.043,.058,'seg'+str(j),'#a66335')
    def idle(i,t):
        a=2*pi*t;pose(rig,'body',(.022*sin(a),0,.013*sin(a)),location=(0,0,.008*sin(a)));pose(rig,'head',(.046*sin(a),0,.02*cos(a)))
        for j in range(1,6):pose(rig,'seg'+str(j),(.016*sin(a-j*.55),0,.036*sin(a-j*.5)))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'jaw'+k,(0,0,s*.055*sin(a)))
    def travel(i,t):
        a=2*pi*t;pose(rig,'body',(.020*sin(a*2),0,.05*sin(a)),location=(0,0,.018*abs(sin(a))));pose(rig,'head',(.038*sin(a),0,.045*sin(a)))
        for j in range(1,6):pose(rig,'seg'+str(j),(.025*sin(a-j*.6),0,.075*sin(a-j*.63)))
        for s,k in [(-1,'L'),(1,'R')]:
            for j in range(5):
                w=sin(a-j*.86+(pi if s>0 else 0));name=k+str(j);pose(rig,'leg'+name,(.24*w,0,s*.20*w));pose(rig,'shin'+name,(-.32*max(0,w),0,-s*.08*w));pose(rig,'tip'+name,(.16*max(0,w),0,0))
    def attack(i,t):
        a=sin(pi*t);h=sin(pi*clamp((t-.30)/.62));pose(rig,'body',(-.10*a+.21*h,0,0));pose(rig,'head',(.20*a-.34*h,0,0))
        for j in range(1,6):pose(rig,'seg'+str(j),(.045*a-.076*h,0,.068*sin(j+t*pi)*a))
        for s,k in [(-1,'L'),(1,'R')]:pose(rig,'jaw'+k,(0,0,s*(.58*a-.40*h)));pose(rig,'leg'+k+'0',(-.20*a,0,s*.12*a))
    for name,fn,frames in [('idle',idle,[0,12,24,36,48]),('travel',travel,[0,5,10,15,20,25,30]),('attack',attack,[0,6,12,18,24,30])]:anim(rig,name,frames,fn)
    return rig
